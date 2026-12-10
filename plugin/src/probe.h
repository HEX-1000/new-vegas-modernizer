// Version 36: the load watch inside the game (docs/feature-plan.md, F7, "The load crash, the watch inside NVCombat").
//
// A watch from outside could not see a write by the game's main thread: no exception of that thread reaches a debugger
// ("The load crash, sitting 3 read", item 2). This one runs in the game's own process, so a vectored exception handler
// gets every exception of every thread.
//
// Windows only and no game types: main.cpp looks up the form and passes addresses; plugin/test/test_probe.cpp runs the
// same code in the host test.
//
// Arm (main.cpp: the first thing at kMessage_PreLoadGame, with [Probe] bLoadWatch 1):
//   - slots 0 to 2 are the addresses the caller gives (the form of sForm, sAddr1, sAddr2); slot 3 is the probe's own
//     dword for the self test. An address that is 0, not a multiple of 4, or whose 4 bytes cannot be read is not armed,
//     and the arming record says why. For each armed slot the record has the 0x68 bytes there;
//   - a table of the loaded modules (base, size, name), so that the handler names an address without a system call
//     that takes a lock;
//   - a vectored exception handler, first in the chain;
//   - in every thread of the process a 4-byte write breakpoint per armed slot (DR0 to DR3, DR7). A helper thread makes
//     the change, each thread suspended for its own change (a thread cannot set its own debug registers reliably);
//   - the self test: the arming thread writes slot 3's dword once, and the handler must have counted one hit of slot 3
//     from that thread. If not, everything is disarmed and "self test FAILED" is written; the load goes on unwatched.
// The handler:
//   - a single step (0x80000004) whose DR6 names an armed slot: a "hit" record, DR6 cleared, execution goes on. At most
//     512 hit records per arming; later hits are only counted;
//   - the first hit of an arming after which the dword of slot 0, 1 or 2 is not a multiple of 4 (a vtable pointer is
//     one): also a minidump NVCombat_probe_<pid>_<arming>.dmp with the memory that the registers and the stack point
//     to. A thread of the probe's own writes it while the hitting thread waits (at most 60 s). Once per arming;
//   - an access violation: a "fault" record for the first four of an arming, and for every one whose eip lies in no
//     module (heap run as code, the 2026-12-06 kind; at most 64). With the load's locals when a frame of the thread
//     returns to 0x0085084B. The exception then goes on unchanged, so CrashLogger and Windows see it as before;
//   - every other exception goes on unchanged with no record.
// Disarm (kMessage_PostLoadGame and the exit messages): the breakpoints cleared in every thread, the handler removed,
// one record with the hits per slot and each slot's value. A thread whose registers could not be cleared keeps the
// handler in place: it then only clears a late breakpoint of the probe's and lets the thread go on.
//
// Records go to NVCombat_probe.log in the given folder, one JSON line each, appended with WriteFile as they are made
// (the file is kept across starts; every record has the process ID). In the handler: no allocation (neither the game's
// heap nor the C runtime's), no call into the game, and a lock of the probe's own.
//
// Two limits: threads made after the arming are not watched; a fault on a stack that cannot be used (sitting 3's kind)
// never reaches the handler, and Windows' dump stands in for it.
#pragma once

#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <tlhelp32.h>
#include <dbghelp.h>
#include <stdio.h>
#include <string.h>

namespace probe {

enum {
	kSlots = 4, kSelfSlot = 3, kHitRecordsMax = 512, kFaultRecordsFirst = 4, kFaultRecordsMax = 64,
	kModulesMax = 512, kThreadsMax = 2048, kStackWords = 96, kFramesMax = 32, kFormBytes = 0x68, kBufferBytes = 0x30,
	kRecent = 16,
};
const DWORD kLoadReturn = 0x0085084B;   // the return address of the call of the load function 0x847DF0
const DWORD kDumpWaitMs = 60000;

// ---- what the caller gives and gets
struct ArmIn {
	bool on;                 // [Probe] bLoadWatch; false: nothing is done at all
	const char* dir;         // the folder for the log and the dump, with a trailing backslash
	const char* why;         // the message that arms, e.g. "PreLoadGame"
	DWORD addr[3];           // slots 0 to 2; 0 = nothing to arm
	char what[3][48];        // what each slot is, e.g. "form FF0023E5", "sAddr1"
	char note[3][64];        // why the caller has no address for a slot (e.g. "FF0023E5 is not in the form map")
};
struct ArmOut {
	int arming;              // 1, 2, ... in this process
	bool armedSlot[kSlots];
	int threadsSeen, threadsSet, threadsFailed;
	bool selfTest;
	char line[512];          // one line for NVCombat.log
};
// One hit or fault as the test reads it back
struct Recent { int slot; DWORD tid, eip, value; bool exeEip; };

// ---- state; all of it static, nothing is allocated after the arming
struct Module { DWORD base, size; char name[40]; };

static Module g_mods[kModulesMax];
static int g_modCount = 0;
static DWORD g_exeBase = 0;

static volatile LONG g_lockOwner = 0;
static int g_lockDepth = 0;

static HANDLE g_file = INVALID_HANDLE_VALUE;
static char g_dir[MAX_PATH] = "";
static PVOID g_handler = nullptr;
static volatile LONG g_active = 0;       // armed: slots are watched
static volatile LONG g_everArmed = 0;    // a late breakpoint of the probe's is cleared even after the disarming
static int g_arming = 0;
static DWORD g_armTick = 0, g_armTid = 0;
static DWORD g_addr[kSlots] = { 0, 0, 0, 0 };
static DWORD g_armedMask = 0;            // bit i: slot i armed
static DWORD g_last[kSlots];             // each slot's value at its last record
static volatile DWORD g_selfDword = 0x50524F42;   // "PROB"
static volatile LONG g_hits[kSlots];
static volatile LONG g_selfHits = 0;     // hits of slot 3 from the arming thread
static LONG g_seq = 0, g_hitRecords = 0, g_faults = 0, g_faultRecords = 0, g_lateHits = 0;
static bool g_dumpTaken = false;
static Recent g_recent[kRecent];
static int g_recentCount = 0;

// the dump thread
typedef BOOL(WINAPI* MiniDumpWriteDump_t)(HANDLE, DWORD, HANDLE, MINIDUMP_TYPE, PMINIDUMP_EXCEPTION_INFORMATION,
	PMINIDUMP_USER_STREAM_INFORMATION, PMINIDUMP_CALLBACK_INFORMATION);
static MiniDumpWriteDump_t g_miniDump = nullptr;
static HANDLE g_dumpReq = nullptr, g_dumpDone = nullptr, g_dumpThread = nullptr;
static volatile LONG g_dumpQuit = 0;
static DWORD g_dumpTid = 0;
static EXCEPTION_POINTERS* g_dumpEp = nullptr;
static volatile LONG g_dumpOk = 0;
static DWORD g_dumpErr = 0;
static char g_dumpPath[MAX_PATH] = "";

// the record being built (under the lock)
static char g_rec[24576];
static int g_len = 0;

// ---- the lock: the owner's thread ID, taken again by the same thread
inline void Lock() {
	LONG me = LONG(GetCurrentThreadId());
	if (g_lockOwner == me) { g_lockDepth++; return; }
	while (InterlockedCompareExchange(&g_lockOwner, me, 0) != 0) Sleep(0);
	g_lockDepth = 1;
}
inline void Unlock() {
	if (--g_lockDepth == 0) InterlockedExchange(&g_lockOwner, 0);
}
inline bool LockedByMe() { return g_lockOwner == LONG(GetCurrentThreadId()); }

// ---- reads that cannot fault: each page committed and readable, and a __try round the copy
inline bool PageReadable(DWORD a) {
	MEMORY_BASIC_INFORMATION mbi;
	if (!VirtualQuery(reinterpret_cast<void*>(static_cast<ULONG_PTR>(a)), &mbi, sizeof(mbi))) return false;
	if (mbi.State != MEM_COMMIT) return false;
	DWORD p = mbi.Protect;
	if (!p || (p & (PAGE_NOACCESS | PAGE_GUARD))) return false;
	return true;
}
inline bool SafeRead(DWORD addr, void* out, DWORD n) {
	if (!n) return true;
	if (addr + n < addr) return false;
	for (DWORD page = addr & ~0xFFFu; page < addr + n; page += 0x1000) {
		if (!PageReadable(page)) return false;
		if (page + 0x1000 < page) break;
	}
	__try { memcpy(out, reinterpret_cast<const void*>(static_cast<ULONG_PTR>(addr)), n); }
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}
inline bool SafeU32(DWORD addr, DWORD& v) { return SafeRead(addr, &v, 4); }

// ---- the module table
inline void TakeModules() {
	g_modCount = 0;
	g_exeBase = DWORD(reinterpret_cast<ULONG_PTR>(GetModuleHandleA(nullptr)));
	HANDLE snap = INVALID_HANDLE_VALUE;
	for (int tries = 0; tries < 5 && snap == INVALID_HANDLE_VALUE; tries++) {
		snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, 0);
		if (snap == INVALID_HANDLE_VALUE) Sleep(1);
	}
	if (snap == INVALID_HANDLE_VALUE) return;
	MODULEENTRY32W me;
	me.dwSize = sizeof(me);
	for (BOOL ok = Module32FirstW(snap, &me); ok && g_modCount < kModulesMax; ok = Module32NextW(snap, &me)) {
		Module& m = g_mods[g_modCount++];
		m.base = DWORD(reinterpret_cast<ULONG_PTR>(me.modBaseAddr));
		m.size = me.modBaseSize;
		int k = 0;
		for (; k < int(sizeof(m.name)) - 1 && me.szModule[k]; k++) {
			wchar_t c = me.szModule[k];
			m.name[k] = (c >= 0x20 && c < 0x7F && c != '"' && c != '\\') ? char(c) : '?';
		}
		m.name[k] = 0;
	}
	CloseHandle(snap);
}
inline int ModuleOf(DWORD a) {
	for (int i = 0; i < g_modCount; i++)
		if (a - g_mods[i].base < g_mods[i].size) return i;
	return -1;
}
inline bool InExe(DWORD a) { int m = ModuleOf(a); return m >= 0 && g_mods[m].base == g_exeBase; }

// ---- the record's text
inline void Put(const char* s) {
	while (*s && g_len < int(sizeof(g_rec)) - 2) g_rec[g_len++] = *s++;
}
inline void PutC(char c) { if (g_len < int(sizeof(g_rec)) - 2) g_rec[g_len++] = c; }
inline void PutHex(DWORD v, int digits = 8) {
	static const char kHex[] = "0123456789ABCDEF";
	for (int i = digits - 1; i >= 0; i--) PutC(kHex[(v >> (4 * i)) & 0xF]);
}
inline void PutDec(unsigned long long v) {
	char t[24];
	int n = 0;
	do { t[n++] = char('0' + v % 10); v /= 10; } while (v && n < 24);
	while (n) PutC(t[--n]);
}
inline void PutInt(long long v) {
	if (v < 0) { PutC('-'); PutDec(static_cast<unsigned long long>(-v)); }
	else PutDec(static_cast<unsigned long long>(v));
}
// a JSON string; backslash and quote escaped, control characters dropped
inline void PutStr(const char* s) {
	PutC('"');
	for (; *s; s++) {
		if (*s == '\\' || *s == '"') { PutC('\\'); PutC(*s); }
		else if (static_cast<unsigned char>(*s) >= 0x20) PutC(*s);
	}
	PutC('"');
}
inline void PutKey(const char* k) { PutC(','); PutStr(k); PutC(':'); }
inline void PutHexStr(DWORD v) { PutC('"'); PutHex(v); PutC('"'); }
// "FalloutNV.exe 0084893A" for the exe, "name+0x1234" for another module; nothing when the address lies in none
inline bool PutWhere(DWORD a) {
	int m = ModuleOf(a);
	if (m < 0) return false;
	Put(g_mods[m].name);
	if (g_mods[m].base == g_exeBase) { PutC(' '); PutHex(a); return true; }
	DWORD off = a - g_mods[m].base;
	int digits = 1;
	while (digits < 8 && (off >> (4 * digits))) digits++;
	Put("+0x");
	PutHex(off, digits);
	return true;
}
inline void PutWhereStr(DWORD a) {
	PutC('"');
	if (!PutWhere(a)) Put("no module");
	PutC('"');
}
// n bytes at addr as two hex digits each, separated by spaces; "unreadable" when they cannot be read
inline void PutBytes(DWORD addr, DWORD n) {
	unsigned char b[64];
	PutC('"');
	if (n > sizeof(b) || !SafeRead(addr, b, n)) Put("unreadable");
	else for (DWORD i = 0; i < n; i++) { if (i) PutC(' '); PutHex(b[i], 2); }
	PutC('"');
}
// n bytes at addr as dwords
inline void PutWords(DWORD addr, DWORD n) {
	DWORD w[64];
	PutC('"');
	if (n / 4 > 64 || !SafeRead(addr, w, n / 4 * 4)) Put("unreadable");
	else for (DWORD i = 0; i < n / 4; i++) { if (i) PutC(' '); PutHex(w[i]); }
	PutC('"');
}
inline void PutClock() {
	SYSTEMTIME t;
	GetLocalTime(&t);
	PutC('"');
	PutDec(t.wYear); PutC('-');
	if (t.wMonth < 10) PutC('0');
	PutDec(t.wMonth); PutC('-');
	if (t.wDay < 10) PutC('0');
	PutDec(t.wDay); PutC(' ');
	if (t.wHour < 10) PutC('0');
	PutDec(t.wHour); PutC(':');
	if (t.wMinute < 10) PutC('0');
	PutDec(t.wMinute); PutC(':');
	if (t.wSecond < 10) PutC('0');
	PutDec(t.wSecond); PutC('.');
	if (t.wMilliseconds < 100) PutC('0');
	if (t.wMilliseconds < 10) PutC('0');
	PutDec(t.wMilliseconds);
	PutC('"');
}
// starts a record: {"rec":"<kind>","pid":..,"arming":..,"clock":"..","ms":..
inline void Begin(const char* kind) {
	g_len = 0;
	Put("{\"rec\":");
	PutStr(kind);
	PutKey("pid"); PutDec(GetCurrentProcessId());
	PutKey("arming"); PutDec(unsigned(g_arming));
	PutKey("clock"); PutClock();
	PutKey("ms"); PutDec(GetTickCount() - g_armTick);
}
inline void End() {
	PutC('}');
	g_rec[g_len++] = '\r';
	g_rec[g_len++] = '\n';
	if (g_file != INVALID_HANDLE_VALUE) {
		DWORD done = 0;
		WriteFile(g_file, g_rec, DWORD(g_len), &done, nullptr);
	}
	g_len = 0;
}

// ---- the parts of a hit or fault record
inline void PutRegs(const CONTEXT* c) {
	PutKey("regs");
	Put("{\"eax\":"); PutHexStr(c->Eax);
	PutKey("ebx"); PutHexStr(c->Ebx);
	PutKey("ecx"); PutHexStr(c->Ecx);
	PutKey("edx"); PutHexStr(c->Edx);
	PutKey("esi"); PutHexStr(c->Esi);
	PutKey("edi"); PutHexStr(c->Edi);
	PutKey("ebp"); PutHexStr(c->Ebp);
	PutKey("esp"); PutHexStr(c->Esp);
	PutKey("eip"); PutHexStr(c->Eip);
	PutKey("eflags"); PutHexStr(c->EFlags);
	PutC('}');
}
inline void PutCode(DWORD eip) {
	PutKey("eip"); PutHexStr(eip);
	PutKey("eip_in"); PutWhereStr(eip);
	PutKey("bytes_before_eip"); PutBytes(eip - 16, 16);
	PutKey("bytes_at_eip"); PutBytes(eip, 16);
}
// 96 dwords from esp: "VALUE" or "VALUE module+off"
inline void PutStack(DWORD esp) {
	PutKey("stack_at"); PutHexStr(esp);
	PutKey("stack");
	PutC('[');
	for (int i = 0; i < kStackWords; i++) {
		if (i) PutC(',');
		DWORD v;
		PutC('"');
		if (!SafeU32(esp + 4 * i, v)) Put("--------");
		else {
			PutHex(v);
			if (ModuleOf(v) >= 0) { PutC(' '); PutWhere(v); }
		}
		PutC('"');
	}
	PutC(']');
}
// the ebp chain: "RETURN module+off" per frame, up to 32
inline void PutFrames(DWORD ebp) {
	PutKey("frames");
	PutC('[');
	for (int i = 0; i < kFramesMax; i++) {
		DWORD next, ret;
		if (!SafeU32(ebp, next) || !SafeU32(ebp + 4, ret)) break;
		if (i) PutC(',');
		PutC('"');
		PutHex(ret);
		if (ModuleOf(ret) >= 0) { PutC(' '); PutWhere(ret); }
		PutC('"');
		if (!next || next <= ebp) break;
		ebp = next;
	}
	PutC(']');
}

// ---- the load's frame (tools/mdmp_loadframe.py reads the same): the frame whose [frame+4] is 0x0085084B, on the
// ebp chain first, then by a scan of the stack between lo and hi
struct LoadLocals {
	DWORD frame; const char* how;
	DWORD index, count, buffer, form, formId, type, lastRef, arg; BYTE mismatch;
	bool okIndex, okCount, okBuffer, okForm, okFormId, okType, okLastRef, okArg, okMismatch;
};
inline bool FindLoadFrame(DWORD ebp, DWORD lo, DWORD hi, DWORD& frame, const char*& how) {
	DWORD f = ebp;
	for (int i = 0; i < 64; i++) {
		DWORD ret, next;
		if (!SafeU32(f + 4, ret)) break;
		if (ret == kLoadReturn) { frame = f; how = "the ebp chain"; return true; }
		if (!SafeU32(f, next) || !next || next <= f) break;
		f = next;
	}
	static DWORD chunk[1024];   // static: the faulting thread's stack may be nearly used up (only used under the lock)
	for (DWORD a = lo & ~0xFFFu; a < hi; a += sizeof(chunk)) {
		DWORD n = sizeof(chunk);
		if (a + n > hi) n = (hi - a) & ~3u;
		if (!n || !SafeRead(a, chunk, n)) continue;
		for (DWORD k = 0; k < n / 4; k++) {
			if (a + 4 * k < lo) continue;
			if (chunk[k] == kLoadReturn) { frame = a + 4 * k - 4; how = "a scan of the stack"; return true; }
		}
	}
	return false;
}
inline void ReadLoadLocals(DWORD frame, LoadLocals& l) {
	l.frame = frame;
	l.okIndex = SafeU32(frame - 0x3F0, l.index);
	l.okCount = SafeU32(frame - 0x290, l.count);
	l.okBuffer = SafeU32(frame - 0x3F8, l.buffer);
	l.okForm = SafeU32(frame - 0x3F4, l.form);
	l.okFormId = SafeU32(frame - 0x3FC, l.formId);
	l.okType = SafeU32(frame - 0x404, l.type);
	l.okLastRef = SafeU32(frame - 0x408, l.lastRef);
	l.okArg = SafeU32(frame + 8, l.arg);
	l.okMismatch = SafeRead(frame - 0x3FD, &l.mismatch, 1);
}
inline void PutOpt(const char* key, bool ok, DWORD v) {
	PutKey(key);
	if (ok) PutHexStr(v);
	else Put("null");
}
inline void PutLoadFrame(DWORD ebp, DWORD lo, DWORD hi) {
	PutKey("load_frame");
	DWORD frame = 0;
	const char* how = nullptr;
	if (!FindLoadFrame(ebp, lo, hi, frame, how)) { Put("null"); return; }
	LoadLocals l;
	ReadLoadLocals(frame, l);
	Put("{\"frame\":"); PutHexStr(frame);
	PutKey("how"); PutStr(how);
	PutKey("index"); if (l.okIndex) PutDec(l.index); else Put("null");
	PutKey("count"); if (l.okCount) PutDec(l.count); else Put("null");
	PutOpt("form_id", l.okFormId, l.formId);
	PutOpt("type", l.okType, l.type);
	PutOpt("form", l.okForm, l.form);
	PutOpt("buffer", l.okBuffer, l.buffer);
	PutOpt("last_ref", l.okLastRef, l.lastRef);
	PutOpt("mismatch", l.okMismatch, l.mismatch);
	PutOpt("arg", l.okArg, l.arg);
	PutKey("form_bytes"); if (l.okForm) PutWords(l.form, kFormBytes); else Put("null");
	PutKey("buffer_bytes"); if (l.okBuffer) PutWords(l.buffer, kBufferBytes); else Put("null");
	PutC('}');
}

inline void Remember(int slot, DWORD eip, DWORD value) {
	if (g_recentCount >= kRecent) return;
	Recent& r = g_recent[g_recentCount++];
	r.slot = slot;
	r.tid = GetCurrentThreadId();
	r.eip = eip;
	r.value = value;
	r.exeEip = InExe(eip);
}

// ---- the dump thread: writes the minidump while the hitting thread waits
inline DWORD WINAPI DumpThread(void*) {
	for (;;) {
		WaitForSingleObject(g_dumpReq, INFINITE);
		if (g_dumpQuit) break;
		LONG ok = 0;
		DWORD err = 0;
		HANDLE f = CreateFileA(g_dumpPath, GENERIC_WRITE, FILE_SHARE_READ, nullptr, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
		if (f == INVALID_HANDLE_VALUE) err = GetLastError();
		else {
			MINIDUMP_EXCEPTION_INFORMATION mei;
			mei.ThreadId = g_dumpTid;
			mei.ExceptionPointers = g_dumpEp;
			mei.ClientPointers = FALSE;
			MINIDUMP_TYPE type = MINIDUMP_TYPE(MiniDumpWithIndirectlyReferencedMemory | MiniDumpWithThreadInfo |
				MiniDumpWithUnloadedModules);
			ok = g_miniDump && g_miniDump(GetCurrentProcess(), GetCurrentProcessId(), f, type, &mei, nullptr, nullptr) ? 1 : 0;
			if (!ok) err = g_miniDump ? GetLastError() : ERROR_PROC_NOT_FOUND;
			CloseHandle(f);
		}
		g_dumpErr = err;
		InterlockedExchange(&g_dumpOk, ok);
		SetEvent(g_dumpDone);
	}
	return 0;
}
inline bool StartDumpThread() {
	if (!g_miniDump) {
		HMODULE dh = LoadLibraryA("dbghelp.dll");
		if (dh) g_miniDump = reinterpret_cast<MiniDumpWriteDump_t>(GetProcAddress(dh, "MiniDumpWriteDump"));
	}
	g_dumpQuit = 0;
	g_dumpReq = CreateEventA(nullptr, FALSE, FALSE, nullptr);
	g_dumpDone = CreateEventA(nullptr, FALSE, FALSE, nullptr);
	if (g_dumpReq && g_dumpDone) g_dumpThread = CreateThread(nullptr, 0, DumpThread, nullptr, 0, nullptr);
	return g_dumpThread != nullptr;
}
inline void StopDumpThread() {
	if (g_dumpThread) {
		InterlockedExchange(&g_dumpQuit, 1);
		SetEvent(g_dumpReq);
		WaitForSingleObject(g_dumpThread, 5000);
		CloseHandle(g_dumpThread);
		g_dumpThread = nullptr;
	}
	if (g_dumpReq) { CloseHandle(g_dumpReq); g_dumpReq = nullptr; }
	if (g_dumpDone) { CloseHandle(g_dumpDone); g_dumpDone = nullptr; }
}
// in the handler, under the lock
inline void TakeDump(EXCEPTION_POINTERS* ep, LONG seq) {
	DWORD t0 = GetTickCount();
	bool ok = false;
	DWORD err = 0;
	if (g_dumpThread) {
		g_dumpTid = GetCurrentThreadId();
		g_dumpEp = ep;
		ResetEvent(g_dumpDone);
		SetEvent(g_dumpReq);
		DWORD w = WaitForSingleObject(g_dumpDone, kDumpWaitMs);
		ok = w == WAIT_OBJECT_0 && g_dumpOk;
		err = w == WAIT_OBJECT_0 ? g_dumpErr : WAIT_TIMEOUT;
	} else err = ERROR_INVALID_HANDLE;
	Begin("dump");
	PutKey("seq"); PutDec(unsigned(seq));
	PutKey("tid"); PutDec(GetCurrentThreadId());
	PutKey("path"); PutStr(g_dumpPath);
	PutKey("ok"); Put(ok ? "true" : "false");
	PutKey("error"); PutDec(err);
	PutKey("ms_taken"); PutDec(GetTickCount() - t0);
	End();
}

// ---- the handler
inline LONG CALLBACK Handler(EXCEPTION_POINTERS* ep) {
	if (LockedByMe()) return EXCEPTION_CONTINUE_SEARCH;   // an exception inside the probe's own reads
	const EXCEPTION_RECORD* er = ep->ExceptionRecord;
	CONTEXT* c = ep->ContextRecord;
	if (er->ExceptionCode == EXCEPTION_SINGLE_STEP) {
		DWORD bits = c->Dr6 & 0xF;
		if (!g_active) {
			// a breakpoint of the probe's left in a thread after the disarming: cleared here, the thread goes on
			if (!g_everArmed || !bits || (c->Dr7 & 0xFF) == 0) return EXCEPTION_CONTINUE_SEARCH;
			c->Dr0 = c->Dr1 = c->Dr2 = c->Dr3 = 0;
			c->Dr7 = 0;
			c->Dr6 = 0;
			InterlockedIncrement(&g_lateHits);
			return EXCEPTION_CONTINUE_EXECUTION;
		}
		bits &= g_armedMask;
		if (!bits) return EXCEPTION_CONTINUE_SEARCH;
		Lock();
		for (int s = 0; s < kSlots; s++) {
			if (!(bits & (1u << s))) continue;
			InterlockedIncrement(&g_hits[s]);
			LONG seq = ++g_seq;
			DWORD now = 0;
			bool read = SafeU32(g_addr[s], now);
			DWORD before = g_last[s];
			g_last[s] = now;
			if (s == kSelfSlot && GetCurrentThreadId() == g_armTid) InterlockedIncrement(&g_selfHits);
			Remember(s, c->Eip, now);
			if (g_hitRecords < kHitRecordsMax) {
				g_hitRecords++;
				Begin("hit");
				PutKey("seq"); PutDec(unsigned(seq));
				PutKey("tid"); PutDec(GetCurrentThreadId());
				PutKey("slot"); PutDec(unsigned(s));
				PutKey("addr"); PutHexStr(g_addr[s]);
				PutKey("value"); if (read) PutHexStr(now); else Put("null");
				PutKey("before"); PutHexStr(before);
				PutKey("dr6"); PutHexStr(c->Dr6);
				PutCode(c->Eip);
				PutRegs(c);
				PutStack(c->Esp);
				PutFrames(c->Ebp);
				End();
			}
			if (s < kSelfSlot && read && (now & 3) && !g_dumpTaken) {
				g_dumpTaken = true;
				TakeDump(ep, seq);
			}
		}
		c->Dr6 = 0;
		Unlock();
		return EXCEPTION_CONTINUE_EXECUTION;
	}
	if (er->ExceptionCode == EXCEPTION_ACCESS_VIOLATION && g_active) {
		LONG n = InterlockedIncrement(&g_faults);
		bool noModule = ModuleOf(c->Eip) < 0;
		if (n > kFaultRecordsFirst && !(noModule && g_faultRecords < kFaultRecordsMax)) return EXCEPTION_CONTINUE_SEARCH;
		Lock();
		g_faultRecords++;
		Remember(-1, c->Eip, 0);
		NT_TIB* tib = reinterpret_cast<NT_TIB*>(NtCurrentTeb());
		DWORD lo = DWORD(reinterpret_cast<ULONG_PTR>(tib->StackLimit));
		DWORD hi = DWORD(reinterpret_cast<ULONG_PTR>(tib->StackBase));
		Begin("fault");
		PutKey("n"); PutDec(unsigned(n));
		PutKey("seq"); PutDec(unsigned(++g_seq));
		PutKey("tid"); PutDec(GetCurrentThreadId());
		PutKey("code"); PutHexStr(er->ExceptionCode);
		PutKey("address"); PutHexStr(DWORD(reinterpret_cast<ULONG_PTR>(er->ExceptionAddress)));
		PutKey("params");
		PutC('[');
		for (DWORD i = 0; i < er->NumberParameters && i < EXCEPTION_MAXIMUM_PARAMETERS; i++) {
			if (i) PutC(',');
			PutHexStr(DWORD(er->ExceptionInformation[i]));
		}
		PutC(']');
		PutKey("dr");
		Put("{\"dr0\":"); PutHexStr(c->Dr0);
		PutKey("dr1"); PutHexStr(c->Dr1);
		PutKey("dr2"); PutHexStr(c->Dr2);
		PutKey("dr3"); PutHexStr(c->Dr3);
		PutKey("dr6"); PutHexStr(c->Dr6);
		PutKey("dr7"); PutHexStr(c->Dr7);
		PutC('}');
		PutKey("stack_lo"); PutHexStr(lo);
		PutKey("stack_hi"); PutHexStr(hi);
		PutCode(c->Eip);
		PutRegs(c);
		PutStack(c->Esp);
		PutFrames(c->Ebp);
		PutLoadFrame(c->Ebp, lo, hi);
		End();
		Unlock();
		return EXCEPTION_CONTINUE_SEARCH;
	}
	return EXCEPTION_CONTINUE_SEARCH;
}

// ---- the breakpoints in every thread, set or cleared by a helper thread
struct Apply {
	bool set;
	DWORD dr[4], dr7;
	int seen, done, failed, hadDr7;
	DWORD firstError;
};
static DWORD g_tids[kThreadsMax];

inline DWORD WINAPI ApplyThread(void* p) {
	Apply& a = *static_cast<Apply*>(p);
	DWORD me = GetCurrentThreadId(), pid = GetCurrentProcessId();
	int n = 0;
	// the IDs first: the snapshot allocates, and nothing may allocate while a thread is suspended
	HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0);
	if (snap != INVALID_HANDLE_VALUE) {
		THREADENTRY32 te;
		te.dwSize = sizeof(te);
		for (BOOL ok = Thread32First(snap, &te); ok && n < kThreadsMax; ok = Thread32Next(snap, &te))
			if (te.th32OwnerProcessID == pid && te.th32ThreadID != me) g_tids[n++] = te.th32ThreadID;
		CloseHandle(snap);
	} else a.firstError = GetLastError();
	Lock();
	a.seen = n;
	for (int i = 0; i < n; i++) {
		HANDLE h = OpenThread(THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_SET_CONTEXT, FALSE, g_tids[i]);
		if (!h) {
			DWORD e = GetLastError();
			if (e != ERROR_INVALID_PARAMETER) { a.failed++; if (!a.firstError) a.firstError = e; }
			else a.seen--;   // the thread ended after the snapshot
			continue;
		}
		bool ok = false;
		if (SuspendThread(h) != DWORD(-1)) {
			CONTEXT ctx;
			memset(&ctx, 0, sizeof(ctx));
			ctx.ContextFlags = CONTEXT_DEBUG_REGISTERS;
			if (GetThreadContext(h, &ctx)) {
				if (a.set && (ctx.Dr7 & 0xFF)) a.hadDr7++;
				ctx.Dr0 = a.dr[0];
				ctx.Dr1 = a.dr[1];
				ctx.Dr2 = a.dr[2];
				ctx.Dr3 = a.dr[3];
				ctx.Dr6 = 0;
				ctx.Dr7 = a.dr7;
				ctx.ContextFlags = CONTEXT_DEBUG_REGISTERS;
				ok = SetThreadContext(h, &ctx) != 0;
			}
			if (!ok && !a.firstError) a.firstError = GetLastError();
			ResumeThread(h);
		} else if (!a.firstError) a.firstError = GetLastError();
		CloseHandle(h);
		if (ok) a.done++;
		else a.failed++;
	}
	Unlock();
	return 0;
}
inline bool RunApply(Apply& a) {
	HANDLE t = CreateThread(nullptr, 0, ApplyThread, &a, 0, nullptr);
	if (!t) { a.firstError = GetLastError(); return false; }
	DWORD w = WaitForSingleObject(t, 30000);
	CloseHandle(t);
	return w == WAIT_OBJECT_0;
}

// ---- the log file, opened once per process
inline bool OpenLog(const char* dir) {
	if (g_file != INVALID_HANDLE_VALUE) return true;
	strncpy_s(g_dir, MAX_PATH, dir, _TRUNCATE);
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sNVCombat_probe.log", g_dir);
	g_file = CreateFileA(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, nullptr,
		OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
	return g_file != INVALID_HANDLE_VALUE;
}

inline bool Active() { return g_active != 0; }
inline bool HandlerInstalled() { return g_handler != nullptr; }
inline LONG Hits(int slot) { return g_hits[slot]; }
inline LONG FaultRecords() { return g_faultRecords; }
inline LONG LateHits() { return g_lateHits; }
inline bool DumpTaken() { return g_dumpTaken; }
inline const char* DumpPath() { return g_dumpPath; }
inline int RecentCount() { return g_recentCount; }
inline const Recent& RecentAt(int i) { return g_recent[i]; }

// The disarming. `line` gets one line for NVCombat.log (may be null). Nothing is done when not armed.
inline void Disarm(const char* why, char* line, size_t size) {
	if (line && size) line[0] = 0;
	if (!g_active) return;
	Apply a;
	memset(&a, 0, sizeof(a));
	a.set = false;
	bool ran = RunApply(a);
	InterlockedExchange(&g_active, 0);
	Lock();
	Begin("disarm");
	PutKey("why"); PutStr(why);
	PutKey("text"); PutStr("disarmed");
	PutKey("threads_seen"); PutDec(unsigned(a.seen));
	PutKey("threads_cleared"); PutDec(unsigned(a.done));
	PutKey("threads_failed"); PutDec(unsigned(a.failed));
	PutKey("helper"); Put(ran ? "true" : "false");
	PutKey("hits");
	PutC('[');
	for (int s = 0; s < kSlots; s++) { if (s) PutC(','); PutDec(unsigned(g_hits[s])); }
	PutC(']');
	PutKey("hit_records"); PutDec(unsigned(g_hitRecords));
	PutKey("faults"); PutDec(unsigned(g_faults));
	PutKey("fault_records"); PutDec(unsigned(g_faultRecords));
	PutKey("values");
	PutC('[');
	for (int s = 0; s < kSlots; s++) {
		if (s) PutC(',');
		DWORD v;
		if ((g_armedMask & (1u << s)) && SafeU32(g_addr[s], v)) PutHexStr(v);
		else Put("null");
	}
	PutC(']');
	PutKey("dump"); Put(g_dumpTaken ? "true" : "false");
	End();
	Unlock();
	bool keep = !ran || a.failed > 0;
	if (!keep && g_handler) {
		RemoveVectoredExceptionHandler(g_handler);
		g_handler = nullptr;
	}
	StopDumpThread();
	if (line && size)
		_snprintf_s(line, size, _TRUNCATE, "probe: arming %d disarmed (%s): threads %d cleared, %d failed%s; hits %ld %ld %ld %ld; %ld faults; "
			"dump %s", g_arming, why, a.done, a.failed, keep ? " (the handler stays, only to clear a late breakpoint)" : "",
			g_hits[0], g_hits[1], g_hits[2], g_hits[3], g_faults, g_dumpTaken ? g_dumpPath : "none");
}

// The arming. False when nothing is watched (off, or the self test failed). `out.line` is for NVCombat.log.
inline bool Arm(const ArmIn& in, ArmOut& out) {
	memset(&out, 0, sizeof(out));
	if (!in.on) return false;
	if (g_active) {
		char l[512];
		Disarm("a new arming before the disarming", l, sizeof(l));
	}
	OpenLog(in.dir);
	TakeModules();
	g_arming++;
	out.arming = g_arming;
	g_armTick = GetTickCount();
	g_armTid = GetCurrentThreadId();
	g_seq = g_hitRecords = g_faults = g_faultRecords = 0;
	g_selfHits = 0;
	g_dumpTaken = false;
	g_recentCount = 0;
	_snprintf_s(g_dumpPath, MAX_PATH, _TRUNCATE, "%sNVCombat_probe_%lu_%d.dmp", g_dir, GetCurrentProcessId(), g_arming);
	const char* why[kSlots] = { nullptr, nullptr, nullptr, nullptr };
	g_armedMask = 0;
	for (int s = 0; s < kSlots; s++) {
		g_hits[s] = 0;
		g_addr[s] = s == kSelfSlot ? DWORD(reinterpret_cast<ULONG_PTR>(&g_selfDword)) : in.addr[s];
		DWORD v = 0;
		if (s < kSelfSlot && !g_addr[s]) why[s] = in.note[s][0] ? in.note[s] : "no address";
		else if (g_addr[s] & 3) why[s] = "not a multiple of 4";
		else if (!SafeU32(g_addr[s], v)) why[s] = "its 4 bytes cannot be read";
		else { g_armedMask |= 1u << s; g_last[s] = v; out.armedSlot[s] = true; }
	}
	bool dumpReady = StartDumpThread();
	if (!g_handler) g_handler = AddVectoredExceptionHandler(1, Handler);
	Apply a;
	memset(&a, 0, sizeof(a));
	a.set = true;
	for (int s = 0; s < kSlots; s++) {
		if (!(g_armedMask & (1u << s))) continue;
		a.dr[s] = g_addr[s];
		a.dr7 |= (1u << (2 * s)) | (0xDu << (16 + 4 * s));   // Ls; RW 01 (write), LEN 11 (4 bytes)
	}
	InterlockedExchange(&g_everArmed, 1);
	InterlockedExchange(&g_active, g_handler ? 1 : 0);
	bool ran = g_handler && RunApply(a);
	out.threadsSeen = a.seen;
	out.threadsSet = a.done;
	out.threadsFailed = a.failed;

	Lock();
	Begin("arm");
	PutKey("why"); PutStr(in.why ? in.why : "");
	PutKey("text"); PutStr("armed");
	PutKey("tid"); PutDec(g_armTid);
	PutKey("handler"); Put(g_handler ? "true" : "false");
	PutKey("helper"); Put(ran ? "true" : "false");
	PutKey("threads_seen"); PutDec(unsigned(a.seen));
	PutKey("threads_set"); PutDec(unsigned(a.done));
	PutKey("threads_failed"); PutDec(unsigned(a.failed));
	PutKey("threads_with_dr7_before"); PutDec(unsigned(a.hadDr7));
	PutKey("first_error"); PutDec(a.firstError);
	PutKey("dr7"); PutHexStr(a.dr7);
	PutKey("modules"); PutDec(unsigned(g_modCount));
	PutKey("dump_thread"); Put(dumpReady ? "true" : "false");
	PutKey("dbghelp"); Put(g_miniDump ? "true" : "false");
	PutKey("slots");
	PutC('[');
	for (int s = 0; s < kSlots; s++) {
		if (s) PutC(',');
		Put("{\"slot\":"); PutDec(unsigned(s));
		PutKey("what"); PutStr(s == kSelfSlot ? "the self test's dword" : in.what[s]);
		PutKey("addr"); PutHexStr(g_addr[s]);
		PutKey("armed"); Put(g_armedMask & (1u << s) ? "true" : "false");
		if (why[s]) { PutKey("why"); PutStr(why[s]); }
		else { PutKey("bytes"); PutWords(g_addr[s], s == kSelfSlot ? 4 : kFormBytes); }
		PutC('}');
	}
	PutC(']');
	End();
	Unlock();

	// the self test: one write by this thread, one hit of slot 3 from it
	if (g_active) g_selfDword = g_selfDword + 1;
	out.selfTest = g_active && g_selfHits == 1 && ran && a.done > 0;
	Lock();
	Begin("selftest");
	PutKey("text"); PutStr(out.selfTest ? "self test passed" : "self test FAILED");
	PutKey("hits_from_this_thread"); PutDec(unsigned(g_selfHits));
	PutKey("hits_of_slot_3"); PutDec(unsigned(g_hits[kSelfSlot]));
	End();
	Unlock();

	char slots[320];
	slots[0] = 0;
	for (int s = 0; s < kSelfSlot; s++) {
		char one[100];
		if (g_armedMask & (1u << s)) _snprintf_s(one, sizeof(one), _TRUNCATE, "%s%s at %08lX", s ? "; " : "", in.what[s], g_addr[s]);
		else _snprintf_s(one, sizeof(one), _TRUNCATE, "%s%s not armed (%s)", s ? "; " : "", in.what[s][0] ? in.what[s] : "(none)",
			why[s] ? why[s] : "?");
		strcat_s(slots, sizeof(slots), one);
	}
	_snprintf_s(out.line, sizeof(out.line), _TRUNCATE, "probe: arming %d (%s): %s; threads %d set, %d failed; self test %s", g_arming,
		in.why ? in.why : "", slots, a.done, a.failed, out.selfTest ? "passed" : "FAILED");
	if (!out.selfTest) {
		char l[512];
		Disarm("the self test failed", l, sizeof(l));
		return false;
	}
	return true;
}

} // namespace probe
