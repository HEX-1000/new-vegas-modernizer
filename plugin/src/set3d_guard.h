// Version 37: the guard at Set3D (docs/feature-plan.md, F7, "The load crash, the guard at Set3D").
//
// TESObjectREFR::Set3D (0x5702E0) stores the reference's address in its root node's field +0xCC at 0x570D97, a call of
// 0x56C7D0 ([this + 0xCC] = argument). The field belongs to BSFadeNode (0xE4 bytes); Set3D does not test the node's
// class. A plain NiNode ends at +0xAC, so for a reference whose root is a NiNode the write lands 0x20 bytes behind the
// node's end, in the next heap block ("The load crash, sitting 5 read", items 2 and 3). The engine's other callers of
// 0x56C7D0 first call the node's virtual at vtable +0x10, which returns the node for a BSFadeNode and 0 for a NiNode.
//
// The guard replaces the call at 0x570D97 (main.cpp patches it with Chain):
//   - [Fix] bSet3DGuard 0: the old target is called at once, whatever the node is (version 36's behaviour);
//   - otherwise the node's virtual at +0x10 is called. Not 0: the old target is called with the same node and reference.
//     0: the old target is not called, the case is counted, and while the count is at most iSet3DGuardLog one line is
//     written: the reference, its base, the node, the two dwords before the node (a heap block's header), the 13 dwords
//     from node + 0xAC (what the write would have hit is at + 0xCC, the ninth), and the call chain: the return address
//     of the hooked call (0x00570D9C in the game), then the ebp chain from Set3D's frame.
//
// Set3D may run on another thread than the main one: the hook uses only its own stack for the line, reads memory only
// after VirtualQuery found the pages committed and readable (inside a __try), and takes nothing from the game's heap.
// The line goes to the function in g_guard.log (main.cpp: Log, which writes one fwrite per line under the C runtime's
// lock of the stream).
//
// Windows only and no game types; plugin/test/test_guard.cpp runs the same code in the host test.
#pragma once

#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <stdio.h>
#include <string.h>

namespace guard {

const DWORD kSite = 0x00570D97;          // call 0x56C7D0 in Set3D: E8 34 BA FF FF
const DWORD kSetFadeRef = 0x0056C7D0;    // [this + 0xCC] = argument; thiscall, one argument, the callee removes it
const DWORD kSiteReturn = 0x00570D9C;
const DWORD kVirtAsFade = 0x10;          // the node's virtual: the node for a BSFadeNode, 0 for a NiNode
const DWORD kNiNodeSize = 0xAC;
const DWORD kRefFlags = 0x08, kRefId = 0x0C, kRefBase = 0x20, kFormType = 0x04, kFormId = 0x0C;
enum { kBehindWords = 13, kChainMax = 12, kLineBytes = 1024 };

typedef void(__thiscall* SetFadeRef_t)(void* node, void* ref);
typedef void*(__thiscall* AsFade_t)(void* node);
typedef void (*LineFn)(const char* line);

struct State {
	volatile LONG on;        // [Fix] bSet3DGuard
	volatile LONG logMax;    // [Fix] iSet3DGuardLog
	DWORD next;              // the old target of the call (0x56C7D0, or another plugin's hook)
	volatile LONG plain;     // plain nodes since the start
	volatile LONG passed;    // calls passed on
	volatile LONG lines;     // lines written
	LONG reported;           // `plain` at the last count line
	DWORD exeBase, exeEnd;   // the exe's image, for the chain's names
	LineFn log;
};
static State g_guard = { 1, 32, 0, 0, 0, 0, 0, 0, 0, nullptr };

// ---- reads that cannot fault (as probe.h's): each page committed and readable, and a __try round the copy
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

// ---- the line, built on the caller's stack
struct Text {
	char buf[kLineBytes];
	int len;
	void Add(const char* fmt, ...) {
		if (len >= kLineBytes - 1) return;
		va_list args;
		va_start(args, fmt);
		int n = _vsnprintf_s(buf + len, kLineBytes - len, _TRUNCATE, fmt, args);
		va_end(args);
		len = n < 0 ? int(strlen(buf)) : len + n;
	}
};

inline void TakeExe() {
	if (g_guard.exeBase) return;
	HMODULE exe = GetModuleHandleA(nullptr);
	DWORD base = DWORD(reinterpret_cast<ULONG_PTR>(exe));
	DWORD size = 0;
	IMAGE_DOS_HEADER dos;
	IMAGE_NT_HEADERS32 nt;
	if (SafeRead(base, &dos, sizeof(dos)) && dos.e_magic == IMAGE_DOS_SIGNATURE &&
		SafeRead(base + DWORD(dos.e_lfanew), &nt, sizeof(nt)) && nt.Signature == IMAGE_NT_SIGNATURE)
		size = nt.OptionalHeader.SizeOfImage;
	g_guard.exeEnd = base + size;
	g_guard.exeBase = base;
}

// An address of the exe as it is; else its module and the offset, or "(no module)"
inline void AddWhere(Text& t, DWORD a) {
	if (a >= g_guard.exeBase && a < g_guard.exeEnd) { t.Add(" 0x%08X", a); return; }
	HMODULE mod = nullptr;
	if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
		reinterpret_cast<LPCSTR>(static_cast<ULONG_PTR>(a)), &mod) && mod) {
		char path[MAX_PATH];
		if (GetModuleFileNameA(mod, path, MAX_PATH)) {
			const char* slash = strrchr(path, '\\');
			t.Add(" %s+0x%X", slash ? slash + 1 : path, a - DWORD(reinterpret_cast<ULONG_PTR>(mod)));
			return;
		}
	}
	t.Add(" 0x%08X(no module)", a);
}

inline void AddWords(Text& t, DWORD addr, int n) {
	DWORD w[kBehindWords];
	if (n > kBehindWords || !SafeRead(addr, w, DWORD(n) * 4)) { t.Add("not readable"); return; }
	for (int i = 0; i < n; i++) t.Add(i ? " %08X" : "%08X", w[i]);
}

// One line for a plain node; `ret` is the hooked call's return address, `ebp` the caller's (Set3D's) frame
inline void WriteLine(DWORD node, DWORD ref, DWORD ret, DWORD ebp, LONG count) {
	TakeExe();
	Text t;
	t.len = 0;
	t.buf[0] = 0;
	t.Add("set3d guard: ");
	DWORD id = 0, flags = 0, base = 0, vtable = 0;
	if (SafeU32(ref + kRefId, id) && SafeU32(ref + kRefFlags, flags) && SafeU32(ref + kRefBase, base)) {
		t.Add("ref %08X at 0x%08X flags %08X, ", id, ref, flags);
		DWORD baseId = 0;
		BYTE type = 0;
		if (!base) t.Add("base none");
		else if (SafeU32(base + kFormId, baseId) && SafeRead(base + kFormType, &type, 1))
			t.Add("base %08X type %02X", baseId, type);
		else t.Add("base at 0x%08X not readable", base);
	}
	else t.Add("ref at 0x%08X not readable, base not read", ref);
	if (SafeU32(node, vtable)) t.Add(", node 0x%08X vtable %08X", node, vtable);
	else t.Add(", node 0x%08X vtable not readable", node);
	t.Add(", block ");
	AddWords(t, node - 8, 2);
	t.Add(", behind ");
	AddWords(t, node + kNiNodeSize, kBehindWords);
	t.Add(", chain");
	AddWhere(t, ret);
	DWORD frame = ebp;
	for (int i = 1; i < kChainMax; i++) {
		DWORD pair[2];
		if (!frame || (frame & 3) || !SafeRead(frame, pair, 8)) break;
		if (!pair[1]) break;
		AddWhere(t, pair[1]);
		if (pair[0] <= frame) break;   // the stack grows down: a caller's frame lies higher
		frame = pair[0];
	}
	t.Add(", thread %u, case %ld", GetCurrentThreadId(), count);
	if (g_guard.log) g_guard.log(t.buf);
}

// The hooked call's work. stdcall: the naked stub below pushes the four values.
inline void __stdcall Run(void* node, void* ref, DWORD ret, DWORD ebp) {
	if (g_guard.on) {
		DWORD vtable = *reinterpret_cast<DWORD*>(node);
		void* fade = reinterpret_cast<AsFade_t>(*reinterpret_cast<DWORD*>(vtable + kVirtAsFade))(node);
		if (!fade) {
			LONG count = InterlockedIncrement(&g_guard.plain);
			if (count <= g_guard.logMax) {
				InterlockedIncrement(&g_guard.lines);
				WriteLine(DWORD(reinterpret_cast<ULONG_PTR>(node)), DWORD(reinterpret_cast<ULONG_PTR>(ref)), ret, ebp, count);
			}
			return;
		}
	}
	InterlockedIncrement(&g_guard.passed);
	reinterpret_cast<SetFadeRef_t>(g_guard.next)(node, ref);
}

// "set3d guard: <n> plain nodes since the start" when n has changed since the last such line; false when not
inline bool CountLine(char* buf, size_t size) {
	LONG n = g_guard.plain;
	if (n == g_guard.reported) return false;
	g_guard.reported = n;
	_snprintf_s(buf, size, _TRUNCATE, "set3d guard: %ld plain nodes since the start", n);
	return true;
}

// For the host test
inline void Reset() {
	g_guard.plain = 0;
	g_guard.passed = 0;
	g_guard.lines = 0;
	g_guard.reported = 0;
}

} // namespace guard

// The call site's new target: ecx is the node, [esp + 4] the reference, [esp] the return address, ebp Set3D's frame.
// Pops the reference as the old target does. eax, ecx and edx are free, as for any thiscall.
static void(__stdcall* g_set3dGuardRun)(void*, void*, DWORD, DWORD) = &guard::Run;
static __declspec(naked) void Set3DGuardHook() {
	__asm {
		mov eax, [esp]
		mov edx, [esp + 4]
		push ebp
		push eax
		push edx
		push ecx
		call dword ptr [g_set3dGuardRun]
		ret 4
	}
}
