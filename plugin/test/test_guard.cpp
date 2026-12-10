// Host test of set3d_guard.h, the guard at Set3D (version 37; docs/feature-plan.md, F7, "The load crash, the guard at
// Set3D", Build, item 2). Its own file, so that windows.h stays out of test_math.cpp. Called from test_math.cpp's main;
// the failures count there.
//
// Made-up nodes: a buffer with a vtable pointer at +0, whose entry at +0x10 returns 0 (a NiNode) or the node (a
// BSFadeNode). The old target is a function of the test that does what 0x56C7D0 does ([node + 0xCC] = reference) and
// counts its calls. The hook is called as the game's site calls it: thiscall, the node in ecx, the reference on the
// stack.
#include "../src/set3d_guard.h"

#include <cstdio>
#include <cstring>

static int g_gf = 0;

static void Ok(const char* what, bool ok) {
	printf("%s %s\n", ok ? "ok  " : "FAIL", what);
	g_gf += !ok;
}

// the lines the guard writes
static char g_lines[64][guard::kLineBytes];
static int g_lineCount = 0;
static void Collect(const char* line) {
	if (g_lineCount < 64) strncpy_s(g_lines[g_lineCount], sizeof(g_lines[0]), line, _TRUNCATE);
	g_lineCount++;
}

// the old target: [node + 0xCC] = ref, as 0x56C7D0 (fastcall with a dummy edx is thiscall with one argument)
static int g_oldCalls = 0;
static void* g_oldNode = nullptr;
static void* g_oldRef = nullptr;
static void __fastcall OldTarget(void* node, void*, void* ref) {
	g_oldCalls++;
	g_oldNode = node;
	g_oldRef = ref;
	*reinterpret_cast<void**>(static_cast<char*>(node) + 0xCC) = ref;
}

// the node's virtual at +0x10
static void* __fastcall NiNodeAsFade(void*, void*) { return nullptr; }
static void* __fastcall FadeAsFade(void* self, void*) { return self; }
static DWORD g_vtNi[8], g_vtFade[8];

// as the game's site calls it
typedef void(__thiscall* Site_t)(void* node, void* ref);
static void CallSite(void* node, void* ref) { reinterpret_cast<Site_t>(&Set3DGuardHook)(node, ref); }

// as the site, with ebp set to a made-up frame, as Set3D's frame is when it calls
static DWORD g_frames[64];
static __declspec(naked) void __stdcall CallWithFrame(void* /*node*/, void* /*ref*/, DWORD* /*frame*/) {
	__asm {
		push ebp
		mov ebp, [esp + 16]
		mov ecx, [esp + 8]
		push dword ptr [esp + 12]
		call Set3DGuardHook
		pop ebp
		ret 12
	}
}

// a node inside a buffer: two dwords of a heap block's header before it, 0x100 bytes of node and what lies behind
struct Block { DWORD header[2]; DWORD node[0x108 / 4]; };
static Block g_ni, g_fade;
static DWORD g_ref[0x30 / 4], g_base[0x20 / 4], g_refNoBase[0x30 / 4];

static void MakeNode(Block& b, const DWORD* vtable) {
	b.header[0] = 0x82C76948;
	b.header[1] = 0x000000AC;
	for (int i = 0; i < int(sizeof(b.node) / 4); i++) b.node[i] = 0xA0000000u + DWORD(i);
	b.node[0] = DWORD(reinterpret_cast<ULONG_PTR>(vtable));
	b.node[0xCC / 4] = 0x0102F55C;   // the known dword at +0xCC
}

static bool Has(const char* line, const char* what) { return strstr(line, what) != nullptr; }

int TestGuard() {
	printf("\n== set3d_guard.h (version 37): the guard at Set3D\n");
	g_vtNi[4] = DWORD(reinterpret_cast<ULONG_PTR>(&NiNodeAsFade));
	g_vtFade[4] = DWORD(reinterpret_cast<ULONG_PTR>(&FadeAsFade));
	MakeNode(g_ni, g_vtNi);
	MakeNode(g_fade, g_vtFade);
	g_ref[0] = 0x0102F55C;
	g_ref[guard::kRefFlags / 4] = 0x00200508;
	g_ref[guard::kRefId / 4] = 0xFF0023E5;
	g_ref[guard::kRefBase / 4] = DWORD(reinterpret_cast<ULONG_PTR>(g_base));
	g_base[guard::kFormId / 4] = 0x0000003B;
	reinterpret_cast<BYTE*>(g_base)[guard::kFormType] = 0x20;
	memcpy(g_refNoBase, g_ref, sizeof(g_ref));
	g_refNoBase[guard::kRefBase / 4] = 0;
	g_refNoBase[guard::kRefId / 4] = 0xFF0023F0;

	guard::g_guard.next = DWORD(reinterpret_cast<ULONG_PTR>(&OldTarget));
	guard::g_guard.log = Collect;
	guard::g_guard.on = 1;
	guard::g_guard.logMax = 32;
	guard::Reset();

	// 1. a plain node: +0xCC unchanged, the old target not called, the count 1, one line
	CallSite(g_ni.node, g_ref);
	Ok("a plain node: the dword at +0xCC is unchanged", g_ni.node[0xCC / 4] == 0x0102F55C);
	Ok("a plain node: the old target is not called", g_oldCalls == 0);
	Ok("a plain node: the count is 1, one line", guard::g_guard.plain == 1 && g_lineCount == 1);
	if (g_lineCount >= 1) {
		const char* l = g_lines[0];
		printf("     %s\n", l);
		char want[160];
		_snprintf_s(want, sizeof(want), _TRUNCATE, "ref FF0023E5 at 0x%08X flags 00200508, base 0000003B type 20, node 0x%08X "
			"vtable %08X", DWORD(reinterpret_cast<ULONG_PTR>(g_ref)), DWORD(reinterpret_cast<ULONG_PTR>(g_ni.node)),
			DWORD(reinterpret_cast<ULONG_PTR>(g_vtNi)));
		Ok("the line: the reference's ID, address and flags, the base's ID and type, the node and its vtable",
			strncmp(l, "set3d guard: ", 13) == 0 && Has(l, want));
		Ok("the line: block, the two dwords before the node", Has(l, ", block 82C76948 000000AC, "));
		char behind[200];
		int n = _snprintf_s(behind, sizeof(behind), _TRUNCATE, ", behind");
		for (int i = 0; i < guard::kBehindWords; i++)
			n += _snprintf_s(behind + n, sizeof(behind) - n, _TRUNCATE, " %08X", g_ni.node[0xAC / 4 + i]);
		_snprintf_s(behind + n, sizeof(behind) - n, _TRUNCATE, ", chain ");
		Ok("the line: behind, the 13 dwords from node + 0xAC, the ninth the known one", Has(l, behind) &&
			g_ni.node[0xAC / 4 + 8] == 0x0102F55C);
		char exeName[MAX_PATH], self[MAX_PATH];
		GetModuleFileNameA(nullptr, exeName, MAX_PATH);
		const char* chain = strstr(l, ", chain 0x");
		_snprintf_s(self, sizeof(self), _TRUNCATE, ", thread %u, case 1", GetCurrentThreadId());
		Ok("the line: the chain starts with an address of the exe as it is, the thread and the case at the end",
			chain != nullptr && Has(l, self));
	}

	// 2. a BSFadeNode: the old target called once with that node and reference
	CallSite(g_fade.node, g_ref);
	Ok("a BSFadeNode: the old target is called once with that node and reference",
		g_oldCalls == 1 && g_oldNode == g_fade.node && g_oldRef == g_ref);
	Ok("a BSFadeNode: +0xCC holds the reference, no line, the count stays 1",
		g_fade.node[0xCC / 4] == DWORD(reinterpret_cast<ULONG_PTR>(g_ref)) && g_lineCount == 1 && guard::g_guard.plain == 1);

	// 3. 40 plain nodes with iSet3DGuardLog 32: 32 lines, the count 40
	guard::Reset();
	g_lineCount = 0;
	g_oldCalls = 0;
	for (int i = 0; i < 40; i++) CallSite(g_ni.node, g_ref);
	Ok("40 plain nodes with iSet3DGuardLog 32: 32 lines, the count 40, the old target never called",
		g_lineCount == 32 && guard::g_guard.plain == 40 && g_oldCalls == 0 && g_ni.node[0xCC / 4] == 0x0102F55C);
	Ok("the 32nd line is case 32", g_lineCount >= 32 && Has(g_lines[31], ", case 32"));
	char count[128];
	Ok("the count line: 40 plain nodes, then none while the count stays",
		guard::CountLine(count, sizeof(count)) && strcmp(count, "set3d guard: 40 plain nodes since the start") == 0 &&
		!guard::CountLine(count, sizeof(count)));

	// 4. bSet3DGuard 0: the old target called for a plain node, no line
	guard::Reset();
	g_lineCount = 0;
	g_oldCalls = 0;
	guard::g_guard.on = 0;
	CallSite(g_ni.node, g_ref);
	Ok("bSet3DGuard 0: the old target is called for a plain node, no line, no count",
		g_oldCalls == 1 && g_oldNode == g_ni.node && g_lineCount == 0 && guard::g_guard.plain == 0 &&
		g_ni.node[0xCC / 4] == DWORD(reinterpret_cast<ULONG_PTR>(g_ref)));
	g_ni.node[0xCC / 4] = 0x0102F55C;
	guard::g_guard.on = 1;

	// 5. a reference with base form 0: "base none", no fault
	guard::Reset();
	g_lineCount = 0;
	CallSite(g_ni.node, g_refNoBase);
	Ok("a reference with base 0: a line with \"base none\"", g_lineCount == 1 && Has(g_lines[0], "ref FF0023F0 at ") &&
		Has(g_lines[0], ", base none, node "));

	// 6. a node whose memory behind ends on a page that is not committed: "behind not readable"
	{
		BYTE* mem = static_cast<BYTE*>(VirtualAlloc(nullptr, 0x2000, MEM_RESERVE, PAGE_NOACCESS));
		bool made = mem && VirtualAlloc(mem, 0x1000, MEM_COMMIT, PAGE_READWRITE);
		if (made) {
			DWORD* node = reinterpret_cast<DWORD*>(mem + 0x1000 - 0xC0);   // +0xAC readable, +0xC0 on is not
			node[0] = DWORD(reinterpret_cast<ULONG_PTR>(g_vtNi));
			node[-2] = 0x11111111;
			node[-1] = 0x000000AC;
			guard::Reset();
			g_lineCount = 0;
			CallSite(node, g_ref);
			Ok("a node at a page's end: \"behind not readable\", the block read, no fault", g_lineCount == 1 &&
				Has(g_lines[0], ", block 11111111 000000AC, behind not readable, chain "));
			VirtualFree(mem, 0, MEM_RELEASE);
		}
		else Ok("VirtualAlloc for the page test", false);
	}

	// 7. the chain follows ebp: a made-up chain of frames whose returns are an address of the exe, one of kernel32 and
	// one in no module; then a chain of 20 frames, cut at 12 addresses
	{
		const DWORD inExe = DWORD(reinterpret_cast<ULONG_PTR>(&OldTarget));
		const DWORD inK32 = DWORD(reinterpret_cast<ULONG_PTR>(GetModuleHandleA("kernel32.dll"))) + 0x1000;
		g_frames[0] = DWORD(reinterpret_cast<ULONG_PTR>(&g_frames[2]));
		g_frames[1] = inExe;
		g_frames[2] = DWORD(reinterpret_cast<ULONG_PTR>(&g_frames[4]));
		g_frames[3] = inK32;
		g_frames[4] = 0;   // the end: a caller's frame must lie higher
		g_frames[5] = 0x00000010;
		guard::Reset();
		g_lineCount = 0;
		CallWithFrame(g_ni.node, g_ref, g_frames);
		char lower[guard::kLineBytes];
		strncpy_s(lower, sizeof(lower), g_lineCount ? g_lines[0] : "", _TRUNCATE);
		_strlwr_s(lower, sizeof(lower));
		char want[128];
		_snprintf_s(want, sizeof(want), _TRUNCATE, " 0x%08x kernel32.dll+0x1000 0x00000010(no module), thread ", inExe);
		if (g_lineCount) printf("     %s\n", strstr(g_lines[0], ", chain "));
		Ok("the chain: the hook's return, then the frames' returns: the exe's as it is, kernel32's with its offset, one in no "
			"module", g_lineCount == 1 && strstr(lower, want) != nullptr);
		for (int i = 0; i < 40; i += 2) {
			g_frames[i] = DWORD(reinterpret_cast<ULONG_PTR>(&g_frames[i + 2]));
			g_frames[i + 1] = inExe;
		}
		g_frames[40] = 0;
		g_frames[41] = inExe;
		guard::Reset();
		g_lineCount = 0;
		CallWithFrame(g_ni.node, g_ref, g_frames);
		const char* chain = g_lineCount ? strstr(g_lines[0], ", chain") : nullptr;
		const char* end = chain ? strstr(chain, ", thread ") : nullptr;
		int addrs = 0;
		for (const char* p = chain; p && end && p < end; p++) if (p[0] == ' ' && p[1] == '0' && p[2] == 'x') addrs++;
		Ok("a chain of 21 frames is cut at 12 addresses", addrs == guard::kChainMax);
	}

	guard::Reset();
	guard::g_guard.log = nullptr;
	printf("set3d_guard.h: %d failures\n", g_gf);
	return g_gf;
}
