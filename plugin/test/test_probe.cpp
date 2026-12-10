// Host test of probe.h, the load watch inside the game (version 36; docs/feature-plan.md, F7, "The load crash, the
// watch inside NVCombat", Build, item 2). Its own file, so that windows.h stays out of test_math.cpp. Called from
// test_math.cpp's main; the failures count there.
//
// The log and the dump go to plugin\build\probe_test\ (build.cmd runs the test from plugin\). The dump is read after the
// build with `python tools/mdmp_read.py <dump> threads`.
#include "../src/probe.h"

#include <cstdio>
#include <cstring>

static int g_pf = 0;

static void Ok(const char* what, bool ok) {
	printf("%s %s\n", ok ? "ok  " : "FAIL", what);
	g_pf += !ok;
}

static volatile DWORD g_t1 = 0x11111110;
static volatile DWORD g_t2 = 0x0102F55C;   // a plain reference's vtable, lowered by one as in the load crash
static HANDLE g_go = nullptr, g_doneB = nullptr;
static volatile DWORD g_tidB = 0;

static DWORD WINAPI SecondThread(void*) {
	g_tidB = GetCurrentThreadId();
	WaitForSingleObject(g_go, 10000);
	g_t1 = 0x22222220;
	SetEvent(g_doneB);
	return 0;
}

// `dec dword ptr [eax]`, as the game's lowered first dword would be written
static void DecDword(volatile DWORD* p) {
	__asm mov eax, p
	__asm dec dword ptr [eax]
}

// an access violation inside the program's own __try; true when the program's handler got it
static bool OwnFault() {
	bool caught = false;
	__try { *reinterpret_cast<volatile int*>(8) = 1; }
	__except (EXCEPTION_EXECUTE_HANDLER) { caught = true; }
	return caught;
}

static int CountIn(const char* text, const char* what) {
	int n = 0;
	size_t len = strlen(what);
	for (const char* p = strstr(text, what); p; p = strstr(p + len, what)) n++;
	return n;
}

static char g_logText[1 << 20];

static size_t ReadText(const char* path) {
	g_logText[0] = 0;
	HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, nullptr, OPEN_EXISTING,
		FILE_ATTRIBUTE_NORMAL, nullptr);
	if (f == INVALID_HANDLE_VALUE) return 0;
	DWORD got = 0;
	ReadFile(f, g_logText, sizeof(g_logText) - 1, &got, nullptr);
	CloseHandle(f);
	g_logText[got] = 0;
	return got;
}

static DWORD FileSize(const char* path) {
	WIN32_FILE_ATTRIBUTE_DATA d;
	if (!GetFileAttributesExA(path, GetFileExInfoStandard, &d)) return 0;
	return d.nFileSizeLow;
}

// the frame reader on a made-up stack (tools/mdmp_loadframe.py's offsets)
static DWORD g_stk[1024];
static DWORD g_form[0x68 / 4];
static DWORD g_buf[0x30 / 4];

static void TestFrameReader() {
	const int F = 700;
	DWORD frameAddr = DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[F]));
	g_stk[F] = 0;
	g_stk[F + 1] = probe::kLoadReturn;
	g_stk[F + 2] = 0x000000AB;                       // the function's argument
	g_stk[F - 0x3F0 / 4] = 10076;                    // the index
	g_stk[F - 0x290 / 4] = 11973;                    // the number of buffers
	g_stk[F - 0x3FC / 4] = 0xFF0023E5;               // the form ID
	g_stk[F - 0x3F4 / 4] = DWORD(reinterpret_cast<ULONG_PTR>(g_form));
	g_stk[F - 0x404 / 4] = 0x3A;                     // the form type
	g_stk[F - 0x3F8 / 4] = DWORD(reinterpret_cast<ULONG_PTR>(g_buf));
	g_stk[F - 0x408 / 4] = 0x2628FEA0;               // the last reference that passed the call
	reinterpret_cast<BYTE*>(&g_stk[F])[-0x3FD] = 0x01;
	for (int i = 0; i < 0x68 / 4; i++) g_form[i] = 0x0102F55B + (i ? 0x100 * i : 0);
	for (int i = 0; i < 0x30 / 4; i++) g_buf[i] = 0xB0000000 + i;
	// an ebp chain of two frames before the load's
	g_stk[100] = DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[300]));
	g_stk[101] = 0x00401000;
	g_stk[300] = frameAddr;
	g_stk[301] = 0x00401010;
	DWORD lo = DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[0])), hi = DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[1024]));

	DWORD frame = 0;
	const char* how = nullptr;
	bool found = probe::FindLoadFrame(DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[100])), lo, hi, frame, how);
	Ok("the frame reader finds a made-up load frame by the ebp chain", found && frame == frameAddr && how &&
		strcmp(how, "the ebp chain") == 0);
	probe::LoadLocals l;
	probe::ReadLoadLocals(frame, l);
	Ok("  and gives its locals: index 10076 of 11973, form ID FF0023E5, type 3A, the form, the buffer, the last reference, "
		"the mismatch byte, the argument",
		l.okIndex && l.index == 10076 && l.okCount && l.count == 11973 && l.okFormId && l.formId == 0xFF0023E5 && l.okType &&
		l.type == 0x3A && l.okForm && l.form == DWORD(reinterpret_cast<ULONG_PTR>(g_form)) && l.okBuffer &&
		l.buffer == DWORD(reinterpret_cast<ULONG_PTR>(g_buf)) && l.okLastRef && l.lastRef == 0x2628FEA0 && l.okMismatch &&
		l.mismatch == 0x01 && l.okArg && l.arg == 0xAB);
	frame = 0;
	how = nullptr;
	found = probe::FindLoadFrame(0, lo, hi, frame, how);
	Ok("with no ebp chain it finds the frame by a scan of the stack", found && frame == frameAddr && how &&
		strcmp(how, "a scan of the stack") == 0);
	g_stk[F + 1] = 0x00401020;
	found = probe::FindLoadFrame(DWORD(reinterpret_cast<ULONG_PTR>(&g_stk[100])), lo, hi, frame, how);
	Ok("with no frame that returns to 0085084B it finds none", !found);
}

int TestProbe() {
	printf("\n== probe.h (version 36): the load watch inside the game\n");
	const char* dir = "build\\probe_test\\";
	CreateDirectoryA("build\\probe_test", nullptr);
	char logPath[MAX_PATH];
	_snprintf_s(logPath, sizeof(logPath), _TRUNCATE, "%sNVCombat_probe.log", dir);
	DeleteFileA(logPath);

	TestFrameReader();

	// bLoadWatch 0
	probe::ArmIn in;
	memset(&in, 0, sizeof(in));
	probe::ArmOut out;
	bool armed = probe::Arm(in, out);
	Ok("bLoadWatch 0: nothing is armed and no handler is added", !armed && !probe::HandlerInstalled() && !probe::Active() &&
		FileSize(logPath) == 0);

	// arming with a second thread running
	g_go = CreateEventA(nullptr, FALSE, FALSE, nullptr);
	g_doneB = CreateEventA(nullptr, FALSE, FALSE, nullptr);
	HANDLE tb = CreateThread(nullptr, 0, SecondThread, nullptr, 0, nullptr);
	while (!g_tidB) Sleep(1);
	in.on = true;
	in.dir = dir;
	in.why = "the host test";
	strcpy_s(in.what[0], "form 12345678");
	strcpy_s(in.note[0], "12345678 is not in the form map");
	in.addr[1] = DWORD(reinterpret_cast<ULONG_PTR>(&g_t1));
	strcpy_s(in.what[1], "sAddr1");
	in.addr[2] = DWORD(reinterpret_cast<ULONG_PTR>(&g_t2));
	strcpy_s(in.what[2], "sAddr2");
	armed = probe::Arm(in, out);
	printf("  %s\n", out.line);
	Ok("armed with a second thread running: the self test passes", armed && out.selfTest && probe::HandlerInstalled());
	Ok("slot 0 with no address is not armed; slots 1, 2 and 3 are", !out.armedSlot[0] && out.armedSlot[1] &&
		out.armedSlot[2] && out.armedSlot[3]);
	Ok("the breakpoints are set in at least two threads, none failed", out.threadsSet >= 2 && out.threadsFailed == 0);

	// one write by the arming thread, one by the second thread
	int r0 = probe::RecentCount();
	DWORD me = GetCurrentThreadId();
	g_t1 = 0x33333330;
	SetEvent(g_go);
	WaitForSingleObject(g_doneB, 5000);
	WaitForSingleObject(tb, 5000);
	CloseHandle(tb);
	bool byMe = false, byB = false;
	for (int i = r0; i < probe::RecentCount(); i++) {
		const probe::Recent& r = probe::RecentAt(i);
		if (r.slot != 1) continue;
		if (r.tid == me && r.exeEip && r.value == 0x33333330) byMe = true;
		if (r.tid == g_tidB && r.exeEip && r.value == 0x22222220) byB = true;
	}
	Ok("a write by the arming thread and one by the second thread: one hit each, the right thread, eip in the test "
		"program", probe::Hits(1) == 2 && byMe && byB);

	// dec on a dword that holds a multiple of 4
	DecDword(&g_t2);
	DecDword(&g_t2);
	Ok("dec twice on 0102F55C: two hits, the value 0102F55A", probe::Hits(2) == 2 && g_t2 == 0x0102F55A);
	DWORD dumpSize = FileSize(probe::DumpPath());
	printf("  the dump: %s, %lu bytes\n", probe::DumpPath(), dumpSize);
	Ok("the value not a multiple of 4: one dump, not empty", probe::DumpTaken() && dumpSize > 0);

	// an access violation inside the program's own __try
	bool caught = OwnFault();
	Ok("an access violation in the program's own __try: a fault record, and the program goes on", caught &&
		probe::FaultRecords() == 1);

	// the disarming
	char line[512];
	probe::Disarm("the host test's end", line, sizeof(line));
	printf("  %s\n", line);
	Ok("disarmed: the handler is removed", !probe::Active() && !probe::HandlerInstalled());
	LONG h1 = probe::Hits(1);
	g_t1 = 0x44444440;
	g_t2 = 0x0102F55C;
	Ok("after the disarming a write gives no hit (and no single step reaches the program)", probe::Hits(1) == h1 &&
		probe::LateHits() == 0);

	// the records
	ReadText(logPath);
	Ok("the log: one arm record, \"self test passed\", five hit records (the self test, two writes, two decs), one dump "
		"record, one fault record with no load frame, one disarm record",
		CountIn(g_logText, "\"rec\":\"arm\"") == 1 && CountIn(g_logText, "self test passed") == 1 &&
		CountIn(g_logText, "\"rec\":\"hit\"") == 5 && CountIn(g_logText, "\"rec\":\"dump\"") == 1 &&
		CountIn(g_logText, "\"ok\":true") == 1 && CountIn(g_logText, "\"rec\":\"fault\"") == 1 &&
		CountIn(g_logText, "\"load_frame\":null") == 1 && CountIn(g_logText, "\"rec\":\"disarm\"") == 1);
	Ok("  hit records name the test program for eip and give the value before", CountIn(g_logText, "\"eip_in\":\"test_math.exe ") >= 5 &&
		CountIn(g_logText, "\"before\":\"0102F55C\"") == 1 && CountIn(g_logText, "\"value\":\"0102F55B\"") == 1);
	Ok("  the slot with no address says why", CountIn(g_logText, "12345678 is not in the form map") == 1);
	CloseHandle(g_go);
	CloseHandle(g_doneB);
	return g_pf;
}
