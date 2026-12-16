// MUAnimList.dll, third form: the fix of D29, with the cure of D28 and its probe (docs/modern-into-needs-on.md: D27
// to D29, facts 71 to 76, Part 1l item 2, Part 1m item 3, Part 1n item 2).
//
// The file is built and installed as zMUAnimList.dll (D30, Part 1n item 5a): xNVSE calls a message's listeners in
// load order, and that name sorts after nvse_stewie_tweaks.dll, so the PostPostLoad listener reads the 11 bytes after
// Stewie's write. The NVSE name, MUAnimList.ini and MUAnimList.log keep their names.
//
// The fix (bFixEmptyTest=1, in every mode, mode 0 included): Stewie's Tweaks 9.70 writes 11 bytes over the engine's
// empty test of its list type at 0x8256D0 that call a list empty when its head's next pointer makes a NaN double
// (fact 74 d). At the plugin's load, at xNVSE's PostLoad, PostPostLoad and DeferredInit, and at the main menu the
// plugin reads those 11 bytes; where they are exactly 9.70's run it writes the right test (`item | next == 0`,
// src\animlist_rule.h), and over any other bytes it writes nothing. Those 11 bytes are the only bytes of the game's
// code it writes.
//
// The game keeps the lists of animation files of every skeleton folder for the whole run in a store (the map at
// [0x011CB6A0]); every build of an actor copies them. A list can come out short, and then every actor on that
// skeleton lacks the groups of the missing files. This plugin, on the main thread:
//   - at xNVSE's DeferredInit reads every entry of the store (`entries init`, `entry init`);
//   - at the main menu (the first MainGameLoop with the start menu up and the store's busy byte 0) reads every
//     entry again and writes the lists of the player's folder and the first-person folder as found (`found`,
//     `path`); then
//       mode 1: nothing more;
//       mode 2: the cure. It calls 0x6003C0 on the store, the engine's own call that makes every entry's lists
//         again in place, and reads every entry after each call, until the rule of D28 (src\animlist_rule.h) says
//         the pass is whole, at most iMaxPasses passes; all in one MainGameLoop message, as the first form;
//       mode 3: the probe, then the cure. One piece of work in each MainGameLoop message: 100 walks of the
//         player's folder and 50 of the first-person folder with the engine's walk 0xAFE420, each list counted and
//         freed as 0x447330 frees its Hurt list; 10 calls of 0x6003C0 with every entry read after each; 20 more
//         calls, each followed by the heap test (4096 blocks of 8 bytes taken with 0x401000, each holding its own
//         address and index, and kept; two at one address, or one at a node or head of a list of the store, is a
//         `dup`; a kept block whose bytes changed is a `canary`); the cure by the rule; the kept blocks freed but
//         those named in a `dup` or `canary` line; `done`.
//   - after every load reads every entry and writes those below their best and the new ones.
// Mode 3 also starts a thread of its own at the plugin's load (bWatch=1): it reads the store's map every 10 ms with
// guarded raw reads, no call of the engine and no block of the game's heap, and writes when the entries of the two
// main folders are first seen and each later change of their totals (`birth`, `change`). It has ended before the
// plugin's first call at the main menu.
// It installs no hook and writes no byte of the game's memory but the fix, what the called functions do and the
// pattern in its own blocks. NVCombat.dll is a separate plugin and is not touched by this one.
//
// The log, MUAnimList.log in the game's folder, one kind of line each:
//   start ..., moment ..., note ...                  free text
//   fix <when> <seconds> <state> <the 11 bytes>      when: load, postload, postpostload, deferredinit, menu (preload
//                                                    when a load began before the main menu); state: stewie (9.70's
//                                                    run), right, engine (the engine's own first 8 bytes), other
//   fix written <when> <seconds>                     the first write of the right run, read back
//   fix again <when> <seconds>                       a later write in the same start (9.70's run was back)
//   fix failed <when> <seconds> <the 11 bytes read back>    a write that did not stand
//   fix end written | not needed | off | other       at the main menu (D29; src\animlist_rule.h FixEndWord)
//   guard ok | guard <address> <the 8 bytes found> ...
//   entries <where> <count>                          where: init, menu, load <n>
//   entry <where> <key> <total>                      after a load only the entries below their best and new ones
//   found <key> <total> <the 12 counts, - for a slot without a list>    the two main folders at the main menu
//   path <key> <slot> <path>                         every path of the two main folders as found
//   pass <n> <key> <total>                           the two main folders after call n
//   passshort <n> <key> <total> <best>               every entry below its best after call n
//   time <n> <milliseconds of call n>
//   final <key> <total> <whole 1 or 0>               every entry not whole, and the two main folders always
//   finalall <entries> <whole 1 or 0>
//   load <n> <key> <total> map3 <count>              map3 -1: no player, process, AnimData or map
//   birth <key> <seconds> <total>, change <key> <seconds> <total>      (mode 3, the thread; seconds from the load)
//   walk <i> <key> <count> <ms>, walkshort <i> <key> <count> newest <path> oldest <path>    (mode 3)
//   dup <n> self <address>, dup <n> list <address> <key> <slot>, canary <n> <address> <the 8 bytes>    (mode 3)
//   kept <address>                                   a named block left unfreed (mode 3)
//   walkempty <i> <key> <index> <count> next <address>   (mode 3, fact 74 d) the first node of walk i that the
//                                                    trial's 0x8256D0 calls empty: 0x5FF950 would take <index> paths
//   walkwindow <i> <key> <nodes>                     (mode 3) nodes of walk i at an address of a NaN window
//   heapblocks <n> <taken> lo <address> hi <address> window <count>     (mode 3) heap test n's blocks
//   done                                             the work at the main menu has ended
// MUAnimList.ini beside the DLL: [Main] iMode 0 off (the fix's lines and the fix only), 1 the log only, 2 the cure
// (the default), 3 the probe and then the cure; iMaxPasses (default 12, 1 to 16); bWatch (default 1; mode 3's
// thread); bFixEmptyTest (default 0; the fix, read apart from iMode).
//
// Addresses (FalloutNV.exe 1.4.0.525; read from the image copies with tools/fnv_mem.py, facts 72 to 74):
//   0x011CB6A0  the store's pointer; the map: + 0x04 the bucket count, + 0x08 the bucket array; an item is next
//               (+ 0), key (+ 4, the path's text), entry (+ 8)
//   0x011CB71C  the store's busy byte (set by 0x600170 while it makes an entry)
//   0x004B9BA0  void* __thiscall MapFirst(store): the first item, 0 for an empty map
//   0x006B7F20  void __thiscall MapNext(store, &position, &key, &entry): the item's key and entry, position moved on
//   0x006003C0  void __thiscall Remake(store): every entry's 12 lists emptied and made again (fact 72 b)
//   0x00600700  list* __thiscall SlotList(store, path, slot) (in the guard; the entry's slots are read directly)
//   an entry's 12 lists at + 0x38; a list is 8 bytes, the first node in place: item (char*) at + 0, next at + 4
//   0x00AFE420  list* __cdecl Walk(pattern, key, 1, 0): the loose files, then the archives, newest first
//   0x00401000  void* __cdecl Alloc(size), 0x00401030 void __cdecl Free(block): the game's heap (0x11F6238)
//   0x0063F7B0  void __thiscall RemoveHead(list), 0x004702F0 void* __thiscall ListDelete(list, 1)
//   0x011DEA3C  the player; process at + 0x68, AnimData at process + 0x1C0, its sequence map at + 0xDC, the
//               map's item count at + 0x0C (fact 69)
//   0x011F308F + id  a menu's visible byte (0x7027B0, ids 0x3E9 to 0x43C); the start menu is 1013
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <share.h>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#include "animlist_rule.h"

typedef unsigned int UInt32;
typedef unsigned char UInt8;

static const UInt32 kVersion = 3;
static const UInt32 kRuntime_1_4_0_525 = 0x040020D0;

static const UInt32 kStorePtr = 0x011CB6A0;
static const UInt32 kStoreBusy = 0x011CB71C;
static const UInt32 kMapFirst = 0x004B9BA0;
static const UInt32 kMapNext = 0x006B7F20;
static const UInt32 kRemake = 0x006003C0;
static const UInt32 kSlotList = 0x00600700;
static const UInt32 kWalk = 0x00AFE420;
static const UInt32 kAlloc = 0x00401000;
static const UInt32 kFree = 0x00401030;
static const UInt32 kRemoveHead = 0x0063F7B0;
static const UInt32 kListDelete = 0x004702F0;
static const UInt32 kIsEmpty = 0x008256D0;   // fact 74 d: 9.70's run reads the 8 bytes as a double (comisd); the fix
static const UInt32 kPlayerPtr = 0x011DEA3C;
static const UInt32 kMenuVisible = 0x011F308F;
static const UInt32 kStartMenu = 1013;

// The guard: the first 8 bytes of every engine function called, as the image copies have them (Part 1m item 2).
// `alt`, when set, is a second head that passes too: at 0x8256D0 9.70's run and the right run (Part 1n item 2).
struct GuardFn { UInt32 addr; UInt8 head[8]; bool probeOnly; const UInt8* alt; };
static const GuardFn kGuard[] = {
	{kRemake, {0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x28, 0x89, 0x4D}, false, nullptr},
	{kSlotList, {0x55, 0x8B, 0xEC, 0x81, 0xEC, 0x98, 0x00, 0x00}, false, nullptr},
	{kMapFirst, {0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x08, 0x89, 0x4D}, false, nullptr},
	{kMapNext, {0x53, 0x57, 0x8B, 0x7C, 0x24, 0x0C, 0x8B, 0xD9}, false, nullptr},
	{kWalk, {0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x2C, 0x83, 0x7D}, true, nullptr},
	{kAlloc, {0xFF, 0x74, 0x24, 0x04, 0xB9, 0x38, 0x62, 0x1F}, true, nullptr},
	{kFree, {0xFF, 0x74, 0x24, 0x04, 0xB9, 0x38, 0x62, 0x1F}, true, nullptr},
	{kRemoveHead, {0x8B, 0x51, 0x04, 0x85, 0xD2, 0x74, 0x18, 0x8B}, true, nullptr},
	{kListDelete, {0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B}, true, nullptr},
	{kIsEmpty, {0x0F, 0x57, 0xC0, 0x66, 0x0F, 0x2F, 0x01, 0x0F}, true, animlist::kRightRun},
};

static const int kSlots = 12;
static const int kFolders = 2;
static const char* const kKeys[kFolders] = {"Characters\\_Male\\IdleAnims", "Characters\\_1stPerson\\IdleAnims"};
static const char* const kPatterns[kFolders] = {"Data\\Meshes\\Characters\\_Male\\*.KF",
	"Data\\Meshes\\Characters\\_1stPerson\\*.KF"};
static const int kWalks[kFolders] = {100, 50};
static const int kPlainCalls = 10;      // calls with their reading
static const int kHeapCalls = 20;       // calls with their reading and the heap test
static const int kHeapBlocks = 4096;
static const int kMaxPassesCap = 16;
static const int kMaxNodes = 100000;    // a list longer than this is taken as broken
static const int kMaxEntries = 8192;
static const int kMaxStoreNodes = 262144;
static const int kKeyLen = 260;

// ---- the part of the xNVSE plugin interface used here (layout from xNVSE PluginAPI.h, as plugin\src\main.cpp)
struct PluginInfo { UInt32 infoVersion; const char* name; UInt32 version; };
struct NVSEInterface {
	UInt32 nvseVersion, runtimeVersion, editorVersion, isEditor;
	void* RegisterCommand;
	void* SetOpcodeBase;
	void* (*QueryInterface)(UInt32 id);
	UInt32 (*GetPluginHandle)(void);
};
struct NVSEMessage { const char* sender; UInt32 type; UInt32 dataLen; void* data; };
struct NVSEMessagingInterface {
	UInt32 version;
	bool (*RegisterListener)(UInt32 listener, const char* sender, void (*handler)(NVSEMessage*));
	bool (*Dispatch)(UInt32 sender, UInt32 type, void* data, UInt32 dataLen, const char* receiver);
};
enum { kInterface_Messaging = 2 };
enum {
	kMessage_PostLoad = 0, kMessage_PreLoadGame = 6, kMessage_PostLoadGame = 8, kMessage_PostPostLoad = 9,
	kMessage_DeferredInit = 18, kMessage_MainGameLoop = 20,
};

struct ListNode { const char* item; ListNode* next; };
struct MapItem { MapItem* next; const char* key; char* entry; };
typedef void (__thiscall* Remake_t)(void* store);
typedef void* (__thiscall* MapFirst_t)(void* store);
typedef void (__thiscall* MapNext_t)(void* store, void** position, const char** key, char** entry);
typedef ListNode* (__cdecl* Walk_t)(const char* pattern, const char* key, int one, void* list);
typedef void* (__cdecl* Alloc_t)(UInt32 size);
typedef void (__cdecl* Free_t)(void* block);
typedef void (__thiscall* RemoveHead_t)(ListNode* list);
typedef void* (__thiscall* ListDelete_t)(ListNode* list, int flags);
typedef bool (__thiscall* IsEmpty_t)(const ListNode* list);

// The address ranges whose node, as the next pointer of a list head, makes the 8 bytes a NaN double: the trial's
// 0x8256D0 (comisd against 0.0, sete) then calls the head empty (fact 74 d).
static bool NanWindow(UInt32 a) { return (a & 0x7FF00000u) == 0x7FF00000u; }

static FILE* g_log = nullptr;
static CRITICAL_SECTION g_logLock;
static char g_dir[MAX_PATH];
static int g_mode = 2;
static int g_maxPasses = 12;
static bool g_watch = true;
static LARGE_INTEGER g_freq, g_start, g_moment;
static bool g_guardOk = false, g_guardChecked = false;
static bool g_busyNoted = false;
static int g_frames = 0;
static int g_loads = 0;
static animlist::Book g_book;

static void Log(const char* fmt, ...) {
	if (!g_log) return;
	EnterCriticalSection(&g_logLock);
	va_list ap;
	va_start(ap, fmt);
	vfprintf(g_log, fmt, ap);
	va_end(ap);
	fputc('\n', g_log);
	fflush(g_log);
	LeaveCriticalSection(&g_logLock);
}

static double SecondsSince(const LARGE_INTEGER& from) {
	LARGE_INTEGER now;
	QueryPerformanceCounter(&now);
	return double(now.QuadPart - from.QuadPart) / double(g_freq.QuadPart);
}
static double Seconds() { return SecondsSince(g_start); }

// ---- guarded reads (no C++ object in these, so __try may stand in them)

static bool ReadBytes(UInt32 addr, UInt8* out, size_t n) {
	__try {
		memcpy(out, reinterpret_cast<const void*>(addr), n);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static void* ReadPtr(UInt32 addr) {
	__try {
		return *reinterpret_cast<void* const*>(addr);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return nullptr; }
}

static void* Store() { return ReadPtr(kStorePtr); }

// A C string copied into out (at most n - 1 characters); "?" when unreadable.
static void SafeCopy(char* out, size_t n, const char* src) {
	__try {
		size_t i = 0;
		if (src)
			for (; i + 1 < n && src[i]; i++) out[i] = src[i];
		out[i] = 0;
		if (!src) strcpy_s(out, n, "(null)");
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { strcpy_s(out, n, "?"); }
}

// The paths of one list counted; -2 when the walk faulted or ran past kMaxNodes.
static int CountList(const ListNode* node) {
	int n = 0;
	__try {
		for (int steps = 0; node; node = node->next) {
			if (++steps > kMaxNodes) return -2;
			if (node->item) n++;
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return -2; }
	return n;
}

// An entry's 12 counts (-1 a slot without a list, -2 a list that faulted) and their total.
static int CountEntry(const char* entry, int counts[kSlots]) {
	int total = 0;
	for (int s = 0; s < kSlots; s++) {
		const ListNode* list = nullptr;
		__try {
			list = *reinterpret_cast<ListNode* const*>(entry + 0x38 + s * 4);
		}
		__except (EXCEPTION_EXECUTE_HANDLER) { counts[s] = -2; continue; }
		counts[s] = list ? CountList(list) : -1;
		if (counts[s] > 0) total += counts[s];
	}
	return total;
}

// ---- the guard

static bool Guard() {
	char line[512];
	int len = 0;
	bool ok = true;
	for (const GuardFn& fn : kGuard) {
		if (fn.probeOnly && g_mode != 3) continue;
		UInt8 got[8] = {};
		bool read = ReadBytes(fn.addr, got, 8);
		if (read && memcmp(got, fn.head, 8) == 0) continue;
		if (read && fn.alt && memcmp(got, fn.alt, 8) == 0) continue;
		ok = false;
		len += _snprintf_s(line + len, sizeof(line) - len, _TRUNCATE, " 0x%06X", fn.addr);
		if (!read) {
			len += _snprintf_s(line + len, sizeof(line) - len, _TRUNCATE, " unreadable");
			continue;
		}
		for (int b = 0; b < 8; b++)
			len += _snprintf_s(line + len, sizeof(line) - len, _TRUNCATE, " %02X", got[b]);
	}
	if (ok) Log("guard ok");
	else Log("guard%s", line);
	g_guardChecked = true;
	g_guardOk = ok;
	return ok;
}

// ---- the fix (D29, Part 1n item 2)

static bool g_fixKey = false;        // bFixEmptyTest
static bool g_fixWritten = false;    // a write was made and read back in this start
static animlist::FixState g_fixNow = animlist::kFixOther;

// The bytes written over code: the page made writable, the bytes, the instruction cache flushed, the protection back.
// True when every step passed; the caller reads the bytes back.
static bool WriteCode(UInt32 addr, const UInt8* bytes, size_t n) {
	void* p = reinterpret_cast<void*>(addr);
	DWORD old = 0;
	if (!VirtualProtect(p, n, PAGE_EXECUTE_READWRITE, &old)) return false;
	bool ok = true;
	__try {
		memcpy(p, bytes, n);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { ok = false; }
	FlushInstructionCache(GetCurrentProcess(), p, n);
	DWORD back = 0;
	if (!VirtualProtect(p, n, old, &back)) ok = false;
	return ok;
}

static void HexRun(const UInt8* b, int n, char* out, size_t size) {
	int len = 0;
	out[0] = 0;
	for (int i = 0; i < n; i++)
		len += _snprintf_s(out + len, size - len, _TRUNCATE, i ? " %02X" : "%02X", b[i]);
}

// One moment of the fix: the 11 bytes read and written down; with the key at 1 and 9.70's run there, the right run
// written and read back.
static void FixAt(const char* when) {
	using namespace animlist;
	UInt8 got[kFixLen] = {};
	double t = Seconds();
	if (!ReadBytes(kIsEmpty, got, kFixLen)) {
		Log("fix %s %.3f other unreadable", when, t);
		g_fixNow = kFixOther;
		return;
	}
	char hex[64];
	HexRun(got, kFixLen, hex, sizeof(hex));
	g_fixNow = ClassifyFix(got);
	Log("fix %s %.3f %s %s", when, t, FixStateName(g_fixNow), hex);
	UInt8 out[kFixLen];
	if (!g_fixKey || !ChooseFix(got, out)) return;
	bool wrote = WriteCode(kIsEmpty, out, kFixLen);
	UInt8 back[kFixLen] = {};
	bool read = ReadBytes(kIsEmpty, back, kFixLen);
	t = Seconds();
	if (!wrote || !read || memcmp(back, kRightRun, kFixLen) != 0) {
		HexRun(back, kFixLen, hex, sizeof(hex));
		Log("fix failed %s %.3f %s", when, t, read ? hex : "unreadable");
		g_fixNow = read ? ClassifyFix(back) : kFixOther;
		return;
	}
	Log("fix %s %s %.3f", g_fixWritten ? "again" : "written", when, t);
	g_fixWritten = true;
	g_fixNow = kFixRight;
}

static void FixEnd() {
	Log("fix end %s", animlist::FixEndWord(g_fixKey, g_fixWritten, g_fixNow));
}

// ---- the store, read with the engine's own map walk (the main thread only)

struct EntryRef { const char* key; char* entry; };
static EntryRef g_refs[kMaxEntries];

// The store's items into g_refs; their count, or -1 when the walk faulted, -2 when it ran past kMaxEntries.
static int MapEntries(void* store) {
	int n = 0;
	__try {
		void* pos = reinterpret_cast<MapFirst_t>(kMapFirst)(store);
		while (pos) {
			const char* key = nullptr;
			char* entry = nullptr;
			reinterpret_cast<MapNext_t>(kMapNext)(store, &pos, &key, &entry);
			if (!entry) continue;
			if (n >= kMaxEntries) return -2;
			g_refs[n].key = key;
			g_refs[n].entry = entry;
			n++;
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return -1; }
	return n;
}

struct Snap {
	animlist::Reading reading;      // key, total
	std::vector<char*> entries;      // the entry of each key, in the same order
	bool ok = false;
};

static Snap TakeSnap(void* store) {
	Snap s;
	if (!store) return s;
	int n = MapEntries(store);
	if (n < 0) {
		Log("note the store's map walk %s", n == -1 ? "faulted" : "ran past its cap");
		return s;
	}
	char key[kKeyLen];
	int counts[kSlots];
	for (int i = 0; i < n; i++) {
		SafeCopy(key, sizeof(key), g_refs[i].key);
		s.reading.emplace_back(key, CountEntry(g_refs[i].entry, counts));
		s.entries.push_back(g_refs[i].entry);
	}
	s.ok = true;
	return s;
}

static int TotalOf(const Snap& s, const char* key) {
	for (const auto& e : s.reading)
		if (_stricmp(e.first.c_str(), key) == 0) return e.second;
	return -1;
}

static char* EntryOf(const Snap& s, const char* key) {
	for (size_t i = 0; i < s.reading.size(); i++)
		if (_stricmp(s.reading[i].first.c_str(), key) == 0) return s.entries[i];
	return nullptr;
}

// `entries <where> <count>` and `entry <where> <key> <total>` (all, or only those below their best and new ones).
static void LogEntries(const char* where, const Snap& s, bool onlyChanged) {
	Log("entries %s %d", where, static_cast<int>(s.reading.size()));
	for (const auto& e : s.reading) {
		if (onlyChanged && g_book.Known(e.first) && e.second >= g_book.Best(e.first)) continue;
		Log("entry %s %s %d", where, e.first.c_str(), e.second);
	}
}

// Where an entry's slot nodes lie (fact 74 d): their count, the lowest and highest address, how many are in the NaN
// window under 2 GB (0x7FF00000 to 0x7FFFFFFF), in the 15 MB below it, and above 2 GB. Read only.
struct NodeSpread { int count, nan, below, above; UInt32 lo, hi; };

static bool SpreadOf(const char* entry, NodeSpread* s) {
	s->count = s->nan = s->below = s->above = 0;
	s->lo = 0xFFFFFFFFu;
	s->hi = 0;
	__try {
		for (int sl = 0; sl < kSlots; sl++) {
			const ListNode* node = *reinterpret_cast<ListNode* const*>(entry + 0x38 + sl * 4);
			for (int steps = 0; node && steps < kMaxNodes; node = node->next, steps++) {
				UInt32 a = reinterpret_cast<UInt32>(node);
				s->count++;
				if (a < s->lo) s->lo = a;
				if (a > s->hi) s->hi = a;
				if (NanWindow(a)) s->nan++;
				else if (a >= 0x7F000000u && a < 0x7FF00000u) s->below++;
				else if (a >= 0x80000000u) s->above++;
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static void LogNodes(const char* where, const Snap& s) {
	for (int k = 0; k < kFolders; k++) {
		char* entry = EntryOf(s, kKeys[k]);
		NodeSpread sp;
		if (!entry || !SpreadOf(entry, &sp)) {
			Log("nodes %s %s unreadable", where, kKeys[k]);
			continue;
		}
		Log("nodes %s %s %d lo %08X hi %08X nan %d below %d above %d", where, kKeys[k], sp.count, sp.lo, sp.hi, sp.nan,
			sp.below, sp.above);
	}
}

// The first form's `found` and `path` lines for one main folder.
static void LogFound(const char* key, const char* entry) {
	if (!entry) {
		Log("found %s -1 (no entry)", key);
		return;
	}
	int counts[kSlots];
	int total = CountEntry(entry, counts);
	char line[160];
	int len = 0;
	for (int s = 0; s < kSlots; s++) {
		if (counts[s] == -1) len += _snprintf_s(line + len, sizeof(line) - len, _TRUNCATE, " -");
		else len += _snprintf_s(line + len, sizeof(line) - len, _TRUNCATE, " %d", counts[s]);
	}
	Log("found %s %d%s", key, total, line);
	char path[kKeyLen];
	for (int s = 0; s < kSlots; s++) {
		const ListNode* node = static_cast<const ListNode*>(ReadPtr(reinterpret_cast<UInt32>(entry + 0x38 + s * 4)));
		for (int steps = 0; node && steps < kMaxNodes; steps++) {
			const char* item = static_cast<const char*>(ReadPtr(reinterpret_cast<UInt32>(&node->item)));
			if (item) {
				SafeCopy(path, sizeof(path), item);
				Log("path %s %d %s", key, s, path);
			}
			node = static_cast<const ListNode*>(ReadPtr(reinterpret_cast<UInt32>(&node->next)));
		}
	}
}

// ---- calls

static bool CallRemake(void* store, double* ms) {
	LARGE_INTEGER a, b;
	QueryPerformanceCounter(&a);
	__try {
		reinterpret_cast<Remake_t>(kRemake)(store);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	QueryPerformanceCounter(&b);
	*ms = 1000.0 * double(b.QuadPart - a.QuadPart) / double(g_freq.QuadPart);
	return true;
}

// One walk of a folder with the engine's walk, the list counted and then freed as 0x447330 frees its Hurt list
// (0x447763: while item or next is set, Free(item) and RemoveHead(list); then ListDelete(list, 1)).
// Returns false when a call faulted; count -1 when the walk returned no list.
// The empty test of the trial's 0x8256D0, as 0x5FF950 meets it: the head holds node k's item and next when the k-th
// path is taken, so the taking ends at the first node the test calls empty. emptyAt: that node's index (-1: none
// before the end); emptyNext: its next; inWindow: nodes after the head whose address is in a NaN window.
struct EmptyScan { int emptyAt; UInt32 emptyNext; int inWindow; };

static bool ScanEmpty(const ListNode* list, EmptyScan* s) {
	s->emptyAt = -1;
	s->emptyNext = 0;
	s->inWindow = 0;
	__try {
		int k = 0;
		for (const ListNode* node = list; node && k < kMaxNodes; node = node->next, k++) {
			if (node != list && NanWindow(reinterpret_cast<UInt32>(node))) s->inWindow++;
			if (s->emptyAt < 0 && node->item && reinterpret_cast<IsEmpty_t>(kIsEmpty)(node)) {
				s->emptyAt = k;
				s->emptyNext = reinterpret_cast<UInt32>(node->next);
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static bool WalkOnce(const char* pattern, const char* key, int* count, double* ms, char* newest, char* oldest,
	size_t n, EmptyScan* scan) {
	newest[0] = oldest[0] = 0;
	scan->emptyAt = -2;
	LARGE_INTEGER a, b;
	ListNode* list = nullptr;
	QueryPerformanceCounter(&a);
	__try {
		list = reinterpret_cast<Walk_t>(kWalk)(pattern, key, 1, nullptr);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	QueryPerformanceCounter(&b);
	*ms = 1000.0 * double(b.QuadPart - a.QuadPart) / double(g_freq.QuadPart);
	if (!list) {
		*count = -1;
		return true;
	}
	*count = CountList(list);
	if (!ScanEmpty(list, scan)) scan->emptyAt = -3;
	__try {
		const char* last = nullptr;
		int steps = 0;
		for (const ListNode* node = list; node && steps < kMaxNodes; node = node->next, steps++)
			if (node->item) last = node->item;
		SafeCopy(newest, n, list->item);
		SafeCopy(oldest, n, last);
		steps = 0;
		while ((list->item || list->next) && steps++ < kMaxNodes) {
			reinterpret_cast<Free_t>(kFree)(const_cast<char*>(list->item));
			reinterpret_cast<RemoveHead_t>(kRemoveHead)(list);
		}
		reinterpret_cast<ListDelete_t>(kListDelete)(list, 1);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static void* AllocBlock() {
	__try {
		return reinterpret_cast<Alloc_t>(kAlloc)(8);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return nullptr; }
}

static bool FreeBlock(void* block) {
	__try {
		reinterpret_cast<Free_t>(kFree)(block);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static bool WriteBlock(UInt32* block, UInt32 index) {
	__try {
		block[0] = reinterpret_cast<UInt32>(block);
		block[1] = index;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

// ---- the store's nodes, for the dup test: every list head and node of every entry's 12 slots

struct StoreNode { UInt32 addr; int entry; int slot; };
static StoreNode g_nodes[kMaxStoreNodes];

static int StoreNodes(const std::vector<char*>& entries) {
	int n = 0;
	for (size_t e = 0; e < entries.size(); e++) {
		for (int s = 0; s < kSlots; s++) {
			__try {
				const ListNode* node = *reinterpret_cast<ListNode* const*>(entries[e] + 0x38 + s * 4);
				for (int steps = 0; node && steps < kMaxNodes; node = node->next, steps++) {
					if (n >= kMaxStoreNodes) return -n;
					g_nodes[n].addr = reinterpret_cast<UInt32>(node);
					g_nodes[n].entry = static_cast<int>(e);
					g_nodes[n].slot = s;
					n++;
				}
			}
			__except (EXCEPTION_EXECUTE_HANDLER) {}
		}
	}
	return n;
}

// ---- the thread of mode 3 (raw reads of the map only)

static volatile LONG g_watchStop = 0;
static HANDLE g_watchThread = nullptr;

struct WatchState { bool seen; int total; };

// The raw map's totals of the two main folders: totals[k] -1 when the key is not in the map. Returns false when
// there is no store or the read faulted.
static bool WatchRead(int totals[kFolders]) {
	for (int k = 0; k < kFolders; k++) totals[k] = -1;
	__try {
		const char* store = *reinterpret_cast<const char* const*>(kStorePtr);
		if (!store) return false;
		UInt32 buckets = *reinterpret_cast<const UInt32*>(store + 4);
		const MapItem* const* arr = *reinterpret_cast<const MapItem* const* const*>(store + 8);
		if (!arr || buckets == 0 || buckets > 0x100000) return false;
		char key[kKeyLen];
		int counts[kSlots];
		for (UInt32 b = 0; b < buckets; b++) {
			int steps = 0;
			for (const MapItem* it = arr[b]; it && steps < kMaxEntries; it = it->next, steps++) {
				const char* src = it->key;
				size_t i = 0;
				if (src)
					for (; i + 1 < sizeof(key) && src[i]; i++) key[i] = src[i];
				key[i] = 0;
				for (int k = 0; k < kFolders; k++)
					if (_stricmp(key, kKeys[k]) == 0 && it->entry) totals[k] = CountEntry(it->entry, counts);
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
	return true;
}

static DWORD WINAPI WatchMain(LPVOID) {
	WatchState st[kFolders] = {};
	bool first = true;
	int reads = 0, faults = 0;
	while (!InterlockedCompareExchange(&g_watchStop, 0, 0)) {
		int totals[kFolders];
		bool ok = WatchRead(totals);
		if (ok) {
			reads++;
			double t = Seconds();
			for (int k = 0; k < kFolders; k++) {
				if (totals[k] < 0) continue;
				if (!st[k].seen) {
					st[k].seen = true;
					st[k].total = totals[k];
					Log("birth %s %.3f %d", kKeys[k], t, totals[k]);
					if (first) Log("note watch: %s stood at the thread's first reading of the map", kKeys[k]);
				} else if (totals[k] != st[k].total) {
					st[k].total = totals[k];
					Log("change %s %.3f %d", kKeys[k], t, totals[k]);
				}
			}
			first = false;
		} else {
			faults++;
		}
		Sleep(10);
	}
	Log("note watch ended at %.3f s: %d readings of the map, %d without a store or faulted", Seconds(), reads,
		faults);
	return 0;
}

static void StopWatch(const char* why) {
	if (!g_watchThread) return;
	InterlockedExchange(&g_watchStop, 1);
	DWORD r = WaitForSingleObject(g_watchThread, 5000);
	Log("note watch stopped (%s): %s", why, r == WAIT_OBJECT_0 ? "ended" : "did not end in 5 s");
	CloseHandle(g_watchThread);
	g_watchThread = nullptr;
}

// ---- the work at the main menu

enum Phase { kWaiting, kWorking, kFinished };
static Phase g_phase = kWaiting;
static void* g_store = nullptr;
static int g_work = 0;             // mode 3: the next piece of work
static int g_calls = 0;            // calls of 0x6003C0 made
static int g_curePasses = 0;
static Snap g_last;                // the reading after the last call (or the reading as found)
static bool g_fault = false;

// mode 3's walks: per folder, per walk the count and the newest and oldest paths
struct WalkRec { int count; std::string newest, oldest; };
static std::vector<WalkRec> g_walkRecs[kFolders];

// mode 3's heap test
static std::vector<UInt32*> g_kept;
static std::unordered_set<UInt32> g_keptSet;
static std::unordered_set<UInt32> g_named;     // blocks named in a dup or canary line: never freed

// `final` for every entry not whole and the two main folders always, then `finalall`.
static void Finish() {
	std::vector<std::string> notWhole = g_book.NotWhole(g_last.reading);
	std::unordered_set<std::string> nw(notWhole.begin(), notWhole.end());
	for (const auto& e : g_last.reading) {
		bool main = _stricmp(e.first.c_str(), kKeys[0]) == 0 || _stricmp(e.first.c_str(), kKeys[1]) == 0;
		bool whole = nw.count(e.first) == 0;
		if (main || !whole) Log("final %s %d %d", e.first.c_str(), e.second, whole ? 1 : 0);
	}
	for (const std::string& k : notWhole) {
		bool inReading = false;
		for (const auto& e : g_last.reading)
			if (e.first == k) inReading = true;
		if (!inReading) Log("final %s -1 0", k.c_str());
	}
	Log("finalall %d %d", static_cast<int>(g_last.reading.size()), notWhole.empty() ? 1 : 0);
}

// One call with its reading: `pass`, `passshort`, `time`; the reading goes into the book (judged when cure).
// Returns the rule's answer for a cure pass, kGoOn otherwise; kGaveUp when the call or the reading failed.
static animlist::Next OnePass(bool cure) {
	double ms = 0;
	if (!CallRemake(g_store, &ms)) {
		Log("note the call faulted in pass %d: no more calls", g_calls + 1);
		g_fault = true;
		return animlist::kGaveUp;
	}
	g_calls++;
	Snap s = TakeSnap(g_store);
	if (!s.ok) {
		Log("note the reading after pass %d failed: no more calls", g_calls);
		g_fault = true;
		return animlist::kGaveUp;
	}
	animlist::Next next = animlist::kGoOn;
	if (cure) {
		g_curePasses++;
		next = g_book.AfterPass(s.reading, g_curePasses, g_maxPasses);
	} else {
		g_book.Read(s.reading);
	}
	for (int k = 0; k < kFolders; k++) Log("pass %d %s %d", g_calls, kKeys[k], TotalOf(s, kKeys[k]));
	for (const auto& e : s.reading)
		if (e.second < g_book.Best(e.first)) Log("passshort %d %s %d %d", g_calls, e.first.c_str(), e.second,
			g_book.Best(e.first));
	Log("time %d %.1f", g_calls, ms);
	char where[32];
	_snprintf_s(where, sizeof(where), _TRUNCATE, "pass %d", g_calls);
	LogNodes(where, s);
	g_last = std::move(s);
	return next;
}

static void HeapTest(int n) {
	// canary: every kept block still holds its own address and index
	for (size_t i = 0; i < g_kept.size(); i++) {
		UInt8 got[8] = {};
		UInt32* b = g_kept[i];
		bool read = ReadBytes(reinterpret_cast<UInt32>(b), got, 8);
		UInt32 w0 = 0, w1 = 0;
		memcpy(&w0, got, 4);
		memcpy(&w1, got + 4, 4);
		if (read && w0 == reinterpret_cast<UInt32>(b) && w1 == static_cast<UInt32>(i)) continue;
		if (g_named.count(reinterpret_cast<UInt32>(b))) continue;
		g_named.insert(reinterpret_cast<UInt32>(b));
		if (!read) Log("canary %d %08X unreadable", n, reinterpret_cast<UInt32>(b));
		else Log("canary %d %08X %02X %02X %02X %02X %02X %02X %02X %02X", n, reinterpret_cast<UInt32>(b), got[0],
			got[1], got[2], got[3], got[4], got[5], got[6], got[7]);
	}
	// take 4096 blocks; two at one address is a dup of the heap itself
	int taken = 0, inWindow = 0;
	UInt32 lo = 0xFFFFFFFFu, hi = 0;
	for (int j = 0; j < kHeapBlocks; j++) {
		UInt32* b = static_cast<UInt32*>(AllocBlock());
		if (!b) {
			Log("note heap test %d: the block %d was not given (0 or a fault)", n, j);
			break;
		}
		UInt32 a = reinterpret_cast<UInt32>(b);
		if (g_keptSet.count(a)) {
			if (!g_named.count(a)) Log("dup %d self %08X", n, a);
			g_named.insert(a);
			continue;   // the block is held already; it is not kept twice
		}
		if (!WriteBlock(b, static_cast<UInt32>(g_kept.size()))) {
			Log("note heap test %d: the block %08X could not be written", n, a);
			g_named.insert(a);
			continue;
		}
		g_kept.push_back(b);
		g_keptSet.insert(a);
		taken++;
		if (a < lo) lo = a;
		if (a > hi) hi = a;
		if (NanWindow(a)) inWindow++;
	}
	Log("heapblocks %d %d lo %08X hi %08X window %d", n, taken, lo, hi, inWindow);
	// the store's lists read after the blocks are taken: a kept block that is a node or head of a list
	Snap s = TakeSnap(g_store);
	int nodes = s.ok ? StoreNodes(s.entries) : 0;
	if (nodes < 0) {
		Log("note heap test %d: the store's nodes ran past the cap (%d)", n, -nodes);
		nodes = -nodes;
	}
	int hits = 0;
	for (int i = 0; i < nodes; i++) {
		if (!g_keptSet.count(g_nodes[i].addr)) continue;
		hits++;
		if (g_named.count(g_nodes[i].addr)) continue;
		g_named.insert(g_nodes[i].addr);
		Log("dup %d list %08X %s %d", n, g_nodes[i].addr, s.reading[g_nodes[i].entry].first.c_str(), g_nodes[i].slot);
	}
	Log("note heap test %d: %d blocks taken, %d kept in all, %d nodes of the store read, %d at a kept address", n,
		taken, static_cast<int>(g_kept.size()), nodes, hits);
}

static void FreeKept() {
	int freed = 0, failed = 0;
	for (UInt32* b : g_kept) {
		UInt32 a = reinterpret_cast<UInt32>(b);
		if (g_named.count(a)) continue;
		if (FreeBlock(b)) freed++;
		else failed++;
	}
	for (UInt32 a : g_named) Log("kept %08X", a);
	Log("note the kept blocks: %d freed, %d left (named), %d frees faulted", freed, static_cast<int>(g_named.size()),
		failed);
	g_kept.clear();
	g_keptSet.clear();
}

static void Done() {
	Log("note done at %.3f s, %.3f s after the moment", Seconds(), SecondsSince(g_moment));
	Log("done");
	g_phase = kFinished;
}

// The moment: the guard, every entry read, the two main folders written as found. Then mode 2's cure in this same
// message, or mode 3's first piece of work in the next.
static void AtMainMenu() {
	QueryPerformanceCounter(&g_moment);
	Log("moment main menu: frame %d, %.3f s after the plugin's load", g_frames, Seconds());
	FixAt("menu");
	FixEnd();
	if (g_mode == 0) {
		Log("note mode 0: the fix only");
		Done();
		return;
	}
	StopWatch("the moment at the main menu");
	g_store = Store();
	if (!g_store) {
		Log("note no store at [0x%08X]: nothing read, no call", kStorePtr);
		Done();
		return;
	}
	if (!Guard()) {
		Log("note the guard failed: nothing read, no call");
		Done();
		return;
	}
	Snap s = TakeSnap(g_store);
	if (!s.ok) {
		Log("note the reading at the main menu failed: no call");
		Done();
		return;
	}
	LogEntries("menu", s, false);
	LogNodes("menu", s);
	g_book.Read(s.reading);
	for (int k = 0; k < kFolders; k++) LogFound(kKeys[k], EntryOf(s, kKeys[k]));
	g_last = std::move(s);
	if (g_mode < 2) {
		Log("note mode %d: no call", g_mode);
		Done();
		return;
	}
	if (g_mode == 2) {
		animlist::Next next = animlist::kGoOn;
		while (next == animlist::kGoOn) next = OnePass(true);
		Finish();
		Done();
		return;
	}
	g_phase = kWorking;
	g_work = 0;
}

// Mode 3: one piece of work per MainGameLoop message.
static void WorkStep() {
	const int walks = kWalks[0] + kWalks[1];
	int w = g_work++;
	if (g_fault) {
		Finish();
		FreeKept();
		Done();
		return;
	}
	if (w < walks) {
		int k = w < kWalks[0] ? 0 : 1;
		int i = w + 1;   // the walk's number, 1 to 150
		int count = 0;
		double ms = 0;
		char newest[kKeyLen], oldest[kKeyLen];
		EmptyScan scan;
		if (!WalkOnce(kPatterns[k], kKeys[k], &count, &ms, newest, oldest, kKeyLen, &scan)) {
			Log("note walk %d faulted: no more walks", i);
			g_work = walks;
			return;
		}
		Log("walk %d %s %d %.1f", i, kKeys[k], count, ms);
		// fact 74 d: where the trial's empty test would end 0x5FF950's taking of this list
		if (scan.emptyAt >= 0)
			Log("walkempty %d %s %d %d next %08X", i, kKeys[k], scan.emptyAt, count, scan.emptyNext);
		else if (scan.emptyAt == -3)
			Log("note walk %d: the empty scan faulted", i);
		if (scan.inWindow > 0) Log("walkwindow %d %s %d", i, kKeys[k], scan.inWindow);
		g_walkRecs[k].push_back(WalkRec{count, newest, oldest});
		if (w + 1 == kWalks[0] || w + 1 == walks) {
			// the folder's walks are over: every walk below the folder's highest count is a short one
			int high = -1;
			for (const WalkRec& r : g_walkRecs[k]) high = r.count > high ? r.count : high;
			int first = k == 0 ? 1 : kWalks[0] + 1;
			int shorts = 0;
			for (size_t j = 0; j < g_walkRecs[k].size(); j++) {
				const WalkRec& r = g_walkRecs[k][j];
				if (r.count >= high) continue;
				shorts++;
				Log("walkshort %d %s %d newest %s oldest %s", first + static_cast<int>(j), kKeys[k], r.count,
					r.newest.c_str(), r.oldest.c_str());
			}
			Log("note walks of %s: %d, highest %d, %d below it", kKeys[k], static_cast<int>(g_walkRecs[k].size()),
				high, shorts);
		}
		return;
	}
	int c = w - walks;   // 0 .. 29: the probe's calls
	if (c < kPlainCalls + kHeapCalls) {
		if (OnePass(false) == animlist::kGaveUp) return;   // g_fault is set
		if (c >= kPlainCalls) HeapTest(g_calls);
		return;
	}
	// the cure by the rule, one pass per message
	animlist::Next next = OnePass(true);
	if (next == animlist::kGoOn) return;
	Finish();
	FreeKept();
	Done();
}

static void AtDeferredInit() {
	Log("note deferred init: frame %d, %.3f s", g_frames, Seconds());
	void* store = Store();
	if (!store) {
		Log("note no store at deferred init");
		return;
	}
	if (!Guard()) return;
	Snap s = TakeSnap(store);
	if (!s.ok) return;
	LogEntries("init", s, false);
	LogNodes("init", s);
	g_book.Read(s.reading);
}

// The key count of the player's third-person sequence map; -1 when a link of the chain is missing or unreadable.
static int Map3Count() {
	__try {
		const char* player = *reinterpret_cast<char* const*>(kPlayerPtr);
		if (!player) return -1;
		const char* proc = *reinterpret_cast<char* const*>(player + 0x68);
		if (!proc) return -1;
		const char* anim = *reinterpret_cast<char* const*>(proc + 0x1C0);
		if (!anim) return -1;
		const char* map = *reinterpret_cast<char* const*>(anim + 0xDC);
		if (!map) return -1;
		return static_cast<int>(*reinterpret_cast<const UInt32*>(map + 0x0C));
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return -1; }
}

static void AfterLoad() {
	g_loads++;
	if (!g_guardChecked) Guard();
	if (!g_guardOk) return;
	void* store = Store();
	int map3 = Map3Count();
	Snap s = TakeSnap(store);
	char where[32];
	_snprintf_s(where, sizeof(where), _TRUNCATE, "load %d", g_loads);
	if (s.ok) {
		LogEntries(where, s, true);
		g_book.Read(s.reading);
	}
	for (int k = 0; k < kFolders; k++)
		Log("load %d %s %d map3 %d", g_loads, kKeys[k], s.ok ? TotalOf(s, kKeys[k]) : -1, map3);
}

static void MessageHandler(NVSEMessage* msg) {
	switch (msg->type) {
	case kMessage_PostLoad:
		if (g_phase == kWaiting) FixAt("postload");
		break;
	case kMessage_PostPostLoad:
		if (g_phase == kWaiting) FixAt("postpostload");
		break;
	case kMessage_DeferredInit:
		if (g_phase == kWaiting) FixAt("deferredinit");
		if (g_mode != 0) AtDeferredInit();
		break;
	case kMessage_MainGameLoop:
		if (g_phase == kWorking) {
			WorkStep();
			break;
		}
		if (g_phase != kWaiting) break;
		g_frames++;
		if (!*reinterpret_cast<const volatile UInt8*>(kMenuVisible + kStartMenu)) break;
		if (*reinterpret_cast<const volatile UInt8*>(kStoreBusy)) {
			if (!g_busyNoted) Log("note the store's busy byte is set at the main menu: waiting (frame %d)", g_frames);
			g_busyNoted = true;
			break;
		}
		AtMainMenu();
		break;
	case kMessage_PreLoadGame:
		if (g_phase == kWaiting) {
			g_phase = kFinished;
			StopWatch("a load before the main menu");
			Log("moment missed: a load began before the main menu was seen (frame %d, %.3f s); no call",
				g_frames, Seconds());
			FixAt("preload");
			FixEnd();
		} else if (g_phase == kWorking) {
			Log("note a load began during the probe's work (piece %d): the work ends here, no cure", g_work);
			Finish();
			FreeKept();
			Done();
		}
		break;
	case kMessage_PostLoadGame:
		if (g_mode != 0) AfterLoad();
		break;
	}
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID) {
	if (reason == DLL_PROCESS_ATTACH) DisableThreadLibraryCalls(inst);
	return TRUE;
}

extern "C" {

__declspec(dllexport) bool NVSEPlugin_Query(const NVSEInterface* nvse, PluginInfo* info) {
	info->infoVersion = 1;
	info->name = "MUAnimList";
	info->version = kVersion;
	if (nvse->isEditor) return false;
	return nvse->runtimeVersion == kRuntime_1_4_0_525;
}

__declspec(dllexport) bool NVSEPlugin_Load(const NVSEInterface* nvse) {
	if (nvse->isEditor) return false;
	InitializeCriticalSection(&g_logLock);
	QueryPerformanceFrequency(&g_freq);
	QueryPerformanceCounter(&g_start);
	GetModuleFileNameA(nullptr, g_dir, MAX_PATH);
	char* slash = strrchr(g_dir, '\\');
	if (slash) slash[1] = 0;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sData\\NVSE\\Plugins\\MUAnimList.ini", g_dir);
	g_mode = static_cast<int>(GetPrivateProfileIntA("Main", "iMode", 2, path));
	if (g_mode < 0 || g_mode > 3) g_mode = 2;
	g_maxPasses = static_cast<int>(GetPrivateProfileIntA("Main", "iMaxPasses", 12, path));
	if (g_maxPasses < 1) g_maxPasses = 1;
	if (g_maxPasses > kMaxPassesCap) g_maxPasses = kMaxPassesCap;
	g_watch = GetPrivateProfileIntA("Main", "bWatch", 1, path) != 0;
	g_fixKey = GetPrivateProfileIntA("Main", "bFixEmptyTest", 0, path) != 0;
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sMUAnimList.log", g_dir);
	g_log = _fsopen(path, "w", _SH_DENYNO);
	Log("start MUAnimList %u, built %s %s; xNVSE 0x%08X, runtime 0x%08X; mode %d, max passes %d, watch %d, fix %d",
		kVersion, __DATE__, __TIME__, nvse->nvseVersion, nvse->runtimeVersion, g_mode, g_maxPasses, g_watch ? 1 : 0,
		g_fixKey ? 1 : 0);
	FixAt("load");
	if (g_mode == 0) Log("note mode 0: off but for the fix's lines and the fix");
	NVSEMessagingInterface* messaging =
		static_cast<NVSEMessagingInterface*>(nvse->QueryInterface(kInterface_Messaging));
	bool listening = messaging && messaging->RegisterListener(nvse->GetPluginHandle(), "NVSE", MessageHandler);
	Log("note xNVSE messages: %s", listening ? "listening" : "NOT available: nothing more is done");
	if (listening && g_mode == 3 && g_watch) {
		g_watchThread = CreateThread(nullptr, 0, WatchMain, nullptr, 0, nullptr);
		Log("note watch thread %s at %.3f s", g_watchThread ? "started" : "NOT started", Seconds());
	}
	return true;
}

}  // extern "C"
