// Stub test: loads the built NVCombat.dll into a fake FalloutNV process image and plays camera frames
// through the patched call sites. It tests the plugin's own plumbing (hook install, frame logic, FOV and
// position results, INI reload, the frame log), not the engine facts: every address here behaves the way
// engine.h says, because this file makes it so. The real game is the only test of the facts.
//
// How: the test's exe (test_stub_host.cpp) is linked at 0x00400000 without relocation, and one large zero-filled
// array in it covers the address range of FalloutNV.exe's code and data. Call sites, the functions they call, the
// vtables, the globals and the settings are written into that array at the game's addresses.
//
// Since version 30 this file is built as test_stub_body.dll and the exe calls RunStubTest with the array: the
// test's own code no longer lies in the game's low addresses (test_stub_host.cpp says why).
//
// Built and run by build.cmd from plugin\build\stub\ (the plugin puts its log and CSV next to the exe).

#include <windows.h>
#include <cfloat>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "../src/engine.h"
#include "../src/rumble_math.h"
#include "../src/rival_math.h"
#include "../src/tactics_math.h"
#include "../src/f10_math.h"
#include "engine_model.h"

using namespace fnv;

// The host's array; must cover 0x00410220 (version 30; 0x00435DD0 in versions 25 to 29) to 0x01204000
static char* g_image = nullptr;
static UInt32 g_imageSize = 0;

static int g_failed = 0;
static void Check(const char* what, bool ok) {
	printf("%s %s\n", ok ? "ok  " : "FAIL", what);
	g_failed += !ok;
}
static void Near(const char* what, double got, double want, double tol) {
	bool ok = fabs(got - want) <= tol;
	printf("%s %s: %.3f (expected %.3f +- %.3f)\n", ok ? "ok  " : "FAIL", what, got, want, tol);
	g_failed += !ok;
}

// ---- fake game objects
static char g_player[0x1000], g_process[0x400], g_entry[0x10], g_weapon[0x200], g_graph[0x100], g_camera[0x10];
static char g_im[0x600], g_node[0x100];
static char g_record[0x200];      // the player's NPC record: its height is a factor on the scale (version 9)
static int g_fovCalls = 0;
static float g_lastFov = 0.f, g_fieldDuringCall = 0.f;
static UInt32 g_sit = 0;

static void __fastcall StubSetCameraFOV(void* graph, void*, float fov, int, void*, int) {
	g_fovCalls++;
	g_lastFov = fov;
	g_fieldDuringCall = At<float>(g_player, kPcWorldFov);
	if (graph) At<float>(graph, kGraphFov) = fov;
}
static void __fastcall StubSetLocalRotate(void* node, void*, const float* rot) {
	memcpy(&At<float>(node, kNodeRotate), rot, 9 * sizeof(float));
}
static bool __fastcall StubIsWeaponDrawn(char*, void*) { return At<UInt8>(g_process, kProcWeaponOut) != 0; }
static UInt32 __fastcall StubSitSleepState(char*, void*) { return g_sit; }

static void PutJmp(UInt32 at, void* target) {
	At<UInt8>(at) = 0xE9;
	At<int>(at + 1) = int(reinterpret_cast<UInt32>(target) - (at + 5));
}

// A call site with `args` stack arguments, callable from here as a __fastcall function at site - 4 * args:
// it pushes its arguments again, runs the call at the site's address, and returns.
static void* PutSite(UInt32 site, UInt32 target, int args) {
	UInt32 at = site - 4 * args;
	for (int i = 0; i < args; i++) {
		UInt8 push[4] = { 0xFF, 0x74, 0x24, UInt8(4 * args) };   // push dword [esp + 4 * args]
		memcpy(reinterpret_cast<void*>(at + 4 * i), push, 4);
	}
	At<UInt8>(site) = 0xE8;
	At<int>(site + 1) = int(target - (site + 5));
	At<UInt8>(site + 5) = 0xC2;                                  // ret 4 * args
	At<unsigned short>(site + 6) = static_cast<unsigned short>(4 * args);
	return reinterpret_cast<void*>(at);
}

typedef void(__fastcall* FovSite_t)(void* graph, void* edx, float fov, int force, void* camera, int lodMult);
typedef void(__fastcall* RotSite_t)(void* node, void* edx, const float* rot);
static FovSite_t g_siteFovA, g_siteFovLate;
static RotSite_t g_siteRotate;

// ---- movement: fake objects, the engine's speed formula (engine_model.h) at the game's addresses, and
// the call sites the plugin patches
static char g_cached[0x48], g_mover[0xA0], g_ctrl[0x650], g_anim[0x120];
static char g_npc[0x200], g_npcMover[0x90], g_npcProcess[0x400], g_npcCached[0x48], g_npcAnim[0x120];
static char g_rifle[0x200], g_minigun[0x200];
static float g_speedMult = 100.f;
static int g_formulaCalls = 0, g_pickRan = 0, g_moverRan = 0;
static UInt32 g_word = 0;          // the movement word the fake control function passes each frame
static bool g_menu = false;        // a menu is up: the control function does not run
static float g_mouse = 0.f;        // the turn the engine's look code applies in the next control frame (engine_model.h, LookYaw)
static int g_menuFrames = 0;
static bool g_npcWalks = false;    // the engine also picks animations for the fake person each frame
static float g_lastRead = 0.f;
// Version 20: the pad. With g_padOn the fake control function takes the pad's way while the stick is off its
// rest (engine_model.h, PadAxis and PadWord): the word has no 0x40 and one direction bit, with the walk, run
// and sneak bits of g_word. The pad state the plugin can read (engine.h, kPadLeftX) holds the same stick,
// unless a test adds g_stickLie to it or takes the state away.
static bool g_padOn = false;
static int g_stick[2] = { 0, 0 };      // the left stick, raw: x to the right, y forward
static int g_stickLie[2] = { 0, 0 };   // added to the pad state only, not to what the control function used
static bool g_padState = true;         // the engine holds a pad state (0x11F35C8)
static UInt32 g_engineWord = 0;        // the word the control function built this frame
static float g_travel = -100.f;        // the yaw the mover's update sends the character along this frame; -100: none

static float __cdecl StubWalkFormula(void*, void* weapon, void*, UInt32 sneaking, UInt32 holstered, UInt32 isCharacter,
	UInt32) {
	g_formulaCalls++;
	model::Gs g;
	g.base = Setting(kGS_MoveBaseSpeed);
	g.runMult = Setting(kGS_MoveRunMult);
	g.sneak = Setting(kGS_MoveSneakMult);
	g.noWeapon = Setting(kGS_MoveNoWeaponMult);
	g.twoHand = Setting(kGS_Move2HRPenalty);
	g.heavy = Setting(kGS_Move2HBigPenalty);
	return model::Walk(g, g_speedMult, weapon ? At<UInt8>(weapon, kWeapType) : -1, sneaking != 0, holstered != 0,
		isCharacter != 0);
}
// the engine's order: (owner, weapon, armor, holstered, isCharacter, sneaking, overencumbered)
static float __cdecl StubRunFormula(void* owner, void* weapon, void* armor, UInt32 holstered, UInt32 isCharacter,
	UInt32 sneaking, UInt32 over) {
	return StubWalkFormula(owner, weapon, armor, sneaking, holstered, isCharacter, over) * Setting(kGS_MoveRunMult);
}
static char* CachedOf(char* actor) { return At<char*>(At<char*>(actor, kActorProcess), kProcCachedValues); }
static float __fastcall StubGetWalkSpeed(char* actor, void*) { return At<float>(CachedOf(actor), kCachedWalkSpeed); }
static float __fastcall StubGetRunSpeed(char* actor, void*) { return At<float>(CachedOf(actor), kCachedRunSpeed); }
static void __fastcall StubPickAnimations(char*, void*) { g_pickRan++; }
static int g_setRotation = 0;       // calls of the heading's setter by the plugin
static bool g_engineTurns = false;  // the engine's own turn by an angle runs: its call of the setter is not the plugin's
static int g_setRefused = 0;        // calls of the setter that did nothing (version 15)
static void __fastcall StubSetRotation(char* actor, void*, float heading) {   // actor virtual +0x2C4
	// Version 15, as read from the game: 0x8A6A00 passes the angle on only while the life state is 0 or 4, and
	// 0x931B60 does nothing for a knocked down actor (its virtual +0x230). The heading stays.
	UInt32 life = At<UInt32>(actor, kActorLifeState);
	char* proc = At<char*>(actor, kActorProcess);
	if ((life != 0 && life != 4) || (proc && At<signed char>(proc, kProcKnocked) != 0)) {
		g_setRefused++;
		return;
	}
	if (g_engineTurns) {
		At<float>(actor, kRefHeading) = model::Angle2Pi(heading);   // 0x931B60 brings the angle into 0 .. 2 pi
		return;
	}
	At<float>(actor, kRefHeading) = heading;
	g_setRotation++;
}
// Version 13: the engine's turn by an angle at its address, byte for byte as read from the process image on
// 2026-11-28 (0x931D30 to 0x931D6D), so the plugin's patch inside it runs as it will in the game: push 0,
// call the virtual +0x2BC (the look heading), add the angle, call the virtual +0x2C4 (the heading's setter).
static const UInt8 kTurnByCode[] = {
	0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x08, 0x89, 0x4D, 0xFC, 0x6A, 0x00, 0x8B, 0x45, 0xFC, 0x8B, 0x10, 0x8B, 0x4D, 0xFC,
	0x8B, 0x82, 0xBC, 0x02, 0x00, 0x00, 0xFF, 0xD0, 0xD8, 0x45, 0x08, 0xD9, 0x5D, 0xF8, 0xD9, 0x45, 0xF8, 0x51, 0xD9,
	0x1C, 0x24, 0x8B, 0x4D, 0xFC, 0x8B, 0x11, 0x8B, 0x4D, 0xFC, 0x8B, 0x82, 0xC4, 0x02, 0x00, 0x00, 0xFF, 0xD0, 0x8B,
	0xE5, 0x5D, 0xC2, 0x04, 0x00 };
const UInt32 kLookHeadingFn = 0x00953F20;   // the player's virtual +0x2BC: the heading plus the seated rotation
static int g_lookHeadingCalls = 0, g_lookArgWrong = 0;
static float __fastcall StubLookHeading(char* actor, void*, UInt32 arg) {
	g_lookHeadingCalls++;
	if (arg != 0) g_lookArgWrong++;
	return model::Angle2Pi(At<float>(actor, kRefHeading) + At<float>(actor, kPcSeatedRotation));
}
typedef void(__fastcall* TurnBy_t)(char* actor, void* edx, float angle);
static void EngineTurnBy(char* actor, float angle) {
	g_engineTurns = true;
	reinterpret_cast<TurnBy_t>(kTurnByAngle)(actor, nullptr, angle);
	g_engineTurns = false;
}
// Version 14: the player's part of a talk's start and end at its address, byte for byte as read from the
// process image on 2026-11-28 (0x961D90 to 0x961DD9), so the plugin's patch inside it runs as it will in the
// game: call 0x9500A0, copy the seated rotation into 0x11E0D60 (start) or back from it (end), call the
// actor's part 0x933890 with the same flag.
static const UInt8 kTalkCode[] = {
	0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B, 0x4D, 0xFC, 0xE8, 0x01, 0xE3, 0xFE, 0xFF, 0x0F, 0xB6, 0x45, 0x08,
	0x85, 0xC0, 0x74, 0x11, 0x8B, 0x4D, 0xFC, 0xD9, 0x81, 0xE4, 0x06, 0x00, 0x00, 0xD9, 0x1D, 0x60, 0x0D, 0x1E, 0x01,
	0xEB, 0x0F, 0x8B, 0x55, 0xFC, 0xD9, 0x05, 0x60, 0x0D, 0x1E, 0x01, 0xD9, 0x9A, 0xE4, 0x06, 0x00, 0x00, 0x0F, 0xB6,
	0x45, 0x08, 0x50, 0x8B, 0x4D, 0xFC, 0xE8, 0xBC, 0x1A, 0xFD, 0xFF, 0x8B, 0xE5, 0x5D, 0xC2, 0x04, 0x00 };
const UInt32 kTalkResetFn = 0x009500A0;   // the function it calls first (camera state; nothing of it matters here)
const UInt32 kVirtTalk = 0x278;           // the player's vtable entry of 0x961D90
static int g_talkResets = 0, g_actorTalks = 0;
static UInt32 g_actorTalkArg = 99;
static void __fastcall StubTalkReset(char*, void*) { g_talkResets++; }
static void __fastcall StubActorTalk(char* actor, void*, UInt32 start) {
	if (actor != g_player) return;
	g_actorTalks++;
	g_actorTalkArg = start;
}
// the dialogue menu's call when a talk starts (1) and ends (0)
typedef void(__fastcall* Talk_t)(char* actor, void* edx, UInt32 start);
static void EngineTalk(bool start) {
	reinterpret_cast<Talk_t>(At<UInt32>(kVtblPlayer + kVirtTalk))(g_player, nullptr, start ? 1 : 0);
}
// Version 15: the function that clears the player's seated rotation at its address, byte for byte as read
// from the process image on 2026-11-28 (0x5098C0 to 0x5098D5: fldz; fstp [ecx + 0x6E4]), and the call of it
// in the furniture's activation (0x509849), which the plugin patches. EngineSeat is that call: a standing
// player takes a seat.
static const UInt8 kSeatZeroCode[] = {
	0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B, 0x45, 0xFC, 0xD9, 0xEE, 0xD9, 0x98, 0xE4, 0x06, 0x00, 0x00, 0x8B,
	0xE5, 0x5D, 0xC3 };
typedef void(__fastcall* SeatSite_t)(char* player, void* edx);
static SeatSite_t g_siteSeat;
static void EngineSeat() { g_siteSeat(g_player, nullptr); }
// Stewie's Tweaks, bTurnFurtherWhileSeated, as read from the DLL in FNV Wild Card (its function at
// DLL + 0x6C0C0, reached from the end of the engine's view switch, 0x9520E1): after a switch to first person,
// with the player's +0x64C zero, it cuts the seated rotation to +-2 rad.
static void StewieCut() {
	if (At<UInt8>(g_player, kPcWantThird)) return;
	float& seat = At<float>(g_player, kPcSeatedRotation);
	if (seat > 2.f) seat = 2.f;
	if (seat < -2.f) seat = -2.f;
}
static void __fastcall StubSetMovementFlags(char* mover, void*, UInt32 word) {
	g_moverRan++;
	At<UInt32>(mover, kPlayerMoverWord) = word;
}
// Version 8: the game's actor value read at 0x66EF50, thiscall (owner, actor value code) with a float
// result. The real one cuts a SPECIAL value to 1 to 10; this one returns what the test set, so the
// plugin's own cut is seen.
static float g_playerAgility = 5.f, g_npcAgility = 5.f;
static int g_avCalls = 0, g_avWrong = 0;
// version 24: the flank notice reads the player's Perception, Survival and Intelligence through the same
// function; those reads are counted apart and are not "wrong"
static float g_playerPer = 5.f, g_playerSurv = 30.f, g_playerInt = 5.f;
static int g_noticeAv = 0;
// version 30: F10 reads the squad members' Perception and Intelligence through the same function; those reads are
// answered by the F10 part below and are not "wrong" either
static bool (*g_squadAv)(void* owner, UInt32 code, float& value) = nullptr;
static float __fastcall StubActorValue(void* owner, void*, UInt32 code) {
	float squadValue = 0.f;
	if (g_squadAv && g_squadAv(owner, code, squadValue)) return squadValue;
	if (owner == g_player + kActorAvOwner && (code == kAV_Perception || code == kAV_Survival || code == kAV_Intelligence)) {
		g_noticeAv++;
		return code == kAV_Perception ? g_playerPer : code == kAV_Survival ? g_playerSurv : g_playerInt;
	}
	g_avCalls++;
	if (code != kAV_Agility) g_avWrong++;
	if (owner == g_player + kActorAvOwner) return g_playerAgility;
	if (owner == g_npc + kActorAvOwner) return g_npcAgility;
	g_avWrong++;
	return 5.f;
}

// A cdecl call site with `args` stack arguments, callable from here as a cdecl function at site - 4 * args.
static void* PutSiteCdecl(UInt32 site, UInt32 target, int args) {
	UInt32 at = site - 4 * args;
	for (int i = 0; i < args; i++) {
		UInt8 push[4] = { 0xFF, 0x74, 0x24, UInt8(4 * args) };
		memcpy(reinterpret_cast<void*>(at + 4 * i), push, 4);
	}
	At<UInt8>(site) = 0xE8;
	At<int>(site + 1) = int(target - (site + 5));
	UInt8 tail[4] = { 0x83, 0xC4, UInt8(4 * args), 0xC3 };       // add esp, 4 * args; ret
	memcpy(reinterpret_cast<void*>(site + 5), tail, 4);
	return reinterpret_cast<void*>(at);
}

typedef float(__cdecl* FormulaSite_t)(void*, void*, void*, UInt32, UInt32, UInt32, UInt32);
typedef float(__fastcall* SpeedSite_t)(char* actor, void* edx);
typedef void(__fastcall* PickSite_t)(char* actor, void* edx);
typedef void(__fastcall* MoverFn_t)(char* mover, void* edx, UInt32 word);
static FormulaSite_t g_siteWalk, g_siteRun;
static SpeedSite_t g_siteSpeed[kSpeedReadCount];
static PickSite_t g_sitePick[kPickCount];
const UInt32 kMoverFn = 0x009EA3E0;   // where the fake image keeps PlayerMover::SetMovementFlags
const int kPickControl = 9;           // the call at 0x9426AE, in the player's control function

static void* OwnerOf(char* actor) { return actor + kActorAvOwner; }
// the engine's CalculateWalkSpeed and CalculateRunSpeed for a person, through the patched sites
static float WalkOf(char* actor, void* weapon, bool holstered, bool sneaking = false, bool isCharacter = true) {
	return g_siteWalk(OwnerOf(actor), weapon, nullptr, sneaking, holstered, isCharacter, 0);
}
static float RunOf(char* actor, void* weapon, bool holstered, bool sneaking = false, bool isCharacter = true) {
	return g_siteRun(OwnerOf(actor), weapon, nullptr, holstered, isCharacter, sneaking, 0);
}

// The part of a frame that comes before the camera: the control function hands the movement word to the
// player's mover and picks the animations, which reads the speed when a direction is set.
static void Control() {
	if (g_menu) { g_menuFrames++; return; }
	// the look code runs before the word reaches the mover. For a standing, living player it calls the turn
	// by an angle (the game's bytes at 0x931D30, with the plugin's patch in them); seated, the seated rotation
	// takes the turn (engine_model.h, LookYaw)
	if (g_mouse != 0.f) {
		if (g_sit == 0 && At<UInt32>(g_player, kActorLifeState) == 0) EngineTurnBy(g_player, g_mouse);
		else model::LookYaw(At<float>(g_player, kRefHeading), At<float>(g_player, kPcSeatedRotation), g_mouse, g_sit,
			At<UInt32>(g_player, kActorLifeState));
		g_mouse = 0.f;
	}
	// The word: the keys' way passes g_word as the test wrote it. The pad's way (version 20) builds it from the
	// stick. Either way the control function then gives the mover a vector (0x94280B): one fixed axis times
	// the speed for the keys, the stick's x and y times a speed on the pad.
	UInt32 word = g_word;
	float vec[2] = { 266.f, 0.f };
	At<UInt8>(kPadPresent) = g_padOn && g_padState ? 1 : 0;
	At<short>(kPadLeftX) = short(g_stick[0] + g_stickLie[0]);
	At<short>(kPadLeftY) = short(g_stick[1] + g_stickLie[1]);
	if (g_padOn) {
		float x = model::PadAxis(g_stick[0]), y = model::PadAxis(g_stick[1]);
		UInt32 pad = model::PadWord(x, y, g_word & 0x0700);
		if (pad) {
			word = pad;
			vec[0] = x * 266.f * 4.25f;
			vec[1] = y * 266.f * 4.25f;
		}
	}
	g_engineWord = word;
	reinterpret_cast<MoverFn_t>(At<UInt32>(kVtblPlayerMover + kVirtSetMovementFlags))(g_mover, nullptr, word);
	float* held3 = &At<float>(g_mover, kPlayerMoverVector);
	held3[0] = vec[0];
	held3[1] = vec[1];
	held3[2] = 0.f;
	// the mover's update (0x9E9E50, called at 0x942830): which way the character travels this frame
	if (!model::MoverTravel(At<UInt32>(g_mover, kPlayerMoverWord), vec[0], vec[1], At<float>(g_player, kRefHeading), g_travel))
		g_travel = -100.f;
	g_sitePick[kPickControl](g_player, nullptr);
	// the engine reads the speed for the word its mover holds, and only on the ground
	UInt32 held = At<UInt32>(g_mover, kPlayerMoverWord);
	if ((held & kMoveDirections) && At<UInt32>(g_ctrl, kCtrlState) == 0)
		g_lastRead = g_siteSpeed[(held & kMoveRunning) ? 1 : 0](g_player, nullptr);
	if (g_npcWalks) {
		g_sitePick[1](g_npc, nullptr);
		g_siteSpeed[2](g_npc, nullptr);
	}
}

// ---- version 21: a combat group as far as the plugin reads it (engine.h, "the engine's group strategies"):
// three members with a controller and a combat state each, the engine's strategy update, and the value the two
// start tests read, which the engine leaves at INT_MIN.
static char g_group[0xD0], g_groupInfo[0x40], g_strategy[8], g_squadMembers[6 * 0x14];   // 0xD0 since version 24; six places since 45: TestRivalStub clears six
// version 26: the actors reach the start's space (+0x170), the controllers the target (+0xC0)
// version 34: 0x1A0, so the teammate byte at +0x18D (F7's candidate) lies inside the actor
static char g_squadActor[3][0x1A0], g_squadCtl[3][0x100], g_squadState[3][0x230], g_squadProc[2][8];
static UInt32 g_squadVtbl[0x120];
const UInt32 kStubActorController = 0xF0;   // where the fake actor keeps what its virtual +0x428 returns
const int kIntMin = int(0x80000000);
static int g_groupUpdates = 0, g_engineMax = kIntMin, g_engineMaxCalls = 0;
static const char g_iniNoStrategiesName[] = "bDisableCombatGroupStrategies:Combat";
static void __fastcall StubGroupUpdate(char*, void*) { g_groupUpdates++; }
static int __fastcall StubInfoMax(char*, void*) { g_engineMaxCalls++; return g_engineMax; }
static char* __fastcall StubGetController(char* actor, void*) { return At<char*>(actor, kStubActorController); }
typedef void(__fastcall* GroupSite_t)(char* group, void* edx);
typedef int(__fastcall* InfoSite_t)(char* info, void* edx);
static GroupSite_t g_siteGroupUpdate;
static InfoSite_t g_siteFlankMax, g_siteAmbushMax;

// ---- version 22: the pick's two start tests, asked through the strategies' vtables (engine.h, "The pick").
// Advance's is a flag here. Flank's is the engine's rule (engine_model.h) for the group above, two members
// with a gun and one without, and it reads the highest detection level through the call the plugin patched.
static char g_strategyAdvance[8];
static bool g_advanceEngine = true, g_flankRested = true, g_flankMixed = false;
static int g_advanceAsked = 0, g_flankAsked = 0;
typedef bool(__fastcall* CanStartFn_t)(char* strategy, void* edx, char* group, char* info);
static bool __fastcall StubAdvanceCanStart(char*, void*, char*, char*) { g_advanceAsked++; return g_advanceEngine; }
static int g_infoGuns = 2, g_infoOthers = 1;   // the info block's two lists (version 23: a pair is 2 and 0)
static bool __fastcall StubFlankCanStart(char*, void*, char*, char* info) {
	g_flankAsked++;
	return model::FlankCanStart(g_infoGuns, g_infoOthers, g_flankRested, g_siteFlankMax(info, nullptr), g_flankMixed);
}
// ---- version 24: the goals' table with 16 goal objects, two plans, the group's target list, and the HUD's
// message (engine.h, "The strength ratio and the planner's goal")
static char g_goals[16][8], g_plan[2][0x18], g_targets[2 * 0x68];
static int g_hudCalls = 0;
static bool g_hudArgsOk = false;
static float g_hudSeconds = 0.f;
static char g_hudText[256];   // version 34: a rival's text runs past 64 characters
static bool __cdecl StubQueueUIMessage(const char* text, UInt32 emotion, const char* icon, const char* sound, float seconds,
	bool next) {
	g_hudCalls++;
	strncpy_s(g_hudText, text ? text : "(null)", _TRUNCATE);
	g_hudSeconds = seconds;
	g_hudArgsOk = emotion == 0 && !icon && !sound && !next;
	return true;
}
// ---- version 25: the ratio gate (engine.h, "The ratio gate"). The time since the stamp (0x435E00) is the
// clock less the stamp, as the game's function computes it. The code round the call is the game's, entered
// through a thunk that puts the state at [ebp-0x34] as 0x9A1060 has it; its two ends return 1 (the engine goes
// on to weigh the man) or 0 (the ratio stays 100).
static float __fastcall StubTimeSince(float* stamp, void*) { return At<float>(kGameClock) - *stamp; }
const UInt32 kStubGateThunk = 0x009A1600, kGateShutAt = 0x009A1237;
typedef int(__stdcall* GateFn_t)(char* state);
static int Weighed(char* state) { return reinterpret_cast<GateFn_t>(kStubGateThunk)(state); }
static char g_squadState2b[0x230];   // member 2's state in a later fight
static char g_planFlee[0x18];
// ---- version 26: the flight place (engine.h, "The flight place"). The engine's function is a stub that answers
// with the branch the test picks, as the game's ways out write the place. Both call sites hold the game's bytes
// round the call; the test calls through whatever each site calls (the plugin's hook after the load). A worldspace
// with two exterior cells, an interior cell, the men's target, an ally, and a path object.
static char g_world26[0x80], g_worldUp[0x80], g_cellUp[0xC8], g_cellExt[0xC8], g_cellExt2[0xC8], g_cellIn[0xC8], g_target26[0x80], g_ally26[0x80];
static char g_path26[8];
static int g_fleeBranchStub = 0, g_fleeCalls = 0, g_fleeTypeSeen = -1;
static void* g_fleePathSeen = nullptr;
static char* g_fleeDoorSpace = nullptr;   // version 40: the cell a door leads to (null: g_cellIn)
static bool __fastcall StubFleePlace(char*, void*, void* path, char* place, int type) {
	g_fleeCalls++;
	g_fleePathSeen = path;
	g_fleeTypeSeen = type;
	switch (g_fleeBranchStub) {
	case 0:                                       // nothing (0x99F455: flag 1 through 0x99B540)
		At<UInt32>(place, kPlaceFlags) |= kPlaceFlagEmpty;
		break;
	case 1:                                       // an ally (0x997400: the reference, its point and space; 0x819A50)
		memcpy(place, &At<float>(g_ally26, kRefPos), 12);
		At<char*>(place, kPlaceSpace) = g_world26;
		At<char*>(place, kPlaceRef) = g_ally26;
		At<float>(place, kPlaceRadius) = 128.f;
		break;
	case 2:                                       // a door's far side and its cell (0x989010)
		At<float>(place, 0) = 512.f;
		At<float>(place, 4) = -256.f;
		At<char*>(place, kPlaceSpace) = g_fleeDoorSpace ? g_fleeDoorSpace : g_cellIn;
		break;
	case 3:                                       // cover near him (its space comes after the call, 0x99B520)
		At<float>(place, 0) = 1700.f;
		At<float>(place, 4) = 300.f;
		break;
	}
	return true;
}
typedef bool(__fastcall* FleeSite_t)(char* state, void* edx, void* path, char* place, int type);
static UInt32 SiteTarget(UInt32 site) { return site + 5 + At<int>(site + 1); }
// Through the call at a site, as the game's code makes it: to the target the site holds now.
static bool FleeAt(UInt32 site, char* state, void* path, char* place, int type) {
	return reinterpret_cast<FleeSite_t>(SiteTarget(site))(state, nullptr, path, place, type);
}
// A place as the engine makes it (0x97EE20): zero, -1 at +0x14.
static void NewPlace(char* place) {
	memset(place, 0, kPlaceSize);
	At<int>(place, 0x14) = -1;
}
// ---- version 23: Advance's go-on test (the vtable's third entry; the engine's is "a member has role 4")
static bool g_goesOnEngine = true;
static int g_goesOnAsked = 0;
typedef bool(__fastcall* GoesOnFn_t)(char* strategy, void* edx, char* group);
static bool __fastcall StubAdvanceGoesOn(char*, void*, char*) { g_goesOnAsked++; return g_goesOnEngine; }
// "the two sides stand among each other" (0x9899A0), which the plugin calls itself: the flag of Flank's stub
static int g_mixedAsked = 0;
static bool __fastcall StubSidesMixed(char*, void*) { g_mixedAsked++; return g_flankMixed; }
// Asked as the group's update asks it: through the running strategy's vtable.
static bool AskGoesOn() {
	char* s = At<char*>(kStrategyTable + 4 * kStrategyTypeAdvance);
	return reinterpret_cast<GoesOnFn_t>(At<UInt32>(At<UInt32>(s, 0) + kVirtStrategyGoesOn))(s, nullptr, g_group);
}
// The start test of the strategy at a table index, asked as the pick asks it: through the object's vtable.
static bool AskStart(int type) {
	char* s = At<char*>(kStrategyTable + 4 * type);
	return reinterpret_cast<CanStartFn_t>(At<UInt32>(At<UInt32>(s, 0)))(s, nullptr, g_group, g_groupInfo);
}
// The pick (0x9900F0) over the two strategies the test has; -1 for none.
static int StubPick() {
	char* running = At<char*>(g_group, kGroupStrategy);
	for (int type = kStrategyTypeAdvance; type <= kStrategyTypeFlank; type++) {
		if (At<char*>(kStrategyTable + 4 * type) == running) return type;
		if (AskStart(type)) return type;
	}
	return -1;
}

// ---- version 30: F10, the flight decision (engine.h, "F10"; docs/feature-plan.md, F10). The engine's ratio test
// (0x9A1380) starts with the game's bytes, leaves its frame again and goes on in a stub that gives the answer the
// test sets; its three call sites hold the game's bytes round the call. Everything F10 reads the game through is a
// stub with values the test sets: a target's strength (0x8ACBE0) and whether the group's sum leaves it out
// (0x8A6650), the detection level (0x8A81E0), the level (0x87F9F0), the actor value owner's three virtuals, the base
// form's own confidence (its component at +0x100), and the reference's ExtraLeveledCreature (0x410220). The squad's
// enemy is an actor without a combat state; a DataHandler lists two loaded plugins for the table's file.
static bool g_ratioEngine = false;            // the engine's answer
static int g_ratioCalls = 0;
static bool __fastcall StubRatioTest(char*, void*) { g_ratioCalls++; return g_ratioEngine; }
typedef bool(__fastcall* RatioSite_t)(char* state, void* edx);
// Through the call at one of the three sites, as the game's code makes it.
static bool RatioAt(int site, char* state) {
	return reinterpret_cast<RatioSite_t>(SiteTarget(kRatioTestSite[site]))(state, nullptr);
}
// version 33: the base cost by action type (0x979E40), thiscall (action; controller, x) -> float, ret 8; its two calls in
// the costs of the plain ranged attack and the move with fire hold the game's bytes round the call
static float g_baseCost = 1.5f;
static int g_baseCostCalls = 0;
static float __fastcall StubBaseCost(char*, void*, char*, void*) { g_baseCostCalls++; return g_baseCost; }
typedef float(__fastcall* CostSite_t)(char* action, void* edx, char* controller, void* x);
static char g_costAction[0x20];
// Through the call at one of the two sites, as the game's code makes it.
static float CostAt(int site, char* controller) {
	return reinterpret_cast<CostSite_t>(SiteTarget(kCostSite[site]))(g_costAction, nullptr, controller, nullptr);
}
// ---- version 42: the blow's two cost calls and the range function (0x9A9180), which writes what the test set
static float MeleeCostAt(int site, char* controller) {
	return reinterpret_cast<CostSite_t>(SiteTarget(kMeleeCostSite[site]))(g_costAction, nullptr, controller, nullptr);
}
static float ThrownCostAt(int site, char* controller) {   // version 43
	return reinterpret_cast<CostSite_t>(SiteTarget(kThrownCostSite[site]))(g_costAction, nullptr, controller, nullptr);
}
static float g_rangeGame[3] = { 256.f, 30720.f, 3072000.f };
static int g_rangeCalls = 0;
static void __cdecl StubRange(char*, char*, float* mn, float* mx, float* absolute) {
	g_rangeCalls++;
	*mn = g_rangeGame[0]; *mx = g_rangeGame[1]; *absolute = g_rangeGame[2];
}
typedef void(__cdecl* RangeSite_t)(char* controller, char* weapon, float* mn, float* mx, float* absolute);
// Through the call at one of the two sites: true when the three values come back as named.
static bool RangeIs(int site, char* controller, char* weapon, float mn, float mx, float absolute) {
	float r[3] = { -1.f, -1.f, -1.f };
	reinterpret_cast<RangeSite_t>(SiteTarget(kRangeSite[site]))(controller, weapon, &r[0], &r[1], &r[2]);
	return r[0] == mn && r[1] == mx && r[2] == absolute;
}
// version 44: the ground's three engine functions. The view test hides every point north of a line, the height is one number,
// the cover search asked alone writes one point. g_groundFault makes the view test read an address without memory.
static float g_hideLine = 1e9f, g_groundZ = 10.f, g_cover44[2] = { 500.f, 2800.f };
static int g_viewCalls = 0, g_heightCalls = 0, g_coverCalls = 0, g_viewBad = 0;
static bool g_cover44Found = true, g_groundFault = false;
static char g_tes[0x30], g_grid44[0x14], g_land44[0x2C], g_plan44[0x18], g_state44[2][0x230];
static char* g_cells44[25];
static char* g_viewActor = nullptr;            // the target actor of the last view test
// version 48: CombatActionHide's execute function: it makes the Hide with the step's time and stores it at the controller's +0x88
static char g_action48[0x10], g_hide48[0x40];
static UInt32 g_hideVtbl48 = kVtblProcHide, g_hideState48 = 0;
static int g_hideCalls48 = 0, g_hideBad48 = 0;
static void __fastcall StubHideExecute(void* action, void*, char* controller, int value) {
	g_hideCalls48++;
	if (action != g_action48) g_hideBad48++;
	memset(g_hide48, 0xCC, sizeof(g_hide48));
	At<UInt32>(g_hide48, 0) = g_hideVtbl48;
	At<UInt32>(g_hide48, kProcedureState) = g_hideState48;
	At<float>(g_hide48, kHideTime) = float(value);
	At<UInt8>(g_hide48, kHideGivesUp) = 0;
	At<char*>(controller, kControllerProcedure2) = g_hide48;
}
typedef void(__fastcall* HideSlot_t)(void* action, void* edx, char* controller, int value);
// version 45: the shooter's place. With g_sees45 set the view test is asked for g_shooter45: he looks from a point at the player,
// or, where his body stands in the way, the player looks at the point with him as the target actor. g_hill45 is the height a unit
// of x adds. The cover search asked for types 2, 4 and 5 leaves its mark in the place and answers g_find45.
static bool (*g_sees45)(const float* point) = nullptr;
static char* g_shooter45 = nullptr;
static int g_viewTurned = 0, g_find45 = 0, g_findCalls45 = 0;
static float g_hill45 = 0.f;
static char g_path45[0x78], g_world45[0x5C], g_plan45[0x18];
static bool __cdecl StubViewTest(char* looker, char* target, const float* from, const float* to, int, int layer) {
	g_viewCalls++;
	g_viewActor = target;
	if (g_sees45) {
		const bool turned = looker == g_player;
		const float* point = turned ? to : from;
		g_viewTurned += turned;
		if (memcmp(turned ? from : to, &At<float>(g_player, kRefPos), 12) || target != (turned ? g_shooter45 : g_player) ||
			(!turned && looker != g_shooter45) || layer != -1) g_viewBad++;
		return g_groundFault ? At<UInt8>(0x10u) != 0 : g_sees45(point);
	}
	if (looker != g_player || layer != -1 || from[1] != At<float>(g_player, kRefPos + 4)) g_viewBad++;
	if (g_groundFault) return At<UInt8>(0x10u) != 0;
	return !(to[1] > g_hideLine);
}
static bool __fastcall StubTerrainHeight(char* tes, void*, const float* xy, float* height) {
	g_heightCalls++;
	*height = g_groundZ + g_hill45 * xy[0];
	return tes == g_tes;
}
static bool __fastcall StubCoverSearch(char* state, void*, void* weapon, char* query, void*, char* place, int type) {
	if (type != 10) {
		g_findCalls45++;
		At<float>(place, 0) = 900.f;
		At<float>(place, 4) = 800.f;
		At<char*>(place, kPlaceRef) = g_player;
		return g_find45 && weapon == reinterpret_cast<void*>(0x1234) && query == state + kStateCoverQuery;
	}
	g_coverCalls++;
	if (weapon || query != state + kStateCoverQuery || type != 10) return false;
	At<float>(place, 0) = g_cover44[0];
	At<float>(place, 4) = g_cover44[1];
	return g_cover44Found;
}
// The call at 0x9AAC5B as the world state's builder makes it: ECX the state, EBP the builder's frame; what it returns.
static __declspec(naked) char* __cdecl RoleSiteCall(char* state, char* frame, UInt32 target) {
	__asm {
		push ebp
		push ebx
		push esi
		push edi
		mov ecx, dword ptr [esp + 20]
		mov ebp, dword ptr [esp + 24]
		mov eax, dword ptr [esp + 28]
		call eax
		pop edi
		pop esi
		pop ebx
		pop ebp
		ret
	}
}
// The role in a world state built for the actor with this strategy: property 0x13, or -1 when the call's answer or another
// property is wrong.
static int PlannedRole(char* actor, char* state, char* strategy) {
	static char frame[0x100];
	char* ebp0 = frame + 0xC0;
	memset(g_world45, 0, sizeof(g_world45));
	if (strategy) At<int>(g_world45, 4 * kPropertyRole) = 7;            // the engine wrote the group's role
	*reinterpret_cast<char**>(ebp0 - kRoleFrameWorldBelow) = g_world45;
	*reinterpret_cast<char**>(ebp0 - kRoleFrameActorBelow) = actor;
	*reinterpret_cast<char**>(ebp0 - kRoleFrameStrategyBelow) = strategy;
	const bool same = RoleSiteCall(state, ebp0, SiteTarget(kSiteRole)) == At<char*>(state, 0x90);
	for (int i = 0; i < 23; i++) if (i != kPropertyRole && At<int>(g_world45, 4 * i)) return -1;
	return same ? At<int>(g_world45, 4 * kPropertyRole) : -1;
}
typedef bool(__fastcall* CoverSite_t)(char* state, void* edx, void* weapon, char* query, void* path, char* place, int type);
static char g_tacInfo[2][0x10], g_tacKnife[0x130], g_tacPistol[0x130], g_tacRifle[0x130], g_tacProc[2][0x330], g_tacState[2][0x230];
static char g_f10Enemy[0x1A0],g_f10EnemyProc[0x120], g_f10Proc0[0x120], g_f10Info[0x10], g_f10Gun[0x130];
// base forms: 0 the Ranger's (00174084), 1 the entry a leveled list picked (001689CF, a Jackal), 2 a creature that
// the table does not list (type 6), 3 the base placed for the leveled man (1B000801), 4 his base now (a temporary form)
static char g_f10Base[5][0x140], g_f10Extra[0x14], g_f10Dh[0x230], g_f10Mod[2][0x410];
static char g_f10State1b[0x230];              // member 1's combat state in the fight a script starts
static UInt32 g_f10OwnerVtbl[4], g_f10FormVtbl[4];
static float g_f10Strength = 600.f;           // the enemy's (0x8ACBE0)
static bool g_f10Rejected = false;            // the group's sum leaves the enemy out (0x8A6650)
static int g_f10Detect[3] = { 3, 3, 3 };      // each member's detection level of the enemy
static int g_f10DetectCalls = 0, g_f10AvReads = 0;
static unsigned short g_f10Level[3] = { 10, 40, 10 };
static float g_f10Per[3] = { 8.f, 10.f, 5.f }, g_f10Int[3] = { 6.f, 10.f, 5.f };
static float g_f10Health[3] = { 100.f, 100.f, 100.f };   // of a base Health of 100
static int g_f10Conf[3] = { 3, 4, 3 }, g_f10FormConf[5] = { 3, 3, 3, 3, 4 };
static int g_f10ExtraFor = -1;                // the member whose reference holds an ExtraLeveledCreature
static int MemberOf(const char* actor) {
	for (int i = 0; i < 3; i++) if (actor == g_squadActor[i]) return i;
	return -1;
}
static int OwnerMember(const void* owner) {
	for (int i = 0; i < 3; i++) if (owner == g_squadActor[i] + kActorAvOwner) return i;
	return -1;
}
static float g_f10PlayerStrength = -5.f;      // version 41, second build: the player's (below 0: left out of the targets)
static float __fastcall StubStrengthOf(char* actor, void*, float scale) {
	if (actor == g_player && scale == -1.f) return g_f10PlayerStrength;
	return actor == g_f10Enemy && scale == -1.f ? g_f10Strength : -5.f;
}
static bool __fastcall StubStrengthRejects(char* actor, void*, int arg) { return actor == g_f10Enemy && arg == 0 && g_f10Rejected; }
static int __fastcall StubDetection(char* actor, void*, char* target) {
	g_f10DetectCalls++;
	int i = MemberOf(actor);
	return i >= 0 && target == g_f10Enemy ? g_f10Detect[i] : 0;
}
static unsigned short __fastcall StubGetLevel(char* actor, void*) {
	int i = MemberOf(actor);
	return i >= 0 ? g_f10Level[i] : static_cast<unsigned short>(1);
}
// version 37: the guard at Set3D (set3d_guard.h): the call site in Set3D, the function it calls, and the two vtables whose
// virtual at +0x10 the guard asks (0 for a NiNode, the node for a BSFadeNode)
const UInt32 kStubSet3DSite = 0x00570D97, kStubSetFadeRef = 0x0056C7D0;
const UInt32 kStubVtblNiNode = 0x0109B5AC, kStubVtblFadeNode = 0x010A8F90;
static void* __fastcall StubNiNodeAsFade(void*, void*) { return nullptr; }
static void* __fastcall StubFadeNodeAsFade(void* self, void*) { return self; }
// version 35: one reference may hold an ExtraEnableStateParent (type 0x37) whose parent, at +0xC, is g_rvParentRef
static char g_rvParentRef[0x40], g_rvParentExtra[0x10];
static char* g_rvParentOf = nullptr;
// version 47: the faction changes (type 0x5E, a list at +0xC) of member 1 and of the player; null: none
static char* g_rvManFc = nullptr;
static char* g_rvPlayerFc = nullptr;
static int g_f10Aggr = 0;                 // member 1's Aggression
static void* __fastcall StubExtraByType(void* list, void*, UInt32 type) {
	if (type == kExtraFactionChanges)
		return list == g_squadActor[1] + kRefExtraList ? g_rvManFc : list == g_player + kRefExtraList ? g_rvPlayerFc : nullptr;
	if (g_rvParentOf && list == g_rvParentOf + kRefExtraList && type == kExtraEnableParent) return g_rvParentExtra;
	return g_f10ExtraFor >= 0 && list == g_squadActor[g_f10ExtraFor] + kRefExtraList && type == kExtraLeveledCreature ?
		g_f10Extra : nullptr;
}
static int __fastcall StubOwnerBaseInt(void* owner, void*, UInt32 code) {
	return OwnerMember(owner) >= 0 && code == kAV_Health ? 100 : 0;
}
static int __fastcall StubOwnerInt(void* owner, void*, UInt32 code) {
	int i = OwnerMember(owner);
	if (i == 1 && code == kAV_Aggression) return g_f10Aggr;   // version 47
	return i >= 0 && code == kAV_Confidence ? g_f10Conf[i] : 0;
}
static float __fastcall StubOwnerFloat(void* owner, void*, UInt32 code) {
	int i = OwnerMember(owner);
	return i >= 0 && code == kAV_Health ? g_f10Health[i] : 0.f;
}
static int __fastcall StubFormInt(void* component, void*, UInt32 code) {
	for (int b = 0; b < 5; b++)
		if (component == g_f10Base[b] + kBaseAvComponent) return code == kAV_Confidence ? g_f10FormConf[b] : 0;
	return 0;
}
static bool F10SquadAv(void* owner, UInt32 code, float& value) {
	int i = OwnerMember(owner);
	if (i < 0 || (code != kAV_Perception && code != kAV_Intelligence)) return false;
	g_f10AvReads++;
	value = code == kAV_Perception ? g_f10Per[i] : g_f10Int[i];
	return true;
}
// xNVSE's command table (interface 3) with one command, StartCombat (opcode 0x1016): its long name at +0, its execute
// at +0x18. The execute is the game's function, a stub here: it gives the man a new combat state when the test has one
// ready, as the engine does when the order starts a fight.
static char g_cmdStartCombat[0x30];
static const char g_cmdStartCombatName[] = "StartCombat";
static int g_startCombatCalls = 0;
static char* g_startCombatThis = nullptr;
static char* g_startCombatNewState = nullptr;   // the state the order gives the man; null: he keeps his
static bool StubStartCombat(void*, void*, char* thisObj, void*, void*, void*, double* result, UInt32*) {
	g_startCombatCalls++;
	g_startCombatThis = thisObj;
	if (g_startCombatNewState && thisObj) {
		char* controller = At<char*>(thisObj, kStubActorController);
		if (controller) At<char*>(controller, kControllerState) = g_startCombatNewState;
	}
	if (result) *result = 1.0;
	return true;
}
typedef bool (*CmdExecute_t)(void* paramInfo, void* scriptData, char* thisObj, void* containingObj, void* scriptObj,
	void* eventList, double* result, UInt32* opcodeOffsetPtr);
static void* CmdGetByOpcode(UInt32 opcode) { return opcode == kOpStartCombat ? g_cmdStartCombat : nullptr; }
struct CommandTable {
	UInt32 version; void* (*Start)(); void* (*End)(); void* (*GetByOpcode)(UInt32); void* (*GetByName)(const char*);
};
static CommandTable g_cmdTable = { 1, nullptr, nullptr, CmdGetByOpcode, nullptr };
// The table's file as tools/f10_table.py writes it: 6 kinds, the two fallbacks, a class, a creature type, 4 bases (one
// of a plugin that is not loaded) and a line that is not understood.
static const char g_f10TableText[] =
	"; the stub test's table\n"
	"K\tncr_ranger\tfull\t0.85\t0.45\t0.4\t5\t25\t35\t35\t0.1\t0.9\t1.5\n"   // version 46: the seven by kind
	"K\tjackal\tfull\t0.25\t0.7\t0.3\n"
	"K\trobot\tnone\t0.5\t1\t0\n"
	"K\tby_entry\tentry\t0\t0\t0\n"
	"K\tnpc_default\tfull\t0.5\t0.6\t0.3\n"
	"K\tcreature_default\tfull\t0.3\t0.7\t0.3\n"
	"D\tnpc_default\tcreature_default\n"
	"C\tFalloutNV.esm\t08D424\tncr_ranger\n"
	"T\t6\trobot\n"
	"B\tFalloutNV.esm\t174084\tncr_ranger\t-\n"
	"B\tFalloutNV.esm\t1689CF\tjackal\t3\n"
	"B\tStub.esp\t000801\tby_entry\t-\n"
	"B\tMissing.esp\t000802\tjackal\t-\n"
	"X\twhat\n";

// ---- version 28: NPC sight (engine.h, "NPC sight"). The formula at 0x642ED0 is the model (engine_model.h, SightV); its
// entry notes EBP and the return address it was called with. The call site 0x8A152D stands as in the game, followed by
// a ret where the game goes on (0x8A1535): CallSightSite pushes the 25 arguments, sets EBP to a fake frame of 0x8A0D10
// and jumps to the site, so the formula (or the plugin's hook) finds the stack and EBP as the game's call leaves them.
static sight::Args g_sightGot;            // what the formula got last
static int g_sightFormulaCalls = 0;
static UInt32 g_sightEbpSeen = 0, g_sightRetSeen = 0;
static UInt32 g_stubSightFn = 0;          // StubSightFormula, for the entry's jump
static UInt32 g_sightSiteAt = kSiteSightFormula;
static model::SightGs g_sightGs;
static char g_sightStack[0x200];          // the fake frame of 0x8A0D10: EBP at +0x100
static char g_npc2[0x200];                // a second person, for rows between NPCs
static const char g_sneakMaxName[] = "fSneakMaxDistance";
static int __cdecl StubSightFormula(sight::Args a) {
	g_sightFormulaCalls++;
	g_sightGot = a;
	return model::SightV(a, g_sightGs);
}
static __declspec(naked) void StubSightEntry() {
	__asm {
		mov dword ptr [g_sightEbpSeen], ebp
		mov eax, dword ptr [esp]
		mov dword ptr [g_sightRetSeen], eax
		jmp dword ptr [g_stubSightFn]
	}
}
static __declspec(naked) int __cdecl CallSightSite(const sight::Args* args, char* frame) {
	__asm {
		push ebp
		push esi
		push edi
		mov esi, dword ptr [esp + 16]
		mov edx, dword ptr [esp + 20]
		call push_args                       // comes back here from the ret at 0x8A1535
		pop edi
		pop esi
		pop ebp
		ret
	push_args:
		sub esp, 0x64
		mov edi, esp
		mov ecx, 25
		cld
		rep movsd
		mov ebp, edx
		jmp dword ptr [g_sightSiteAt]
	}
}
// What the detection update reads as the radius of NPC targets: mov ecx, [0x8E4771's address]; call 0x403E20 (lea eax,
// [ecx+4]); fld [eax].
static float RadiusRead() { return At<float>(At<UInt32>(kSightRadiusAt + 1) + 4); }
// The bytes at `from` against `bytes`, skipping the rel32 of the call at `site` (0: none), as the plugin reads them.
static bool BytesEqualSkipping(UInt32 from, const UInt8* bytes, UInt32 size, UInt32 site) {
	for (UInt32 k = 0; k < size; k++) {
		UInt32 at = from + k;
		if (site && at > site && at < site + 5) continue;
		if (At<UInt8>(at) != bytes[k]) return false;
	}
	return true;
}

// ---- version 31: [Rumble] (engine.h, "Rumble"). The rumble function's nine first bytes as read from the game, then out
// of its frame again (mov esp, ebp; pop ebp) and on in StubRumble with ECX still the input object; StubRumble notes what
// arrived and returns with ret 0x1C, as the game's function does. Each call place holds `call 0xA255B0; ret`. The second
// lock pick place (0x78FC36) is not a call when the plugin patches the entry and becomes one afterwards, and 0xA25700 is a
// place no kind names. RunRumbleAt pushes the seven arguments of g_rumbleArgs, sets ECX and jumps to the place in
// g_rumbleAt, and notes ESP before and after the call.
static int g_rumbleRan = 0;
static char* g_rumbleThisSeen = nullptr;
static UInt32 g_rumbleGot[7];
static UInt32 g_rumbleArgs[7];
static char g_rumbleInput[0x20];
static UInt32 g_rumbleAt = 0, g_rumbleEspIn = 0, g_rumbleEspOut = 0;
const UInt32 kRumbleOtherSite = 0x00A25700;
const UInt32 kRumbleLateSite = 0x0078FC36;    // rumble::kCallSites[4]
static void __fastcall StubRumble(char* input, void*, UInt32 a1, UInt32 a2, UInt32 a3, UInt32 a4, UInt32 a5, UInt32 a6,
	UInt32 a7) {
	g_rumbleRan++;
	g_rumbleThisSeen = input;
	const UInt32 got[7] = { a1, a2, a3, a4, a5, a6, a7 };
	memcpy(g_rumbleGot, got, sizeof(got));
}
static __declspec(naked) void RunRumbleAt() {
	__asm {
		mov dword ptr [g_rumbleEspIn], esp
		call push_args                       // comes back here from the ret after the place's call
		mov dword ptr [g_rumbleEspOut], esp
		ret
	push_args:
		push dword ptr [g_rumbleArgs + 24]
		push dword ptr [g_rumbleArgs + 20]
		push dword ptr [g_rumbleArgs + 16]
		push dword ptr [g_rumbleArgs + 12]
		push dword ptr [g_rumbleArgs + 8]
		push dword ptr [g_rumbleArgs + 4]
		push dword ptr [g_rumbleArgs]
		mov ecx, offset g_rumbleInput
		jmp dword ptr [g_rumbleAt]
	}
}
static void PutRumbleCall(UInt32 site) {
	At<UInt8>(site) = 0xE8;
	At<int>(site + 1) = int(kRumbleFn - (site + 5));
	At<UInt8>(site + 5) = 0xC3;
}
// One call from `site`: what arrived at the game's function, if anything, and whether ECX and ESP were as the caller left
// them. The game's other arguments are fixed odd values, so a change to any of them shows.
struct RumbleCall { bool arrived = false, othersSame = false, allSame = false, ecxOk = false, espOk = false; float left = -1.f, right = -1.f; };
static RumbleCall Rumble(UInt32 site, float left, float right, UInt32 ms, UInt32 force = 0) {
	memcpy(&g_rumbleArgs[0], &left, 4);
	memcpy(&g_rumbleArgs[1], &right, 4);
	g_rumbleArgs[2] = ms;
	g_rumbleArgs[3] = 0x11;
	g_rumbleArgs[4] = 0x22;
	g_rumbleArgs[5] = 1;
	g_rumbleArgs[6] = force;
	memset(g_rumbleGot, 0xCD, sizeof(g_rumbleGot));
	g_rumbleThisSeen = nullptr;
	int ran = g_rumbleRan;
	g_rumbleAt = site;
	RunRumbleAt();
	RumbleCall c;
	c.arrived = g_rumbleRan == ran + 1;
	memcpy(&c.left, &g_rumbleGot[0], 4);
	memcpy(&c.right, &g_rumbleGot[1], 4);
	c.othersSame = memcmp(&g_rumbleGot[2], &g_rumbleArgs[2], 5 * 4) == 0;
	c.allSame = memcmp(g_rumbleGot, g_rumbleArgs, sizeof(g_rumbleArgs)) == 0;
	c.ecxOk = !c.arrived || g_rumbleThisSeen == g_rumbleInput;
	c.espOk = g_rumbleEspIn == g_rumbleEspOut;
	return c;
}

// ---- version 34: F7, rivals (docs/feature-plan.md, F7). xNVSE's console (1), script (6) and serialization (0) interfaces
// as 6.3.10 lays them out, each recording what it gets; the game's form map at 0x11C54C0 with a fixed pool of entries;
// GameDaysPassed; the references the spawn function makes; and a probe that runs a group update on another thread from
// inside each line and call: it gets through only when the plugin does not hold the squad lock then.
struct RvConsole { UInt32 version; bool (*RunScriptLine)(const char*, void*); bool (*RunScriptLine2)(const char*, void*, bool); };
struct RvElement { union { char* str; void* form; double num; }; UInt8 type; };
struct RvScript {
	bool (*CallFunction)(void*, void*, void*, RvElement*, UInt8, ...);
	UInt32 (*GetFunctionParams)(void*, UInt8*);
	void* ExtractArgsEx; void* ExtractFormatStringArgs; void* CallFunctionAlt;
	void* (*CompileScript)(const char*);
};
typedef void (*RvSerCallback)(void*);
struct RvSer {
	UInt32 version;
	void (*SetSave)(UInt32, RvSerCallback); void (*SetLoad)(UInt32, RvSerCallback); void (*SetNewGame)(UInt32, RvSerCallback);
	bool (*WriteRecord)(UInt32, UInt32, const void*, UInt32); bool (*OpenRecord)(UInt32, UInt32);
	bool (*WriteRecordData)(const void*, UInt32); bool (*GetNextRecordInfo)(UInt32*, UInt32*, UInt32*);
	UInt32 (*ReadRecordData)(void*, UInt32); bool (*ResolveRefID)(UInt32, UInt32*);
};
// the form map: { next, ID, form } entries in 37 buckets
struct RvMapEntry { RvMapEntry* next; UInt32 id; char* form; };
const UInt32 kRvBuckets = 37;
static char g_rvMap[0x10], g_rvDays[0x28], g_rvBase2[0x140];
static RvMapEntry* g_rvBucket[kRvBuckets];
static RvMapEntry g_rvEntries[96];
static int g_rvEntryCount = 0;
static void MapPut(UInt32 id, char* form) {
	for (RvMapEntry* e = g_rvBucket[id % kRvBuckets]; e; e = e->next)
		if (e->id == id) { e->form = form; return; }
	if (g_rvEntryCount >= 96) return;
	RvMapEntry* e = &g_rvEntries[g_rvEntryCount++];
	e->id = id;
	e->form = form;
	e->next = g_rvBucket[id % kRvBuckets];
	g_rvBucket[id % kRvBuckets] = e;
}
// the references the spawn function made: an NPC of the base at the player's place plus the offsets, in the player's cell,
// in high process with a weapon slot; StartCombat gives one a controller, EquipItem of the test's weapon puts it in his hand
// version 40: three extra men, three more groups and their member lists (block (11))
static char g_escX[3][0x1A0], g_escGroups[4][0xD0], g_escMembers[5][6 * 0x14];   // version 41: a fourth group
const int kRvActors = 16;   // 6 until version 38, 9 until version 46; version 47's party of a faction spawns five more
static char g_rvActor[kRvActors][0x1A0], g_rvProc[kRvActors][0x120], g_rvInfo[kRvActors][0x10], g_rvCtl[kRvActors][0x100];
static int g_rvSpawned = 0, g_rvCalls = 0, g_rvBadCalls = 0, g_rvCountAnswer = 0, g_rvCountRadius = -1;
static bool g_rvSpawnFail = false;
static bool g_rvRefuseDisable = false;   // version 35: the model engine ignores every Disable
static int g_rvSpawnWrong = -1;          // version 39: the spawn with this index gives a reference of another base
static std::vector<UInt32> g_rvSpawnBases;
static std::vector<std::string> g_rvLines;           // "%08X: text", the calling reference's ID first
static std::string g_rvCompiled[2];
static char g_rvSpawnScript[4], g_rvCountScript[4];
static UInt32 g_rvOpcodeBase = 0;
static bool g_rvProbe = false;
static int g_rvProbes = 0, g_rvLockWaits = 0;
static DWORD WINAPI RvProbeThread(void*) {
	g_siteGroupUpdate(g_group, nullptr);
	return 0;
}
static void RvProbe() {
	if (!g_rvProbe) return;
	HANDLE h = CreateThread(nullptr, 0, RvProbeThread, nullptr, 0, nullptr);
	if (!h) return;
	g_rvProbes++;
	if (WaitForSingleObject(h, 2000) != WAIT_OBJECT_0) g_rvLockWaits++;
	CloseHandle(h);
}
// The engine's disable list: Cmd_Disable only adds the reference (0x5AA500); the main update of a later frame empties the
// list and sets the bit (0x5AA720, called from 0x86E650). Here the next message 20 empties it first.
static std::vector<char*> g_rvDisableQueue;
static int RvIndex(const char* ref) {
	for (int k = 0; k < kRvActors; k++) if (ref == g_rvActor[k]) return k;
	return -1;
}
// Version 49: the engine's own function behind Disable (0x5AA500): it puts any reference on the list, with a parent or not
static int g_rvListCalls = 0, g_rvListFade = -1;
static void* g_rvListRef = nullptr;
static bool g_rvListRefuse = false, g_rvListFault = false;
static void __cdecl StubDisableListAdd(void* ref, int fade) {
	RvProbe();
	g_rvListCalls++;
	g_rvListFade = fade;
	g_rvListRef = ref;
	if (g_rvListFault) *reinterpret_cast<volatile int*>(4) = 1;
	if (!g_rvListRefuse) g_rvDisableQueue.push_back(static_cast<char*>(ref));
}
static bool RvRunLine2(const char* text, void* ref, bool) {
	RvProbe();
	char* r = static_cast<char*>(ref);
	char line[192];
	_snprintf_s(line, sizeof(line), _TRUNCATE, "%08X: %s", r ? At<UInt32>(r, kFormRefId) : 0, text);
	g_rvLines.push_back(line);
	if (!r) return true;
	int k = RvIndex(r);
	// as the engine: set at the next frame (Message); ignored for a reference with an enable state parent (Cmd_Disable's
	// check, 0x56A9F0) and, for version 35's test, when the model refuses
	if (!strcmp(text, "Disable")) { if (!g_rvRefuseDisable && r != g_rvParentOf) g_rvDisableQueue.push_back(r); }
	else if (!strcmp(text, "StartCombat player") && k >= 0) At<char*>(r, kStubActorController) = g_rvCtl[k];
	else if (!strncmp(text, "EquipItem ", 10) && k >= 0 && strtoul(text + 10, nullptr, 16) == At<UInt32>(g_weapon, kFormRefId))
		At<char*>(g_rvInfo[k], 8) = g_weapon;
	return true;
}
static bool RvRunLine(const char* text, void* ref) { return RvRunLine2(text, ref, false); }
static RvConsole g_rvConsole = { 3, RvRunLine, RvRunLine2 };
static bool RvCall(void* script, void*, void*, RvElement* result, UInt8 n, ...) {
	RvProbe();
	g_rvCalls++;
	if (result) memset(result, 0, sizeof(*result));
	bool ok = false;
	va_list a;
	va_start(a, n);
	if (script == g_rvSpawnScript && n == 4 && result) {
		char* base = va_arg(a, char*);
		int dx = va_arg(a, int), dy = va_arg(a, int), dz = va_arg(a, int);
		g_rvSpawnBases.push_back(base ? At<UInt32>(base, kFormRefId) : 0);
		if (!g_rvSpawnFail && g_rvSpawned < kRvActors) {
			int k = g_rvSpawned++;
			char* r = g_rvActor[k];
			memset(r, 0, sizeof(g_rvActor[k]));
			At<UInt32>(r, 0) = kVtblCharacter;
			At<UInt32>(r, kFormRefId) = 0xFF000C01 + k;
			At<char*>(r, kRefBaseForm) = base;
			At<char*>(r, kRefParentCell) = At<char*>(g_player, kRefParentCell);
			const float* pp = &At<float>(g_player, kRefPos);
			float* p = &At<float>(r, kRefPos);
			p[0] = pp[0] + float(dx);
			p[1] = pp[1] + float(dy);
			p[2] = pp[2] + float(dz);
			At<char*>(r, kActorProcess) = g_rvProc[k];
			At<UInt32>(g_rvProc[k], kProcLevel) = 0;
			At<char*>(g_rvProc[k], kProcWeaponInfo) = g_rvInfo[k];
			MapPut(0xFF000C01 + k, r);
			if (k == g_rvSpawnWrong) At<char*>(r, kRefBaseForm) = g_f10Base[2];   // version 39: not the base asked for
			result->form = r;
			result->type = 2;
			ok = true;
		}
	} else if (script == g_rvCountScript && n == 1 && result) {
		g_rvCountRadius = va_arg(a, int);
		result->num = double(g_rvCountAnswer);
		result->type = 1;
		ok = true;
	} else g_rvBadCalls++;
	va_end(a);
	return ok;
}
static void* RvCompile(const char* text) {
	if (strstr(text, "PlaceAtMe")) { g_rvCompiled[0] = text; return g_rvSpawnScript; }
	if (strstr(text, "GetFirstRef")) { g_rvCompiled[1] = text; return g_rvCountScript; }
	return nullptr;
}
static RvScript g_rvScript = { RvCall, nullptr, nullptr, nullptr, nullptr, RvCompile };
// the co-save: the records written, read back in order
struct RvRecord { UInt32 type, version; std::vector<unsigned char> data; };
static std::vector<RvRecord> g_rvRecords;
static size_t g_rvNext = 0;
static int g_rvCurrent = -1;
static RvSerCallback g_rvSave = nullptr, g_rvLoad = nullptr, g_rvNew = nullptr;
static UInt32 g_rvHandles[3] = { 0, 0, 0 };
static void RvSetSave(UInt32 h, RvSerCallback c) { g_rvHandles[0] = h; g_rvSave = c; }
static void RvSetLoad(UInt32 h, RvSerCallback c) { g_rvHandles[1] = h; g_rvLoad = c; }
static void RvSetNew(UInt32 h, RvSerCallback c) { g_rvHandles[2] = h; g_rvNew = c; }
static bool RvWrite(UInt32 type, UInt32 version, const void* buf, UInt32 len) {
	RvRecord r;
	r.type = type;
	r.version = version;
	const unsigned char* b = static_cast<const unsigned char*>(buf);
	r.data.assign(b, b + len);
	g_rvRecords.push_back(r);
	return true;
}
static bool RvNextInfo(UInt32* type, UInt32* version, UInt32* length) {
	if (g_rvNext >= g_rvRecords.size()) return false;
	g_rvCurrent = int(g_rvNext++);
	*type = g_rvRecords[g_rvCurrent].type;
	*version = g_rvRecords[g_rvCurrent].version;
	*length = UInt32(g_rvRecords[g_rvCurrent].data.size());
	return true;
}
static UInt32 RvRead(void* buf, UInt32 len) {
	if (g_rvCurrent < 0) return 0;
	const std::vector<unsigned char>& d = g_rvRecords[g_rvCurrent].data;
	UInt32 n = len < d.size() ? len : UInt32(d.size());
	memcpy(buf, d.data(), n);
	return n;
}
static bool RvResolve(UInt32 id, UInt32* out) { *out = id; return true; }   // the same load order
static RvSer g_rvSer = { 4, RvSetSave, RvSetLoad, RvSetNew, RvWrite, nullptr, nullptr, RvNextInfo, RvRead, RvResolve };
static void RvSetOpcodeBase(UInt32 base) { g_rvOpcodeBase = base; }
// Version 47: a second band, ncr, of class f with the Ranger's base: beyond version 41's six, so only with bOnSight.
// The table's file: one band with two bases, a name of each sex, a gun with its list and a melee weapon of rank 1, the
// eight texts (version 41: "gone"), a line for any man and one for a hurt man.
static const char g_rvTableText[] =
	"; the stub test's rivals table\n"
	"V\t1\n"
	"B\tjackal\tJackal\n"
	"E\tFalloutNV.esm\t1689CF\tjackal\n"
	"E\tFalloutNV.esm\t1689D0\tjackal\n"
	"B\tncr\tsoldier\tf\n"
	"E\tFalloutNV.esm\t174084\tncr\n"
	"N\tncr\tm\tCole\n"
	"N\tjackal\tm\tCur\n"
	"N\tjackal\tf\tVixen\n"
	"W\tg\t1\tFalloutNV.esm\t0E3778\tFalloutNV.esm\t096C44\n"
	"W\tm\t1\tFalloutNV.esm\t11A8B9\t-\t-\n"
	"T\tescape\tA {kind} got away from you.\n"
	"T\treturn\t{name}, the {kind} who ran from you {when}, has found you.\n"
	"T\treturn_party\t{name}, the {kind} who ran from you {when}, has found you. And not alone.\n"
	"T\treturn_again\t{name} is back again.\n"
	"T\treturn_again_party\t{name} is back again, with more guns.\n"
	"T\tagain\t{name} got away again.\n"
	"T\tdead\t{name} is dead.\n"
	"T\tgone\tThe {kind} who got away from you is dead.\n"
	"Q\t1\tany\tRemember me? I remember you.\n"
	"Q\t1\thurt\tYou left me bleeding.\n";

// ---- xNVSE stand-in
struct PluginInfo { UInt32 infoVersion; const char* name; UInt32 version; };
struct NVSEMessage { const char* sender; UInt32 type; UInt32 dataLen; void* data; };
typedef void (*Handler_t)(NVSEMessage*);
static Handler_t g_handler = nullptr;
static bool RegisterListener(UInt32, const char*, Handler_t handler) { g_handler = handler; return true; }
static bool Dispatch(UInt32, UInt32, void*, UInt32, const char*) { return false; }
struct Messaging { UInt32 version; bool (*reg)(UInt32, const char*, Handler_t); bool (*dispatch)(UInt32, UInt32, void*, UInt32, const char*); };
static Messaging g_messaging = { 4, RegisterListener, Dispatch };
// version 30: interface 3 is the command table (the F10 part above); version 34: 0, 1 and 6 the rivals' three
static void* QueryInterface(UInt32 id) {
	return id == 2 ? static_cast<void*>(&g_messaging) : id == 3 ? static_cast<void*>(&g_cmdTable) :
		id == 0 ? static_cast<void*>(&g_rvSer) : id == 1 ? static_cast<void*>(&g_rvConsole) :
		id == 6 ? static_cast<void*>(&g_rvScript) : nullptr;
}
static UInt32 GetPluginHandle() { return 7; }
struct NVSEInterface {
	UInt32 nvseVersion, runtimeVersion, editorVersion, isEditor;
	void* RegisterCommand; void* SetOpcodeBase; void* (*QueryInterface)(UInt32); UInt32 (*GetPluginHandle)();
};

static void Message(UInt32 type) {
	NVSEMessage msg = { "NVSE", type, 0, nullptr };
	if (type == 20) {          // the previous frame's update emptied the engine's disable list
		for (char* r : g_rvDisableQueue) At<UInt32>(r, kFormFlags) |= kFormFlagDisabled;
		g_rvDisableQueue.clear();
	}
	if (g_handler) g_handler(&msg);
}

// ---- the engine's part of a camera frame
static LARGE_INTEGER g_freq, g_t0;
static int g_frame = 0;
static const float kPos[3] = { -69890.f, 2070.f, 4000.f };
static const float kEyeHeight = 120.f;
static float g_wall = -1.f;        // >= 0: the engine's collision holds the camera this far behind the eye
static float g_move = -1.f;        // >= 0: the engine's move between the views has the camera this far behind the
                                   // eye, whatever the view flag says
static float g_engineFov = 75.f;   // what the engine passes this frame (player+0x670)
// Version 17. The player's travel per frame, east and north, added to the player's place after the control
// function; with g_eyeFollows the fake engine's camera stands behind the player's place and not behind kPos.
static float g_walk[2] = { 0.f, 0.f };
static bool g_eyeFollows = false;
// The engine's own turn of a knocked down player's body: added to the heading once, after the control function
// and before the camera, as in the game (engine_model.h, GetUpWrite; the control frame sees it a frame later).
static float g_bodyTurn = 0.f;
static float g_cameraYaw = 0.f;    // the look heading the engine built this frame's camera from

// Version 27: a test that fell behind its frames (a Sleep, a slow check) no longer catches up with a burst of frames
// that take no time; the frames start again from now. A burst left 45 frames shorter than the plugin's 0.5 s settings
// check (two squad checks failed in both runs of 2026-12-03 with the stub test built /O1) and the camera short of
// where 45 frames of 1/60 s take it (the swap checks, one run).
static void WaitFrame() {
	g_frame++;
	LARGE_INTEGER now;
	double due = g_frame / 60.0;
	QueryPerformanceCounter(&now);
	double late = double(now.QuadPart - g_t0.QuadPart) / double(g_freq.QuadPart) - due;
	if (late > 1.0 / 60.0) g_t0.QuadPart += LONGLONG(late * double(g_freq.QuadPart));
	do { QueryPerformanceCounter(&now); } while (double(now.QuadPart - g_t0.QuadPart) / double(g_freq.QuadPart) < due);
}

// Level view to the north: view direction +y, right +x, up +z; the node's rotation is the identity.
static void Frame() {
	WaitFrame();
	Control();
	float* place = &At<float>(g_player, kRefPos);
	place[0] += g_walk[0];
	place[1] += g_walk[1];
	if (g_bodyTurn != 0.f) {
		At<float>(g_player, kRefHeading) = model::Angle2Pi(At<float>(g_player, kRefHeading) + g_bodyTurn);
		g_bodyTurn = 0.f;
	}
	// UpdateCamera stores the look heading first of all (0x94AE88), then comes the world FOV call, and the
	// camera's yaw is read from the stored value after it (engine.h, kLookHeading)
	At<float>(kLookHeading) = model::Angle2Pi(At<float>(g_player, kRefHeading) + At<float>(g_player, kPcSeatedRotation));
	At<float>(g_player, kPcWorldFov) = g_engineFov;
	g_siteFovA(g_graph, nullptr, g_engineFov, 0, nullptr, 1);
	g_cameraYaw = At<float>(kLookHeading);

	bool third = At<UInt8>(g_player, kPcThird) != 0;
	const float* at = g_eyeFollows ? place : kPos;
	float eye[3] = { at[0], at[1], at[2] + kEyeHeight };
	float* tr = &At<float>(g_node, kNodeTranslate);
	for (int i = 0; i < 3; i++) tr[i] = eye[i];
	if (third || g_move >= 0.f) {
		float back = g_move >= 0.f ? g_move : g_wall >= 0.f ? g_wall : At<float>(kChaseDistance);
		tr[0] += Setting(kGS_OverShoulderPosX);
		tr[1] -= back;
		tr[2] += Setting(kGS_OverShoulderPosZ);
	}
	static const float identity[9] = { 1, 0, 0, 0, 1, 0, 0, 0, 1 };
	g_siteRotate(g_node, nullptr, identity);
	g_siteFovLate(g_graph, nullptr, g_engineFov, 0, nullptr, 1);   // the engine repeats the world FOV later
}
static void Frames(int n) { for (int i = 0; i < n; i++) Frame(); }

static float BehindEye() {   // how far the camera node is behind the eye along the view axis
	return kPos[1] - At<float>(g_node, kNodeTranslate + 4);
}

// ---- files
static std::string g_dir;

// Version 49: the test runs in three parts at the same time (plugin\test\run_stub.ps1), each a process of its own in a folder
// of its own: NVC_STUB_PART is "core" (all but the next two), "rivals" (TestRivalStub) or "tactics" (TestTacticsStub). The two
// need the load and the squad block round them, so they run these too. Without the variable one process runs everything.
static bool g_partCore = true, g_partRivals = true, g_partTactics = true;
static void ReadPart() {
	char part[16] = "";
	if (!GetEnvironmentVariableA("NVC_STUB_PART", part, sizeof(part)) || !part[0]) return;
	g_partCore = !strcmp(part, "core");
	g_partRivals = !strcmp(part, "rivals");
	g_partTactics = !strcmp(part, "tactics");
	printf("part: %s\n", part);
}

// The numbers of this test are those of the FOV 65 camera and of the first weights (versions 2 to 7). Since
// version 8 the plugin's built-in values are the FOV 90 camera's and the weights judged in port step S3, so
// every INI written here names the old ones. iSwapKey = 0: this test presses no key, and a key held on the
// machine that builds must not swap; the swap is asked for through [Debug] iProbeSwap.
static const char* const off = "bEnable = 0\r\nfRestFOV = 65\r\nfRestDistance = 215\r\niSwapKey = 0";
static const char* const on = "bEnable = 1\r\nfRestFOV = 65\r\nfRestDistance = 215\r\niSwapKey = 0";
static const char* const aimOff = "bEnable = 0";
static const char* const aimOn = "bEnable = 1\r\nfDistance = 54\r\nfZoomPistol = 1.41\r\nfZoomRifle = 1.78";
static const char* const kFirstWeights = "fAccel = 473\r\nfAccelSprintLow = 242\r\nfAccelSprintHigh = 100\r\nfStopTime = 0.45";

static void WriteIni(const char* camera, const char* aim, const char* debug, const char* move = nullptr,
	const char* weight = nullptr, const char* agility = nullptr, const char* powerArmor = nullptr,
	const char* turn = nullptr, const char* dynamic = nullptr, const char* squad = nullptr, const char* sight = nullptr,
	const char* f10 = nullptr, const char* rumble = nullptr, const char* rival = nullptr,
	const char* tactics = nullptr) {
	std::string path = g_dir + "Data\\NVSE\\Plugins\\NVCombat.ini";
	FILE* f = nullptr;
	fopen_s(&f, path.c_str(), "wb");
	fprintf(f, "[Camera]\r\n%s\r\n[Aim]\r\n%s\r\n[Debug]\r\n%s\r\n", camera, aim, debug);
	if (move) fprintf(f, "[Move]\r\n%s\r\n", move);   // without the section the movement layer is off
	if (weight) fprintf(f, "[Weight]\r\n%s\r\n%s\r\n", kFirstWeights, weight);
	if (agility) fprintf(f, "[Agility]\r\n%s\r\n", agility);
	if (powerArmor) fprintf(f, "[PowerArmor]\r\n%s\r\n", powerArmor);   // without the section: the built-in values, on
	if (turn) fprintf(f, "[Turn]\r\n%s\r\n", turn);                     // without the section the turn is off
	if (dynamic) fprintf(f, "[Dynamic]\r\n%s\r\n", dynamic);            // without the section the dynamic camera is off
	if (squad) fprintf(f, "[Squad]\r\n%s\r\n", squad);                  // without the section [Squad] is off
	if (sight) fprintf(f, "[Sight]\r\n%s\r\n", sight);                  // without the section [Sight] is off
	if (f10) fprintf(f, "[F10]\r\n%s\r\n", f10);                        // without the section [F10] is off
	if (rumble) fprintf(f, "[Rumble]\r\n%s\r\n", rumble);               // without the section the entry is not patched
	if (rival) fprintf(f, "[Rival]\r\n%s\r\n", rival);                  // version 34: without the section [Rival] is off
	if (tactics) fprintf(f, "[Tactics]\r\n%s\r\n", tactics);            // version 42: without the section both rules are off
	fclose(f);
}

// version 51: the file of lStewieAl's Tweaks, with other sections round the sliders'
static void WriteMenu(const char* section) {
	FILE* f = nullptr;
	fopen_s(&f, (g_dir + "Data\\NVSE\\Plugins\\nvse_stewie_tweaks.ini").c_str(), "wb");
	fprintf(f, "[Tweaks]\r\nbMultiINISupport = 1\r\n");
	if (section) fprintf(f, "\r\n[NVCombat Camera]\r\n%s\r\n", section);
	fprintf(f, "\r\n[VATS]\r\nfDistance = 77\r\n");
	fclose(f);
}

static int Count(const std::string& text, const char* what) {
	int n = 0;
	for (size_t at = text.find(what); at != std::string::npos; at = text.find(what, at + 1)) n++;
	return n;
}

static std::string ReadAll(const std::string& path) {
	std::string text;
	FILE* f = _fsopen(path.c_str(), "rb", _SH_DENYNO);
	if (!f) return text;
	char buf[4096];
	size_t n;
	while ((n = fread(buf, 1, sizeof(buf), f)) > 0) text.append(buf, n);
	fclose(f);
	return text;
}

static std::vector<std::string> Split(const std::string& s, char sep) {
	std::vector<std::string> out;
	size_t start = 0;
	for (;;) {
		size_t end = s.find(sep, start);
		out.push_back(s.substr(start, end == std::string::npos ? end : end - start));
		if (end == std::string::npos) break;
		start = end + 1;
	}
	return out;
}

// ---- version 30: F10 (docs/feature-plan.md, F10, "The design", item 18), run from the squad block before its faults
// switch [Squad] off. The three members: 0 a Ranger by his base (full mode; a rifle; in high process), 1 a Jackal by the
// entry his leveled list picked (full mode; his confidence 4 is read as 3; no process, so not in high process), 2 a
// robot by its creature type (mode none). Their one enemy stands at the origin with a rifle. Judgement is 1 for the two
// men (their Perception, Intelligence and level give it) and fNerveSpread is 0, so every number is exact.
struct F10Race { volatile LONG stop; volatile LONG calls; char* state[3]; };
static DWORD WINAPI F10RaceThread(void* arg) {
	F10Race* race = static_cast<F10Race*>(arg);
	while (!race->stop)
		for (int s = 0; s < kRatioTestSites; s++) {
			RatioAt(s, race->state[s]);
			InterlockedIncrement(&race->calls);
		}
	return 0;
}
// ---- version 34: F7, rivals, in the F10 scene (TestF10Stub calls it at its end, before it puts its scene back). Member 1,
// the Jackal F10 keys by the leveled list's picked entry 001689CF, gives way with the player as his target and becomes a
// candidate; he gets away; he returns with an escort, hunts (iApproach 1), is saved and loaded, is called off when the
// player stays in an interior, returns again (iApproach 0) and dies. Each "tick" is a second of the plugin's clock.
static void TestRivalStub(const std::string& f10Values) {
	const std::string logPath = g_dir + "NVCombat.log";
	const char* none = nullptr;
	auto lines = [&](const char* what) { return Count(ReadAll(logPath), what); };
	auto lineWith = [&](const char* what) {
		std::string log = ReadAll(logPath);
		size_t at = log.find(what);
		if (at == std::string::npos) return std::string();
		size_t from = log.rfind('\n', at), to = log.find('\n', at);
		from = from == std::string::npos ? 0 : from + 1;
		return log.substr(from, to == std::string::npos ? std::string::npos : to - from);
	};
	auto put = [](char* ref, float x, float y, float z) {
		float* p = &At<float>(ref, kRefPos);
		p[0] = x; p[1] = y; p[2] = z;
	};
	auto at = [](char* ref, float x, float y, float z) {
		const float* p = &At<float>(ref, kRefPos);
		return p[0] == x && p[1] == y && p[2] == z;
	};
	auto update = [&]() {
		Sleep(130);
		g_siteGroupUpdate(g_group, nullptr);
	};
	auto sent = [&](const char* what) {
		int n = 0;
		for (const std::string& l : g_rvLines) n += l == what ? 1 : 0;
		return n;
	};
	auto tick = [&]() {          // a second later, one pass of the main loop (message 20)
		Sleep(1020);
		Message(20);
	};
	auto load = [&]() {          // as xNVSE loads a save: PreLoadGame, the load callbacks, PostLoadGame
		g_rvNext = 0;
		g_rvCurrent = -1;
		Message(6);
		if (g_rvLoad) g_rvLoad(nullptr);
		Message(8);
	};
	auto save = [&]() {
		g_rvRecords.clear();
		if (g_rvSave) g_rvSave(nullptr);
	};
	const char* squad = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05";
	const std::string f10on = f10Values + "\r\nbOn = 1\r\nbLog = 1";
	// iEscorts1 1: the value of the versions before 47
	const std::string rivalOn = "bOn = 1\r\nbLog = 1\r\nfDebugReturnSeconds = 2\r\nfAwayQuiet = 1\r\nfLostTime = 2\r\niEscorts1 = 1";
	// the player outside at the origin, looking north (+y); a frame of the camera writes the look heading again
	auto scene = [&]() {
		At<char*>(g_player, kRefParentCell) = g_cellExt;
		put(g_player, 0.f, 0.f, 0.f);
		At<float>(kLookHeading) = 0.f;
	};
	auto ini = [&](const std::string& rival) {
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, squad, none, f10on.c_str(), none, rival.c_str());
		Frames(45);
		scene();
	};
	// the player walks north from y -6300 to 0 in steps of 450 units, a frame each: 15 trail points behind him
	auto walk = [&]() {
		for (int i = 0; i <= 14; i++) {
			put(g_player, 0.f, -6300.f + 450.f * float(i), 0.f);
			Message(20);
		}
	};
	char* man1 = g_squadActor[1];

	// ---- (0) at load, and with [Rival] bOn 0 through every block before
	{
		std::string log = ReadAll(logPath);
		Check("rival, at load: the opcode base 0x7F00 is set; the three callbacks are set with the plugin's handle",
			g_rvOpcodeBase == 0x7F00 && g_rvSave && g_rvLoad && g_rvNew && g_rvHandles[0] == 7 && g_rvHandles[1] == 7 &&
			g_rvHandles[2] == 7 && Count(log, "rival: opcode base 0x7F00 set (only the co-save's tag; no command); the console "
				"interface available (version 3), the script interface available, the serialization interface available, "
				"callbacks set") == 1);
		Check("rival, after all plugins loaded: the form lookup holds the engine's own bytes (version 38: no condition), "
			"form 0x14 is the player, both functions compile",
			Count(log, "rival: the form lookup's bytes are the engine's own (not called, not a condition); form 0x14 is the "
				"player; the spawn function compiled, the count function compiled") == 1 &&
				Count(log, "code the game's form lookup (0x4839C0) at 0x004839C0: 55 8B EC 51 C7 45 FC 00 00 00 00 83 3D C0 54 "
				"1C") == 1 && Count(g_rvCompiled[0], "set rNew to player.PlaceAtMe rBase 1") == 1 &&
			Count(g_rvCompiled[1], "set rA to GetFirstRef 200 1") == 1);
		Check("rival, at the first load: the table is read and the part is ready",
			Count(log, "rival (after a load): the table ") == 1 && Count(log, "NVCombat_Rivals.txt (") == 1 &&
			Count(log, " is read: version 1, 2 bands, 3 bases, 3 names, 2 weapons, 8 texts, 2 lines of speech; 21 lines, 0 not "
				"understood, 0 of plugins that are not loaded") == 1 &&
			Count(log, "rival: ready: the console, script and serialization interfaces, both functions, the table, the form "
				"map") == 1 && Count(log, "rival: OFF") == 0);
		Check("[Rival] bOn 0 in every block before: no line sent, no function called, no candidate, no record written",
			g_rvLines.empty() && g_rvCalls == 0 && Count(log, "rival: candidate ") == 0 && g_rvRecords.empty() &&
			Count(log, "settings: rival 0, rival log 0 (") >= 1);
	}

	// ---- the scene
	const UInt32 id1 = At<UInt32>(man1, kFormRefId), flags1 = At<UInt32>(man1, kFormFlags);
	char* cell1 = At<char*>(man1, kRefParentCell);
	char* target1 = At<char*>(g_squadCtl[1], kControllerTarget);
	char* playerCell = At<char*>(g_player, kRefParentCell);
	float playerPos[3];
	memcpy(playerPos, &At<float>(g_player, kRefPos), sizeof(playerPos));
	const UInt32 imMode = At<UInt32>(g_im, kImMode), ctrlState = At<UInt32>(g_ctrl, kCtrlState);
	const UInt8 controls = At<UInt8>(g_player, kPcControls), sit = At<UInt8>(g_process, kProcSitSleep);
	At<UInt32>(g_im, kImMode) = 1;
	At<UInt32>(g_ctrl, kCtrlState) = 0;
	At<UInt8>(g_player, kPcControls) = 0;
	At<UInt8>(g_process, kProcSitSleep) = 0;
	At<UInt32>(man1, kFormRefId) = 0x0011AA02;          // a placed reference
	MapPut(0x0011AA02, man1);
	At<char*>(man1, kRefParentCell) = g_cellExt;
	At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
	put(man1, 800.f, 0.f, 0.f);
	g_f10Strength = 600.f;
	g_f10Rejected = false;
	g_f10Health[1] = 100.f;
	for (int i = 0; i < 3; i++) g_f10Detect[i] = 3;
	ini(rivalOn);
	Check("NVCombat.log: the settings line of version 34",
		lines("settings: rival 1, rival log 1 (at most 3; the last stand from rank 3; due 2.00 to 4.00 game days after the "
			"escape, again after 0.50, forgotten 30 days after; 1.00 days between two returns; ") == 1 &&
		lines("; debug: due after 2 real s, make 0)") == 1);
	load();
	Check("a load without the rivals' record: none is read", lines("rival load: no record in this save") == 1);
	walk();

	// ---- (1) the candidate, and a load that ends him
	update();
	Check("a candidate: the Jackal gives way with the player as his target: noted with his E base, band, sex, weapon, health "
		"and worldspace", lines("rival: candidate 0011AA02 (base 001689CF, band jackal, male, guns; health 1.00; in 00F0000A) "
			"gave way to the player at frame ") == 1);
	load();
	Check("a load clears the candidate and the trail", lines("rival: 1 candidates and the trail are cleared") == 1);
	put(man1, 2500.f, 0.f, 0.f);
	Message(20);
	Check("after the load he is no candidate: beyond fAwayNear and out of view, the fight quiet, he is no rival",
		lines(" got away (") == 0);
	put(man1, 800.f, 0.f, 0.f);
	walk();
	update();
	Check("after the load F10 judges him anew, and he is a candidate again", lines("rival: candidate 0011AA02 (") == 2);

	// ---- (2) he gets away: out of view beyond fAwayNear, the fight quiet; his original is put away
	int hud = g_hudCalls;
	put(man1, 2500.f, 0.f, 0.f);
	tick();
	Check("he gets away: slot 0, named Cur (the band's male name), due after fDebugReturnSeconds, his worldspace",
		lines("rival: 0011AA02 got away (out of view, beyond fAwayNear, the fight quiet): slot 0, Cur (band jackal, male, "
			"guns), due on day ") == 1 && lines("(now 10.00, fDebugReturnSeconds); his worldspace 00F0000A") == 1);
	Check("the escape message, for fMessageSeconds", g_hudCalls == hud + 1 && !strcmp(g_hudText, "A Jackal got away from you.") &&
		g_hudSeconds == 5.f);
	Check("his original, a placed reference out of view, is sent Disable in the same second; its bit is not read yet",
		sent("0011AA02: Disable") == 1 && (At<UInt32>(man1, kFormFlags) & kFormFlagDisabled) == 0 &&
		lines("rival: Cur's original 0011AA02 is put away") == 0 && lines("rival FAILED") == 0);
	// a disabled man leaves the game's fights; here he stays in the group, so his target is no longer the player (else a
	// group update after the next load would note him again)
	At<char*>(g_squadCtl[1], kControllerTarget) = target1;

	// ---- (3) due after 2 s: the place not clear, then a spawn that fails, then the return
	g_rvCountAnswer = 2;
	tick();
	Check("a tick after Disable the engine has set the bit: his original is put away; a placed reference gets no "
		"MarkForDelete", (At<UInt32>(man1, kFormFlags) & kFormFlagDisabled) != 0 && sent("0011AA02: MarkForDelete") == 0 &&
		lines("rival: Cur's original 0011AA02 is put away (2500 units from the player; the bit read 1 tick(s) after "
			"Disable; at ") == 1);
	Check("a second after the escape he is not due yet", lines("rival: Cur is due (") == 0);
	tick();
	Check("due 2 s after the escape: he waits while the count finds 2 actors within fClearRadius",
		lines(") and waits for the place not clear (2 within 3000 units)") == 1 && g_rvCountRadius == 3000);
	g_rvCountAnswer = 0;
	g_rvSpawnFail = true;
	tick();
	g_rvSpawnFail = false;
	Check("a spawn that fails: FAILED, and he is due again after the retry",
		lines("rival FAILED: the spawn of Cur (base 001689CF): the function did not run") == 1 &&
		lines("rival: Cur's return failed; due again on day ") == 1 && g_rvSpawned == 0);
	g_rvProbe = true;
	tick();
	tick();
	g_rvProbe = false;
	Check("the return, rank 1: at trail point 8, 3600 units behind the player; one escort of the band's other base; the gun "
		"with its list", lines("rival: Cur returns (slot 0, rank 1) at the trail point 8 (0, -3600, 0), 3600 units from the "
			"player: FF000C01; escorts 1 of 1: FF000C02; weapon 000E3778 (rank 1, with its list)") == 1 &&
		g_rvSpawnBases.size() == 3 && g_rvSpawnBases[1] == 0x001689CF && g_rvSpawnBases[2] == 0x001689D0);
	Check("the return's lines: the list, the gun, his name", sent("FF000C01: AddItem 00096C44 1") == 1 &&
		sent("FF000C01: EquipItem 000E3778 0 1") == 1 && sent("FF000C01: SetRefName \"Cur\"") == 1 &&
		g_rvLines.size() == 4 && g_rvBadCalls == 0);
	Check("the spawn function put the rival at his point and the escort at the next older one",
		at(g_rvActor[0], 0.f, -3600.f, 0.f) && at(g_rvActor[1], 0.f, -4050.f, 0.f));
	Check("no line and no call while the squad lock was held: a group update on another thread got through at each",
		g_rvProbes >= 6 && g_rvLockWaits == 0);

	// ---- (4) the hunt, iApproach 1
	tick();
	Check("a tick after the return: both stand where asked (no FAILED); he holds the gun EquipItem asked for",
		lines("rival FAILED") == 1 && lines("rival: Cur holds 000E3778 a tick after EquipItem 000E3778") == 1);
	Check("iApproach 1: beyond fEngage each member gets TravelToRef; the hunt's line", sent("FF000C01: TravelToRef player 1") == 1 &&
		sent("FF000C02: TravelToRef player 1") == 1 && sent("FF000C01: StartCombat player") == 0 &&
		lines("rival hunt: Cur (slot 0, rank 1): in memory, 3600 units from the player, does not fight yet; 1 escorts, 1 of "
			"them in memory and alive") == 1);

	// ---- (5) save, a load, save again: the same record
	save();
	std::vector<unsigned char> first = g_rvRecords.size() == 1 ? g_rvRecords[0].data : std::vector<unsigned char>();
	Check("save: one record NVRV, version 2 (since version 47), of its full size", g_rvRecords.size() == 1 &&
		g_rvRecords[0].type == rival::kRecordType && g_rvRecords[0].version == 2 && first.size() == rival::kRecordBytes &&
		lines("rival save: 1 rivals, 0 leftovers (") == 1);
	load();
	Check("load: the record gives the rival back", lines("rival load: 1 rivals, 0 leftovers; 0 references did not resolve") == 1);
	save();
	Check("saved again after the load: the same bytes", g_rvRecords.size() == 1 && g_rvRecords[0].data == first);
	tick();
	Check("after the load his name is set again (the plugin has not set it on this reference since the load)",
		sent("FF000C01: SetRefName \"Cur\"") == 2);

	// ---- (6) within fEngage: StartCombat and the message; within fTaunt, 4 s after it, his line. Meanwhile group updates run
	// on another thread.
	static volatile LONG stop, updates;
	stop = 0;
	updates = 0;
	struct Loop {
		static DWORD WINAPI Run(void*) {
			while (!stop) {
				g_siteGroupUpdate(g_group, nullptr);
				InterlockedIncrement(&updates);
				Sleep(15);
			}
			return 0;
		}
	};
	HANDLE loop = CreateThread(nullptr, 0, Loop::Run, nullptr, 0, nullptr);
	put(g_rvActor[0], 0.f, -2000.f, 0.f);
	hud = g_hudCalls;
	tick();
	Check("within fEngage: StartCombat for the rival, and the return's message for a party",
		sent("FF000C01: StartCombat player") == 1 && g_hudCalls == hud + 1 &&
		!strcmp(g_hudText, "Cur, the Jackal who ran from you not long ago, has found you. And not alone."));
	put(g_rvActor[0], 0.f, -1000.f, 0.f);
	tick();
	tick();
	tick();
	Check("his line waits 4 s after the message", g_hudCalls == hud + 1);
	tick();
	Check("his line, once, within fTaunt while he fights: the line for any man (he was not hurt)", g_hudCalls == hud + 2 &&
		!strcmp(g_hudText, "Cur: \"Remember me? I remember you.\""));
	stop = 1;
	bool joined = loop && WaitForSingleObject(loop, 5000) == WAIT_OBJECT_0;
	if (loop) CloseHandle(loop);
	Check("F10's group updates on another thread while the ticks ran: they went on, no fault", joined && updates > 100 &&
		lines("SQUAD FAULT ") == 0);

	// ---- (7) the player stays in an interior for fLostTime: the party is called off; its members are put away
	At<char*>(g_player, kRefParentCell) = g_cellIn;
	tick();
	tick();
	tick();
	Check("lost for fLostTime: called off; the return does not count; both members left over",
		lines("rival: Cur's party is called off (lost for 2 s); rank back to 0, due again on day ") == 1);
	tick();
	Check("the leftovers, made in the game, in another space than the player: Disable each, MarkForDelete not before the bit",
		sent("FF000C01: Disable") == 1 && sent("FF000C02: Disable") == 1 && sent("FF000C01: MarkForDelete") == 0 &&
		lines("rival: the leftover FF000C01 is put away") == 0);
	tick();
	Check("a tick later the bits are set: MarkForDelete each, put away",
		sent("FF000C01: Disable") == 1 && sent("FF000C01: MarkForDelete") == 1 && sent("FF000C02: Disable") == 1 &&
		sent("FF000C02: MarkForDelete") == 1 && lines("rival: the leftover FF000C01 is put away") == 1 &&
		lines("rival: the leftover FF000C02 is put away") == 1);

	// ---- (8) back outside: he returns again, iApproach 0: StartCombat at once
	ini(rivalOn + "\r\niApproach = 0");
	walk();
	for (int i = 0; i < 4 && lines("rival: Cur returns (slot 0, rank 1)") < 2; i++) tick();
	Check("the second return, rank 1 again: FF000C03 with the escort FF000C04",
		lines("rival: Cur returns (slot 0, rank 1) at the trail point 8 (0, -3600, 0), 3600 units from the player: FF000C03; "
			"escorts 1 of 1: FF000C04; weapon 000E3778 (rank 1, with its list)") == 1);
	tick();
	Check("iApproach 0: StartCombat for each member at the party's first tick, no TravelToRef",
		sent("FF000C03: StartCombat player") == 1 && sent("FF000C04: StartCombat player") == 1 &&
		sent("FF000C03: TravelToRef player 1") == 0 && sent("FF000C04: TravelToRef player 1") == 0);

	// ---- (9) he dies: the record ends; his escort is put away when out of view
	At<UInt32>(g_rvActor[2], kActorLifeState) = 1;
	hud = g_hudCalls;
	tick();
	Check("he dies: the dead text; the record ends; his escort is left over", g_hudCalls == hud + 1 &&
		!strcmp(g_hudText, "Cur is dead.") &&
		lines("rival: Cur (slot 0) is dead; the record ends, his escorts are left over") == 1);
	tick();
	Check("the escort, out of view behind the player, the fight quiet: sent Disable; the dead rival is not",
		sent("FF000C04: Disable") == 1 && sent("FF000C04: MarkForDelete") == 0 && sent("FF000C03: Disable") == 0);
	tick();
	Check("a tick later the escort is put away: MarkForDelete", sent("FF000C04: Disable") == 1 &&
		sent("FF000C04: MarkForDelete") == 1 && lines("rival: the leftover FF000C04 is put away") == 1);
	save();
	Check("with no rival and no leftover nothing is saved", g_rvRecords.empty());
	Message(2);          // kMessage_ExitToMainMenu: the counts
	{
		std::string line = lineWith("rival: 2 candidates, ");
		Check("NVCombat.log: the exit line counts the rivals' work", Count(line, "rival: 2 candidates, 1 escapes, 2 returns, 1 "
			"deaths, 0 got away again, 1 called off; ") == 1 && Count(line, " lines sent, 1 FAILED") == 1);
	}
	Check("version 34 wrote no squad fault", lines("SQUAD FAULT ") == 0 && lines("rival save: FAULT") == 0 &&
		lines("rival load: FAULT") == 0);

	// ---- (10) version 35 (docs/feature-plan.md, F7, "Version 35, to build", step 4): the Jackal's reference has an enable
	// state parent, 16020914. He is enabled again and targets the player. The count keeps every return away (2 actors
	// within fClearRadius) until (10e); no trail point either until then.
	const UInt32 life1 = At<UInt32>(man1, kActorLifeState);
	memset(g_rvParentRef, 0, sizeof(g_rvParentRef));
	At<UInt32>(g_rvParentRef, kFormRefId) = 0x16020914;
	At<char*>(g_rvParentExtra, kExtraEpParent) = g_rvParentRef;
	g_rvParentOf = man1;
	At<UInt32>(man1, kFormFlags) = flags1;
	At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
	g_rvCountAnswer = 2;
	g_rvRecords.clear();
	const int disables = sent("0011AA02: Disable"), failed = lines("rival FAILED");
	const char* staysLine = "rival: Cur's original 0011AA02 has the enable parent 16020914; it is not put away and stays in "
		"the world";
	const char* deadBefore = "rival: Cur's original 0011AA02, which stayed in the world, was found dead before his return";
	ini(rivalOn);
	Check("NVCombat.log: the settings line names bParented (1 without the key)",
		lines("; escape message 1, messages 5.0 s; a man with an enable parent can be one 1; debug: due after 2 real s, make "
			"0)") >= 1);
	load();
	put(man1, 800.f, 0.f, 0.f);
	update();
	Check("(10a) a man with an enable parent is a candidate with bParented 1", lines("rival: candidate 0011AA02 (") == 3);
	hud = g_hudCalls;
	put(man1, 2500.f, 0.f, 0.f);
	tick();
	Check("(10a) he gets away: a record, his name, the escape message, and the line that his original stays",
		lines("rival: 0011AA02 got away (out of view, beyond fAwayNear, the fight quiet): slot 0, Cur (band jackal, male, "
			"guns), due on day ") == 2 && lines(staysLine) == 1 && g_hudCalls == hud + 1 &&
		!strcmp(g_hudText, "A Jackal got away from you."));
	tick();
	tick();
	tick();
	tick();
	Check("(10a) his original, out of view, is never sent Disable; no FAILED after more than 3 ticks; it is not disabled",
		sent("0011AA02: Disable") == disables && lines("rival FAILED") == failed &&
		(At<UInt32>(man1, kFormFlags) & kFormFlagDisabled) == 0 && lines("rival: Cur's original 0011AA02 is put away") == 1);

	// (10b) version 41: the staying original, his target the player, keeps away: the escape's verdict, no candidate. As
	// iDebugMake 1's candidate he gets away again: no new record, no message (version 35's rule)
	put(man1, 800.f, 0.f, 0.f);
	g_f10Strength = 100.f;
	update();
	g_f10Strength = 600.f;
	update();
	Check("(10b) version 41: the staying original keeps away (the escape's verdict, its line once) and is no candidate",
		lines("rival: candidate 0011AA02 (") == 3 && lines("f10 escape keeps away: 0011AA02 (jackal) at frame ") == 1 &&
		lines(": he is Cur's original, whose record is away; 800 units from the player") == 1 &&
		RatioAt(0, At<char*>(g_squadCtl[1], kControllerState)));
	const int debugCands = lines("rival debug: candidate 0011AA02, 800 units away");
	ini(rivalOn + "\r\niDebugMake = 1");
	update();
	tick();
	Check("(10b) iDebugMake 1 makes him a candidate", lines("rival debug: candidate 0011AA02, 800 units away") == debugCands + 1);
	hud = g_hudCalls;
	put(man1, 2500.f, 0.f, 0.f);
	tick();
	Check("(10b) he gets away, but he is that rival already: one line, no slot, no message",
		lines("rival: 0011AA02 got away (out of view, beyond fAwayNear, the fight quiet), but he is Cur's original, which "
			"stays in the world; no new record") == 1 && lines(": slot 1, ") == 0 && g_hudCalls == hud);
	ini(rivalOn);

	// (10c) save, a load, save again: the same record, put 3, counted by the load's line
	save();
	std::vector<unsigned char> stays = g_rvRecords.size() == 1 ? g_rvRecords[0].data : std::vector<unsigned char>();
	const size_t putAt = 4 + 1 + rival::kNameLen + 4 + rival::kBandLen + 1 + 1 + 1 + 4 + 4 + 8 + 8 + 4 + 12 + 1 + 4;
	Check("(10c) save: one record of version 2 and its full size; slot 0's put is 3", g_rvRecords.size() == 1 &&
		g_rvRecords[0].version == 2 && stays.size() == rival::kRecordBytes && stays[putAt] == 3);
	load();
	Check("(10c) load: the load's line counts the staying original",
		lines("rival load: 1 rivals, 0 leftovers; 0 references did not resolve; 1 originals stay in the world") == 1);
	save();
	Check("(10c) saved again after the load: the same bytes", g_rvRecords.size() == 1 && g_rvRecords[0].data == stays);

	// (10d) the original found with life state 3 changes nothing; with 1 before the return the record ends, no message
	At<UInt32>(man1, kActorLifeState) = 3;
	tick();
	Check("(10d) life state 3 is not death: the record stays", lines(deadBefore) == 0);
	At<UInt32>(man1, kActorLifeState) = 1;
	hud = g_hudCalls;
	tick();
	Check("(10d) life state 1 before his return: the record ends; version 41: the message \"gone\" with the band's word",
		lines("rival: Cur's original 0011AA02, which stayed in the world, was found dead before his return (life state 1); "
			"the record ends") == 1 && g_hudCalls == hud + 1 && !strcmp(g_hudText, "The Jackal who got away from you is dead.") &&
		lines("rival message: \"The Jackal who got away from you is dead.\"") == 1);
	At<UInt32>(man1, kActorLifeState) = 0;
	g_rvCountAnswer = 0;
	walk();
	tick();
	tick();
	Check("(10d) no return after the record ended", lines("rival: Cur returns (") == 2 && lines("rival: Cur is due (") >= 1);

	// (10e) bParented 0: not noted, not kept for iDebugMake
	g_rvRecords.clear();
	ini(rivalOn + "\r\nbParented = 0");
	Check("NVCombat.log: the settings line with bParented 0", lines("; a man with an enable parent can be one 0; ") >= 1);
	load();
	put(man1, 800.f, 0.f, 0.f);
	update();
	Check("(10e) bParented 0: the man with an enable parent is not noted as a candidate",
		lines("rival: candidate 0011AA02 (") == 3);
	ini(rivalOn + "\r\nbParented = 0\r\niDebugMake = 1");
	update();
	tick();
	Check("(10e) bParented 0: iDebugMake 1 finds nobody: he was not kept",
		lines("rival debug: iDebugMake 1: no man F10 judged in the last 5 s stands within 4000 units") == 1);

	// (10f) iDebugMake 2 with bParented 1: he gets away at once, in view and near; no Disable for him either
	ini(rivalOn + "\r\niDebugMake = 2");
	update();
	hud = g_hudCalls;
	tick();
	Check("(10f) iDebugMake 2: he is made a candidate and gets away at once; his original stays; no Disable",
		lines("rival debug: candidate 0011AA02, 800 units away, gets away now") == 1 &&
		lines("rival: 0011AA02 got away (debug): slot 0, Cur (") == 1 && lines(staysLine) == 2 && g_hudCalls == hud + 1);
	tick();
	tick();
	tick();
	tick();
	Check("(10f) after more than 3 ticks: still no Disable, no FAILED", sent("0011AA02: Disable") == disables &&
		lines("rival FAILED") == failed);

	// (10g) his return of rank 1 sends the lines of any return; after it the original's death changes nothing
	ini(rivalOn);
	walk();
	for (int i = 0; i < 4 && lines("rival: Cur returns (slot 0, rank 1)") < 3; i++) tick();
	Check("(10g) the return, rank 1: the rival FF000C05 and his escort FF000C06 at their trail points, the gun",
		lines("rival: Cur returns (slot 0, rank 1) at the trail point 8 (0, -3600, 0), 3600 units from the player: FF000C05; "
			"escorts 1 of 1: FF000C06; weapon 000E3778 (rank 1, with its list)") == 1);
	Check("(10g) the return's lines as for any rival: the list, the gun, his name", sent("FF000C05: AddItem 00096C44 1") == 1 &&
		sent("FF000C05: EquipItem 000E3778 0 1") == 1 && sent("FF000C05: SetRefName \"Cur\"") == 1);
	At<UInt32>(man1, kActorLifeState) = 2;
	tick();
	Check("(10g) the original dies after the return: nothing ends", lines(deadBefore) == 1 &&
		lines("rival: Cur (slot 0) is dead") == 1);
	At<UInt32>(man1, kActorLifeState) = 0;
	At<UInt32>(g_rvActor[4], kActorLifeState) = 1;
	tick();
	Check("(10g) the returned rival dies: the record ends", lines("rival: Cur (slot 0) is dead; the record ends") == 2);
	tick();
	tick();

	// (10h) a Disable the model refuses (no enable parent): FAILED as in version 34, then the original stays and its death
	// before the return ends the record
	g_rvParentOf = nullptr;
	g_rvRefuseDisable = true;
	g_rvCountAnswer = 2;
	g_rvRecords.clear();
	load();
	put(man1, 800.f, 0.f, 0.f);
	update();
	put(man1, 2500.f, 0.f, 0.f);
	tick();
	Check("(10h) without a parent he gets away and his original is sent Disable", lines(staysLine) == 2 &&
		sent("0011AA02: Disable") == disables + 1);
	tick();
	tick();
	tick();
	Check("(10h) the bit not set 3 ticks after Disable: the FAILED line of version 34",
		lines("rival FAILED: Cur's original 0011AA02 could not be put away (its disabled bit is not set 3 ticks after "
			"Disable)") == 1 && lines("rival FAILED") == failed + 1);
	At<UInt32>(man1, kActorLifeState) = 2;
	hud = g_hudCalls;
	tick();
	Check("(10h) the refused original stays: found dead (life state 2) before the return, the record ends; Disable sent once; "
		"version 41: the message \"gone\"",
		lines("rival: Cur's original 0011AA02, which stayed in the world, was found dead before his return (life state 2); "
			"the record ends") == 1 && sent("0011AA02: Disable") == disables + 1 && g_hudCalls == hud + 1 &&
		lines("rival message: \"The Jackal who got away from you is dead.\"") == 2);
	g_rvRefuseDisable = false;
	At<UInt32>(man1, kActorLifeState) = life1;

	// (10i) version 41, on Arca's word (2026-12-21): without a parent he gets away while the dialogue menu is open (no
	// Disable is sent then) and is found dead before he is put away: the record ends with the message "gone" too
	ini(rivalOn);
	g_rvRecords.clear();
	load();
	put(man1, 800.f, 0.f, 0.f);
	update();
	const int aways10 = lines("rival: 0011AA02 got away (out of view, beyond fAwayNear, the fight quiet): slot 0, Cur (");
	At<UInt8>(kMenuVisible + kMenuDialog) = 1;
	put(man1, 2500.f, 0.f, 0.f);
	tick();
	Check("(10i) during a talk he gets away and is not sent Disable",
		lines("rival: 0011AA02 got away (out of view, beyond fAwayNear, the fight quiet): slot 0, Cur (") == aways10 + 1 &&
		sent("0011AA02: Disable") == disables + 1);
	At<UInt32>(man1, kActorLifeState) = 2;
	At<UInt8>(kMenuVisible + kMenuDialog) = 0;
	hud = g_hudCalls;
	tick();
	Check("(10i) found dead before he was put away: the record ends; the message \"gone\"",
		lines("rival: Cur's original 0011AA02 was found dead before it was put away; the record ends") == 1 &&
		g_hudCalls == hud + 1 && !strcmp(g_hudText, "The Jackal who got away from you is dead.") &&
		lines("rival message: \"The Jackal who got away from you is dead.\"") == 3 && sent("0011AA02: Disable") == disables + 1);
	At<UInt32>(man1, kActorLifeState) = life1;
	g_rvCountAnswer = 0;
	Check("version 35 wrote no squad fault", lines("SQUAD FAULT ") == 0 && lines("rival save: FAULT") == 0 &&
		lines("rival load: FAULT") == 0);

	// ---- (11) version 40 (docs/feature-plan.md, F11, "Version 40, to build: the weak man's escape", steps 3 to 7): [F10]
	// bNoGiveWay and the weak man's escape. Group A is the scene's group with its members set per case; B, C and D are
	// copies of it with their own members. Three extra men (NPC records without a combat controller: counted, never judged,
	// no strength value) let a group grow to four and lose two. The Jackal's strength is 50, the robot's 80: the Jackal is
	// the weakest man wherever he stands.
	{
		const std::string squadPath = g_dir + "NVCombat_squad.csv";
		auto lastRow = [&](const char* ref) {
			std::vector<std::string> found, all = Split(ReadAll(squadPath), '\n');
			for (std::string& line : all) {
				if (!line.empty() && line.back() == '\r') line.pop_back();
				std::vector<std::string> c = Split(line, ',');
				if (c.size() == 73 && c[8] == ref) found = c;
			}
			if (found.empty()) found.assign(73, "?");
			return found;
		};
		auto ini40 = [&](const std::string& f10Extra, const std::string& rivalExtra) {
			const std::string f = f10on + "\r\nbNoGiveWay = 1" + f10Extra;
			const std::string r = rivalOn + rivalExtra;
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, squad, none, f.c_str(), none, r.c_str());
			Frames(45);
			scene();
		};
		auto members = [&](char* group, char* list, std::initializer_list<char*> men) {
			memset(list, 0, 6 * kMemberSize);
			int n = 0;
			for (char* a : men) At<char*>(list, (n++) * kMemberSize + kMemberActor) = a;
			At<char*>(group, kGroupMembers + kArrayData) = list;
			At<UInt32>(group, kGroupMembers + kArrayCount) = UInt32(n);
		};
		auto life = [](char* a, UInt32 s) { At<UInt32>(a, kActorLifeState) = s; };
		auto updateOf = [&](char* group) {
			Sleep(130);
			g_siteGroupUpdate(group, nullptr);
		};
		char* man0 = g_squadActor[0];
		char* man2 = g_squadActor[2];
		char* x0 = g_escX[0];
		char* x1 = g_escX[1];
		char* x2 = g_escX[2];
		for (int i = 0; i < 3; i++) {
			memcpy(g_escX[i], man2, sizeof(g_escX[i]));
			At<UInt32>(g_escX[i], kFormRefId) = 0xFF000D01 + UInt32(i);
			At<char*>(g_escX[i], kStubActorController) = nullptr;
			life(g_escX[i], 0);
		}
		char* groupB = g_escGroups[0];
		char* groupC = g_escGroups[1];
		char* groupD = g_escGroups[2];
		char* groupE = g_escGroups[3];   // version 41
		for (int i = 0; i < 4; i++) memcpy(g_escGroups[i], g_group, sizeof(g_escGroups[i]));
		char* st1 = At<char*>(g_squadCtl[1], kControllerState);
		char* st2 = At<char*>(g_squadCtl[2], kControllerState);
		char* proc1 = At<char*>(man1, kActorProcess);
		const float clock = At<float>(kGameClock);
		const float stamp1 = At<float>(st1, kStateHitStamp), strength1 = At<float>(st1, kStateStrength);
		const float strength2 = st2 ? At<float>(st2, kStateStrength) : 0.f;
		At<float>(st1, kStateStrength) = 50.f;
		if (st2) At<float>(st2, kStateStrength) = 80.f;
		At<char*>(man1, kActorProcess) = g_f10Proc0;
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		put(man1, 800.f, 0.f, 0.f);
		g_f10Health[1] = 100.f;
		Check("with bNoGiveWay 0 in every block before, nothing of the escape ran but version 41's keeping away in (10b)",
			lines("f10 escape") == 1 && lines("f10 escape keeps away: ") == 1);
		g_rvRecords.clear();
		load();
		const int cands = lines("rival: candidate 0011AA02 (");
		const int aways = lines("rival: 0011AA02 got away (");
		const char* decision = "f10 escape decision: ";

		// (11a) bNoGiveWay 1: the Jackal, who gave way on the odds in every block before, fights; a group of two that loses
		// one, and a group of three that loses two, give no decision
		ini40("\r\nfEscapeChance = 0", "");
		Check("NVCombat.log: version 40's settings line",
			lines("settings: F10 no flight (version 40): bNoGiveWay 1 (a full-mode man of confidence 1 to 3 never gives way on "
				"the odds; only a rival's escape), sGiveWayKinds \"civilian,brahmin,critter\"; the weak man's escape: iEscapeGroup 3, "
				"fEscapeLosses 0.33, fEscapeChance 0.00, fEscapeGap 300 s, fEscapeTime 60 s, fEscapeAway 3500 units, fEscapeRun "
				"3000 units, fEscapeTry 6 s") == 1 &&
			lines("settings: F10 no flight (version 40): bNoGiveWay 0 (a full-mode man of confidence 1 to 3 gives way on the "
				"odds, as in version 38)") >= 1);
		Check("NVCombat.log: sGiveWayKinds names kinds the test's table does not have",
			lines("f10 (the settings were read): sGiveWayKinds: 0 kinds still give way on the odds (none); not kinds of the table: "
				"civilian, brahmin, critter") >= 1);
		update();
		Check("bNoGiveWay 1: the Jackal (confidence 3) fights; the verdict line names version 38's mode",
			!RatioAt(1, st1) && lines("f10: 0011AA02 (jackal, reposition via picked entry (version 38: full); confidence 3 (4 read "
				"as 3), his value 4, his form's 4) at frame ") >= 1 && lines("rival: candidate 0011AA02 (") == cands);
		ini40("\r\nfEscapeChance = 1", "");
		tick();
		members(g_group, g_escMembers[0], { man1, x0 });
		update();
		life(x0, 2);
		update();
		update();
		Check("a group of two that loses a man: no decision", lines(decision) == 0);
		load();
		tick();
		life(x0, 0);
		members(g_group, g_escMembers[0], { man1, x0, x1 });
		update();
		life(x0, 2);
		life(x1, 2);
		update();
		update();
		Check("a group of three with one man left: no decision", lines(decision) == 0 && lines("f10 escape: 0011AA02 (") == 0);

		// group A of four men (the Ranger is no NPC record here): the Jackal, the robot and two extra men; the two die
		auto readyA = [&]() {
			load();
			tick();
			life(x0, 0);
			life(x1, 0);
			members(g_group, g_escMembers[0], { man0, man1, man2, x0, x1 });
			update();
			life(x0, 2);
			life(x1, 2);
			update();
			update();
		};
		// (11b) the weakest man of confidence 4 (his form's 3, so his 4 is not read as 3): his own no spends the decision. Version
		// 38 gives a full-mode kind of confidence 4 the mode reposition (ModeFor), so the first of his own reasons is the mode.
		g_f10FormConf[4] = 3;
		readyA();
		update();
		Check("a group of four that lost two, its weakest man of confidence 4: one decision, no, and it is spent",
			lines(decision) == 1 && lines("(peak 4, 2 men now) at frame ") == 1 && lines(": its weakest man 0011AA02 (jackal, "
				"value 50; the others 80 to 80) -> no (not a full-mode kind); the group's draw ") == 1 &&
			lines("f10 escape: 0011AA02 (") == 0);
		g_f10FormConf[4] = 4;

		// (11c) iMax 0: no free slot
		ini40("\r\nfEscapeChance = 1", "\r\niMax = 0");
		readyA();
		Check("no free rival slot: no start; the decision is spent", lines(decision) == 2 &&
			lines(" -> no (no rival slot); the group's draw ") == 1 && lines("f10 escape: 0011AA02 (") == 0);

		// (11d) the draw over fEscapeChance: no start, and no second decision for the group
		ini40("\r\nfEscapeChance = 0.00001", "");
		readyA();
		update();
		update();
		Check("the group's draw over fEscapeChance: no start, one decision only", lines(decision) == 3 &&
			lines(" -> no (the draw); the group's draw ") == 1 && lines("f10 escape: 0011AA02 (") == 0);

		// (11e) the start: the weakest man of a ready group, a free slot, the draw under fEscapeChance 1
		ini40("\r\nfEscapeChance = 1", "");
		readyA();
		const int ends0 = lines("f10 escape: 0011AA02's escape ends at frame ");
		Check("the escape starts: the decision, the start line, the verdict \"give way (a rival's escape)\", the candidate; the "
			"planner's call answers 1", lines(decision) == 4 && lines(" -> yes (it starts); the group's draw ") == 1 &&
			lines("f10 escape: 0011AA02 (jackal; the weakest man of his group; 3 free rival slots) starts at frame ") == 1 &&
			lines(", 800 units from the player: he gives way and is a candidate") == 1 &&
			lines(" -> give way (a rival's escape): R ") == 2 &&   // version 41: one more, (10b)'s keeping away
			lines("rival: candidate 0011AA02 (") == cands + 1 &&
			RatioAt(0, st1));
		Check("the squad log's f10 is 3 while the escape runs", lastRow("0011AA02")[43] == "3");

		// (11f) while it runs, group B's weakest man (the Ranger keyed to the Jackal's base, an NPC record, his target the
		// player) gets none: another escape runs, and B's decision is spent
		char* base0 = At<char*>(man0, kRefBaseForm);
		char* target0 = At<char*>(g_squadCtl[0], kControllerTarget);
		const UInt32 vtbl0 = At<UInt32>(man0, 0);
		At<char*>(man0, kRefBaseForm) = g_f10Base[1];
		At<UInt32>(man0, 0) = kVtblCharacter;
		At<char*>(g_squadCtl[0], kControllerTarget) = g_player;
		life(x0, 0);
		life(x1, 0);
		life(x2, 0);
		members(groupB, g_escMembers[1], { man0, x0, x1, x2 });
		updateOf(groupB);
		life(x0, 2);
		life(x1, 2);
		updateOf(groupB);
		updateOf(groupB);
		Check("group B while the Jackal's escape runs: its weakest man FF000A01 gets none (another escape runs); one decision",
			lines(decision) == 5 && lines(": its weakest man FF000A01 (jackal, value ") == 1 &&
			lines(" -> no (another escape runs); the group's draw ") == 1 && lines("f10 escape: FF000A01 (") == 0);

		// the Jackal has no Flee goal (his plan's goal is not in the table): his away point turns at 2 s and 4 s, and at
		// fEscapeTry (6 s) the escape is called off
		for (int i = 0; i < 80 && lines("f10 escape: 0011AA02's escape ends at frame ") == ends0; i++) update();
		Check("no Flee goal: the turns to 1 and 2, then the call-off at fEscapeTry; its end line with the distances",
			lines("f10 escape: 0011AA02's away point turns to turn 1 (+40 degrees) at frame ") == 1 &&
			lines("f10 escape: 0011AA02's away point turns to turn 2 (-40 degrees) at frame ") == 1 &&
			lines("s: called off; no Flee goal within fEscapeTry (6 s) at the turns 0 to 2; he fights on; from the player 800 units "
				"at the start, 800 at the nearest, 800 at the end") == 1 && !RatioAt(0, st1));

		// (11g) group C ready after the escape: fEscapeGap (600 s) is not over
		life(x0, 0);
		life(x1, 0);
		members(groupC, g_escMembers[2], { man0, x0, x1, x2 });
		updateOf(groupC);
		life(x0, 2);
		life(x1, 2);
		updateOf(groupC);
		updateOf(groupC);
		Check("group C after the escape: no start within fEscapeGap", lines(decision) == 6 &&
			lines(" -> no (fEscapeGap); the group's draw ") == 1 && lines("f10 escape: FF000A01 (") == 0);
		At<char*>(man0, kRefBaseForm) = base0;
		At<UInt32>(man0, 0) = vtbl0;
		At<char*>(g_squadCtl[0], kControllerTarget) = target0;
		update();

		// (11h) [Rival] iDebugMake 3 in a new fight of the Jackal, whose reference has an enable parent (so he stays in the
		// world when he gets away): his escape is forced whatever his group and the gap
		static char state1c[0x230];
		memset(state1c, 0, sizeof(state1c));
		At<char*>(state1c, kStateController) = g_squadCtl[1];
		At<float>(state1c, kStateHitStamp) = clock - 1.f;
		At<float>(state1c, kStateStrength) = 50.f;
		At<char*>(g_squadCtl[1], kControllerState) = state1c;
		g_rvParentOf = man1;
		members(g_group, g_escMembers[0], { man0, man1, man2 });
		update();
		update();
		ini40("\r\nfEscapeChance = 1\r\nfEscapeGap = 0", "\r\niDebugMake = 3\r\nfAwayNear = 5000\r\nfAwayFar = 9000");
		update();
		tick();
		Check("iDebugMake 3: the nearest man judged in the last 5 s who may leave is named",
			lines("rival debug: iDebugMake 3: 0011AA02, 800 units away, may leave: his escape starts at his next verdict") == 1);
		update();
		Check("iDebugMake 3: his escape starts at his next verdict, without a group's decision",
			lines("f10 escape: 0011AA02 (jackal; forced by iDebugMake 3; 3 free rival slots) starts at frame ") == 1 &&
			lines(decision) == 6 && RatioAt(0, state1c) && lines("rival: candidate 0011AA02 (") == cands + 2);

		// his places at FindCombatLocation's call; one line per second and man, so a second lies between two calls
		char place[kPlaceSize];
		char* world = At<char*>(g_cellExt, kCellWorld);
		auto home = [&](float x, float y) {
			At<float>(man1, kActorStartPos) = x;
			At<float>(man1, kActorStartPos + 4) = y;
			At<float>(man1, kActorStartPos + 8) = 0.f;
			At<char*>(man1, kActorStartSpace) = world ? world : g_cellExt;
		};
		auto within1 = [](float a, float b) { return fabsf(a - b) < 1.f; };
		g_fleeBranchStub = 3;                                 // cover near him: the engine's answer is not a door
		home(3000.f, 1000.f);                                 // 3162 units from the player: under fEscapeAway
		NewPlace(place);
		bool taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("a near home is passed over: the away point at turn 0, 3000 units beyond him on the line from the player",
			taken && within1(At<float>(place, 0), 3800.f) && within1(At<float>(place, 4), 0.f) && within1(At<float>(place, 8), 0.f) &&
			lines("f10 escape place: 0011AA02 at frame ") == 1 && lines(": the away point at turn 0 (straight) at (3800, 0, 0), "
				"3800 units from the player, 3000 from him; his home is nearer to the player than fEscapeAway; he is 800 units "
				"from the player") == 1 && lines("the place he gets: the away point, turn 0 (a rival's escape)") == 1);
		Sleep(2000);
		update();
		Check("no Flee goal 2 s after the start: turn 1",
			lines("f10 escape: 0011AA02's away point turns to turn 1 (+40 degrees) at frame ") == 2);
		NewPlace(place);
		taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("the away point at turn 1: turned +40 degrees about him", taken && within1(At<float>(place, 0), 3098.1f) &&
			within1(At<float>(place, 4), 1928.4f) && lines(": the away point at turn 1 (+40 degrees) at (3098, 1928, 0), 3649 units "
				"from the player, 3000 from him;") == 1);
		At<char*>(g_squadCtl[1], kControllerPlan) = g_planFlee;
		update();
		Check("his first Flee goal: its line; the turn's rule ends",
			lines("f10 escape: 0011AA02's first Flee goal at frame ") == 1 && lines(" s after the start, 800 units from the "
				"player") == 1);
		Sleep(1010);
		home(4000.f, 0.f);                                    // 4000 units from the player
		NewPlace(place);
		taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("a far home is taken", taken && within1(At<float>(place, 0), 4000.f) && within1(At<float>(place, 4), 0.f) &&
			lines(": his home, 4000 units from the player (fEscapeAway 3500); he is 800 units from the player") == 1);
		Sleep(1010);
		g_fleeBranchStub = 2;                                 // a door's far side
		NewPlace(place);
		At<float>(state1c, kStateDoorStamp) = 0.f;
		taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("a door outdoors is taken; the door is not shut for him", taken && At<float>(state1c, kStateDoorStamp) == 0.f &&
			lines(": a door (the engine's); he is 800 units from the player") == 1);
		Sleep(1010);
		At<char*>(man1, kRefParentCell) = g_cellIn;           // indoors
		At<char*>(man1, kActorStartSpace) = nullptr;
		g_fleeDoorSpace = g_cellExt2;
		NewPlace(place);
		taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("a door indoors is taken", taken && At<char*>(place, kPlaceSpace) == g_cellExt2 &&
			lines(": a door (the engine's); he is ") == 2);
		g_fleeDoorSpace = nullptr;
		Sleep(1010);
		g_fleeBranchStub = 3;
		NewPlace(place);
		taken = FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		update();
		Check("indoors without a door: refused for this pass, FindCombatLocation is told it failed; the escape still runs (no end "
			"line; the squad log's f10 3)", !taken &&
			lines(": refused, indoors without a door: no place in this pass, he fights on") == 1 &&
			lines("the place he gets: none, FindCombatLocation is told it failed: he fights on until the next pass (a rival's "
				"escape: indoors without a door)") == 1 && lastRow("0011AA02")[43] == "3" &&
			lines("f10 escape: 0011AA02's escape ends at frame ") == ends0 + 1);
		At<char*>(man1, kRefParentCell) = g_cellExt;
		home(4000.f, 0.f);

		// the fourth way: in view beyond fEscapeAway he stays (and F7's three ways keep him: fAwayNear 5000); out of view he
		// gets away
		put(man1, 0.f, 4000.f, 0.f);
		tick();
		Check("in view 4000 units away: he stays", lines("rival: 0011AA02 got away (") == aways &&
			lines("f10 escape: 0011AA02's escape ends at frame ") == ends0 + 1);
		put(man1, 4000.f, 0.f, 0.f);
		tick();
		Check("out of view beyond fEscapeAway: he gets away by the fourth way; the end line with his distances",
			lines("rival: 0011AA02 got away (out of view, beyond fEscapeAway (a rival's escape)): slot 0, Cur (") == 1 &&
			lines("rival: 0011AA02 got away (") == aways + 1 &&
			lines("s: he got away; out of view, beyond fEscapeAway (a rival's escape); from the player 800 units at the start, "
				"800 at the nearest, 4000 at the end") == 1 &&
			lines("rival: Cur's original 0011AA02 has the enable parent 16020914; it is not put away and stays in the world") >= 3);
		update();
		update();
		Check("he stays in the world: his next verdicts keep the escape's (the squad log's f10 3; the planner's call answers 1)",
			lastRow("0011AA02")[43] == "3" && RatioAt(0, state1c));
		Sleep(1010);
		NewPlace(place);
		FleeAt(kSiteFleePlaceFind, state1c, g_path26, place, 12);
		Check("his place line says he got away and stays in the world",
			lines(" (he got away and stays in the world): ") == 1);
		At<char*>(g_squadCtl[1], kControllerPlan) = g_plan[1];
		At<char*>(man1, kActorStartSpace) = nullptr;
		put(man1, 800.f, 0.f, 0.f);
		g_fleeBranchStub = 0;

		// (11h2) version 41 (F11, "Version 41, to build", step 2): Cur's record is away and his original stays in the world. A
		// new fight with the player as his target: he keeps away; with another target he is judged as before; no candidate,
		// no message. A ready group with him in it picks its weakest man among the others.
		tick();                                               // the copy of the staying originals is written at the tick
		const char* keptLine = "f10 escape keeps away: 0011AA02 (jackal) at frame ";
		const int kept0 = lines(keptLine), keptVerdicts0 = lines(": none -> give way (a rival's escape): R ");
		const int cands41 = lines("rival: candidate 0011AA02 ("), hud41 = g_hudCalls;
		static char state1d[0x230], state1e[0x230];
		auto fight = [&](char* s) {
			memset(s, 0, 0x230);
			At<char*>(s, kStateController) = g_squadCtl[1];
			At<float>(s, kStateHitStamp) = clock - 1.f;
			At<float>(s, kStateStrength) = 50.f;
			At<char*>(g_squadCtl[1], kControllerState) = s;
		};
		fight(state1d);
		update();
		update();
		Check("(11h2) a new fight, his target the player: he keeps away (its line once; the verdict \"give way (a rival's "
			"escape)\"; the squad log's f10 3; the planner's call answers 1)", lines(keptLine) == kept0 + 1 &&
			lines(": he is Cur's original, whose record is away; 800 units from the player") >= 2 &&
			lines(": none -> give way (a rival's escape): R ") == keptVerdicts0 + 1 && lastRow("0011AA02")[43] == "3" &&
			RatioAt(0, state1d));
		g_fleeBranchStub = 3;                                 // cover near him: the engine's answer is not a door
		NewPlace(place);
		taken = FleeAt(kSiteFleePlaceFind, state1d, g_path26, place, 12);
		g_fleeBranchStub = 0;
		Check("(11h2) his place: the escape's away point, and the line says he stays in the world", taken &&
			lines(" (he got away and stays in the world): the away point at turn 0 (straight) at (3800, 0, 0)") == 1);
		fight(state1e);
		At<char*>(g_squadCtl[1], kControllerTarget) = x2;
		update();
		update();
		Check("(11h2) a new fight with another target: he is judged as before (no escape's verdict, no line)",
			lines(keptLine) == kept0 + 1 && lastRow("0011AA02")[43] != "3" && !RatioAt(0, state1e));
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		update();
		Check("(11h2) the player his target again in the same fight: he keeps away, and its line comes at this first such verdict "
			"of the fight", lines(keptLine) == kept0 + 2 && RatioAt(0, state1e));
		Check("(11h2) he is no candidate and gets no message", lines("rival: candidate 0011AA02 (") == cands41 &&
			g_hudCalls == hud41);
		// group E of four men: he (value 50, the lowest), the robot (80) and two extra men; the two die. He is not ranked:
		// the robot is the group's weakest man and decides (he cannot become a rival)
		const int decisions41 = lines(decision);
		life(x0, 0);
		life(x1, 0);
		members(groupE, g_escMembers[4], { man1, man2, x0, x1 });
		updateOf(groupE);
		life(x0, 2);
		life(x1, 2);
		updateOf(groupE);
		updateOf(groupE);
		Check("(11h2) a group of four with him that lost two: he is not ranked; its weakest man is the robot",
			lines(decision) == decisions41 + 1 && lines(": its weakest man FF000A03 (robot, value 80; no other man ranked) -> no (he "
				"cannot become a rival)") == 1 && lines("f10 escape: 0011AA02 (jackal; ") == 2);
		life(x0, 0);
		life(x1, 0);

		// (11h3) version 41, second build (F11, "After the stopped first run, decided", item 2): his controller has no target at
		// a new fight's first verdict. The player among his group's targets: he keeps away from that verdict on; the group's
		// only target another actor, or no target: he is judged as his gang, and the line says so once. His target a creature
		// with the teammate flag: he keeps away.
		const char* judgedLine = "f10 escape judged as his gang: 0011AA02 (jackal) at frame ";
		static char state1f[0x230], state1g[0x230], state1h[0x230], state1i[0x230];
		char* const targets0 = At<char*>(g_targets, kTargetActor);
		const UInt32 targetCount0 = At<UInt32>(g_group, kGroupTargets + kArrayCount);
		g_f10PlayerStrength = 300.f;
		At<char*>(g_targets, kTargetActor) = g_player;        // the group's targets: the player and the enemy
		fight(state1f);
		At<char*>(g_squadCtl[1], kControllerTarget) = nullptr;
		const int keptA = lines(keptLine), judgedA = lines(judgedLine), noneEsc = lines(": none -> give way (a rival's escape): R ");
		update();
		Check("(11h3a) no target, the player among his group's targets: the first verdict line is \"none -> give way (a rival's "
			"escape)\"; the \"keeps away\" line names no target and the player's side among the group's targets",
			lines(": none -> give way (a rival's escape): R ") == noneEsc + 1 && lines(keptLine) == keptA + 1 &&
			lines(": he is Cur's original, whose record is away; 800 units from the player; his target none; 2 targets of his group, "
				"the player's side among them: yes") == 1 && lines(judgedLine) == judgedA);
		const bool rowA = lastRow("0011AA02")[43] == "3";
		// the engine gives his controller its target a moment later: the planner's call answers 1 at once, from this verdict
		// (with no target the hook gives the engine's answer, as since version 30)
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		const bool ratioA = RatioAt(0, state1f);
		Check("(11h3a) the squad log's f10 3; when his controller gets the player as its target, the planner's call answers 1 "
			"from that first verdict", rowA && ratioA);
		update();
		update();
		Check("(11h3a) the next verdicts: the line once", lines(keptLine) == keptA + 1 && lines(judgedLine) == judgedA &&
			lastRow("0011AA02")[43] == "3" && RatioAt(0, state1f));
		At<char*>(g_squadCtl[1], kControllerTarget) = nullptr;
		update();
		update();
		Check("(11h3a) no target again in the same fight, the player still among the group's targets: he keeps away, no line",
			lines(keptLine) == keptA + 1 && lines(judgedLine) == judgedA && lastRow("0011AA02")[43] == "3");
		At<char*>(g_targets, kTargetActor) = nullptr;         // the group drops the player: judged as his gang, its line once
		update();
		update();
		Check("(11h3a) the group drops the player in the same fight: judged as his gang, its line once with no target and the "
			"player's side not among the group's targets", lines(judgedLine) == judgedA + 1 &&
			lines(": he is Cur's original, whose record is away; his target none; 1 targets of his group, the player's side among "
				"them: no") == 1 && lastRow("0011AA02")[43] != "3");
		fight(state1g);                                       // (b) the group's only target the enemy
		update();
		update();
		Check("(11h3b) no target, the group's only target another actor: judged as before, the line once",
			lines(judgedLine) == judgedA + 2 && lines(keptLine) == keptA + 1 &&
			lines(": he is Cur's original, whose record is away; his target none; 1 targets of his group, the player's side among "
				"them: no") == 2 && lastRow("0011AA02")[43] != "3");
		fight(state1h);                                       // (c) no target in the group
		At<UInt32>(g_group, kGroupTargets + kArrayCount) = 0;
		update();
		update();
		Check("(11h3c) no target and none in the group: judged as before, the line once", lines(judgedLine) == judgedA + 3 &&
			lines(keptLine) == keptA + 1 && lines(": he is Cur's original, whose record is away; his target none; 0 targets of his "
				"group, the player's side among them: no") == 1 && lastRow("0011AA02")[43] != "3");
		At<UInt32>(g_group, kGroupTargets + kArrayCount) = targetCount0;
		const UInt32 vtblX2 = At<UInt32>(x2, 0);              // (d) his target a creature with the teammate flag
		const UInt8 mateX2 = At<UInt8>(x2, kActorTeammate);
		At<UInt32>(x2, 0) = kVtblCreature;
		At<UInt8>(x2, kActorTeammate) = 1;
		fight(state1i);
		At<char*>(g_squadCtl[1], kControllerTarget) = x2;
		update();
		update();
		Check("(11h3d) his target a creature with the teammate flag: he keeps away; the line names it",
			lines(keptLine) == keptA + 2 && lines(judgedLine) == judgedA + 3 && lines(": he is Cur's original, whose record is away; "
				"800 units from the player; his target FF000D03; 1 targets of his group, the player's side among them: no") == 1 &&
			lastRow("0011AA02")[43] == "3" && RatioAt(0, state1i));
		At<UInt32>(x2, 0) = vtblX2;
		At<UInt8>(x2, kActorTeammate) = mateX2;
		At<char*>(g_targets, kTargetActor) = targets0;
		g_f10PlayerStrength = -5.f;
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;

		// (11h4) version 41, third build (F11, "After the second stopped run, decided", item 2; "Version 41, the third build",
		// step 2): the staying original's place at FindCombatLocation's call, each case in a new fight with the player as his
		// target. fAwayFar 6000 for these cases (9000 before and after); the engine's answer is cover near him. The man whose
		// escape runs (f) is (11h)'s cases above, which this build leaves as they were.
		auto ini41c = [&](int stay, int awayFar, int corner = -1) {   // version 41, fourth build: fCornerNear when 0 or more
			char f[128], r[96], c[32] = "";
			if (corner >= 0) _snprintf_s(c, sizeof(c), _TRUNCATE, "\r\nfCornerNear = %d", corner);
			_snprintf_s(f, sizeof(f), _TRUNCATE, "\r\nfEscapeChance = 1\r\nfEscapeGap = 0\r\niEscapeStay = %d%s", stay, c);
			_snprintf_s(r, sizeof(r), _TRUNCATE, "\r\niDebugMake = 3\r\nfAwayNear = 5000\r\nfAwayFar = %d", awayFar);
			ini40(f, r);
		};
		auto ask = [&](char* s) {            // a second after the last ask: the place line is written at most once a second
			Sleep(1010);
			NewPlace(place);
			return FleeAt(kSiteFleePlaceFind, s, g_path26, place, 12);
		};
		char* const outside = world ? world : g_cellExt;
		auto placeAt = [&](float x, float y, char* space) {
			return within1(At<float>(place, 0), x) && within1(At<float>(place, 4), y) && within1(At<float>(place, 8), 0.f) &&
				At<char*>(place, kPlaceSpace) == space;
		};
		auto newFight = [&](char* s) {
			fight(s);
			update();
			update();
		};
		const char* stayLine = "f10 escape place: 0011AA02 at frame ";
		const char* tryGone = " gave no Flee goal; the next is ";
		static char state1j[0x230], state1k[0x230], state1l[0x230], state1m[0x230], state1n[0x230], state1o[0x230],
			state1p[0x230];
		ini41c(1, 6000);
		Check("(11h4) the settings line names iEscapeStay", lines("fEscapeTry 6 s; iEscapeStay 1 (the man who stays out: where "
			"he stands when far or after three away points)") >= 1);
		g_fleeBranchStub = 3;
		const int kept4 = lines(keptLine), tries0 = lines(tryGone);
		// (a) outdoors, 7000 units out, no home: where he stands at each call
		put(man1, 7000.f, 0.f, 0.f);
		newFight(state1j);
		bool a1 = ask(state1j) && placeAt(7000.f, 0.f, outside);
		bool a2 = ask(state1j) && placeAt(7000.f, 0.f, outside);
		update();
		Check("(11h4a) 7000 units out, his home refused: his own position at the first call and the next, fplace 10; the place "
			"line and the flight line say \"where he stands\"", lines(keptLine) == kept4 + 1 && a1 && a2 &&
			lastRow("0011AA02")[40] == "10" && lines(" (he got away and stays in the world): where he stands (7000 units from the "
				"player, fAwayFar 6000); he is 7000 units from the player") == 2 &&
			lines("the place he gets: where he stands (a rival's escape; he stays out)") >= 1 && lines(tryGone) == tries0);
		// (b) 2000 units out, no Flee goal: straight, +40, -40, then his own position, which stays
		put(man1, 2000.f, 0.f, 0.f);
		newFight(state1k);
		bool b0 = ask(state1k) && placeAt(5000.f, 0.f, outside);
		bool b1 = ask(state1k) && placeAt(4298.1f, 1928.4f, outside);
		bool b2 = ask(state1k) && placeAt(4298.1f, -1928.4f, outside);
		bool b3 = ask(state1k) && placeAt(2000.f, 0.f, outside);
		bool b4 = ask(state1k) && placeAt(2000.f, 0.f, outside);
		Check("(11h4b) 2000 units out without a Flee goal: the away point straight, at +40, at -40, then where he stands, which "
			"stays; a line for each try given up", b0 && b1 && b2 && b3 && b4 &&
			lines(": the away point at turn 0 (straight) at (5000, 0, 0), 5000 units from the player, 3000 from him") >= 1 &&
			lines(": the away point at turn 1 (+40 degrees) at (4298, 1928, 0)") == 1 &&
			lines(": the away point at turn 2 (-40 degrees) at (4298, -1928, 0)") == 1 &&
			lines(": the away point at turn 0 gave no Flee goal; the next is the away point at turn 1") == 1 &&
			lines(": the away point at turn 1 gave no Flee goal; the next is the away point at turn 2") == 1 &&
			lines(": the away point at turn 2 gave no Flee goal; the next is where he stands") == 1 &&
			lines(tryGone) == tries0 + 3 && lines(": where he stands (three away points gave no Flee goal); he is 2000 units from "
				"the player") == 2);
		// (c) a new fight: straight again; asked with a Flee goal the try is kept; without one, the next
		newFight(state1l);
		bool c0 = ask(state1l) && placeAt(5000.f, 0.f, outside);
		At<char*>(g_squadCtl[1], kControllerPlan) = g_planFlee;
		bool c1 = ask(state1l) && placeAt(5000.f, 0.f, outside);
		At<char*>(g_squadCtl[1], kControllerPlan) = g_plan[1];
		bool c2 = ask(state1l) && placeAt(4298.1f, 1928.4f, outside);
		Check("(11h4c) a new fight starts straight again; asked again with a Flee goal the try is kept, without one the next",
			c0 && c1 && c2 && lines(tryGone) == tries0 + 4);
		// (d) indoors without a door: his own position, and the call answers that a place was found
		newFight(state1p);
		At<char*>(man1, kRefParentCell) = g_cellIn;
		bool d0 = ask(state1p) && placeAt(2000.f, 0.f, g_cellIn);
		At<char*>(man1, kRefParentCell) = g_cellExt;
		Check("(11h4d) indoors without a door: his own position in his cell; the call answers that a place was found",
			d0 && lines(": where he stands (indoors without a door); he is -1 units from the player") == 1);
		// (e) his home passing the check, 4000 from the player: his home, as before
		home(4000.f, 0.f);
		newFight(state1m);
		bool e0 = ask(state1m) && placeAt(4000.f, 0.f, outside);
		Check("(11h4e) his home passing the home check, 4000 from the player: his home, as before", e0 &&
			lines(" (he got away and stays in the world): his home, 4000 units from the player (fEscapeAway 3500); he is 2000 "
				"units from the player") == 1);
		At<char*>(man1, kActorStartSpace) = nullptr;
		// (g) iEscapeStay 0: the second build's answers in (a), (b) and (d)
		ini41c(0, 6000);
		put(man1, 7000.f, 0.f, 0.f);
		newFight(state1n);
		bool g0 = ask(state1n) && placeAt(10000.f, 0.f, outside);
		put(man1, 2000.f, 0.f, 0.f);
		bool g1 = ask(state1n) && placeAt(5000.f, 0.f, outside);
		bool g2 = ask(state1n) && placeAt(5000.f, 0.f, outside);
		At<char*>(man1, kRefParentCell) = g_cellIn;
		bool g3 = !ask(state1n);
		At<char*>(man1, kRefParentCell) = g_cellExt;
		Check("(11h4g) iEscapeStay 0: 7000 out the away point 3000 beyond him; 2000 out straight at every call, no try given up; "
			"indoors without a door refused", g0 && g1 && g2 && g3 && lines(tryGone) == tries0 + 4 &&
			lines(" (he got away and stays in the world): refused, indoors without a door: no place in this pass, he fights on") == 1);
		// (h) iEscapeStay 2, 7000 units out: his home 7000 from the player when its refusal is "not farther"; his own position
		// when the refusal is another (his start in another cell)
		ini41c(2, 6000);
		put(man1, 7000.f, 0.f, 0.f);
		home(0.f, 7000.f);
		newFight(state1o);
		bool h0 = ask(state1o) && placeAt(0.f, 7000.f, outside);
		At<char*>(man1, kActorStartSpace) = g_cellIn;
		bool h1 = ask(state1o) && placeAt(7000.f, 0.f, outside);
		Check("(11h4h) iEscapeStay 2: his home in the place of where he stands when its refusal is \"not farther\" and it lies "
			"7000 from the player; his own position when the refusal is another", h0 && h1 &&
			lines(": his home, 7000 units from the player (iEscapeStay 2, in the place of where he stands: 7000 units from the "
				"player, fAwayFar 6000; fEscapeAway 3500)") == 1);

		// (11h5) version 41, fourth build (F11, "After the stopped sitting, decided", item 2; "Version 41, the fourth build",
		// step 2): the cornered man, fCornerNear 1000 (the default). Each case in a new fight with the player as his target.
		static char state1q[0x230], state1r[0x230], state1s[0x230], state1t[0x230], state1u[0x230];
		const char* cornLine = "f10 escape cornered: 0011AA02 at frame ";
		const char* cornVerdict = "fight -> fight (a rival's escape: cornered): R ";
		const char* cornPlace = " (he got away and stays in the world): refused, cornered: no place in this pass, he fights on; "
			"he is ";
		ini41c(1, 6000);
		Check("(11h5) the settings line names fCornerNear", lines("; iEscapeStay 1 (the man who stays out: where he stands when "
			"far or after three away points); fCornerNear 1000 units (where he would stand nearer to the player, he is cornered "
			"and fights)") >= 1);
		At<char*>(man1, kActorStartSpace) = nullptr;
		const int starts5 = lines(") starts at frame "), msgs5 = lines("rival message:"), cands5 = lines("rival: candidate 0011AA02"),
			judged5 = lines(judgedLine);
		// (a) 2000 units out: straight, +40, -40, his own position; then the player 400 units from him and the place asked again
		put(man1, 2000.f, 0.f, 0.f);
		newFight(state1q);
		bool qa = ask(state1q) && ask(state1q) && ask(state1q) && ask(state1q) && placeAt(2000.f, 0.f, outside);
		put(man1, 400.f, 0.f, 0.f);
		const bool qCall = ask(state1q);
		update();
		update();
		Check("(11h5a) 2000 out: the three away points and where he stands; then 400 units from the player the call answers 0, "
			"the cornered line once with 400 units, the place line says \"refused, cornered\", the verdict \"fight (a rival's "
			"escape: cornered)\", fplace 8, f10 0, the planner's call answers 0", qa && !qCall && lines(cornLine) == 1 &&
			lines(": where he would stand the player is 400 units from him (fCornerNear 1000); he fights for the rest of this "
				"fight") == 1 && lines(cornPlace) == 1 && lines(cornVerdict) == 1 && lastRow("0011AA02")[40] == "8" &&
			lastRow("0011AA02")[43] == "0" && !RatioAt(0, state1q));
		NewPlace(place);
		FleeAt(kSiteFleePlaceFind, state1q, g_path26, place, 12);
		update();
		Check("(11h5a) asked again in the same fight: no second cornered line, no place line, the verdict stays",
			lines(cornLine) == 1 && lines(cornPlace) == 1 && lines(cornVerdict) == 1 && lastRow("0011AA02")[43] == "0" &&
			!RatioAt(0, state1q));
		// (b) a new fight after (a): he keeps away again, the straight point first
		const int keptB = lines(keptLine);
		newFight(state1r);
		bool rb = ask(state1r) && placeAt(3400.f, 0.f, outside);
		Check("(11h5b) a new fight: \"give way (a rival's escape)\" again and the straight point", rb &&
			lines(keptLine) == keptB + 1 && lastRow("0011AA02")[43] == "3" && RatioAt(0, state1r) && lines(cornLine) == 1);
		// (d) a fight that starts 300 units from the player: three away points, cornered at the fourth ask
		put(man1, 300.f, 0.f, 0.f);
		newFight(state1s);
		bool sd = ask(state1s) && ask(state1s) && ask(state1s);
		const bool sCall = ask(state1s);
		update();
		Check("(11h5d) 300 units out: three away points, cornered at the fourth ask", sd && !sCall && lines(cornLine) == 2 &&
			lines(": where he would stand the player is 300 units from him (fCornerNear 1000)") == 1 &&
			lines(cornVerdict) == 2 && lastRow("0011AA02")[43] == "0");
		// (c) none of this started an escape, noted a candidate, wrote a rival message or a "judged as his gang" line
		Check("(11h5c) the cornered man starts no escape, is no candidate, gets no message and no \"judged as his gang\" line",
			lines(") starts at frame ") == starts5 && lines("rival message:") == msgs5 &&
			lines("rival: candidate 0011AA02") == cands5 && lines(judgedLine) == judged5);
		// (e) fCornerNear 0: the third build's answers in (a) and (d)
		ini41c(1, 6000, 0);
		At<char*>(man1, kActorStartSpace) = nullptr;
		Check("(11h5e) the settings line says fCornerNear 0 is off", lines("fCornerNear 0 units (off)") >= 1);
		put(man1, 2000.f, 0.f, 0.f);
		newFight(state1t);
		bool ta = ask(state1t) && ask(state1t) && ask(state1t) && ask(state1t);
		put(man1, 400.f, 0.f, 0.f);
		bool tb = ask(state1t) && placeAt(400.f, 0.f, outside);
		put(man1, 300.f, 0.f, 0.f);
		newFight(state1u);
		bool ua = ask(state1u) && ask(state1u) && ask(state1u) && ask(state1u) && placeAt(300.f, 0.f, outside);
		update();
		Check("(11h5e) fCornerNear 0: where he stands at 400 and 300 units, no cornered line", ta && tb && ua &&
			lines(cornLine) == 2 && lastRow("0011AA02")[43] == "3");
		// back to (11h3)'s state for (11i)
		ini41c(1, 9000);
		At<char*>(man1, kActorStartSpace) = nullptr;
		put(man1, 800.f, 0.f, 0.f);
		g_fleeBranchStub = 0;
		At<char*>(g_squadCtl[1], kControllerState) = state1i;
		const int kept11i = lines(keptLine);

		// (11i) his return: the escort's spawn gives a reference of another base, which is removed in the same tick
		const int failedNow = lines("rival FAILED");
		g_rvSpawnWrong = g_rvSpawned + 1;
		walk();
		for (int i = 0; i < 6 && lines("rival: Cur returns (") < 4; i++) tick();
		g_rvSpawnWrong = -1;
		const UInt32 rivalId = 0xFF000C01 + UInt32(g_rvSpawned - 2), escortId = rivalId + 1;
		char want[160];
		_snprintf_s(want, sizeof(want), _TRUNCATE, "rival FAILED: the spawn of an escort (base 001689D0): the function gave a "
			"reference that is not an NPC of that base; %08X (its base ", escortId);
		char disable[32], mark[32];
		_snprintf_s(disable, sizeof(disable), _TRUNCATE, "%08X: Disable", escortId);
		_snprintf_s(mark, sizeof(mark), _TRUNCATE, "%08X: MarkForDelete", escortId);
		Check("a rejected spawn: Disable and MarkForDelete in the same tick, and the FAILED line says so",
			lines(want) == 1 && lines(") is disabled and marked for delete") == 1 && sent(disable) == 1 && sent(mark) == 1 &&
			lines("rival FAILED") == failedNow + 1);
		Check("the return line: no escort, the player's health and whether his fight was quiet",
			lines("; escorts 0 of 1: none; weapon 000E3778 (rank 1, with its list); the player's health ") == 1 &&
			lines(", his fight quiet") >= 1);
		// version 41: from the return on his original is an ordinary man
		fight(state1d);
		update();
		update();
		Check("(11i) version 41: after the return his original, in a new fight with the player, is judged as before",
			lines(keptLine) == kept11i && lastRow("0011AA02")[43] != "3" && !RatioAt(0, state1d));

		// (11j) his combat target at the first tick with a controller
		char* rv = g_rvActor[g_rvSpawned - 2];
		At<char*>(g_rvCtl[g_rvSpawned - 2], kControllerTarget) = g_player;
		tick();                                               // the checks a tick after the spawn
		put(rv, 0.f, -1000.f, 0.f);
		tick();                                               // within fEngage: StartCombat gives him a controller
		tick();
		// (the earlier returns logged their target "none" and their killer "none": no controller target, no killer set)
		const int targets = lines("rival: Cur's combat target at his first tick with a combat controller (");
		Check("the rival's combat target at his first tick with a combat controller: the player (the test's player has ID 0 "
			"and no base), once", lines("rival: Cur's combat target at his first tick with a combat controller (1000 units from "
				"the player): 00000000 (base 00000000, \"\"), the player") == 1 && lines(": none") >= 1);

		// (11k) a returned rival's party: the Jackal's actor stands in for the returned rival (his reference ID is the rival's,
		// a returned rival under iRankMax); group D is he and one escort, the escort dies: he starts, as his group's last man
		At<UInt32>(man1, kFormRefId) = rivalId;
		life(x0, 0);
		members(groupD, g_escMembers[3], { man1, x0 });
		updateOf(groupD);
		life(x0, 2);
		updateOf(groupD);
		updateOf(groupD);
		char rivalWeakest[96], rivalStart[128];
		_snprintf_s(rivalWeakest, sizeof(rivalWeakest), _TRUNCATE, ": its weakest man %08X (jackal, value 50, a returned rival "
			"under iRankMax; no other man ranked) -> yes (it starts)", rivalId);
		_snprintf_s(rivalStart, sizeof(rivalStart), _TRUNCATE, "f10 escape: %08X (jackal; the weakest man of his group; his own "
			"slot, a returned rival under iRankMax) starts at frame ", rivalId);
		Check("a returned rival's party of two that lost its escort: he is the weakest and starts in his own slot",
			lines(decision) == 8 && lines("(peak 2, 1 men now) at frame ") == 1 && lines(rivalWeakest) == 1 &&
			lines(rivalStart) == 1);
		At<UInt32>(man1, kFormRefId) = 0x0011AA02;
		Sleep(10200);                                         // the "f10 test:" line comes every 10 s
		update();
		Check("NVCombat.log: the \"f10 test:\" line counts the starts and the decisions without a start by reason",
			lines("; rivals' escapes started 3; groups' decisions 8, without a start for the weakest man may not leave 2, no slot "
				"1, another running 1, fEscapeGap 1, the draw 1") >= 1);

		// his killer at his death
		At<char*>(rv, kActorKiller) = g_player;
		At<UInt32>(rv, kActorLifeState) = 1;
		tick();
		Check("his death: the killer the engine recorded, the player",
			lines("rival: Cur's killer as the engine recorded it: 00000000 (base 00000000, \"\"), the player") == 1);
		tick();
		Check("the target is logged once per return", lines("rival: Cur's combat target at his first tick with a combat "
			"controller (") == targets);
		tick();
		tick();

		// ---- (12) version 47 (docs/feature-plan.md, F7, "Version 47, to build: the wider rivals", step 2): [Rival] bOnSight.
		// The Jackal's base is in faction A, the player (who has no base here) in faction P through a change made in the game.
		// The answer comes with the next message 20, so an update before it has none.
		{
			static char facA[0x50], facP[0x50], dataA[8], dataP[8], entry[12], nodeEntry[8], nodeP[8], changeA[8], nodeChange[8];
			static char playerFc[0x10], manFc[0x10];
			static char sight[12][0x230];
			char* manBase = g_f10Base[4];
			At<char*>(dataA, kRankFaction) = facA;
			At<char*>(manBase, kBaseFactions + kNodeData) = dataA;
			At<char*>(dataP, kRankFaction) = facP;
			At<char*>(nodeP, kNodeData) = dataP;
			At<char*>(playerFc, kExtraFcList) = nodeP;
			g_rvPlayerFc = playerFc;
			At<char*>(entry, kEntryFaction) = facP;
			At<char*>(changeA, kRankFaction) = facA;
			At<signed char>(changeA, kRankRank) = -1;
			At<char*>(nodeChange, kNodeData) = changeA;
			At<char*>(manFc, kExtraFcList) = nodeChange;
			// how faction A sees the player's: its entry for P (0: no entry), its flag "the player is an enemy"
			auto relation = [&](int r, bool flag) {
				At<int>(entry, kEntryRelation) = r;
				At<char*>(nodeEntry, kNodeData) = entry;
				At<char*>(facA, kFactionEntries + kNodeData) = r ? entry : nullptr;
				At<UInt32>(facA, kFactionFlags) = flag ? kFactionPcEnemy : 0;
			};
			int used = 0;
			auto next = [&](int aggression, int r, bool flag) { g_f10Aggr = aggression; relation(r, flag); fight(sight[used++]); };
			const char* cand12 = "rival: candidate 0011AA02 (";
			const char* asked = "rival on sight: 0011AA02 (";
			members(g_group, g_squadMembers, { g_squadActor[0], g_squadActor[1], g_squadActor[2] });
			At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
			put(man1, 800.f, 0.f, 0.f);
			g_rvCountAnswer = 2;
			g_rvRecords.clear();
			ini(rivalOn + "\r\nbOnSight = 1");
			Check("(12) NVCombat.log: version 47's settings line", lines("settings: rival (version 47): on sight 1 (only a man who "
				"would attack the player on sight becomes a rival); escorts of a faction's band 4 5 5") >= 1 &&
				lines("settings: rival (version 47): on sight 0 (not asked; ") >= 1 && lines("rival on sight: ") == 0);
			load();
			scene();

			// (12a) aggression 2 against a neutral, as a Fiend: no answer, no candidate; the answer yes; then a candidate
			int c12 = lines(cand12);
			next(2, 0, false);
			update();
			update();
			Check("(12a) no answer yet: he gives way and is no candidate", lines(cand12) == c12 && lines(asked) == 0 &&
				RatioAt(0, sight[0]));
			Message(20);
			Check("(12a) the answer, on the main thread: yes, with the man, his kind, his band and both answers",
				lines("rival on sight: 0011AA02 (jackal, band jackal) at frame ") == 1 && lines(": yes (aggression 2, relation "
					"neutral); with the player's crimes, as GetFactionRelation: neutral") == 1);
			update();
			Check("(12a) yes: his next verdict notes him", lines(cand12) == c12 + 1);
			update();
			Message(20);
			update();
			Message(20);
			Check("(12a) once per man and fight: one line, one candidate", lines(asked) == 1 && lines(cand12) == c12 + 1);

			// (12b) a friendly faction's man the player hit: the faction's flag is set, its entries say nothing
			next(1, 0, true);
			update();
			Message(20);
			update();
			update();
			Check("(12b) a new fight asks again: no (aggression 1, neutral), though the player's crime makes him an enemy; no "
				"candidate", lines(asked) == 2 && lines(cand12) == c12 + 1 && lines(": no (aggression 1, relation neutral); with "
				"the player's crimes, as GetFactionRelation: enemy") == 1);
			// (12c) a faction that reputation made hostile: its entry says enemy
			next(1, rival::kEnemy, false);
			update();
			Message(20);
			update();
			Check("(12c) aggression 1 against an enemy: yes, a candidate", lines(asked) == 3 && lines(cand12) == c12 + 2 &&
				lines(": yes (aggression 1, relation enemy); with the player's crimes, as GetFactionRelation: enemy") == 1);
			// (12d) the same faction, but a change made in the game took him out of it
			g_rvManFc = manFc;
			next(1, rival::kEnemy, false);
			update();
			Message(20);
			update();
			Check("(12d) taken out of that faction in the game: no", lines(asked) == 4 && lines(cand12) == c12 + 2 &&
				lines(": no (aggression 1, relation neutral); with the player's crimes, as GetFactionRelation: neutral") == 1);
			g_rvManFc = nullptr;
			// (12e) iDebugMake 1 takes no man whose answer is no
			const int nobody = lines("rival debug: iDebugMake 1: no man F10 judged in the last 5 s stands within 4000 units");
			next(1, 0, false);
			ini(rivalOn + "\r\nbOnSight = 1\r\niDebugMake = 1");
			update();
			tick();
			Check("(12e) iDebugMake 1: nobody", lines("rival debug: iDebugMake 1: no man F10 judged in the last 5 s stands within "
				"4000 units") == nobody + 1);

			// (12f) the escape: a group of four that lost two (the Jackal is weaker than the robot). Without an answer its decision stays open; no spends it; yes
			// starts him
			ini40("\r\nfEscapeChance = 1", "\r\nbOnSight = 1");
			load();
			scene();
			tick();                                           // the count of free slots
			int dec = lines(decision);
			const int began = lines("f10 escape: 0011AA02 (jackal; the weakest man of his group; ");
			life(x0, 0); life(x1, 0);
			members(groupB, g_escMembers[1], { man1, man2, x0, x1 });
			next(1, 0, false);
			updateOf(groupB);
			life(x0, 2); life(x1, 2);
			updateOf(groupB);
			updateOf(groupB);
			Check("(12f) no answer yet: no decision of his group", lines(decision) == dec);
			Message(20);
			updateOf(groupB);
			updateOf(groupB);
			Check("(12f) no: the decision is made, he does not leave", lines(decision) == dec + 1 &&
				lines("f10 escape: 0011AA02 (jackal; the weakest man of his group; ") == began);
			load();
			scene();
			tick();
			life(x0, 0); life(x1, 0);
			members(groupC, g_escMembers[2], { man1, man2, x0, x1 });
			next(2, 0, false);
			updateOf(groupC);
			Message(20);
			life(x0, 2); life(x1, 2);
			updateOf(groupC);
			updateOf(groupC);
			Check("(12f) yes: his escape starts", lines(decision) == dec + 2 &&
				lines("f10 escape: 0011AA02 (jackal; the weakest man of his group; ") == began + 1);

			// (12g) a band beyond the six: the leveled list picked the Ranger's base. With bOnSight 0 he is no candidate
			// (his confidence 3: only the Jackal's line in the test's table reads 4 as 3)
			At<char*>(g_f10Extra, kExtraLcPicked) = g_f10Base[0];
			g_f10Conf[1] = g_f10FormConf[4] = 3;
			ini(rivalOn);
			load();
			scene();
			c12 = lines(cand12);
			const int asked12 = lines("rival on sight: ");
			next(2, 0, false);
			update();
			Message(20);
			update();
			Check("(12g) bOnSight 0: a man of the ncr band gives way and is no candidate, nobody is asked", lines(cand12) == c12 &&
				RatioAt(0, sight[used - 1]) &&
				lines("rival on sight: ") == asked12);
			ini(rivalOn + "\r\nbOnSight = 1");
			next(1, rival::kEnemy, false);
			update();
			Message(20);
			update();
			Check("(12g) bOnSight 1 and yes: a candidate of the band ncr", lines(cand12) == c12 + 1 &&
				lines("rival: candidate 0011AA02 (base 00174084, band ncr, male, guns; ") == 1);

			// (12h) he gets away and returns: a faction's party, four escorts, each on his own trail point; the record
			ini(rivalOn + "\r\nbOnSight = 1\r\niDebugMake = 2");
			update();
			tick();
			Check("(12h) he gets away: Cole, the message with the band's word", lines(" got away (debug): slot 0, Cole (band ncr, "
				"male, guns)") == 1 && !strcmp(g_hudText, "A soldier got away from you."));
			g_rvCountAnswer = 0;
			const int first12 = g_rvSpawned, bad12 = lines("rival FAILED");
			walk();
			for (int i = 0; i < 6 && lines("rival: Cole returns (") < 1; i++) tick();
			bool places = g_rvSpawned == first12 + 5;
			for (int i = 0; i < 5 && places; i++) places = at(g_rvActor[first12 + i], 0.f, -3600.f - 450.f * float(i), 0.f);
			tick();
			Check("(12h) the return of a faction's man, rank 1: four escorts of four, each at the next older point", places &&
				lines("; escorts 4 of 4: ") == 1 && lines("rival FAILED") == bad12);
			save();
			const std::vector<unsigned char> six = g_rvRecords.size() == 1 ? g_rvRecords[0].data : std::vector<unsigned char>();
			Check("(12h) save: the slot holds the party of five", six.size() == rival::kRecordBytes && six[4 + 1 + rival::kNameLen +
				4 + rival::kBandLen + 1 + 1 + 1 + 4 + 4 + 8 + 8 + 4 + 12 + 1 + 4 + 1] == 5);
			load();
			save();
			Check("(12h) loaded and saved again: the same bytes", g_rvRecords.size() == 1 && g_rvRecords[0].data == six);
			g_rvCountAnswer = 2;
			g_rvRecords.clear();

			// (12i) the read faults: one OFF line; the ncr band has no rivals any more, the Jackals go on as in version 41
			ini(rivalOn + "\r\nbOnSight = 1");
			load();
			scene();
			c12 = lines(cand12);
			next(2, 0, false);
			At<char*>(manBase, kBaseFactions + kNodeNext) = reinterpret_cast<char*>(0x10);
			update();
			Message(20);
			update();
			Message(20);
			update();
			Check("(12i) the read faults: one \"rival: OFF\" line, no candidate of the ncr band", lines(cand12) == c12 &&
				lines("rival: OFF for the bands beyond the six gangs' (the on-sight read faulted, 0xC0000005)") == 1);
			At<char*>(g_f10Extra, kExtraLcPicked) = g_f10Base[1];
			g_f10Conf[1] = g_f10FormConf[4] = 4;
			next(0, 0, false);
			update();
			Message(20);
			update();
			Check("(12i) the Jackal is a candidate without the test, as in version 41; no second OFF line", lines(cand12) == c12 + 1 &&
				lines("rival: OFF for the bands ") == 1);
			At<char*>(manBase, kBaseFactions + kNodeNext) = nullptr;
			At<char*>(manBase, kBaseFactions + kNodeData) = nullptr;
			g_rvPlayerFc = nullptr;
			g_f10Aggr = 0;
			ini(rivalOn);
			load();
			Check("version 47 wrote no squad fault", lines("SQUAD FAULT ") == 0 && lines("rival save: FAULT") == 0 &&
				lines("rival load: FAULT") == 0);
			g_rvCountAnswer = 0;
		}
		g_rvParentOf = nullptr;
		members(g_group, g_squadMembers, { g_squadActor[0], g_squadActor[1], g_squadActor[2] });
		At<char*>(g_squadCtl[1], kControllerState) = st1;
		At<char*>(g_squadCtl[1], kControllerTarget) = target1;
		At<float>(st1, kStateHitStamp) = stamp1;
		At<float>(st1, kStateStrength) = strength1;
		if (st2) At<float>(st2, kStateStrength) = strength2;
		At<char*>(man1, kActorProcess) = proc1;
		Check("version 40 wrote no squad fault", lines("SQUAD FAULT ") == 0);
	}

	// ---- (13) version 49 (docs/feature-plan.md, F13, "Version 49, to build", steps 3 and 4): the Jackal's reference has an
	// enable parent again. The count keeps every return away (2 actors within fClearRadius) until (13g).
	{
		const std::string listOn = rivalOn + "\r\nbParentedAway = 1", worldOn = listOn + "\r\nbParentWorld = 1";
		const size_t putByte = 4 + 1 + rival::kNameLen + 4 + rival::kBandLen + 1 + 1 + 1 + 4 + 4 + 8 + 8 + 4 + 12 + 1 + 4;
		auto putState = [&]() {
			save();
			return g_rvRecords.size() == 1 ? int(g_rvRecords[0].data[putByte]) : -1;
		};
		auto isOff = [&]() { return (At<UInt32>(man1, kFormFlags) & kFormFlagDisabled) != 0; };
		// a new record: no rival, he fights the player 800 units away, then he is 2500 units behind the player's back
		auto away = [&]() {
			g_rvRecords.clear();
			load();
			At<UInt32>(man1, kFormFlags) = flags1;
			At<UInt32>(man1, kActorLifeState) = life1;
			put(man1, 800.f, 0.f, 0.f);
			update();
			put(man1, 2500.f, 0.f, 0.f);
			tick();
		};
		g_rvParentOf = man1;
		g_rvSpawned = 0;
		g_rvSpawnFail = false;
		g_rvCountAnswer = 2;
		g_f10Strength = 600.f;
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		const int disables = sent("0011AA02: Disable"), failed = lines("rival FAILED"), calls = g_rvListCalls;
		const char* byList = "rival: Cur's original 0011AA02 has the enable parent 16020914; it is put away by the engine's list";
		const char* isAway = "rival: Cur's original 0011AA02 is put away by the engine's list (2500 units from the player; the bit "
			"read 1 tick(s) after the call; at ";
		const char* again = "rival: Cur's original 0011AA02 is put away again by the engine's list (2500 units from the player; the "
			"bit read 1 tick(s) after the call)";
		ini(listOn);
		Check("(13) the settings line: the keys and the engine's list as read", lines("settings: rival (version 49): bParentedAway 1 "
			"(the engine's disable list, 0x005AA500, is as read; the original of a man with an enable parent is put away and held "
			"away), bParentWorld 0 (") == 1);
		g_rvProbe = true;
		away();
		g_rvProbe = false;
		Check("(13a) bParentedAway 1: he gets away and goes on the engine's list in the same second, without a fade; no Disable; "
			"the squad lock is free at the call", lines(byList) == 1 && g_rvListCalls == calls + 1 && g_rvListRef == man1 &&
			g_rvListFade == 0 && sent("0011AA02: Disable") == disables && !isOff() && g_rvLockWaits == 0);
		tick();
		Check("(13a) a tick later his bit is read: put away and held", isOff() && lines(isAway) == 1 && lines("rival FAILED") == failed);

		// (13b) the record, a load that leaves him switched off, a load that switches him on, in view and out of view
		Check("(13b) the record holds put 4", putState() == 4);
		load();
		tick();
		Check("(13b) after the load: counted as held away; still switched off, one line; no call", lines("1 originals stay in the "
			"world or are held away") == 1 && lines("rival: Cur's original 0011AA02 is still switched off after the load") == 1 &&
			g_rvListCalls == calls + 1);
		tick();
		Check("(13b) the line comes once", lines("is still switched off after the load") == 1);
		save();
		At<UInt32>(man1, kFormFlags) = flags1;
		put(man1, 0.f, 800.f, 0.f);
		load();
		tick();
		tick();
		Check("(13b) a load that switched him on, in view and near: one line, he is not put away", lines("rival: Cur's original "
			"0011AA02 is switched on again (found so after the load), 800 units from the player") == 1 &&
			g_rvListCalls == calls + 1 && !isOff());
		const int cand13 = lines("rival: candidate 0011AA02 (");
		update();
		Check("(13b) until then he keeps away, as an original that stays: no candidate", lines("rival: candidate 0011AA02 (") == cand13 &&
			RatioAt(0, At<char*>(g_squadCtl[1], kControllerState)));
		put(man1, 2500.f, 0.f, 0.f);
		tick();
		tick();
		Check("(13b) out of view he is put away again", g_rvListCalls == calls + 2 && isOff() && lines(again) == 1 && putState() == 4);

		// (13c) switched on again and again: the sixth put-away within 600 s is not made (one was before the load that
		// starts the count anew: this game's first is (13b)'s)
		for (int k = 0; k < 4; k++) {
			At<UInt32>(man1, kFormFlags) = flags1;
			tick();
			tick();
		}
		const bool five = g_rvListCalls == calls + 6 && isOff() && lines(again) == 5 && lines("is switched on again (his parent or "
			"another part of the game), 2500 units") == 4;
		At<UInt32>(man1, kFormFlags) = flags1;
		tick();
		tick();
		Check("(13c) five put-aways within 600 s, then the hold is given up: one line, put 3, he stays", five &&
			g_rvListCalls == calls + 6 && !isOff() && putState() == 3 && lines("rival: Cur's original 0011AA02 was put away 5 times "
				"within 600 s and is switched on again; it stays in the world from now on") == 1);

		// (13d) a held man found switched on and dead: the record ends with the message
		away();
		tick();
		Check("(13d) a new record: put away by the list again", isOff() && lines(isAway) == 2);
		At<UInt32>(man1, kFormFlags) = flags1;
		At<UInt32>(man1, kActorLifeState) = 1;
		hud = g_hudCalls;
		tick();
		Check("(13d) found dead, the record ends with the message", lines("rival: Cur's original 0011AA02, which stayed in the world, "
			"was found dead before his return (life state 1); the record ends") == 2 && g_hudCalls == hud + 1 && putState() == -1);

		// (13e) the bit is not set: today's FAILED line, and he stays
		g_rvListRefuse = true;
		away();
		for (int k = 0; k < 4; k++) tick();
		g_rvListRefuse = false;
		Check("(13e) the bit not set 3 ticks after the call: FAILED, put 3", lines("rival FAILED: Cur's original 0011AA02 could not be "
			"put away (its disabled bit is not set 3 ticks after the engine's list)") == 1 && lines("rival FAILED") == failed + 1 &&
			putState() == 3);

		// (13f) bParentWorld: the player in the parent of the worldspace he got away in
		auto walkUp = [&]() {
			At<char*>(g_player, kRefParentCell) = g_cellUp;
			walk();
		};
		ini(listOn);
		away();
		tick();
		g_rvCountAnswer = 0;
		const int returns = lines("rival: Cur returns ("), waitsWorld = lines(") and waits for the worldspace");
		walkUp();
		tick();
		tick();
		Check("(13f) bParentWorld 0: he waits for the worldspace", lines("rival: Cur returns (") == returns &&
			lines(") and waits for the worldspace") == waitsWorld + 1);
		ini(worldOn);
		walkUp();
		tick();
		tick();
		Check("(13f) bParentWorld 1: the parents are read, and he returns in the parent", lines("rival: Cur's worldspace 00F0000A has "
			"the parents, the nearest first: 00F0000B") == 1 && lines("rival: Cur returns (") == returns + 1 &&
			lines("rival: Cur got away in the worldspace 00F0000A and returns in its parent 00F0000B") == 1);
		const int off13 = lines("rival: Cur's party is called off");
		for (int k = 0; k < 4; k++) tick();
		Check("(13f) his party is not called off there (fLostTime 2)", lines("rival: Cur's party is called off") == off13);
		const int calls13 = g_rvListCalls;
		At<UInt32>(man1, kFormFlags) = flags1;
		tick();
		tick();
		Check("(13f) while his party is out the original is still held away", g_rvListCalls == calls13 + 1 && isOff());

		// (13g) other bytes at the function: not called; he stays, as in version 48
		g_rvCountAnswer = 2;
		At<UInt8>(kDisableListAdd) = 0xE9;
		ini(listOn);
		const int calls14 = g_rvListCalls;
		away();
		tick();
		Check("(13g) the function not as read: not called, he stays", lines("is NOT as read; it does nothing)") >= 1 &&
			g_rvListCalls == calls14 && !isOff() && putState() == 3);
		At<UInt8>(kDisableListAdd) = kDisableListAddBytes[0];

		// (13h) bParented 0 with bParentedAway 1: a note
		ini(listOn + "\r\nbParented = 0");
		Check("(13h) bParented 0: the note", lines("note: [Rival] bParentedAway is set, but bParented is not; it does nothing") >= 1);

		// (13i) the call faults three times: OFF for the session, he stays
		ini(listOn);
		g_rvListFault = true;
		away();
		for (int k = 0; k < 4; k++) tick();
		g_rvListFault = false;
		Check("(13i) three faults: the key is off for the session, and he stays", lines("RIVAL LIST FAULT ") == 3 &&
			lines("[Rival] bParentedAway is OFF after three faults") == 1 && !isOff() && putState() == 3 &&
			lines("0011AA02 has an enable parent and bParentedAway does not work now; it stays in the world") == 1);
		Check("version 49 wrote no squad fault; no Disable for him", lines("SQUAD FAULT ") == 0 && lines("rival save: FAULT") == 0 &&
			lines("rival load: FAULT") == 0 && sent("0011AA02: Disable") == disables);
		At<UInt32>(man1, kActorLifeState) = life1;
		At<char*>(g_squadCtl[1], kControllerTarget) = target1;
		g_rvParentOf = nullptr;
		g_rvCountAnswer = 0;
	}

	// ---- the scene back
	At<UInt32>(man1, kFormRefId) = id1;
	At<UInt32>(man1, kFormFlags) = flags1;
	At<char*>(man1, kRefParentCell) = cell1;
	At<char*>(g_squadCtl[1], kControllerTarget) = target1;
	At<char*>(g_player, kRefParentCell) = playerCell;
	memcpy(&At<float>(g_player, kRefPos), playerPos, sizeof(playerPos));
	At<UInt32>(g_im, kImMode) = imMode;
	At<UInt32>(g_ctrl, kCtrlState) = ctrlState;
	At<UInt8>(g_player, kPcControls) = controls;
	At<UInt8>(g_process, kProcSitSleep) = sit;
}

// ---- version 42: [Tactics] (docs/feature-plan.md, F13, "Version 42, to build", steps 5 to 8), in the F10 scene: member 0
// (the Ranger) with a knife, 3000 units north of the player, who has a rifle out and looks at him. fMeleeLookAway 0.3 s.
static void TestTacticsStub(const std::string& f10Values) {
	const std::string squadPath = g_dir + "NVCombat_squad.csv", logPath = g_dir + "NVCombat.log";
	const char* none = nullptr;
	char* man = g_squadActor[0];
	char* man1 = g_squadActor[1];
	char* ctl = g_squadCtl[0];
	auto lines = [&](const char* what) { return Count(ReadAll(logPath), what); };
	auto put = [](char* ref, float x, float y, float z) {
		float* p = &At<float>(ref, kRefPos);
		p[0] = x; p[1] = y; p[2] = z;
	};
	auto row = [&](const char* ref) {
		std::vector<std::string> found, all = Split(ReadAll(squadPath), '\n');
		for (std::string& line : all) {
			if (!line.empty() && line.back() == '\r') line.pop_back();
			std::vector<std::string> c = Split(line, ',');
			if (c.size() == 73 && c[8] == ref) found = c;
		}
		if (found.empty()) found.assign(73, "?");
		return found;
	};
	float look = 0.f;                                          // a camera frame writes the look heading again
	auto update = [&]() {
		Sleep(130);
		At<float>(kLookHeading) = look;
		g_siteGroupUpdate(g_group, nullptr);
	};
	const char* squad = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05";
	const std::string f10on = f10Values + "\r\nbOn = 1\r\nbLog = 1";
	auto ini = [&](const std::string& f10, const char* tactics) {
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, squad, none, f10.c_str(), none, none, tactics);
		Frames(45);
	};
	const char* hold = "bMeleeHold = 1\r\nfMeleeLookAway = 0.3\r\nbLog = 1";
	const char* both = "bMeleeHold = 1\r\nfMeleeLookAway = 0.3\r\nbRange = 1\r\nbLog = 1";

	// what the scene changes, given back at the end
	struct Kept { char* at; char bytes[4]; };
	std::vector<Kept> kept;
	auto set = [&](char* base, UInt32 offset, const void* value, size_t size) {
		Kept k;
		k.at = base + offset;
		memcpy(k.bytes, k.at, 4);
		kept.push_back(k);
		memcpy(k.at, value, size);
	};
	auto setPtr = [&](char* base, UInt32 offset, const void* value) { set(base, offset, &value, 4); };
	auto setByte = [&](char* base, UInt32 offset, UInt8 value) { set(base, offset, &value, 1); };
	char manPos[12], man1Pos[12], playerPos[12];
	memcpy(manPos, &At<float>(man, kRefPos), 12);
	memcpy(man1Pos, &At<float>(man1, kRefPos), 12);
	memcpy(playerPos, &At<float>(g_player, kRefPos), 12);
	const float lookWas = At<float>(kLookHeading);
	char* knives[3] = { g_tacKnife, g_tacPistol, g_tacRifle };
	const UInt32 forms[3] = { 0x00004334, 0x0000434F, 0x00121148 };
	const UInt8 types[3] = { 1, 3, 5 };
	const float maxima[3] = { 128.f, 768.f, 3548.f };
	for (int i = 0; i < 3; i++) {
		At<UInt8>(knives[i], kFormType) = kFormTypeWeapon;
		At<UInt32>(knives[i], kFormRefId) = forms[i];
		At<UInt8>(knives[i], kWeapType) = types[i];
		At<float>(knives[i], kWeapMaxRange) = maxima[i];
	}
	for (int i = 0; i < 2; i++) {
		At<char*>(g_tacInfo[i], 8) = g_tacKnife;
		At<char*>(g_tacProc[i], kProcWeaponInfo) = g_tacInfo[i];
		At<short>(g_tacProc[i], kProcAnimAction) = i == 0 ? 3 : -1;
		memcpy(g_tacState[i], At<char*>(ctl, kControllerState), sizeof(g_tacState[i]));
		At<float>(g_tacState[i], kStateHitStamp) = -FLT_MAX;
		At<UInt8>(g_tacState[i], kStateOut) = 0;
	}
	setPtr(man, 0, reinterpret_cast<void*>(kVtblCharacter));
	setPtr(man, kActorProcess, g_tacProc[0]);
	setPtr(man, kRefParentCell, g_cellExt);
	setByte(man, kActorTeammate, 0);
	setPtr(man1, 0, reinterpret_cast<void*>(kVtblCharacter));
	setPtr(man1, kRefParentCell, g_cellExt);
	setPtr(man1, kActorProcess, nullptr);
	setPtr(g_player, kFormRefId, reinterpret_cast<void*>(kPlayerRefId));
	setPtr(g_player, kRefParentCell, g_cellExt);
	setPtr(g_process, kProcWeaponInfo, g_f10Info);              // a rifle of type 5
	setByte(g_process, kProcWeaponOut, 1);
	setPtr(ctl, kControllerTarget, g_player);
	setPtr(ctl, kControllerState, g_tacState[0]);
	setPtr(ctl, kControllerPlan, nullptr);
	setPtr(g_f10Enemy, kRefParentCell, g_cellExt);
	setByte(g_f10EnemyProc, kProcWeaponOut, 1);
	put(g_player, 0.f, 0.f, 0.f);
	put(man, 0.f, 3000.f, 0.f);
	put(man1, 9000.f, 0.f, 0.f);
	int fight = 0;
	auto newFight = [&]() {
		fight = 1 - fight;
		At<float>(g_tacState[fight], kStateHitStamp) = -FLT_MAX;
		At<char*>(ctl, kControllerState) = g_tacState[fight];
	};
	auto mh = [&]() { std::vector<std::string> r = row("FF000A01"); return r[61] + " " + r[62]; };
	const std::string kHeldPointed = "1 8";
	// version 46: the log's last line with this text, from the text on
	auto lastLine = [&](const char* what) {
		const std::string log = ReadAll(logPath);
		const size_t at = log.rfind(what);
		return at == std::string::npos ? std::string() : log.substr(at, log.find('\n', at) - at);
	};
	auto numberAfter = [](const std::string& line, const char* what) {
		const size_t at = line.rfind(what);
		return at == std::string::npos ? -999.0 : atof(line.c_str() + at + strlen(what));
	};

	// ---- both keys at 0
	ini(f10on, nullptr);
	update();
	std::vector<std::string> r = row("FF000A01");
	Check("[Tactics] off: the four calls stay the game's; the settings line says so", SiteTarget(kMeleeCostSite[0]) ==
		kActionBaseCost && SiteTarget(kMeleeCostSite[1]) == kActionBaseCost && SiteTarget(kRangeSite[0]) == kWeaponRange &&
		SiteTarget(kRangeSite[1]) == kWeaponRange &&
		lines("settings: tactics (version 50): bMeleeHold 0 (fMeleeRush 1200 units, a hold from 1800; fMeleeView 50 degrees, "
			"fMeleeLookAway 2.0 s, fMeleeHoldTime 40 s times 0.5 + J, fMeleeJoin 3000, fMeleeFireCover 2000, fMeleeCoverMax "
			"1500), bRange 0 (fRangeClose 2.00, fRangeFire 4.00 times the weapon's range), bLog 0; the calls: the melee attack's "
			"cost not patched (its key is 0), the hand to hand attack's cost not patched (its key is 0), the range at firing not "
			"patched (its key is 0), the range at closing in not patched (its key is 0)") >= 1 && lines("tactics melee: ") == 0);
	Check("squad log 42: with both keys at 0 the target, the distance, the weapon and the action are written; mh, mhw, rcap 0; version 43's two -1; "
		"version 45's 0, 0 and -1; version 44's -1, 0, -1 and -1, and its settings line: the engine's functions are not looked at",
		r[56] == "00000014" && r[57] == "3000.0" && r[58] == "1" && r[59] == "128" && r[60] == "3" && r[61] == "0" &&
		r[62] == "0" && r[63] == "0" && r[64] == "-1.00" && r[65] == "-1.00" &&
		r[66] == "-1" && r[67] == "0" && r[68] == "-1.0" && r[69] == "-1" &&
		r[70] == "0" && r[71] == "0" && r[72] == "-1.0" &&
		lines("settings: tactics, the ground (version 44): bGround 0 (fGroundMax 1500, iGroundSources 7, iGroundRays 24, fGroundHead "
			"75), bPatterns 0 (fHopRest 4.0 s, fHopMax 900, fHopGain 250, fSideGain 15 degrees, fWaitNear 2500, iDebugPattern -1); "
			"the engine's functions: the view test not looked at (bGround is 0), ") >= 1);

	// ---- the hold, and the blow's two calls
	ini(f10on, hold);
	Check("bMeleeHold: the two melee cost calls are patched at the read of the settings, the range's are not",
		SiteTarget(kMeleeCostSite[0]) != kActionBaseCost && SiteTarget(kMeleeCostSite[1]) != kActionBaseCost &&
		SiteTarget(kRangeSite[0]) == kWeaponRange && lines("the melee attack's cost installed, the hand to hand attack's cost "
			"installed, the range at firing not patched (its key is 0)") == 1);
	newFight();
	const bool noRecord = MeleeCostAt(0, ctl) == 1.5f;          // no verdict in this fight yet
	update();
	Check("hold: a knife man 3000 units from the player's rifle that points at him is held; one line; the row's mh 1, mhw 8",
		mh() == kHeldPointed && lines("tactics melee: FF000A01 (ncr_ranger) at frame ") == 1 &&
		lines(": none -> held: the gun points at him; his target 00000014, 3000 units; held 0.0 s of 60.0") == 1);
	const int baseCalls = g_baseCostCalls;
	const bool refused = MeleeCostAt(0, ctl) == FLT_MAX && MeleeCostAt(1, ctl) == FLT_MAX;
	put(man, 0.f, 1200.f, 0.f);
	const bool nearBlow = MeleeCostAt(0, ctl) == 1.5f && MeleeCostAt(1, ctl) == 1.5f;
	put(man, 0.f, 3000.f, 0.f);
	At<char*>(ctl, kControllerState) = g_tacState[1 - fight];
	const bool otherFight = MeleeCostAt(0, ctl) == 1.5f;
	At<char*>(ctl, kControllerState) = g_tacState[fight];
	Check("the blow: FLT_MAX at both calls for a held man beyond fMeleeRush; the engine's cost before his first verdict, at "
		"1200 units, in another fight, and for a man of mode none; the engine's cost ran each time", noRecord && refused &&
		nearBlow && otherFight && MeleeCostAt(0, g_squadCtl[2]) == 1.5f && g_baseCostCalls == baseCalls + 6);
	{
		static char bad[0x100];
		At<UInt32>(bad, kControllerActor) = 0x10;               // no memory there
		At<char*>(bad, kControllerState) = g_tacState[fight];
		At<char*>(bad, kControllerTarget) = g_player;
		const int faults = lines("SQUAD FAULT ");
		Check("the blow: a fault gives the engine's value and is written down", MeleeCostAt(0, bad) == 1.5f &&
			lines("SQUAD FAULT ") == faults + 1 && lines(" in the melee hold's cost: exception 0xC0000005") == 1);
	}

	// ---- where a held man hides (type 10 at FindCombatLocation's call)
	char place[kPlaceSize];
	auto hide = [&](int branch) {
		g_fleeBranchStub = branch;
		NewPlace(place);
		return FleeAt(kSiteFleePlaceFind, g_tacState[fight], g_path26, place, 10);
	};
	auto stands = [&]() {
		const float* at = &At<float>(man, kRefPos);
		return At<float>(place, 0) == at[0] && At<float>(place, 4) == at[1] && !At<char*>(place, kPlaceRef) &&
			!(At<UInt32>(place, kPlaceFlags) & kPlaceFlagEmpty);
	};
	put(man, 1500.f, 2000.f, 0.f);                              // the stub's cover at (1700, 300) is 1712 units away
	look = atan2f(1500.f, 2000.f);
	setPtr(man, kActorStartSpace, g_world26);                   // a home that passes the home check
	const float homeX = 1500.f, homeY = 4000.f;
	set(man, kActorStartPos, &homeX, 4);
	set(man, kActorStartPos + 4, &homeY, 4);
	update();
	const bool stillHeld = mh() == kHeldPointed;
	bool farCover = hide(3) && stands();
	bool nothing = hide(0) && stands();
	bool ally = hide(1) && stands();
	bool door = hide(2) && stands();
	put(man, 1500.f, 1500.f, 0.f);                              // 1217 units away
	bool cover = hide(3) && At<float>(place, 0) == 1700.f && At<float>(place, 4) == 300.f;
	Check("the hide place: the engine's cover 1217 units away is taken; cover 1712 away, nothing, an ally and a destination "
		"give where he stands, home or not", stillHeld && farCover && nothing && ally && door && cover);
	Check("NVCombat.log: the hide place's lines", lines("tactics hide place: FF000A01 at frame ") >= 2 &&
		lines("he gets where he stands (the cover is 1712 units from him, fMeleeCoverMax 1500)") == 1 &&
		lines("he gets the engine's cover, 1217 units from him") == 1);
	g_fleeBranchStub = 1;
	NewPlace(place);
	FleeAt(kSiteFleePlaceFind, g_tacState[fight], g_path26, place, 12);
	const bool type12 = At<char*>(place, kPlaceRef) == g_ally26;
	put(man, 0.f, 3000.f, 0.f);
	look = 3.14159265f;                                        // the player looks south: after 0.3 s he is free
	update();
	const std::string waits = mh();
	Sleep(200);
	update();
	Check("the gun turns away: he waits, and is free after fMeleeLookAway", waits == "1 9" && mh() == "2 10" &&
		lines(": held -> free: the gun does not point at him, he moves on; ") == 1 && MeleeCostAt(0, ctl) == 1.5f);
	NewPlace(place);
	FleeAt(kSiteFleePlaceFind, g_tacState[fight], g_path26, place, 10);
	Check("the hide place: type 12 for a held man and type 10 for a free man keep the engine's ally", type12 &&
		At<char*>(place, kPlaceRef) == g_ally26);
	look = 0.f;

	// ---- who is not of the rule
	auto notHeld = [&](const char* what) {
		newFight();
		update();
		const bool ok = mh() == "0 0" && MeleeCostAt(0, ctl) == 1.5f;
		Check(what, ok);
	};
	At<UInt8>(g_process, kProcWeaponOut) = 0;
	notHeld("not held: the target's gun is holstered");
	At<UInt8>(g_process, kProcWeaponOut) = 1;
	At<char*>(g_process, kProcWeaponInfo) = g_tacInfo[1];
	notHeld("not held: the target has a knife");
	At<char*>(g_process, kProcWeaponInfo) = g_f10Info;
	At<char*>(g_tacInfo[0], 8) = g_tacPistol;
	notHeld("not held: he has a gun himself");
	At<char*>(g_tacInfo[0], 8) = g_tacKnife;
	At<UInt32>(man, 0) = kVtblCreature;
	const UInt32 creatureWas = At<UInt32>(kVtblCreature + kVirtCombatController);
	At<UInt32>(kVtblCreature + kVirtCombatController) = At<UInt32>(kVtblCharacter + kVirtCombatController);
	notHeld("not held: a creature");
	At<UInt32>(kVtblCreature + kVirtCombatController) = creatureWas;
	At<UInt32>(man, 0) = kVtblCharacter;
	At<UInt32>(g_tacProc[0], kProcLevel) = 1;
	notHeld("not held: not in high process");
	At<UInt32>(g_tacProc[0], kProcLevel) = 0;
	At<UInt8>(man, kActorTeammate) = 1;
	notHeld("not held: the player's teammate");
	At<UInt8>(man, kActorTeammate) = 0;
	char* baseWas = At<char*>(man, kRefBaseForm);
	At<char*>(man, kRefBaseForm) = g_f10Base[2];
	notHeld("not held: a base of a kind with mode none (the table's type 6)");
	At<char*>(man, kRefBaseForm) = baseWas;
	At<char*>(g_player, kRefParentCell) = g_cellIn;
	notHeld("not held: the target in another space");
	At<char*>(g_player, kRefParentCell) = g_cellExt;

	// ---- an NPC target (member 1 with a rifle, 3000 units from him): his own controller's target decides
	At<char*>(g_tacInfo[1], 8) = g_tacRifle;
	At<char*>(man1, kActorProcess) = g_tacProc[1];
	At<UInt8>(g_tacProc[1], kProcWeaponOut) = 1;
	char* target1 = At<char*>(g_squadCtl[1], kControllerTarget);
	put(man1, 3000.f, 3000.f, 0.f);
	At<char*>(ctl, kControllerTarget) = man1;
	At<char*>(g_squadCtl[1], kControllerTarget) = man;
	newFight(); update();
	const std::string aims = mh();
	At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
	newFight(); update();
	Check("an NPC target: one who targets him holds him, one who targets another man does not", aims == kHeldPointed &&
		mh() == "2 10");
	At<char*>(ctl, kControllerTarget) = g_player;

	// ---- the fire cover: member 1 with his rifle, 1500 units from the player
	put(man1, 1500.f, 0.f, 0.f);
	newFight(); update();
	const std::string covered = mh();
	put(man1, 9000.f, 0.f, 0.f);
	newFight(); update();
	Check("fire cover: a gun man of his group within fMeleeFireCover of the target frees him; beyond it he is held",
		covered == "2 6" && mh() == kHeldPointed &&
		lines("none -> free: fire cover: a gun man of his group stands near the target; ") == 1);

	// ---- a and b; a new fight starts the held seconds again
	put(man, 0.f, 1200.f, 0.f);
	update();
	const std::string near1 = mh();
	put(man, 0.f, 3000.f, 0.f);
	update();
	const std::string rushOn = mh();
	newFight();
	At<float>(g_tacState[fight], kStateHitStamp) = At<float>(kGameClock) - 2.f;
	update();
	const std::string hurt = mh();
	Check("rules a and b: 1200 units from the target he rushes and rushes on; hit 2 s ago he rushes; the lines give the reason",
		near1 == "3 2" && rushOn == "3 5" && hurt == "3 3" && lines(": held -> rush: he rushes: the target is near; ") == 1 &&
		lines(" -> rush: he rushes: a hit damaged him; ") == 1);
	ini(f10on, "bMeleeHold = 1\r\nfMeleeHoldTime = 0.2\r\nbLog = 1");   // J 1: 0.3 s
	newFight();
	update(); update();
	const std::string first = mh();
	Sleep(200);
	update();
	const std::string over = mh();
	update();
	const std::string stays = mh();
	newFight(); update();
	Check("patience: held, then free for the fight; a new combat state starts the held seconds at 0", first == kHeldPointed &&
		over == "2 1" && stays == "2 1" && mh() == kHeldPointed);
	ini((f10on + "\r\nfFresh = 0.2").c_str(), hold);
	newFight(); update();
	const bool freshBlow = MeleeCostAt(0, ctl) == FLT_MAX;
	Sleep(260);
	Check("the blow: a record older than fFresh is taken as no hold", freshBlow && MeleeCostAt(0, ctl) == 1.5f);

	// ---- c: member 1 with a knife, 1000 units from the player
	ini(f10on, hold);
	newFight(); update();
	const std::string alone = mh();
	At<char*>(g_tacInfo[1], 8) = g_tacKnife;
	At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
	put(man1, 1000.f, 0.f, 0.f);
	update(); update();
	Check("rule c: another knife man of his group near the same target: he joins the rush", alone == kHeldPointed &&
		mh() == "3 4" && lines(": held -> rush: he rushes: he joins another melee man of his group who is near the target; ") == 1);
	put(man1, 9000.f, 0.f, 0.f);
	At<char*>(g_squadCtl[1], kControllerTarget) = target1;

	// ---- the range
	g_rangeGame[0] = 256.f; g_rangeGame[1] = 30720.f; g_rangeGame[2] = 3072000.f;
	At<char*>(g_tacInfo[0], 8) = g_tacPistol;
	const int rangeCalls = g_rangeCalls;
	ini(f10on, both);
	Check("bRange: the range's two calls are patched at the read of the settings, each after its bytes are checked",
		SiteTarget(kRangeSite[0]) != kWeaponRange && SiteTarget(kRangeSite[1]) != kWeaponRange &&
		lines("site 0x009D0CA2 (the weapon's range in the ranged attack): owned by the game (0x009A9180); patched") == 1 &&
		lines("site 0x009D3C88 (the weapon's range in the approach): owned by the game (0x009A9180); patched") == 1 &&
		lines("the range at firing installed, the range at closing in installed") == 1);
	newFight();
	const bool before = RangeIs(0, ctl, g_tacPistol, 256.f, 30720.f, 3072000.f);   // no verdict in this fight yet
	update();
	const bool pistol = RangeIs(0, ctl, g_tacPistol, 256.f, 1536.f, 3072.f) && RangeIs(1, ctl, g_tacPistol, 256.f, 1536.f, 3072.f);
	g_rangeGame[1] = g_rangeGame[2] = 1000.f;
	const bool reach = RangeIs(1, ctl, g_tacPistol, 256.f, 1000.f, 1000.f);
	g_rangeGame[1] = 30720.f; g_rangeGame[2] = 3072000.f;
	const bool melee = RangeIs(0, ctl, g_tacKnife, 256.f, 30720.f, 3072000.f);
	At<UInt8>(g_tacPistol, kWeapType) = 10;
	const bool thrown = RangeIs(0, ctl, g_tacPistol, 256.f, 30720.f, 3072000.f);
	At<UInt8>(g_tacPistol, kWeapType) = 3;
	const bool noWeapon = RangeIs(0, ctl, nullptr, 256.f, 30720.f, 3072000.f);
	const bool robot = RangeIs(0, g_squadCtl[2], g_tacPistol, 256.f, 30720.f, 3072000.f);
	update();
	r = row("FF000A01");
	g_rangeGame[1] = 141920.f; g_rangeGame[2] = 14192000.f;
	const bool rifle = RangeIs(0, ctl, g_tacRifle, 256.f, 7096.f, 14192.f) && RangeIs(1, ctl, g_tacRifle, 256.f, 7096.f, 14192.f);
	Check("range: a 9 mm pistol gets 256, 1536 and 3072 at both calls, a service rifle 7096 and 14192; a projectile's reach of "
		"1000 stays; the row's rcap", pistol && rifle && reach && r[58] == "3" && r[59] == "768" && r[63] == "1000");
	Check("range: before his first verdict, a knife, a thrown weapon, no weapon and a robot leave the engine's values; the "
		"engine's function ran each time", before && melee && thrown && noWeapon && robot && g_rangeCalls == rangeCalls + 10);
	Check("NVCombat.log: the range's lines, once per weapon form and call",
		lines("tactics range: weapon 0000434F (type 3, record maximum 768) at the firing call, first for FF000A01 at frame ") == 1 &&
		lines("tactics range: weapon 0000434F (type 3, record maximum 768) at the closing in call, ") == 1 &&
		lines("tactics range: ") == 4 && lines("the engine's minimum 256, maximum 30720, absolute maximum 3072000; given 256, "
			"1536, 3072") == 2);
	At<char*>(g_tacInfo[0], 8) = g_tacKnife;

	// ---- version 43 (F13, "Version 43, to build", steps 5 to 7). A look: one call of the sight formula for a pair, through
	// the game's call; true when the formula gets the game's arguments and the caller the formula's value.
	char* frame = g_sightStack + 0x100;
	auto looks = [&](char* looker, char* target, unsigned los) {
		*reinterpret_cast<char**>(frame - kSightFrameLookerBelow) = looker;
		At<char*>(frame, kSightFrameTarget) = target;
		At<UInt32>(frame, kSightFrameReturn) = 0x008A0A3B;
		float got[3] = {}, want[3] = {};
		sight::Args a = model::SightPair(3000.f, 80);
		a.los = a.seen = los;
		a.soundOut = &got[0]; a.sightOut = &got[1]; a.perceptionOut = &got[2];
		const int v = CallSightSite(&a, frame);
		const bool same = memcmp(&g_sightGot, &a, sizeof(a)) == 0;
		a.soundOut = &want[0]; a.sightOut = &want[1]; a.perceptionOut = &want[2];
		return same && v == model::SightV(a, g_sightGs);
	};
	auto num = [](const std::string& text) { return atof(text.c_str()); };
	const char* closed = "bMeleeHold = 1\r\nfMeleeLookAway = 0.3\r\nbHoldSight = 1\r\nfHoldSightTime = 0.5\r\n"
		"bHoldThrown = 1\r\nbLog = 1";
	// both keys at 0: version 42. First the 8 s of rule c's stamp above run out, or he would join that rush
	Sleep(8200);
	ini(f10on, hold);
	newFight(); update();
	const bool quiet = looks(man, g_player, 0);
	Sleep(600);
	looks(man, g_player, 0);
	update();
	r = row("FF000A01");
	Check("bHoldSight 0: nothing is noted, and a man out of sight with the gun's direction on him is held", quiet &&
		mh() == kHeldPointed && r[64] == "-1.00" && r[65] == "-1.00");
	const bool gameCalls = SiteTarget(kThrownCostSite[0]) == kActionBaseCost && SiteTarget(kThrownCostSite[1]) ==
		kActionBaseCost && SiteTarget(kThrownCostSite[2]) == kActionBaseCost;
	At<UInt8>(g_tacKnife, kWeapType) = 10;
	newFight(); update();
	Check("bHoldThrown 0: a man with dynamite in hand is not of the rule; the grenade costs' calls stay the game's", gameCalls &&
		mh() == "0 0" && lines("settings: tactics, the hold closed (version 43): bHoldSight 0 (fHoldSightTime 3.0 s), "
			"bHoldThrown 0; the calls: the grenade attack's cost not patched (its key is 0), the grenade attack that flushes a "
			"target's cost not patched (its key is 0), the move with a grenade attack's cost not patched (its key is 0)") >= 1);

	// the sight rows
	ini(f10on, closed);
	Check("both keys at 1: the three grenade cost calls are patched, each after its bytes are checked", SiteTarget(
		kThrownCostSite[0]) != kActionBaseCost && SiteTarget(kThrownCostSite[1]) != kActionBaseCost &&
		SiteTarget(kThrownCostSite[2]) != kActionBaseCost && lines("bHoldSight 1 (fHoldSightTime 0.5 s), bHoldThrown 1; the "
			"calls: the grenade attack's cost installed, the grenade attack that flushes a target's cost installed, the move "
			"with a grenade attack's cost installed") == 1);
	newFight(); update();
	Check("a man with dynamite in hand against the drawn gun on him is held", mh() == kHeldPointed);
	At<UInt8>(g_tacKnife, kWeapType) = 13;
	newFight(); update();
	const std::string throwing = mh();
	At<UInt8>(g_tacKnife, kWeapType) = 11;
	newFight(); update();
	const std::string mine = mh();
	At<UInt8>(g_tacKnife, kWeapType) = 12;
	newFight(); update();
	Check("a thrown weapon (13) holds him, a mine (11, 12) in hand does not", throwing == kHeldPointed && mine == "0 0" &&
		mh() == "0 0");
	At<UInt8>(g_tacKnife, kWeapType) = 1;
	newFight(); update();
	r = row("FF000A01");
	const bool noRow = mh() == kHeldPointed && r[64] == "-1.00" && r[65] == "-1.00";
	const bool answer = looks(man, g_player, 1);
	Sleep(200);
	const bool answer0 = looks(man, g_player, 0);
	update();
	r = row("FF000A01");
	Check("sight rows: none yet, the direction alone holds him; one with a line of sight sets both times, one without it the "
		"row's; the formula's arguments and answer stay with [Sight] off", noRow && answer && answer0 && mh() == kHeldPointed &&
		num(r[64]) >= 0.1 && num(r[64]) < 0.32 && num(r[65]) >= num(r[64]) + 0.19 && num(r[65]) < 0.7);
	newFight(); update();
	r = row("FF000A01");
	const bool again = r[64] == "-1.00" && r[65] == "-1.00";
	looks(g_player, man, 1);
	update();
	r = row("FF000A01");
	const bool backSet = num(r[64]) >= 0.1 && num(r[64]) < 0.32 && r[64] == r[65];
	looks(g_player, man, 0);
	update();
	r = row("FF000A01");
	Check("sight rows: a new fight starts them again; the target's rows of him count the same", again && backSet &&
		num(r[64]) < num(r[65]));
	newFight(); update();
	looks(man, man1, 1);
	looks(man1, man, 1);
	looks(g_npc2, g_player, 1);
	looks(g_player, g_npc2, 1);
	update();
	r = row("FF000A01");
	Check("sight rows: another pair, or a man without a record, changes nothing", r[64] == "-1.00" && r[65] == "-1.00");
	newFight(); update();
	looks(man, g_player, 1);
	Sleep(600);
	looks(man, g_player, 0);
	const int unseenLines = lines(": held -> free: the target cannot see him, he moves on; ");
	update();
	const std::string unseen = mh();
	const bool freeBlow = MeleeCostAt(0, ctl) == 1.5f && ThrownCostAt(0, ctl) == 1.5f;
	looks(g_player, man, 1);
	update();
	Check("out of sight for fHoldSightTime with the direction on him: free at that verdict; a row with a line of sight holds "
		"him again; the line names the reason and the last line of sight", unseen == "2 11" && freeBlow && mh() == kHeldPointed &&
		unseenLines == 0 && lines(": held -> free: the target cannot see him, he moves on; ") == 1 &&
		lines("; the last line of sight 0.") >= 1 && lines("; no line of sight noted") >= 1);

	// the grenade attacks' cost: he has his knife in hand
	newFight();
	auto all3 = [&](float want) { return ThrownCostAt(0, ctl) == want && ThrownCostAt(1, ctl) == want && ThrownCostAt(2, ctl) == want; };
	const int calls3 = g_baseCostCalls;
	const bool noRecord3 = all3(1.5f);
	update();
	const bool refused3 = all3(FLT_MAX);
	put(man, 0.f, 1200.f, 0.f);
	const bool near3 = all3(1.5f);
	put(man, 0.f, 3000.f, 0.f);
	At<char*>(ctl, kControllerState) = g_tacState[1 - fight];
	const bool other3 = all3(1.5f);
	At<char*>(ctl, kControllerState) = g_tacState[fight];
	Check("the grenade attacks: FLT_MAX at the three calls for a held man beyond fMeleeRush; the engine's cost before his "
		"first verdict, at 1200 units, in another fight, and for a man of mode none; the engine's cost ran each time",
		noRecord3 && refused3 && near3 && other3 && ThrownCostAt(2, g_squadCtl[2]) == 1.5f && g_baseCostCalls == calls3 + 13);
	{
		static char bad3[0x100];
		At<UInt32>(bad3, kControllerActor) = 0x10;              // no memory there
		At<char*>(bad3, kControllerState) = g_tacState[fight];
		At<char*>(bad3, kControllerTarget) = g_player;
		const int faults = lines("SQUAD FAULT ");
		Check("the grenade attacks: a fault gives the engine's value and is written down", ThrownCostAt(2, bad3) == 1.5f &&
			lines("SQUAD FAULT ") == faults + 1 && lines(" in the melee hold's grenade cost: exception 0xC0000005") == 1);
	}
	ini((f10on + "\r\nfFresh = 0.2").c_str(), closed);
	newFight(); update();
	const bool fresh3 = all3(FLT_MAX);
	Sleep(260);
	Check("the grenade attacks: a record older than fFresh is taken as no hold", fresh3 && all3(1.5f));
	ini(f10on, hold);
	newFight(); update();
	Check("bHoldThrown back at 0: a held man with a knife has the engine's grenade costs, and his blow is refused", mh() ==
		kHeldPointed && all3(1.5f) && MeleeCostAt(0, ctl) == FLT_MAX);

	// a thrower near the target takes his comrade with him, as in rule c
	ini(f10on, closed);
	newFight(); update();
	const std::string alone3 = mh();
	At<UInt8>(g_tacKnife, kWeapType) = 10;
	At<char*>(g_tacInfo[1], 8) = g_tacKnife;
	At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
	put(man1, 1000.f, 0.f, 0.f);
	update(); update();
	Check("a thrower counts for the group's rush", alone3 == kHeldPointed && mh() == "3 4");
	put(man1, 9000.f, 0.f, 0.f);
	At<char*>(g_squadCtl[1], kControllerTarget) = target1;
	At<UInt8>(g_tacKnife, kWeapType) = 1;
	ini(f10on, "bHoldSight = 1\r\nbHoldThrown = 1");
	newFight(); update();
	Check("the two keys without bMeleeHold do nothing; a note says so", mh() == "0 0" && all3(1.5f) &&
		lines("note: [Tactics] bHoldSight or bHoldThrown is set, but bMeleeHold is not; ") == 1);
	At<char*>(g_tacInfo[0], 8) = g_tacPistol;

	ini(f10on, hold);
	update();
	const bool key0 = RangeIs(0, ctl, g_tacPistol, 256.f, 141920.f, 14192000.f);
	At<char*>(g_tacInfo[0], 8) = g_tacKnife;
	ini(f10on, none);
	newFight(); update();
	const bool holdOff = MeleeCostAt(0, ctl) == 1.5f && mh() == "0 0";
	ini(f10Values + "\r\nbLog = 1", both);
	newFight(); update();
	Check("the keys back at 0, and [F10] bOn 0: the calls pass through; a note names [F10] bOn", key0 && holdOff &&
		MeleeCostAt(0, ctl) == 1.5f && mh() == "0 0" && lines("note: [Tactics] is set, but [F10] bOn is not; ") == 1);
	Message(2);          // kMessage_ExitToMainMenu
	Check("NVCombat.log: the exit line counts blows, hide places, ranges and grenade attacks", lines("tactics: 4 blows refused, 5 hide places "
		"given, 4 ranges cut, 6 grenade attacks refused; ") == 1);

	// ---- version 44 (F13, "Version 44, to build", steps 4 to 7): the ground and the patterns. The player stands at the origin
	// and looks north, the man 3000 units north of him; the view test hides what lies north of g_hideLine
	{
		Check("bGround 0: none of the ground's three functions was called", g_viewCalls + g_heightCalls + g_coverCalls == 0);
		const std::string f44 = f10on + "\r\nfInterval = 0.1";
		const std::string base = "bMeleeHold = 1\r\nfMeleeLookAway = 0.3\r\nbLog = 1\r\nbGround = 1\r\n";
		auto ground = [&](const std::string& more) { ini(f44, (base + more).c_str()); };
		auto cols = [&]() { std::vector<std::string> c = row("FF000A01"); return c[66] + " " + c[67] + " " + c[68] + " " + c[69]; };
		auto isAt = [&](float px, float py) {
			return fabs(At<float>(place, 0) - px) < 0.5f && fabs(At<float>(place, 4) - py) < 0.5f && !At<char*>(place, kPlaceRef);
		};
		auto home44 = [&]() {
			put(g_player, 0.f, 0.f, 0.f);
			put(man, 0.f, 3000.f, 0.f);
			put(man1, 9000.f, 0.f, 0.f);
			look = 0.f;
			At<char*>(ctl, kControllerPlan) = nullptr;
		};
		At<char*>(g_plan44, kPlanGoal) = At<char*>(kGoalTable + 4 * kGoalHide);
		At<char*>(ctl, kControllerTarget) = g_player;
		At<char*>(g_tacInfo[0], 8) = g_tacKnife;
		home44();
		Sleep(8200);                                           // rule c's stamp of the thrower above runs out

		// the nearest hidden point of the ring; it stays the same point; a seen place ends
		ground("");
		Check("bGround: the settings line names the three functions as read", lines("the ground (version 44): bGround 1 (") == 1 &&
			lines("the engine's functions: the view test as read, the terrain's height as read, the cover search as read; a ring "
				"point's height: the terrain function") == 1);
		newFight(); update();
		g_hideLine = 3600.f;
		int views = g_viewCalls;
		const bool first = hide(0) && isAt(0.f, 3750.f) && At<float>(place, 8) == 10.f && At<char*>(place, kPlaceSpace) == g_world26 &&
			g_viewCalls == views + 9;
		update();
		const std::string given = cols();
		const bool stays44 = hide(3) && isAt(0.f, 3750.f) && g_viewCalls == views + 9;
		Check("the ground: the nearest hidden ring point, nine view tests, the terrain's height; the next ask gives the same point "
			"without a test, whatever the engine answers; the row's four columns", first && stays44 && given == "0 3 750.1 1" &&
			g_viewBad == 0);
		Check("NVCombat.log: the search's line", lines("tactics ground: FF000A01 at frame ") == 1 && lines(": a search for a first place: "
			"tried 0 of his unseen places, 0 of his comrades', 9 ring points; 9 view tests: he gets a ring point, 750 units from him, "
			"3750 from his target") == 1 && lines("; he gets a ring point, 750 units from him") >= 1);
		Sleep(1000);
		update();
		g_hideLine = 3900.f;
		views = g_viewCalls;
		const bool ends = hide(0) && stands() && g_viewCalls == views + 1;
		update();
		const std::string ended = cols();
		Sleep(2000);
		update();
		const bool next = hide(0) && isAt(0.f, 4350.f);
		Check("the ground: a second later one view test; the place his target sees ends, and the next search after 3 s finds another",
			ends && ended == "0 0 -1.0 0" && next && lines(": a ring point: seen by his target, it ends; ") == 1);

		// a plan that does not hide him: failed after 3 s, not offered again, and three failures give him up
		Sleep(3100);
		update();
		const bool fail1 = lines(": a ring point: failed, his plan does not hide him; ") == 1;
		const bool other = hide(0) && !isAt(0.f, 4350.f) && At<float>(place, 4) > 3900.f;
		Sleep(3100);
		update();
		const bool third = hide(0) && !stands();
		Sleep(3100);
		update();
		const int searches = lines(": a search for ");
		const bool gaveUp = hide(0) && stands();
		newFight(); update();
		const bool anew = hide(0) && isAt(0.f, 4350.f);
		Check("the ground: a place his plan does not take in 3 s fails and is not offered again; three failures: where he stands, no "
			"search, until the next fight", fail1 && other && third && gaveUp && lines("; given up: three places failed, version 43's "
			"rules for the rest of this fight") == 1 && searches + 1 == lines(": a search for ") && anew);

		// taken, arrived, held out of sight, seen at the place
		ground("bHoldSight = 1\r\nfHoldSightTime = 0.5\r\n");
		At<char*>(ctl, kControllerPlan) = g_plan44;
		newFight(); update();
		looks(man, g_player, 1);                               // version 48: seen in this hold
		update();
		hide(0);
		Sleep(500);
		update();
		const bool taken = lines(": a ring point: taken, his plan hides him; ") == 1;
		put(man, 0.f, 4300.f, 0.f);
		update();
		const bool arrived = lines(": a ring point: arrived; ") == 1;
		Sleep(1100);
		looks(man, g_player, 0);
		update();
		const std::string hidden = mh();
		looks(man, g_player, 1);
		update();
		const bool seen = lines(": a ring point: seen by his target, it ends; ") == 2;
		Sleep(600);
		looks(man, g_player, 0);
		update();
		Check("the ground: taken when the plan hides him, arrived; there the target's lack of sight does not free him (reason 14, he was "
			"seen in this hold); a line of sight ends the place, and without one reason 11 frees him", taken && arrived && hidden ==
			"1 14" && seen && mh() == "2 11");
		// version 48: held by the direction alone, he gets a place; a row without a line of sight frees him, place or not
		put(man, 0.f, 3000.f, 0.f);
		Sleep(600);                                            // no row in the window
		newFight(); update();
		const std::string byLook = mh();
		const bool gets48 = hide(0) && !stands();
		looks(man, g_player, 0);
		update();
		Check("the ground: a man held by the direction alone and never seen has a place and is free at his next verdict, reason 11; his "
			"place ends with the hold", byLook == kHeldPointed && gets48 && mh() == "2 11" && cols().substr(0, 4) == "0 0 ");

		// the unseen places, his own and a comrade's
		home44();
		ground("");
		At<char*>(ctl, kControllerPlan) = g_plan44;
		newFight(); update();
		put(man, 200.f, 3500.f, 5.f);
		looks(man, g_player, 1);
		put(man, 0.f, 3400.f, 5.f);
		looks(man, g_player, 0);
		put(man, 0.f, 3000.f, 0.f);
		g_hideLine = 3300.f;
		views = g_viewCalls;
		const bool own44 = hide(0) && isAt(0.f, 3400.f) && At<float>(place, 8) == 5.f && g_viewCalls == views + 1;
		update();
		Check("the unseen places: where he stood without a line of sight goes before the ring; a row with one notes nothing", own44 &&
			row("FF000A01")[67] == "1" && lines("tried 1 of his unseen places, 0 of his comrades', 0 ring points; 1 view tests: he gets his "
			"unseen place, 400 units from him, 3400 from his target") == 1);
		At<char*>(g_tacInfo[1], 8) = g_tacKnife;
		At<char*>(man1, kActorProcess) = g_tacProc[1];
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		put(man1, 400.f, 3500.f, 0.f);
		newFight(); update();
		looks(g_player, man1, 0);
		const bool mate = hide(0) && isAt(400.f, 3500.f);
		update();
		const bool mateRow = row("FF000A01")[67] == "2";
		put(man1, 9000.f, 0.f, 0.f);
		ground("iGroundSources = 6\r\n");
		newFight(); update();
		put(man, 0.f, 3400.f, 5.f);
		looks(man, g_player, 0);
		put(man, 0.f, 3000.f, 0.f);
		g_hideLine = 3300.f;
		const bool bit1 = hide(0) && isAt(0.f, 3375.f);
		Check("the unseen places: a comrade's with the same target; with bit 1 off none is noted", mate && mateRow && bit1);

		// the ring only outdoors and only over cells whose land is loaded
		ground("iGroundSources = 4\r\n");                       // the comrade's unseen place would be found first
		auto noRing = [&]() {
			newFight(); update();
			const int heights = g_heightCalls, tests = g_viewCalls;
			return hide(0) && stands() && g_heightCalls == heights && g_viewCalls == tests;
		};
		At<char*>(man, kRefParentCell) = g_cellIn;
		At<char*>(g_player, kRefParentCell) = g_cellIn;
		const bool indoors = noRing();
		At<char*>(man, kRefParentCell) = g_cellExt;
		At<char*>(g_player, kRefParentCell) = g_cellExt;
		At<UInt8>(g_cellExt, kCellState) = 1;
		const bool unloaded = noRing();
		At<UInt8>(g_cellExt, kCellState) = 6;
		At<char*>(g_cellExt, kCellLand) = nullptr;
		const bool noLand = noRing();
		At<char*>(g_cellExt, kCellLand) = g_land44;
		At<char*>(g_land44, kLandData) = nullptr;
		const bool noData = noRing();
		At<char*>(g_land44, kLandData) = g_land44;
		const UInt32 cellFlags = At<UInt32>(g_cellExt, kFormFlags);
		At<UInt32>(g_cellExt, kFormFlags) = cellFlags | kCellNoLand;
		const bool flagged = noRing();
		At<UInt32>(g_cellExt, kFormFlags) = cellFlags;
		At<int>(g_tes, kTesGridX) = 9;
		const bool outside = noRing();
		At<int>(g_tes, kTesGridX) = 0;
		g_groundZ = 500.f;
		newFight(); update();
		views = g_viewCalls;
		const bool climb = hide(0) && stands() && g_viewCalls == views;
		g_groundZ = 10.f;
		Check("the ring: not indoors; the height is not asked for a cell that is not loaded, has no land, no land data or the flag "
			"0x400, or lies outside the grid; a point 500 above him is left out", indoors && unloaded && noLand && noData && flagged &&
			outside && climb);

		// the engine's cover alone
		ground("iGroundSources = 2\r\n");
		newFight(); update();
		int covers = g_coverCalls;
		const bool alone44 = hide(1) && isAt(500.f, 2800.f) && g_coverCalls == covers + 1;
		update();
		const bool coverRow = row("FF000A01")[67] == "4";
		g_cover44[1] = 1000.f;
		newFight(); update();
		const bool farCover44 = hide(1) && stands();
		g_cover44[1] = 2800.f;
		g_cover44Found = false;
		newFight(); update();
		const bool noCover = hide(1) && stands();
		g_cover44Found = true;
		put(man, 1500.f, 1900.f, 0.f);
		look = atan2f(1500.f, 1900.f);
		newFight(); update();
		covers = g_coverCalls;
		const bool engines = hide(3) && isAt(1700.f, 300.f) && g_coverCalls == covers;
		home44();
		Check("bit 2 alone: with the engine's ally the cover search is asked alone and its cover within fGroundMax taken; 2,062 units "
			"away, or none, where he stands; the engine's own cover (1,612 away) stays out, 1,500 is the limit", alone44 && coverRow &&
			farCover44 && noCover && !engines && g_coverCalls == covers);

		// the budgets: 4 an ask by the key, 200 a second for all
		ground("iGroundRays = 4\r\niGroundSources = 5\r\n");
		g_hideLine = 1e9f;
		newFight(); update();
		views = g_viewCalls;
		const bool four = hide(0) && stands() && g_viewCalls == views + 4 && lines("; 4 view tests (the budget is used up): nothing hidden "
			"within fGroundMax 1500, he stays where he stands") == 1;
		ground("iGroundSources = 5\r\n");
		newFight(); update();
		views = g_viewCalls;
		const bool all24r = hide(0) && stands() && g_viewCalls == views + 24;
		for (int i = 0; i < 2; i++) {
			memcpy(g_state44[i], At<char*>(g_squadCtl[1], kControllerState), sizeof(g_state44[i]));
			At<float>(g_state44[i], kStateHitStamp) = -FLT_MAX;
			At<UInt8>(g_state44[i], kStateOut) = 0;
		}
		setPtr(g_squadCtl[1], kControllerState, g_state44[0]);
		put(man1, 300.f, 3000.f, 0.f);
		int worst = 0, most = 0, stamp44[64] = {}, count44[64] = {}, asks = 0;
		for (int k = 0; k < 16; k++) {               // two men with a new fight each time, about 0.12 s apart
			newFight();
			At<char*>(g_squadCtl[1], kControllerState) = g_state44[k & 1];
			Sleep(110);
			At<float>(kLookHeading) = look;
			g_siteGroupUpdate(g_group, nullptr);
			char other44[kPlaceSize];
			views = g_viewCalls;
			hide(0);
			NewPlace(other44);
			FleeAt(kSiteFleePlaceFind, g_state44[k & 1], g_path26, other44, 10);
			stamp44[asks] = int(GetTickCount());
			count44[asks++] = g_viewCalls - views;
		}
		for (int a = 0; a < asks; a++) {              // no window of 0.9 s holds more than two seconds' budgets; some ask was cut
			int sum = 0;
			for (int b = a; b < asks && stamp44[b] - stamp44[a] < 900; b++) sum += count44[b];
			worst = sum > worst ? sum : worst;
			most = count44[a] > most ? count44[a] : most;
		}
		int least = 1000;
		for (int a = 0; a < asks; a++) least = count44[a] < least ? count44[a] : least;
		Check("the budgets: 4 tests with iGroundRays 4, 24 as built; two men who search at each verdict are cut at 200 a second", four &&
			all24r && most == 48 && least < 48 && worst <= 400);
		put(man1, 9000.f, 0.f, 0.f);

		// the patterns: one per gang; Wait's ambush and its go
		ground("bPatterns = 1\r\niDebugPattern = 3\r\n");
		g_hideLine = 0.f;
		put(man, 0.f, 2400.f, 0.f);
		put(man1, 300.f, 2400.f, 0.f);
		look = 3.14159265f;                                    // the gun points away
		Sleep(1000);
		At<char*>(g_squadCtl[1], kControllerState) = g_state44[0];   // a new fight: his last search found nothing
		newFight(); update();
		const std::string waits44 = mh();
		std::vector<std::string> r1 = row("FF000A02");
		const bool both44 = row("FF000A01")[66] == "3" && r1[66] == "3" && r1[61] == "1" && r1[62] == "12";
		const int drawn = lines("tactics pattern: group ");
		At<float>(g_state44[0], kStateHitStamp) = At<float>(kGameClock) - 1.f;
		update();                                              // member 1 was hit: he rushes and the gang goes
		update();
		const std::string goes = mh();
		Check("Wait: one draw for the two men of the gang; both held in the band without the gun on them; one is hit, the other rushes "
			"with reason 13 at his next verdict, and the gang runs from then on", waits44 == "1 12" && both44 && drawn == 1 &&
			goes == "3 13" && row("FF000A01")[66] == "0" && lines(": Wait (iDebugPattern; the draw ") == 1 &&
			lines(" goes in together at frame ") == 1);
		put(man1, 9000.f, 0.f, 0.f);
		At<char*>(g_squadCtl[1], kControllerTarget) = target1;

		// Creep: a hop after the rest; Round likewise; without bPatterns none
		auto hopFrom = [&](const std::string& keys, float from, float toX, float toY) {
			home44();
			put(man, 0.f, from, 0.f);
			g_hideLine = 0.f;
			ground("iGroundSources = 5\r\nfHopRest = 1\r\n" + keys);
			At<char*>(ctl, kControllerPlan) = g_plan44;
			Sleep(100);
			newFight(); update();
			hide(0);
			const bool there = isAt(0.f, from + 375.f);
			put(man, 0.f, from + 375.f, 0.f);
			Sleep(500);
			update(); update();
			const bool rests = hide(0) && isAt(0.f, from + 375.f);
			Sleep(2600);
			update();
			hide(0);
			return there && rests && isAt(toX, toY);
		};
		const std::string target2 = "bPatterns = 1\r\niDebugPattern = ";
		const bool noHop = hopFrom("", 3000.f, 0.f, 3375.f);
		Message(6); Message(8);                                // a load: the gangs start anew
		Frames(2);
		const bool creep = hopFrom(target2 + "1\r\n", 3000.f, 0.f, 3375.f - 450.f);
		Check("the hops: none in Run; Creep goes 450 units nearer after its rest, one hop line", noHop && creep &&
			lines(" (Creep): from (0, 3375, 10) to (") == 1 && lines(", 2925, 10), gain 450 units nearer to his target") == 1);
		Message(6); Message(8);
		Frames(2);
		const float side44 = tac::SideOf(0xFF000A01u);
		// the ring's farthest points (810 units) turn a man 15 degrees without taking him over 100 units farther off only up to
		// about 2,710 units from his target: a Round man beyond that hops as Creep since version 48
		const bool tooFar44 = hopFrom(target2 + "2\r\n", 3000.f, 0.f, 2925.f) && lines(": a search for a Round hop: ") == 0 &&
			lines(" (Round, beyond its reach): from (0, 3375, 10) to (") == 1;
		hopFrom(target2 + "2\r\n", 2200.f, 0.f, 0.f);
		Check("the hops: Round goes to his side from 2,575 units; from 3,375 no ring point turns him 15 degrees and he hops as Creep", tooFar44 && At<float>(place, 0) * side44 > 500.f && lines("tactics hop: FF000A01 at frame ") == 3 &&
			lines(" (Round): from (0, 2575, 10) to (") == 1 && lines(" degrees round his target") == 1);

		// version 46: by kind. The table's Ranger (FF000A01) has 5, 25, 35, 35 and the patience factor 1.5, its jackal (FF000A02)
		// has none. Six gangs' draws each: the line's weights, and the pattern the draw gives with them
		auto draws46 = [&](const char* who, const char* from, bool table) {
			bool ok = true;
			for (int k = 0; k < 6; k++) {
				Message(6); Message(8);                        // a load: the gangs start anew
				Frames(2);
				const int before = lines("tactics pattern: group ");
				newFight(); update();
				const std::string line = lastLine("tactics pattern: group ");
				const double J = numberAfter(line, ", J "), Jf = numberAfter(line, " at J ");
				float w[tac::kPatterns], got[tac::kPatterns] = { float(numberAfter(line, "Run ")), float(numberAfter(line, "Creep ")),
					float(numberAfter(line, "Round ")), float(numberAfter(line, "Wait ")) };
				tac::PatternWeights(float(Jf), w);
				if (table) { w[0] = 5.f; w[1] = 25.f; w[2] = 35.f; w[3] = 35.f; }
				for (int i = 0; i < tac::kPatterns; i++) ok = ok && fabs(got[i] - w[i]) < 0.011f;
				const double u = numberAfter(line, "the draw ");   // three decimals
				auto named = [&](double at) {
					return line.find(std::string(": ") + tac::PatternName(tac::PatternDraw(got, at)) + " (drawn; ") != std::string::npos;
				};
				ok = ok && lines("tactics pattern: group ") == before + 1 && line.find(who) != std::string::npos &&
					line.find(from) != std::string::npos && (table ? J : Jf) >= 0.0 && u >= 0.0 && (named(u - 0.0006) || named(u + 0.0006));
			}
			return ok;
		};
		home44();
		g_hideLine = 1e9f;
		ground("bPatterns = 1\r\nbByKind = 1\r\n");
		const bool settings46 = lines("settings: tactics, by kind (version 46): bByKind 1 (the patterns' weights, the roles' chances and "
			"the patience from NVCombat_F10.txt); the table has them for 1 of 6 kinds") == 1;
		const bool ranger46 = draws46(" first man FF000A01 (ncr_ranger) at ", ", from the table, J ", true);
		const std::string held46 = lastLine("tactics melee: FF000A01 (");
		// the jackal, unhurt again: the Ranger holds a gun and is no man of the rule
		At<float>(g_state44[0], kStateHitStamp) = -FLT_MAX;
		At<char*>(g_tacInfo[0], 8) = g_tacPistol;
		At<char*>(g_squadCtl[1], kControllerTarget) = g_player;
		put(man, 0.f, 9000.f, 0.f);
		put(man1, 0.f, 3000.f, 0.f);
		const bool jackal46 = draws46(" first man FF000A02 (jackal) at ", ", from the formula at J ", false);
		const double J1 = numberAfter(lastLine("tactics pattern: group "), " at J ");
		const std::string heldJackal = lastLine("tactics melee: FF000A02 (");
		At<char*>(g_squadCtl[1], kControllerTarget) = target1;
		At<char*>(g_tacInfo[0], 8) = g_tacKnife;
		home44();
		ground("bPatterns = 1\r\n");
		const bool off46 = draws46(" first man FF000A01 (ncr_ranger) at ", ", from the formula at J ", false);
		const double J0 = numberAfter(lastLine("tactics pattern: group "), " at J ");
		const std::string heldOff = lastLine("tactics melee: FF000A01 (");
		Check("by kind: the settings line; the Ranger's gang draws by the table's weights with bByKind 1 and by the formula's with it at 0; "
			"the jackal, whose kind has none, by the formula's with it at 1", settings46 && ranger46 && jackal46 && off46);
		const double with46 = numberAfter(held46, " s of "), without46 = numberAfter(heldOff, " s of "), other46 = numberAfter(heldJackal,
			" s of ");
		Check("by kind: the Ranger's patience is 1.5 times the formula's, the jackal's the formula's", held46.find("-> held: ") !=
			std::string::npos && heldOff.find("-> held: ") != std::string::npos && heldJackal.find("-> held: ") != std::string::npos &&
			fabs(without46 - 40.0 * (0.5 + J0)) < 0.3 && fabs(with46 - 1.5 * without46) < 0.11 && fabs(other46 - 40.0 * (0.5 + J1)) < 0.3);

		// version 48 (F13, "Version 48, to build", steps 3 to 6): the slot's handler. The stub makes the Hide as the engine does
		auto load48 = [&]() { Message(6); Message(8); Frames(2); };     // a load: the gangs start anew
		auto keys48 = [&](int pattern, const char* more) {
			home44();
			g_hideLine = 0.f;
			load48();
			ground("bPatterns = 1\r\niGroundSources = 5\r\niDebugPattern = " + std::to_string(pattern) + "\r\n" + more);
		};
		auto slot = []() { return At<UInt32>(kSlotHideExecute); };
		setPtr(ctl, kControllerProcedure2, nullptr);
		auto hide48 = [&](int value) {                          // through the slot, as the step runner calls it: the time and the byte
			const int calls = g_hideCalls48;
			reinterpret_cast<HideSlot_t>(slot())(g_action48, nullptr, ctl, value);
			char text[32];
			_snprintf_s(text, sizeof(text), _TRUNCATE, "%g %d", At<float>(g_hide48, kHideTime), At<UInt8>(g_hide48, kHideGivesUp));
			return g_hideCalls48 == calls + 1 && At<char*>(ctl, kControllerProcedure2) == g_hide48 ? std::string(text) : "not called once";
		};
		const std::string kRest48 = "4 1", kGame48 = "60 0";
		const bool never48 = slot() == kHideExecute && lines("the slot of the Hide action's execute function not written (its key is 0), "
			"the function not looked at") >= 1;
		home44();
		ground("bHops = 1\r\n");
		const bool alone48 = slot() == kHideExecute && lines("note: [Tactics] bHops needs bPatterns, bGround and bMeleeHold; without them "
			"it is off") == 1;
		At<UInt32>(kSlotHideExecute) = 0x0097CDB0;              // another function of the game's
		keys48(1, "bHops = 1\r\n");
		const bool foreign48 = slot() == 0x0097CDB0 && lines("the slot of the Hide action's execute function NOT written (left alone), the "
			"function as read") == 1;
		At<UInt32>(kSlotHideExecute) = kHideExecute;
		keys48(1, "bHops = 1\r\n");
		Check("bHops: with the key at 0 the slot is not written; with bPatterns 0 it is off and a note says so; a slot that holds "
			"another address is not written; else it is, and the settings line says installed and as read", never48 && alone48 &&
			foreign48 && slot() != kHideExecute && lines("settings: tactics, the hops (version 48): bHops 1 (the Hide of a man who hops "
			"lasts fHopRest 4.0 s and gives its place up; a Round man hops as Creep beyond 2710 units); the slot of the Hide action's "
			"execute function installed, the function as read") == 1);
		newFight();
		const std::string before48 = hide48(60);                // no verdict in this fight yet
		update();
		const std::string creep48 = hide48(60), ambush48 = hide48(15);
		g_hideVtbl48 = 0x01091BB4;
		const std::string vtbl48 = hide48(60);
		g_hideVtbl48 = kVtblProcHide;
		g_hideState48 = 1;
		const std::string state48 = hide48(60);
		g_hideState48 = 0;
		Check("bHops: a held Creep man's new Hide has fHopRest and the byte 1, whatever the engine's time; before his first verdict the "
			"engine's 60 and 0; a procedure with another vtable or in another state is not written", mh() == kHeldPointed && before48 ==
			kGame48 && creep48 == kRest48 && ambush48 == kRest48 && vtbl48 == kGame48 && state48 == kGame48 &&
			lines("tactics rest: FF000A01 at frame ") == 2 && lines(" (Creep), 3000 units from his target: his Hide lasts 4.0 s (the "
			"engine's 60) and gives its place up at the end") == 1);
		look = 3.14159265f;
		newFight(); update();
		const std::string free48 = mh() + " " + hide48(60);
		look = 0.f;
		auto as48 = [&](int pattern, float y) {
			keys48(pattern, "bHops = 1\r\n");
			put(man, 0.f, y, 0.f);
			newFight(); update();
			return mh().substr(0, 1) + " " + row("FF000A01")[66] + " " + hide48(60);
		};
		const std::string round48 = as48(2, 2600.f), far48 = as48(2, 3000.f), wait48 = as48(3, 2600.f), band48 = as48(3, 2400.f),
			run48 = as48(0, 3000.f);
		Check("bHops: so have a held Round man's, within the reach and beyond it, and a Wait man's at 2,600 units; a Wait man's at 2,400, a "
			"Run man's and a free man's keep the engine's", round48 == "1 2 4 1" && far48 == "1 2 4 1" && wait48 == "1 3 4 1" && band48 ==
			"1 3 60 0" && run48 == "1 0 60 0" && free48 == "2 10 60 0");
		keys48(1, "bHops = 0\r\n");
		newFight(); update();
		const std::string off48 = mh() + " " + hide48(60);
		// the rest is over 2.5 s after the arrival, 3 s after the search
		keys48(1, "bHops = 1\r\n");
		At<char*>(ctl, kControllerPlan) = g_plan44;
		newFight(); update();
		hide(0);
		const bool first48 = isAt(0.f, 3375.f);
		put(man, 0.f, 3375.f, 0.f);
		update();
		Sleep(1500);
		update();
		const bool rests48 = hide(0) && isAt(0.f, 3375.f);
		Sleep(1300);
		update();
		const bool hop48 = hide(0) && isAt(0.f, 2925.f);
		Check("bHops 0 again: the handler leaves the Hide alone; with 1 the ask 3 s after the arrival gives the hop, though fHopRest is 4",
			off48 == kHeldPointed + " 60 0" && first48 && rests48 && hop48);
		// version 50 (F13, "Version 50, to build", steps 1 and 2): the hold by sight. The player looks the other way the whole time
		{
			auto keys50 = [&](const std::string& more) {
				home44();
				g_hideLine = 0.f;
				load48();
				ground("iGroundSources = 4\r\nfHoldSightTime = 0.5\r\n" + more);
				look = 3.14159265f;
			};
			auto seen50 = [&]() {                               // the first verdict has no sight row, the second has one
				newFight(); update();
				const bool free = mh() == "2 10";
				looks(man, g_player, 1);
				update();
				return free ? mh() : "not free without a line of sight";
			};
			const std::string creep50 = "bPatterns = 1\r\niDebugPattern = 1\r\n";
			const int notes50 = lines("note: [Tactics] bHoldSeen needs ");
			keys50("bHoldSeen = 1\r\n");
			const std::string alone50 = seen50();
			const bool note50 = notes50 == 0 && lines("note: [Tactics] bHoldSeen needs bPatterns, bGround and bMeleeHold; ") == 1;
			keys50(creep50);
			const std::string off50 = seen50();
			keys50("bPatterns = 1\r\niDebugPattern = 0\r\nbHoldSeen = 1\r\n");
			const std::string run50 = seen50();
			Check("bHoldSeen: a man the gun does not point at stays free with the key at 0, in a Run gang, and without bPatterns, where a "
				"note says so", alone50 == "2 10" && note50 && off50 == "2 10" && run50 == "2 10");
			keys50(creep50 + "bHoldSeen = 1\r\nbHops = 1\r\n");
			const std::string on50 = seen50();
			const bool blow50 = MeleeCostAt(0, ctl) == FLT_MAX, rest50 = hide48(60) == kRest48, place50 = hide(0) && isAt(0.f, 3375.f);
			Sleep(600);
			update();
			const std::string hidden50 = mh();
			looks(g_player, man, 1);
			update();
			Check("bHoldSeen: a Creep man in the target's sight is held with reason 15 without bHoldSight; no blow, his Hide has fHopRest, "
				"he gets hidden ground; out of sight there reason 14, seen again 15; the line and the settings line", on50 == "1 15" && blow50 &&
				rest50 && place50 && hidden50 == "1 14" && mh() == "1 15" && lines(": free -> held: his gang keeps to hidden ground: the "
				"target has a line on him; his target 00000014, 3000 units; ") == 1 && lines("settings: tactics, the hold by sight (version "
				"50): bHoldSeen 1 (") == 3 && lines("fHoldSightTime 0.5 s), fFlankFar 3500 units") >= 4);
			keys50(creep50 + "bHoldSeen = 1\r\n");
			g_hideLine = 1e9f;
			const std::string bare50 = seen50();
			const bool stands50 = hide(0) && stands();
			looks(man, g_player, 1);
			update();
			Check("bHoldSeen: a search that finds nothing frees him at the next verdict, though he is seen", bare50 == "1 15" && stands50 &&
				mh() == "2 10" && MeleeCostAt(0, ctl) == 1.5f);
			keys48(1, "bHops = 1\r\n");                       // back to the scene of the check before
		}
		// the guard
		{
			At<char*>(ctl, kControllerPlan) = nullptr;
			put(man, 0.f, 3000.f, 0.f);
			newFight(); update();
			const std::string on48 = hide48(60);
			static char bad48[0x100];
			At<UInt32>(bad48, kControllerActor) = 0x10;           // no memory there
			At<char*>(bad48, kControllerState) = g_tacState[fight];
			At<char*>(bad48, kControllerTarget) = g_player;
			const int calls = g_hideCalls48;
			for (int k = 0; k < 3; k++) reinterpret_cast<HideSlot_t>(slot())(g_action48, nullptr, bad48, 60);
			Check("the guard: the engine's function is called also when the handler's own code faults; the third fault turns bHops off", on48 ==
				kRest48 && g_hideCalls48 == calls + 3 && lines("HOP FAULT ") == 3 && lines(" in the Hide's rest: exception 0xC0000005") ==
				3 && lines("[Tactics] bHops is OFF after three faults") == 1 && hide48(60) == kGame48 && mh() == kHeldPointed &&
				g_hideBad48 == 0);
		}

		// the guard: three faults end the rule
		home44();
		ground("");
		At<char*>(ctl, kControllerPlan) = nullptr;
		g_groundFault = true;
		bool faulted = true;
		for (int k = 0; k < 3; k++) {
			newFight(); update();
			faulted = faulted && hide(0) && stands();
		}
		g_groundFault = false;
		const int squadFaults = lines("SQUAD FAULT ");
		newFight(); update();
		views = g_viewCalls;
		const bool offNow = hide(0) && stands() && g_viewCalls == views;
		Check("the guard: a fault at the view test gives version 43's answer; the third turns bGround off for the session; [Squad] "
			"goes on", faulted && offNow && lines("GROUND FAULT ") == 3 && lines(" in the view test: exception 0xC0000005") == 3 &&
			lines("[Tactics] bGround is OFF after three faults") == 1 && squadFaults == lines("SQUAD FAULT ") && mh() == kHeldPointed);
		Message(2);
		char exit44[128];                                      // version 46's draws came by chance: counted from their lines
		_snprintf_s(exit44, sizeof(exit44), _TRUNCATE, " men given up; 4 hops; patterns: %d Run, %d Creep, %d Round, %d Wait, 1 goes; 3 "
			"ground faults", lines(": Run (drawn; ") + lines(": Run (iDebugPattern; "), lines(": Creep (drawn; ") + lines(": Creep "
			"(iDebugPattern; "), lines(": Round (drawn; ") + lines(": Round (iDebugPattern; "), lines(": Wait (drawn; ") +
			lines(": Wait (iDebugPattern; "));
		char exit48[64];
		_snprintf_s(exit48, sizeof(exit48), _TRUNCATE, "tactics hops: %d Hides set to fHopRest; 3 hop faults", lines("tactics rest: "));
		Check("NVCombat.log: the hops' exit line", lines("tactics rest: ") == 7 && lines(exit48) == 1);
		Check("NVCombat.log: the ground's exit line", lines("tactics ground: ") > 20 && lines(exit44) == 1 && lines(" (drawn; the draw ") == 18);
	}

	// ---- version 45 (F13, "Version 45, to build", steps 4 to 6): the shooter's place. The player stands at the origin, the man
	// 3000 units north of him with a 9 mm pistol (768, closing 1,536) or a rifle (3,548); no strategy runs
	{
		char* pistol = g_tacPistol;
		const float strength45 = g_f10Strength;
		const std::string f45 = f10on + "\r\nfInterval = 0.1\r\nfFresh = 1";
		const std::string on45 = "bLog = 1\r\nbFlankPlace = 1\r\nbFlankShort = 1\r\nbHighGround = 1\r\nfRoleTime = 5\r\nfFlankFar = 5000\r\n";
		const std::string all45 = on45 + "bDebugRoles = 1\r\n";
		auto keys45 = [&](const std::string& text) { ini(f45, text.c_str()); };
		auto ask45 = [&](int type, int engine) {
			g_find45 = engine;
			NewPlace(place);
			At<float>(place, kPlaceRadius) = 10.f;
			char* st = At<char*>(ctl, kControllerState);
			return reinterpret_cast<CoverSite_t>(SiteTarget(kSiteCoverFind))(st, nullptr, reinterpret_cast<void*>(0x1234),
				st + kStateCoverQuery, g_path45, place, type);
		};
		auto isAt = [&](float px, float py, float pz) {              // the plugin's plain point
			return fabs(At<float>(place, 0) - px) < 0.5f && fabs(At<float>(place, 4) - py) < 0.5f && fabs(At<float>(place, 8) - pz) <
				0.5f && !At<char*>(place, kPlaceRef) && At<char*>(place, kPlaceSpace) == g_world26 && At<float>(place, kPlaceRadius) == 10.f;
		};
		auto engines45 = [&]() { return At<float>(place, 0) == 900.f && At<float>(place, 4) == 800.f && At<char*>(place, kPlaceRef) ==
			g_player; };
		auto cols = [&]() { std::vector<std::string> c = row("FF000A01"); return c[70] + " " + c[71] + " " + c[72]; };
		auto planned = [&]() { return PlannedRole(man, At<char*>(ctl, kControllerState), nullptr); };
		const float side = tac::SideOf(0xFF000A01u), kD = 0.8f * 1536.f;
		auto sideAt = [&](float degrees) {
			const float a = degrees * side * 3.14159265f / 180.f;
			return isAt(kD * sinf(a), kD * cosf(a), 10.f);
		};
		setPtr(ctl, kControllerGroup, g_group);
		setPtr(g_group, kGroupStrategy, nullptr);
		setPtr(g_squadMembers, kMemberRole, nullptr);
		setPtr(g_group, kGroupTargets + kArrayCount, reinterpret_cast<void*>(2));   // the enemy is in the list, the player is left out
		At<char*>(ctl, kControllerTarget) = g_player;
		At<char*>(ctl, kControllerPlan) = nullptr;
		At<char*>(g_plan45, kPlanGoal) = At<char*>(kGoalTable + 4 * kGoalFlank);
		for (char* state : { g_tacState[0], g_tacState[1] }) At<char*>(state, 0x90) = g_plan45;
		At<char*>(g_tacInfo[0], 8) = pistol;
		g_shooter45 = man;
		g_viewBad = g_viewTurned = 0;
		static float limit, sign;
		g_sees45 = [](const float* point) { return point[0] * sign > limit; };
		limit = 0.f; sign = side;
		g_groundZ = 10.f;
		look = 0.f;
		put(man, 0.f, 3000.f, 0.f);
		put(man1, 9000.f, 0.f, 0.f);

		// the keys at 0
		Check("[Tactics] version 45's keys at 0: the two calls stay the game's; the settings line says so", SiteTarget(kSiteCoverFind) ==
			kCoverSearch && SiteTarget(kSiteRole) == kStateItem90 && lines("settings: tactics, the shooter's place (version 45): "
			"bFlankPlace 0, bFlankShort 0 (fShortGun 1024), bHighGround 0 (fLongGun 1500, fHighMin 150, fHighWalk 1500), fRoleTime 25 s, "
			"bDebugRoles 0; the calls: the cover search in FindCombatLocation not patched (its key is 0), the role in the planner's world "
			"state not patched (its key is 0); the world state's setter not looked at (its keys are 0)") >= 1 && lines("tactics role: ") == 0);

		// the role: given at the verdict, read by the planner
		keys45(all45);
		Check("the keys on, without bMeleeHold: the two calls are patched and the setter is as read", SiteTarget(kSiteCoverFind) !=
			kCoverSearch && SiteTarget(kSiteRole) != kStateItem90 && lines("bDebugRoles 1; the calls: the cover search in "
			"FindCombatLocation installed, the role in the planner's world state installed; the world state's setter as read") == 1);
		newFight();
		update();
		const bool givesWay = row("FF000A01")[43] == "1" && planned() == 0;
		g_f10Strength = 100.f;                                       // from here on his verdict is to fight
		newFight();
		const int before45 = planned();
		update();
		const int with45 = planned(), other45 = PlannedRole(man1, g_state44[0], nullptr), strat45 = PlannedRole(man,
			At<char*>(ctl, kControllerState), g_strategy);
		Check("the role: a pistol man of the group gets it at his verdict to fight and the planner reads 1; not before it, not "
			"another man, not one who gives way, and a group with a strategy keeps the engine's value; the row's prole 1", givesWay && before45 == 0 && with45 == 1 && other45 == 0 &&
			strat45 == 7 && cols() == "1 0 -1.0" && lines("tactics role: FF000A01 (ncr_ranger) at frame ") == 1 && lines(": gets the flank "
			"for a short gun: weapon 0000434F (type 3, record maximum 768), 3000 units from his target 00000014; the draw ") == 1 &&
			lines(" (bDebugRoles: every draw passes)") == 1);

		// the place: his side first, the same at the next ask, types 2 and 5 and the engine's own answers left alone
		int views = g_viewCalls;
		const bool first45 = ask45(4, 0) && sideAt(70.f) && g_viewCalls == views + 1;
		const bool same45 = ask45(4, 0) && sideAt(70.f) && g_viewCalls == views + 1;
		const bool types45 = !ask45(2, 0) && engines45() && !ask45(5, 0) && engines45() && ask45(2, 1) && engines45() && g_viewCalls ==
			views + 1;
		update();
		const std::string given45 = cols();
		Check("the flank place: the point 70 degrees to his side, one view test, the same at the next ask without one; types 2 and 5 "
			"are never changed; the row's fpsrc 1 and fpdist", first45 && same45 && types45 && given45.substr(0, 4) == "1 1 " &&
			g_viewBad == 0 && lines("tactics flank place: FF000A01 at frame ") == 1 && lines(" (the flank for a short gun): the engine's "
			"answer none; he gets a side point, turned 70 degrees, 1229 units from his target, ") == 1);
		put(g_player, 0.f, -599.f, 0.f);
		const bool moved599 = ask45(4, 0) && sideAt(70.f) && g_viewCalls == views + 1;
		put(g_player, 0.f, -601.f, 0.f);
		const bool moved601 = ask45(4, 0) && !sideAt(70.f) && g_viewCalls == views + 2;
		put(g_player, 0.f, 0.f, 0.f);
		Check("the flank place: kept while the target is within 600 units of where it stood, then searched anew", moved599 && moved601);
		At<char*>(ctl, kControllerPlan) = g_plan45;
		Sleep(500);
		update();
		const bool taken45 = lines(": the flank for a short gun: the place is taken, his plan is Flank, ") == 1;
		put(man, At<float>(place, 0) + 190.f, At<float>(place, 4), 0.f);
		update();
		Check("the role: the place taken when his plan is Flank; within 200 units of it the role ends and the planner reads 0", taken45 &&
			planned() == 0 && cols() == "0 0 -1.0" && lines(": the flank for a short gun ends after ") == 1 && lines(" s: he is at his "
			"place; turned ") == 1);
		update();
		const bool rests45 = planned() == 0;
		put(man, 0.f, 3000.f, 0.f);                                  // more than 500 units away
		update();
		Check("the role: none right after the last one; again when he has moved 500 units", rests45 && planned() == 1);

		// the other side, no point with a view, an old cover in the path object, an engine's place
		auto fresh45 = [&](float from) {
			At<char*>(ctl, kControllerPlan) = nullptr;
			put(man, 0.f, from, 0.f);
			newFight();
			update();
			return planned() == 1;
		};
		sign = -side;
		views = g_viewCalls;
		const bool otherSide = fresh45(3000.f) && ask45(4, 0) && sideAt(-70.f) && g_viewCalls == views + 4;
		limit = 1e9f;
		views = g_viewCalls;
		const bool none45 = fresh45(3000.f) && !ask45(4, 0) && engines45() && g_viewCalls == views + 6 && planned() == 1;
		limit = 0.f;
		At<char*>(g_path45, kPathCoverEdge) = g_plan45;
		views = g_viewCalls;
		const bool edge45 = !ask45(4, 0) && engines45() && g_viewCalls == views;
		At<char*>(g_path45, kPathCoverEdge) = nullptr;
		const bool own45 = ask45(4, 1) && engines45() && g_viewCalls == views;
		update();
		Check("the flank place: the other side after his own three points; no point with a view leaves the answer 0; none beside an old "
			"cover in the path object; the engine's own cover stays and is his place (fpsrc 3)", otherSide && none45 && edge45 && own45 &&
			cols().substr(0, 4) == "1 3 " && lines("none; he gets nothing; 6 points tested, 6 view tests") == 1 &&
			lines("a cover; he keeps it, ") == 1);
		sign = side;

		// the ends
		auto endsWith = [&](const char* why) {
			const std::string text = std::string(": the flank for a short gun ends after ");
			return planned() == 0 && lines(text.c_str()) > 0 && lines(why) >= 1;
		};
		const bool given1 = fresh45(3000.f);
		At<char*>(g_tacInfo[0], 8) = g_tacRifle;
		update();
		const bool gun45 = given1 && endsWith(" s: he holds another weapon; ");
		At<char*>(g_tacInfo[0], 8) = pistol;
		const bool given2 = fresh45(3000.f);
		put(man, 0.f, 380.f, 0.f);
		At<UInt32>(g_group, kGroupTargets + kArrayCount) = 0;       // his own target counts without the group's list
		update();
		At<UInt32>(g_group, kGroupTargets + kArrayCount) = 2;
		const bool near45 = given2 && endsWith(" s: an enemy is near; ");
		const bool given3 = fresh45(3000.f);
		At<char*>(g_group, kGroupStrategy) = g_strategy;
		update();
		const bool strategy45 = given3 && endsWith(" s: his group runs a strategy of the engine's; ");
		At<char*>(g_group, kGroupStrategy) = nullptr;
		const bool given4 = fresh45(3000.f);
		At<char*>(ctl, kControllerTarget) = nullptr;
		update();
		const bool scope45 = given4 && endsWith(" s: the rule does not take him now ");
		At<char*>(ctl, kControllerTarget) = g_player;
		Check("the role ends with another weapon, an enemy within 384, a strategy of the group's, and without a target", gun45 && near45 &&
			strategy45 && scope45);
		const bool given5 = fresh45(3000.f);
		Sleep(1100);
		Check("the role: a verdict older than fFresh does not hold for the planner", given5 && planned() == 0);

		// no Flank plan: a place without one 3 s later; after the second role of the fight none
		bool first3 = fresh45(3000.f) && ask45(4, 0);
		for (int k = 0; k < 6; k++) { Sleep(400); update(); }
		Sleep(100);
		update();
		first3 = first3 && endsWith(" s: no Flank plan; ") && lines(": the place is without a Flank plan, ") == 1;
		put(man, 0.f, 3600.f, 0.f);
		update();
		bool second3 = planned() == 1;
		for (int k = 0; k < 6; k++) { Sleep(400); update(); }        // no place asked for: 3 s after the role
		update();
		second3 = second3 && lines(" s: no Flank plan; ") == 2;
		put(man, 0.f, 4400.f, 0.f);
		update();
		Check("the role: a place without a Flank plan for 3 s, or no place, ends it; after two in one fight he gets none", first3 &&
			second3 && planned() == 0);

		// fRoleTime 5
		bool time45 = fresh45(3000.f) && ask45(4, 0);
		At<char*>(ctl, kControllerPlan) = g_plan45;
		for (int k = 0; k < 11; k++) { Sleep(350); update(); }
		Check("the role ends after fRoleTime", time45 && lines(" s: fRoleTime is over; ") == 1);

		// the draw against 0.3 + 0.5 J
		keys45(on45);
		bool draws = true;
		int passed45 = 0;
		for (int k = 0; k < 2; k++) {
			fresh45(3000.f);
			const double J = atof(row("FF000A01")[51].c_str()), u = f10::RoleDraw(0xFF000A01u, reinterpret_cast<UInt32>(At<char*>(ctl,
				kControllerState)));
			draws = draws && (planned() == 1) == (u < 0.3 + 0.5 * J);
			passed45 += u < 0.3 + 0.5 * J;
		}
		Check("the draw: his fixed draw of the fight against 0.3 + 0.5 J; one that does not pass gets one line", draws &&
			lines("not drawn in this fight, the flank for a short gun: ") == 2 - passed45 && lines(", from the formula at J ") >= 2);

		// version 50: the draw waits until he is within fFlankFar
		keys45("bLog = 1\r\nbFlankPlace = 1\r\nbFlankShort = 1\r\nbDebugRoles = 1\r\n");
		const int roles50 = lines("tactics role: ");
		const bool far50 = !fresh45(3600.f) && lines("tactics role: ") == roles50;
		put(man, 0.f, 3400.f, 0.f);
		update();
		Check("fFlankFar: 3,600 units from his target a pistol man gets no role and no line; at 3,400, in the same fight, he gets it", far50 &&
			planned() == 1 && lines("tactics role: ") == roles50 + 1);

		// version 46: the table's chances, 0.1 for the flank and 0.9 for high ground, in the formulas' place
		keys45(on45 + "bByKind = 1\r\n");
		bool table46 = true;
		for (int k = 0; k < 4; k++) {
			At<char*>(g_tacInfo[0], 8) = k < 2 ? pistol : g_tacRifle;
			const bool has = fresh45(3000.f);
			const double u = f10::RoleDraw(0xFF000A01u, reinterpret_cast<UInt32>(At<char*>(ctl, kControllerState)));
			const std::string line = lastLine("tactics role: FF000A01 (ncr_ranger) at frame ");
			table46 = table46 && has == (u < (k < 2 ? 0.1 : 0.9)) && line.find(k < 2 ? "the flank for a short gun: " : "high ground for a "
				"rifle: ") != std::string::npos && line.find(k < 2 ? " against 0.10, from the table, J " : " against 0.90, from the table, J ") !=
				std::string::npos;
		}
		At<char*>(g_tacInfo[0], 8) = pistol;
		Check("by kind: the Ranger's draws for the two roles are against the table's 0.1 and 0.9", table46);

		// the engine's flank role, with bFlankPlace alone
		keys45("bLog = 1\r\nbFlankPlace = 1\r\n");
		At<char*>(ctl, kControllerPlan) = nullptr;
		put(man, 0.f, 3000.f, 0.f);
		newFight(); update();
		const bool noRole = !ask45(4, 0) && engines45() && planned() == 0;
		At<char*>(g_group, kGroupStrategy) = g_strategy;
		At<int>(g_squadMembers, kMemberRole) = 1;
		update();
		const bool engine1 = ask45(4, 0) && sideAt(70.f);
		At<int>(g_squadMembers, kMemberRole) = 2;
		update();
		const bool engine2 = !ask45(4, 0) && engines45();
		At<int>(g_squadMembers, kMemberRole) = 1;
		At<char*>(g_tacInfo[0], 8) = g_tacKnife;
		update();
		const bool knife45 = !ask45(4, 0) && engines45();
		At<int>(g_squadMembers, kMemberRole) = 0;
		At<char*>(g_group, kGroupStrategy) = nullptr;
		Check("the engine's flank role gets the side point with bFlankPlace alone; no role, another role and a melee man get the "
			"engine's answer", noRole && engine1 && engine2 && knife45 && lines(" (the engine's flank role): the engine's answer none; he gets "
			"a side point, ") == 1);

		// high ground: the land rises 0.2 a unit to the east (270 at the farthest ring point, 0.9 of fHighWalk)
		keys45(all45);
		At<char*>(g_tacInfo[0], 8) = g_tacRifle;
		const int rifles45 = lines(": gets high ground for a rifle: weapon 00121148 (type 5, record maximum 3548), ");   // version 46's
		g_groundZ = 0.f;
		g_hill45 = 0.2f;
		sign = 1.f;
		views = g_viewCalls;
		const bool rifle45 = fresh45(3000.f) && ask45(4, 0) && isAt(1350.f, 3000.f, 270.f) && g_viewCalls == views + 1;
		update();
		const std::string high45 = cols();
		g_sees45 = [](const float* point) { return point[0] < 1300.f; };
		views = g_viewCalls;
		const bool second45 = fresh45(3000.f) && ask45(4, 0) && fabs(At<float>(place, 8) - 190.9f) < 0.5f && g_viewCalls == views + 2;
		g_sees45 = [](const float* point) { return point[0] * sign > limit; };
		Check("high ground: a rifleman gets the highest ring point with a view of the target; the next highest when it has none; prole 2, "
			"fpsrc 2", rifle45 && second45 && high45 == "2 2 1376.7" && lines(": gets high ground for a rifle: weapon 00121148 (type 5, "
			"record maximum 3548), ") == rifles45 + 2 && lines("none; he gets high ground, 270 units over his target, 3301 from it, 1377 from him; 1 "
			"points tested") == 1);
		g_hill45 = 0.115f;                                           // the point (155 high) lies behind him, seen from the target
		put(g_player, -500.f, 3000.f, 0.f);
		const int turned = g_viewTurned;
		const bool behind45 = fresh45(3000.f) && ask45(4, 0) && isAt(1350.f, 3000.f, 155.25f) && g_viewTurned == turned + 1;
		put(g_player, 0.f, 0.f, 0.f);
		Check("the view test: where the man's own body is in the way it is asked from the target with him as the target actor", behind45 &&
			turned == 0 && g_viewBad == 0);
		g_hill45 = 0.09f;                                            // 122 at the highest
		views = g_viewCalls;
		const bool low45 = fresh45(3000.f) && !ask45(4, 0) && engines45() && g_viewCalls == views && planned() == 0;
		update();
		At<char*>(man, kRefParentCell) = g_cellIn;
		At<char*>(g_player, kRefParentCell) = g_cellIn;
		newFight(); update();
		const bool indoors45 = planned() == 0;
		At<char*>(man, kRefParentCell) = g_cellExt;
		At<char*>(g_player, kRefParentCell) = g_cellExt;
		Check("high ground: nothing 150 units over the target leaves the answer 0 and ends the role; no such role indoors", low45 &&
			indoors45 && cols() == "0 0 -1.0" && lines(": high ground for a rifle ends after ") == 1 && lines(" s: no high ground with a "
			"view") == 1);
		Check("version 50: the search's line has each of the 24 points under the first test it did not pass", lines("none; he gets nothing; 0 "
			"points tested, 0 view tests; high ground, of 24 points: 24 too low over his target, 0 too low over him, 0 nearer to the target "
			"than 1500, 0 beyond his closing distance 7096, 0 without a view; 0 without a height, 0 near a failed place, 0 not tested") ==
			1 && lines(" beyond his closing distance 7096, 1 without a view; 0 without a height, 0 near a failed place, ") == 1);
		g_hill45 = 0.f;
		g_groundZ = 10.f;
		At<char*>(g_tacInfo[0], 8) = pistol;

		// a fault leaves the engine's answer; the third ends the rule
		const int squadFaults = lines("SQUAD FAULT "), groundFaults = lines("GROUND FAULT ");
		bool faulted45 = true;
		g_groundFault = true;
		for (int k = 0; k < 3; k++) faulted45 = fresh45(3000.f) && !ask45(4, 0) && engines45() && faulted45;
		g_groundFault = false;
		views = g_viewCalls;
		const bool off45 = !ask45(4, 0) && engines45() && g_viewCalls == views && planned() == 0;
		newFight(); update();
		Check("the guard: a fault leaves the engine's answer; the third turns the three keys off for the session; [Squad] and the "
			"ground count none", faulted45 && off45 && planned() == 0 && cols() == "0 0 -1.0" && lines("SHOOTER FAULT ") == 3 &&
			lines("[Tactics] bFlankPlace, bFlankShort and bHighGround are OFF after three faults") == 1 && squadFaults ==
			lines("SQUAD FAULT ") && groundFaults == lines("GROUND FAULT ") && g_viewBad == 0);
		Message(2);
		Check("NVCombat.log: the shooter's exit line", lines("tactics roles: ") == 1 && lines(" ended: 1 at the place, 1 an enemy near, 1 by "
			"time, 1 another weapon, 2 no Flank plan, 1 no high ground, 1 a strategy, 1 out of the rule; places: ") == 1 &&
			lines(" 3 high ground, 1 the engine's, 2 asks without one; ") == 1 && lines(" view tests; 3 shooter faults") == 1);
		g_sees45 = nullptr;
		g_f10Strength = strength45;
	}

	while (!kept.empty()) { memcpy(kept.back().at, kept.back().bytes, 4); kept.pop_back(); }
	memcpy(&At<float>(man, kRefPos), manPos, 12);
	memcpy(&At<float>(man1, kRefPos), man1Pos, 12);
	memcpy(&At<float>(g_player, kRefPos), playerPos, 12);
	At<float>(kLookHeading) = lookWas;
}

static void TestF10Stub() {
	const std::string squadPath = g_dir + "NVCombat_squad.csv", logPath = g_dir + "NVCombat.log";
	const char* none = nullptr;
	auto lines = [&](const char* what) { return Count(ReadAll(logPath), what); };
	// the first line of the log that holds a text
	auto lineWith = [&](const char* what) {
		std::string log = ReadAll(logPath);
		size_t at = log.find(what);
		if (at == std::string::npos) return std::string();
		size_t from = log.rfind('\n', at), to = log.find('\n', at);
		from = from == std::string::npos ? 0 : from + 1;
		return log.substr(from, to == std::string::npos ? std::string::npos : to - from);
	};
	auto put = [](char* ref, float x, float y, float z) {
		float* p = &At<float>(ref, kRefPos);
		p[0] = x; p[1] = y; p[2] = z;
	};
	// the group's update, later than fInterval (0.1 s) after the last one
	auto update = [&]() {
		Sleep(130);
		g_siteGroupUpdate(g_group, nullptr);
	};
	// a man's last row in the squad log
	auto lastRow = [&](const char* ref) {
		std::vector<std::string> found, all = Split(ReadAll(squadPath), '\n');
		for (std::string& line : all) {
			if (!line.empty() && line.back() == '\r') line.pop_back();
			std::vector<std::string> c = Split(line, ',');
			if (c.size() == 73 && c[8] == ref) found = c;      // 66 columns since version 43, 70 since 44, 73 since 45
		}
		if (found.empty()) found.assign(73, "?");
		return found;
	};
	auto ini = [&](const char* squadText, const char* f10Text) {
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, squadText, none, f10Text);
		Frames(45);
	};
	const char* squad = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05";
	const std::string values = "fInterval = 0.1\r\nfNerveSpread = 0";
	char* man[3] = { g_squadActor[0], g_squadActor[1], g_squadActor[2] };
	char* st[3] = { g_squadState[0], g_squadState[1], g_squadState[2] };

	// ---- at load, and at the first load message
	{
		std::string log = ReadAll(logPath);
		Check("NVCombat.log: version 30 at load: the ratio test starts as read and its three calls are patched",
			Count(log, "f10: the ratio test's call in the planner's world state installed, in the combat of men not in high "
				"process installed, at the end of the state's update installed") == 1 &&
			Count(log, "site 0x009AAC17 (the ratio test in the planner's world state): owned by the game (0x009A1380); "
				"patched") == 1 &&
			Count(log, "site 0x0097E745 (the ratio test in the combat of men not in high process): owned by the game "
				"(0x009A1380); patched") == 1 &&
			Count(log, "site 0x00999082 (the ratio test at the end of the state's update): owned by the game (0x009A1380); "
				"patched") == 1 && Count(log, "f10: the ratio test (0x009A1380) does NOT start as read") == 0);
		Check("the ratio test's three calls are the plugin's", SiteTarget(kRatioTestSite[0]) != kRatioTest &&
			SiteTarget(kRatioTestSite[1]) != kRatioTest && SiteTarget(kRatioTestSite[2]) != kRatioTest);
		Check("NVCombat.log: after all plugins loaded the nine squad calls still point at the plugin",
			Count(log, "after all plugins loaded: 9 of 9 squad calls still point at NVCombat") == 1);
		Check("NVCombat.log: the table waits while the DataHandler lists no plugin and is read at the first load message",
			Count(log, "f10 (after all plugins loaded): the DataHandler lists 0 loaded plugins; the table is read after the "
				"next load") == 1 && Count(log, "f10 (after a load): the table ") == 1 && Count(log, "NVCombat_F10.txt (") == 1 &&
			Count(log, " bytes) is read: 6 kinds, 3 bases, 1 classes, 1 creature types for 2 loaded plugins; 14 lines, 1 not "
				"understood, 1 of plugins that are not loaded, 0 with a kind the table does not have; the fallbacks npc_default "
				"and creature_default") == 1);
		Check("NVCombat.log: version 46: how many kinds have the seven values of by kind", Count(log, "f10: 1 of the 6 kinds have the seven "
			"values of by kind (version 46)") == 1);
		Check("NVCombat.log: the first line not understood and the first plugin that is not loaded are named",
			Count(log, "f10: the first line not understood: X\twhat") == 1 &&
			Count(log, "f10: the first plugin that is not loaded: Missing.esp") == 1);
		Check("NVCombat.log: xNVSE's command table is there; StartCombat's execute was the game's and is the plugin's now",
			Count(log, "xNVSE command table: available") == 1 &&
			Count(log, "script fight: StartCombat's execute in xNVSE's table (entry 0x") == 1 &&
			Count(log, ") was 0x005C1750 (the game's); replaced, chained to it") == 1 &&
			At<UInt32>(g_cmdStartCombat, kCmdExecute) != kStartCombatExecute);
	}

	// a load first: it clears what the blocks before left in the plugin's tables (men who fled, flight places, rallies)
	Message(6);          // kMessage_PreLoadGame
	Message(8);          // kMessage_PostLoadGame
	Frames(2);

	// ---- the scene
	float pos[3][3], strength[3], stamp[3], weighTimer[3];
	int detection[3];
	UInt8 confStart[3];
	char* base[3];
	char* target[3];
	for (int i = 0; i < 3; i++) {
		memcpy(pos[i], &At<float>(man[i], kRefPos), sizeof(pos[i]));
		strength[i] = At<float>(st[i], kStateStrength);
		stamp[i] = At<float>(st[i], kStateHitStamp);
		weighTimer[i] = At<float>(st[i], kStateWeighTimer + 4);
		confStart[i] = At<UInt8>(st[i], kStateConfidenceStart);
		detection[i] = At<int>(st[i], kStateDetection);
		At<int>(st[i], kStateDetection) = 0;                    // version 33: the group's value, in the verdict line
		At<UInt8>(st[i], kStateConfidenceStart) = At<UInt8>(st[i], kStateConfidence);   // nobody's confidence was raised
		base[i] = At<char*>(man[i], kRefBaseForm);
		target[i] = At<char*>(g_squadCtl[i], kControllerTarget);
		At<char*>(g_squadCtl[i], kControllerTarget) = g_target26;
	}
	char* target1 = At<char*>(g_targets, kTargetSize + kTargetActor);
	char* targetData = At<char*>(g_group, kGroupTargets + kArrayData);
	UInt32 targetCount = At<UInt32>(g_group, kGroupTargets + kArrayCount);
	char* plan0 = At<char*>(g_squadCtl[0], kControllerPlan);
	UInt32 vtbl1 = At<UInt32>(man[1], 0), vtbl2 = At<UInt32>(man[2], 0);
	UInt8 mode0 = At<UInt8>(st[0], kStateRatioMode);
	const float clock = At<float>(kGameClock);
	put(man[0], 500.f, 0.f, 0.f);
	put(man[1], 800.f, 0.f, 0.f);
	put(man[2], 5000.f, 0.f, 0.f);
	put(g_f10Enemy, 0.f, 0.f, 0.f);
	At<float>(st[0], kStateStrength) = 100.f;
	At<float>(st[1], kStateStrength) = 50.f;
	At<float>(st[2], kStateStrength) = 80.f;
	At<UInt8>(st[0], kStateRatioMode) = 0;
	At<char*>(man[0], kRefBaseForm) = g_f10Base[0];
	At<char*>(man[1], kRefBaseForm) = g_f10Base[4];
	At<char*>(man[2], kRefBaseForm) = g_f10Base[2];
	g_f10ExtraFor = 1;
	At<char*>(man[0], kActorProcess) = g_f10Proc0;
	At<UInt32>(man[1], 0) = kVtblCharacter;
	At<char*>(g_targets, kTargetSize + kTargetActor) = g_f10Enemy;
	At<char*>(g_group, kGroupTargets + kArrayData) = g_targets;
	At<UInt32>(g_group, kGroupTargets + kArrayCount) = 2;
	g_f10Strength = 600.f;

	// ---- (1) no [F10] section
	ini(squad, none);
	int calls = g_ratioCalls;
	g_ratioEngine = true;
	bool yes = RatioAt(0, st[0]) && RatioAt(1, st[1]) && RatioAt(2, st[2]);
	g_ratioEngine = false;
	bool no = !RatioAt(0, st[0]) && !RatioAt(1, st[1]) && !RatioAt(2, st[2]);
	Check("[F10] off: each of the three calls reaches the engine's test once and gives its answer, yes and no", yes && no &&
		g_ratioCalls == calls + 6);
	update();
	Check("[F10] off: the group's update makes no verdict and reads nothing for one", lines("f10: FF000A0") == 0 &&
		g_f10DetectCalls == 0 && g_f10AvReads == 0);

	// ---- (2) bLog alone: the verdicts are made and written down; the engine's test still answers
	ini(squad, (values + "\r\nbLog = 1").c_str());
	update();
	Check("NVCombat.log: the settings lines of version 30",
		lines("settings: script fight 0 (a fight StartCombat starts is left to the game until the first hit that damages the "
			"man)") >= 1 &&
		lines("settings: F10 0, F10 log 1 (a verdict per man every 0.10 s, used for 3.0 s; an enemy counts from detection level 2 "
			"and for 20 s after; melee reach 250 units; a reposition at most 1500 units away, one per 30 s)") == 1 &&
		lines("settings: F10 values: error 0.70; judgement per point of Perception 0.050, Intelligence 0.050, per level 0.010; "
			"reach floor 0.50, a remembered enemy 0.70; an ally whole within 1000 units, nothing beyond 3000; nerve by confidence "
			"2.00 1.40 1.00 0.70 0.40, hurt 1.00, spread 0.00, regain 1.50") == 1);
	Check("[F10] bLog: the Ranger's verdict: his kind by his placed base, his odds under his nerve, give way",
		lines("f10: FF000A01 (ncr_ranger, full via placed base; confidence 3, his value 3, his form's 3) at frame ") == 1 &&
		lines(": none -> give way (the odds): R 0.25 = own 150 / estimate 600 (true 600; 1 of 1 targets known, 0 remembered; "
			"his level -1, the group's value 0; 1 reach him), threshold 0.315, J 1.00, health 1.00, high process, repositions 0 within fFledMemory") == 1);
	Check("[F10] bLog: the Jackal's: his kind by the entry his list picked, his 4 read as 3, his melee reach at its floor, not "
		"in high process",
		lines("f10: FF000A02 (jackal, full via picked entry; confidence 3 (4 read as 3), his value 4, his form's 4) at frame ")
			== 1 &&
		lines(": none -> give way (the odds): R 0.208 = own 125 / estimate 600 (true 600; 1 of 1 targets known, 0 remembered; "
			"his level -1, the group's value 0; 1 reach him), threshold 0.49, J 1.00, health 1.00, not high process, repositions 0 within fFledMemory") == 1);
	Check("[F10] bLog: the robot's: its kind by its creature type, mode none, fight",
		lines("f10: FF000A03 (robot, none via creature type; confidence 3, his value 3, his form's 3) at frame ") == 1 &&
		lines(": none -> fight (mode none): R ") == 1);
	Check("[F10] bLog: the detection level is asked for the man in high process only; Perception and Intelligence for all three",
		g_f10DetectCalls == 1 && g_f10AvReads == 6);
	{
		std::vector<std::string> r0 = lastRow("FF000A01"), r1 = lastRow("FF000A02"), r2 = lastRow("FF000A03");
		Check("squad log 30: the Ranger's eleven columns", r0[43] == "1" && r0[44] == "150" && r0[45] == "600" &&
			r0[46] == "600" && r0[47] == "1" && r0[48] == "1" && r0[49] == "0.25" && r0[50] == "0.315" && r0[51] == "1" &&
			r0[52] == "ncr_ranger" && r0[53] == "1");
		Check("squad log 30: the Jackal's and the robot's", r1[43] == "1" && r1[44] == "125" && r1[49] == "0.208333" &&
			r1[50] == "0.49" && r1[52] == "jackal" && r2[43] == "0" && r2[52] == "robot");
	}
	calls = g_ratioCalls;
	Check("[F10] bLog without bOn: the engine's test still answers at each call (0 for a man F10 would send away)",
		!RatioAt(0, st[0]) && !RatioAt(1, st[0]) && !RatioAt(2, st[0]) && g_ratioCalls == calls + 3);
	Check("NVCombat.log: the first count of the test's answers",
		lines("f10 test: answers at its calls (the planner, men not in high process, the state's update): ") == 1);

	// ---- (3) bOn: the verdict is the answer
	const std::string f10on = values + "\r\nbOn = 1\r\nbLog = 1";
	ini(squad, f10on.c_str());
	update();
	calls = g_ratioCalls;
	Check("[F10] bOn: for a man who gives way each call answers 1, although the engine's test (run once per call) says 0",
		RatioAt(0, st[0]) && RatioAt(1, st[0]) && RatioAt(2, st[0]) && RatioAt(1, st[1]) && g_ratioCalls == calls + 4);
	g_ratioEngine = true;
	Check("[F10] bOn: mode none: the robot fights, although the engine's test says 1", !RatioAt(0, st[2]));
	Check("[F10] bOn: another combat state than the verdict's gets the engine's answer", RatioAt(0, g_squadState2b));
	g_ratioEngine = false;
	At<char*>(g_squadCtl[0], kControllerTarget) = nullptr;
	Check("[F10] bOn: a verdict to give way is not given to a man whose controller has no target", !RatioAt(0, st[0]));
	At<char*>(g_squadCtl[0], kControllerTarget) = g_target26;
	Check("NVCombat.log: an unchanged verdict writes no second line", lines("f10: FF000A01 (") == 1);
	// the hold (fRegain 1.5): his nerve is 0.315, so he comes back at 0.4725
	g_f10Strength = 380.f;
	update();
	Check("the hold: at R 0.395, above his nerve and under 1.5 times it, he still gives way", RatioAt(0, st[0]) &&
		lastRow("FF000A01")[49] == "0.394737" && lines("f10: FF000A01 (") == 1);
	g_f10Strength = 300.f;
	update();
	g_ratioEngine = true;
	Check("the hold: at R 0.5 he fights again, although the engine's test says 1", !RatioAt(0, st[0]) &&
		lines(": give way -> fight (the odds): R 0.5 = own 150 / estimate 300 (true 300; ") == 1);
	g_ratioEngine = false;
	g_f10Strength = 600.f;
	update();
	Check("at R 0.25 he gives way again", RatioAt(0, st[0]) &&
		lines(": fight -> give way (the odds): R 0.25 = own 150 / estimate 600 ") == 1);
	// a target the engine's group sum leaves out (0x8A6650) is no enemy
	g_f10Rejected = true;
	update();
	Check("a target the engine's sum leaves out is not counted: no enemy known, both men fight", !RatioAt(0, st[0]) &&
		!RatioAt(1, st[1]) && lines(": give way -> fight (no enemy known): R 1e+09 = own 150 / estimate 0 (true 0; 0 of 0 "
			"targets known, 0 remembered; his level -1, the group's value 0; 0 reach him)") == 2);
	g_f10Rejected = false;
	update();
	Check("counted again, both give way again", RatioAt(0, st[0]) && RatioAt(1, st[1]));
	// memory (fMemory 20 s): an enemy he no longer detects at iKnownLevel is remembered and counts 0.7 of his strength
	g_f10Detect[0] = 1;
	update();
	{
		std::vector<std::string> r0 = lastRow("FF000A01");
		Check("an enemy he detects at level 1 only is remembered: his estimate is 0.7 of the true 600, and he still gives way",
			r0[43] == "1" && r0[45] == "420" && r0[46] == "600" && r0[47] == "1" && r0[49] == "0.357143");
	}
	// fFresh: an older verdict is not given
	ini(squad, (f10on + "\r\nfFresh = 0.2").c_str());
	update();
	bool fresh = RatioAt(0, st[0]);
	Sleep(260);
	Check("fFresh 0.2 s: the verdict is the answer at once, and the engine's test 0.26 s later", fresh && !RatioAt(0, st[0]));
	ini(squad, (f10on + "\r\nfMemory = 0").c_str());
	update();
	Check("fMemory 0: an enemy he does not detect now is not counted: no enemy known, he fights", !RatioAt(0, st[0]) &&
		lines(": give way -> fight (no enemy known): R 1e+09 = own 150 / estimate 0 (true 0; 0 of 1 targets known, 0 "
			"remembered; his level -1, the group's value 0; 0 reach him)") == 1);
	g_f10Detect[0] = 3;

	// ---- (4) reposition: the Ranger with confidence 4 (his form's own value, not read as 3) never gives way. Hurt to 0.3
	// of his health, under his kind's 0.4, with an enemy whose rifle reaches him, he repositions. fRepositionWait 0.5 s.
	g_f10Conf[0] = 4;
	g_f10FormConf[0] = 4;
	g_f10Health[0] = 30.f;
	At<float>(st[0], kStateHitStamp) = clock - 1.f;           // hit 1 s ago: the engine's gate is open
	ini(squad, (f10on + "\r\nfRepositionWait = 0.5").c_str());
	update();
	Check("reposition: the hurt Ranger's verdict line",
		lines("f10: FF000A01 (ncr_ranger, reposition via placed base; confidence 4, his value 4, his form's 4) at frame ") == 1 &&
		lines(": fight -> reposition (reposition: hurt and in reach): R 0.25 = own 150 / estimate 600 (true 600; 1 of 1 targets "
			"known, 0 remembered; his level -1, the group's value 0; 1 reach him), threshold 0.306, J 1.00, health 0.30, high process, repositions 0 within "
			"fFledMemory") == 1);
	{
		std::vector<std::string> r0 = lastRow("FF000A01");
		Check("reposition: the planner's call answers 1; the squad log's f10 is 2 and fh 0.3", RatioAt(0, st[0]) &&
			r0[43] == "2" && r0[53] == "0.3");
	}
	char place[kPlaceSize];
	g_fleeBranchStub = 2;                                     // a door's far side: no place for a reposition
	NewPlace(place);
	At<float>(st[0], kStateDoorStamp) = 0.f;
	bool answer = FleeAt(kSiteFleePlaceFind, st[0], g_path26, place, 12);
	Check("reposition: the door is shut before the engine looks (the state's stamp is the clock), and a door's far side is "
		"refused: FindCombatLocation is told the place failed", !answer && At<float>(st[0], kStateDoorStamp) == clock);
	Check("NVCombat.log: the refusal, and the flight line says why he gets no place",
		lines("f10 reposition: FF000A01 at frame ") == 1 &&
		lines(" (FindCombatLocation): the engine's answer door, -1 units from him: refused (only cover or an ally within "
			"fRepositionMax), he fights on") == 1 &&
		lines("the place he gets: none, FindCombatLocation is told it failed: he fights on (an F10 reposition takes only "
			"cover or an ally within 1500 units)") == 1);
	Check("reposition refused: his verdict is fight at once", !RatioAt(0, st[0]));
	update();
	Check("reposition: none again within fRepositionWait", !RatioAt(0, st[0]) &&
		lines(": fight -> fight (reposition: not yet again): R ") == 1);
	Sleep(450);
	update();
	Check("reposition: after fRepositionWait he repositions again", RatioAt(0, st[0]) &&
		lines(": fight -> reposition (reposition: hurt and in reach): R ") == 2);
	g_fleeBranchStub = 3;                                     // cover at (1700, 300), 1237 units from him
	NewPlace(place);
	answer = FleeAt(kSiteFleePlaceFind, st[0], g_path26, place, 12);
	Check("reposition: cover within fRepositionMax is taken: the engine's place stands", answer &&
		At<float>(place, 0) == 1700.f && At<float>(place, 4) == 300.f && At<UInt32>(place, kPlaceFlags) == 0);
	NewPlace(place);
	FleeAt(kSiteFleePlaceFind, st[0], g_path26, place, 12);   // the engine asks again while he runs
	Check("NVCombat.log: the reposition's start, written once, and the flight line",
		lines("f10 reposition: FF000A01 at frame ") == 2 &&
		lines(" (FindCombatLocation): the engine's answer cover, 1237 units from him: taken, the door shut; he moves there "
			"and rallies at once") == 1 && lines("the place he gets: the engine's (an F10 reposition)") == 1);
	At<char*>(g_squadCtl[0], kControllerPlan) = g_planFlee;   // the engine's Flee runs
	update();
	Check("reposition: while he runs the answer stays 1, and no rally starts 1237 units from his place", RatioAt(0, st[0]) &&
		lines("squad rally: FF000A01 reached his F10 reposition's place") == 0);
	int gateLines = lines("squad rally: the gate answers 1000 s for FF000A01 at frame ");
	put(man[0], 1700.f, 250.f, 0.f);                          // 50 units from his cover
	update();
	{
		std::string line = lineWith("squad rally: FF000A01 reached his F10 reposition's place");
		Check("reposition: at his cover the rally starts at once, without bRally (version 30: a place without a space is in "
			"his own)", Count(line, "reached his F10 reposition's place (cover, 50 units from it; not hit for 1.0 s) at frame ")
			== 1 && Count(line, ": he stands for 25.0 s, his weigh is made due (rally 1 within 300 s, at most 2)") == 1 &&
			lines("squad rally: FF000A01 reached his F10 reposition's place") == 1);
	}
	Check("reposition: the rally's verdict is fight, and the gate answers 1000 s (hit 1 s ago, the engine would weigh him)",
		!RatioAt(0, st[0]) && lines(": reposition -> fight (a rally holds): R ") == 1 &&
		lines("repositions 1 within fFledMemory") == 1 && Weighed(st[0]) == 0 &&
		lines("squad rally: the gate answers 1000 s for FF000A01 at frame ") == gateLines + 1);
	At<char*>(g_squadCtl[0], kControllerPlan) = plan0;

	// ---- (5) [Squad] bScriptFight: a fight that StartCombat starts is the script's until the first hit that damages
	// the man. With bWeighOnSight the gate is opened for everyone else.
	ini((std::string(squad) + "\r\nbWeighOnSight = 1\r\nbScriptFight = 1").c_str(), f10on.c_str());
	update();
	Check("NVCombat.log: the settings line names the key", lines("settings: script fight 1 (") == 1);
	CmdExecute_t execute = reinterpret_cast<CmdExecute_t>(At<UInt32>(g_cmdStartCombat, kCmdExecute));
	double result = 0.0;
	int orders = g_startCombatCalls;
	g_startCombatNewState = nullptr;
	bool ran = execute(nullptr, nullptr, man[1], nullptr, nullptr, nullptr, &result, nullptr);
	Check("StartCombat: the game's function runs once with the call's reference, and its answer is handed on", ran &&
		result == 1.0 && g_startCombatCalls == orders + 1 && g_startCombatThis == man[1]);
	Check("StartCombat on a man who keeps his combat state adds nothing",
		lines("script fight: StartCombat on FF000A02 at frame ") == 1 && lines(": the same fight, the order adds nothing") == 1);
	update();
	Check("... and he still gives way", RatioAt(1, st[1]));
	memset(g_f10State1b, 0, sizeof(g_f10State1b));
	At<char*>(g_f10State1b, kStateController) = g_squadCtl[1];
	At<float>(g_f10State1b, kStateHitStamp) = -FLT_MAX;
	At<float>(g_f10State1b, kStateWeighTimer + 4) = 5.f;
	At<float>(g_f10State1b, kStateStrength) = 50.f;
	At<float>(g_f10State1b, kStateRatio) = 100.f;
	At<UInt8>(g_f10State1b, kStateConfidence) = 2;
	At<UInt8>(g_f10State1b, kStateConfidenceStart) = 2;
	g_startCombatNewState = g_f10State1b;                     // the order starts a fight: the engine gives him a new state
	execute(nullptr, nullptr, man[1], nullptr, nullptr, nullptr, &result, nullptr);
	g_startCombatNewState = nullptr;
	Check("StartCombat that gives him a new combat state: that fight is the script's",
		lines("script fight: StartCombat on FF000A02 at frame ") == 2 && lines(": the new state is the script's fight") == 1);
	update();
	g_ratioEngine = true;
	Check("script fight: the Jackal who would give way fights at each call, although the engine's test says 1",
		!RatioAt(0, g_f10State1b) && !RatioAt(1, g_f10State1b) && !RatioAt(2, g_f10State1b) &&
		lines(": none -> fight (a script started his fight): R 0.208 = own 125 / estimate 600 ") == 1);
	g_ratioEngine = false;
	int leftLines = lines("squad weigh: the gate is left to the engine for FF000A02 at frame ");
	Check("script fight: with bWeighOnSight the gate is opened for a man without an order and left to the engine for him",
		Weighed(st[2]) == 1 && Weighed(g_f10State1b) == 0 &&
		lines("squad weigh: the gate is left to the engine for FF000A02 at frame ") == leftLines + 1);
	int gaveWayLines = lines(": fight -> give way (the odds): R 0.208 = own 125 / estimate 600 ");
	At<float>(g_f10State1b, kStateHitStamp) = clock + 1.f;    // a hit that damages him, after the order
	update();
	Check("script fight: the first hit that damages him ends it: F10 judges him and he gives way", RatioAt(1, g_f10State1b) &&
		lines(": fight -> give way (the odds): R 0.208 = own 125 / estimate 600 ") == gaveWayLines + 1);
	At<UInt32>(man[2], 0) = kVtblCharacter;
	At<char*>(g_squadCtl[2], kControllerState) = nullptr;     // a controller, but no combat state yet
	execute(nullptr, nullptr, man[2], nullptr, nullptr, nullptr, &result, nullptr);
	Check("StartCombat on a man without a combat state: the order waits for his first one",
		lines("script fight: StartCombat on FF000A03 at frame ") == 1 &&
		lines(": no state yet; the first new one within 10 s is the script's fight") == 1);
	At<char*>(g_squadCtl[2], kControllerState) = st[2];
	update();
	Check("the waiting order is bound to the state he gets", lines("script fight: FF000A03's order of ") == 1 &&
		lines(" s ago is bound to his new fight (state 0x") == 1);

	// ---- (6) the lock: the three calls answer on another thread while the group's update makes verdicts on this one
	{
		F10Race race = { 0, 0, { st[0], g_f10State1b, st[2] } };
		HANDLE thread = CreateThread(nullptr, 0, F10RaceThread, &race, 0, nullptr);
		int updates = 0;
		for (DWORD start = GetTickCount(); GetTickCount() - start < 400; updates++) {
			g_f10Strength = updates % 2 ? 600.f : 300.f;
			g_siteGroupUpdate(g_group, nullptr);
			if (updates % 50 == 0) Sleep(1);
		}
		InterlockedExchange(&race.stop, 1);
		bool ended = thread && WaitForSingleObject(thread, 5000) == WAIT_OBJECT_0;
		if (thread) CloseHandle(thread);
		g_f10Strength = 600.f;
		Check("the lock: the calls answered on another thread while the group's update made verdicts, and both ended", ended &&
			race.calls > 100 && updates > 10);
	}

	// ---- (7) a load clears the men's records and the orders; the exit line counts
	update();
	Check("before the load the Jackal's verdict is the answer", RatioAt(1, g_f10State1b));
	Message(6);          // kMessage_PreLoadGame
	Message(8);          // kMessage_PostLoadGame
	Frames(2);
	g_ratioEngine = true;
	bool engineYes = RatioAt(1, g_f10State1b);
	g_ratioEngine = false;
	Check("a load clears F10's records: the engine's test answers again, yes and no", engineYes && !RatioAt(1, g_f10State1b) &&
		lines("f10: the men's records and the scripts' orders are cleared (3 and 2 entries)") == 1);
	Check("NVCombat.log: StartCombat's entry is still the plugin's after the loads",
		lines("script fight: StartCombat's execute is NOT as NVCombat left it") == 0);

	// ---- (8) version 33 (docs/feature-plan.md, F10, "Version 33, to build"). The load above cleared the records. The
	// Ranger is a full-mode man again (confidence 3, unhurt, nobody has damaged him), 500 units from the enemy, and his
	// controller's target is the group's enemy.
	g_f10Conf[0] = 3;
	g_f10FormConf[0] = 3;
	g_f10Health[0] = 100.f;
	At<float>(st[0], kStateHitStamp) = -FLT_MAX;
	At<char*>(g_squadCtl[0], kControllerPlan) = plan0;
	At<char*>(g_squadCtl[0], kControllerTarget) = g_f10Enemy;
	put(man[0], 500.f, 0.f, 0.f);
	Check("NVCombat.log: version 33's settings line, at version 32's values",
		lines("settings: F10 wishes (version 33): iKnownValue 0 (his own target known at the group's detection value 0 or more; "
			"0 off), fNerveScale 1.00, fOwnHealth 1.00, bFledHolds 0, bFireHold 0 (fFireHoldTime 6.0 s times 0.5 + J, "
			"fFireHoldNear 700 units, fFireHoldCost 2.0)") >= 1);
	ini(squad, (f10on + "\r\niKnownValue = 1\r\nfNerveScale = 0.4\r\nfOwnHealth = 0\r\nbFledHolds = 1\r\nfFireHoldTime = 8"
		"\r\nfFireHoldNear = 900\r\nfFireHoldCost = 3").c_str());
	Check("NVCombat.log: the settings line names the version 33 keys with their values",
		lines("settings: F10 wishes (version 33): iKnownValue 1 (his own target known at the group's detection value 1 or more; "
			"0 off), fNerveScale 0.40, fOwnHealth 0.00, bFledHolds 1, bFireHold 0 (fFireHoldTime 8.0 s times 0.5 + J, "
			"fFireHoldNear 900 units, fFireHoldCost 3.0)") == 1);
	Check("without bFireHold the two cost calls stay the game's", SiteTarget(kCostSite[0]) == kActionBaseCost &&
		SiteTarget(kCostSite[1]) == kActionBaseCost && lines("f10 fire hold: the plain ranged attack's cost call ") == 0);

	// iKnownValue: his own target at detection level 0, the group's value of it 5 (fMemory 0, so nothing is remembered)
	g_f10Detect[0] = 0;
	At<int>(st[0], kStateDetection) = 5;
	ini(squad, (f10on + "\r\nfMemory = 0").c_str());
	update();
	std::vector<std::string> k0 = lastRow("FF000A01");
	bool unknown = !RatioAt(0, st[0]) && k0[47] == "0" && k0[54] == "0";
	ini(squad, (f10on + "\r\nfMemory = 0\r\niKnownValue = 1").c_str());
	update();
	std::vector<std::string> k1 = lastRow("FF000A01");
	Check("iKnownValue: his own target at level 0 with the group's value 5 is unknown with 0 (no enemy known, he fights) and "
		"known with 1 (he gives way); flvl is his level 0", unknown && RatioAt(0, st[0]) && k1[47] == "1" && k1[54] == "0" &&
		lines(": fight -> give way (the odds): R 0.25 = own 150 / estimate 600 (true 600; 1 of 1 targets known, 0 remembered; "
			"his level 0, the group's value 5; 1 reach him), threshold 0.315, J 1.00, health 1.00, high process, repositions 0 "
			"within fFledMemory, no fire hold") == 1);
	g_f10Detect[0] = 3;
	At<int>(st[0], kStateDetection) = 0;

	// bFledHolds and the rally: a rally that runs for a full-mode man, and the start of a new one ([Squad] bRally,
	// fRallyQuiet 0). He gives way at R 0.25, runs to cover at (1700, 300) and stands 50 units from it.
	const std::string rallySquad = std::string(squad) + "\r\nbRally = 1\r\nfRallyQuiet = 0";
	const char* reachedLine = "squad rally: FF000A01 reached his flight place";
	const char* rallyHolds = ": give way -> fight (a rally holds): R 0.25 = own 150 / estimate 600 ";
	const char* givesWay = ": fight -> give way (the odds): R 0.25 = own 150 / estimate 600 ";
	ini(rallySquad.c_str(), f10on.c_str());
	update();
	g_fleeBranchStub = 3;
	NewPlace(place);
	FleeAt(kSiteFleePlaceFind, st[0], g_path26, place, 12);
	At<char*>(g_squadCtl[0], kControllerPlan) = g_planFlee;
	put(man[0], 1700.f, 250.f, 0.f);
	int reached = lines(reachedLine), held = lines(rallyHolds);
	update();
	Check("bFledHolds 0: a full-mode man rallies at his flight place, and the rally keeps him: fight (a rally holds)",
		lines("squad rally: FF000A01 reached his flight place (cover, 50 units from it; nobody has hit him in this fight)") == 1 &&
		lines(reachedLine) == reached + 1 && !RatioAt(0, st[0]) && lines(rallyHolds) == held + 1);
	int gave = lines(givesWay);
	ini(rallySquad.c_str(), (f10on + "\r\nbFledHolds = 1").c_str());
	update();
	Check("bFledHolds 1: the rally still runs, but it does not override the verdict of a man in mode full: give way",
		RatioAt(0, st[0]) && lines(givesWay) == gave + 1);
	int ends = lines("squad rally: FF000A01's rally ends at frame ");
	At<float>(st[0], kStateHitStamp) = clock + 2.f;           // a hit that damages him ends the rally
	update();
	update();
	Check("bFledHolds 1: after a hit ended his rally, no new one starts for him at his place (his fresh record has mode full)",
		lines("squad rally: FF000A01's rally ends at frame ") == ends + 1 && lines(reachedLine) == reached + 1 &&
		RatioAt(0, st[0]));
	ini(rallySquad.c_str(), f10on.c_str());
	update();
	Check("bFledHolds 0: the next update starts one", lines(reachedLine) == reached + 2);
	At<char*>(g_squadCtl[0], kControllerPlan) = plan0;
	At<float>(st[0], kStateHitStamp) = clock + 3.f;           // ends that rally too
	put(man[0], 500.f, 0.f, 0.f);

	// bFledHolds and the memory: the design's 100 s after his last detection, scaled to 0.5 s with [Squad] fFledMemory 1 s
	// and fMemory 0.2 s
	{
		const std::string shortMemory = std::string(squad) + "\r\nfFledMemory = 1";
		bool ok[2] = { false, false };
		for (int holds = 0; holds < 2; holds++) {
			ini(shortMemory.c_str(), (f10on + "\r\nfMemory = 0.2" + (holds ? "\r\nbFledHolds = 1" : "")).c_str());
			g_f10Detect[0] = 3;
			update();                                         // he detects the enemy and gives way
			bool first = RatioAt(0, st[0]);
			g_f10Detect[0] = 1;                               // under iKnownLevel 2
			Sleep(400);
			update();                                         // about 0.53 s after his last detection
			std::vector<std::string> r = lastRow("FF000A01");
			bool now = RatioAt(0, st[0]);
			ok[holds] = holds ? first && now && r[47] == "1" : first && !now && r[47] == "0";
		}
		Check("bFledHolds: a man who gave way still counts the enemy he last detected 0.5 s ago with bFledHolds 1 (fFledMemory "
			"1 s) and gives way; with 0 (fMemory 0.2 s) he knows no enemy and fights", ok[0] && ok[1]);
		g_f10Detect[0] = 3;
		g_f10Rejected = true;                                 // no enemy: he fights, so the next verdict writes a line
		update();
		g_f10Rejected = false;
	}

	// the fire hold: 2000 units from the enemy, unhurt; fFireHoldTime 0.4 s, so 0.6 s for the Ranger (J 1); fFresh 0.2 s
	put(man[0], 2000.f, 0.f, 0.f);
	At<float>(st[0], kStateHitStamp) = -FLT_MAX;
	ini(squad, (f10on + "\r\nbFireHold = 1\r\nfFireHoldTime = 0.4\r\nfFresh = 0.2").c_str());
	Check("bFireHold: the two cost calls are patched at the read of the settings, each after its bytes are checked",
		lines("f10 fire hold: the plain ranged attack's cost call installed, the move with fire's cost call installed") == 1 &&
		lines("site 0x0097AE5F (the base cost in the plain ranged attack's cost): owned by the game (0x00979E40); patched") == 1 &&
		lines("site 0x0097C392 (the base cost in the move with fire's cost): owned by the game (0x00979E40); patched") == 1 &&
		SiteTarget(kCostSite[0]) != kActionBaseCost && SiteTarget(kCostSite[1]) != kActionBaseCost &&
		lines("note: [F10] bFireHold is set") == 0);
	char stranger[0x100] = {};                                 // a controller whose man has no record
	At<char*>(stranger, kControllerActor) = g_f10Enemy;
	At<char*>(stranger, kControllerState) = st[0];
	int baseCalls = g_baseCostCalls;
	bool before = CostAt(0, g_squadCtl[0]) == 1.5f && CostAt(1, g_squadCtl[0]) == 1.5f;   // no hold yet
	update();                                                 // his first verdict with a known enemy: the hold starts
	float attack = CostAt(0, g_squadCtl[0]), move = CostAt(1, g_squadCtl[0]);
	bool others = CostAt(0, g_squadCtl[2]) == 1.5f && CostAt(1, g_squadCtl[2]) == 1.5f && CostAt(0, stranger) == 1.5f &&
		CostAt(1, stranger) == 1.5f;
	std::vector<std::string> h0 = lastRow("FF000A01"), h1 = lastRow("FF000A02");
	Check("fire hold: during his hold the plain ranged attack costs the engine's 1.5 plus fFireHoldCost 2 and the move with "
		"fire FLT_MAX; the robot (mode none) and a man without a record get the engine's value; the engine's cost ran at every "
		"call; before his first verdict with a known enemy he had no hold", before && attack == 3.5f && move == FLT_MAX &&
		others && g_baseCostCalls == baseCalls + 8);
	Check("fire hold: his verdict line ends \"fire hold on\"; the squad log's fhold is 1 for him and 0 for the Jackal (hit in "
		"this fight)", Count(lineWith(": fight -> give way (the odds): R 0.242 = own 145 / estimate 600 "), ", fire hold on") == 1 &&
		h0[55] == "1" && h1[55] == "0");
	Sleep(260);
	bool stale = CostAt(0, g_squadCtl[0]) == 1.5f && CostAt(1, g_squadCtl[0]) == 1.5f;
	Check("fire hold: a record older than fFresh is taken as no hold", stale);
	Sleep(400);
	update();
	Check("fire hold: over after its time: one line with what it did", lines("f10 fire hold: FF000A01 held 0.6 s of 0.6 (over: "
		"its time); moves with fire dropped 1, plain attacks raised 1") == 1 && CostAt(0, g_squadCtl[0]) == 1.5f &&
		CostAt(1, g_squadCtl[0]) == 1.5f && lastRow("FF000A01")[55] == "0");
	Message(2);          // kMessage_ExitToMainMenu: the counts
	{
		std::string line = lineWith(" StartCombat orders kept");
		Check("NVCombat.log: the exit line counts the verdicts and answers, one reposition started and one refused, three "
			"orders", Count(line, "f10: ") == 1 && Count(line, " verdicts made, ") == 1 &&
			Count(line, "; 1 repositions started, 1 refused; 3 StartCombat orders kept") == 1 &&
			Count(line, "; fire hold: moves with fire dropped 1, plain attacks raised 1") == 1);   // version 33
	}
	Check("version 30 wrote no squad fault", lines("SQUAD FAULT ") == 0);
	// version 34: the rivals, in this scene
	if (g_partRivals) TestRivalStub(values);
	if (g_partTactics) TestTacticsStub(values);   // version 42

	// ---- back to the squad block's scene
	for (int i = 0; i < 3; i++) {
		memcpy(&At<float>(man[i], kRefPos), pos[i], sizeof(pos[i]));
		At<float>(st[i], kStateStrength) = strength[i];
		At<float>(st[i], kStateHitStamp) = stamp[i];
		At<float>(st[i], kStateWeighTimer + 4) = weighTimer[i];
		At<UInt8>(st[i], kStateConfidenceStart) = confStart[i];
		At<int>(st[i], kStateDetection) = detection[i];
		At<char*>(man[i], kRefBaseForm) = base[i];
		At<char*>(g_squadCtl[i], kControllerTarget) = target[i];
		At<char*>(g_squadCtl[i], kControllerState) = st[i];
	}
	At<UInt8>(st[0], kStateRatioMode) = mode0;
	At<char*>(man[0], kActorProcess) = nullptr;
	At<UInt32>(man[1], 0) = vtbl1;
	At<UInt32>(man[2], 0) = vtbl2;
	At<char*>(g_targets, kTargetSize + kTargetActor) = target1;
	At<char*>(g_group, kGroupTargets + kArrayData) = targetData;
	At<UInt32>(g_group, kGroupTargets + kArrayCount) = targetCount;
	At<char*>(g_squadCtl[0], kControllerPlan) = plan0;
	g_f10ExtraFor = -1;
	g_f10Conf[0] = 3;
	g_f10FormConf[0] = 3;
	g_f10Health[0] = 100.f;
	g_fleeBranchStub = 0;
}

extern "C" __declspec(dllexport) int RunStubTest(char* image, unsigned size) {
	g_image = image;
	g_imageSize = size;
	ReadPart();
	// the fake image must hold every address the plugin touches
	UInt32 lo = reinterpret_cast<UInt32>(g_image), hi = lo + g_imageSize;
	printf("fake image 0x%08X to 0x%08X\n", lo, hi);
	if (lo > kGetExtraByType - 0x40 || lo > kTimeSinceStamp - 0x40 || lo > kSetLocalRotate - 16 ||
		hi < kGS_DefaultWorldFOV + 16) {
		printf("FAIL the fake image does not cover the game's addresses; check the link options\n");
		return 1;
	}
	DWORD old;
	VirtualProtect(g_image, g_imageSize, PAGE_EXECUTE_READWRITE, &old);

	char exe[MAX_PATH];
	GetModuleFileNameA(nullptr, exe, MAX_PATH);
	g_dir = exe;
	g_dir.resize(g_dir.rfind('\\') + 1);
	CreateDirectoryA((g_dir + "Data").c_str(), nullptr);
	CreateDirectoryA((g_dir + "Data\\NVSE").c_str(), nullptr);
	CreateDirectoryA((g_dir + "Data\\NVSE\\Plugins").c_str(), nullptr);
	DeleteFileA((g_dir + "NVCombat_frames.csv").c_str());
	DeleteFileA((g_dir + "NVCombat_squad.csv").c_str());
	DeleteFileA((g_dir + "NVCombat_sight.csv").c_str());

	// functions at the game's addresses
	PutJmp(kSetCameraFOV, reinterpret_cast<void*>(&StubSetCameraFOV));
	PutJmp(kSetLocalRotate, reinterpret_cast<void*>(&StubSetLocalRotate));
	PutJmp(kIsWeaponDrawn, reinterpret_cast<void*>(&StubIsWeaponDrawn));
	const UInt32 kSitFn = 0x008D8800;
	PutJmp(kSitFn, reinterpret_cast<void*>(&StubSitSleepState));
	At<UInt32>(kVtblPlayer + kVirtSitSleepState) = kSitFn;
	PutJmp(kActorSetRotation, reinterpret_cast<void*>(&StubSetRotation));
	At<UInt32>(kVtblPlayer + kVirtSetRotation) = kActorSetRotation;
	memcpy(reinterpret_cast<void*>(kTurnByAngle), kTurnByCode, sizeof(kTurnByCode));
	PutJmp(kLookHeadingFn, reinterpret_cast<void*>(&StubLookHeading));
	At<UInt32>(kVtblPlayer + kVirtLookHeading) = kLookHeadingFn;
	memcpy(reinterpret_cast<void*>(kPlayerTalk), kTalkCode, sizeof(kTalkCode));
	PutJmp(kTalkResetFn, reinterpret_cast<void*>(&StubTalkReset));
	PutJmp(kActorTalk, reinterpret_cast<void*>(&StubActorTalk));
	At<UInt32>(kVtblPlayer + kVirtTalk) = kPlayerTalk;
	memcpy(reinterpret_cast<void*>(kSeatZero), kSeatZeroCode, sizeof(kSeatZeroCode));
	g_siteSeat = reinterpret_cast<SeatSite_t>(PutSite(kSiteSeatZero, kSeatZero, 0));
	At<UInt32>(kVtblHighProcess + kVirtGetIsAiming) = 0x008D8840;
	// call sites
	g_siteFovA = reinterpret_cast<FovSite_t>(PutSite(kSiteWorldFov, kSetCameraFOV, 4));
	g_siteRotate = reinterpret_cast<RotSite_t>(PutSite(kSiteRotate, kSetLocalRotate, 1));
	for (int i = 0; i < kOtherFovCount; i++) {
		void* site = PutSite(kOtherFovSites[i], kSetCameraFOV, 4);
		if (kOtherFovSites[i] == 0x86EB8B) g_siteFovLate = reinterpret_cast<FovSite_t>(site);
	}
	PutSite(kSiteViewmodelFov, kSetCameraFOV, 4);
	PutSite(kSiteTranslate, kSetLocalTranslate, 1);
	// movement: functions, call sites, the mover's vtable entry
	PutJmp(kWalkFormula, reinterpret_cast<void*>(&StubWalkFormula));
	PutJmp(kRunFormula, reinterpret_cast<void*>(&StubRunFormula));
	PutJmp(kGetWalkSpeed, reinterpret_cast<void*>(&StubGetWalkSpeed));
	PutJmp(kGetRunSpeed, reinterpret_cast<void*>(&StubGetRunSpeed));
	PutJmp(kPickAnimations, reinterpret_cast<void*>(&StubPickAnimations));
	PutJmp(kMoverFn, reinterpret_cast<void*>(&StubSetMovementFlags));
	PutJmp(kGetActorValueCut, reinterpret_cast<void*>(&StubActorValue));
	// version 20: the engine's stick read as far as the plugin looks at it: the function's first byte and the
	// three instructions that name the pad state (engine.h, kPadRead). The function itself is never called.
	At<UInt8>(kPadRead) = 0x55;
	memcpy(reinterpret_cast<void*>(kPadReadPresent), kPadReadPresentBytes, sizeof(kPadReadPresentBytes));
	memcpy(reinterpret_cast<void*>(kPadReadX), kPadReadXBytes, sizeof(kPadReadXBytes));
	memcpy(reinterpret_cast<void*>(kPadReadY), kPadReadYBytes, sizeof(kPadReadYBytes));
	At<UInt32>(kVtblPlayerMover + kVirtSetMovementFlags) = kMoverFn;
	g_siteWalk = reinterpret_cast<FormulaSite_t>(PutSiteCdecl(kSiteWalkFormula, kWalkFormula, 7));
	g_siteRun = reinterpret_cast<FormulaSite_t>(PutSiteCdecl(kSiteRunFormula, kRunFormula, 7));
	for (int i = 0; i < kPickCount; i++)
		g_sitePick[i] = reinterpret_cast<PickSite_t>(PutSite(kPickSites[i], kPickAnimations, 0));
	for (int i = 0; i < kSpeedReadCount; i++)
		g_siteSpeed[i] = reinterpret_cast<SpeedSite_t>(PutSite(kSpeedReadSites[i],
			kSpeedReadIsRun[i] ? kGetRunSpeed : kGetWalkSpeed, 0));
	Setting(kGS_MoveBaseSpeed) = 77.f;
	Setting(kGS_MoveRunMult) = 4.f;
	Setting(kGS_MoveSneakMult) = 0.57f;
	Setting(kGS_MoveNoWeaponMult) = 1.1f;
	Setting(kGS_Move2HRPenalty) = 0.1f;
	Setting(kGS_Move2HBigPenalty) = 0.1f;
	// the player's mover, cached speeds, controller and animation data
	At<UInt32>(g_mover, 0) = kVtblPlayerMover;
	At<char*>(g_player, kActorMover) = g_mover;
	At<char*>(g_process, kProcCachedValues) = g_cached;
	At<float>(g_cached, kCachedWalkSpeed) = 84.7f;
	At<float>(g_cached, kCachedRunSpeed) = 338.8f;
	At<UInt32>(g_cached, kCachedFlags) = 0x3041;
	At<char*>(g_process, kProcCharCtrl) = g_ctrl;
	At<float>(g_ctrl, kCtrlVelocity + 4) = 48.4f;
	At<char*>(g_process, kProcAnimData) = g_anim;
	At<float>(g_anim, kAnimSpeedMult) = 1.25f;
	// a person: a Character with an ActorMover and a high process
	At<UInt32>(g_npc, 0) = kVtblCharacter;
	At<UInt32>(g_npc, kFormRefId) = 0x00104C80;
	At<char*>(g_npc, kActorMover) = g_npcMover;
	At<UInt32>(g_npcMover, 0) = kVtblActorMover;
	At<char*>(g_npc, kActorProcess) = g_npcProcess;
	At<UInt32>(g_npcProcess, 0) = kVtblHighProcess;
	At<char*>(g_npcProcess, kProcCachedValues) = g_npcCached;
	At<float>(g_npcCached, kCachedWalkSpeed) = 77.f;
	At<UInt32>(g_npcCached, kCachedFlags) = 0x3000;
	At<char*>(g_npcProcess, kProcAnimData) = g_npcAnim;
	At<float>(g_npcAnim, kAnimSpeedMult) = 0.9f;
	// two more weapons: a rifle (type 5) and a minigun (type 8)
	At<UInt8>(g_rifle, kFormType) = kFormTypeWeapon;
	At<UInt8>(g_rifle, kWeapType) = 5;
	At<UInt8>(g_minigun, kFormType) = kFormTypeWeapon;
	At<UInt8>(g_minigun, kWeapType) = 8;
	// objects, globals, settings: vanilla-like values
	At<UInt32>(g_player, 0) = kVtblPlayer;
	At<char*>(g_player, kActorProcess) = g_process;
	At<UInt32>(g_process, 0) = kVtblHighProcess;
	At<short>(g_process, kProcAnimAction) = -1;     // no animation action, as the engine sets a process up
	At<char*>(g_process, kProcWeaponInfo) = g_entry;
	At<char*>(g_entry, 8) = g_weapon;
	At<UInt8>(g_weapon, kFormType) = kFormTypeWeapon;
	At<UInt32>(g_weapon, kFormRefId) = 0x000E3778;
	At<UInt8>(g_weapon, kWeapType) = 3;
	At<UInt8>(g_weapon, kWeapFlags1) = 0x04;        // the 9mm Pistol as read in the game: scope flag set,
	At<UInt32>(g_weapon, kWeapFlags2) = 0x2008;     // and "the scope comes from a weapon mod"
	At<float>(g_weapon, kWeapSightFov) = 65.f;
	for (int i = 0; i < 3; i++) {
		(&At<float>(g_player, kRefPos))[i] = kPos[i];
		(&At<float>(g_player, kPcCam1st))[i] = kPos[i] + (i == 2 ? kEyeHeight : 0.f);
	}
	At<UInt8>(g_player, kPcThird) = 1;
	At<UInt8>(g_player, kPcWantThird) = 1;
	// the scale as in the jumpsuit: the reference's 1.00 times the record's height 1.00
	At<float>(g_player, kRefScale) = 1.f;
	At<char*>(g_player, kRefBaseForm) = g_record;
	At<UInt8>(g_record, kFormType) = kFormTypeNpc;
	At<float>(g_record, kNpcHeight) = 1.f;
	At<char*>(kPlayerPtr) = g_player;
	At<void*>(kWorldGraphPtr) = g_graph;
	At<void*>(g_graph, kGraphCamera) = g_camera;
	At<char*>(kInterfaceManagerPtr) = g_im;
	At<float>(kTimeGlobal + kSecondsPassed) = 1.f / 60.f;
	At<float>(kChaseDistance) = 150.f;
	Setting(kGS_OverShoulderPosX) = 0.f;
	Setting(kGS_OverShoulderPosZ) = 0.f;
	Setting(kGS_VanityModeWheelMin) = 20.f;
	Setting(kGS_VanityModeWheelMax) = 600.f;
	Setting(kGS_VanityModeForceDefault) = 300.f;
	Setting(kGS_ChaseCameraMax) = 200.f;
	Setting(kGS_DefaultWorldFOV) = 75.f;
	Setting(kGS_AutoAimMaxDegrees3rdPerson) = 10.f;   // the engine's own shot limit

	// version 21: the group's strategy update with its one call, the value the two start tests read with their
	// calls, and the comparison the plugin wants to find as read from the game. The setting itself is not there
	// yet: the exe builds it after the plugins have loaded.
	PutJmp(kGroupUpdateStrategy, reinterpret_cast<void*>(&StubGroupUpdate));
	PutJmp(kGroupInfoMaxDetection, reinterpret_cast<void*>(&StubInfoMax));
	memcpy(reinterpret_cast<void*>(kGroupInfoMaxCompare), kGroupInfoMaxCompareBytes, sizeof(kGroupInfoMaxCompareBytes));
	g_siteGroupUpdate = reinterpret_cast<GroupSite_t>(PutSite(kSiteGroupUpdateStrategy, kGroupUpdateStrategy, 0));
	g_siteFlankMax = reinterpret_cast<InfoSite_t>(PutSite(kSiteFlankMaxDetection, kGroupInfoMaxDetection, 0));
	g_siteAmbushMax = reinterpret_cast<InfoSite_t>(PutSite(kSiteAmbushMaxDetection, kGroupInfoMaxDetection, 0));
	// three members who detect their target at 50, 80 and -20; the third carries no gun
	g_squadVtbl[kVirtCombatController / 4] = reinterpret_cast<UInt32>(&StubGetController);
	{
		const int levels[3] = { 50, 80, -20 };
		for (int i = 0; i < 3; i++) {
			At<UInt32>(g_squadActor[i], 0) = reinterpret_cast<UInt32>(g_squadVtbl);
			At<UInt32>(g_squadActor[i], kFormRefId) = 0xFF000A01 + i;
			(&At<float>(g_squadActor[i], kRefPos))[0] = 100.f * float(i + 1);
			(&At<float>(g_squadActor[i], kRefPos))[1] = -2000.f;
			(&At<float>(g_squadActor[i], kRefPos))[2] = 5900.f;
			At<char*>(g_squadActor[i], kStubActorController) = g_squadCtl[i];
			At<char*>(g_squadCtl[i], kControllerState) = g_squadState[i];
			At<int>(g_squadState[i], kStateDetection) = levels[i];
			At<float>(g_squadState[i], kStateRangeAll) = 1500.f;
			At<float>(g_squadState[i], kStateRangeGun) = i == 2 ? 0.f : 1500.f;
			(&At<float>(g_squadState[i], kStateLastSeen))[0] = 7.f;
			At<char*>(g_squadMembers, i * kMemberSize + kMemberActor) = g_squadActor[i];
		}
	}
	At<UInt32>(g_squadProc[0], 0) = 0x01090ED4;     // CombatProcedureAttackRanged's vtable
	At<UInt32>(g_squadProc[1], 0) = 0x01091DB4;     // CombatProcedureSearch's
	At<char*>(g_squadCtl[0], kControllerProcedure1) = g_squadProc[0];
	At<char*>(g_squadCtl[1], kControllerProcedure2) = g_squadProc[1];
	At<char*>(g_group, kGroupMembers + kArrayData) = g_squadMembers;
	At<UInt32>(g_group, kGroupMembers + kArrayCount) = 3;
	At<UInt32>(g_group, kGroupTargets + kArrayCount) = 1;
	At<char*>(g_groupInfo, kInfoGroup) = g_group;
	At<int>(g_strategy, kStrategyType) = 2;         // flank
	// version 22: the two strategies as objects with their vtables, in the engine's table; each vtable's first
	// entry is the game's start test
	PutJmp(kStrategyAdvanceCanStart, reinterpret_cast<void*>(&StubAdvanceCanStart));
	PutJmp(kStrategyFlankCanStart, reinterpret_cast<void*>(&StubFlankCanStart));
	At<UInt32>(kVtblStrategyAdvance) = kStrategyAdvanceCanStart;
	At<UInt32>(kVtblStrategyFlank) = kStrategyFlankCanStart;
	// version 23: Advance's go-on test in the same vtable, and the info block's count of members
	PutJmp(kStrategyAdvanceGoesOn, reinterpret_cast<void*>(&StubAdvanceGoesOn));
	At<UInt32>(kVtblStrategyAdvance + kVirtStrategyGoesOn) = kStrategyAdvanceGoesOn;
	At<int>(g_groupInfo, kInfoCount) = 3;
	{
		// 0x9899A0 starts with the game's bytes (the plugin compares them before it calls the function), then
		// leaves its frame again (mov esp, ebp; pop ebp) and goes on in the stub with the group still in ECX
		UInt8* code = reinterpret_cast<UInt8*>(kGroupSidesMixed);
		memcpy(code, kGroupSidesMixedBytes, sizeof(kGroupSidesMixedBytes));
		const UInt8 leave[] = { 0x8B, 0xE5, 0x5D };
		memcpy(code + sizeof(kGroupSidesMixedBytes), leave, sizeof(leave));
		PutJmp(kGroupSidesMixed + sizeof(kGroupSidesMixedBytes) + sizeof(leave), reinterpret_cast<void*>(&StubSidesMixed));
	}
	At<UInt32>(g_strategy, 0) = kVtblStrategyFlank;
	At<UInt32>(g_strategyAdvance, 0) = kVtblStrategyAdvance;
	At<int>(g_strategyAdvance, kStrategyType) = kStrategyTypeAdvance;
	At<char*>(kStrategyTable + 4 * kStrategyTypeAdvance) = g_strategyAdvance;
	At<char*>(kStrategyTable + 4 * kStrategyTypeFlank) = g_strategy;
	// version 24: what the squad log reads beside version 23's columns, and the HUD's message (it must start as
	// the game's or with a jump at load). The threshold table and the five settings hold the dump's values.
	PutJmp(kQueueUIMessage, reinterpret_cast<void*>(&StubQueueUIMessage));
	{
		const float table[5] = { 1000.f, 2.f, 1.f, 0.5f, 0.f }, settings[5] = { 1000.f, 0.375f, 0.1875f, 0.0375f, 0.f };
		for (int k = 0; k < 5; k++) {
			At<float>(kConfidenceTable + 4 * k) = table[k];
			Setting(kGS_Confidence[k]) = settings[k];
		}
		for (int k = 0; k < kGoalTypes; k++) At<char*>(kGoalTable + 4 * k) = g_goals[k];
		At<char*>(g_plan[0], kPlanGoal) = g_goals[14];        // member 0 kills its target
		At<char*>(g_plan[1], kPlanGoal) = g_goals[0] + 4;     // member 1: a goal that is not in the table
		At<char*>(g_squadCtl[0], kControllerPlan) = g_plan[0];
		At<char*>(g_squadCtl[1], kControllerPlan) = g_plan[1];   // member 2 has no plan
		// member 0 brave and outmatched, member 1 average at the start value, member 2 foolhardy
		const float ratio[3] = { 0.41f, 100.f, 1.5f }, cmod[3] = { 0.f, 0.25f, 0.25f }, str[3] = { 1234.25f, 0.f, 310.5f },
			sbase[3] = { 12.5f, 0.f, 3.25f };
		const UInt8 conf[3] = { 3, 2, 4 }, fst[3] = { 0, 1, 0 };
		for (int i = 0; i < 3; i++) {
			At<float>(g_squadState[i], kStateRatio) = ratio[i];
			At<UInt8>(g_squadState[i], kStateConfidence) = conf[i];
			At<float>(g_squadState[i], kStateConfidenceMod) = cmod[i];
			At<float>(g_squadState[i], kStateStrength) = str[i];
			At<float>(g_squadState[i], kStateStrengthBase) = sbase[i];
			At<UInt8>(g_squadState[i], kStateRatioMode) = fst[i];
		}
		At<float>(g_group, kGroupStrengthOwn) = 2500.25f;
		At<float>(g_group, kGroupStrengthEnemy) = 6100.f;
	}
	// version 25: the ratio gate's code as read from the game, the 120 s, the clock (1000 s), and each state's
	// owner, hit stamp (member 0 and 2 not hit, member 1 hit 50 s ago) and weigh timer
	{
		memcpy(reinterpret_cast<void*>(kRatioGateFrom), kRatioGateBytes, sizeof(kRatioGateBytes));
		At<int>(kSiteRatioGate + 1) = int(kTimeSinceStamp - (kSiteRatioGate + 5));
		PutJmp(kTimeSinceStamp, reinterpret_cast<void*>(&StubTimeSince));
		At<double>(kGateSecondsAt) = 120.0;
		const UInt8 thunk[] = { 0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x34, 0x8B, 0x45, 0x08, 0x89, 0x45, 0xCC };
		memcpy(reinterpret_cast<void*>(kStubGateThunk), thunk, sizeof(thunk));
		PutJmp(kStubGateThunk + sizeof(thunk), reinterpret_cast<void*>(kRatioGateFrom));
		const UInt8 weighed[] = { 0xB8, 0x01, 0x00, 0x00, 0x00, 0x8B, 0xE5, 0x5D, 0xC2, 0x04, 0x00 };
		const UInt8 shut[] = { 0x33, 0xC0, 0x8B, 0xE5, 0x5D, 0xC2, 0x04, 0x00 };
		memcpy(reinterpret_cast<void*>(kRatioGateFrom + sizeof(kRatioGateBytes)), weighed, sizeof(weighed));
		memcpy(reinterpret_cast<void*>(kGateShutAt), shut, sizeof(shut));
		At<float>(kGameClock) = 1000.f;
		const float stamp[3] = { -FLT_MAX, 950.f, -FLT_MAX };
		for (int i = 0; i < 3; i++) {
			At<char*>(g_squadState[i], kStateController) = g_squadCtl[i];
			At<char*>(g_squadCtl[i], kControllerActor) = g_squadActor[i];
			At<float>(g_squadState[i], kStateHitStamp) = stamp[i];
			At<float>(g_squadState[i], kStateWeighTimer + 4) = 5.f;
		}
		At<char*>(g_squadState2b, kStateController) = g_squadCtl[2];
		At<float>(g_squadState2b, kStateHitStamp) = -FLT_MAX;
		At<float>(g_squadState2b, kStateWeighTimer + 4) = 5.f;
		At<char*>(g_planFlee, kPlanGoal) = g_goals[kGoalFlee];
	}
	// version 26: the flight place's function, the code round its two calls and its way out with no place as read
	// from the game, the actor's start reader, and the fake world; the player stands in an exterior cell
	{
		PutJmp(kFleePlace, reinterpret_cast<void*>(&StubFleePlace));
		memcpy(reinterpret_cast<void*>(kFleeEmptyFrom), kFleeEmptyBytes, sizeof(kFleeEmptyBytes));
		memcpy(reinterpret_cast<void*>(kFleeFindFrom), kFleeFindBytes, sizeof(kFleeFindBytes));
		At<int>(kSiteFleePlaceFind + 1) = int(kFleePlace - (kSiteFleePlaceFind + 5));
		memcpy(reinterpret_cast<void*>(kFleeDirectFrom), kFleeDirectBytes, sizeof(kFleeDirectBytes));
		At<int>(kSiteFleePlaceDirect + 1) = int(kFleePlace - (kSiteFleePlaceDirect + 5));
		memcpy(reinterpret_cast<void*>(kActorStartGetter), kActorStartGetterBytes, sizeof(kActorStartGetterBytes));
		At<UInt32>(g_world26, kFormRefId) = 0x00F0000A;
		// version 49: that world is a yard whose parent is 00F0000B, with a cell of its own
		At<UInt8>(g_world26, kFormType) = At<UInt8>(g_worldUp, kFormType) = kFormTypeWorldspace;
		At<UInt32>(g_worldUp, kFormRefId) = 0x00F0000B;
		At<char*>(g_world26, kWorldParent) = g_worldUp;
		At<UInt32>(g_cellUp, kFormRefId) = 0x00F0000F;
		At<char*>(g_cellUp, kCellWorld) = g_worldUp;
		At<UInt32>(g_cellExt, kFormRefId) = 0x00F0000C;
		At<char*>(g_cellExt, kCellWorld) = g_world26;
		At<UInt32>(g_cellExt2, kFormRefId) = 0x00F0000D;
		At<char*>(g_cellExt2, kCellWorld) = g_world26;
		At<UInt32>(g_cellIn, kFormRefId) = 0x00F0000E;
		At<UInt8>(g_cellIn, kCellFlags) = kCellInterior;
		At<char*>(g_player, kRefParentCell) = g_cellExt;
	}
	// version 28: the pair's first bytes, the formula's call with the bytes round it and a ret where the game goes on, the
	// formula, the radius's code with its call of 0x403E20 (that address is this exe's own code: only the call's target is
	// written), fSneakMaxDistance as the copy has it, and the three int settings of the sneak value
	{
		memcpy(reinterpret_cast<void*>(kSightPair), kSightPairBytes, sizeof(kSightPairBytes));
		memcpy(reinterpret_cast<void*>(kSightCallFrom), kSightCallBytes, sizeof(kSightCallBytes));
		At<int>(kSiteSightFormula + 1) = int(kSightFormula - (kSiteSightFormula + 5));
		At<UInt8>(kSiteSightFormula + 8) = 0xC3;
		g_stubSightFn = reinterpret_cast<UInt32>(&StubSightFormula);
		PutJmp(kSightFormula, reinterpret_cast<void*>(&StubSightEntry));
		memcpy(reinterpret_cast<void*>(kSightRadiusAt), kSightRadiusBytes, sizeof(kSightRadiusBytes));
		At<int>(kSiteSightRadiusGet + 1) = int(kSettingValuePtr - (kSiteSightRadiusGet + 5));
		At<UInt32>(kGS_SneakMaxDistance) = 0x01017720;
		Setting(kGS_SneakMaxDistance) = 3066.f;
		At<const char*>(kGS_SneakMaxDistance + kIniName) = g_sneakMaxName;
		At<int>(kGS_SneakLevelBonus + 4) = 5;
		At<int>(kGS_SneakStartBonus + 4) = 50;
		At<int>(kGS_SneakStartBonusLevelPenalty + 4) = 10;
		At<UInt32>(g_npc2, 0) = kVtblCharacter;
		At<UInt32>(g_npc2, kFormRefId) = 0x00104C81;
	}
	// version 37: Set3D's call of 0x56C7D0 and that function as the game has it ([ecx + 0xCC] = [esp + 4]; ret 4), the
	// virtual at +0x10 of NiNode's and BSFadeNode's vtables at their addresses
	{
		static const UInt8 kSetFadeRefCode[] = { 0x8B, 0x44, 0x24, 0x04, 0x89, 0x81, 0xCC, 0x00, 0x00, 0x00, 0xC2, 0x04, 0x00 };
		memcpy(reinterpret_cast<void*>(kStubSetFadeRef), kSetFadeRefCode, sizeof(kSetFadeRefCode));
		At<UInt8>(kStubSet3DSite) = 0xE8;
		At<int>(kStubSet3DSite + 1) = int(kStubSetFadeRef - (kStubSet3DSite + 5));
		At<UInt32>(kStubVtblNiNode + 0x10) = reinterpret_cast<UInt32>(&StubNiNodeAsFade);
		At<UInt32>(kStubVtblFadeNode + 0x10) = reinterpret_cast<UInt32>(&StubFadeNodeAsFade);
	}
	// version 30: the ratio test's first bytes, then out of its frame again (mov esp, ebp; pop ebp) and on in the stub
	// with the state still in ECX; the code round its three calls; the functions F10 reads the game through; the squad's
	// enemy; the base forms; the DataHandler (it lists no plugin yet: the table is read after the first load); the
	// table's file; and StartCombat in xNVSE's table
	{
		UInt8* code = reinterpret_cast<UInt8*>(kRatioTest);
		memcpy(code, kRatioTestStart, sizeof(kRatioTestStart));
		const UInt8 leave[] = { 0x8B, 0xE5, 0x5D };
		memcpy(code + sizeof(kRatioTestStart), leave, sizeof(leave));
		PutJmp(kRatioTest + sizeof(kRatioTestStart) + sizeof(leave), reinterpret_cast<void*>(&StubRatioTest));
		const UInt8* const bytes[kRatioTestSites] = { kRatioTestBytes0, kRatioTestBytes1, kRatioTestBytes2 };
		const size_t sizes[kRatioTestSites] = { sizeof(kRatioTestBytes0), sizeof(kRatioTestBytes1), sizeof(kRatioTestBytes2) };
		for (int i = 0; i < kRatioTestSites; i++) {
			memcpy(reinterpret_cast<void*>(kRatioTestFrom[i]), bytes[i], sizes[i]);
			At<int>(kRatioTestSite[i] + 1) = int(kRatioTest - (kRatioTestSite[i] + 5));
		}
		PutJmp(kStrengthOf, reinterpret_cast<void*>(&StubStrengthOf));
		PutJmp(kStrengthRejects, reinterpret_cast<void*>(&StubStrengthRejects));
		PutJmp(kDetectionLevel, reinterpret_cast<void*>(&StubDetection));
		PutJmp(kGetLevel, reinterpret_cast<void*>(&StubGetLevel));
		PutJmp(kGetExtraByType, reinterpret_cast<void*>(&StubExtraByType));
		g_squadAv = &F10SquadAv;
		g_f10OwnerVtbl[kVirtAvBaseInt / 4] = reinterpret_cast<UInt32>(&StubOwnerBaseInt);
		g_f10OwnerVtbl[kVirtAvInt / 4] = reinterpret_cast<UInt32>(&StubOwnerInt);
		g_f10OwnerVtbl[kVirtAvFloat / 4] = reinterpret_cast<UInt32>(&StubOwnerFloat);
		g_f10FormVtbl[kVirtAvInt / 4] = reinterpret_cast<UInt32>(&StubFormInt);
		for (int i = 0; i < 3; i++) At<UInt32>(g_squadActor[i], kActorAvOwner) = reinterpret_cast<UInt32>(g_f10OwnerVtbl);
		// a rifle with a longest range of 3000 units, in the hands of member 0 and of the enemy (both in high process)
		At<UInt8>(g_f10Gun, kFormType) = kFormTypeWeapon;
		At<UInt8>(g_f10Gun, kWeapType) = 5;
		At<float>(g_f10Gun, kWeapMaxRange) = 3000.f;
		At<char*>(g_f10Info, 8) = g_f10Gun;
		At<char*>(g_f10Proc0, kProcWeaponInfo) = g_f10Info;
		At<char*>(g_f10EnemyProc, kProcWeaponInfo) = g_f10Info;
		At<UInt32>(g_f10Enemy, 0) = reinterpret_cast<UInt32>(g_squadVtbl);   // its virtual +0x428 gives no controller
		At<UInt32>(g_f10Enemy, kFormRefId) = 0x00F00020;
		At<char*>(g_f10Enemy, kActorProcess) = g_f10EnemyProc;
		const UInt32 formIds[5] = { 0x00174084, 0x001689CF, 0x00123456, 0x1B000801, 0xFF000B01 };
		for (int b = 0; b < 5; b++) {
			At<UInt8>(g_f10Base[b], kFormType) = b == 2 ? kFormTypeCreature : kFormTypeNpc;
			At<UInt32>(g_f10Base[b], kFormRefId) = formIds[b];
			At<UInt32>(g_f10Base[b], kBaseAvComponent) = reinterpret_cast<UInt32>(g_f10FormVtbl);
		}
		At<UInt8>(g_f10Base[2], kCreaType) = 6;
		At<char*>(g_f10Extra, kExtraLcPlaced) = g_f10Base[3];
		At<char*>(g_f10Extra, kExtraLcPicked) = g_f10Base[1];
		strcpy_s(g_f10Mod[0] + kModName, 64, "FalloutNV.esm");
		strcpy_s(g_f10Mod[1] + kModName, 64, "Stub.esp");
		At<UInt8>(g_f10Mod[1], kModIndex) = 0x1B;
		At<char*>(g_f10Dh, kDhMods) = g_f10Mod[0];
		At<char*>(g_f10Dh, kDhMods + 4) = g_f10Mod[1];
		At<char*>(kDataHandlerPtr) = g_f10Dh;
		FILE* table = nullptr;
		fopen_s(&table, (g_dir + "Data\\NVSE\\Plugins\\NVCombat_F10.txt").c_str(), "wb");
		if (table) {
			fwrite(g_f10TableText, 1, sizeof(g_f10TableText) - 1, table);
			fclose(table);
		}
		// version 34: the rivals' table beside it; the form map with the player (0x14), GameDaysPassed (0x39, day 10) and the
		// band's two NPC bases (001689CF is F10's picked entry); the first bytes of the game's lookup
		table = nullptr;
		fopen_s(&table, (g_dir + "Data\\NVSE\\Plugins\\NVCombat_Rivals.txt").c_str(), "wb");
		if (table) {
			fwrite(g_rvTableText, 1, sizeof(g_rvTableText) - 1, table);
			fclose(table);
		}
		At<UInt32>(g_rvMap, kFormMapBuckets) = kRvBuckets;
		At<RvMapEntry**>(g_rvMap, kFormMapArray) = g_rvBucket;
		At<char*>(kFormMapPtr) = g_rvMap;
		// version 38: the engine's own bytes, as in a game without Stewie's inline (M2); the part is ready all the same
		memcpy(reinterpret_cast<void*>(kLookupFormById), kLookupFormByIdEngine, sizeof(kLookupFormByIdEngine));
		At<UInt32>(g_rvDays, kFormRefId) = kGameDaysPassedId;
		At<float>(g_rvDays, kGlobalValue) = 10.f;
		At<UInt8>(g_rvBase2, kFormType) = kFormTypeNpc;
		At<UInt32>(g_rvBase2, kFormRefId) = 0x001689D0;
		MapPut(kPlayerRefId, g_player);
		MapPut(kGameDaysPassedId, g_rvDays);
		MapPut(0x001689CF, g_f10Base[1]);
		MapPut(0x001689D0, g_rvBase2);
		MapPut(0x00174084, g_f10Base[0]);   // version 47: the ncr band's base
		MapPut(0x00F0000A, g_world26);      // version 49
		MapPut(0x00F0000B, g_worldUp);
		At<const char*>(g_cmdStartCombat, 0) = g_cmdStartCombatName;
		At<UInt32>(g_cmdStartCombat, kCmdExecute) = kStartCombatExecute;
		PutJmp(kStartCombatExecute, reinterpret_cast<void*>(&StubStartCombat));
		// the Character vtable's +0x428, for a member the test turns into a Character (StartCombat's hook takes only
		// references with the Character or the Creature vtable)
		At<UInt32>(kVtblCharacter + kVirtCombatController) = reinterpret_cast<UInt32>(&StubGetController);
		// version 33: the code round the two cost calls (their call targets are 0x979E40 as the bytes stand) and the base
		// cost's way on into the stub
		memcpy(reinterpret_cast<void*>(kCostFrom[0]), kCostBytes0, sizeof(kCostBytes0));
		memcpy(reinterpret_cast<void*>(kCostFrom[1]), kCostBytes1, sizeof(kCostBytes1));
		PutJmp(kActionBaseCost, reinterpret_cast<void*>(&StubBaseCost));
		// version 42: the blow's two cost calls (likewise 0x979E40) and the range's two calls with the function's stub
		memcpy(reinterpret_cast<void*>(kMeleeCostFrom[0]), kMeleeCostBytes0, sizeof(kMeleeCostBytes0));
		memcpy(reinterpret_cast<void*>(kMeleeCostFrom[1]), kMeleeCostBytes1, sizeof(kMeleeCostBytes1));
		// version 43: the grenade attacks' three cost calls, likewise
		memcpy(reinterpret_cast<void*>(kThrownCostFrom[0]), kThrownCostBytes0, sizeof(kThrownCostBytes0));
		memcpy(reinterpret_cast<void*>(kThrownCostFrom[1]), kThrownCostBytes1, sizeof(kThrownCostBytes1));
		memcpy(reinterpret_cast<void*>(kThrownCostFrom[2]), kThrownCostBytes2, sizeof(kThrownCostBytes2));
		memcpy(reinterpret_cast<void*>(kRangeFrom[0]), kRangeBytes0, sizeof(kRangeBytes0));
		memcpy(reinterpret_cast<void*>(kRangeFrom[1]), kRangeBytes1, sizeof(kRangeBytes1));
		PutJmp(kWeaponRange, reinterpret_cast<void*>(&StubRange));
		// version 44: the first bytes of the ground's three functions, what gives their stack back (the height's first bytes end
		// inside "fstp dword ptr [esp]", whose last two bytes come first), and the way on into the stubs
		const UInt8 viewLeave[] = { 0x5D, 0x8B, 0xE3, 0x5B }, heightLeave[] = { 0x1C, 0x24, 0x8B, 0xE5, 0x5D },
			coverLeave[] = { 0x8B, 0xE5, 0x5D };
		auto entry = [](UInt32 at, const UInt8* first, const UInt8* leave, UInt32 size, void* stub) {
			memcpy(reinterpret_cast<void*>(at), first, 16);
			memcpy(reinterpret_cast<void*>(at + 16), leave, size);
			PutJmp(at + 16 + size, stub);
		};
		entry(kViewTest, kViewTestBytes, viewLeave, sizeof(viewLeave), reinterpret_cast<void*>(&StubViewTest));
		entry(kTerrainHeight, kTerrainHeightBytes, heightLeave, sizeof(heightLeave), reinterpret_cast<void*>(&StubTerrainHeight));
		entry(kCoverSearch, kCoverSearchBytes, coverLeave, sizeof(coverLeave), reinterpret_cast<void*>(&StubCoverSearch));
		// version 48: the Hide action's execute function and its word in the vtable
		entry(kHideExecute, kHideExecuteBytes, coverLeave, sizeof(coverLeave), reinterpret_cast<void*>(&StubHideExecute));
		At<UInt32>(kSlotHideExecute) = kHideExecute;
		// version 49: the first bytes of the disable list's function, what gives their stack back, and the way on into the stub
		memcpy(reinterpret_cast<void*>(kDisableListAdd), kDisableListAddBytes, sizeof(kDisableListAddBytes));
		memcpy(reinterpret_cast<void*>(kDisableListAdd + 10), coverLeave, sizeof(coverLeave));
		PutJmp(kDisableListAdd + 13, reinterpret_cast<void*>(&StubDisableListAdd));
		// version 45: the code round the two calls, the setter and the getter, all as read (they run)
		const UInt8 item90[] = { 0x55, 0x8B, 0xEC, 0x51, 0x89, 0x4D, 0xFC, 0x8B, 0x45, 0xFC, 0x8B, 0x80, 0x90, 0x00, 0x00, 0x00,
			0x8B, 0xE5, 0x5D, 0xC3 };
		memcpy(reinterpret_cast<void*>(kCoverFindFrom), kCoverFindBytes, sizeof(kCoverFindBytes));
		memcpy(reinterpret_cast<void*>(kRoleFrom), kRoleBytes, sizeof(kRoleBytes));
		memcpy(reinterpret_cast<void*>(kWorldSet), kWorldSetBytes, sizeof(kWorldSetBytes));
		memcpy(reinterpret_cast<void*>(kStateItem90), item90, sizeof(item90));
		At<char*>(kTesObject) = g_tes;
		At<char*>(g_tes, kTesGrid) = g_grid44;
		At<int>(g_grid44, kGridSize) = 5;
		At<char**>(g_grid44, kGridCells) = g_cells44;
		for (char*& cell : g_cells44) cell = g_cellExt;
		At<UInt8>(g_cellExt, kCellState) = 6;
		At<char*>(g_cellExt, kCellLand) = g_land44;
		At<char*>(g_land44, kLandData) = g_land44;
	}
	// version 31: the rumble function's first bytes and its way on into the stub; the call places (all but 0x78FC36, which
	// stays no-ops until after the patch) and a place no kind names
	{
		UInt8* code = reinterpret_cast<UInt8*>(kRumbleFn);
		memcpy(code, kRumbleEntryBytes, sizeof(kRumbleEntryBytes));
		const UInt8 leave[] = { 0x8B, 0xE5, 0x5D };
		memcpy(code + sizeof(kRumbleEntryBytes), leave, sizeof(leave));
		PutJmp(kRumbleFn + sizeof(kRumbleEntryBytes) + sizeof(leave), reinterpret_cast<void*>(&StubRumble));
		for (int i = 0; i < rumble::kCalls; i++)
			if (rumble::kCallSites[i] != kRumbleLateSite) PutRumbleCall(rumble::kCallSites[i]);
		memset(reinterpret_cast<void*>(kRumbleLateSite), 0x90, 6);
		PutRumbleCall(kRumbleOtherSite);
		// version 32: the input object's pointer, the ECX of the plugin's own death rumble
		At<char*>(kInputObjectPtr) = g_rumbleInput;
	}

	// ---- load
	WriteIni(off, aimOff, "bLog = 1");
	WriteMenu("fDistance = 120.000000");   // version 51: one slider's key is there, the switch and six are not
	HMODULE dll = LoadLibraryA((g_dir + "..\\NVCombat.dll").c_str());
	if (!dll) { printf("FAIL cannot load ..\\NVCombat.dll (error %lu)\n", GetLastError()); return 1; }
	typedef bool (*Query_t)(const NVSEInterface*, PluginInfo*);
	typedef bool (*Load_t)(const NVSEInterface*);
	Query_t query = reinterpret_cast<Query_t>(GetProcAddress(dll, "NVSEPlugin_Query"));
	Load_t load = reinterpret_cast<Load_t>(GetProcAddress(dll, "NVSEPlugin_Load"));
	Check("both exports found", query && load);
	if (!query || !load) return 1;
	NVSEInterface nvse = { 0x06040090, kRuntime_1_4_0_525, 0, 0, nullptr, reinterpret_cast<void*>(&RvSetOpcodeBase),
		QueryInterface, GetPluginHandle };
	PluginInfo info = {};
	Check("query accepts runtime 1.4.0.525", query(&nvse, &info) && info.infoVersion == 1 && !strcmp(info.name, "NVCombat"));
	NVSEInterface other = nvse;
	other.runtimeVersion = 0x040020C0;
	Check("query refuses another runtime", !query(&other, &info));
	other = nvse;
	other.isEditor = 1;
	Check("query refuses the editor", !query(&other, &info));

	QueryPerformanceFrequency(&g_freq);
	QueryPerformanceCounter(&g_t0);
	Check("load returns true", load(&nvse));
	Check("listener registered", g_handler != nullptr);
	UInt32 hookA = kSiteWorldFov + 5 + At<int>(kSiteWorldFov + 1);
	Check("world FOV site patched", hookA != kSetCameraFOV);
	Check("rotation site patched", kSiteRotate + 5 + At<int>(kSiteRotate + 1) != kSetLocalRotate);
	Check("viewmodel FOV site left alone", kSiteViewmodelFov + 5 + At<int>(kSiteViewmodelFov + 1) == kSetCameraFOV);
	Check("position site left alone", kSiteTranslate + 5 + At<int>(kSiteTranslate + 1) == kSetLocalTranslate);
	Check("walk and run formula sites patched", kSiteWalkFormula + 5 + At<int>(kSiteWalkFormula + 1) != kWalkFormula &&
		kSiteRunFormula + 5 + At<int>(kSiteRunFormula + 1) != kRunFormula);
	{
		int patched = 0;
		for (int i = 0; i < kPickCount; i++) patched += kPickSites[i] + 5 + At<int>(kPickSites[i] + 1) != kPickAnimations;
		for (int i = 0; i < kSpeedReadCount; i++)
			patched += kSpeedReadSites[i] + 5 + At<int>(kSpeedReadSites[i] + 1) != (kSpeedReadIsRun[i] ? kGetRunSpeed : kGetWalkSpeed);
		Check("PickAnimations calls and speed reads patched", patched == kPickCount + kSpeedReadCount);
	}
	// version 13: the call of the look heading inside the turn by an angle is the plugin's; with [Turn] off
	// (and for a seated rotation the plugin did not write) the function does what the game's does
	{
		const UInt8* site = reinterpret_cast<const UInt8*>(kSiteTurnByLook);
		Check("turn by an angle: the look heading's call is patched (a call and three no-ops)", site[0] == 0xE8 &&
			site[5] == 0x90 && site[6] == 0x90 && site[7] == 0x90 && memcmp(site, kTurnByLookBytes, 8) != 0);
		Check("turn by an angle: nothing else in the function changed",
			memcmp(reinterpret_cast<void*>(kTurnByAngle), kTurnByCode, kSiteTurnByLook - kTurnByAngle) == 0 &&
			memcmp(reinterpret_cast<void*>(kSiteTurnByLook + 8), kTurnByCode + (kSiteTurnByLook + 8 - kTurnByAngle),
				sizeof(kTurnByCode) - (kSiteTurnByLook + 8 - kTurnByAngle)) == 0);
		float& h = At<float>(g_player, kRefHeading);
		float& s = At<float>(g_player, kPcSeatedRotation);
		float h0 = h;
		h = 1.f;
		s = 0.25f;
		EngineTurnBy(g_player, 0.5f);
		Near("turn by an angle, [Turn] off: look heading plus the angle, as the game's", h, 1.75, 0.00001);
		Check("turn by an angle: the seated rotation is left alone, the look heading got its argument", s == 0.25f &&
			g_lookHeadingCalls == 1 && g_lookArgWrong == 0);
		h = 6.2f;
		s = 0.f;
		EngineTurnBy(g_player, 0.2f);
		Near("turn by an angle past north: the setter brings the heading into 0 to 2 pi", h, 6.4 - 6.2831853, 0.00001);
		// another actor: its own look heading, untouched
		At<UInt32>(kVtblCharacter + kVirtLookHeading) = kLookHeadingFn;
		At<UInt32>(kVtblCharacter + kVirtSetRotation) = kActorSetRotation;
		At<float>(g_npc, kRefHeading) = 2.f;
		EngineTurnBy(g_npc, 0.5f);
		Near("turn by an angle, another actor: turned by the angle", At<float>(g_npc, kRefHeading), 2.5, 0.00001);
		h = h0;
	}
	// version 14: the player's talk function calls the plugin where it called the actor's part; with [Turn]
	// off, and whenever the plugin does not hold the view, a talk keeps the seated rotation and gives it back
	// as the game's does
	{
		Check("talk: the call of the actor's part is patched", At<UInt8>(kSiteTalkActor) == 0xE8 &&
			kSiteTalkActor + 5 + At<int>(kSiteTalkActor + 1) != kActorTalk);
		Check("talk: nothing else in the function changed",
			memcmp(reinterpret_cast<void*>(kPlayerTalk), kTalkCode, kSiteTalkActor + 1 - kPlayerTalk) == 0 &&
			memcmp(reinterpret_cast<void*>(kSiteTalkActor + 5), kTalkCode + (kSiteTalkActor + 5 - kPlayerTalk),
				sizeof(kTalkCode) - (kSiteTalkActor + 5 - kPlayerTalk)) == 0);
		float& s = At<float>(g_player, kPcSeatedRotation);
		float& kept = At<float>(kTalkSeatKept);
		s = 0.25f;
		EngineTalk(true);
		Check("talk start, [Turn] off: the seated rotation is kept and the actor's part runs, as the game's", s == 0.25f &&
			kept == 0.25f && g_talkResets == 1 && g_actorTalks == 1 && g_actorTalkArg == 1);
		s = 0.9f;
		EngineTalk(false);
		Check("talk end, [Turn] off: the kept value is written back, as the game's", s == 0.25f && kept == 0.25f &&
			g_talkResets == 2 && g_actorTalks == 2 && g_actorTalkArg == 0);
		s = 0.f;
		kept = 0.f;
	}
	// version 15: the furniture's activation calls the plugin where it called the clearing of the seated
	// rotation; with [Turn] off, and whenever the plugin does not hold the view, the field is cleared as the
	// game's does and nothing else is touched
	{
		Check("seat: the call of the clearing is patched", At<UInt8>(kSiteSeatZero) == 0xE8 &&
			kSiteSeatZero + 5 + At<int>(kSiteSeatZero + 1) != kSeatZero);
		Check("seat: the clearing itself is the game's bytes",
			memcmp(reinterpret_cast<void*>(kSeatZero), kSeatZeroCode, sizeof(kSeatZeroCode)) == 0);
		float& h = At<float>(g_player, kRefHeading);
		float& s = At<float>(g_player, kPcSeatedRotation);
		float h0 = h;
		int calls = g_setRotation;
		h = 1.f;
		s = 0.25f;
		EngineSeat();
		Check("seat taken, [Turn] off: the seated rotation is cleared and the heading is left alone, as the game's",
			s == 0.f && h == 1.f && g_setRotation == calls);
		h = h0;
	}
	Check("mover entry left alone until all plugins have loaded", At<UInt32>(kVtblPlayerMover + kVirtSetMovementFlags) == kMoverFn);
	// version 21: the three squad calls are the plugin's from the load on; the engine's setting does not exist
	// before the exe's own start-up code, which runs after the load and builds it as 1
	Check("squad: the strategy update's call and the two start tests' reads are patched",
		kSiteGroupUpdateStrategy + 5 + At<int>(kSiteGroupUpdateStrategy + 1) != kGroupUpdateStrategy &&
		kSiteFlankMaxDetection + 5 + At<int>(kSiteFlankMaxDetection + 1) != kGroupInfoMaxDetection &&
		kSiteAmbushMaxDetection + 5 + At<int>(kSiteAmbushMaxDetection + 1) != kGroupInfoMaxDetection);
	Check("squad: nothing is written at the setting's address at load", At<UInt32>(kIniNoGroupStrategies + kIniValue) == 0);
	// version 28: the formula's call is the plugin's from the load on; the radius's address bytes name the plugin's
	// object, which holds the game's value; the code round both is the game's
	{
		UInt32 obj = At<UInt32>(kSightRadiusAt + 1);
		Check("sight: the formula's call is patched", At<UInt8>(kSiteSightFormula) == 0xE8 &&
			kSiteSightFormula + 5 + At<int>(kSiteSightFormula + 1) != kSightFormula);
		Check("sight: the radius's address bytes name another object than fSneakMaxDistance", obj != kGS_SneakMaxDistance &&
			At<UInt8>(kSightRadiusAt) == 0xB9);
		Check("sight: the plugin's object is a copy: the setting's vtable and name, the game's value",
			At<UInt32>(obj) == 0x01017720 && At<const char*>(obj + kIniName) == g_sneakMaxName && RadiusRead() == 3066.f);
		Check("sight: nothing else round the two places changed",
			BytesEqualSkipping(kSightCallFrom, kSightCallBytes, sizeof(kSightCallBytes), kSiteSightFormula) &&
			memcmp(reinterpret_cast<void*>(kSightPair), kSightPairBytes, sizeof(kSightPairBytes)) == 0 &&
			BytesEqualSkipping(kSightRadiusAt + 5, kSightRadiusBytes + 5, sizeof(kSightRadiusBytes) - 5, kSiteSightRadiusGet) &&
			kSiteSightRadiusGet + 5 + At<int>(kSiteSightRadiusGet + 1) == kSettingValuePtr &&
			Setting(kGS_SneakMaxDistance) == 3066.f);
	}
	// version 31: with no [Rumble] section the rumble function and its call places are the game's, and a call reaches the
	// function as the game made it
	{
		bool places = true;
		for (int i = 0; i < rumble::kCalls; i++)
			if (rumble::kCallSites[i] != kRumbleLateSite)
				places = places && At<UInt8>(rumble::kCallSites[i]) == 0xE8 &&
					rumble::kCallSites[i] + 5 + At<int>(rumble::kCallSites[i] + 1) == kRumbleFn;
		Check("rumble, no [Rumble] section: the function's first nine bytes and the call places are not touched",
			memcmp(reinterpret_cast<void*>(kRumbleFn), kRumbleEntryBytes, sizeof(kRumbleEntryBytes)) == 0 && places);
		RumbleCall c = Rumble(rumble::kCallSites[7], 0.75f, 0.75f, 300);
		Check("rumble, no [Rumble] section: a struck call reaches the game's function with its seven arguments, ECX and ESP as "
			"they came", c.arrived && c.allSame && c.ecxOk && c.espOk);
		std::string log = ReadAll(g_dir + "NVCombat.log");
		Check("rumble, no [Rumble] section: NVCombat.log names no patch of the rumble function",
			Count(log, "[Rumble] installed") == 0 && Count(log, "the rumble function (0xA255B0)") == 0);
	}
	// version 37: with no [Fix] section the guard at Set3D is on: a plain NiNode is skipped and logged, a BSFadeNode gets the
	// reference by the game's function. The hook is called as the site calls it (thiscall, the reference on the stack).
	{
		const UInt32 hookAt = kStubSet3DSite + 5 + At<int>(kStubSet3DSite + 1);
		Check("set3d guard: the call at 0x570D97 is patched, the function at 0x56C7D0 is the game's bytes",
			At<UInt8>(kStubSet3DSite) == 0xE8 && hookAt != kStubSetFadeRef && At<UInt8>(kStubSetFadeRef) == 0x8B);
		typedef void(__thiscall* Site_t)(void* node, void* ref);
		static UInt32 ni[0x110 / 4], fade[0x110 / 4], ref[0x30 / 4], base[0x20 / 4];
		ni[0] = 0x82C76948;   // the heap block's header before the node
		ni[1] = 0x000000AC;
		ni[2] = kStubVtblNiNode;
		ni[2 + 0xCC / 4] = 0x0102F55C;
		fade[2] = kStubVtblFadeNode;
		ref[kFormRefId / 4] = 0xFF0023E5;
		ref[0x08 / 4] = 0x00200508;
		ref[kRefBaseForm / 4] = reinterpret_cast<UInt32>(base);
		base[kFormRefId / 4] = 0x0000003B;
		reinterpret_cast<UInt8*>(base)[kFormType] = 0x20;
		reinterpret_cast<Site_t>(hookAt)(&ni[2], ref);
		reinterpret_cast<Site_t>(hookAt)(&fade[2], ref);
		Check("set3d guard: a plain node keeps its +0xCC, a BSFadeNode's +0xCC holds the reference",
			ni[2 + 0xCC / 4] == 0x0102F55C && fade[2 + 0xCC / 4] == reinterpret_cast<UInt32>(ref));
		std::string log = ReadAll(g_dir + "NVCombat.log");
		Check("set3d guard: the site line, the install line and the settings line",
			Count(log, "site 0x00570D97 (Set3D's store of the reference in its root node): owned by the game (0x0056C7D0); "
			"patched") == 1 && Count(log, "set3d guard: installed, a plain node is skipped; bSet3DGuard 1, iSet3DGuardLog 32") == 1 &&
			Count(log, "settings: set3d guard 1 (iSet3DGuardLog 32; the call at 0x00570D97 is patched after this first read)") == 1);
		char want[160];
		_snprintf_s(want, sizeof(want), _TRUNCATE, "set3d guard: ref FF0023E5 at 0x%08X flags 00200508, base 0000003B type 20, "
			"node 0x%08X vtable 0109B5AC, block 82C76948 000000AC, behind ", reinterpret_cast<UInt32>(ref),
			reinterpret_cast<UInt32>(&ni[2]));
		Check("set3d guard: one line for the plain node, in the form the sitting reads", Count(log, want) == 1 &&
			Count(log, "set3d guard: ref ") == 1 && Count(log, ", case 1") == 1);
	}
	// version 22: Advance's start test is the plugin's from the load on, by its vtable entry; Flank's is only called
	Check("squad order: Advance's vtable entry is replaced at load, Flank's is left as the game's",
		At<UInt32>(kVtblStrategyAdvance) != kStrategyAdvanceCanStart && At<UInt32>(kVtblStrategyFlank) == kStrategyFlankCanStart);
	// version 23: so is Advance's go-on test; the entry between the two (the start itself) is left as it was
	Check("squad order: the go-on entry of Advance's vtable is replaced at load, the entry before it is not touched",
		At<UInt32>(kVtblStrategyAdvance + kVirtStrategyGoesOn) != kStrategyAdvanceGoesOn && At<UInt32>(kVtblStrategyAdvance + 4) == 0);
	{
		// before the game's start is over the setting is not there: the guard does not act
		At<char*>(g_squadActor[0], kStubActorController) = nullptr;
		int before = g_groupUpdates;
		g_siteGroupUpdate(g_group, nullptr);
		At<char*>(g_squadActor[0], kStubActorController) = g_squadCtl[0];
		Check("the guard does not act before the engine's setting is found", g_groupUpdates == before + 1);
	}
	At<UInt32>(kIniNoGroupStrategies) = 0x01017720;
	At<UInt32>(kIniNoGroupStrategies + kIniValue) = 1;
	At<const char*>(kIniNoGroupStrategies + kIniName) = g_iniNoStrategiesName;
	Message(18);   // kMessage_DeferredInit
	{
		// version 51: the keys the menu's file lacks are written with the values of now; the switch is off, so every check
		// below that says nothing of the sliders runs with them off
		const std::string menu = g_dir + "Data\\NVSE\\Plugins\\nvse_stewie_tweaks.ini";
		auto value = [&](const char* section, const char* key) {
			char text[64] = "";
			GetPrivateProfileStringA(section, key, "none", text, sizeof(text), menu.c_str());
			return std::string(text);
		};
		Check("menu: the missing keys are written at the start, the one that is there stays", value("NVCombat Camera", "bEnable") == "0" &&
			value("NVCombat Camera", "fDistance") == "120.000000" && value("NVCombat Camera", "fDrawnDistance") == "-15.000000" &&
			value("NVCombat Camera", "fStrength") == "1.000000" && value("NVCombat Camera", "fFOV") == "65.000000" &&
			value("NVCombat Camera", "fFirstFOV") == "75.000000" && value("NVCombat Camera", "fSide") == "38.000000" &&
			value("NVCombat Camera", "fHeight") == "-15.000000");
		Check("menu: the other sections of the file are left alone", value("Tweaks", "bMultiINISupport") == "1" &&
			value("VATS", "fDistance") == "77");
		Check("menu: one line for the keys written", Count(ReadAll(g_dir + "NVCombat.log"),
			"menu sliders: 7 missing keys written into [NVCombat Camera]") == 1);
	}
	// version 30: from here on the DataHandler lists its two plugins, so F10's table is read at the first load message
	At<UInt32>(g_f10Dh, kDhModCount) = 2;
	Check("mover entry replaced after all plugins have loaded", At<UInt32>(kVtblPlayerMover + kVirtSetMovementFlags) != kMoverFn);
	Check("squad: with no [Squad] section the engine's setting stays as the exe built it, 1",
		At<UInt32>(kIniNoGroupStrategies + kIniValue) == 1);

	if (g_partCore) {   // version 49: to the squad block; its lines are not set in
	// ---- movement with no [Move] section and no movement log: every hook passes on unchanged
	{
		Near("layer off: walk holstered is the engine's", WalkOf(g_player, g_weapon, true), 84.7, 0.001);
		Near("layer off: walk with the pistol out", WalkOf(g_player, g_weapon, false), 77.0, 0.001);
		Near("layer off: walk with the rifle out", WalkOf(g_player, g_rifle, false), 69.3, 0.001);
		Near("layer off: run holstered", RunOf(g_player, g_weapon, true), 338.8, 0.001);
		Near("layer off: sneak run with the rifle out", RunOf(g_player, g_rifle, false, true), 69.3 * 4 * 0.57, 0.001);
		Check("layer off: one formula call per speed asked", g_formulaCalls == 5);
		g_word = 0x0201;
		Frames(2);
		Check("the movement word reaches the mover through the hook", At<UInt32>(g_mover, kPlayerMoverWord) == 0x0201 && g_moverRan == 2);
		Check("PickAnimations still runs through its hook", g_pickRan == 2);
		Near("a speed read returns the engine's value", g_lastRead, 338.8, 0.0001);
		g_word = 0;
		g_fovCalls = 0;
	}

	// ---- stage 0: nothing changes
	Frames(40);
	Check("stage 0: the engine's FOV passes unchanged", g_lastFov == 75.f && g_fovCalls == 80);
	Near("stage 0: camera where the engine put it", BehindEye(), 150.0, 0.001);
	Check("stage 0: settings untouched", At<float>(kChaseDistance) == 150.f && Setting(kGS_VanityModeWheelMax) == 600.f &&
		Setting(kGS_OverShoulderPosX) == 0.f && Setting(kGS_AutoAimMaxDegrees3rdPerson) == 10.f);
	At<UInt8>(g_process, kProcAiming) = 1;
	At<UInt8>(g_process, kProcWeaponOut) = 1;
	g_engineFov = 65.f;
	Frames(20);
	Check("stage 0, engine aiming: FOV passes unchanged", g_lastFov == 65.f);
	Near("stage 0, engine aiming: camera not moved", BehindEye(), 150.0, 0.001);
	At<UInt8>(g_process, kProcAiming) = 0;
	g_engineFov = 75.f;

	// ---- probe FOV (question 5) and probe write (question 4)
	WriteIni(off, aimOff, "bLog = 1\r\nbProbeFov = 1");
	Frames(45);
	Near("probe FOV: 65 passed while [Camera] is off", g_lastFov, 65.0, 0.001);
	Check("probe FOV: settings untouched", At<float>(kChaseDistance) == 150.f && Setting(kGS_VanityModeWheelMax) == 600.f);
	WriteIni(off, aimOff, "bLog = 1\r\niProbeWrite = 1");
	Frames(45);
	Check("probe write 1: chase distance and wheel settings written", At<float>(kChaseDistance) == 215.f &&
		Setting(kGS_VanityModeWheelMax) == 215.f && Setting(kGS_VanityModeWheelMin) == 214.f &&
		Setting(kGS_VanityModeForceDefault) == 215.f && Setting(kGS_ChaseCameraMax) == 215.f);
	Check("probe write 1: side, height and shot limit untouched", Setting(kGS_OverShoulderPosX) == 0.f &&
		Setting(kGS_AutoAimMaxDegrees3rdPerson) == 10.f);
	At<float>(kChaseDistance) = 170.f;
	Frames(45);
	Check("probe write is done once", At<float>(kChaseDistance) == 170.f);
	Setting(kGS_AutoAimMaxDegrees3rdPerson) = 33.f;   // as if written from elsewhere; with [Camera] off the plugin leaves it
	Frames(2);
	Check("[Camera] off: a shot limit from elsewhere stays", Setting(kGS_AutoAimMaxDegrees3rdPerson) == 33.f);
	WriteIni(off, aimOff, "bLog = 1\r\niProbeWrite = 9");
	Frames(45);
	Check("probe write 9: the first values are back", At<float>(kChaseDistance) == 150.f &&
		Setting(kGS_VanityModeWheelMax) == 600.f && Setting(kGS_VanityModeWheelMin) == 20.f &&
		Setting(kGS_VanityModeForceDefault) == 300.f && Setting(kGS_ChaseCameraMax) == 200.f &&
		Setting(kGS_AutoAimMaxDegrees3rdPerson) == 10.f);

	// ---- stage 1: rest camera
	WriteIni(on, aimOff, "bLog = 1");
	Frames(45);
	Near("stage 1: third-person FOV", g_lastFov, 65.0, 0.001);
	Near("stage 1: player FOV field holds our value during the call", g_fieldDuringCall, 65.0, 0.001);
	Near("stage 1: player FOV field is the engine's again after the call", At<float>(g_player, kPcWorldFov), 75.0, 0.0);
	Near("stage 1: scene camera FOV", At<float>(g_graph, kGraphFov), 65.0, 0.001);
	Check("stage 1: rest settings written", Setting(kGS_OverShoulderPosX) == 38.f && Setting(kGS_OverShoulderPosZ) == -15.f &&
		Setting(kGS_VanityModeWheelMax) == 215.f && Setting(kGS_VanityModeWheelMin) == 214.f &&
		Setting(kGS_VanityModeForceDefault) == 215.f && Setting(kGS_ChaseCameraMax) == 215.f);
	Near("stage 1: the shot limit is the built-in 60 degrees", Setting(kGS_AutoAimMaxDegrees3rdPerson), 60.0, 0.0);
	Near("stage 1: chase distance", At<float>(kChaseDistance), 215.0, 0.0);
	Near("stage 1: camera at the rest distance", BehindEye(), 215.0, 0.001);
	At<float>(kChaseDistance) = 400.f;
	Frames(2);
	Near("stage 1: a changed chase distance is written again", At<float>(kChaseDistance), 215.0, 0.0);
	g_engineFov = 65.f;   // an engine zoom the plugin does not own (aim layer off)
	Frames(3);
	Near("stage 1: an engine zoom keeps its ratio", g_lastFov, 65.0 * 65.0 / 75.0, 0.001);
	g_engineFov = 75.f;

	// View switch by the key, as measured in the game at 60 fps and chase distance 215: the wanted view
	// changes, the engine moves the camera about 70 units a frame for 3 frames, then the view flag follows.
	// The FOV follows the camera of the frame before and is exact in the first frame of the new view.
	At<UInt8>(g_player, kPcWantThird) = 0;
	g_move = 143.f;
	Frame();
	Near("to first person, move frame 1: still the rest FOV", g_lastFov, 65.0, 0.001);
	g_move = 72.f;
	Frame();
	Near("to first person, move frame 2: FOV from the camera at 143", g_lastFov, 67.61, 0.02);
	g_move = 0.f;
	Frame();
	Near("to first person, move frame 3: FOV from the camera at 72", g_lastFov, 72.39, 0.02);
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 0;
	Frame();
	Near("first person, first frame: the player's FOV", g_lastFov, 75.0, 0.001);
	Frames(6);
	Near("first person: the player's FOV", g_lastFov, 75.0, 0.001);
	At<float>(kChaseDistance) = 90.f;
	Frames(2);
	Near("first person: the chase distance is the engine's", At<float>(kChaseDistance), 90.0, 0.0);
	At<float>(kChaseDistance) = 215.f;   // what the engine keeps in first person after a switch by the key
	At<UInt8>(g_player, kPcWantThird) = 1;
	g_move = 72.f;
	Frame();
	Near("to third person, move frame 1: still the player's FOV", g_lastFov, 75.0, 0.001);
	g_move = 143.f;
	Frame();
	Near("to third person, move frame 2: FOV from the camera at 72", g_lastFov, 72.39, 0.02);
	g_move = 215.f;
	Frame();
	Near("to third person, move frame 3: FOV from the camera at 143", g_lastFov, 67.61, 0.02);
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 1;
	Frame();
	Near("third person, first frame: the rest FOV", g_lastFov, 65.0, 0.001);
	Frames(6);
	Near("back in third person: FOV", g_lastFov, 65.0, 0.001);
	// The same switch from the chase distance a load leaves (53): the move is one frame, so the FOV cuts.
	At<UInt8>(g_player, kPcWantThird) = 0;
	g_move = 0.f;
	Frame();
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 0;
	Frame();
	Near("one-frame move to first person: the player's FOV", g_lastFov, 75.0, 0.001);
	At<float>(kChaseDistance) = 53.f;
	At<UInt8>(g_player, kPcWantThird) = 1;
	g_move = 53.f;
	Frame();
	Near("one-frame move to third person, move frame: the player's FOV", g_lastFov, 75.0, 0.001);
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 1;
	Frame();
	Near("one-frame move to third person, first frame: the rest FOV", g_lastFov, 65.0, 0.001);
	Frames(2);
	// dialogue: the engine cuts to first person in one frame
	At<UInt8>(g_player, kPcThird) = 0;
	At<UInt8>(g_player, kPcWantThird) = 0;
	At<UInt8>(kMenuVisible + kMenuDialog) = 1;
	Frame();
	Near("dialogue cut: FOV jumps to the engine's", g_lastFov, 75.0, 0.001);
	At<UInt8>(kMenuVisible + kMenuDialog) = 0;
	At<UInt8>(g_player, kPcWantThird) = 1;
	Frame();
	At<UInt8>(g_player, kPcThird) = 1;
	Frame();
	Near("dialogue end: FOV jumps back", g_lastFov, 65.0, 0.001);
	// The Pip-Boy in third person, as recorded on 2026-11-24 (viewkey3/item4-rows.txt): the engine cuts both
	// ways. Opening: one frame with the wanted view at first person, the scope flag and Pip-Boy mode 2 while
	// the camera is still behind; closing: one frame with the wanted view back at third person and the
	// camera already behind. Both frames show third person and keep the rest FOV.
	Frames(3);
	At<UInt8>(g_player, kPcWantThird) = 0;
	At<UInt8>(g_player, kPcScope) = 1;
	At<UInt32>(g_im, kPipBoyMode) = 2;
	g_move = 215.f;
	Frame();
	Near("Pip-Boy opening, the frame before the cut: the rest FOV", g_lastFov, 65.0, 0.001);
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 0;
	Frame();
	Near("Pip-Boy open, first frame in first person: the player's FOV", g_lastFov, 75.0, 0.001);
	At<UInt32>(g_im, kPipBoyMode) = 5;
	Frames(20);
	Near("Pip-Boy open: the player's FOV", g_lastFov, 75.0, 0.001);
	At<UInt8>(g_player, kPcWantThird) = 1;
	At<UInt8>(g_player, kPcScope) = 0;
	At<UInt32>(g_im, kPipBoyMode) = 0;
	g_move = 215.f;
	Frame();
	Near("Pip-Boy closing, the frame of the cut back: the rest FOV", g_lastFov, 65.0, 0.001);
	g_move = -1.f;
	At<UInt8>(g_player, kPcThird) = 1;
	Frame();
	Near("Pip-Boy closed, first frame: the rest FOV", g_lastFov, 65.0, 0.001);
	Frames(12);
	Near("Pip-Boy closed: the rest FOV", g_lastFov, 65.0, 0.001);
	// The Pip-Boy in first person changes nothing.
	At<UInt8>(g_player, kPcThird) = 0;
	At<UInt8>(g_player, kPcWantThird) = 0;
	Frames(2);
	At<UInt8>(g_player, kPcScope) = 1;
	At<UInt32>(g_im, kPipBoyMode) = 2;
	Frames(3);
	Near("Pip-Boy in first person, open: the player's FOV", g_lastFov, 75.0, 0.001);
	At<UInt8>(g_player, kPcScope) = 0;
	At<UInt32>(g_im, kPipBoyMode) = 0;
	Frames(3);
	Near("Pip-Boy in first person, closed: the player's FOV", g_lastFov, 75.0, 0.001);
	At<UInt8>(g_player, kPcWantThird) = 1;
	Frame();
	At<UInt8>(g_player, kPcThird) = 1;
	Frame();
	Near("back in third person after the Pip-Boy: the rest FOV", g_lastFov, 65.0, 0.001);

	// ---- stage 2: aim camera
	WriteIni(on, aimOn, "bLog = 1");
	Frames(45);
	Near("stage 2, not aiming: camera at rest", BehindEye(), 215.0, 0.001);
	At<UInt8>(g_process, kProcAiming) = 1;
	g_engineFov = 65.f;
	Frame();
	Check("aim: the camera moves in the frame the signal changes", BehindEye() < 215.f);
	Frames(4);
	Check("aim, 5 frames in: between rest and aim", BehindEye() < 200.f && BehindEye() > 60.f && g_lastFov < 64.f && g_lastFov > 49.f);
	Frames(15);
	Near("aim: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
	Near("aim: pistol FOV", g_lastFov, 48.63, 0.01);
	Near("aim: no side move", At<float>(g_node, kNodeTranslate) - kPos[0], 38.0, 0.001);
	Near("aim: no height move", At<float>(g_node, kNodeTranslate + 8) - kPos[2] - kEyeHeight, -15.0, 0.001);
	Near("aim: the engine's chase distance is not changed", At<float>(kChaseDistance), 215.0, 0.0);
	At<UInt8>(g_process, kProcAiming) = 0;
	g_engineFov = 75.f;
	Frames(8);
	Check("aim out, 8 frames: on the way back", BehindEye() > 60.f && BehindEye() < 210.f);
	Frames(12);
	Near("aim out: camera at rest", BehindEye(), 215.0, 0.001);
	Near("aim out: rest FOV", g_lastFov, 65.0, 0.001);

	// rifle class, a wall behind the player, and a state the plugin does not own
	At<UInt8>(g_weapon, kWeapType) = 5;
	At<UInt8>(g_process, kProcAiming) = 1;
	g_engineFov = 45.f;
	Frames(20);
	Near("rifle aim: FOV", g_lastFov, 39.39, 0.01);
	g_wall = 40.f;
	Frames(2);
	Near("wall closer than the aim distance: no forward move", BehindEye(), 40.0, 0.001);
	g_wall = 120.f;
	Frames(2);
	Near("wall at 120: camera still 54 behind the eye", BehindEye(), 54.0, 0.01);
	g_wall = -1.f;
	g_sit = 1;
	Frame();
	Near("seated: the engine's camera is shown at once", BehindEye(), 215.0, 0.001);
	g_sit = 0;
	At<UInt8>(g_process, kProcAiming) = 0;
	g_engineFov = 75.f;
	Frames(30);
	// melee weapon: no aim camera, the engine's value keeps its ratio
	At<UInt8>(g_weapon, kWeapType) = 1;
	At<UInt8>(g_process, kProcAiming) = 1;
	Frames(15);
	Near("melee: no forward move", BehindEye(), 215.0, 0.001);
	Near("melee: rest FOV", g_lastFov, 65.0, 0.001);
	At<UInt8>(g_process, kProcAiming) = 0;
	At<UInt8>(g_weapon, kWeapType) = 3;
	// a weapon with a built-in scope (flag 0x4 without 0x2000): the engine's scope view, no aim camera
	At<UInt32>(g_weapon, kWeapFlags2) = 0x8;
	Frames(2);
	At<UInt8>(g_process, kProcAiming) = 1;
	Frames(15);
	Near("built-in scope: no forward move", BehindEye(), 215.0, 0.001);
	At<UInt8>(g_process, kProcAiming) = 0;
	At<UInt32>(g_weapon, kWeapFlags2) = 0x2008;
	// nothing equipped (fists): the process has no weapon entry, as after loading Save 3
	At<char*>(g_process, kProcWeaponInfo) = nullptr;
	Frames(2);
	At<UInt8>(g_process, kProcAiming) = 1;
	Frames(15);
	Near("fists: no forward move", BehindEye(), 215.0, 0.001);
	At<UInt8>(g_process, kProcAiming) = 0;
	At<char*>(g_process, kProcWeaponInfo) = g_entry;
	Frames(2);

	// ---- version 8: the shoulder swap. A change of [Debug] iProbeSwap swaps once, as the key does; the side
	// glides to the other shoulder in 0.25 s, and the aim camera needs nothing for it.
	{
		auto side = []() { return At<float>(g_node, kNodeTranslate) - kPos[0]; };
		Near("swap: the right shoulder before", Setting(kGS_OverShoulderPosX), 38.0, 0.0);
		WriteIni(on, aimOn, "bLog = 1\r\niProbeSwap = 1");
		Frames(60);
		Near("swap: the side setting is the left shoulder's", Setting(kGS_OverShoulderPosX), -38.0, 0.0);
		Near("swap: the camera is on the left", side(), -38.0, 0.001);
		Near("swap: height unchanged", Setting(kGS_OverShoulderPosZ), -15.0, 0.0);
		Near("swap: distance unchanged", BehindEye(), 215.0, 0.001);
		At<UInt8>(g_process, kProcAiming) = 1;
		g_engineFov = 65.f;
		Frames(20);
		Near("swap, aiming on the left shoulder: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		Near("swap, aiming on the left shoulder: the side stays", side(), -38.0, 0.001);
		Near("swap, aiming on the left shoulder: pistol FOV", g_lastFov, 48.63, 0.01);
		// version 9 on the left shoulder: a large body's aim side takes the swap's sign
		At<float>(g_player, kRefScale) = 1.10f;
		Frames(2);
		Near("swap, large body aiming on the left shoulder: the side is -fAimSide", side(), -70.0, 0.001);
		Near("swap, large body aiming on the left shoulder: camera 110 units behind the eye", BehindEye(), 110.0, 0.01);
		At<float>(g_player, kRefScale) = 1.f;
		Frames(2);
		Near("swap, aiming on the left shoulder: the side as before", side(), -38.0, 0.001);
		At<UInt8>(g_process, kProcAiming) = 0;
		g_engineFov = 75.f;
		Frames(20);
		// back to the right; the glide passes through the middle
		WriteIni(on, aimOn, "bLog = 1\r\niProbeSwap = 2");
		int waited = 0;
		while (Setting(kGS_OverShoulderPosX) == -38.f && waited < 60) { Frame(); waited++; }
		Check("swap back: starts within a second of the change", waited < 60);
		Frames(4);
		Check("swap back: five frames in, between the shoulders", Setting(kGS_OverShoulderPosX) > -38.f &&
			Setting(kGS_OverShoulderPosX) < 38.f);
		Frames(30);
		// 0.001, not 0: the plugin does not write a setting again that is within 0.0005 of the wanted value
		// (Put), so the glide's last step can leave it that far off. Seen in version 16's first build.
		Near("swap back: the right shoulder again", Setting(kGS_OverShoulderPosX), 38.0, 0.001);
		// with [Camera] off the plugin writes no side, so a swap asked for then does nothing
		WriteIni(off, aimOff, "bLog = 1\r\niProbeSwap = 3");
		Frames(45);
		WriteIni(on, aimOn, "bLog = 1\r\niProbeSwap = 3");
		Frames(45);
		Near("swap asked for while [Camera] was off: still the right shoulder", Setting(kGS_OverShoulderPosX), 38.0, 0.001);
	}

	// ---- version 9: the aim camera of a large body (power armor). The fake engine reads the side setting
	// after the world FOV call, as the game does (0x94B610 and 0x94B660 in UpdateCamera), so the side and the
	// forward move change in the same frame. Built-in values: from scale 1.05, aim side 70, aim distance 110.
	{
		auto side = []() { return At<float>(g_node, kNodeTranslate) - kPos[0]; };
		auto aim = [](bool on, float engineFov = 65.f) {
			At<UInt8>(g_process, kProcAiming) = on;
			g_engineFov = on ? engineFov : 75.f;
		};
		WriteIni(on, aimOn, "bLog = 1");
		Frames(45);
		// a body just under fMinScale: version 8's aim camera
		At<float>(g_player, kRefScale) = 1.04f;
		aim(true);
		Frames(20);
		Near("scale 1.04, aiming: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		Near("scale 1.04, aiming: the side stays", side(), 38.0, 0.001);
		aim(false);
		Frames(20);
		// T-45d: Titans of The New West sets the reference's scale to 1.10
		At<float>(g_player, kRefScale) = 1.10f;
		Frames(2);
		Near("scale 1.10, at rest: the rest side", side(), 38.0, 0.001);
		Near("scale 1.10, at rest: the rest distance", BehindEye(), 215.0, 0.001);
		aim(true);
		Frame();
		Check("scale 1.10: side and distance move in the frame the signal changes", side() > 38.f && BehindEye() < 215.f);
		Frames(4);
		Check("scale 1.10, 5 frames in: between rest and aim", side() > 40.f && side() < 68.f && BehindEye() < 205.f &&
			BehindEye() > 115.f);
		Near("scale 1.10, 5 frames in: the side and the forward move have the same aim weight", (side() - 38.0) / 32.0,
			(215.0 - BehindEye()) / 105.0, 0.001);
		Frames(15);
		Near("scale 1.10, aiming: the side is fAimSide", side(), 70.0, 0.001);
		Near("scale 1.10, aiming: the side setting", Setting(kGS_OverShoulderPosX), 70.0, 0.0);
		Near("scale 1.10, aiming: camera 110 units behind the eye", BehindEye(), 110.0, 0.01);
		Near("scale 1.10, aiming: the pistol FOV as before", g_lastFov, 48.63, 0.01);
		Near("scale 1.10, aiming: no height move", At<float>(g_node, kNodeTranslate + 8) - kPos[2] - kEyeHeight, -15.0, 0.001);
		Near("scale 1.10, aiming: the engine's chase distance is not changed", At<float>(kChaseDistance), 215.0, 0.0);
		g_wall = 90.f;
		Frames(2);
		Near("scale 1.10, wall closer than the aim distance: no forward move", BehindEye(), 90.0, 0.001);
		g_wall = 150.f;
		Frames(2);
		Near("scale 1.10, wall at 150: camera still 110 behind the eye", BehindEye(), 110.0, 0.01);
		g_wall = -1.f;
		// a state the plugin does not own: the engine's camera with the rest side, at once
		g_sit = 1;
		Frame();
		Near("scale 1.10, seated: the rest side at once", side(), 38.0, 0.001);
		Near("scale 1.10, seated: the engine's distance at once", BehindEye(), 215.0, 0.001);
		g_sit = 0;
		Frames(20);
		Near("scale 1.10, standing again with aim held: the aim side", side(), 70.0, 0.001);
		aim(false);
		Frames(8);
		Check("scale 1.10, aim out, 8 frames: on the way back", side() > 38.f && side() < 70.f && BehindEye() > 110.f &&
			BehindEye() < 215.f);
		Frames(12);
		Near("scale 1.10, aim out: the rest side", side(), 38.0, 0.001);
		Near("scale 1.10, aim out: the rest distance", BehindEye(), 215.0, 0.001);
		// the record's height is a factor, as in the game's GetScale: reference 1.00 x height 1.10
		At<float>(g_player, kRefScale) = 1.f;
		Frames(2);
		At<float>(g_record, kNpcHeight) = 1.10f;
		aim(true);
		Frames(20);
		Near("record height 1.10, aiming: the side is fAimSide", side(), 70.0, 0.001);
		// a record that is not an NPC's: the field is not read as a height
		At<UInt8>(g_record, kFormType) = kFormTypeWeapon;
		Frames(2);
		Near("height field of a record that is no NPC's: not a large body", side(), 38.0, 0.001);
		At<UInt8>(g_record, kFormType) = kFormTypeNpc;
		At<float>(g_record, kNpcHeight) = 1.f;
		aim(false);
		Frames(20);
		// other values from the INI, the rifle, T-51b's scale
		At<float>(g_player, kRefScale) = 1.12f;
		WriteIni(on, aimOn, "bLog = 1", nullptr, nullptr, nullptr, "fMinScale = 1.11\r\nfAimSide = 85\r\nfAimDistance = 90");
		Frames(45);
		At<UInt8>(g_weapon, kWeapType) = 5;
		aim(true, 45.f);
		Frames(20);
		Near("other values, rifle, scale 1.12: side 85", side(), 85.0, 0.001);
		Near("other values, rifle, scale 1.12: camera 90 units behind the eye", BehindEye(), 90.0, 0.01);
		Near("other values, rifle, scale 1.12: the rifle FOV as before", g_lastFov, 39.39, 0.01);
		At<float>(g_player, kRefScale) = 1.10f;
		Frames(2);
		Near("scale 1.10 under fMinScale 1.11: the side stays", side(), 38.0, 0.001);
		Near("scale 1.10 under fMinScale 1.11: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		At<float>(g_player, kRefScale) = 1.12f;
		Frames(2);
		Near("scale 1.12 again: side 85", side(), 85.0, 0.001);
		// switched off in the INI: a large body gets the values of every body
		WriteIni(on, aimOn, "bLog = 1", nullptr, nullptr, nullptr, "bEnable = 0");
		Frames(45);
		At<float>(g_player, kRefScale) = 1.14f;
		Frames(2);
		Near("[PowerArmor] off, scale 1.14, aiming: the side stays", side(), 38.0, 0.001);
		Near("[PowerArmor] off, scale 1.14, aiming: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		aim(false);
		At<UInt8>(g_weapon, kWeapType) = 3;
		At<float>(g_player, kRefScale) = 1.f;
		WriteIni(on, aimOn, "bLog = 1");
		Frames(45);
		Near("after the power armor part: the rest side", side(), 38.0, 0.001);
		Near("after the power armor part: the rest distance", BehindEye(), 215.0, 0.001);
	}

	// ---- version 16: the sneak walk at aim. The fake engine adds the height setting to the camera in the frame
	// it is written, so a raise shows in the frame the walk starts. Built-in values: raise 15, up in 0.25 s (15
	// frames), down in 0.3 s (18 frames).
	{
		auto side = []() { return At<float>(g_node, kNodeTranslate) - kPos[0]; };
		auto height = []() { return At<float>(g_node, kNodeTranslate + 8) - kPos[2] - kEyeHeight; };
		auto aim = [](bool on, float engineFov = 65.f) {
			At<UInt8>(g_process, kProcAiming) = on;
			g_engineFov = on ? engineFov : 75.f;
		};
		const UInt32 wordBefore = g_word;
		const UInt32 kSneakLeft = kMoveSneaking | 4;
		Near("before the sneak walk part: the rest height", height(), -15.0, 0.001);
		// sneaking and walking without the aim: nothing moves
		g_word = kMoveSneaking | 1;
		Frames(30);
		Near("sneak walk at rest: the rest height", height(), -15.0, 0.001);
		Near("sneak walk at rest: the rest distance", BehindEye(), 215.0, 0.001);
		// the still sneak at aim is version 15's aim camera
		g_word = kMoveSneaking;
		aim(true);
		Frames(25);
		Near("still sneak, aiming: no height move", height(), -15.0, 0.001);
		Near("still sneak, aiming: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		// the walk starts
		g_word = kSneakLeft;
		Frame();
		Check("sneak walk, aiming: the height moves in the frame the walk starts", height() > -15.f && height() < -14.f);
		Frames(5);
		Check("sneak walk, aiming, 6 frames in: between the rest height and the raise", height() > -14.f && height() < -5.f);
		Frames(20);
		Near("sneak walk, aiming: the height is up by fSneakWalkRaise", height(), 0.0, 0.001);
		Near("sneak walk, aiming: the height setting", Setting(kGS_OverShoulderPosZ), 0.0, 0.001);
		Near("sneak walk, aiming: camera still 54 units behind the eye", BehindEye(), 54.0, 0.01);
		Near("sneak walk, aiming: the side stays", side(), 38.0, 0.001);
		Near("sneak walk, aiming: the engine's chase distance is not changed", At<float>(kChaseDistance), 215.0, 0.0);
		// the other directions keep it up
		g_word = kMoveSneaking | 8;
		Frames(3);
		Near("sneak walk to the right: the raise stays", height(), 0.0, 0.001);
		g_word = kMoveSneaking | 1;
		Frames(3);
		Near("sneak walk forward: the raise stays", height(), 0.0, 0.001);
		g_word = kMoveSneaking | 2 | 4;
		Frames(3);
		Near("sneak walk back and left: the raise stays", height(), 0.0, 0.001);
		// a wall behind the player: the engine's collision and the forward move as before, the height stays up
		g_word = kSneakLeft;
		g_wall = 30.f;
		Frames(2);
		Near("sneak walk, wall closer than the aim distance: no forward move", BehindEye(), 30.0, 0.001);
		Near("sneak walk, wall closer than the aim distance: the raise stays", height(), 0.0, 0.001);
		g_wall = -1.f;
		Frames(2);
		// the walk ends
		g_word = kMoveSneaking;
		Frames(9);
		Check("9 frames after the walk's end: on the way down", height() > -14.f && height() < -1.f);
		Frames(20);
		Near("the walk ended: the rest height", height(), -15.0, 0.001);
		Near("the walk ended: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		// walking without the sneak has no raise
		g_word = 4;
		Frames(30);
		Near("walk without the sneak, aiming: the rest height", height(), -15.0, 0.001);
		// the aim ends while the sneak walk goes on: the raise leaves with the aim weight
		g_word = kSneakLeft;
		Frames(30);
		Near("sneak walk again: the raise", height(), 0.0, 0.001);
		aim(false);
		Frames(8);
		Check("aim out while sneak walking, 8 frames: on the way down", height() > -14.f && height() < -1.f &&
			BehindEye() > 54.f && BehindEye() < 215.f);
		Frames(12);
		Near("aim out while sneak walking: the rest height", height(), -15.0, 0.001);
		Near("aim out while sneak walking: the rest distance", BehindEye(), 215.0, 0.001);
		// a state the plugin does not own: the rest height at once, and the way up starts again after it
		aim(true);
		Frames(30);
		Near("sneak walk, aim again: the raise", height(), 0.0, 0.001);
		g_sit = 1;
		Frame();
		Near("seated: the rest height at once", height(), -15.0, 0.001);
		g_sit = 0;
		Frame();
		Check("standing again: the way up starts from the rest height", height() > -15.f && height() < -14.f);
		Frames(30);
		Near("standing again, sneak walk at aim: the raise", height(), 0.0, 0.001);
		// other values from the INI, and 0 as the switch
		WriteIni(on, "bEnable = 1\r\nfDistance = 54\r\nfZoomPistol = 1.41\r\nfZoomRifle = 1.78\r\nfSneakWalkRaise = 22\r\n"
			"fSneakWalkInTime = 0.1\r\nfSneakWalkOutTime = 0.1", "bLog = 1");
		Frames(45);
		Near("raise 22 from the INI", height(), 7.0, 0.001);
		g_word = kMoveSneaking;
		Frames(8);
		Near("down time 0.1 s from the INI: at the rest height after 8 frames", height(), -15.0, 0.001);
		g_word = kSneakLeft;
		Frames(8);
		Near("up time 0.1 s from the INI: up after 8 frames", height(), 7.0, 0.001);
		WriteIni(on, "bEnable = 1\r\nfDistance = 54\r\nfZoomPistol = 1.41\r\nfZoomRifle = 1.78\r\nfSneakWalkRaise = 0", "bLog = 1");
		Frames(45);
		Near("raise 0 from the INI: no height move in the sneak walk at aim", height(), -15.0, 0.001);
		Near("raise 0 from the INI: camera 54 units behind the eye", BehindEye(), 54.0, 0.01);
		aim(false);
		g_word = wordBefore;
		WriteIni(on, aimOn, "bLog = 1");
		Frames(45);
		Near("after the sneak walk part: the rest height", height(), -15.0, 0.001);
		Near("after the sneak walk part: the rest distance", BehindEye(), 215.0, 0.001);
	}

	// ---- version 17: the dynamic camera and the aim side of every body. The fake engine's camera stands behind
	// the player's place in this part, and the player walks by g_walk units a frame. The run speed the plugin
	// measures the travel against is the engine's holstered run, 338.8, asked once through the formula's site.
	// Built-in values: drawn +6 / -3 / -15 / 0 in 0.6 s, sneak +4 / 0 / -15 / 0 in 0.6 s, sprint 0 / -2 / +12 / +4
	// in 0.8 s from 1.05 to 1.30 times the run speed; trail forward 10, backward 6, side 6, FOV 2 in 0.25 s.
	{
		float* place = &At<float>(g_player, kRefPos);
		auto side = [place]() { return At<float>(g_node, kNodeTranslate) - place[0]; };
		auto height = [place]() { return At<float>(g_node, kNodeTranslate + 8) - place[2] - kEyeHeight; };
		auto behind = [place]() { return place[1] - At<float>(g_node, kNodeTranslate + 4); };
		auto aim = [](bool on, float engineFov = 65.f) {
			At<UInt8>(g_process, kProcAiming) = on;
			g_engineFov = on ? engineFov : 75.f;
		};
		const UInt32 wordBefore = g_word;
		const UInt8 outBefore = At<UInt8>(g_process, kProcWeaponOut);
		const float kRun = 338.8f, kStep = kRun / 60.f;
		const char* dynOn = "bEnable = 1";
		Near("the run speed the travel is measured against", RunOf(g_player, g_weapon, true), kRun, 0.001);
		g_eyeFollows = true;
		g_word = 0;
		At<UInt8>(g_process, kProcWeaponOut) = 0;
		WriteIni(on, aimOn, "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr, dynOn);
		Frames(45);
		Near("[Dynamic] on, standing and holstered: the rest side", side(), 38.0, 0.001);
		Near("[Dynamic] on, standing and holstered: the rest height", height(), -15.0, 0.001);
		Near("[Dynamic] on, standing and holstered: the rest distance", behind(), 215.0, 0.001);
		Near("[Dynamic] on, standing and holstered: the rest FOV", g_lastFov, 65.0, 0.001);
		// the state layer: a weapon comes out
		At<UInt8>(g_process, kProcWeaponOut) = 1;
		Frame();
		Check("weapon drawn, first frame: the camera starts to move, by a few hundredths of the way", side() > 38.f && side() < 38.2f &&
			behind() < 215.f && behind() > 214.5f);
		Frames(35);
		Near("weapon drawn, 0.6 s: 95 % of the side", side(), 43.7, 0.1);
		Near("weapon drawn, 0.6 s: 95 % of the height", height(), -17.85, 0.05);
		Near("weapon drawn, 0.6 s: 95 % of the distance", behind(), 200.75, 0.25);
		Frames(120);
		Near("weapon drawn: side +6", side(), 44.0, 0.01);
		Near("weapon drawn: height -3", height(), -18.0, 0.01);
		Near("weapon drawn: distance -15", behind(), 200.0, 0.01);
		Near("weapon drawn: the FOV stays", g_lastFov, 65.0, 0.001);
		Near("weapon drawn: the chase distance is the written one", At<float>(kChaseDistance), 200.0, 0.01);
		Check("weapon drawn: the wheel's range is narrowed to it, the vanity camera's start stays the rest distance",
			fabsf(Setting(kGS_VanityModeWheelMax) - 200.f) < 0.01f && fabsf(Setting(kGS_VanityModeWheelMin) - 199.f) < 0.01f &&
			Setting(kGS_VanityModeForceDefault) == 215.f && Setting(kGS_ChaseCameraMax) == 215.f);
		// sneaking on top of it
		g_word = kMoveSneaking;
		Frames(150);
		Near("drawn and sneaking: side +10", side(), 48.0, 0.01);
		Near("drawn and sneaking: height -3", height(), -18.0, 0.01);
		Near("drawn and sneaking: distance -30", behind(), 185.0, 0.01);
		// the aim takes the layers away: at full aim the camera is version 16's aim camera
		aim(true);
		Frames(5);
		Check("drawn and sneaking, 5 frames into the aim: between the pose and the aim camera", side() > 38.5f && side() < 47.5f &&
			behind() > 60.f && behind() < 180.f);
		Frames(20);
		Near("at full aim: the aim side", side(), 38.0, 0.001);
		Near("at full aim: the rest height (the still sneak has no raise)", height(), -15.0, 0.001);
		Near("at full aim: camera 54 units behind the eye", behind(), 54.0, 0.01);
		Near("at full aim: the pistol FOV as before", g_lastFov, 48.63, 0.01);
		Near("at full aim: the chase distance is the rest distance", At<float>(kChaseDistance), 215.0, 0.001);
		aim(false);
		Frames(30);
		Near("aim out: the pose again, side", side(), 48.0, 0.01);
		Near("aim out: the pose again, distance", behind(), 185.0, 0.01);
		// a state the plugin does not own: the rest side and height at once, the chase distance left to the engine;
		// the pose is there again in the first frame after it
		g_sit = 1;
		Frame();
		Near("seated: the rest side at once", side(), 38.0, 0.001);
		Near("seated: the rest height at once", height(), -15.0, 0.001);
		Near("seated: the chase distance is not written", At<float>(kChaseDistance), 185.0, 0.01);
		Check("seated: the wheel's range is the rest distance's", Setting(kGS_VanityModeWheelMax) == 215.f &&
			Setting(kGS_VanityModeWheelMin) == 214.f);
		g_sit = 0;
		Frame();
		Near("standing again: the pose at once, side", side(), 48.0, 0.01);
		Near("standing again: the pose at once, distance", behind(), 185.0, 0.01);
		// the motion layer: holstered, standing up, then running forward at the run speed
		g_word = 0;
		At<UInt8>(g_process, kProcWeaponOut) = 0;
		Frames(150);
		Near("holstered and standing again: the rest side", side(), 38.0, 0.01);
		Near("holstered and standing again: the rest distance", behind(), 215.0, 0.01);
		g_walk[1] = kStep;
		Frame();
		Check("running forward, first frame: the camera starts to trail, by under a tenth of the way", behind() > 215.f &&
			behind() < 216.f);
		Frames(14);
		Near("running forward, 0.25 s: 95 % of the trail", behind(), 224.5, 0.2);
		Frames(120);
		Near("running forward: the camera trails 10 units", behind(), 225.0, 0.01);
		Near("running forward: FOV +2", g_lastFov, 67.0, 0.01);
		Near("running forward: no side", side(), 38.0, 0.01);
		Near("running forward: no height", height(), -15.0, 0.01);
		// a state the plugin does not own while the player runs: the trail starts over, so the first frame after
		// it has no step in the distance or the FOV
		g_sit = 1;
		Frame();
		Near("running, a seated frame: the engine's FOV ratio, nothing added", g_lastFov, 65.0, 0.001);
		g_sit = 0;
		Frame();
		Check("running, the first frame after the seated one: the trail builds up again from the rest pose",
			behind() > 215.f && behind() < 216.f && g_lastFov > 65.f && g_lastFov < 65.3f);
		Frames(90);
		Near("running, 1.5 s later: the trail's 10 units again", behind(), 225.0, 0.01);
		Near("running, 1.5 s later: FOV +2 again", g_lastFov, 67.0, 0.01);
		g_walk[1] = -kStep;
		Frames(120);
		Near("running backward: 6 units closer", behind(), 209.0, 0.01);
		Near("running backward: FOV +2", g_lastFov, 67.0, 0.01);
		g_walk[1] = 0.f;
		g_walk[0] = kStep;
		Frames(120);
		// the player's east is a float near 70,000 units, whose step is 1/128 unit: the steps and the side are that coarse
		Near("a side step to the right at the run speed: the side 6 units less", side(), 32.0, 0.02);
		Near("a side step to the right: the rest distance", behind(), 215.0, 0.01);
		g_walk[0] = -kStep;
		Frames(120);
		Near("a side step to the left: the side 6 units more", side(), 44.0, 0.02);
		// the sprint: 1.62 times the run speed forward
		g_walk[0] = 0.f;
		g_walk[1] = 1.62f * kStep;
		Frames(240);
		Near("the sprint: distance +12 and the trail's 16.2", behind(), 243.2, 0.02);
		Near("the sprint: FOV +4 and the trail's 3.24", g_lastFov, 72.24, 0.01);
		Near("the sprint: height -2", height(), -17.0, 0.01);
		Near("the sprint: the wheel's upper end is the distance", Setting(kGS_VanityModeWheelMax), 243.2, 0.02);
		Check("the sprint: the engine's largest chase distance was raised to it", Setting(kGS_ChaseCameraMax) > 243.f);
		// a door: the player is in another place in one frame, which is no travel
		g_walk[1] = 0.f;
		Frames(240);
		Near("standing after the sprint: the rest distance", behind(), 215.0, 0.01);
		Near("standing after the sprint: the rest FOV", g_lastFov, 65.0, 0.01);
		place[0] += 5000.f;
		Frames(3);
		Near("a door, 5000 units in one frame: no trail, side", side(), 38.0, 0.01);
		Near("a door: no trail, distance", behind(), 215.0, 0.01);
		place[0] -= 5000.f;
		Frames(3);
		// Version 18, the view key (engine_model.h, ViewKeyFrame; reference/wildcard/p4/v17/motion/view1). The
		// player's update with the key comes first in a frame, then the camera frame. The engine stores the chase
		// distance at the press and switches the view at the release only if it is still that number, so while
		// the vanity flag is set the plugin writes no chase distance.
		{
			model::ViewKey key;
			auto keyFrame = [&key](bool down) {
				bool switched = model::ViewKeyFrame(key, down, At<float>(kChaseDistance), 1.f / 60.f);
				At<UInt8>(kVanityFlag) = key.flag;
				if (switched) At<UInt8>(g_player, kPcWantThird) = 0;
				Frame();
				return switched;
			};
			auto chase = []() { return At<float>(kChaseDistance); };
			// a tap of 4 frames while the trail builds up
			g_walk[1] = kStep;
			Frames(4);
			float atPress = chase(), fovAtPress = g_lastFov;
			Check("view key: the trail is building up when the key goes down", atPress > 216.f && atPress < 224.f &&
				fabsf(behind() - atPress) < 0.001f);
			bool held = true;
			for (int i = 0; i < 4; i++) {
				keyFrame(true);
				held = held && chase() == atPress && fabsf(behind() - atPress) < 0.001f;
			}
			Check("view key down for 4 frames in a run: the chase distance and the camera stay where they were at the press", held);
			Check("view key down: the wheel's range is narrowed to that distance", Setting(kGS_VanityModeWheelMax) == atPress &&
				fabsf(Setting(kGS_VanityModeWheelMin) - (atPress - 1.f)) < 0.001f);
			Check("view key down: the FOV goes on with the trail", g_lastFov > fovAtPress + 0.1f);
			Check("view key released: the engine switches the view", keyFrame(false) && At<UInt8>(g_player, kPcWantThird) == 0);
			Check("the switch's frame: the chase distance is not written", chase() == atPress);
			At<UInt8>(g_player, kPcThird) = 0;
			Frames(3);
			At<UInt8>(g_player, kPcWantThird) = 1;
			At<UInt8>(g_player, kPcThird) = 1;
			Frames(120);
			Near("third person again, still running: the trail's 10 units", behind(), 225.0, 0.01);
			// a press of 16 frames (0.27 s) while the trail falls back: longer than the engine's tap (fVanityModeDelay,
			// 0.25 s) and shorter than the plugin's count for the vanity camera (0.3 s). No switch; the distance is
			// held as long as the key is down and is the dynamic camera's again in the frame after.
			g_walk[1] = 0.f;
			Frames(3);
			atPress = chase();
			Check("view key: the trail is falling back when the key goes down", atPress < 224.5f && atPress > 218.f);
			held = true;
			bool switched = false;
			for (int i = 0; i < 16; i++) {
				switched = keyFrame(true) || switched;
				held = held && chase() == atPress;
			}
			Check("view key down for 0.27 s: the chase distance stays", held);
			switched = keyFrame(false) || switched;
			Check("released after 0.27 s: no switch", !switched && At<UInt8>(g_player, kPcWantThird) == 1);
			Check("the frame after: the dynamic camera's distance is written again", chase() < atPress - 2.f && chase() >= 215.f &&
				fabsf(behind() - chase()) < 0.001f);
			// held on into the vanity camera: from 0.3 s the camera is the engine's, with the rest distance's range
			g_walk[1] = kStep;
			Frames(120);
			atPress = chase();
			Near("running again before the long hold: the trail's 10 units", atPress, 225.0, 0.01);
			held = true;
			for (int i = 0; i < 30; i++) {
				switched = keyFrame(true) || switched;
				held = held && chase() == atPress;
			}
			Check("view key held 0.5 s: the chase distance was never written", held && !switched);
			Check("view key held 0.5 s: the vanity camera has the rest distance's wheel range", Setting(kGS_VanityModeWheelMax) == 215.f &&
				Setting(kGS_VanityModeWheelMin) == 214.f);
			switched = keyFrame(false) || switched;
			Check("released after 0.5 s: no switch, and the trail builds up again from the rest pose", !switched && behind() > 215.f &&
				behind() < 216.f);
			g_walk[1] = 0.f;
			Frames(120);
			Near("standing after the view key part: the rest distance", behind(), 215.0, 0.01);
		}
		// other values from the INI: strength 2 and a row of its own
		At<UInt8>(g_process, kProcWeaponOut) = 1;
		WriteIni(on, aimOn, "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr,
			"bEnable = 1\r\nfStrength = 2\r\nfDrawnSide = 5\r\nfDrawnHeight = 1\r\nfDrawnDistance = -20\r\nfDrawnFOV = 3\r\n"
			"fDrawnTime = 0.2");
		Frames(45 + 60);
		Near("strength 2, other drawn row: side +10", side(), 48.0, 0.01);
		Near("strength 2, other drawn row: height +2", height(), -13.0, 0.01);
		Near("strength 2, other drawn row: distance -40", behind(), 175.0, 0.01);
		Near("strength 2, other drawn row: FOV +6", g_lastFov, 71.0, 0.01);
		// strength 0 is the rest pose; with it, the aim side of every body: fRestSide 50, [Aim] fSide 40
		{
			std::string cam50 = std::string(on) + "\r\nfRestSide = 50";
			std::string aim40 = std::string(aimOn) + "\r\nfSide = 40";
			WriteIni(cam50.c_str(), aim40.c_str(), "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr,
				"bEnable = 1\r\nfStrength = 0");
			Frames(45 + 60);
			Near("strength 0, weapon drawn: the rest side of the INI, 50", side(), 50.0, 0.001);
			Near("strength 0, weapon drawn: the rest distance", behind(), 215.0, 0.001);
			Near("strength 0, weapon drawn: the rest FOV", g_lastFov, 65.0, 0.001);
			aim(true);
			Frames(5);
			Check("rest side 50, aim side 40, 5 frames into the aim: between the two", side() > 40.5f && side() < 49.5f);
			Near("the same: the side and the forward move have the same aim weight", (50.0 - side()) / 10.0,
				(215.0 - behind()) / 161.0, 0.001);
			Frames(20);
			Near("rest side 50, aim side 40, at full aim: side 40", side(), 40.0, 0.001);
			Near("the same: camera 54 units behind the eye", behind(), 54.0, 0.01);
			aim(false);
			Frames(30);
			Near("aim out: the rest side 50 again", side(), 50.0, 0.001);
		}
		// Version 18, the aim height of every body: pose C's rest height -22, [Aim] fHeight -10 (the take's start
		// value). The height follows the aim weight as the side and the forward move do; the sneak walk's raise
		// (15, built in) adds on top.
		{
			std::string camC = std::string(on) + "\r\nfRestHeight = -22";
			std::string aimH = std::string(aimOn) + "\r\nfHeight = -10";
			WriteIni(camC.c_str(), aimH.c_str(), "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr,
				"bEnable = 1\r\nfStrength = 0");
			g_word = kMoveSneaking;
			Frames(45 + 60);
			Near("rest height -22 from the INI, still sneak at rest", height(), -22.0, 0.001);
			Near("the same: the height setting", Setting(kGS_OverShoulderPosZ), -22.0, 0.001);
			aim(true);
			Frames(5);
			Check("rest height -22, aim height -10, 5 frames into the aim: between the two", height() > -21.5f && height() < -10.5f);
			Near("the same: the height and the forward move have the same aim weight", (height() + 22.0) / 12.0,
				(215.0 - behind()) / 161.0, 0.001);
			Frames(20);
			Near("at full aim: the aim height -10", height(), -10.0, 0.001);
			Near("at full aim: the side stays", side(), 38.0, 0.001);
			Near("at full aim: camera 54 units behind the eye", behind(), 54.0, 0.01);
			g_word = kMoveSneaking | 4;
			Frames(26);
			Near("sneak walk at full aim: the aim height plus the raise, +5", height(), 5.0, 0.001);
			g_word = kMoveSneaking;
			Frames(30);
			Near("still sneak again: the aim height -10", height(), -10.0, 0.001);
			// a state the plugin does not own: the rest height at once
			g_sit = 1;
			Frame();
			Near("seated while the aim is held: the rest height at once", height(), -22.0, 0.001);
			g_sit = 0;
			Frame();
			Near("standing again, the aim still held: the aim height", height(), -10.0, 0.001);
			aim(false);
			Frames(30);
			Near("aim out: the rest height -22 again", height(), -22.0, 0.001);
			g_word = 0;
			// an INI without the key: the built-in -15 at aim, whatever the rest height
			WriteIni(camC.c_str(), aimOn, "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr, "bEnable = 1\r\nfStrength = 0");
			Frames(45);
			aim(true);
			Frames(25);
			Near("no [Aim] fHeight in the INI, rest height -22: -15 at full aim", height(), -15.0, 0.001);
			aim(false);
			Frames(30);
			Near("the same, aim out: the rest height -22", height(), -22.0, 0.001);
		}
		// Version 19, the aim height by weapon class and state: the user's verdict on version 18 as six keys, beside
		// the two keys the copy's INI has from version 18. Pistol -15 standing, -15 sneaking, raise 19; rifle -10,
		// -15, raise 24; between standing and sneaking in 0.25 s (15 frames, built in).
		{
			const UInt8 out19 = At<UInt8>(g_process, kProcWeaponOut);
			std::string camC = std::string(on) + "\r\nfRestHeight = -22";
			std::string aim19 = std::string(aimOn) + "\r\nfHeight = -10\r\nfSneakWalkRaise = 14\r\nfHeightPistol = -15\r\n"
				"fHeightRifle = -10\r\nfSneakHeightPistol = -15\r\nfSneakHeightRifle = -15\r\nfSneakWalkRaisePistol = 19\r\n"
				"fSneakWalkRaiseRifle = 24";
			WriteIni(camC.c_str(), aim19.c_str(), "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr,
				"bEnable = 1\r\nfStrength = 0");
			g_word = 0;
			Frames(45);
			Near("the keys of version 19, standing at rest: the rest height -22", height(), -22.0, 0.001);
			// the pistol: the two stances are equal, the sneak walk adds 19
			aim(true);
			Frames(25);
			Near("pistol, standing at full aim: -15", height(), -15.0, 0.001);
			g_word = kMoveSneaking;
			Frames(8);
			Near("pistol, 8 frames into the sneak: both stances are -15, nothing moves", height(), -15.0, 0.001);
			Frames(12);
			Near("pistol, still sneak at full aim: -15", height(), -15.0, 0.001);
			g_word = kMoveSneaking | 4;
			Frames(26);
			Near("pistol, sneak walk at full aim: -15 and the pistol's raise 19, +4", height(), 4.0, 0.001);
			Near("the same: the height setting", Setting(kGS_OverShoulderPosZ), 4.0, 0.001);
			aim(false);
			g_word = 0;
			Frames(30);
			Near("pistol, aim out and standing: the rest height -22", height(), -22.0, 0.001);
			// the rifle: -10 standing, -15 sneaking, the sneak walk adds 24
			At<UInt8>(g_weapon, kWeapType) = 5;
			aim(true);
			Frames(25);
			Near("rifle, standing at full aim: -10", height(), -10.0, 0.001);
			Near("rifle, standing at full aim: the side stays", side(), 38.0, 0.001);
			Near("rifle, standing at full aim: camera 54 units behind the eye", behind(), 54.0, 0.01);
			g_word = kMoveSneaking;
			Frame();
			Check("rifle, the sneak starts: the height moves in that frame, by less than half a unit", height() < -10.f &&
				height() > -10.5f);
			Frames(6);
			Check("rifle, 7 frames into the sneak: between the two stances", height() < -11.f && height() > -14.f);
			Frames(12);
			Near("rifle, still sneak at full aim: -15", height(), -15.0, 0.001);
			g_word = kMoveSneaking | 4;
			Frames(26);
			Near("rifle, sneak walk at full aim: -15 and the rifle's raise 24, +9", height(), 9.0, 0.001);
			Near("the same: the height setting", Setting(kGS_OverShoulderPosZ), 9.0, 0.001);
			Near("the same: camera 54 units behind the eye", behind(), 54.0, 0.01);
			g_word = kMoveSneaking;
			Frames(30);
			Near("rifle, the walk ended: -15 again", height(), -15.0, 0.001);
			g_word = 0;
			Frames(7);
			Check("rifle, 7 frames after standing up: between the two stances", height() < -11.f && height() > -14.f);
			Frames(12);
			Near("rifle, standing again: -10", height(), -10.0, 0.001);
			// standing up out of the sneak walk and walking on: the raise and the sneaking stance both leave
			g_word = kMoveSneaking | 4;
			Frames(30);
			Near("rifle, sneak walk again: +9", height(), 9.0, 0.001);
			g_word = 4;
			Frames(30);
			Near("rifle, stood up out of the sneak walk, walking at aim: -10", height(), -10.0, 0.001);
			// a state the plugin does not own: the rest height at once; the sneak's weight is the state's at once, so
			// a player who stood up meanwhile has the standing height when the camera comes back
			g_word = kMoveSneaking;
			Frames(30);
			Near("rifle, still sneak before the seat: -15", height(), -15.0, 0.001);
			g_sit = 1;
			Frame();
			Near("seated while the aim is held: the rest height at once", height(), -22.0, 0.001);
			g_word = 0;
			Frame();
			g_sit = 0;
			Frames(3);
			Near("standing when the camera comes back: the standing height -10, without a glide", height(), -10.0, 0.001);
			// the class is the one the aim began with, as the zoom's is
			At<UInt8>(g_weapon, kWeapType) = 3;
			Frames(3);
			Near("the rifle's aim held, the weapon's type becomes a pistol's: the rifle's -10 stays", height(), -10.0, 0.001);
			aim(false);
			Frames(30);
			aim(true);
			Frames(25);
			Near("the next aim begins with the pistol: -15", height(), -15.0, 0.001);
			aim(false);
			Frames(30);
			// the weapon is put away under a held aim: the height leaves along the rifle's row, without a step
			At<UInt8>(g_weapon, kWeapType) = 5;
			g_word = kMoveSneaking | 4;
			aim(true);
			Frames(30);
			Near("rifle, sneak walk at full aim before the weapon is put away: +9", height(), 9.0, 0.001);
			At<UInt8>(g_process, kProcWeaponOut) = 0;
			Frame();
			Check("the weapon put away: one frame later the height is still near +9 (the pistol's row would give +4)",
				height() > 8.f && height() < 9.f);
			Frames(30);
			Near("the weapon put away: the rest height -22", height(), -22.0, 0.001);
			aim(false);
			g_word = 0;
			At<UInt8>(g_process, kProcWeaponOut) = out19;
			At<UInt8>(g_weapon, kWeapType) = 3;
			Frames(5);
		}
		// switched off: the rest pose in every state, the chase distance and the wheel as before version 17
		WriteIni(on, aimOn, "bLog = 1");
		Frames(45);
		g_word = kMoveSneaking;
		g_walk[1] = kStep;
		Frames(60);
		Near("[Dynamic] off, drawn, sneaking and running: the rest side", side(), 38.0, 0.001);
		Near("[Dynamic] off: the rest height", height(), -15.0, 0.001);
		Near("[Dynamic] off: the rest distance", behind(), 215.0, 0.001);
		Near("[Dynamic] off: the rest FOV", g_lastFov, 65.0, 0.001);
		Check("[Dynamic] off: chase distance and wheel as before", At<float>(kChaseDistance) == 215.f &&
			Setting(kGS_VanityModeWheelMax) == 215.f && Setting(kGS_VanityModeWheelMin) == 214.f);
		// version 18: with [Dynamic] off nothing is held for the view key; a chase distance the wheel changed while
		// the key is down is written again, as in every version before
		At<UInt8>(kVanityFlag) = 1;
		At<float>(kChaseDistance) = 214.5f;
		Frame();
		Near("[Dynamic] off, the view key down: a changed chase distance is written again", At<float>(kChaseDistance), 215.0, 0.0);
		At<UInt8>(kVanityFlag) = 0;
		Frame();
		// as it was before this part
		g_walk[1] = 0.f;
		for (int i = 0; i < 3; i++) place[i] = kPos[i];
		g_eyeFollows = false;
		g_word = wordBefore;
		At<UInt8>(g_process, kProcWeaponOut) = outBefore;
		Frames(5);
		Near("after the dynamic camera part: the rest side", At<float>(g_node, kNodeTranslate) - kPos[0], 38.0, 0.001);
		Near("after the dynamic camera part: the rest distance", BehindEye(), 215.0, 0.001);
	}

	// ---- version 10: the shot limit. The plugin writes [Camera] fShotMaxDegrees into the engine's
	// fAutoAimMaxDegrees3rdPerson in every camera frame while [Camera] is on.
	{
		Near("shot limit after the power armor part: 60", Setting(kGS_AutoAimMaxDegrees3rdPerson), 60.0, 0.0);
		std::string cam25 = std::string(on) + "\r\nfShotMaxDegrees = 25";
		WriteIni(cam25.c_str(), aimOn, "bLog = 1");
		Frames(45);
		Near("fShotMaxDegrees = 25: written", Setting(kGS_AutoAimMaxDegrees3rdPerson), 25.0, 0.0);
		Setting(kGS_AutoAimMaxDegrees3rdPerson) = 10.f;
		// the point the engine turns a shot toward, for three frames of the frame log
		float* aimPt = &At<float>(g_player, kPcAimPoint);
		aimPt[0] = 1001.5f; aimPt[1] = -2002.25f; aimPt[2] = 303.125f;
		Frames(3);
		aimPt[0] = aimPt[1] = aimPt[2] = 0.f;
		Frames(2);
		Near("a changed shot limit is written again", Setting(kGS_AutoAimMaxDegrees3rdPerson), 25.0, 0.0);
		Near("the side is not touched by it", Setting(kGS_OverShoulderPosX), 38.0, 0.0);
		WriteIni(on, aimOn, "bLog = 1");
		Frames(45);
		Near("without the key: 60 again", Setting(kGS_AutoAimMaxDegrees3rdPerson), 60.0, 0.0);
	}

	// a value the plugin did not expect at a later FOV call passes unchanged
	g_siteFovLate(g_graph, nullptr, 33.f, 0, nullptr, 1);
	Near("another source's FOV passes unchanged", g_lastFov, 33.0, 0.0);

	// ---- version 51: the sliders of the pause menu's Tweaks page
	const int sliderFrom = g_frame;   // its rows are left out of the frame log's checks of the INI's camera (below)
	{
		auto side = []() { return Setting(kGS_OverShoulderPosX); };
		auto height = []() { return Setting(kGS_OverShoulderPosZ); };
		const UInt8 outBefore = At<UInt8>(g_process, kProcWeaponOut);
		const char* sliders = "bEnable = 1\r\nfDistance = 100.000000\r\nfDrawnDistance = 15.000000\r\nfStrength = 2.000000\r\n"
			"fFOV = 81.000000\r\nfFirstFOV = 100.000000\r\nfSide = 55.000000\r\nfHeight = -22.000000";
		Frames(3);
		Check("sliders off: the INI's camera", At<float>(kChaseDistance) == 215.f && side() == 38.f && height() == -15.f &&
			fabsf(g_lastFov - 65.f) < 0.001f);
		WriteMenu(sliders);
		Frames(45);
		Check("sliders on: distance, side and height", At<float>(kChaseDistance) == 100.f && side() == 55.f && height() == -22.f);
		Near("sliders on: the third-person FOV", g_lastFov, 81.0, 0.001);
		At<UInt8>(g_process, kProcWeaponOut) = 1;
		At<UInt8>(g_process, kProcAiming) = 1;
		g_engineFov = 65.f;
		Frames(30);
		Near("sliders on: the pistol's aim FOV is the INI's", g_lastFov, 48.63, 0.01);
		Near("sliders on: the aim distance is the INI's", BehindEye(), 54.0, 0.01);
		At<UInt8>(g_process, kProcAiming) = 0;
		g_engineFov = 75.f;
		Frames(30);
		// the drawn weapon's row: the slider's distance times the slider's movement effect
		WriteIni(on, aimOn, "bLog = 1", nullptr, nullptr, nullptr, nullptr, nullptr,
			"bEnable = 1\r\nfStrength = 1\r\nfDrawnSide = 0\r\nfDrawnHeight = 0\r\nfDrawnDistance = -20\r\nfDrawnFOV = 0");
		Frames(150);
		Near("sliders on, weapon drawn: 100 and 2 times 15", At<float>(kChaseDistance), 130.0, 0.01);
		WriteIni(on, aimOn, "bLog = 1");
		Frames(60);
		At<UInt8>(g_process, kProcWeaponOut) = outBefore;
		// first person
		At<UInt8>(g_player, kPcThird) = 0;
		At<UInt8>(g_player, kPcWantThird) = 0;
		Frames(3);
		Near("sliders on, first person: the slider's FOV", g_lastFov, 100.0, 0.001);
		Near("sliders on, first person: the player's FOV field is the engine's again after the call",
			At<float>(g_player, kPcWorldFov), 75.0, 0.0);
		g_engineFov = 70.f;
		Frame();
		Near("first person, halfway into the aim", g_lastFov, 82.5, 0.001);
		g_engineFov = 65.f;
		Frame();
		Near("first person, aimed: the weapon's sight FOV, as without the slider", g_lastFov, 65.0, 0.0);
		g_engineFov = 20.f;
		At<UInt8>(g_player, kPcScope) = 1;
		Frame();
		Near("first person, a scope: the engine's FOV", g_lastFov, 20.0, 0.0);
		g_engineFov = 75.f;
		Frame();
		Near("the scope flag without the Pip-Boy: the engine's FOV", g_lastFov, 75.0, 0.0);
		At<UInt32>(g_im, kPipBoyMode) = 5;
		Frame();
		Near("the Pip-Boy in first person: the picture behind it does not change", g_lastFov, 100.0, 0.001);
		At<UInt32>(g_im, kPipBoyMode) = 0;
		At<UInt8>(g_player, kPcScope) = 0;
		At<UInt8>(kMenuVisible + kMenuDialog) = 1;
		Frame();
		Near("a dialogue: the engine's FOV", g_lastFov, 75.0, 0.0);
		At<UInt8>(kMenuVisible + kMenuDialog) = 0;
		At<UInt32>(kVatsMode) = 1;
		Frame();
		Near("VATS: the engine's FOV", g_lastFov, 75.0, 0.0);
		At<UInt32>(kVatsMode) = 0;
		Frames(3);
		Near("first person again: the slider's FOV", g_lastFov, 100.0, 0.001);
		WriteMenu("bEnable = 0\r\nfDistance = 100.000000\r\nfFOV = 81.000000\r\nfFirstFOV = 100.000000\r\nfSide = 55.000000");
		Frames(45);
		Near("switched off in first person: the engine's FOV", g_lastFov, 75.0, 0.0);
		At<UInt8>(g_player, kPcWantThird) = 1;
		Frame();
		At<UInt8>(g_player, kPcThird) = 1;
		Frames(30);
		Check("switched off: the INI's camera is back", At<float>(kChaseDistance) == 215.f && side() == 38.f && height() == -15.f &&
			fabsf(g_lastFov - 65.f) < 0.001f);
		WriteMenu(sliders);
		Frames(45);
		Check("switched on again", At<float>(kChaseDistance) == 100.f && side() == 55.f);
		WriteMenu(nullptr);
		Frames(45);
		Check("the section gone: the INI's camera", At<float>(kChaseDistance) == 215.f && side() == 38.f);
		WriteMenu(sliders);
		Frames(45);
		DeleteFileA((g_dir + "Data\\NVSE\\Plugins\\nvse_stewie_tweaks.ini").c_str());
		Frames(45);
		Check("the file gone: the INI's camera", At<float>(kChaseDistance) == 215.f && side() == 38.f);
		std::string log = ReadAll(g_dir + "NVCombat.log");
		Check("log: the sliders' values and what they give", Count(log, "settings: menu sliders 1 (the menu's file changed): fDistance "
			"100.00 fDrawnDistance 15.00 fStrength 2.00 fFOV 81.00 fFirstFOV 100.00 fSide 55.00 fHeight -22.00; they take") == 3 &&
			Count(log, "settings: with the sliders: FOV 81.00 side 55.00 height -22.00 distance 100.00, zoom pistol 1.890 rifle 2.386") >= 3);
	}
	const int sliderTo = g_frame;

	// ---- movement log on, [Move] off: nothing changes, the player's formula calls are written down
	const UInt32 kOtherFlags = 0x41;   // cached values that are not speeds
	WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 0");
	Frames(45);
	Near("log only: walk holstered is the engine's", WalkOf(g_player, g_weapon, true), 84.7, 0.001);
	Near("log only: walk with the rifle out", WalkOf(g_player, g_rifle, false), 69.3, 0.001);
	Near("log only: run with the pistol out", RunOf(g_player, g_weapon, false), 308.0, 0.001);
	Check("log only: the player's cached speeds are left alone", At<UInt32>(g_cached, kCachedFlags) == 0x3041);
	g_word = 0x0201;          // forward, running
	g_npcWalks = true;
	At<UInt32>(g_npcMover, kMoverWord) = 0x0101;
	Frames(10);
	g_word = 0x1104;          // left, walking, jump
	Frames(5);
	Near("log only: a walk speed read returns the engine's value", g_lastRead, 84.7, 0.0001);
	g_word = 0;
	g_npcWalks = false;
	At<UInt32>(g_npcMover, kMoverWord) = 0;
	Frames(3);

	// ---- step M1: [Move] on
	At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
	WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1");
	Frames(45);
	Check("M1: the player's cached speeds are cleared when the setting changes", At<UInt32>(g_cached, kCachedFlags) == kOtherFlags);
	Near("M1: walk holstered", WalkOf(g_player, g_weapon, true), 119.0, 0.001);
	Near("M1: walk with the pistol out", WalkOf(g_player, g_weapon, false), 119.0, 0.001);
	Near("M1: walk with the rifle out", WalkOf(g_player, g_rifle, false), 119.0, 0.001);
	Near("M1: walk with nothing equipped", WalkOf(g_player, nullptr, true), 119.0, 0.001);
	Near("M1: run holstered", RunOf(g_player, g_weapon, true), 266.0, 0.001);
	Near("M1: run with the rifle out", RunOf(g_player, g_rifle, false), 266.0, 0.001);
	Near("M1: a drawn minigun keeps the engine's penalty", WalkOf(g_player, g_minigun, false), 107.1, 0.001);
	Near("M1: a holstered minigun does not", RunOf(g_player, g_minigun, true), 266.0, 0.001);
	Near("M1: sneak walk", WalkOf(g_player, g_weapon, false, true), 119.0 * 0.57, 0.001);
	Near("M1: sneak run", RunOf(g_player, g_weapon, true, true), 266.0 * 0.57, 0.001);
	g_speedMult = 80.f;
	Near("M1: SpeedMult stays the engine's", RunOf(g_player, g_weapon, false), 212.8, 0.001);
	g_speedMult = 100.f;
	Near("M1: another person walks at 119", WalkOf(g_npc, g_rifle, true), 119.0, 0.001);
	Near("M1: another person runs at 266", RunOf(g_npc, g_rifle, false), 266.0, 0.001);
	Near("M1: an actor that is not a person keeps the engine's speed", WalkOf(g_npc, nullptr, true, false, false), 77.0, 0.001);
	Setting(kGS_MoveBaseSpeed) = 90.f;
	Near("M1: another fMoveBaseSpeed does not move the walk", WalkOf(g_player, g_weapon, true), 119.0, 0.001);
	Near("M1: nor the run", RunOf(g_player, g_weapon, true), 266.0, 0.001);
	Setting(kGS_MoveBaseSpeed) = 77.f;
	Check("M1: the cached speeds of other people are not touched", At<UInt32>(g_npcCached, kCachedFlags) == 0x3000);

	At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
	WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1\r\niActors = 0\r\nfWalkSpeed = 130\r\nfRunSpeed = 250\r\niWeaponPenalty = 0");
	Frames(45);
	Check("M1: cleared again after a change of the values", At<UInt32>(g_cached, kCachedFlags) == kOtherFlags);
	Near("M1, changed values: walk", WalkOf(g_player, g_rifle, false), 130.0, 0.001);
	Near("M1, changed values: run", RunOf(g_player, g_rifle, false), 250.0, 0.001);
	Near("M1, iWeaponPenalty 0: a drawn minigun has no penalty", WalkOf(g_player, g_minigun, false), 130.0, 0.001);
	Near("M1, iActors 0: another person keeps the engine's walk", WalkOf(g_npc, g_rifle, true), 84.7, 0.001);
	Near("M1, iActors 0: and the engine's run", RunOf(g_npc, g_rifle, false), 277.2, 0.001);
	WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1\r\niWeaponPenalty = 2");
	Frames(45);
	Near("M1, iWeaponPenalty 2: the holstered bonus is back", WalkOf(g_player, g_rifle, true), 130.9, 0.001);
	Near("M1, iWeaponPenalty 2: the rifle penalty is back", RunOf(g_player, g_rifle, false), 239.4, 0.001);
	// ---- step M2: [Weight] on. The fake engine does not calculate speeds by itself, so the cached values
	// are set here as the game would have them with [Move] on: walk 119, run 266, sprint 430.92.
	{
		const float kStep = 473.f / 60.f;                 // fAccel over one frame of the fake game's 1/60 s
		const UInt32 kFwdRun = 0x0241, kStand = 0x0240;   // forward and running; standing with "always run" on
		auto held = []() { return At<UInt32>(g_mover, kPlayerMoverWord); };
		At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
		// the stop's gait switch is off here, so a stop keeps the run word to its end
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1", "bEnable = 1\r\nfGaitSwitchStop = 0");
		Frames(45);
		Check("M2: the player's cached speeds are cleared when [Weight] is switched on",
			At<UInt32>(g_cached, kCachedFlags) == kOtherFlags);
		At<float>(g_cached, kCachedWalkSpeed) = 119.f;
		At<float>(g_cached, kCachedRunSpeed) = 266.f;
		At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
		Near("M2: the run formula gives the plugin the run speed without the sprint", RunOf(g_player, g_weapon, true), 266.0, 0.001);

		// start
		g_word = kFwdRun;
		Frame();
		Check("M2 start: the word passes", held() == kFwdRun);
		Near("M2 start, frame 1: the speed read is the current speed", g_lastRead, kStep, 0.01);
		Frames(14);
		Near("M2 start, frame 15", g_lastRead, 15 * kStep, 0.05);
		Frames(30);
		Near("M2: the run speed is reached and kept", g_lastRead, 266.0, 0.001);
		// stop: the last direction is kept while the speed falls
		g_word = kStand;
		Frame();
		Check("M2 stop, frame 1: the engine still sees forward and running", held() == kFwdRun);
		Near("M2 stop, frame 1: the speed falls", g_lastRead, 266.0 - kStep, 0.05);
		Frames(20);
		Check("M2 stop, frame 21: still held", held() == kFwdRun);
		Near("M2 stop, frame 21", g_lastRead, 266.0 - 21 * kStep, 0.1);
		Frames(15);
		Check("M2 stop: under 20 units/s the real word passes", held() == kStand);
		// sprint: the engine's run speed carries Enhanced Movement's perk
		At<float>(g_cached, kCachedRunSpeed) = 430.92f;
		g_word = kFwdRun;
		Frames(66);
		Near("M2 sprint from standing: the run speed after 1.1 s", g_lastRead, 266.0, 1.5);
		Frames(60);
		Near("M2 sprint: 100 units/s2 above the run speed", g_lastRead, 366.0, 1.5);
		At<float>(g_cached, kCachedRunSpeed) = 266.f;
		Frames(6);
		Near("M2 sprint key released: falls at 473 units/s2", g_lastRead, 366.0 - 6 * kStep, 1.5);
		Frames(10);
		Near("M2 sprint key released: back at the run speed", g_lastRead, 266.0, 0.001);
		// a jump: the air is the engine's
		g_word = kStand;
		Frames(40);
		g_word = kFwdRun;
		Frames(5);
		Near("M2 before the jump: five frames into the start", g_lastRead, 5 * kStep, 0.05);
		At<UInt32>(g_ctrl, kCtrlState) = 1;
		Frame();
		At<UInt32>(g_ctrl, kCtrlState) = 2;
		Frames(10);
		g_word = kStand;
		Frame();
		Check("M2 in the air: a released key passes at once", held() == kStand);
		g_word = kFwdRun;
		Frames(3);
		At<UInt32>(g_ctrl, kCtrlState) = 0;
		Frame();
		Near("M2 landing with the key held: the engine's speed, no second start", g_lastRead, 266.0, 0.001);
		// one frame off the ground on rough terrain changes nothing
		g_word = kStand;
		Frames(40);
		g_word = kFwdRun;
		Frames(5);
		At<UInt32>(g_ctrl, kCtrlState) = 2;
		Frame();
		At<UInt32>(g_ctrl, kCtrlState) = 0;
		Frame();
		Near("M2 a bump during the start: the start goes on", g_lastRead, 7 * kStep, 0.05);
		Frames(40);
		g_word = kStand;
		Frames(3);
		At<UInt32>(g_ctrl, kCtrlState) = 2;
		Frame();
		Check("M2 a bump during the stop: the direction stays held", held() == kFwdRun);
		Frames(5);
		Check("M2 a fall during the stop: the real word passes after the grace time", held() == kStand);
		At<UInt32>(g_ctrl, kCtrlState) = 0;
		Frames(2);
		Check("M2 landing with no key: nothing is held", held() == kStand);
		// a menu: no control frames for a third of a second, then the engine's speed at once
		g_word = kFwdRun;
		Frames(40);
		g_word = kStand;
		Frames(2);
		Check("M2 before the menu: stopping", held() == kFwdRun);
		g_menu = true;
		Frames(20);
		g_menu = false;
		Frame();
		Check("M2 after a menu with no key: the stop does not go on", held() == kStand);
		g_menu = true;
		Frames(20);
		g_menu = false;
		g_word = kFwdRun;
		Frame();
		Near("M2 after a menu with the key held: the engine's speed", g_lastRead, 266.0, 0.001);
		g_word = kStand;
		Frames(40);
		// moving while aiming with a rifle: 0.69 of the walk speed
		At<UInt8>(g_weapon, kWeapType) = 5;
		At<UInt8>(g_process, kProcAiming) = 1;
		g_word = 0x0141;
		Frames(40);
		Near("M2 aim walk with a rifle", g_lastRead, 119.0 * 0.69, 0.01);
		At<UInt8>(g_weapon, kWeapType) = 3;
		Frames(10);
		Near("M2 aim walk with a pistol", g_lastRead, 119.0, 0.01);
		At<UInt8>(g_process, kProcAiming) = 0;
		g_word = kStand;
		Frames(40);
		// states the plugin does not manage
		g_word = kFwdRun;
		g_sit = 1;
		Frames(2);
		Near("M2 seated: the engine's speed", g_lastRead, 266.0, 0.001);
		g_sit = 0;
		g_word = kStand;
		Frames(40);
		// the gait switch
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1", "bEnable = 1\r\nfGaitSwitchStart = 150");
		Frames(45);
		g_word = kFwdRun;
		Frames(5);
		Check("M2 gait switch at the start: the walk word at the low end", held() == 0x0141);
		Frames(30);
		Check("M2 gait switch at the start: the run word above it", held() == kFwdRun);
		g_word = kStand;
		Frames(10);
		Check("M2 gait switch for the stop (150 as built): the run word above it", held() == kFwdRun);
		Frames(8);
		Check("M2 gait switch for the stop: the walk word under it, the direction kept", held() == 0x0141);
		g_word = 0;
		Frames(40);
		// [Weight] off again: the engine's speed at once
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", "bEnable = 1");
		Frames(45);
		g_word = kFwdRun;
		Frame();
		Near("[Weight] off: a speed read returns the engine's value", g_lastRead, 266.0, 0.001);
		g_word = 0;
		Frame();
		Check("[Weight] off: the word passes", held() == 0);
		At<float>(g_cached, kCachedWalkSpeed) = 84.7f;
		At<float>(g_cached, kCachedRunSpeed) = 338.8f;
	}

	// ---- probe T (version 7): the orbit yaw or the seated rotation held at an angle; the heading turned
	// while a direction is held, with the turn taken back so the view stays
	{
		const char* move = "bEnable = 1";
		At<UInt8>(g_player, kPcThird) = 1;
		At<UInt8>(g_player, kPcWantThird) = 1;
		At<UInt8>(kVanityFlag) = 0;
		At<float>(g_player, kRefHeading) = 1.f;
		At<float>(kOrbitYaw) = 0.f;
		At<float>(g_player, kPcSeatedRotation) = 0.f;
		g_word = 0;
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1\r\niProbeTurn = 1\r\nfProbeTurnDeg = 90", move);
		Frames(45);
		Near("probe T mode 1: the orbit yaw is held at 90 degrees", At<float>(kOrbitYaw), 1.5708, 0.0001);
		Near("probe T mode 1: the heading is left alone", At<float>(g_player, kRefHeading), 1.0, 0.0001);
		At<float>(kOrbitYaw) = 0.f;   // the engine writes it
		Frame();
		Near("probe T mode 1: written again after a write from outside", At<float>(kOrbitYaw), 1.5708, 0.0001);
		At<UInt8>(kVanityFlag) = 1;
		At<float>(kOrbitYaw) = 0.3f;
		Frames(2);
		Near("probe T mode 1: the vanity camera keeps its own orbit yaw", At<float>(kOrbitYaw), 0.3, 0.0001);
		At<UInt8>(kVanityFlag) = 0;
		Frames(2);
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1\r\niProbeTurn = 2\r\nfProbeTurnDeg = 90", move);
		Frames(45);
		Near("probe T mode 2: the orbit yaw is zero again", At<float>(kOrbitYaw), 0.0, 0.0001);
		Near("probe T mode 2: the seated rotation is held at 90 degrees", At<float>(g_player, kPcSeatedRotation), 1.5708, 0.0001);
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1\r\niProbeTurn = 4\r\nfProbeTurnRate = 90", move);
		Frames(45);
		Near("probe T mode 4: the seated rotation is zero again", At<float>(g_player, kPcSeatedRotation), 0.0, 0.0001);
		float h0 = At<float>(g_player, kRefHeading);
		int calls0 = g_setRotation;
		g_word = 0x0241;
		Frames(60);
		Near("probe T mode 4: the heading turned 90 degrees in a second", At<float>(g_player, kRefHeading) - h0, 1.5708, 0.01);
		Near("probe T mode 4: the orbit yaw took the turn back", At<float>(kOrbitYaw), -1.5708, 0.01);
		Check("probe T mode 4: the heading went through the engine's setter", g_setRotation == calls0 + 60);
		g_word = 0;
		Frames(10);
		Near("probe T mode 4: no key, no turn", At<float>(g_player, kRefHeading) - h0, 1.5708, 0.01);
		At<UInt8>(g_player, kPcThird) = 0;
		At<UInt8>(g_player, kPcWantThird) = 0;
		Frames(2);
		Near("probe T mode 4, first person: the heading is the view's again", At<float>(g_player, kRefHeading), h0, 0.01);
		Near("probe T mode 4, first person: the orbit yaw is zero", At<float>(kOrbitYaw), 0.0, 0.0001);
		At<UInt8>(g_player, kPcThird) = 1;
		At<UInt8>(g_player, kPcWantThird) = 1;
		WriteIni(on, aimOn, "bLog = 1\r\nbLogMove = 1", move);
		Frames(45);
		Near("probe T off: the orbit yaw stays zero", At<float>(kOrbitYaw), 0.0, 0.0001);
	}

	// ---- version 8: [Agility]. Speed by Agility for every person [Move] applies to, the player's start and
	// stop by Agility with [Weight]. The fake image holds the game's actor value function at 0x66EF50.
	{
		const char* move = "bEnable = 1";
		const char* dbg = "bLog = 1\r\nbLogMove = 1";
		const char* agi = "bEnable = 1";
		const UInt32 kFwdRun = 0x0241, kStand = 0x0240;
		auto flags = []() -> UInt32& { return At<UInt32>(g_cached, kCachedFlags); };
		g_playerAgility = 10.f;
		g_npcAgility = 1.f;
		g_word = 0;
		Near("[Agility] off, Agility 10: the run is version 7's", RunOf(g_player, g_weapon, true), 266.0, 0.001);
		Near("[Agility] off, Agility 1: another person's run is version 7's", RunOf(g_npc, g_rifle, false), 266.0, 0.001);
		Frames(3);
		Check("[Agility] off: the game's actor value function is never called", g_avCalls == 0);

		g_playerAgility = 5.f;
		flags() = 0x3000 | kOtherFlags;
		WriteIni(on, aimOn, dbg, move, nullptr, agi);
		Frames(45);
		Check("Agility: the player's cached speeds are cleared when the layer is switched on", flags() == kOtherFlags);
		Near("Agility 5: run", RunOf(g_player, g_weapon, true), 266.0, 0.001);
		Near("Agility 5: walk", WalkOf(g_player, g_weapon, true), 119.0, 0.001);
		Near("Agility 1, another person: run", RunOf(g_npc, g_rifle, false), 239.4, 0.001);
		Near("Agility 1, another person: the walk does not change", WalkOf(g_npc, g_rifle, true), 119.0, 0.001);
		int calls = g_avCalls;
		Near("Agility: an actor that is not a person keeps the engine's speed", RunOf(g_npc, nullptr, true, false, false), 308.0, 0.001);
		Check("Agility: and its Agility is not read", g_avCalls == calls);
		// a change while playing: the control frame sees it and the player's speeds are calculated again
		flags() = 0x3000 | kOtherFlags;
		Frames(2);
		Check("Agility unchanged: the cached speeds stay", flags() == (0x3000 | kOtherFlags));
		g_playerAgility = 10.f;
		Frames(2);
		Check("Agility changed while playing: the player's cached speeds are cleared", flags() == kOtherFlags);
		Near("Agility 10: run", RunOf(g_player, g_weapon, true), 299.25, 0.001);
		Near("Agility 10: sneak run", RunOf(g_player, g_weapon, true, true), 299.25 * 0.57, 0.001);
		Near("Agility 10: a drawn minigun keeps the engine's penalty", RunOf(g_player, g_minigun, false), 299.25 * 0.9, 0.001);
		Near("Agility 10: the walk does not change", WalkOf(g_player, g_weapon, true), 119.0, 0.001);
		g_playerAgility = 14.f;
		Near("Agility above 10 counts as 10", RunOf(g_player, g_weapon, true), 299.25, 0.001);
		g_playerAgility = 0.f;
		Near("Agility under 1 counts as 1", RunOf(g_player, g_weapon, true), 239.4, 0.001);
		g_playerAgility = 10.f;
		Frames(2);
		// other shares, and the player only
		WriteIni(on, aimOn, dbg, "bEnable = 1\r\niActors = 0", nullptr, "bEnable = 1\r\nfRunPerPoint = 0.04\r\nfWalkPerPoint = 0.01");
		Frames(45);
		Near("Agility 10, fRunPerPoint 0.04: run", RunOf(g_player, g_weapon, true), 266.0 * 1.2, 0.001);
		Near("Agility 10, fWalkPerPoint 0.01: walk", WalkOf(g_player, g_weapon, true), 119.0 * 1.05, 0.001);
		calls = g_avCalls;
		Near("iActors 0: another person keeps the engine's run", RunOf(g_npc, g_rifle, false), 277.2, 0.001);
		Check("iActors 0: and that person's Agility is not read", g_avCalls == calls);

		// the start and the stop with [Weight]: the four rates times 1 + d x 0.06, the stop time over it.
		// The fake engine does not calculate speeds, so the cached run speed is set as the game would have it.
		WriteIni(on, aimOn, dbg, move, "bEnable = 1\r\nfGaitSwitchStop = 0", agi);
		Frames(45);
		auto held = []() { return At<UInt32>(g_mover, kPlayerMoverWord); };
		struct Case { float agility, run, factor; };
		const Case cases[] = { { 10.f, 299.25f, 1.3f }, { 1.f, 239.4f, 0.76f } };
		for (const Case& k : cases) {
			char what[112];
			g_playerAgility = k.agility;
			g_word = kStand;
			Frames(2);
			At<float>(g_cached, kCachedWalkSpeed) = 119.f;
			At<float>(g_cached, kCachedRunSpeed) = k.run;
			flags() = 0x3000 | kOtherFlags;
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f: the run formula gives the run speed for the weight", k.agility);
			Near(what, RunOf(g_player, g_weapon, true), k.run, 0.001);
			double rise = 473.0 * k.factor / 60.0;
			g_word = kFwdRun;
			Frame();
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f, start, frame 1: fAccel times %.2f", k.agility, k.factor);
			Near(what, g_lastRead, rise, 0.02);
			Frames(9);
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f, start, frame 10", k.agility);
			Near(what, g_lastRead, 10 * rise, 0.1);
			Frames(80);
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f: the run speed is reached", k.agility);
			Near(what, g_lastRead, k.run, 0.001);
			// the stop: 0.8 x the run speed over (fStopTime / factor), per frame
			double fall = 0.8 * k.run / (0.45 / k.factor) / 60.0;
			g_word = kStand;
			Frame();
			Check("Agility: the stop keeps the direction", held() == kFwdRun);
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f, stop, frame 1: fStopTime over %.2f", k.agility, k.factor);
			Near(what, g_lastRead, k.run - fall, 0.05);
			Frames(9);
			_snprintf_s(what, sizeof(what), _TRUNCATE, "Agility %.0f, stop, frame 10", k.agility);
			Near(what, g_lastRead, k.run - 10 * fall, 0.2);
			Frames(60);
			Check("Agility: the stop ends and the real word passes", held() == kStand);
		}
		Check("Agility: the game's function was asked for actor value 10 on a known owner only", g_avWrong == 0 && g_avCalls > 100);
		// [Agility] off again with [Weight] on: version 7's start
		WriteIni(on, aimOn, dbg, move, "bEnable = 1\r\nfGaitSwitchStop = 0");
		Frames(45);
		calls = g_avCalls;
		At<float>(g_cached, kCachedRunSpeed) = 266.f;
		flags() = 0x3000 | kOtherFlags;
		Near("[Agility] off again: the run is version 7's", RunOf(g_player, g_weapon, true), 266.0, 0.001);
		g_word = kFwdRun;
		Frame();
		Near("[Agility] off again: the start is version 7's", g_lastRead, 473.0 / 60.0, 0.01);
		Frames(5);
		Check("[Agility] off again: the game's function is not called", g_avCalls == calls);
		g_word = 0;
		Frames(60);
		WriteIni(on, aimOn, dbg, move);
		Frames(45);
		At<float>(g_cached, kCachedWalkSpeed) = 84.7f;
		At<float>(g_cached, kCachedRunSpeed) = 338.8f;
		g_playerAgility = 5.f;
		g_npcAgility = 5.f;
	}

	// ---- version 11, step M3: [Turn]. A mouse turn (g_mouse) runs the engine's turn by an angle, the game's
	// bytes with the plugin's patch in them: while the plugin holds the view in the seated rotation, the turn
	// goes into the heading alone (version 13), so the view is always the heading plus the seated rotation.
	// [Aim] is off in this part, so its rows do not count as aim rows of the camera.
	{
		const char* dbg = "bLog = 1\r\nbLogMove = 1";
		const char* move = "bEnable = 1";
		const char* turnOn = "bEnable = 1";
		const UInt32 kStand = 0x0240, kW = 0x0241, kS = 0x0242, kD = 0x0248;
		const float kPiF = 3.14159265f, kHalfPi = 1.57079633f;
		auto held = []() { return At<UInt32>(g_mover, kPlayerMoverWord); };
		auto heading = []() -> float& { return At<float>(g_player, kRefHeading); };
		auto seat = []() -> float& { return At<float>(g_player, kPcSeatedRotation); };
		// radians between two yaws
		auto apart = [&](float a, float b) {
			float d = a - b;
			while (d > kPiF) d -= 2.f * kPiF;
			while (d < -kPiF) d += 2.f * kPiF;
			return fabsf(d);
		};
		auto viewAt = [&](float yaw) { return apart(heading() + seat(), yaw); };
		At<UInt8>(g_player, kPcThird) = 1;
		At<UInt8>(g_player, kPcWantThird) = 1;
		At<UInt8>(kVanityFlag) = 0;
		At<UInt8>(g_process, kProcWeaponOut) = 1;
		At<float>(g_cached, kCachedWalkSpeed) = 119.f;
		At<float>(g_cached, kCachedRunSpeed) = 266.f;
		At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
		heading() = 1.f;
		seat() = 0.f;
		g_word = kStand;
		int calls = g_setRotation;
		WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turnOn);
		Frames(45);
		Check("M3 standing with no key: the heading and the seated rotation are left alone", heading() == 1.f && seat() == 0.f &&
			g_setRotation == calls);
		// D: the body turns to the right of the view, the view stays, the engine sees forward
		g_word = kD;
		Frames(12);
		Near("M3, D for 0.2 s at the run speed: degrees the body has turned", (heading() - 1.f) * 57.29578, 44.84, 0.1);
		Check("M3: the view stays where it was", viewAt(1.f) < 0.0001f);
		Check("M3: the engine sees forward and running", held() == kW);
		Check("M3: the heading went through the engine's setter", g_setRotation == calls + 12);
		g_mouse = 0.5f;      // the engine's look code turns the player by the mouse
		Frame();
		Check("M3, a mouse turn of 0.5 rad with the body turned: the view has moved by it", viewAt(1.5f) < 0.0001f);
		// no key: the body keeps its yaw and the view turns around it
		g_word = 0x0260;     // the engine's turn bit is set
		Frames(5);
		float body = heading();
		g_mouse = 0.3f;
		Frame();
		Check("M3 no key: the body's yaw is written back and the view has moved", apart(heading(), body) < 0.00001f &&
			viewAt(1.8f) < 0.0001f);
		Check("M3 no key: the word passes without the turn bit", held() == kStand);
		g_word = kD;
		Frames(150);
		Check("M3, D held: the body is 90 degrees to the right of the view", apart(heading(), 1.8f + kHalfPi) < 0.001f);
		// version 12: mouse frames with the body 90 degrees from the view (the fault of version 11's first run:
		// every such frame doubled the seated rotation)
		{
			g_word = kStand;
			Frame();
			float bodyYaw = heading(), last = heading() + seat(), step = 0.f;
			Check("M3 before the mouse frames: the body is 90 degrees from the view", fabsf(fabsf(seat()) - kHalfPi) < 0.001f);
			for (int i = 0; i < 60; i++) {
				g_mouse = 0.003f;
				Frame();
				step = max(step, apart(heading() + seat(), last));
				last = heading() + seat();
			}
			Check("M3, 60 mouse frames of 0.003 rad, standing with the body turned: the view has moved by their sum",
				viewAt(1.98f) < 0.0002f);
			Check("M3, the same: no frame moved the view by more than the mouse did", step < 0.00305f);
			Check("M3, the same: the body kept its yaw", apart(heading(), bodyYaw) < 0.00001f);
			// running: the body follows the keys while the mouse turns the view back
			g_word = kD;
			step = 0.f;
			for (int i = 0; i < 60; i++) {
				g_mouse = -0.003f;
				Frame();
				step = max(step, apart(heading() + seat(), last));
				last = heading() + seat();
			}
			Check("M3, 60 mouse frames back while running D: the view is where it was", viewAt(1.8f) < 0.0002f);
			Check("M3, the same: no frame moved the view by more than the mouse did", step < 0.00305f);
			Check("M3, the same: the engine sees forward", held() == kW);
			Frames(150);
			Check("M3 after the mouse frames, D held: the body is 90 degrees to the right of the view",
				apart(heading(), 1.8f + kHalfPi) < 0.001f && viewAt(1.8f) < 0.0002f);
		}
		// aim: the body comes to the view in 0.1 s; until then the engine gets the direction nearest to the keys'
		At<UInt8>(g_process, kProcAiming) = 1;
		g_word = 0x0141;
		Frame();
		Check("M3 aim, frame 1: W is to the body's left", held() == 0x0144);
		Frames(3);
		Check("M3 aim, frame 4: forward and left", held() == 0x0145);
		Frames(2);
		Check("M3 aim: after 0.1 s the body is the view's and the word passes", apart(heading(), 1.8f) < 0.0001f && seat() == 0.f &&
			held() == 0x0141);
		calls = g_setRotation;
		g_mouse = 0.2f;      // the mouse while aiming: the engine's own turn
		Frames(3);
		Check("M3 aiming: nothing is written", g_setRotation == calls && seat() == 0.f && apart(heading(), 2.f) < 0.00001f);
		At<UInt8>(g_process, kProcAiming) = 0;
		g_word = kD;
		Frames(90);
		Check("M3 aim released, D held: the body turns toward D again", apart(heading(), 2.f + kHalfPi) < 0.03f && held() == kW);
		// attack: the body is the view's at once (version 13), and stays with the view for fAttackHold afterwards
		At<short>(g_process, kProcAnimAction) = 2;
		Frame();
		Check("M3 attack: the body is the view's in the first frame and the keys pass", apart(heading(), 2.f) < 0.0001f &&
			seat() == 0.f && held() == kD);
		Frames(5);
		At<short>(g_process, kProcAnimAction) = -1;
		Frames(50);
		Check("M3 attack hold: the body stays with the view", apart(heading(), 2.f) < 0.0001f && held() == kD);
		Frames(30);
		Check("M3 attack hold over: the body turns toward D", held() == kW && apart(heading(), 2.f) > 0.3f && viewAt(2.f) < 0.0001f);
		Frames(90);
		// version 13: a script turns the player while the body is turned, as B42 Recoil does in each frame of a
		// recoil: it reads the heading and writes it back with its angle added. The view turns by that angle.
		// (Version 12 took such a heading as the view, and the view jumped to the body.)
		{
			heading() += 0.2f;
			Frame();
			Check("M3, a script's turn of 0.2 rad with the body turned: the view has moved by it", viewAt(2.2f) < 0.0001f &&
				fabsf(fabsf(seat()) - kHalfPi) < 0.25f);   // and the body is still turned away from it
			heading() -= 0.2f;
			Frame();
			Check("M3, the script's turn back: the view is where it was", viewAt(2.f) < 0.0001f);
			g_word = kStand;
			Frame();
			float bodyYaw = heading(), last = heading() + seat(), step = 0.f;
			for (int i = 0; i < 30; i++) {
				heading() += i < 15 ? 0.004f : -0.004f;      // a recoil and its return
				Frame();
				step = max(step, apart(heading() + seat(), last));
				last = heading() + seat();
			}
			Check("M3, a recoil of 15 frames and its return, standing with the body turned: the view is where it was",
				viewAt(2.f) < 0.0002f);
			Check("M3, the same: no frame moved the view by more than the script did", step < 0.00405f);
			Check("M3, the same: the body kept its yaw", apart(heading(), bodyYaw) < 0.00001f);
			heading() += 0.004f;
			g_mouse = 0.003f;
			Frame();
			Check("M3, a script's turn and the mouse in one frame: the view has moved by both", viewAt(2.007f) < 0.0001f &&
				apart(heading(), bodyYaw) < 0.00001f);
			heading() -= 0.007f;
			Frame();
			// the player put somewhere else with the heading left as it was (setpos): nothing of the view changes
			float* pos = &At<float>(g_player, kRefPos);
			pos[0] += 3000.f;
			Frame();
			Check("M3, the player moved 3000 units with the heading left alone: body and view stay", viewAt(2.f) < 0.0001f &&
				apart(heading(), bodyYaw) < 0.00001f);
			// a door: another place and a heading with it. The player faces that heading there.
			pos[0] -= 3000.f;
			heading() = 0.5f;
			Frame();
			Check("M3, a door with the body turned: the heading it gives is the body's yaw and the view",
				apart(heading(), 0.5f) < 0.0001f && fabsf(seat()) < 0.0001f);
			pos[1] += 400.f;
			heading() = 2.f;
			Frame();
			Check("M3, a second door: again", apart(heading(), 2.f) < 0.0001f && fabsf(seat()) < 0.0001f);
			pos[1] -= 400.f;
			g_word = kD;
			Frames(90);
			Check("M3 after the doors: the view is there and the body turns toward D", viewAt(2.f) < 0.0001f &&
				apart(heading(), 2.f + kHalfPi) < 0.03f && held() == kW);
		}
		// The shot of version 12's run (reference/wildcard/p2/v12/de/e-P): S held, the body turned around, an
		// attack starts, and from the shot on B42 Recoil turns the player each frame. The body is the view's in
		// the attack's first control frame, so the script reads the view, and its turns move the view by
		// themselves.
		{
			g_word = kS;
			Frames(200);
			Check("M3 before the shot, S held: the body is 180 degrees from the view", apart(heading(), 2.f + kPiF) < 0.01f &&
				viewAt(2.f) < 0.0001f && held() == kW);
			At<short>(g_process, kProcAnimAction) = 2;
			Frame();
			Check("M3 the shot: in the attack's first control frame the heading is the view and S passes",
				apart(heading(), 2.f) < 0.0001f && seat() == 0.f && held() == kS);
			Frame();
			At<short>(g_process, kProcAnimAction) = 4;
			float last = heading() + seat(), step = 0.f;
			for (int i = 0; i < 10; i++) {
				heading() += i < 5 ? 0.003f : -0.003f;
				Frame();
				step = max(step, apart(heading() + seat(), last));
				last = heading() + seat();
			}
			Check("M3 the shot: ten frames of the script's recoil and return leave the view where it was",
				viewAt(2.f) < 0.0002f && seat() == 0.f);
			Check("M3 the shot: no frame moved the view by more than the script did", step < 0.00305f);
			At<short>(g_process, kProcAnimAction) = -1;
			g_word = kD;
			Frames(160);
			Check("M3 after the shot and its hold, D held: the body is 90 degrees to the right of the view",
				viewAt(2.f) < 0.0002f && apart(heading(), 2.f + kHalfPi) < 0.03f && held() == kW);
		}
		// first person: at once
		At<UInt8>(g_player, kPcThird) = 0;
		At<UInt8>(g_player, kPcWantThird) = 0;
		Frame();
		Check("M3 first person: the body is the view at once and the keys pass", apart(heading(), 2.f) < 0.0001f && seat() == 0.f &&
			held() == kD);
		At<UInt8>(g_player, kPcThird) = 1;
		At<UInt8>(g_player, kPcWantThird) = 1;
		Frames(90);
		// seated: the heading is the seat's, the seated rotation the engine's
		calls = g_setRotation;
		g_sit = 1;
		Frame();
		Check("M3 seated: the seated rotation is zero and the heading is not written", seat() == 0.f && g_setRotation == calls &&
			apart(heading(), 2.f + kHalfPi) < 0.03f);
		seat() = 0.4f;       // the engine lets a seated player look around
		Frames(3);
		Check("M3 seated: the engine's seated rotation is left alone", seat() == 0.4f && g_setRotation == calls);
		g_sit = 4;           // seated: the look code turns the seated rotation, not the heading
		g_mouse = 0.2f;
		Frame();
		Check("M3 seated, a mouse turn: the seated rotation takes it and the plugin writes nothing", fabsf(seat() - 0.6f) < 0.00001f &&
			g_setRotation == calls && apart(heading(), 2.f + kHalfPi) < 0.03f);
		seat() = 0.f;
		heading() = 2.f;
		g_sit = 0;
		Frames(90);
		// camera frames without control frames
		g_menu = true;
		Frame();
		Check("M3, one camera frame without a control frame: nothing changes", fabsf(seat()) > 1.f);
		Frame();
		Check("M3, two camera frames without a control frame: body and view are put together", seat() == 0.f &&
			apart(heading(), 2.f) < 0.0001f);
		g_menu = false;
		Frames(90);
		// Version 14, the talk of version 13's run (reference/wildcard/p2/v13/j/): the body 180 degrees from the
		// view; then, with no control frame after it, the talk's start (the game's bytes at 0x961D90 with the
		// plugin's patch in them), the switch to first person with Stewie's cut, and the engine's turn to the
		// speaker; at the end the engine writes back the seated rotation it kept. (Version 13: the view jumped
		// 65 degrees at the start and ended 180 degrees away from the speaker.)
		{
			float& kept = At<float>(kTalkSeatKept);
			int talks = g_actorTalks;
			g_word = kS;
			Frames(200);
			g_word = kStand;
			Frames(3);
			Check("M3 before the talk: the body is 180 degrees from the view", apart(heading(), 2.f + kPiF) < 0.01f &&
				viewAt(2.f) < 0.0001f && fabsf(seat()) > 3.f);
			g_menu = true;
			EngineTalk(true);
			Check("M3 talk start with the body turned: body and view are together at once", apart(heading(), 2.f) < 0.0001f &&
				seat() == 0.f);
			Check("M3 talk start: what the engine keeps over the talk is zero, and the actor's part ran", kept == 0.f &&
				g_actorTalks == talks + 1 && g_actorTalkArg == 1);
			At<UInt8>(g_player, kPcThird) = 0;
			At<UInt8>(g_player, kPcWantThird) = 0;
			StewieCut();
			EngineTurnBy(g_player, 0.003f);
			At<UInt8>(kMenuVisible + kMenuDialog) = 1;
			Frame();
			Check("M3 talk, its first frame: the view has moved by the engine's turn to the speaker and no more",
				viewAt(2.003f) < 0.0001f && seat() == 0.f);
			for (int i = 0; i < 99; i++) {
				EngineTurnBy(g_player, 0.003f);
				Frame();
			}
			Check("M3 talk: the engine has turned the view to the speaker", viewAt(2.3f) < 0.0005f && seat() == 0.f);
			EngineTalk(false);
			Frame();
			Check("M3 talk end: the view stays on the speaker", viewAt(2.3f) < 0.0005f && seat() == 0.f &&
				g_actorTalks == talks + 2 && g_actorTalkArg == 0);
			At<UInt8>(kMenuVisible + kMenuDialog) = 0;
			At<UInt8>(g_player, kPcThird) = 1;
			At<UInt8>(g_player, kPcWantThird) = 1;
			g_menu = false;
			Frames(30);
			Check("M3 after the talk, third person again: body and view on the speaker", viewAt(2.3f) < 0.0005f &&
				apart(heading(), 2.3f) < 0.0005f);
			// a talk's end while the plugin holds the view: the plugin's value stays
			g_word = kD;
			Frames(150);
			float mine = seat();
			kept = 0.9f;
			EngineTalk(false);
			Check("M3, a talk's end while the plugin holds the view: the seated rotation and the view stay", seat() == mine &&
				fabsf(fabsf(mine) - kHalfPi) < 0.01f && viewAt(2.3f) < 0.0005f);
			kept = 0.f;
			Frames(5);
			Check("M3, the same, five frames on: the body is still 90 degrees to the right of the view",
				apart(heading(), 2.3f + kHalfPi) < 0.001f && viewAt(2.3f) < 0.0005f);
			// Stewie's cut outside a talk: the body more than 2 rad from the view and a switch to first person.
			// (1) A control frame comes next.
			g_word = kS;
			Frames(200);
			Check("M3 before the cut: the body is 180 degrees from the view", fabsf(seat()) > 3.f && viewAt(2.3f) < 0.0005f);
			At<UInt8>(g_player, kPcThird) = 0;
			At<UInt8>(g_player, kPcWantThird) = 0;
			StewieCut();
			Check("the stand-in cuts the seated rotation to 2 rad, as the tweak does", fabsf(seat()) == 2.f);
			Frame();
			Check("M3, the seated rotation cut at a switch to first person, a control frame next: the view has not moved",
				viewAt(2.3f) < 0.0005f && seat() == 0.f && apart(heading(), 2.3f) < 0.0005f);
			At<UInt8>(g_player, kPcThird) = 1;
			At<UInt8>(g_player, kPcWantThird) = 1;
			Frames(200);
			// (2) No control frame comes (a menu): the camera frame finds the cut.
			Check("M3 before the second cut: the body is 180 degrees from the view", fabsf(seat()) > 3.f && viewAt(2.3f) < 0.0005f);
			g_menu = true;
			At<UInt8>(g_player, kPcThird) = 0;
			At<UInt8>(g_player, kPcWantThird) = 0;
			StewieCut();
			Frame();
			Check("M3, the same with no control frame after it: the view has not moved", viewAt(2.3f) < 0.0005f &&
				seat() == 0.f && apart(heading(), 2.3f) < 0.0005f);
			g_menu = false;
			At<UInt8>(g_player, kPcThird) = 1;
			At<UInt8>(g_player, kPcWantThird) = 1;
			g_word = kStand;
			Frames(30);
			// a seated player's talk is the engine's: its seated rotation is kept and written back
			calls = g_setRotation;
			g_sit = 4;
			Frame();
			seat() = 0.4f;       // the seated player has looked around
			Frame();
			EngineTalk(true);
			Check("M3, a seated player's talk starts: the engine keeps its own seated rotation", seat() == 0.4f && kept == 0.4f);
			seat() = 0.9f;       // the talk turns the look to the speaker
			Frame();
			EngineTalk(false);
			Check("M3, a seated player's talk ends: the engine's value is written back and the plugin writes nothing",
				seat() == 0.4f && g_setRotation == calls);
			kept = 0.f;
			seat() = 0.f;
			heading() = 2.f;
			g_sit = 0;
			g_word = kD;
			Frames(90);
		}
		// iStates 0: only with a weapon out and not sneaking
		WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, "bEnable = 1\r\niStates = 0");
		Frames(45);
		Check("M3 iStates 0, weapon out: the rule", held() == kW && apart(heading(), 2.f + kHalfPi) < 0.03f);
		At<UInt8>(g_process, kProcWeaponOut) = 0;
		Frames(7);
		Check("M3 iStates 0, holstered: the body is the view's and the keys pass", seat() == 0.f && apart(heading(), 2.f) < 0.0001f &&
			held() == kD);
		At<UInt8>(g_process, kProcWeaponOut) = 1;
		g_word = 0x0648;     // D, sneaking
		Frames(7);
		Check("M3 iStates 0, sneaking with the weapon out: the keys pass", seat() == 0.f && held() == 0x0648);
		g_word = kD;
		WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turnOn);
		Frames(45);
		g_word = 0x0648;
		Frames(90);
		Check("M3 iStates 1, sneaking: the rule, the sneak bit stays", held() == 0x0641 && apart(heading(), 2.f + kHalfPi) < 0.03f);
		// Version 15, the knockdown of version 14's play (reference/wildcard/p2/v14/play, frames 17780 and
		// 17781): the body turned, and the engine's setter does nothing for a knocked down player. The view
		// stays, held in the seated rotation. (Version 14 wrote zero there, and the view went to the body.)
		{
			g_word = kD;
			Frames(60);
			float bodyYaw = heading();
			Check("M3 before the knockdown: the body is 90 degrees to the right of the view", apart(bodyYaw, 2.f + kHalfPi) < 0.03f &&
				viewAt(2.f) < 0.0001f);
			int refused = g_setRefused;
			At<signed char>(g_process, kProcKnocked) = 1;
			Frame();
			Check("M3 knocked down with the body turned: the engine does not take the heading, and the view stays",
				g_setRefused == refused + 1 && apart(heading(), bodyYaw) < 0.00001f && viewAt(2.f) < 0.0001f && fabsf(seat()) > 1.f);
			Check("M3 knocked down: the keys pass", held() == kD);
			Frames(30);
			Check("M3 knocked down, 30 frames on: body and view as they were", apart(heading(), bodyYaw) < 0.00001f &&
				viewAt(2.f) < 0.0001f);
			// the engine turns the lying body (here before the control function, which takes the turned view first):
			// version 17's camera frame gives the angle back, so the body takes the turn and the view stays. Until
			// version 16 the view turned by the same angle, as it does without the plugin.
			heading() += 1.f;
			Frame();
			Check("M3 knocked down, the engine turns the heading by 1 rad: the body takes it and the view stays",
				viewAt(2.f) < 0.0001f && apart(heading(), bodyYaw + 1.f) < 0.00001f && apart(g_cameraYaw, 2.f) < 0.0001f);
			heading() -= 1.f;
			Frame();
			Check("M3 knocked down, the engine turns the heading back: the view stays", viewAt(2.f) < 0.0001f &&
				apart(heading(), bodyYaw) < 0.00001f && apart(g_cameraYaw, 2.f) < 0.0001f);
			// camera frames without control frames change nothing while the heading is not taken
			g_menu = true;
			Frames(3);
			Check("M3 knocked down, three camera frames without a control frame: body and view as they were",
				apart(heading(), bodyYaw) < 0.00001f && viewAt(2.f) < 0.0001f);
			g_menu = false;
			At<signed char>(g_process, kProcKnocked) = 0;
			g_word = kStand;
			Frames(5);
			Check("M3 up again, no key: the body stands turned and the view is where it was", apart(heading(), bodyYaw) < 0.00001f &&
				viewAt(2.f) < 0.0001f);
			// not alive: the setter does nothing either
			refused = g_setRefused;
			At<UInt32>(g_player, kActorLifeState) = 1;
			Frames(3);
			Check("M3 not alive with the body turned: the view stays", g_setRefused == refused + 3 &&
				apart(heading(), bodyYaw) < 0.00001f && viewAt(2.f) < 0.0001f);
			At<UInt32>(g_player, kActorLifeState) = 0;
			Frames(3);
		}
		// Version 17, the getting up (reference/wildcard/p2/v15/knock/): the knocked state is 1 while the body
		// flies and lies, 5 for two frames, 6 while the character gets up, then 0, and the engine writes a new
		// heading in the frame the state goes from 5 to 6, after that frame's control function (g_bodyTurn). The
		// plugin's camera frame gives the angle back to the view, through the seated rotation and through the look
		// heading the engine stored for this frame's camera (g_cameraYaw is what the camera is built from).
		{
			auto knocked = []() -> signed char& { return At<signed char>(g_process, kProcKnocked); };
			// down, the two frames of state 5, and the frame the engine turns the body in
			auto fall = [&](float lie) {
				knocked() = 1;
				Frames(20);
				knocked() = 5;
				Frames(2);
				knocked() = 6;
				g_bodyTurn = lie;
				Frame();
			};
			auto firstPerson = [](bool on) {
				At<UInt8>(g_player, kPcThird) = on ? 0 : 1;
				At<UInt8>(g_player, kPcWantThird) = on ? 0 : 1;
			};
			// (a) push90 of version 15's run: the body 90 degrees right of the view, turned by +88.16 degrees
			g_word = kStand;
			Frames(3);
			float bodyYaw = heading();
			Check("M3 before the getting up: the body is 90 degrees to the right of the view", apart(bodyYaw, 2.f + kHalfPi) < 0.03f &&
				viewAt(2.f) < 0.0001f);
			fall(1.5387f);
			Check("M3 getting up, the frame the engine turns the body in: the body takes the turn",
				apart(heading(), bodyYaw + 1.5387f) < 0.00001f);
			Check("M3 getting up, that frame: the view stays", viewAt(2.f) < 0.0001f);
			Check("M3 getting up, that frame: the camera is built from the view as it was", apart(g_cameraYaw, 2.f) < 0.0001f);
			Frames(40);
			Check("M3 getting up, 40 frames on: body and view as they were", apart(heading(), bodyYaw + 1.5387f) < 0.00001f &&
				viewAt(2.f) < 0.0001f && apart(g_cameraYaw, 2.f) < 0.0001f);
			knocked() = 0;
			Frames(5);
			Check("M3 up again, no key: the body stands as the engine turned it, the view where it was",
				apart(heading(), bodyYaw + 1.5387f) < 0.00001f && viewAt(2.f) < 0.0001f);
			g_word = kW;
			Frames(150);
			Check("M3 up again, W held: the body turns to the view", apart(heading(), 2.f) < 0.001f && viewAt(2.f) < 0.0001f &&
				held() == kW);
			// (b) a knockdown with body and view together (a moment in first person brings them together): version
			// 15 held nothing there, and the view turned with the body
			g_word = kStand;
			firstPerson(true);
			Frames(3);
			firstPerson(false);
			Frames(3);
			Check("M3 before the second knockdown: body and view together", seat() == 0.f && apart(heading(), 2.f) < 0.0001f);
			fall(-0.26f);
			Check("M3 getting up with body and view together before: the body takes the turn and the view stays",
				apart(heading(), 2.f - 0.26f) < 0.00001f && viewAt(2.f) < 0.0001f && apart(g_cameraYaw, 2.f) < 0.0001f &&
				fabsf(seat() - 0.26f) < 0.0001f);
			Frames(10);
			knocked() = 0;
			Frames(5);
			Check("M3 up again after it: the body stands turned, the view where it was", apart(heading(), 2.f - 0.26f) < 0.00001f &&
				viewAt(2.f) < 0.0001f);
			// (c) the switch off is version 16: the view turns with the body
			WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, "bEnable = 1\r\nbGetUpKeepsView = 0");
			Frames(45);
			float bodyC = heading();
			fall(0.5f);
			Check("bGetUpKeepsView = 0, the frame the engine turns the body in: the view turns with it, as in version 16",
				apart(heading(), bodyC + 0.5f) < 0.00001f && viewAt(2.5f) < 0.0001f && apart(g_cameraYaw, 2.5f) < 0.0001f);
			Frames(10);
			Check("bGetUpKeepsView = 0, 10 frames on: the view is where the engine turned it", viewAt(2.5f) < 0.0001f);
			knocked() = 0;
			Frames(5);
			// (d) a knockdown that starts in first person, with the switch on. Version 18: the fake engine does what
			// the game did in version 17's take (reference/wildcard/p4/v17/knock/, first90): it shows the knockdown
			// in third person. The wanted view goes to third person in the frame the player falls and the view flag 3
			// frames later; 5 frames after the player is up the wanted view goes back, and the view flag 2 frames
			// after that. So the rule acts as it does in third person: the body takes the engine's turn and the view
			// stays; back in first person body and view are together where the view was. (Until version 17 this part
			// kept the player in first person through the knockdown and expected version 16's result.)
			WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turnOn);
			Frames(45);
			firstPerson(true);
			Frames(3);
			Check("M3 first person: body and view together at the view", seat() == 0.f && apart(heading(), 2.5f) < 0.0001f);
			knocked() = 1;
			At<UInt8>(g_player, kPcWantThird) = 1;
			Frames(3);
			At<UInt8>(g_player, kPcThird) = 1;
			Frames(17);
			Check("M3 knocked down from first person, lying in third person: body and view as they were", seat() == 0.f &&
				apart(heading(), 2.5f) < 0.0001f);
			knocked() = 5;
			Frames(2);
			knocked() = 6;
			g_bodyTurn = 0.4f;
			Frame();
			Check("M3 getting up after a fall in first person: the body takes the turn and the view stays",
				apart(heading(), 2.9f) < 0.00001f && viewAt(2.5f) < 0.0001f && apart(g_cameraYaw, 2.5f) < 0.0001f &&
				fabsf(seat() + 0.4f) < 0.0001f);
			Frames(10);
			knocked() = 0;
			Frames(5);
			Check("M3 up again, third person for 5 frames: the body stands turned, the view where it was",
				apart(heading(), 2.9f) < 0.00001f && viewAt(2.5f) < 0.0001f);
			At<UInt8>(g_player, kPcWantThird) = 0;
			Frames(2);
			At<UInt8>(g_player, kPcThird) = 0;
			Frames(3);
			Check("M3 back in first person after the getting up: body and view together where the view was", seat() == 0.f &&
				apart(heading(), 2.5f) < 0.0001f);
			heading() = 2.f;     // as it was before this part: body and view at 2 rad
			Frames(3);
			firstPerson(false);
			Frames(3);
			Check("M3 after the getting up's part: body and view at 2 rad", seat() == 0.f && apart(heading(), 2.f) < 0.0001f);
		}
		// Version 15, the chair of version 14's run (reference/wildcard/p2/v14/j/, chair3): the body 180
		// degrees from the view, E on a chair. The furniture's activation clears the seated rotation (the game's
		// bytes, reached through the plugin's patch), the engine gives the seat's heading a frame or two later,
		// and the player sits when a drawn weapon is put away. (Version 14: the camera frame after the clearing
		// looked along the body.)
		{
			g_word = kS;
			Frames(200);
			g_word = kStand;
			Frames(3);
			Check("M3 before the seat: the body is 180 degrees from the view", fabsf(seat()) > 3.f && viewAt(2.f) < 0.0001f);
			calls = g_setRotation;
			EngineSeat();
			Check("M3 a seat taken with the body turned: body and view are together at once, at the view",
				apart(heading(), 2.f) < 0.0001f && seat() == 0.f && g_setRotation == calls + 1);
			Frame();
			Check("M3 the frame after: the view has not moved", viewAt(2.f) < 0.0001f && seat() == 0.f);
			heading() = 2.4f;    // the seat's heading, while the player still stands and puts the weapon away
			Frames(40);
			Check("M3 while the weapon is put away: the heading the seat gave is left alone", heading() == 2.4f && seat() == 0.f &&
				g_setRotation == calls + 1);
			g_sit = 3;
			Frames(3);
			g_sit = 4;
			Frames(3);
			Check("M3 seated: the seat's heading, nothing written", heading() == 2.4f && seat() == 0.f && g_setRotation == calls + 1);
			g_sit = 0;
			heading() = 2.f;
			Frames(100);         // the two seconds after the seat's call are over
			Check("M3 standing again, no key: body and view at 2 rad", apart(heading(), 2.f) < 0.0001f && viewAt(2.f) < 0.0001f);
			// a talk started while the plugin holds the view with nothing between body and view: the talk passes
			// and no line is written for it (version 14 wrote "with the body turned")
			{
				float& kept = At<float>(kTalkSeatKept);
				int talks = g_actorTalks;
				EngineTalk(true);
				Check("M3 a talk started with body and view together: nothing moves, the actor's part runs", viewAt(2.f) < 0.0001f &&
					seat() == 0.f && kept == 0.f && g_actorTalks == talks + 1);
				EngineTalk(false);
				Check("M3 that talk's end: nothing moves", viewAt(2.f) < 0.0001f && seat() == 0.f && g_actorTalks == talks + 2);
			}
			// The engine clears the field of a standing player elsewhere (a sit that ends or fails), or the seat's
			// call is another plugin's: the control frame finds zero where the plugin wrote an angle. The view
			// stays and the body comes to it. (Version 14 took the view as the heading: it went to the body.)
			g_word = kS;
			Frames(200);
			g_word = kStand;
			Frames(3);
			Check("M3 before the clearing: the body is 180 degrees from the view", fabsf(seat()) > 3.f && viewAt(2.f) < 0.0001f);
			seat() = 0.f;
			Frame();
			Check("M3, the seated rotation of the standing player cleared by the engine: the view stays and the body comes to it",
				apart(heading(), 2.f) < 0.0001f && seat() == 0.f);
			g_word = kD;
			Frames(60);
			Check("M3 one second after it, D held: the body is still with the view and the keys pass", apart(heading(), 2.f) < 0.0001f &&
				seat() == 0.f && held() == kD);
			Frames(210);
			Check("M3 after the two seconds: the body turns toward D again", apart(heading(), 2.f + kHalfPi) < 0.03f &&
				viewAt(2.f) < 0.0001f && held() == kW);
		}
		// the layer switched off with the body turned
		g_word = kD;
		WriteIni(on, aimOff, dbg, move);
		Frames(45);
		Check("[Turn] switched off with the body turned: the body comes to the view and the keys pass", seat() == 0.f &&
			apart(heading(), 2.f) < 0.0001f && held() == kD);
		calls = g_setRotation;
		Frames(5);
		Check("[Turn] off: nothing is written", g_setRotation == calls && seat() == 0.f);
		// Version 15, the loads of version 14's run and play. The engine saves the seated rotation, so a save
		// made with the body turned holds the body's heading and the angle to the view. xNVSE says when a load
		// starts; camera frames come while it runs, with the save's values in the player; then the reset.
		// (1) [Turn] on, a save made with the body turned, loaded from another cell: body and view stay as
		// saved. (Version 14: a camera frame inside the load took the save's heading for a door's, or the reset
		// wrote zero; either way the view started along the body.)
		WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turnOn);
		Frames(45 + 90);
		Check("M3 before the load: the body is turned", fabsf(seat()) > 1.f);
		g_word = kStand;
		{
			const float kSavedBody = 0.3f, kSavedSeat = -1.2f, kSavedView = kSavedBody + kSavedSeat;
			float* pos = &At<float>(g_player, kRefPos);
			Message(6);          // kMessage_PreLoadGame
			pos[0] += 5000.f;
			heading() = kSavedBody;
			seat() = kSavedSeat;
			calls = g_setRotation;
			g_menu = true;
			Frames(3);           // camera frames inside the load, no control frame
			Check("M3 inside a load: the save's heading and seated rotation are left alone", heading() == kSavedBody &&
				seat() == kSavedSeat && g_setRotation == calls);
			g_menu = false;
			Frame();             // and a control frame inside it
			Check("M3 inside a load, a control frame: nothing is written either", heading() == kSavedBody && seat() == kSavedSeat &&
				g_setRotation == calls && held() == kStand);
			Message(8);          // kMessage_PostLoadGame
			g_menu = true;
			Frames(2);
			Check("M3 after the load of a save made with the body turned, before a control frame: nothing is written",
				heading() == kSavedBody && seat() == kSavedSeat && g_setRotation == calls);
			g_menu = false;
			Frames(5);
			Check("M3 after that load, no key: the saved body and the saved view stay", apart(heading(), kSavedBody) < 0.00001f &&
				viewAt(kSavedView) < 0.0001f);
			g_word = kW;
			Frames(150);
			Check("M3 after that load, W held: the body turns to the saved view", apart(heading(), kSavedView) < 0.001f &&
				viewAt(kSavedView) < 0.0001f && held() == kW);
			g_word = kStand;
			pos[0] -= 5000.f;
			Frames(3);
			// (2) the same save with [Turn] off: the body is turned to the saved view, once
			WriteIni(on, aimOff, dbg, move);
			Frames(45);
			Message(6);
			heading() = kSavedBody;
			seat() = kSavedSeat;
			Message(8);
			calls = g_setRotation;
			Frame();
			Check("[Turn] off, the load of a save made with the body turned: the body is turned to the saved view",
				seat() == 0.f && apart(heading(), kSavedView) < 0.0001f && g_setRotation == calls + 1);
			Frames(5);
			Check("[Turn] off, after that load: nothing more is written", seat() == 0.f && apart(heading(), kSavedView) < 0.0001f &&
				g_setRotation == calls + 1);
		}
		// (3) [Turn] on, a save made with body and view together: nothing is written
		WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turnOn);
		Frames(45);
		g_word = kD;
		Frames(90);
		Check("M3 before the third load: the body is turned", fabsf(seat()) > 1.f);
		g_word = kStand;
		Message(6);          // kMessage_PreLoadGame
		heading() = 0.7f;
		seat() = 0.f;
		Message(8);          // kMessage_PostLoadGame
		calls = g_setRotation;
		Frame();
		Check("M3 after the load of a save with body and view together: the save's heading is left alone", seat() == 0.f &&
			heading() == 0.7f && g_setRotation == calls);
		Frames(5);
		Check("M3 after that load, no key: nothing moves", seat() == 0.f && heading() == 0.7f);

		// the reverse, with [Weight] (the first weights: the stop takes 0.45 s for 90 to 10 %). The view is the
		// loaded heading, 0.7.
		const float kView = 0.7f;
		WriteIni(on, aimOff, dbg, move, "bEnable = 1\r\nfGaitSwitchStop = 0", nullptr, nullptr, turnOn);
		Frames(45);
		At<float>(g_cached, kCachedWalkSpeed) = 119.f;
		At<float>(g_cached, kCachedRunSpeed) = 266.f;
		At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
		g_word = kW;
		Frames(90);
		Near("M3 with the weight: forward at the run speed", g_lastRead, 266.0, 0.001);
		Check("M3 with the weight: the body is with the view", held() == kW && apart(heading(), kView) < 0.00001f && fabsf(seat()) < 0.00001f);
		g_word = kS;
		Frames(20);
		Check("M3 reverse, 20 frames after S: the brake holds forward and the body's yaw", held() == kW && apart(heading(), kView) < 0.00001f);
		Near("M3 reverse, 20 frames after S: the speed falls at the stop's rate", g_lastRead, 266.0 - 20 * (0.8 * 266.0 / 0.45 / 60.0), 0.5);
		Frames(100);
		Check("M3 reverse, two seconds after S: the body has turned around", held() == kW && apart(heading(), kView + kPiF) < 0.02f);
		Near("M3 reverse: at the run speed again", g_lastRead, 266.0, 0.001);
		Check("M3 reverse: the view never moved", viewAt(kView) < 0.001f);
		// in the air there is no brake
		At<UInt32>(g_ctrl, kCtrlState) = 1;
		Frame();
		At<UInt32>(g_ctrl, kCtrlState) = 2;
		g_word = kW;
		Frames(3);
		Check("M3 reverse in the air: no brake, the body turns at once", held() == kW && apart(heading(), kView + kPiF) > 0.1f);
		At<UInt32>(g_ctrl, kCtrlState) = 0;
		g_word = kStand;
		Frames(60);

		// ---- version 20: the pad (docs/movement-design.md, "M3", "The pad"). The fake control function builds
		// the pad's word from the stick (no 0x40, one direction bit) and the fake mover sends the character along
		// the stick as seen from the body unless the word it holds has 0x40 (engine_model.h, MoverTravel).
		{
			const int kFull = 32767;
			auto travelAt = [&](float yaw) { return g_travel > -50.f ? apart(g_travel, yaw) : 99.f; };
			auto stick = [&](double degrees, double push = 1.0) {
				g_stick[0] = int(sin(degrees * 3.14159265358979 / 180.0) * push * kFull);
				g_stick[1] = int(cos(degrees * 3.14159265358979 / 180.0) * push * kFull);
			};
			auto rest = [&]() { g_stick[0] = g_stick[1] = 0; };
			// start: body and view together at 0.7, [Weight] off so the turn is the plain rule
			auto together = [&](const char* turn) {
				rest();
				g_word = kStand;
				WriteIni(on, aimOff, dbg, move, nullptr, nullptr, nullptr, turn);
				Frames(45);
				At<UInt8>(g_process, kProcWeaponOut) = 1;
				At<UInt8>(g_process, kProcAiming) = 1;       // an aim brings the body to the view
				Frames(10);
				At<UInt8>(g_process, kProcAiming) = 0;
				Frames(2);
			};
			g_padOn = true;

			// (1) version 19's fault, with bStick = 0: stick back, the body faces the camera, the character runs
			// the other way
			together("bEnable = 1\r\nbStick = 0");
			float view = heading() + seat();
			Check("the pad, before the stick: body and view are together", fabsf(seat()) < 0.0001f);
			stick(180.0);
			Frame();
			Check("the pad, stick back: the engine's word is backward without 0x40", g_engineWord == 0x0202);
			Frames(180);
			Check("bStick 0 (version 19), stick back for 3 s: the body faces the camera and the mover holds forward without 0x40",
				apart(heading(), view + kPiF) < 0.01f && held() == 0x0201);
			Check("bStick 0, the same: the character travels along the view, backward (the fault of F6's step 1)",
				travelAt(view) < 0.01f);
			Check("bStick 0, the same: the view never moved", viewAt(view) < 0.0001f);

			// (2) version 20: the same push
			together("bEnable = 1");
			view = heading() + seat();
			stick(180.0);
			float worst = 0.f;
			for (int i = 0; i < 180; i++) {
				Frame();
				worst = max(worst, travelAt(heading()));
			}
			Check("version 20, stick back for 3 s: the body faces the camera", apart(heading(), view + kPiF) < 0.01f);
			Check("version 20, the same: the mover holds forward with 0x40", held() == 0x0241);
			Check("version 20, the same: the character travels where the stick points from the view", travelAt(view + kPiF) < 0.01f);
			Check("version 20, the same: in every frame the travel was along the body", worst < 0.0001f);
			Check("version 20, the same: the view never moved", viewAt(view) < 0.0001f);
			// the stick let go: the keys' way builds the word again and nothing is added to it
			rest();
			Frame();
			Check("version 20, the stick at rest: the engine's standing word passes", g_engineWord == kStand && held() == kStand);

			// (3) any angle. The engine cuts each axis to hundredths: 35 degrees is 0.57 and 0.81, 35.13 degrees;
			// 120 degrees is 0.86 and -0.49, 119.67 degrees, and its word says "right".
			together("bEnable = 1");
			view = heading() + seat();
			stick(35.0);
			Frames(180);
			Check("version 20, the stick 35 degrees right of forward: the engine's word is forward", g_engineWord == 0x0201);
			Near("version 20, the same: degrees from the view to the body", apart(heading(), view) * 57.29578, 35.13, 0.05);
			Near("version 20, the same: degrees from the view to the travel", travelAt(view) * 57.29578, 35.13, 0.05);
			stick(120.0);
			Frames(180);
			Check("version 20, the stick 120 degrees right: the engine's word is right, the mover holds forward with 0x40",
				g_engineWord == 0x0208 && held() == 0x0241);
			Near("version 20, the same: degrees from the view to the travel", travelAt(view) * 57.29578, 119.67, 0.05);
			// a half push walks: the gait bits are the engine's
			g_word = 0x0140;
			stick(-90.0, 0.5);
			Frames(180);
			Check("version 20, half a push to the left, walking: the engine's word is left and walking, the mover holds "
				"forward, walking, with 0x40", g_engineWord == 0x0104 && held() == 0x0141);
			Near("version 20, the same: degrees from the view to the travel", travelAt(view - kHalfPi) * 57.29578, 0.0, 0.05);
			g_word = kStand;

			// (4) at aim the word passes as the engine made it and the stick moves the character as in the game
			together("bEnable = 1");
			view = heading() + seat();
			At<UInt8>(g_process, kProcAiming) = 1;
			g_word = 0x0140;
			stick(180.0);
			Frame();             // the aim's first frame hands the body back to the view, once
			calls = g_setRotation;
			Frames(29);
			Check("version 20 at aim, stick back: the engine's word reaches the mover unchanged", held() == 0x0102 &&
				g_setRotation == calls && seat() == 0.f);
			Check("version 20 at aim: the character backs away from where the camera looks", travelAt(view + kPiF) < 0.0001f &&
				apart(heading(), view) < 0.0001f);
			stick(-60.0);
			Frame();
			Near("version 20 at aim, the stick 60 degrees left: degrees from the view to the travel",
				apart(g_travel, view) * 57.29578, 60.33, 0.05);
			At<UInt8>(g_process, kProcAiming) = 0;
			g_word = kStand;

			// (5) the closing: aim taken while the body runs 90 degrees right of the view. One direction bit with
			// 0x40 in each frame, never two.
			together("bEnable = 1");
			view = heading() + seat();
			stick(90.0);
			Frames(180);
			Check("version 20, stick right: the body is 90 degrees right of the view", apart(heading(), view + kHalfPi) < 0.01f);
			At<UInt8>(g_process, kProcAiming) = 1;
			g_word = 0x0140;
			Frame();
			Check("version 20, closing, frame 1: forward with 0x40", held() == 0x0141);
			Frames(3);
			Check("version 20, closing, frame 4: right with 0x40", held() == 0x0148);
			Frames(2);
			Check("version 20, closing over: the body is the view's and the engine's word passes", apart(heading(), view) < 0.0001f &&
				seat() == 0.f && held() == 0x0108);
			At<UInt8>(g_process, kProcAiming) = 0;
			g_word = kStand;

			// (6) the pad state cannot be read (0x11F35C8 is zero): the word's own direction, still with 0x40
			together("bEnable = 1");
			view = heading() + seat();
			g_padState = false;
			stick(35.0);
			Frames(180);
			Check("version 20 without a pad state: the body goes to the word's direction and the character travels along it",
				apart(heading(), view) < 0.0001f && travelAt(view) < 0.0001f && held() == 0x0241);
			g_padState = true;
			// the pad state holds the opposite stick to the one the control function used: the word's direction again
			g_stickLie[0] = -2 * g_stick[0];
			g_stickLie[1] = -2 * g_stick[1];
			Frames(60);
			Check("version 20, a pad state that does not fit the word: the word's direction is taken",
				apart(heading(), view) < 0.0001f && travelAt(view) < 0.0001f && held() == 0x0241);
			g_stickLie[0] = g_stickLie[1] = 0;

			// (7) the reverse with [Weight]: the brake holds the direction it had, with 0x40, so the character
			// goes on along the body while the speed falls
			rest();
			g_word = kStand;
			WriteIni(on, aimOff, dbg, move, "bEnable = 1\r\nfGaitSwitchStop = 0", nullptr, nullptr, turnOn);
			Frames(45);
			At<UInt8>(g_process, kProcAiming) = 1;
			Frames(10);
			At<UInt8>(g_process, kProcAiming) = 0;
			Frames(2);
			view = heading() + seat();
			stick(0.0);
			Frames(90);
			Near("version 20 with the weight, stick forward: at the run speed", g_lastRead, 266.0, 0.001);
			Check("version 20 with the weight: the body is with the view and the mover holds forward with 0x40",
				apart(heading(), view) < 0.0001f && held() == 0x0241);
			stick(180.0);
			Frames(20);
			Check("version 20 reverse, 20 frames after the stick went back: the brake holds forward with 0x40 and the body's yaw",
				held() == 0x0241 && apart(heading(), view) < 0.0001f);
			Check("version 20 reverse, the same: the character still travels forward while it slows down", travelAt(view) < 0.0001f);
			Near("version 20 reverse, the same: the speed falls at the stop's rate", g_lastRead, 266.0 - 20 * (0.8 * 266.0 / 0.45 / 60.0), 0.5);
			Frames(100);
			Check("version 20 reverse, two seconds after: the body has turned around and travels where the stick points",
				held() == 0x0241 && apart(heading(), view + kPiF) < 0.02f && travelAt(view + kPiF) < 0.02f);
			Check("version 20 reverse: the view never moved", viewAt(view) < 0.001f);
			// the stick let go: the weight's stop holds forward on the keys' word, and the character goes on along the body
			rest();
			Frame();
			Check("version 20, the stick let go at speed: the stop holds forward and the travel is along the body",
				g_engineWord == kStand && held() == 0x0241 && travelAt(heading()) < 0.0001f);
			Frames(60);
			g_padOn = false;
			g_word = kStand;
			Frames(5);
		}

		// as it was before this part
		g_word = 0;
		WriteIni(on, aimOn, dbg, move);
		Frames(45);
		Check("[Turn] and [Weight] off again: the seated rotation is zero", seat() == 0.f);
		heading() = 1.f;
		At<float>(g_cached, kCachedWalkSpeed) = 84.7f;
		At<float>(g_cached, kCachedRunSpeed) = 338.8f;
	}

	At<UInt32>(g_cached, kCachedFlags) = 0x3000 | kOtherFlags;
	WriteIni(on, aimOn, "bLog = 1");
	Frames(45);
	Check("[Move] section removed: cached speeds cleared once more", At<UInt32>(g_cached, kCachedFlags) == kOtherFlags);
	Near("[Move] section removed: the engine's walk", WalkOf(g_player, g_weapon, true), 84.7, 0.001);
	Near("[Move] section removed: the engine's run", RunOf(g_player, g_rifle, false), 277.2, 0.001);
	Check("the mover's chain still ends in the game's function", g_moverRan == g_frame - g_menuFrames && g_pickRan >= g_frame - g_menuFrames);

	Message(8);    // kMessage_PostLoadGame
	Frames(3);
	Message(1);    // kMessage_ExitGame: flushes the frame log

	// ---- the log and the frame log
	std::string log = ReadAll(g_dir + "NVCombat.log");
	Check("log: all hooks installed", log.find("hooks: world FOV installed, camera rotation installed, 16 of 16") != std::string::npos);
	Check("log: no site refused", log.find("NOT patched") == std::string::npos);
	Check("log: owners checked after load", log.find("16 of 16 other SetCameraFOV calls still point at NVCombat") != std::string::npos);
	Check("log: state reset on load", log.find("state reset (game loaded)") != std::string::npos);
	Check("log: no fault", log.find("FAULT") == std::string::npos);
	Check("log: aim on and off recorded", log.find("aim on at frame") != std::string::npos && log.find("aim off at frame") != std::string::npos);
	Check("log: nothing equipped is named", log.find("weapon none: nothing equipped (fists)") != std::string::npos);
	Check("log: aim without camera, fists", log.find("aim signal without the aim camera at frame") != std::string::npos &&
		log.find(": nothing equipped (fists)") != std::string::npos);
	Check("log: aim without camera, melee", log.find(": not a gun class (melee, thrown or mine)") != std::string::npos);
	Check("log: aim without camera, built-in scope", log.find(": built-in scope (the engine's scope view)") != std::string::npos);
	size_t lastReset = log.rfind("state reset (game loaded)");
	Check("log: weapon line again after a load", lastReset != std::string::npos &&
		log.find("weapon 000E3778", lastReset) != std::string::npos);
	Check("log: movement hooks installed", log.find("movement hooks: walk formula installed, run formula installed, "
		"12 of 12 PickAnimations calls, 5 of 5 speed reads") != std::string::npos);
	Check("log: mover chained after all plugins loaded", log.find("after all plugins loaded: owned by the game (0x009EA3E0); "
		"replaced, chained to it") != std::string::npos);
	Check("log: movement sites checked after load", log.find("12 of 12 PickAnimations calls and 5 of 5 speed reads still "
		"point at NVCombat") != std::string::npos);
	{
		size_t at = log.find("(PlayerMover::SetMovementFlags, after the load): 0x");
		size_t eol = at == std::string::npos ? at : log.find('\n', at);
		Check("log: after a load the mover entry is still NVCombat's", at != std::string::npos &&
			log.substr(at, eol - at).find("(NVCombat)") != std::string::npos);
	}
	Check("log: formula line, holstered, layer off", log.find("walk speed, player: weapon type 3, holstered 1, sneaking 0: "
		"engine 84.70; weapon terms removed: 77.00, x 1.5455 = 119.00; returned 84.70 ([Move] off)") != std::string::npos);
	Check("log: formula line, rifle out, layer off", log.find("walk speed, player: weapon type 5, holstered 0, sneaking 0: "
		"engine 69.30; weapon terms removed: 77.00, x 1.5455 = 119.00; returned 69.30 ([Move] off)") != std::string::npos);
	Check("log: formula line, run, layer on", log.find("run speed, player: weapon type 5, holstered 0, sneaking 0: engine "
		"277.20; weapon terms removed: 308.00, x 0.8636 = 266.00; returned 266.00 ([Move] on)") != std::string::npos);
	Check("log: formula line for the heavy weapon", log.find("weapon type 8, holstered 0, sneaking 0: engine 69.30; weapon "
		"terms kept for the heavy weapon: 69.30, x 1.5455 = 107.10; returned 107.10 ([Move] on)") != std::string::npos);
	Check("log: no formula line for other people", log.find("speed, player") != std::string::npos &&
		Count(log, " speed, ") == Count(log, " speed, player"));
	// 6 until version 7; the [Agility] part adds 7: the layer on, Agility 5 to 10, other shares, [Weight] on with
	// the first shares, Agility 10 to 1, the layer off, [Weight] off; the [Turn] part adds 3: its load, [Weight]
	// on and off for the reverse. A change of [Turn] alone clears nothing. Version 15 has three loads in the
	// [Turn] part where version 14 had one: two more. Version 20's part switches [Weight] off for its first
	// cases and on again for its reverse: two more.
	Check("log: cached speeds cleared at each change of [Move], [Weight], [Agility] and of the player's Agility",
		Count(log, "player's cached speeds cleared") == 20);
	Check("log: the followed person is named", log.find("following person 00104C80") != std::string::npos);
	Check("log: every hook ran on the camera's thread", log.find("ran on thread") == std::string::npos);
	Check("log: the weight settings are written", log.find("settings: weight 1 (rise 473, to sprint 242 then 100 units/s2, "
		"stop 0.450 s") != std::string::npos);
	Check("log: the air and the menu are named", log.find("weight: in the air at frame") != std::string::npos &&
		log.find("weight: first call after a break at frame") != std::string::npos &&
		log.find("weight: seated at frame") != std::string::npos);
	// version 11
	Check("log: version 51", log.find("NVCombat 51, built") != std::string::npos);
	// version 28: the five code places are logged, both sight hooks are in, and the setting's name was read
	Check("log: the sight formula's call installed, its frame read, the radius patched",
		log.find("sight: the formula's call installed; the looker and the target are read from its caller's frame") !=
		std::string::npos && log.find("sight: the radius of NPC targets reads the plugin's setting object") != std::string::npos);
	Check("log: after all plugins loaded the sight call and radius are still the plugin's and the name is fSneakMaxDistance",
		log.find("the sight formula's call still points at NVCombat; the radius reads the plugin's object; the setting at "
		"0x011CD7D8 is fSneakMaxDistance (3066)") != std::string::npos);
	Check("log: the sight line of the settings", log.find("settings: sight 0 (") != std::string::npos);
	// version 20
	Check("log: the pad's stick read is found as read from the game, at load and after all plugins loaded",
		log.find("the pad's stick read is as read from the game: the left stick is read at 0x011F35B0 and 0x011F35B2") !=
		std::string::npos && log.find("after all plugins loaded: the pad's stick read is still as read from the game") !=
		std::string::npos);
	Check("log: the pad's setting is written, on and off", log.find("settings: on the pad the turn takes the stick's angle, "
		"and the engine moves the character by the word (bStick 1)") != std::string::npos &&
		log.find("(bStick 0)") != std::string::npos);
	Check("log: the first pad word is named, once", Count(log, "pad: the stick made the movement word at frame") == 1);
	Check("log: a pad state that does not fit the word is named", log.find("does not fit the pad's word 0x0201; the word's "
		"own direction is taken") != std::string::npos);
	// version 17
	Check("log: the dynamic camera's settings are written, off, on and with the other values",
		log.find("settings: dynamic camera 0 (strength 1.00; side, height, distance, FOV and time: drawn 6.0 -3.0 -15.0 0.0 "
			"0.60 s, sneak 4.0 0.0 -15.0 0.0 0.60 s, sprint 0.0 -2.0 12.0 4.0 0.80 s from 1.05 to 1.30 of the run speed; trail "
			"forward 10.0, backward 6.0, side 6.0, FOV 2.0 in 0.25 s, limits side 10.0, in 10.0, out 20.0, FOV 6.0)") !=
		std::string::npos && log.find("settings: dynamic camera 1 (strength 1.00;") != std::string::npos &&
		log.find("settings: dynamic camera 1 (strength 2.00; side, height, distance, FOV and time: drawn 5.0 1.0 -20.0 3.0 "
			"0.20 s,") != std::string::npos && log.find("settings: dynamic camera 1 (strength 0.00;") != std::string::npos);
	Check("log: the aim side is written with the settings", log.find("settings: aim side 38.00 (rest side 38.00)") !=
		std::string::npos && log.find("settings: aim side 40.00 (rest side 50.00)") != std::string::npos);
	Check("log: the getting up's switch is written both ways",
		log.find("settings: at a getting up the view stays and the body takes the engine's turn (bGetUpKeepsView 1)") !=
		std::string::npos &&
		log.find("settings: at a getting up the view turns with the body, as the engine made it (bGetUpKeepsView 0)") !=
		std::string::npos);
	// the two turns of version 15's knockdown part, push90's, the knockdown with body and view together, and
	// (version 18) the knockdown that starts in first person
	Check("log: the engine's five turns of a knocked down player's body are named, with their angles",
		Count(log, "the engine turned the body of the knocked down player by") == 5 &&
		log.find("the knocked down player by 88.16 degrees") != std::string::npos &&
		log.find("the knocked down player by -14.90 degrees") != std::string::npos &&
		log.find("the knocked down player by 22.92 degrees") != std::string::npos);
	// version 18
	Check("log: the aim height is written with the settings", log.find("settings: aim height -15.00 (rest height -15.00)") !=
		std::string::npos && log.find("settings: aim height -10.00 (rest height -22.00)") != std::string::npos &&
		log.find("settings: aim height -15.00 (rest height -22.00)") != std::string::npos);
	Check("log: the aim height inside its design range writes no note", log.find("[Aim] fHeight") == std::string::npos);
	// version 19: the rows that act; the first is version 19's part, the second version 18's part (one aim height,
	// the built-in raise), the third the INI the test starts with
	Check("log: the aim heights by class are written with the settings",
		log.find("settings: aim height by class: pistol -15.00 standing, -15.00 sneaking, +19.00 in the sneak walk; rifle -10.00 "
			"standing, -15.00 sneaking, +24.00 in the sneak walk; between standing and sneaking in 0.250 s") != std::string::npos &&
		log.find("settings: aim height by class: pistol -10.00 standing, -10.00 sneaking, +15.00 in the sneak walk; rifle -10.00 "
			"standing, -10.00 sneaking, +15.00 in the sneak walk; between standing and sneaking in 0.250 s") != std::string::npos &&
		log.find("settings: aim height by class: pistol -15.00 standing, -15.00 sneaking, +15.00 in the sneak walk; rifle -15.00 "
			"standing, -15.00 sneaking, +15.00 in the sneak walk; between standing and sneaking in 0.250 s") != std::string::npos);
	Check("log: the keys of version 19 inside their design ranges write no note", log.find("[Aim] fSneakHeight") ==
		std::string::npos && log.find("[Aim] fSneakWalkRaisePistol") == std::string::npos &&
		log.find("[Aim] fSneakWalkRaiseRifle") == std::string::npos);
	// the tap, the press of 0.27 s and the hold of 0.5 s of the view key part
	Check("log: each press of the view key with the dynamic camera on is named once",
		Count(log, "the chase distance stays") == 3 && log.find("view key down at frame") != std::string::npos);
	Check("log: values of version 17 inside their design ranges write no note", log.find("[Dynamic] f") == std::string::npos &&
		log.find("[Aim] fSide") == std::string::npos);
	Check("log: the turn settings are written", log.find("settings: turn 1 (every third-person state; tau at run speed 0.290 s, "
		"standing 0.140 s; to the view in 0.100 s; reverse from 135 degrees; attack hold 1.00 s)") != std::string::npos &&
		log.find("settings: turn 1 (only with a weapon out and not sneaking;") != std::string::npos &&
		log.find("settings: turn 0 (") != std::string::npos);
	Check("log: the turn's modes are named", log.find("turn: the rule at frame") != std::string::npos &&
		log.find("turn: closing to the view at frame") != std::string::npos &&
		log.find("turn: with the view at frame") != std::string::npos &&
		log.find("turn: reverse, the brake at frame") != std::string::npos &&
		log.find("turn: reverse, the turn at frame") != std::string::npos && log.find("turn: off at frame") != std::string::npos);
	// two: the camera frames without control frames, and the second cut of version 14's part (in a menu)
	Check("log: the camera frame's part is named", Count(log, "turn: body and view put together in the camera frame") == 2);
	Check("log: no write of the seated rotation by others was taken as the view", log.find("the seated rotation held") == std::string::npos);
	// version 15
	Check("log: the seat's call is patched and still the plugin's after all plugins loaded",
		log.find("site 0x00509849 (the seated rotation cleared when the player takes a seat): owned by the game (0x005098C0); "
			"patched") != std::string::npos &&
		log.find("after all plugins loaded: the seat's call still points at NVCombat") != std::string::npos);
	Check("log: the three loads' starts are named", Count(log, "a load starts at frame") == 3);
	Check("log: the two loads of a save made with the body turned are named, [Turn] on and off",
		Count(log, "turn: after the load the seated rotation is") == 2 &&
		Count(log, "(the save was made with the body turned): the view") == 1 &&
		Count(log, "with [Turn] off: the body is turned to the saved view and the seated rotation is 0") == 1);
	Check("log: the saved body and view taken by the control frame are named",
		Count(log, "a turned view is found that the plugin did not write") == 1);
	// version 17's part adds two knockdowns with the body turned
	Check("log: the knockdowns and the death with the body turned are named", Count(log, "the engine did not take the heading (a knocked") == 4);
	Check("log: the seat taken with the body turned is named", Count(log, "turn: a seat is taken at frame") == 1 &&
		log.find("body and view put together before the engine clears the seated rotation") != std::string::npos);
	Check("log: the engine's clearing found in a control frame is named",
		Count(log, "the seated rotation of the standing player was cleared") == 1);
	// version 13
	Check("log: the turn by an angle is patched and still the plugin's after all plugins loaded",
		log.find("site 0x00931D43 (the look heading in the turn by an angle): as read from the game; patched") != std::string::npos &&
		log.find("after all plugins loaded: the look heading in the turn by an angle still points at NVCombat") != std::string::npos);
	Check("log: the two doors are named, the move without a heading is not", Count(log, "turn: placed at frame") == 2);
	Check("the look heading always got the game's argument", g_lookArgWrong == 0 && g_lookHeadingCalls > 120);
	// version 14
	Check("log: the talk call is patched and still the plugin's after all plugins loaded",
		log.find("site 0x00961DCF (the actor's part of a talk in the player's): owned by the game (0x00933890); patched") !=
		std::string::npos &&
		log.find("after all plugins loaded: the player's talk call still points at NVCombat") != std::string::npos);
	Check("log: the talk started with the body turned is named, and the end while the plugin held the view",
		Count(log, "turn: a talk starts at frame") == 1 && Count(log, "turn: a talk ends at frame") == 1);
	Check("log: both cuts of the seated rotation are named", Count(log, "turn: the seated rotation was cut to") == 2);
	// seven until version 14; version 15's talk with body and view together adds two
	Check("the actor's part of a talk ran once for each of the player's nine calls", g_actorTalks == 9 && g_talkResets == 9);
	// version 10
	Check("log: the engine's shot limit before any write is named", log.find("fDefaultWorldFOV 75.000, "
		"fAutoAimMaxDegrees3rdPerson 10.000") != std::string::npos);
	Check("log: the shot limit is written with the settings", Count(log, "settings: shot limit 60.00 degrees "
		"(fAutoAimMaxDegrees3rdPerson)") > Count(log, "settings: shot limit 60.00 degrees (fAutoAimMaxDegrees3rdPerson); not"));
	Check("log: the other shot limit is written", log.find("settings: shot limit 25.00 degrees") != std::string::npos);
	Check("log: with [Camera] off the line says the limit is not written", log.find("settings: shot limit 60.00 degrees "
		"(fAutoAimMaxDegrees3rdPerson); not written while [Camera] is off") != std::string::npos);
	Check("log: shot limits inside the design range write no note", log.find("[Camera] fShotMaxDegrees") == std::string::npos);
	// version 9
	Check("log: the power armor settings are written", log.find("settings: power armor 1 (from scale 1.050: aim side 70.00, "
		"aim distance 110.00)") != std::string::npos && log.find("settings: power armor 1 (from scale 1.110: aim side 85.00, "
		"aim distance 90.00)") != std::string::npos && log.find("settings: power armor 0 (") != std::string::npos);
	Check("log: with [Camera] and [Aim] off the settings line says what it needs", log.find("aim distance 110.00); it needs "
		"[Camera] and [Aim]") != std::string::npos);
	Check("log: the large body is named with its scale", log.find("power armor camera on at frame") != std::string::npos &&
		log.find(": scale 1.100 (reference 1.100 x record height 1.000) is at or above fMinScale 1.050; aim side 70.00, aim "
		"distance 110.00") != std::string::npos);
	Check("log: the record's height is named", log.find(": scale 1.100 (reference 1.000 x record height 1.100) is at or above "
		"fMinScale 1.050") != std::string::npos);
	Check("log: a body under fMinScale is named", log.find(": scale 1.100 (reference 1.100 x record height 1.000), fMinScale "
		"1.110") != std::string::npos);
	Check("log: the INI switch is named", log.find(": scale 1.120 (reference 1.120 x record height 1.000), fMinScale 1.050; "
		"[PowerArmor] bEnable is 0") != std::string::npos);
	// on: the left shoulder, scale 1.10, the record's height, scale 1.12, scale 1.12 again
	Check("log: one line per change of the large body's state", Count(log, "power armor camera on at frame") == 5);
	Check("log: power armor values inside their design ranges write no note", log.find("[PowerArmor] fAim") == std::string::npos);
	// version 8
	Check("log: the game's Agility function starts as expected", log.find("Agility read: the function at 0x0066EF50 starts as "
		"expected") != std::string::npos);
	Check("log: formula line with Agility", log.find("run speed, player: weapon type 3, holstered 1, sneaking 0: engine 338.80; "
		"weapon terms removed: 308.00, x 0.8636 = 266.00; Agility 10, x 1.1250 = 299.25; returned 299.25 ([Move] on)") !=
		std::string::npos);
	Check("log: the walk's line names the Agility too", log.find("x 1.5455 = 119.00; Agility 10, x 1.0000 = 119.00; returned "
		"119.00 ([Move] on)") != std::string::npos);
	Check("log: a change of the player's Agility is named", log.find("player's Agility 5 -> 10 at frame") != std::string::npos &&
		log.find("player's Agility 10 -> 1 at frame") != std::string::npos);
	Check("log: the Agility settings are written", log.find("settings: agility 1 (run 0.0250, walk 0.0000, start and stop "
		"0.0600 per point); shoulder swap key 0, 0.250 s") != std::string::npos);
	Check("log: both swaps are named", log.find("(iProbeSwap): to the left shoulder") != std::string::npos &&
		log.find("(iProbeSwap): to the right shoulder") != std::string::npos && Count(log, "shoulder swap at frame") == 2);

	std::vector<std::string> lines = Split(ReadAll(g_dir + "NVCombat_frames.csv"), '\n');
	for (std::string& line : lines) if (!line.empty() && line.back() == '\r') line.pop_back();   // the last column
	while (!lines.empty() && lines.back().empty()) lines.pop_back();
	std::vector<std::string> head = Split(lines.empty() ? "" : lines[0], ',');
	size_t rows = lines.size() ? lines.size() - 1 : 0;
	printf("frame log: %u columns, %u rows for %d frames\n", unsigned(head.size()), unsigned(rows), g_frame);
	Check("frame log: one row per frame", rows + 1 >= size_t(g_frame) && rows <= size_t(g_frame));
	bool sameWidth = true, numbered = true;
	int colFrame = -1, colAdvance = -1, colAimOn = -1, colSceneEnd = -1, colReplaced = -1;
	for (size_t i = 0; i < head.size(); i++) {
		if (head[i] == "frame") colFrame = int(i);
		if (head[i] == "advance") colAdvance = int(i);
		if (head[i] == "aim_on") colAimOn = int(i);
		if (head[i] == "fov_scene_end") colSceneEnd = int(i);
		if (head[i] == "fov_sites_replaced") colReplaced = int(i);
	}
	Check("frame log: columns found by name", colFrame == 0 && colAdvance > 0 && colAimOn > 0 && colSceneEnd > 0 && colReplaced > 0);
	auto sliderRow = [&](size_t i) { return int(i) > sliderFrom && int(i) <= sliderTo; };   // version 51's scene
	double maxAdvance = 0.0;
	int aimRows = 0, replacedRows = 0;
	for (size_t i = 1; i < lines.size() && colAdvance > 0; i++) {
		std::vector<std::string> cells = Split(lines[i], ',');
		if (cells.size() != head.size()) { sameWidth = false; continue; }
		if (atoi(cells[colFrame].c_str()) != int(i)) numbered = false;
		maxAdvance = max(maxAdvance, atof(cells[colAdvance].c_str()));
		if (!sliderRow(i)) aimRows += atoi(cells[colAimOn].c_str());
		if (cells[colReplaced] == "0x0008") replacedRows++;   // bit 3 is the call at 0x86EB8B
	}
	Check("frame log: every row has the header's width", sameWidth);
	Check("frame log: frames numbered without a gap", numbered);
	Near("frame log: largest forward move", maxAdvance, 161.0, 0.01);
	// 114 until version 8 (50 of them are step M2's aim walk); the power armor part adds 161, the sneak walk part 320,
	// the dynamic camera part 50
	printf("frame log: %d aim rows\n", aimRows);
	// version 18: the aim height part adds 107; version 19: the part by class and state adds 341 (1,093 in all)
	Check("frame log: aim rows present", aimRows > 1068 && aimRows < 1118);
	Check("frame log: later world FOV call replaced in the frames with our FOV", replacedRows > 100);

	// the movement columns
	{
		auto col = [&head](const char* name) {
			for (size_t i = 0; i < head.size(); i++) if (head[i] == name) return int(i);
			return -1;
		};
		const char* names[] = { "mv_calls", "mv_in", "mv_out", "mv_held", "mv_w", "mv_v", "mv_state", "spd_walk", "spd_run",
			"spd_bits", "calc_walk", "calc_run", "anim_mult", "anim_mult_1st", "pick_calls", "pick_sites", "spd_reads",
			"spd_read", "orbit_yaw", "orbit_pitch", "view_yaw", "body_yaw", "cc_vx", "cc_vy", "cc_vz", "cc_state", "off_player",
			"off_npc", "off_other", "npc_ref", "npc_word", "npc_pick", "npc_pick_sites", "npc_reads", "npc_spd_read",
			"npc_anim_mult", "npc_x" };
		bool all = true;
		for (const char* name : names) if (col(name) < 0) { all = false; printf("     missing column %s\n", name); }
		Check("frame log: movement columns present", all);
		int cCalls = col("mv_calls"), cIn = col("mv_in"), cOut = col("mv_out"), cHeld = col("mv_held"), cW = col("mv_w");
		int cPick = col("pick_calls"), cSites = col("pick_sites"), cReads = col("spd_reads"), cRead = col("spd_read");
		int cBits = col("spd_bits"), cAnim = col("anim_mult"), cVy = col("cc_vy"), cRef = col("npc_ref");
		int cNpcPick = col("npc_pick"), cNpcReads = col("npc_reads"), cNpcAnim = col("npc_anim_mult"), cNpcWord = col("npc_word");
		int cCalcW = col("calc_walk"), cCalcR = col("calc_run"), cNpcSites = col("npc_pick_sites");
		int cOffP = col("off_player"), cOffN = col("off_npc"), cOffO = col("off_other");
		int runRows = 0, walkRows = 0, npcRows = 0, everyCall = 0, calcs = 0, quietPick = 0, offRows = 0;
		for (size_t i = 1; i < lines.size() && all; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			everyCall += c[cCalls] == "1";
			calcs += atoi(c[cCalcW].c_str()) + atoi(c[cCalcR].c_str());
			if (c[cIn] == "0x0201" && c[cPick] == "0") quietPick++;
			if (c[cIn] == "0x0201" && c[cOut] == "0x0201" && c[cHeld] == "0x0201" && c[cPick] == "1" && c[cSites] == "0x200" &&
				c[cReads] == "1" && fabs(atof(c[cRead].c_str()) - 338.8) < 0.001 && fabs(atof(c[cW].c_str()) - 338.8) < 0.001 &&
				c[cBits] == "3" && fabs(atof(c[cAnim].c_str()) - 1.25) < 0.0001 && fabs(atof(c[cVy].c_str()) - 48.4) < 0.0001)
				runRows++;
			if (c[cIn] == "0x1104" && c[cPick] == "1" && c[cReads] == "1" && fabs(atof(c[cW].c_str()) - 84.7) < 0.001) walkRows++;
			if (c[cRef] == "0x00104C80" && c[cNpcWord] == "0x0101" && c[cNpcPick] == "1" && c[cNpcReads] == "1" &&
				c[cNpcSites] == "0x002" && fabs(atof(c[cNpcAnim].c_str()) - 0.9) < 0.0001)
				npcRows++;
			offRows += c[cOffP] != "0" || c[cOffN] != "0" || c[cOffO] != "0";
		}
		Check("frame log: no hook call on another thread", offRows == 0);
		Check("frame log: one mover call in every frame outside the menu", everyCall == int(rows) - g_menuFrames);
		Check("frame log: the two frames before the movement log was on have the word and no counts", quietPick == 2);
		Check("frame log: ten running rows with word, pick call, speed read and engine values", runRows == 10);
		Check("frame log: five walking rows", walkRows == 5);
		Check("frame log: fifteen rows for the followed person", npcRows == 15);
		// 22 until version 7; the [Agility] part asks 14 more times for the player's speed
		Check("frame log: the player's 36 formula calls with the movement log on are counted", calcs == 36);
		// step M2 in the rows: the stop keeps the direction, the air is not managed, the run speed without the sprint
		int cState = col("mv_state"), cBase = col("mv_base"), cV = col("mv_v");
		int stopRows = 0, airRows = 0, riseRows = 0, baseRows = 0;
		for (size_t i = 1; i < lines.size() && all && cState >= 0 && cBase >= 0; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			stopRows += c[cIn] == "0x0240" && c[cOut] == "0x0241" && c[cState] == "5";
			airRows += c[cState] == "6";
			riseRows += c[cIn] == "0x0241" && c[cState] == "3" && atof(c[cV].c_str()) > 0.0 && atof(c[cV].c_str()) < atof(c[cW].c_str());
			baseRows += fabs(atof(c[cBase].c_str()) - 266.0) < 0.001;
		}
		// version 20 added three columns at the row's end; the places below count from the end as it was before
		const int tail = int(head.size()) - 3;
		// version 8: the Agility and swap columns; version 9: the four power armor columns after them; version
		// 10: the shot limit and the engine's aim point, the last four columns of the row
		int cAgi = col("mv_agi"), cAcc = col("mv_agi_acc"), cSide = col("cam_side"), cKey = col("swap_key"), cCon = col("console");
		int cScale = col("pa_scale"), cPa = col("pa_on"), cDist = col("aim_dist"), cSeen = col("side_seen");
		int cShot = col("gs_shot_max"), cPtX = col("d30_x"), cPtY = col("d30_y"), cPtZ = col("d30_z");
		Check("frame log: the version 8 columns keep their place", cAgi == tail - 40 && cAcc == cAgi + 1 &&
			cSide == cAgi + 2 && cKey == cAgi + 3 && cCon == cAgi + 4);
		Check("frame log: the version 9 columns keep their place", cScale == tail - 35 && cPa == cScale + 1 &&
			cDist == cScale + 2 && cSeen == cScale + 3);
		Check("frame log: the version 10 columns keep their place", cShot == tail - 31 && cPtX == cShot + 1 &&
			cPtY == cShot + 2 && cPtZ == cShot + 3);
		// version 11: the turn's five columns; version 12: turn_look after them; version 13: turn_moved; version 16:
		// the height written, the sneak walk's weight and its flag; version 17: the last thirteen columns
		int cTurn = col("turn_mode"), cWant = col("turn_want"), cHold = col("turn_hold"), cAct = col("turn_act"), cBack = col("turn_back");
		int cLook = col("turn_look"), cMoved = col("turn_moved");
		Check("frame log: the version 11 columns keep their place", cTurn == tail - 27 && cWant == cTurn + 1 &&
			cHold == cTurn + 2 && cAct == cTurn + 3 && cBack == cTurn + 4);
		Check("frame log: the version 12 column and the version 13 column keep their place", cLook == tail - 22 &&
			cMoved == tail - 21);
		int cHeight = col("cam_height"), cRaise = col("raise_p"), cSneakWalk = col("sneak_walk");
		int cDynOn = col("dyn_on");
		Check("frame log: the version 16 columns keep their place", cHeight == tail - 20 &&
			cRaise == tail - 19 && cSneakWalk == tail - 18);
		int raisedRows = 0, raiseGlideRows = 0;
		for (size_t i = 1; i < lines.size() && all && cHeight >= 0 && cRaise >= 0 && cSneakWalk >= 0; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			double h = atof(c[cHeight].c_str()), p = atof(c[cRaise].c_str());
			raisedRows += c[cSneakWalk] == "1" && c[cIn] == "0x0404" && p == 1.0 && fabs(h) < 0.001;
			raiseGlideRows += p > 0.0 && p < 1.0;
		}
		Check("frame log: rows of the sneak walk at aim with the height at fRestHeight + fSneakWalkRaise", raisedRows >= 20);
		Check("frame log: rows with the sneak walk's weight on its way", raiseGlideRows >= 20);
		// version 17: the dynamic camera's columns and the getting up's
		{
			const char* names17[] = { "dyn_on", "dyn_drawn", "dyn_sneak", "dyn_sprint", "dyn_fwd", "dyn_right", "dyn_side",
				"dyn_height", "dyn_dist", "dyn_fov", "dyn_trail", "cam_dist", "turn_getup" };
			bool last = true;
			for (int i = 0; i < 13; i++) last = last && col(names17[i]) == tail - 17 + i;
			Check("frame log: the version 17 columns keep their place", last);
			// version 18: one column after them
			int cHeld = col("dist_held"), cChase = col("chase");
			Check("frame log: the version 18 column keeps its place", cHeld == tail - 4 && cChase >= 0);
			last = last && cHeld >= 0 && cChase >= 0;
			int cDrawn = col("dyn_drawn"), cSneak = col("dyn_sneak"), cSprint = col("dyn_sprint"), cFwd = col("dyn_fwd");
			int cRight = col("dyn_right"), cDSide = col("dyn_side"), cDHeight = col("dyn_height"), cDDist = col("dyn_dist");
			int cDFov = col("dyn_fov"), cTrail = col("dyn_trail"), cCamDist = col("cam_dist"), cGetUp = col("turn_getup");
			int cA = col("a"), cOwned = col("owned");
			int dynRows = 0, drawnRows = 0, bothRows = 0, aimedRows = 0, sprintRows = 0, fwdRows = 0, backRows17 = 0;
			int rightRows = 0, leftRows17 = 0, fast = 0, offWrong = 0, handedBack = 0, getUpRows = 0, getUpWrong = 0;
			int heldRows = 0, heldWrong = 0, heldOff = 0;
			for (size_t i = 1; i < lines.size() && last && cA >= 0 && cOwned >= 0; i++) {
				if (sliderRow(i)) continue;
				std::vector<std::string> c = Split(lines[i], ',');
				if (c.size() != head.size()) continue;
				double fwd = atof(c[cFwd].c_str()), right = atof(c[cRight].c_str()), camDist = atof(c[cCamDist].c_str());
				double getUp = atof(c[cGetUp].c_str());
				if (getUp != 0.0) {
					getUpRows++;
					getUpWrong += c[cGetUp] != "1.00000" && c[cGetUp] != "-1.00000" && c[cGetUp] != "1.53870" && c[cGetUp] != "-0.26000" &&
						c[cGetUp] != "0.40000";
				}
				// version 18: while the view key is down the distance of the frame is the chase distance the engine had
				if (c[cHeld] == "1") {
					heldRows++;
					heldWrong += c[cCamDist] != c[cChase];
					heldOff += c[cDynOn] != "1";
				}
				if (c[cDynOn] != "1") {
					// nothing is added, and the chase distance is the rest distance
					offWrong += c[cDSide] != "0.000" || c[cDHeight] != "0.000" || c[cDDist] != "0.000" || c[cDFov] != "0.000" ||
						c[cTrail] != "0.000" || c[cCamDist] != "215.000";
					// the seated frame of the dynamic camera part: the springs go on, nothing is used
					handedBack += c[cOwned] == "0" && atof(c[cDrawn].c_str()) > 0.99 && atof(c[cSneak].c_str()) > 0.99;
					continue;
				}
				dynRows++;
				drawnRows += c[cDSide] == "6.000" && c[cDHeight] == "-3.000" && c[cDDist] == "-15.000" && c[cCamDist] == "200.000";
				bothRows += c[cDSide] == "10.000" && c[cDDist] == "-30.000" && c[cCamDist] == "185.000";
				aimedRows += c[cA] == "1.0000" && c[cDSide] == "0.000" && c[cDDist] == "0.000" && c[cCamDist] == "215.000" &&
					atof(c[cDrawn].c_str()) > 0.99;
				sprintRows += atof(c[cSprint].c_str()) > 0.999 && fabs(camDist - 243.2) < 0.02 && fabs(fwd - 1.62) < 0.001;
				fwdRows += fabs(fwd - 1.0) < 0.001 && right == 0.0;
				backRows17 += fabs(fwd + 1.0) < 0.001 && right == 0.0;
				rightRows += fabs(right - 1.0) < 0.002 && fwd == 0.0 && fabs(atof(c[cTrail].c_str()) + 6.0) < 0.02;
				leftRows17 += fabs(right + 1.0) < 0.002 && fwd == 0.0 && fabs(atof(c[cTrail].c_str()) - 6.0) < 0.02;
				fast += fabs(fwd) > 1.7 || fabs(right) > 1.7;
			}
			printf("frame log: %d rows with the dynamic camera: %d drawn, %d drawn and sneaking, %d at full aim, %d sprinting, "
				"%d forward, %d backward, %d right, %d left\n", dynRows, drawnRows, bothRows, aimedRows, sprintRows, fwdRows,
				backRows17, rightRows, leftRows17);
			Check("frame log: rows with the dynamic camera on", dynRows > 1500);
			// rows in which the pose is there to the third decimal: about the last third of each state's frames
			Check("frame log: rows of the drawn weapon's pose, and of drawn and sneaking", drawnRows > 40 && bothRows > 40);
			Check("frame log: rows at full aim have nothing of the layers and the rest distance", aimedRows > 15);
			Check("frame log: rows of the sprint with its distance", sprintRows > 60);
			Check("frame log: rows of the run forward and backward at the run speed", fwdRows > 120 && backRows17 > 100);
			Check("frame log: rows of the side steps with the trail's 6 units against the travel", rightRows > 60 && leftRows17 > 60);
			Check("frame log: the door's 5000 units are no travel", fast == 0);
			Check("frame log: without the dynamic camera nothing is added and the chase distance is the rest distance", offWrong == 0);
			// the seated frame of the dynamic camera part and (version 18) the one of the aim height part
			Check("frame log: the seated frames keep the rows' weights", handedBack == 2);
			Check("frame log: the engine's five turns of a knocked down player's body, each in its row", getUpRows == 5 &&
				getUpWrong == 0);
			// the tap's 4 frames, the press's 16 and the hold's frames up to the plugin's 0.3 s (17 or 18)
			printf("frame log: %d rows with the chase distance held for the view key\n", heldRows);
			Check("frame log: rows with the view key down hold the engine's chase distance", heldRows >= 35 && heldRows <= 40 &&
				heldWrong == 0 && heldOff == 0);
		}
		// version 19: the last three columns, and the rows of the aim height part
		{
			int cCls = col("aim_cls"), cQ = col("sneak_q"), cAimH = col("aim_height"), cA = col("a"), cOwned = col("owned");
			int cWeaponOut = col("weapon_out");
			bool have = cCls >= 0 && cQ >= 0 && cAimH >= 0 && cA >= 0 && cOwned >= 0 && cHeight >= 0 && cRaise >= 0 && cWeaponOut >= 0;
			Check("frame log: the version 19 columns keep their place", cCls == tail - 3 &&
				cQ == tail - 2 && cAimH == tail - 1);
			int rifleWalk = 0, pistolWalk = 0, rifleStand = 0, rifleSneak = 0, glideRows = 0, noClass = 0, otherClass = 0;
			int fullAimOff = 0, notOwnedGlide = 0, awayRows = 0;
			for (size_t i = 1; i < lines.size() && have; i++) {
				std::vector<std::string> c = Split(lines[i], ',');
				if (c.size() != head.size()) continue;
				double q = atof(c[cQ].c_str()), aimH = atof(c[cAimH].c_str()), h = atof(c[cHeight].c_str());
				bool full = c[cA] == "1.0000" && c[cOwned] == "1";
				rifleWalk += c[cCls] == "2" && full && q == 1.0 && c[cRaise] == "1.0000" && c[cHeight] == "9.000" && c[cAimH] == "9.000";
				pistolWalk += c[cCls] == "1" && full && q == 1.0 && c[cRaise] == "1.0000" && c[cHeight] == "4.000" && c[cAimH] == "4.000";
				rifleStand += c[cCls] == "2" && full && q == 0.0 && c[cRaise] == "0.0000" && c[cHeight] == "-10.000" &&
					c[cAimH] == "-10.000";
				rifleSneak += c[cCls] == "2" && full && q == 1.0 && c[cRaise] == "0.0000" && c[cHeight] == "-15.000" &&
					c[cAimH] == "-15.000";
				glideRows += q > 0.0 && q < 1.0;
				noClass += c[cCls] == "0";
				otherClass += c[cCls] != "0" && c[cCls] != "1" && c[cCls] != "2";
				// at full aim with the layers' height gone, the height written is the height at full aim
				fullAimOff += full && fabs(h - aimH) > 0.01;
				notOwnedGlide += c[cOwned] == "0" && q > 0.0 && q < 1.0;
				// the weapon put away in the rifle's sneak walk: the rifle's row while the aim weight falls
				awayRows += c[cCls] == "2" && c[cWeaponOut] == "0" && c[cAimH] == "9.000" && atof(c[cA].c_str()) > 0.0 &&
					atof(c[cA].c_str()) < 1.0;
			}
			printf("frame log: version 19: %d rifle sneak walk, %d pistol sneak walk, %d rifle standing, %d rifle still sneak rows "
				"at full aim; %d rows with the sneak's weight on its way; %d rows before a first aim\n", rifleWalk, pistolWalk,
				rifleStand, rifleSneak, glideRows, noClass);
			Check("frame log: rows of the rifle's sneak walk at full aim with the height at +9", rifleWalk >= 25);
			Check("frame log: rows of the pistol's sneak walk at full aim with the height at +4", pistolWalk >= 8);
			Check("frame log: rows of the rifle standing at -10 and in the still sneak at -15, at full aim", rifleStand >= 25 &&
				rifleSneak >= 20);
			Check("frame log: rows with the sneak's weight on its way", glideRows >= 40);
			Check("frame log: the class is none before a first aim and a pistol's or a rifle's after", noClass > 0 && otherClass == 0);
			Check("frame log: at full aim the height written is the height at full aim, in every row", fullAimOff == 0);
			Check("frame log: the sneak's weight does not glide in a row the plugin does not own", notOwnedGlide == 0);
			Check("frame log: the weapon put away under the aim: rows of the falling aim weight on the rifle's row", awayRows >= 10);
		}
		// version 20: the last three columns, and the rows of the pad part
		{
			int cPad = col("pad"), cSx = col("stick_x"), cSy = col("stick_y");
			Check("frame log: the version 20 columns are the last three", cPad == int(head.size()) - 3 &&
				cSx == int(head.size()) - 2 && cSy == int(head.size()) - 1);
			int stickRows = 0, bitRows = 0, offRows = 0, keyRows = 0, wrong = 0, backRows20 = 0, restStick = 0;
			for (size_t i = 1; i < lines.size() && cPad >= 0 && cSx >= 0 && cSy >= 0; i++) {
				std::vector<std::string> c = Split(lines[i], ',');
				if (c.size() != head.size()) continue;
				bool padWord = !(strtoul(c[cIn].c_str(), nullptr, 16) & 0x40) && (strtoul(c[cIn].c_str(), nullptr, 16) & 0xF);
				int pad = atoi(c[cPad].c_str());
				stickRows += pad == 1;
				bitRows += pad == 2;
				offRows += pad == 3;
				keyRows += pad == 0;
				// a pad word is marked 1, 2 or 3 and the keys' word 0; with the stick's angle taken the word that
				// went out has 0x40 unless the body was the view's (turn_mode 1), where it went out as it came
				wrong += padWord != (pad != 0);
				if (pad == 1 || pad == 2) {
					bool out40 = (strtoul(c[cOut].c_str(), nullptr, 16) & 0x40) != 0;
					wrong += c[cTurn] == "1" ? out40 || c[cOut] != c[cIn] : !out40;
				}
				backRows20 += pad == 1 && c[cSx] == "0.00" && c[cSy] == "-1.00" && c[cIn] == "0x0202" && c[cOut] == "0x0241";
				restStick += pad == 0 && c[cSx] == "0.00" && c[cSy] == "0.00";
			}
			printf("frame log: version 20: %d rows with the stick's angle, %d with the pad word's own direction, %d pad words "
				"with the rule off, %d keys' rows\n", stickRows, bitRows, offRows, keyRows);
			Check("frame log: rows of the pad with the stick's angle taken", stickRows > 1000);
			Check("frame log: rows of the pad with the word's own direction (no pad state, a state that does not fit)", bitRows > 200);
			Check("frame log: rows of a pad word with the rule off (bStick 0)", offRows > 150);
			Check("frame log: every pad word is marked, and its word goes out with 0x40 unless the body was the view's", wrong == 0);
			Check("frame log: rows of the stick pulled back: the word 0x0202 goes out as 0x0241", backRows20 > 150);
			Check("frame log: the stick's columns are zero in the rows without a pad", restStick > 1000);
		}
		int ruleRows = 0, wantRows = 0, closingRows = 0, brakeRows = 0, pivotRows = 0, holdRows = 0, attackRows = 0, backRows = 0;
		int offRowsTurn = 0, noAction = 0, lookRows = 0, lookOther = 0, followRows = 0, movedRows = 0, lookNotMoved = 0;
		int padClosingRows = 0, padPivotRows = 0, cPad20 = col("pad");
		for (size_t i = 1; i < lines.size() && all && cTurn >= 0 && cBack >= 0 && cLook >= 0 && cMoved >= 0 && cPad20 >= 0; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			int mode = atoi(c[cTurn].c_str());
			bool padRow = c[cPad20] != "0";      // version 20: the stick made the row's word
			offRowsTurn += mode == 0;
			ruleRows += mode == 2;
			wantRows += mode == 2 && atof(c[cWant].c_str()) >= 0.0;
			closingRows += mode == 3 && !padRow;
			padClosingRows += mode == 3 && padRow;
			brakeRows += mode == 4 && c[cIn] == "0x0242" && c[cOut] == "0x0241";
			pivotRows += mode == 5 && !padRow;
			padPivotRows += mode == 5 && padRow;
			holdRows += mode == 1 && atof(c[cHold].c_str()) > 0.0;
			attackRows += c[cAct] == "2";
			followRows += c[cAct] == "4";
			noAction += c[cAct] == "-1";
			backRows += c[cBack] != "0";
			lookRows += c[cLook] == "1";
			lookOther += c[cLook] != "0" && c[cLook] != "1";
			movedRows += atof(c[cMoved].c_str()) != 0.0;
			lookNotMoved += c[cLook] == "1" && atof(c[cMoved].c_str()) == 0.0;
		}
		printf("frame log: turn rows: %d off, %d the rule (%d with a wanted direction), %d closing, %d brake, %d reverse turn, "
			"%d in the attack hold, %d with the engine's turn, %d with a heading turned by others\n", offRowsTurn, ruleRows,
			wantRows, closingRows, brakeRows, pivotRows, holdRows, lookRows, movedRows);
		Check("frame log: rows of the rule, most of them with a wanted direction", ruleRows > 900 && wantRows > 700 && wantRows < ruleRows);
		// closings of five frames: the aim, and holstering with iStates 0 (an attack has none since version 13);
		// version 20's part adds four on the keys' word, where an aim brings a turned body to the view before a
		// case, and one on the pad's word
		Check("frame log: rows of the closings", closingRows >= 30 && closingRows <= 32);
		Check("frame log: the pad's closing has five rows", padClosingRows == 5);
		Check("frame log: brake rows keep forward while S is held (mv_in 0x0242, mv_out 0x0241)", brakeRows >= 24 && brakeRows <= 27);
		Check("frame log: rows of the reverse's turn", pivotRows >= 10 && pivotRows <= 14);
		Check("frame log: rows of the reverse's turn on the pad", padPivotRows >= 8 && padPivotRows <= 14);
		// the attack of six frames and the shot's twelve, each with the hold's 59 frames after it (132 to 140
		// rows), and version 15's two holds of two seconds, after the seat's call and after the engine's
		// clearing (119 rows each)
		Check("frame log: rows of the attacks and their holds, and of the two holds after a cleared seated rotation",
			holdRows >= 370 && holdRows <= 378);
		Check("frame log: eight rows with the attack action, ten with the shot's, -1 in every other row", attackRows == 8 &&
			followRows == 10 && noAction == int(rows) - 18);
		// version 15: the one frame in which the engine's clearing was found in a control frame
		Check("frame log: the seated rotation was written by others in one row, the engine's clearing", backRows == 1);
		// turn_look: the two single mouse turns with the body turned, the 120 mouse frames, and the frame with
		// a script's turn and the mouse; the mouse while aiming and while seated does not pass the patch's rule
		Check("frame log: the engine's turn read the heading alone in the 123 mouse frames with the body turned",
			lookRows == 123 && lookOther == 0 && lookNotMoved == 0);
		// turn_moved: those, and the frames a script alone turned the heading in (two, the recoil's thirty, the
		// turn back after the mouse frame) and the two doors; version 15: the engine's two turns of the knocked
		// down player; version 17: the engine's turn at the getting up with bGetUpKeepsView = 0 (with the switch
		// on the plugin has taken the turn before a control frame sees it)
		Check("frame log: the heading was turned by others in 161 frames", movedRows == 161);
		Check("frame log: the turn is off in every row outside its part", offRowsTurn > 2000);
		int shot10 = 0, shot60 = 0, shot25 = 0, shotOther = 0, ptRows = 0, ptZero = 0;
		for (size_t i = 1; i < lines.size() && all && cShot >= 0 && cPtZ >= 0; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			if (c[cShot] == "10.000") shot10++;
			else if (c[cShot] == "60.000") shot60++;
			else if (c[cShot] == "25.000") shot25++;
			else shotOther++;
			ptRows += c[cPtX] == "1001.500" && c[cPtY] == "-2002.250" && c[cPtZ] == "303.125";
			ptZero += c[cPtX] == "0.000" && c[cPtY] == "0.000" && c[cPtZ] == "0.000";
		}
		Check("frame log: the aim point in its three rows, no point in the others", ptRows == 3 && ptZero == int(rows) - 3);
		printf("frame log: shot limit 10 in %d rows, 60 in %d, 25 in %d, another value in %d\n", shot10, shot60, shot25, shotOther);
		// 10: the frames before [Camera] was on; another value: the 33 written from elsewhere while it was off
		Check("frame log: rows with the engine's shot limit, with 60, with 25 and with the value from elsewhere",
			shot10 > 100 && shot60 > 1000 && shot25 > 10 && shot25 < 90 && shotOther > 0 && shotOther < 60);
		int paRows = 0, paWrong = 0, paAimed = 0, paOther = 0, paSeenOff = 0, plainWrong = 0, t45Rows = 0, wideRows = 0;
		for (size_t i = 1; i < lines.size() && all && cScale >= 0 && cSide >= 0; i++) {
			if (sliderRow(i)) continue;
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			double sideValue = atof(c[cSide].c_str());
			bool dyn = c[cDynOn] == "1";   // version 17: the dynamic camera part has sides of its own
			t45Rows += c[cScale] == "1.1000";
			wideRows += !dyn && fabs(sideValue) > 38.001;
			if (c[cPa] == "1") {
				paRows++;
				paWrong += c[cDist] != "110.000" && c[cDist] != "90.000";
				paAimed += c[cSide] == "70.000" && c[cDist] == "110.000";
				paOther += c[cSide] == "85.000" && c[cDist] == "90.000";
				// the camera's place is a float near 70,000 units, whose step is 1/128 unit
				paSeenOff += fabs(atof(c[cSeen].c_str()) - sideValue) > 0.008;
				paWrong += atof(c[cScale].c_str()) < 1.05;
			}
			else {
				plainWrong += c[cDist] != "54.000" && c[cDist] != "45.000";   // [Aim] fDistance of this test, or the built-in value
				plainWrong += !dyn && fabs(sideValue) > 38.001;
			}
		}
		printf("frame log: %d rows with the large body, %d at full aim, %d with the other values, %d at scale 1.10\n", paRows,
			paAimed, paOther, t45Rows);
		Check("frame log: rows with the large body have its aim distance and a scale from fMinScale up", paRows > 150 && paWrong == 0);
		Check("frame log: rows at aim side 70 with aim distance 110", paAimed > 30);
		Check("frame log: rows at aim side 85 with aim distance 90", paOther > 10);
		Check("frame log: the side seen is the side written in every row with the large body", paSeenOff == 0);
		Check("frame log: every other row has [Aim] fDistance and a side within the rest side", plainWrong == 0);
		Check("frame log: a side beyond the rest side only with the large body", wideRows > 60 && wideRows < paRows);
		int agiRows = 0, slowRows = 0, offAgiRows = 0, leftRows = 0, glideRows = 0, keyRows = 0;
		for (size_t i = 1; i < lines.size() && all && cAgi >= 0 && cSide >= 0; i++) {
			std::vector<std::string> c = Split(lines[i], ',');
			if (c.size() != head.size()) continue;
			agiRows += c[cAgi] == "10.00" && c[cAcc] == "1.3000";
			slowRows += c[cAgi] == "1.00" && c[cAcc] == "0.7600";
			offAgiRows += c[cAgi] == "0.00" && c[cAcc] == "1.0000";
			double sideValue = atof(c[cSide].c_str());
			leftRows += c[cSide] == "-38.000";
			glideRows += c[cDynOn] != "1" && sideValue > -38.0 && sideValue < 38.0;
			keyRows += c[cKey] != "0" || c[cCon] != "0";
		}
		Check("frame log: rows at Agility 10 with the start and stop factor 1.3", agiRows > 100);
		Check("frame log: rows at Agility 1 with the factor 0.76", slowRows > 100);
		Check("frame log: rows without the layer have Agility 0 and factor 1", offAgiRows > 1000);
		Check("frame log: rows on the left shoulder and rows of the glides", leftRows > 40 && glideRows > 20 && glideRows < 40);
		Check("frame log: no swap key and no console in this test", keyRows == 0);
		Check("frame log: stop rows keep the direction (mv_in 0x0240, mv_out 0x0241, state 5)", stopRows > 100);
		Check("frame log: rows in the air have state 6", airRows > 15);
		Check("frame log: rising rows have mv_v under mv_w", riseRows > 100);
		Check("frame log: mv_base holds the run speed without the sprint", baseRows > 500);
	}

	}   // g_partCore

	// ---- version 21: [Squad], the engine's group strategies (engine.h, "the engine's group strategies").
	// After the frame log's checks, so its frames are not in their counts. The INI is read in a camera frame,
	// at most half a second after it was written: 45 frames.
	{
		const std::string squadPath = g_dir + "NVCombat_squad.csv", logPath = g_dir + "NVCombat.log";
		UInt8& setting = At<UInt8>(kIniNoGroupStrategies + kIniValue);
		const char* none = nullptr;
		// (a) no [Squad] section: the three calls pass through, nothing is written
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
		int updates = g_groupUpdates, asked = g_engineMaxCalls;
		g_siteGroupUpdate(g_group, nullptr);
		Check("squad off: the strategy update's call reaches the engine's function once", g_groupUpdates == updates + 1);
		Check("squad off: Flank's start test gets the engine's value", g_siteFlankMax(g_groupInfo, nullptr) == kIntMin &&
			g_engineMaxCalls == asked + 1);
		Check("squad off: the engine's setting is as the exe built it", setting == 1);
		Check("squad off: no squad log is made", GetFileAttributesA(squadPath.c_str()) == INVALID_FILE_ATTRIBUTES);
		{
			int advanceAsked = g_advanceAsked, flankAsked = g_flankAsked;
			bool yes = AskStart(kStrategyTypeAdvance);
			g_advanceEngine = false;
			bool no = AskStart(kStrategyTypeAdvance);
			g_advanceEngine = true;
			Check("squad off: Advance's start test gives the engine's answer, yes and no, and Flank's is not asked",
				yes && !no && g_advanceAsked == advanceAsked + 2 && g_flankAsked == flankAsked);
		}
		{
			// version 23: the go-on test and the guard with no [Squad] section
			int goesOnAsked = g_goesOnAsked;
			bool yes = AskGoesOn();
			g_goesOnEngine = false;
			bool no = AskGoesOn();
			g_goesOnEngine = true;
			Check("squad off: Advance's go-on test gives the engine's answer, yes and no", yes && !no && g_goesOnAsked == goesOnAsked + 2);
			At<char*>(g_squadActor[0], kStubActorController) = nullptr;      // the player as member 0
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			At<char*>(g_squadActor[0], kStubActorController) = g_squadCtl[0];
			Check("squad off: the engine picks nothing, so a group with the player in it is updated as in the game",
				g_groupUpdates == updates + 1);
		}
		// (b) bEnable alone: the setting goes to 0, the start tests are left as the engine has them
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, "bEnable = 1");
		Frames(45);
		Check("[Squad] bEnable: the engine's setting is 0", setting == 0);
		Check("[Squad] bEnable without bFlank: Flank's start test still gets the engine's value",
			g_siteFlankMax(g_groupInfo, nullptr) == kIntMin);
		setting = 1;     // as if the game had read its INI again
		Frames(45);
		Check("[Squad] bEnable: a setting put back to 1 from elsewhere is 0 again within half a second", setting == 0);
		// (c) the start tests and the log
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
			"bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
		Frames(45);
		asked = g_engineMaxCalls;
		Check("[Squad] bFlank: Flank's start test gets the highest detection level of 50, 80 and -20",
			g_siteFlankMax(g_groupInfo, nullptr) == 80 && g_engineMaxCalls == asked + 1);
		Check("[Squad] bAmbush off: Ambush's start test gets the engine's value", g_siteAmbushMax(g_groupInfo, nullptr) == kIntMin);
		g_engineMax = 95;
		Check("an engine's value above the real one is kept", g_siteFlankMax(g_groupInfo, nullptr) == 95);
		g_engineMax = kIntMin;
		At<int>(g_squadState[0], kStateDetection) = -30;
		At<int>(g_squadState[1], kStateDetection) = 0;
		Check("nobody detects the target (-30, 0, -20): the test gets 0, which is not above 0",
			g_siteFlankMax(g_groupInfo, nullptr) == 0);
		At<char*>(g_squadActor[1], kStubActorController) = nullptr;
		Check("a member with no combat controller is left out (-30, -20)", g_siteFlankMax(g_groupInfo, nullptr) == -20);
		At<UInt32>(g_group, kGroupMembers + kArrayCount) = 0;
		Check("a group with no member: the engine's value", g_siteFlankMax(g_groupInfo, nullptr) == kIntMin);
		At<UInt32>(g_group, kGroupMembers + kArrayCount) = 3;
		At<char*>(g_squadActor[1], kStubActorController) = g_squadCtl[1];
		At<int>(g_squadState[0], kStateDetection) = 50;
		At<int>(g_squadState[1], kStateDetection) = 80;
		// the log: a row per member when a row is due or the strategy changed
		Check("[Squad] bLog: the squad log is there", GetFileAttributesA(squadPath.c_str()) != INVALID_FILE_ATTRIBUTES);
		updates = g_groupUpdates;
		g_siteGroupUpdate(g_group, nullptr);                             // A: the group is seen first, no strategy
		g_siteGroupUpdate(g_group, nullptr);                             // B: at once again: nothing is due
		At<char*>(g_group, kGroupStrategy) = g_strategy;                 // the engine started a flank
		At<int>(g_squadMembers, 2 * kMemberSize + kMemberRole) = 1;
		g_siteGroupUpdate(g_group, nullptr);                             // C: a change, written at once
		Sleep(80);
		At<UInt8>(g_group, kGroupStrategyForced) = 1;
		g_siteGroupUpdate(g_group, nullptr);                             // D: forced from the console
		At<char*>(g_group, kGroupStrategy) = nullptr;
		At<UInt8>(g_group, kGroupStrategyForced) = 0;
		At<int>(g_squadMembers, 2 * kMemberSize + kMemberRole) = 0;
		g_siteGroupUpdate(g_group, nullptr);                             // E: the flank is over
		Check("[Squad] bLog: every call reached the engine's function", g_groupUpdates == updates + 5);
		{
			std::vector<std::string> lines = Split(ReadAll(squadPath), '\n');
			// version 24: the file is written in text mode, so each line ends in "\r\n"; the last column, read now,
			// must not carry the "\r"
			for (std::string& line : lines)
				if (!line.empty() && line.back() == '\r') line.pop_back();
			std::vector<std::string> head = Split(lines[0], ',');
			auto col = [&](const char* name) {
				for (size_t i = 0; i < head.size(); i++) if (head[i] == name) return int(i);
				return -1;
			};
			int cStrategy = col("strategy"), cForced = col("forced"), cI = col("i"), cRef = col("ref"), cRole = col("role"),
				cDet = col("det"), cGun = col("gun"), cP1 = col("proc1"), cP2 = col("proc2"), cX = col("x"), cPx = col("px"),
				cMembers = col("members"), cTargets = col("targets"), cSeen = col("seen_x"), cOut = col("out");
			bool all = cStrategy >= 0 && cForced >= 0 && cI >= 0 && cRef >= 0 && cRole >= 0 && cDet >= 0 && cGun >= 0 &&
				cP1 >= 0 && cP2 >= 0 && cX >= 0 && cPx >= 0 && cMembers >= 0 && cTargets >= 0 && cSeen >= 0 && cOut >= 0;
			// version 24: fourteen more, after version 23's 24, which keep their places
			int cDist = col("dist"), cRatio = col("ratio"), cThr = col("thr"), cWeak = col("weak"), cConf = col("conf"),
				cCmod = col("cmod"), cStr = col("str"), cSbase = col("sbase"), cFst = col("fst"), cGoal = col("goal"),
				cGown = col("gown"), cGenemy = col("genemy"), cRall = col("rall"), cRgun = col("rgun");
			bool all24 = cDist == 24 && cRatio >= 0 && cThr >= 0 && cWeak >= 0 && cConf >= 0 && cCmod >= 0 && cStr >= 0 &&
				cSbase >= 0 && cFst >= 0 && cGoal >= 0 && cGown >= 0 && cGenemy >= 0 && cRall >= 0 && cRgun == 37;
			// version 25: two more, after version 24's 38
			int cHurt = col("hurt"), cFled = col("fled");
			// version 26: three more, after version 25's 40
			int cFplace = col("fplace"), cFpx = col("fpx"), cFpy = col("fpy");
			// version 30: F10's eleven, after version 26's 43
			int cF10 = col("f10"), cFown = col("fown"), cFest = col("fest"), cFtrue = col("ftrue"), cFknown = col("fknown"),
				cFtgt = col("ftgt"), cFR = col("fR"), cFthr = col("fthr"), cFJ = col("fJ"), cFkind = col("fkind"), cFh = col("fh");
			// version 33: two more, after version 30's 54
			int cFlvl = col("flvl"), cFhold = col("fhold");
			Check("squad log: the header names every column the checks use (73 columns; version 23's 24, version 24's 14, "
				"version 25's 2 and version 26's 3 first, in their places, then F10's 11, version 33's 2, version 42's 8, version 43's 2, version 44's 4 and version 45's 3)", all && all24 &&
				head.size() == 73 && cFlvl == 54 && cFhold == 55 && col("tref") == 56 && col("tdist") == 57 &&
				col("wtype") == 58 && col("wmax") == 59 && col("act") == 60 && col("mh") == 61 && col("mhw") == 62 &&
				col("rcap") == 63 && col("tlook") == 64 && col("tsee") == 65 &&
				col("pat") == 66 && col("gsrc") == 67 && col("gdist") == 68 && col("ghid") == 69 &&
				col("prole") == 70 && col("fpsrc") == 71 && col("fpdist") == 72 &&
				cPx == 21 && cStrategy == 3 && cHurt == 38 && cFled == 39 && cFplace == 40 && cFpx == 41 && cFpy == 42 &&
				cF10 == 43 && cFown == 44 && cFest == 45 && cFtrue == 46 && cFknown == 47 && cFtgt == 48 && cFR == 49 &&
				cFthr == 50 && cFJ == 51 && cFkind == 52 && cFh == 53);
			std::vector<std::vector<std::string>> rows;
			for (size_t i = 1; i < lines.size(); i++) {
				std::vector<std::string> c = Split(lines[i], ',');
				if (c.size() == head.size()) rows.push_back(c);
			}
			Check("squad log: four batches of three rows (the call at once after the first wrote none)", rows.size() == 12);
			if (all && rows.size() == 12) {
				char px[32];
				sprintf_s(px, "%.1f", At<float>(g_player, kRefPos));
				Check("squad log, first batch: no strategy, three members, one target, the player's place",
					rows[0][cStrategy] == "-1" && rows[0][cForced] == "0" && rows[0][cMembers] == "3" && rows[0][cTargets] == "1" &&
					rows[0][cPx] == px);
				Check("squad log, first batch: member 0 at x 100 detects at 50 and carries a gun, member 2 at -20 without one",
					rows[0][cI] == "0" && rows[0][cRef] == "FF000A01" && rows[0][cX] == "100.0" && rows[0][cDet] == "50" &&
					rows[0][cGun] == "1" && rows[2][cI] == "2" && rows[2][cRef] == "FF000A03" && rows[2][cDet] == "-20" &&
					rows[2][cGun] == "0" && rows[0][cOut] == "0" && rows[0][cSeen] == "7.0");
				Check("squad log: the classes of the two procedures (member 0 attacks, member 1 searches)",
					rows[0][cP1] == "01090ED4" && rows[0][cP2] == "00000000" && rows[1][cP1] == "00000000" &&
					rows[1][cP2] == "01091DB4");
				Check("squad log, second batch: the flank and member 2's role", rows[3][cStrategy] == "2" && rows[3][cForced] == "0" &&
					rows[3][cRole] == "0" && rows[5][cRole] == "1");
				Check("squad log, third batch: forced", rows[6][cStrategy] == "2" && rows[6][cForced] == "1" && rows[8][cRole] == "1");
				Check("squad log, fourth batch: no strategy, no role", rows[9][cStrategy] == "-1" && rows[9][cForced] == "0" &&
					rows[11][cRole] == "0");
			}
			if (all && all24 && rows.size() == 12) {
				// version 24: what the engine weighs, as the stub set it before the load
				Check("squad log 24: member 0, brave (3), ratio 0.41 under the threshold 0.5: outmatched",
					rows[0][cRatio] == "0.41" && rows[0][cConf] == "3" && rows[0][cCmod] == "0" && rows[0][cThr] == "0.5" &&
					rows[0][cWeak] == "1");
				Check("squad log 24: member 1, average (2) with the modifier 0.25 at the start value 100: threshold 0.75, not outmatched",
					rows[1][cRatio] == "100" && rows[1][cConf] == "2" && rows[1][cCmod] == "0.25" && rows[1][cThr] == "0.75" &&
					rows[1][cWeak] == "0" && rows[1][cFst] == "1");
				Check("squad log 24: member 2, foolhardy (4): threshold 0 (the modifier is not taken off 0), not outmatched",
					rows[2][cRatio] == "1.5" && rows[2][cConf] == "4" && rows[2][cThr] == "0" && rows[2][cWeak] == "0" &&
					rows[2][cFst] == "0");
				Check("squad log 24: the strengths, own and base", rows[0][cStr] == "1234.25" && rows[0][cSbase] == "12.5" &&
					rows[1][cStr] == "0" && rows[2][cStr] == "310.5" && rows[2][cSbase] == "3.25");
				Check("squad log 24: the goals: KillTarget (14), a goal not in the table (-2), no plan (-1)",
					rows[0][cGoal] == "14" && rows[1][cGoal] == "-2" && rows[2][cGoal] == "-1");
				Check("squad log 24: the group's two strengths in every row", rows[0][cGown] == "2500.25" &&
					rows[0][cGenemy] == "6100" && rows[2][cGown] == "2500.25" && rows[11][cGenemy] == "6100");
				Check("squad log 24: the two reaches behind `gun`", rows[0][cRall] == "1500.0" && rows[0][cRgun] == "1500.0" &&
					rows[2][cRall] == "1500.0" && rows[2][cRgun] == "0.0");
				Check("squad log 25: hurt -1 for a man nobody has hit, 50 s for member 1; nobody seen fleeing",
					rows[0][cHurt] == "-1.00" && rows[1][cHurt] == "50.00" && rows[2][cHurt] == "-1.00" && rows[0][cFled] == "-1.00" &&
					rows[11][cFled] == "-1.00");
				const float* p = &At<float>(g_player, kRefPos);
				double want = sqrt(pow(100.0 - p[0], 2) + pow(-2000.0 - p[1], 2) + pow(5900.0 - p[2], 2));
				Near("squad log 24: member 0's distance to the player", atof(rows[0][cDist].c_str()), want, 0.11);
			}
			std::string log = ReadAll(logPath);
			Check("NVCombat.log: the strategy's start with the roles", Count(log, "strategy none -> flank; 3 members") == 1 &&
				Count(log, "FF000A01=0 FF000A02=0 FF000A03=1") >= 1);
			Check("NVCombat.log: the forced strategy and its end", Count(log, "strategy flank -> flank (forced from the console)") == 1 &&
				Count(log, "strategy flank -> none") == 1);
			Check("NVCombat.log: the start tests the plugin answered", Count(log, "squad: Flank's start test for group") == 5 &&
				Count(log, "the highest detection level of 3 members 80, passed on 80 (above 0") == 1 &&
				Count(log, "passed on 0 (not above 0: no start)") == 1 && Count(log, "squad: Ambush's start test for group") == 0);
			Check("NVCombat.log: the setting's write is told", Count(log, "bDisableCombatGroupStrategies was 1 and is 0 now") == 2);
		}
		// (c2) version 22, the order of the pick. The group of (c): three members, two with a gun, who detect at
		// 50, 80 and -20, so Flank's start test passes with bFlank. Advance's passes too (the stub's flag).
		{
			// bFlankFirst missing: the engine's order
			int advanceAsked = g_advanceAsked, flankAsked = g_flankAsked;
			Check("bFlankFirst off: Advance's start test is the engine's, and the plugin does not ask Flank's",
				AskStart(kStrategyTypeAdvance) && g_advanceAsked == advanceAsked + 1 && g_flankAsked == flankAsked);
			Check("bFlankFirst off: Flank's own test passes for this group", AskStart(kStrategyTypeFlank));
			Check("bFlankFirst off: the pick takes Advance although Flank could start (step 3, fight B)", StubPick() == 1);
			At<char*>(g_group, kGroupStrategy) = g_strategy;
			Check("bFlankFirst off: an advance replaces a running flank", StubPick() == 1);
			At<char*>(g_group, kGroupStrategy) = nullptr;
			// bFlankFirst on
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlank = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			int gateLines = Count(ReadAll(logPath), "squad: Flank's start test for group");
			advanceAsked = g_advanceAsked;
			flankAsked = g_flankAsked;
			Check("bFlankFirst: Advance's start test answers no while Flank can start; the engine's test ran, Flank's once",
				!AskStart(kStrategyTypeAdvance) && g_advanceAsked == advanceAsked + 1 && g_flankAsked == flankAsked + 1);
			Check("bFlankFirst: the plugin's own question to Flank's test writes no start test line",
				Count(ReadAll(logPath), "squad: Flank's start test for group") == gateLines);
			Check("bFlankFirst: the pick takes Flank", StubPick() == 2);
			Check("bFlankFirst: the pick's own question to Flank's test is logged as before",
				Count(ReadAll(logPath), "squad: Flank's start test for group") == gateLines + 1);
			// a flank runs: an advance would end it
			At<char*>(g_group, kGroupStrategy) = g_strategy;
			g_flankRested = false;                                       // as the engine has it while a flank runs
			flankAsked = g_flankAsked;
			Check("bFlankFirst: while a flank runs Advance's start test answers no, without asking Flank's",
				!AskStart(kStrategyTypeAdvance) && g_flankAsked == flankAsked);
			Check("bFlankFirst: a running flank stays at the pick", StubPick() == 2);
			// the flank is over, within the last 30 s: Advance as the engine has it
			At<char*>(g_group, kGroupStrategy) = nullptr;
			Check("bFlankFirst: after a flank (30 s not over) Advance starts", AskStart(kStrategyTypeAdvance) && StubPick() == 1);
			g_flankRested = true;
			g_flankMixed = true;
			Check("bFlankFirst: the two sides stand among each other, no flank can start: Advance", StubPick() == 1);
			g_flankMixed = false;
			At<int>(g_squadState[0], kStateDetection) = -30;
			At<int>(g_squadState[1], kStateDetection) = 0;
			Check("bFlankFirst: nobody detects the target, no flank can start: Advance's answer is the engine's",
				AskStart(kStrategyTypeAdvance));
			At<int>(g_squadState[0], kStateDetection) = 50;
			At<int>(g_squadState[1], kStateDetection) = 80;
			// the engine's own no stays no, and Flank is then asked by the pick alone
			g_advanceEngine = false;
			flankAsked = g_flankAsked;
			Check("bFlankFirst: the engine's no stays no and the plugin does not ask Flank's test",
				!AskStart(kStrategyTypeAdvance) && g_flankAsked == flankAsked);
			Check("bFlankFirst: with Advance's no the pick reaches Flank (step 3, fight C)", StubPick() == 2);
			g_advanceEngine = true;
			// a running advance stays: the pick does not ask the running strategy's test
			At<char*>(g_group, kGroupStrategy) = g_strategyAdvance;
			advanceAsked = g_advanceAsked;
			Check("bFlankFirst: a running advance stays, its start test is not asked", StubPick() == 1 && g_advanceAsked == advanceAsked);
			At<char*>(g_group, kGroupStrategy) = nullptr;
			// the table's entry is not Flank's object: nothing is called, the engine's answer stands
			At<char*>(kStrategyTable + 4 * kStrategyTypeFlank) = nullptr;
			flankAsked = g_flankAsked;
			bool noEntry = AskStart(kStrategyTypeAdvance);
			At<char*>(kStrategyTable + 4 * kStrategyTypeFlank) = g_strategy;
			At<UInt32>(g_strategy, 0) = 0x0108D94C;                      // the base class's vtable
			bool otherClass = AskStart(kStrategyTypeAdvance);
			At<UInt32>(g_strategy, 0) = kVtblStrategyFlank;
			Check("bFlankFirst: no Flank object in the table, or one of another class: the engine's answer, nothing called",
				noEntry && otherClass && g_flankAsked == flankAsked);
			// bFlank off: Flank's test reads the engine's value and cannot pass, so Advance is the engine's
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			Check("bFlankFirst without bFlank: no flank can start, the pick takes Advance", AskStart(kStrategyTypeAdvance) &&
				StubPick() == 1);
			{
				std::string log = ReadAll(logPath);
				Check("NVCombat.log: version 22's lines (the hook at load, the answers, the note without bFlank)",
					Count(log, "squad order: Advance's start test installed") == 1 &&
					Count(log, "after all plugins loaded: Advance's start test still points at NVCombat") == 1 &&
					Count(log, "passed and is answered no: a flank can start") == 2 &&
					Count(log, "passed and is answered no: a flank runs") == 2 &&
					Count(log, "note: [Squad] bFlankFirst acts only with bEnable = 1 and bFlank = 1") == 1 &&
					Count(log, "flank before advance 1") == 2);
			}
		}
		// (c3) version 23, the guard: while the engine picks strategies, a group of two or more with a member
		// the pick's info block cannot take is not handed to the engine's update (step 4, fight E).
		{
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlank = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			Check("the guard: a group whose members all have a controller and a state is updated", g_groupUpdates == updates + 1);
			// member 0 is the player: its virtual +0x428 returns 0. The console left a forced strategy behind.
			At<char*>(g_squadActor[0], kStubActorController) = nullptr;
			At<char*>(g_group, kGroupStrategy) = g_strategy;
			At<UInt8>(g_group, kGroupStrategyForced) = 1;
			size_t rowsBefore = Split(ReadAll(squadPath), '\n').size();
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			Sleep(80);
			g_siteGroupUpdate(g_group, nullptr);
			Check("the guard: a group with the player in it does not reach the engine's function", g_groupUpdates == updates);
			Check("the guard: a strategy the group still held is cleared, as the engine clears it for a group of one",
				At<char*>(g_group, kGroupStrategy) == nullptr && At<UInt8>(g_group, kGroupStrategyForced) == 0);
			Check("the guard: the squad log still gets the group's rows", Split(ReadAll(squadPath), '\n').size() > rowsBefore);
			// the player alone: the engine's own case, it does nothing for a group of one
			At<UInt32>(g_group, kGroupMembers + kArrayCount) = 1;
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			Check("the guard: a group of one is the engine's own case and is updated", g_groupUpdates == updates + 1);
			At<UInt32>(g_group, kGroupMembers + kArrayCount) = 3;
			At<char*>(g_squadActor[0], kStubActorController) = g_squadCtl[0];
			// a controller without a combat state, and a member entry without an actor
			At<char*>(g_squadCtl[2], kControllerState) = nullptr;
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			At<char*>(g_squadCtl[2], kControllerState) = g_squadState[2];
			bool noState = g_groupUpdates == updates;
			At<char*>(g_squadMembers, 1 * kMemberSize + kMemberActor) = nullptr;
			g_siteGroupUpdate(g_group, nullptr);
			At<char*>(g_squadMembers, 1 * kMemberSize + kMemberActor) = g_squadActor[1];
			Check("the guard: a member with no combat state, or an entry with no actor, keeps the group out as well",
				noState && g_groupUpdates == updates);
			g_siteGroupUpdate(g_group, nullptr);
			Check("the guard: the same group is updated again once every member can be read", g_groupUpdates == updates + 1);
			{
				std::string log = ReadAll(logPath);
				Check("NVCombat.log: one line for the group the guard left out, with the member that has no controller",
					Count(log, "is left out of the engine's strategy update") == 1 &&
					Count(log, "is left out of the engine's strategy update: 3 members, and member FF000A01") == 1);
			}
		}
		// (c4) version 23, the advance that started as a pair: Advance's go-on test (step 4, fight D)
		{
			int goesOnAsked = g_goesOnAsked;
			// an advance that starts with three members who count; no flank can start (the two sides stand mixed)
			g_flankMixed = true;
			bool startedThree = AskStart(kStrategyTypeAdvance);
			g_flankMixed = false;
			At<char*>(g_group, kGroupStrategy) = g_strategyAdvance;
			Check("go-on: an advance that started with three members goes on although a flank could start now",
				startedThree && AskGoesOn() && g_goesOnAsked == goesOnAsked + 1);
			// the pair: the first pick comes when the group gets its second member
			At<char*>(g_group, kGroupStrategy) = nullptr;
			At<UInt32>(g_group, kGroupMembers + kArrayCount) = 2;
			At<int>(g_groupInfo, kInfoCount) = 2;
			g_infoOthers = 0;
			Check("go-on: the pair cannot flank, so Advance's start test passes with bFlankFirst and the pick takes Advance",
				StubPick() == 1);
			At<char*>(g_group, kGroupStrategy) = g_strategyAdvance;
			Check("go-on: the pair's advance goes on while the group is a pair", AskGoesOn());
			// the third member joins (no gun, as built in the group above)
			At<UInt32>(g_group, kGroupMembers + kArrayCount) = 3;
			At<int>(g_groupInfo, kInfoCount) = 3;
			g_infoOthers = 1;
			Check("go-on: version 22's pick leaves the running advance (the fault of fight D)", StubPick() == 1);
			At<UInt8>(g_group, kGroupStrategyForced) = 1;
			Check("go-on: an advance forced from the console goes on", AskGoesOn());
			At<UInt8>(g_group, kGroupStrategyForced) = 0;
			At<int>(g_squadState[0], kStateDetection) = -30;
			At<int>(g_squadState[1], kStateDetection) = 0;
			Check("go-on: nobody detects the target (-30, 0, -20): no flank could start, the advance goes on", AskGoesOn());
			At<int>(g_squadState[0], kStateDetection) = 50;
			At<int>(g_squadState[1], kStateDetection) = 80;
			At<UInt8>(g_squadState[2], kStateOut) = 1;
			Check("go-on: the third member does not count yet (out): the advance goes on", AskGoesOn());
			At<UInt8>(g_squadState[2], kStateOut) = 0;
			At<float>(g_squadState[0], kStateRangeGun) = 0.f;
			At<float>(g_squadState[1], kStateRangeGun) = 0.f;
			Check("go-on: no member with a gun: the advance goes on", AskGoesOn());
			At<float>(g_squadState[0], kStateRangeGun) = 1500.f;
			At<float>(g_squadState[1], kStateRangeGun) = 1500.f;
			int mixedAsked = g_mixedAsked;
			g_flankMixed = true;
			Check("go-on: the two sides stand among each other: the advance goes on; the engine's function was asked once, "
				"and not in the cases before", AskGoesOn() && g_mixedAsked == mixedAsked + 1 && mixedAsked == 0);
			g_flankMixed = false;
			g_goesOnEngine = false;
			Check("go-on: the engine's no stays no", !AskGoesOn());
			g_goesOnEngine = true;
			// bFlankFirst off for a moment: the engine's answer
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			Check("go-on: with bFlankFirst off the advance goes on", AskGoesOn());
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			Check("go-on: with bFlank off no flank can start, the advance goes on", AskGoesOn());
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlank = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
			Frames(45);
			// three who count, two with a gun, the highest detection level 80: the answer is no
			goesOnAsked = g_goesOnAsked;
			Check("go-on: the pair's advance is answered no once the group has three; the engine's test ran first",
				!AskGoesOn() && g_goesOnAsked == goesOnAsked + 1);
			Check("go-on: asked again, the same advance goes on (the answer is given once)", AskGoesOn());
			// the engine clears the strategy; at its next pick Advance rests and the walk reaches Flank
			At<char*>(g_group, kGroupStrategy) = nullptr;
			g_advanceEngine = false;
			Check("go-on: the next pick reaches Flank", StubPick() == 2);
			g_advanceEngine = true;
			{
				std::string log = ReadAll(logPath);
				Check("NVCombat.log: one go-on line, with the group's count, guns and detection level",
					Count(log, "squad: Advance's go-on test for group") == 1 &&
					Count(log, "the group has 3 now (2 with a gun, the highest detection level 80)") == 1);
				Check("NVCombat.log: version 23's lines at load and after all plugins loaded",
					Count(log, "NVCombat 51,") == 1 && Count(log, "squad order: Advance's go-on test installed") == 1 &&
					Count(log, "after all plugins loaded: Advance's go-on test still points at NVCombat") == 1 &&
					Count(log, "Advance's start test is not the plugin's") == 0);
			}
		}
		// (c5) version 24: the flank notice. The group of (c) gets two targets, the second of them the player; a
		// flank "starts" when one update sees the group without a strategy and the next with the flank object.
		{
			At<char*>(g_targets, kTargetActor) = nullptr;
			At<char*>(g_targets, kTargetSize + kTargetActor) = g_player;
			At<char*>(g_group, kGroupTargets + kArrayData) = g_targets;
			At<UInt32>(g_group, kGroupTargets + kArrayCount) = 2;
			At<UInt8>(g_group, kGroupStrategyForced) = 0;
			for (int i = 0; i < 3; i++) At<int>(g_squadMembers, i * kMemberSize + kMemberRole) = i == 2 ? 1 : 0;
			auto flankStarts = [&]() {
				At<char*>(g_group, kGroupStrategy) = nullptr;
				g_siteGroupUpdate(g_group, nullptr);
				At<char*>(g_group, kGroupStrategy) = g_strategy;
				g_siteGroupUpdate(g_group, nullptr);
			};
			auto notices = [&]() { return Count(ReadAll(logPath), "squad: flank notice at frame"); };
			const char* squad24 = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05\r\nbFlankNotice = 1";
			// the key missing: nothing
			int hud = g_hudCalls, av = g_noticeAv, lines = notices();
			flankStarts();
			Frames(2);
			Check("notice off: a flank against the player shows nothing and reads nothing", g_hudCalls == hud &&
				g_noticeAv == av && notices() == lines);
			// on, a character with Perception 5, Survival 30, Intelligence 5: read, not shown, one line
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, squad24);
			Frames(45);
			flankStarts();
			Check("notice: the group's update shows nothing itself (the camera frame does)", g_hudCalls == hud && g_noticeAv == av);
			Frames(1);
			Check("notice: Perception 5, Survival 30, Intelligence 5: the three values are read once, nothing is shown",
				g_hudCalls == hud && g_noticeAv == av + 3);
			Check("NVCombat.log: one notice line, not shown, with the values and the needs",
				notices() == lines + 1 && Count(ReadAll(logPath), "Perception 5, Survival 30, Intelligence 5 (needed 7, 50 or 8); "
					"not shown: the character does not notice it") == 1 &&
				Count(ReadAll(logPath), "started a flank against the player (3 members, 1 with the flank role)") == 1);
			Frames(2);
			Check("notice: one flank, one line; later frames read nothing", g_noticeAv == av + 3 && notices() == lines + 1);
			// Perception 7: shown, with the built-in text, for 3 s, no icon, no sound
			g_playerPer = 7.f;
			flankStarts();
			Frames(1);
			Check("notice: Perception 7 shows the built-in text once", g_hudCalls == hud + 1 &&
				strcmp(g_hudText, "They are moving to flank you.") == 0);
			Check("notice: the HUD's message gets emotion 0, no icon, no sound, 3 s", g_hudArgsOk && g_hudSeconds == 3.f);
			Check("NVCombat.log: the line says shown", Count(ReadAll(logPath), "shown: \"They are moving to flank you.\"") == 1);
			// the flank runs on: nothing new
			g_siteGroupUpdate(g_group, nullptr);
			Frames(2);
			Check("notice: a flank that runs on gives no second notice", g_hudCalls == hud + 1 && notices() == lines + 2);
			// it ends and starts again at once: the cooldown (20 s)
			flankStarts();
			Frames(1);
			Check("notice: a new flank within 20 s is not shown, and the line says why", g_hudCalls == hud + 1 &&
				notices() == lines + 3 && Count(ReadAll(logPath), "not shown: the last notice was ") == 1);
			// two flanks within one frame: one notice
			g_playerPer = 5.f;
			g_playerSurv = 50.f;
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
				"bEnable = 1\r\nbFlank = 1\r\nbFlankNotice = 1\r\nfNoticeCooldown = 0.05\r\nsNoticeText = \"Flankers, left!\"");
			Frames(45);
			Sleep(80);
			flankStarts();
			flankStarts();
			Frames(1);
			Check("notice: Survival 50 alone, a custom text in quotes, without the squad log; two flanks in one frame, one notice",
				g_hudCalls == hud + 2 && strcmp(g_hudText, "Flankers, left!") == 0 && notices() == lines + 4);
			g_playerSurv = 30.f;
			g_playerInt = 8.f;
			Sleep(80);
			flankStarts();
			Frames(1);
			Check("notice: Intelligence 8 alone, after the cooldown", g_hudCalls == hud + 3);
			g_playerInt = 5.f;
			g_playerPer = 10.f;
			// the player not among the targets, and a strategy that is not a flank: no notice
			At<char*>(g_targets, kTargetSize + kTargetActor) = nullptr;
			Sleep(80);
			int avBefore = g_noticeAv;
			flankStarts();
			Frames(1);
			Check("notice: a flank against someone else: nothing", g_hudCalls == hud + 3 && g_noticeAv == avBefore &&
				notices() == lines + 5);
			At<char*>(g_targets, kTargetSize + kTargetActor) = g_player;
			At<char*>(g_group, kGroupStrategy) = nullptr;
			g_siteGroupUpdate(g_group, nullptr);
			At<char*>(g_group, kGroupStrategy) = g_strategyAdvance;
			g_siteGroupUpdate(g_group, nullptr);
			Frames(1);
			Check("notice: an advance against the player: nothing", g_hudCalls == hud + 3 && notices() == lines + 5);
			At<char*>(g_group, kGroupStrategy) = nullptr;
			g_siteGroupUpdate(g_group, nullptr);
			g_playerPer = 5.f;
			At<int>(g_squadMembers, 2 * kMemberSize + kMemberRole) = 0;
			std::string log = ReadAll(logPath);
			Check("NVCombat.log: the settings line names the notice, its needs and its text",
				Count(log, "settings: flank notice 1 (Perception 7, Survival 50 or Intelligence 8; at most one per 20.0 s): "
					"\"They are moving to flank you.\"") >= 1);
			Check("NVCombat.log: at load the HUD's message function starts as expected", Count(log,
				"squad notice: the HUD's message function starts as expected") == 1);
			Check("NVCombat.log: after the game's start, the thresholds the test reads and the settings, which differ",
				Count(log, "the ratio test's thresholds (0x011C52A8; cowardly, cautious, average, brave, foolhardy): 1000 2 1 0.5 0; "
					"the settings fConfidence*: 1000 0.375 0.1875 0.0375 0 (they differ: the test reads the table)") == 1);
			Check("the notice wrote no squad fault", Count(log, "SQUAD FAULT ") == 0);
		}
		// (c6) version 25: the ratio gate and the memory of men who fled (docs/feature-plan.md, F3, "Version 25, the
		// design"). Member 0 has not been hit, member 1 was hit 50 s ago, member 2 has not been hit and will flee.
		{
			auto weighLines = [&]() { return Count(ReadAll(logPath), "squad weigh: the gate is opened for "); };
			auto dueLines = [&]() { return Count(ReadAll(logPath), "is in a new fight (state 0x"); };
			const char* base25 = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, base25);
			Frames(45);
			Check("gate, keys off: not hit, the ratio stays 100; hit 50 s ago, weighed (the game's code and its 120 s)",
				Weighed(g_squadState[0]) == 0 && Weighed(g_squadState[1]) == 1 && Weighed(g_squadState[2]) == 0);
			At<float>(g_squadState[1], kStateHitStamp) = 879.f;
			Check("gate, keys off: hit 121 s ago, the ratio stays 100", Weighed(g_squadState[1]) == 0);
			At<float>(g_squadState[1], kStateHitStamp) = 950.f;
			Check("gate, keys off: the plugin wrote no line", weighLines() == 0);
			// on sight
			std::string onSight = std::string(base25) + "\r\nbWeighOnSight = 1";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, onSight.c_str());
			Frames(45);
			Check("bWeighOnSight: every man is weighed, also those nobody has hit", Weighed(g_squadState[0]) == 1 &&
				Weighed(g_squadState[1]) == 1 && Weighed(g_squadState[2]) == 1);
			Check("NVCombat.log: one line for each gate the plugin opened (two), none where the engine's gate was open",
				weighLines() == 2 && Count(ReadAll(logPath), "the gate is opened for FF000A01 at frame") == 1 &&
				Count(ReadAll(logPath), "(on sight; nobody has hit him in this fight)") == 2);
			At<char*>(g_squadCtl[0], kControllerState) = g_squadState2b;
			Check("bWeighOnSight: a state that its man's controller does not hold is left to the engine", Weighed(g_squadState[0]) == 0);
			At<char*>(g_squadCtl[0], kControllerState) = g_squadState[0];
			// men who fled
			std::string fled = std::string(base25) + "\r\nbFledRemember = 1\r\nfFledMemory = 2";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, fled.c_str());
			Frames(45);
			Check("bFledRemember: nobody seen fleeing yet: the engine's gate", Weighed(g_squadState[0]) == 0 &&
				Weighed(g_squadState[2]) == 0 && Weighed(g_squadState[1]) == 1);
			At<char*>(g_squadCtl[2], kControllerPlan) = g_planFlee;
			Sleep(80);
			g_siteGroupUpdate(g_group, nullptr);                         // member 2 is seen with the Flee goal
			int lines = weighLines();
			Check("bFledRemember: the man seen fleeing is weighed, the others are left to the engine",
				Weighed(g_squadState[2]) == 1 && Weighed(g_squadState[0]) == 0 && Weighed(g_squadState[1]) == 1);
			Check("NVCombat.log: the line names the man and when he was last seen fleeing", weighLines() == lines + 1 &&
				Count(ReadAll(logPath), "the gate is opened for FF000A03 at frame") == 2 &&
				Count(ReadAll(logPath), "(last seen fleeing ") == 1);
			// his fight ends; a later fight, a new state, and he does not flee in it
			At<char*>(g_squadCtl[2], kControllerPlan) = nullptr;
			At<char*>(g_squadCtl[2], kControllerState) = g_squadState2b;
			int due = dueLines();
			g_siteGroupUpdate(g_group, nullptr);
			Check("bFledRemember: in a later fight his first weigh is made due at once (the timer's length 0)",
				At<float>(g_squadState2b, kStateWeighTimer + 4) == 0.f && dueLines() == due + 1 &&
				Count(ReadAll(logPath), "squad weigh: FF000A03, last seen fleeing ") == 1);
			At<float>(g_squadState2b, kStateWeighTimer + 4) = 7.5f;   // the engine's weigh renews the timer
			Sleep(80);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bFledRemember: the same later fight again: made due only once",
				At<float>(g_squadState2b, kStateWeighTimer + 4) == 7.5f && dueLines() == due + 1);
			Check("bFledRemember: weighed in the later fight; his old state, which his controller no longer holds, is not",
				Weighed(g_squadState2b) == 1 && Weighed(g_squadState[2]) == 0);
			Check("bFledRemember: the others' timers are left alone", At<float>(g_squadState[0], kStateWeighTimer + 4) == 5.f &&
				At<float>(g_squadState[1], kStateWeighTimer + 4) == 5.f);
			{
				// the squad log's two columns in the last batch: member 2 seen fleeing under a second ago
				std::vector<std::string> lines2 = Split(ReadAll(squadPath), '\n');
				for (std::string& line : lines2)
					if (!line.empty() && line.back() == '\r') line.pop_back();
				std::vector<std::vector<std::string>> rows;
				for (size_t i = 1; i < lines2.size(); i++) {
					std::vector<std::string> c = Split(lines2[i], ',');
					if (c.size() == 73) rows.push_back(c);   // 43 since version 26, 54 since version 30, 56 since 33, 64 since 42, 66 since 43, 70 since 44, 73 since 45
				}
				bool ok = rows.size() >= 3;
				if (ok) {
					const std::vector<std::string>& r0 = rows[rows.size() - 3];
					const std::vector<std::string>& r2 = rows[rows.size() - 1];
					double age = atof(r2[39].c_str());
					ok = r0[8] == "FF000A01" && r0[39] == "-1.00" && r0[38] == "-1.00" && r2[8] == "FF000A03" && age >= 0.0 &&
						age < 2.0 && r2[38] == "-1.00";
				}
				Check("squad log 25: member 2's `fled` under 2 s, member 0's -1; hurt -1 in member 2's new fight", ok);
			}
			Frames(126);         // 2.1 s as frames: a Sleep would leave the frames' fixed schedule behind (WaitFrame)
			Check("bFledRemember: fFledMemory (2 s) after he was last seen fleeing, the engine's gate again",
				Weighed(g_squadState2b) == 0);
			// the clock line, written while bLog is on
			{
				std::string log = ReadAll(logPath);
				Check("NVCombat.log: clock lines with the log's time, unix milliseconds and the local time",
					Count(log, "clock: t ") >= 1 && Count(log, " = unix ms ") == Count(log, "clock: t ") &&
					Count(log, " local (read within ") == Count(log, "clock: t "));
				Check("NVCombat.log: version 25 at load: the gate's code as read, the call installed, the settings line",
					Count(log, "NVCombat 51,") == 1 && Count(log, "squad weigh: the ratio gate's call installed") == 1 &&
					Count(log, "settings: weigh on sight 1, men who fled stay weighed 0") >= 1 &&
					Count(log, "settings: weigh on sight 0, men who fled stay weighed 1 (for 2.0 s") >= 1);
			}
			// a load clears the memory
			Message(6);          // kMessage_PreLoadGame
			Message(8);          // kMessage_PostLoadGame
			Frames(2);
			Check("NVCombat.log: a load clears the memory of men who fled", Count(ReadAll(logPath),
				"squad weigh: the memory of men who fled is cleared (1 entries)") == 1);
			// version 36: with [Probe] bLoadWatch 0 (built in) a load arms nothing (the host test checks the handler)
			Check("version 36: a load with bLoadWatch 0 writes the probe's settings line and no arming line",
				Count(ReadAll(logPath), "probe: arming") == 0 && Count(ReadAll(logPath), "settings: probe load watch 0") >= 1);
			std::string fled300 = std::string(base25) + "\r\nbFledRemember = 1\r\nfFledMemory = 300";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, fled300.c_str());
			Frames(45);
			Check("bFledRemember after the load: not remembered, though fFledMemory is 300 s now", Weighed(g_squadState2b) == 0);
			At<char*>(g_squadCtl[2], kControllerState) = g_squadState[2];
			At<float>(g_squadState2b, kStateWeighTimer + 4) = 5.f;
			Check("the gate wrote no squad fault", Count(ReadAll(logPath), "SQUAD FAULT ") == 0);
		}
		// (c7) version 26: the flight place, the home, fHelpless and the rally (docs/feature-plan.md, F3, "After step
		// 7b", item 4, and "Version 26, built"). Member 0 stands at (1500, 0, 0), his target at the origin, his start
		// at (3000, 1000, 0): 1803 units from him and 3162 from the target, so his home is usable.
		{
			char* st0 = g_squadState[0];
			char* man0 = g_squadActor[0];
			char* man1 = g_squadActor[1];
			float pos0[3], pos1[3];
			memcpy(pos0, &At<float>(man0, kRefPos), sizeof(pos0));
			memcpy(pos1, &At<float>(man1, kRefPos), sizeof(pos1));
			auto put = [](char* ref, float x, float y, float z) {
				float* p = &At<float>(ref, kRefPos);
				p[0] = x; p[1] = y; p[2] = z;
			};
			auto lines = [&](const char* what) { return Count(ReadAll(logPath), what); };
			At<UInt32>(g_target26, kFormRefId) = 0x00F00010;
			At<char*>(g_target26, kRefParentCell) = g_cellExt;
			At<UInt32>(g_ally26, 0) = kVtblCharacter;
			At<UInt32>(g_ally26, kFormRefId) = 0x00F00011;
			At<char*>(g_ally26, kRefParentCell) = g_cellExt2;       // another exterior cell of the same worldspace
			put(g_ally26, 5000.f, 0.f, 0.f);
			for (int i = 0; i < 3; i++) {
				At<char*>(g_squadActor[i], kRefParentCell) = g_cellExt;
				At<char*>(g_squadCtl[i], kControllerTarget) = g_target26;
			}
			put(man0, 1500.f, 0.f, 0.f);
			At<float>(man0, kActorStartPos) = 3000.f;
			At<float>(man0, kActorStartPos + 4) = 1000.f;
			At<char*>(man0, kActorStartSpace) = g_world26;
			At<float>(st0, kStateRatio) = 0.2f;                     // under half of his threshold 0.5
			char place[kPlaceSize];
			const char* base26 = "bEnable = 1\r\nbFlank = 1\r\nbLog = 1\r\nfLogInterval = 0.05";
			Check("NVCombat.log: version 26 at load: both calls of the flight place patched, the start reader as read",
				lines("squad flight: the flight place in FindCombatLocation installed, in the direct flee installed") == 1 &&
				lines("site 0x0099B1C9 (the flight place in FindCombatLocation): owned by the game (0x0099EBE0); patched") == 1 &&
				lines("site 0x0097E90D (the flight place in the direct flee): owned by the game (0x0099EBE0); patched") == 1 &&
				lines("squad flight: the actor's start reader is as read") == 1);
			Check("the flight place's two calls are the plugin's", SiteTarget(kSiteFleePlaceFind) != kFleePlace &&
				SiteTarget(kSiteFleePlaceDirect) != kFleePlace);

			// the log alone: the engine's answer is read and left as it is
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, base26);
			Frames(45);
			g_fleeBranchStub = 0;
			NewPlace(place);
			int calls = g_fleeCalls;
			bool answer = FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("bLog: the engine's function runs once with the call's arguments; its answer and place are left (nothing)",
				answer && g_fleeCalls == calls + 1 && g_fleePathSeen == g_path26 && g_fleeTypeSeen == 12 &&
				At<UInt32>(place, kPlaceFlags) == kPlaceFlagEmpty && At<float>(place, 0) == 0.f);
			Check("NVCombat.log: the line names the man, the call, the engine's answer, his home and the place he gets",
				lines("squad flight: FF000A01 (type 12, FindCombatLocation) at frame ") == 1 &&
				lines("the engine's answer nothing; his home at (3000, 1000, 0) in 00F0000A, 1803 from him, 3162 from his "
					"target: usable; ratio 0.2 against 0.5; the place he gets: the engine's") == 1);
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("NVCombat.log: the same answer again within 2 s writes no line", lines("squad flight: FF000A01 (") == 1);

			// bFleeHome: his home where the engine found nothing, and only there
			std::string home = std::string(base26) + "\r\nbFleeHome = 1";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, home.c_str());
			Frames(45);
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("bFleeHome: where the engine found nothing, his start: its point and space, the place otherwise as it came",
				At<float>(place, 0) == 3000.f && At<float>(place, 4) == 1000.f && At<float>(place, 8) == 0.f &&
				At<char*>(place, kPlaceSpace) == g_world26 && At<UInt32>(place, kPlaceFlags) == 0 &&
				!At<char*>(place, kPlaceRef) && At<int>(place, 0x14) == -1);
			Check("NVCombat.log: the place he gets is his home (bFleeHome), after one answer without a line",
				lines("the place he gets: his home (bFleeHome); answers like the last one without a line before this one: 1") == 1);
			g_fleeBranchStub = 1;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("bFleeHome: an ally the engine found stays his place", At<char*>(place, kPlaceRef) == g_ally26 &&
				At<float>(place, 0) == 5000.f && At<float>(place, kPlaceRadius) == 128.f);
			Check("NVCombat.log: the ally's line names him and his place", lines("the engine's answer ally 00F00011 at (5000, 0, "
				"0) in 00F0000A, 3500 from him, 5000 from his target; his home ") == 1);

			// fHelpless: his home first, before an ally, for a man under half his threshold
			std::string helpless = std::string(base26) + "\r\nfHelpless = 0.5";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, helpless.c_str());
			Frames(45);
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("fHelpless 0.5, ratio 0.2 under 0.25: his home before the ally, the place as it came with his start",
				At<float>(place, 0) == 3000.f && At<char*>(place, kPlaceSpace) == g_world26 && !At<char*>(place, kPlaceRef) &&
				At<float>(place, kPlaceRadius) == 0.f);
			Check("NVCombat.log: helpless, his home (fHelpless)",
				lines("ratio 0.2 against 0.5 (helpless); the place he gets: his home (fHelpless)") == 1);
			At<float>(st0, kStateRatio) = 0.3f;
			g_fleeBranchStub = 3;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("fHelpless 0.5, ratio 0.3 not under 0.25: the engine's cover", At<float>(place, 0) == 1700.f &&
				At<float>(place, 4) == 300.f && !At<char*>(place, kPlaceSpace));
			Check("NVCombat.log: cover without a space yet is read in his space", lines("the engine's answer cover at (1700, 300, "
				"0) in 00F0000A (his space, given after the call), 361 from him, 1726 from his target") == 1);
			At<float>(st0, kStateRatio) = 0.2f;
			At<char*>(man0, kActorStartSpace) = g_cellIn;
			g_fleeBranchStub = 1;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("fHelpless: a start in another space is no home: the engine's ally", At<char*>(place, kPlaceRef) == g_ally26);
			Check("NVCombat.log: the refusal is named", lines("his home at (3000, 1000, 0) in 00F0000E, another space than his: "
				"another cell or worldspace; ratio 0.2 against 0.5 (helpless); the place he gets: the engine's") == 1);
			At<char*>(man0, kActorStartSpace) = nullptr;
			g_fleeBranchStub = 0;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
			Check("fHelpless: no start, no home: nothing stays", At<UInt32>(place, kPlaceFlags) == kPlaceFlagEmpty &&
				lines("the engine's answer nothing; his home none (no start); ratio 0.2") == 1);
			At<char*>(man0, kActorStartSpace) = g_world26;

			// the direct flee: no path object; the engine's door, as he is not helpless
			At<float>(st0, kStateRatio) = 0.41f;
			g_fleeBranchStub = 2;
			NewPlace(place);
			calls = g_fleeCalls;
			FleeAt(kSiteFleePlaceDirect, st0, nullptr, place, 12);
			Check("the direct flee: the engine's function runs without a path object; its door is left",
				g_fleeCalls == calls + 1 && !g_fleePathSeen && At<char*>(place, kPlaceSpace) == g_cellIn &&
				At<float>(place, 0) == 512.f);
			Check("NVCombat.log: the direct flee's line, the door's far side in another space",
				lines("squad flight: FF000A01 (type 12, the direct flee) at frame ") == 1 &&
				lines("the engine's answer door at (512, -256, 0) in 00F0000E, another space than his; his home") == 1);
			// the squad log's three columns: member 0's last answer, the door, and its point; the others none
			Sleep(80);
			g_siteGroupUpdate(g_group, nullptr);
			{
				std::vector<std::string> rowLines = Split(ReadAll(squadPath), '\n');
				for (std::string& line : rowLines)
					if (!line.empty() && line.back() == '\r') line.pop_back();
				std::vector<std::vector<std::string>> rows;
				for (size_t i = 1; i < rowLines.size(); i++) {
					std::vector<std::string> c = Split(rowLines[i], ',');
					if (c.size() == 73) rows.push_back(c);
				}
				bool ok = rows.size() >= 3;
				if (ok) {
					const std::vector<std::string>& r0 = rows[rows.size() - 3];
					const std::vector<std::string>& r1 = rows[rows.size() - 2];
					ok = r0[8] == "FF000A01" && r0[40] == "2" && r0[41] == "512.0" && r0[42] == "-256.0" &&
						r1[8] == "FF000A02" && r1[40] == "-1" && r1[41] == "0.0" && r1[42] == "0.0";
				}
				Check("squad log 26: member 0's fplace 2 (a door) at 512, -256; member 1's -1", ok);
			}

			// bRally: member 0 flees, hit 1 s ago (the engine's gate is open); fRallyQuiet 0, fRallyTime 0.5 s
			std::string rally = std::string(base26) + "\r\nbFleeHome = 1\r\nbRally = 1\r\nfRallyQuiet = 0\r\nfRallyTime = 0.5"
				"\r\niRallyMax = 2";
			WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, rally.c_str());
			Frames(45);
			Check("NVCombat.log: the settings line of version 26", lines("settings: flight home 1 (his start, at least 1000 "
				"units from his target and at most 8000 from him), home first under 0.00 of his threshold (0: off), rally 1 "
				"(within 300 units, 0.0 s without a hit, for 0.5 s, at most 2 within fFledMemory)") == 1);
			At<char*>(g_squadCtl[0], kControllerPlan) = g_planFlee;
			At<float>(st0, kStateHitStamp) = 999.f;
			put(man0, 520.f, -250.f, 0.f);                          // 10 units from the door's far side, in another cell
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: no rally at a place in another space; the engine's gate", lines("squad rally: FF000A01 reached") == 0 &&
				Weighed(st0) == 1);
			g_fleeBranchStub = 0;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);   // nothing: his home (bFleeHome)
			put(man0, 2900.f, 1000.f, 0.f);                         // 100 units from his home
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: at his home, fleeing, quiet long enough: a rally starts and his weigh is made due",
				lines("squad rally: FF000A01 reached his flight place (home, 100 units from it; not hit for 1.0 s) at frame ") == 1 &&
				lines("he stands for 0.5 s, his weigh is made due (rally 1 within 300 s, at most 2)") == 1 &&
				At<float>(st0, kStateWeighTimer + 4) == 0.f);
			Check("bRally: while it holds the gate answers 1000 s: his ratio stays 100 (hit 1 s ago, the engine would weigh him)",
				Weighed(st0) == 0 && lines("squad rally: the gate answers 1000 s for FF000A01 at frame ") == 1);
			At<float>(st0, kStateWeighTimer + 4) = 7.5f;
			At<float>(st0, kStateHitStamp) = 1000.f;                // a hit that damages him
			Check("bRally: a hit ends its hold at once: the engine's gate", Weighed(st0) == 1);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: the group's update ends it and makes his weigh due", lines("squad rally: FF000A01's rally ends at frame ")
				== 1 && lines("a hit damaged him; his weigh is made due") == 1 && At<float>(st0, kStateWeighTimer + 4) == 0.f);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: a second rally (iRallyMax 2)", lines("squad rally: FF000A01 reached his flight place") == 2 &&
				lines("(rally 2 within 300 s, at most 2)") == 1);
			Frames(45);                                             // 0.75 s, over fRallyTime
			Check("bRally: after fRallyTime the engine's gate again", Weighed(st0) == 1);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: the group's update ends it: its time is over", lines("rally ends at frame ") == 2 &&
				lines("its time is over") == 1);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: no third rally within fFledMemory", lines("squad rally: FF000A01 reached his flight place") == 2);
			// an ally's place moves with him: member 1 (hit 50 s ago) flees to the ally, who then moves
			At<char*>(g_squadCtl[1], kControllerPlan) = g_planFlee;
			g_fleeBranchStub = 1;
			NewPlace(place);
			FleeAt(kSiteFleePlaceFind, g_squadState[1], g_path26, place, 12);
			put(g_ally26, 1000.f, 0.f, 0.f);
			put(man1, 1050.f, 0.f, 0.f);
			g_siteGroupUpdate(g_group, nullptr);
			Check("bRally: member 1 rallies 50 units from where his ally is now, not where he was found",
				lines("squad rally: FF000A02 reached his flight place (ally, followed, 50 units from it; not hit for 50.0 s)") == 1);

			// the clock line names the player's cell; a load clears the flights
			Check("NVCombat.log: every clock line names the player's cell", lines("clock: t ") >= 1 &&
				lines("; the player's cell 00F0000C exterior, worldspace 00F0000A") == lines("clock: t "));
			Message(6);          // kMessage_PreLoadGame
			Message(8);          // kMessage_PostLoadGame
			Frames(2);
			Check("NVCombat.log: a load clears the flight places and rallies",
				lines("squad flight: the flight places and rallies are cleared (2 entries)") == 1);
			Check("version 26 wrote no squad fault", lines("SQUAD FAULT ") == 0);

			// (c8) version 27 (docs/feature-plan.md, F3, "After step 8", item 9, and "Version 27, built"): the rally's
			// weigh kept due, and bNoPlaceFight. The flights were cleared by the load above.
			{
				// The state's update as read (0x998DEB to 0x998E21; the renewal returns at once while +0xD8 is 1,
				// 0x9A107D): a timer whose length is 0 is over; the renewal asks the gate unless +0xD8 is 1; the timer
				// starts again with 7.5 s either way. -1: not over; 0 or 1: the gate's answer as Weighed gives it; 2:
				// over, but the renewal did nothing.
				auto stateUpdate = [](char* st) {
					float& len = At<float>(st, kStateWeighTimer + 4);
					if (len != 0.f) return -1;
					int r = At<UInt8>(st, kStateRatioMode) == 1 ? 2 : Weighed(st);
					len = 7.5f;
					return r;
				};
				float& len0 = At<float>(st0, kStateWeighTimer + 4);
				const char* gateLine = "squad rally: the gate answers 1000 s for FF000A01 at frame ";
				int gateBefore = lines(gateLine), hitBefore = lines("a hit damaged him; his weigh is made due");
				std::string v27 = std::string(base26) + "\r\nbFleeHome = 1\r\nbRally = 1\r\nfRallyQuiet = 0\r\nfRallyTime = 25"
					"\r\niRallyMax = 2";
				WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, v27.c_str());
				Frames(45);
				Check("NVCombat.log: the settings line of version 27, its key off",
					lines("settings: a flight with no place fights on 0 (FindCombatLocation, type 12)") >= 1);
				At<char*>(g_squadCtl[0], kControllerPlan) = g_planFlee;
				At<float>(st0, kStateHitStamp) = 999.f;
				At<UInt8>(st0, kStateRatioMode) = 1;                     // he still runs
				len0 = 7.5f;
				g_fleeBranchStub = 0;
				NewPlace(place);
				FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);   // nothing: his home (bFleeHome)
				put(man0, 2900.f, 1000.f, 0.f);                          // 100 units from his home
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: a rally that starts while he runs (fst 1) leaves the weigh's timer; its line says so",
					lines("he stands for 25.0 s, his weigh waits until he stops running (fst 1) (rally 1 within 300 s, at most 2)")
					== 1 && len0 == 7.5f);
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: while fst is 1 the group's update writes nothing", len0 == 7.5f &&
					lines("squad rally: FF000A01 stopped running") == 0);
				Check("the state's update (the model): the timer not over, no weigh", stateUpdate(st0) == -1);
				len0 = 0.f;                                               // what version 26 wrote at the start
				Check("the model: a length of 0 while fst is 1 is spent on a renewal that does nothing; 7.5 s again",
					stateUpdate(st0) == 2 && len0 == 7.5f && lines(gateLine) == gateBefore);
				At<UInt8>(st0, kStateRatioMode) = 2;                     // he stopped at his place
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: fst 2: the group's update makes his weigh due, with one line",
					len0 == 0.f && lines("squad rally: FF000A01 stopped running (fst 2) at frame ") == 1 &&
					lines("s into his rally: his weigh is made due") == 1);
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: a second update before the state's: due again, no second line", len0 == 0.f &&
					lines("squad rally: FF000A01 stopped running") == 1);
				Check("v27 bRally: the state's next update weighs him: the gate answers 1000 s, his ratio stays 100",
					stateUpdate(st0) == 0 && lines(gateLine) == gateBefore + 1 && len0 == 7.5f);
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: after the gate's answer the group's update writes nothing", len0 == 7.5f &&
					stateUpdate(st0) == -1);
				At<float>(st0, kStateHitStamp) = 1000.f;                // a hit that damages him
				g_siteGroupUpdate(g_group, nullptr);
				Check("v27 bRally: a hit ends the rally as before and makes his weigh due",
					lines("a hit damaged him; his weigh is made due") == hitBefore + 1 && len0 == 0.f);
				Check("v27 bRally: then the engine's gate (hit 0 s ago): he is weighed", stateUpdate(st0) == 1);

				// bNoPlaceFight: his home is usable at (3000, 1000, 0) from where he stood in (c7)
				put(man0, 1500.f, 0.f, 0.f);
				At<float>(st0, kStateHitStamp) = -FLT_MAX;
				At<UInt8>(st0, kStateRatioMode) = 0;
				std::string np = std::string(base26) + "\r\nbNoPlaceFight = 1";
				WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, np.c_str());
				Frames(45);
				Check("NVCombat.log: the settings line of version 27, its key on",
					lines("settings: a flight with no place fights on 1 (FindCombatLocation, type 12)") == 1);
				g_fleeBranchStub = 0;
				NewPlace(place);
				int calls27 = g_fleeCalls;
				bool ans27 = FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12);
				Check("bNoPlaceFight, bFleeHome 0: nothing in FindCombatLocation, type 12: the engine's function ran once, the "
					"call answers 0, the place as the engine wrote it", !ans27 && g_fleeCalls == calls27 + 1 &&
					At<UInt32>(place, kPlaceFlags) == kPlaceFlagEmpty && At<float>(place, 0) == 0.f);
				Check("NVCombat.log: the place he gets: none, he fights on",
					lines("the engine's answer nothing; his home at (3000, 1000, 0) in 00F0000A, 1803 from him, 3162 from his "
						"target: usable; ratio ") >= 1 &&
					lines("the place he gets: none, FindCombatLocation is told it failed: he fights on (bNoPlaceFight)") == 1);
				// the squad log's fplace: 8 for member 0
				Sleep(80);
				g_siteGroupUpdate(g_group, nullptr);
				{
					std::vector<std::string> rowLines = Split(ReadAll(squadPath), '\n');
					std::string fplace;
					for (std::string& line : rowLines) {
						if (!line.empty() && line.back() == '\r') line.pop_back();
						std::vector<std::string> c = Split(line, ',');
						if (c.size() == 73 && c[8] == "FF000A01") fplace = c[40];
					}
					Check("squad log 27: member 0's fplace 8 (no place, he fights on)", fplace == "8");
				}
				NewPlace(place);
				Check("bNoPlaceFight: type 10 (HideFromTarget's) is left to the engine: 1, flag 1",
					FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 10) && At<UInt32>(place, kPlaceFlags) == kPlaceFlagEmpty);
				NewPlace(place);
				Check("bNoPlaceFight: never in the direct flee: 1", FleeAt(kSiteFleePlaceDirect, st0, nullptr, place, 12));
				g_fleeBranchStub = 1;
				NewPlace(place);
				Check("bNoPlaceFight: an ally the engine found: 1, the ally's place",
					FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12) && At<char*>(place, kPlaceRef) == g_ally26);
				std::string npHome = np + "\r\nbFleeHome = 1";
				WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, npHome.c_str());
				Frames(45);
				g_fleeBranchStub = 0;
				NewPlace(place);
				Check("bNoPlaceFight with bFleeHome: his usable home first: 1, his start",
					FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12) && At<float>(place, 0) == 3000.f &&
					At<UInt32>(place, kPlaceFlags) == 0);
				At<char*>(man0, kActorStartSpace) = g_cellIn;
				NewPlace(place);
				Check("bNoPlaceFight with bFleeHome: a home in another space is none: 0",
					!FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12));
				At<char*>(man0, kActorStartSpace) = g_world26;
				WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, base26);
				Frames(45);
				NewPlace(place);
				Check("bNoPlaceFight 0: nothing is left as version 26 left it: 1, flag 1",
					FleeAt(kSiteFleePlaceFind, st0, g_path26, place, 12) && At<UInt32>(place, kPlaceFlags) == kPlaceFlagEmpty);
				Check("version 27 wrote no squad fault", lines("SQUAD FAULT ") == 0);
			}
			memcpy(&At<float>(man0, kRefPos), pos0, sizeof(pos0));
			memcpy(&At<float>(man1, kRefPos), pos1, sizeof(pos1));
			At<float>(st0, kStateHitStamp) = -FLT_MAX;
			At<float>(st0, kStateWeighTimer + 4) = 5.f;
			At<float>(g_squadState[1], kStateWeighTimer + 4) = 5.f;
			At<char*>(g_squadCtl[0], kControllerPlan) = g_plan[0];
			At<char*>(g_squadCtl[1], kControllerPlan) = g_plan[1];
			g_fleeBranchStub = 0;
		}
		// (c9) version 30: F10 and [Squad] bScriptFight, in a function of its own (above RunStubTest)
		TestF10Stub();
		// (d) all keys off again: the setting goes back to what the exe built
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
		Check("[Squad] off again: the engine's setting is back at 1", setting == 1);
		Check("[Squad] off again: Flank's start test gets the engine's value", g_siteFlankMax(g_groupInfo, nullptr) == kIntMin);
		// (e) faults: a member that cannot be read. Three of them switch this part off and nothing else.
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none,
			"bEnable = 1\r\nbFlank = 1\r\nbFlankFirst = 1\r\nbLog = 1\r\nfLogInterval = 0.05");
		Frames(45);
		Check("[Squad] on again: the engine's setting is 0", setting == 0);
		int plainFaults = Count(ReadAll(logPath), "] FAULT ");
		At<char*>(g_squadMembers, 1 * kMemberSize + kMemberActor) = reinterpret_cast<char*>(0x10);
		Check("a member that cannot be read: the start test falls back to the engine's value",
			g_siteFlankMax(g_groupInfo, nullptr) == kIntMin);
		updates = g_groupUpdates;
		Sleep(80);
		g_siteGroupUpdate(g_group, nullptr);
		Sleep(80);
		g_siteGroupUpdate(g_group, nullptr);
		At<char*>(g_squadMembers, 1 * kMemberSize + kMemberActor) = g_squadActor[1];
		Check("after three faults the strategy update still reaches the engine's function", g_groupUpdates == updates + 2);
		Check("the third fault puts the engine's setting back at once, before the camera frame's next check (version 23)",
			setting == 1);
		Check("after three faults Flank's start test gets the engine's value although the member can be read again",
			g_siteFlankMax(g_groupInfo, nullptr) == kIntMin);
		At<char*>(g_group, kGroupStrategy) = g_strategy;
		Check("after three faults Advance's start test is the engine's although bFlankFirst is 1 and a flank runs",
			AskStart(kStrategyTypeAdvance));
		At<char*>(g_group, kGroupStrategy) = nullptr;
		{
			// version 23: the guard and the go-on test pass through as well
			At<char*>(g_squadActor[0], kStubActorController) = nullptr;
			updates = g_groupUpdates;
			g_siteGroupUpdate(g_group, nullptr);
			At<char*>(g_squadActor[0], kStubActorController) = g_squadCtl[0];
			g_goesOnEngine = false;
			bool no = AskGoesOn();
			g_goesOnEngine = true;
			Check("after three faults the guard and Advance's go-on test pass through", g_groupUpdates == updates + 1 && !no &&
				AskGoesOn());
		}
		Frames(45);
		Check("after three faults the engine's setting is back at 1 although [Squad] bEnable is 1", setting == 1);
		{
			std::string log = ReadAll(logPath);
			Check("NVCombat.log: three squad faults, [Squad] off, and no fault of the plugin's other parts",
				Count(log, "SQUAD FAULT ") == 3 && Count(log, "[Squad] is OFF after three faults") == 1 &&
				Count(log, "] FAULT ") == plainFaults);
		}
		size_t rowsBefore = Split(ReadAll(squadPath), '\n').size();
		Sleep(80);
		g_siteGroupUpdate(g_group, nullptr);
		Check("after three faults no more rows are written", Split(ReadAll(squadPath), '\n').size() == rowsBefore);
		int fovCalls = g_fovCalls;
		Frames(3);
		Check("after three squad faults the camera's calls still run", g_fovCalls > fovCalls);
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
	}

	if (!g_partCore) {
		printf("\n%s\n", g_failed ? "STUB TEST FAILED" : "STUB TEST PASSED");
		return g_failed ? 1 : 0;
	}

	// ---- version 28: NPC sight (docs/feature-plan.md, F8). The call 0x8A152D with the formula's model behind it, a fake
	// frame of 0x8A0D10, and the radius of NPC targets as the detection update reads it. Last, because the faults at its
	// end switch the part off for good.
	{
		const std::string sightPath = g_dir + "NVCombat_sight.csv", logPath = g_dir + "NVCombat.log";
		const char* none = nullptr;
		char* frame = g_sightStack + 0x100;
		const UInt32 frameAt = reinterpret_cast<UInt32>(frame), from = 0x008A0A3B;
		auto setPair = [&](char* looker, char* target) {
			*reinterpret_cast<char**>(frame - kSightFrameLookerBelow) = looker;
			At<char*>(frame, kSightFrameTarget) = target;
			At<UInt32>(frame, kSightFrameReturn) = from;
		};
		float terms[3] = {};
		auto pair = [&](float dist, int light) {
			sight::Args a = model::SightPair(dist, light);
			a.soundOut = &terms[0];
			a.sightOut = &terms[1];
			a.perceptionOut = &terms[2];
			return a;
		};
		auto sameBut = [](const sight::Args& got, const sight::Args& sent, float distance) {
			sight::Args want = sent;
			want.distance = distance;
			return memcmp(&got, &want, sizeof(want)) == 0;
		};
		auto modelOf = [](sight::Args a, float distance) {
			float t[3];
			a.distance = distance;
			a.soundOut = &t[0];
			a.sightOut = &t[1];
			a.perceptionOut = &t[2];
			return model::SightV(a, g_sightGs);
		};
		setPair(g_npc2, g_player);
		// (a) no [Sight] section: the call goes straight to the formula, which finds the stack and EBP as the game leaves them
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
		{
			sight::Args a = pair(4000.f, 100);
			int calls = g_sightFormulaCalls;
			int v = CallSightSite(&a, frame);
			Check("sight off: the formula is called once, with the game's arguments, EBP and return address",
				g_sightFormulaCalls == calls + 1 && sameBut(g_sightGot, a, 4000.f) && g_sightEbpSeen == frameAt &&
				g_sightRetSeen == kSiteSightFormula + 5);
			Check("sight off: the caller gets the formula's value (-15 at 4000 units, light 100)", v == modelOf(a, 4000.f) && v == -15);
			Check("sight off: the radius of NPC targets is the game's 3066", RadiusRead() == 3066.f);
			Check("sight off: no sight log", GetFileAttributesA(sightPath.c_str()) == INVALID_FILE_ATTRIBUTES);
		}
		// (b) bOn: the distance divided by k for a seen target outdoors; the radius times the larger k
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none,
			"bOn = 1\r\nfDayMult = 4\r\nfNightMult = 2\r\niLightDay = 60\r\niLightNight = 20");
		Frames(45);
		{
			sight::Args a = pair(4000.f, 100);
			int v = CallSightSite(&a, frame);
			Check("bOn, light 100 (k 4): the formula gets 1000 units and nothing else changed; EBP is the caller's frame",
				sameBut(g_sightGot, a, 1000.f) && g_sightEbpSeen == frameAt);
			Check("bOn, light 100: the caller gets the formula's value at 1000 units: 80, seen", v == modelOf(a, 1000.f) && v == 80);
			a = pair(3000.f, 40);
			v = CallSightSite(&a, frame);
			Check("bOn, light 40 (k 3): 1000 units", sameBut(g_sightGot, a, 1000.f) && v == modelOf(a, 1000.f));
			a = pair(3000.f, 5);
			v = CallSightSite(&a, frame);
			Check("bOn, light 5 (k 2): 1500 units", sameBut(g_sightGot, a, 1500.f) && v == modelOf(a, 1500.f));
			a = pair(3000.f, 100);
			a.seen = 0;
			CallSightSite(&a, frame);
			Check("bOn, not seen: the game's distance", sameBut(g_sightGot, a, 3000.f));
			a = pair(3000.f, 100);
			a.invisible = 1;
			CallSightSite(&a, frame);
			Check("bOn, under a Stealth Boy: the game's distance", sameBut(g_sightGot, a, 3000.f));
			a = pair(3000.f, 100);
			a.outdoors = 0;
			CallSightSite(&a, frame);
			Check("bOn, the looker indoors: the game's distance", sameBut(g_sightGot, a, 3000.f));
			a = pair(3000.f, 100);
			a.sneaking = 1;
			CallSightSite(&a, frame);
			Check("bOn, a sneaking target: 750 units", sameBut(g_sightGot, a, 750.f));
			Check("bOn: the radius of NPC targets is 3066 x 4", RadiusRead() == 12264.f);
			Check("bOn: fSneakMaxDistance itself is not written", Setting(kGS_SneakMaxDistance) == 3066.f);
			Setting(kGS_SneakMaxDistance) = 4000.f;     // another mod sets the game's value
			Frames(1);
			Check("bOn: the radius follows the game's setting within a frame (4000 x 4)", RadiusRead() == 16000.f);
			Setting(kGS_SneakMaxDistance) = 3066.f;
			Frames(1);
			// version 29: the player's own look at an NPC keeps the game's distance; an NPC's look at an NPC is scaled
			setPair(g_player, g_npc2);
			a = pair(4000.f, 100);
			v = CallSightSite(&a, frame);
			Check("v29, bPlayerLooks 0: the player's look keeps the game's distance and value",
				sameBut(g_sightGot, a, 4000.f) && v == modelOf(a, 4000.f));
			setPair(g_npc2, g_npc2);
			a = pair(4000.f, 100);
			CallSightSite(&a, frame);
			Check("v29: an NPC's look at an NPC: 1000 units", sameBut(g_sightGot, a, 1000.f));
			setPair(g_npc2, g_player);
		}
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none,
			"bOn = 1\r\nfDayMult = 4\r\nfNightMult = 2\r\niLightDay = 60\r\niLightNight = 20\r\nbPlayerLooks = 1");
		Frames(45);
		{
			setPair(g_player, g_npc2);
			sight::Args a = pair(4000.f, 100);
			int v = CallSightSite(&a, frame);
			Check("v29, bPlayerLooks 1: the player's look is scaled too (1000 units)",
				sameBut(g_sightGot, a, 1000.f) && v == modelOf(a, 1000.f));
			setPair(g_npc2, g_player);
			Check("v29: the settings line names the player's own look",
				Count(ReadAll(logPath), "the player's own look too)") >= 1);
		}
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none,
			"bOn = 1\r\nfDayMult = 4\r\nfNightMult = 2\r\niLightDay = 60\r\niLightNight = 20\r\nfMaxRange = 8000\r\n"
			"bSneaking = 0");
		Frames(45);
		{
			sight::Args a = pair(4000.f, 100);
			CallSightSite(&a, frame);
			Check("fMaxRange 8000: 4000 units scaled", sameBut(g_sightGot, a, 1000.f));
			a = pair(9000.f, 100);
			CallSightSite(&a, frame);
			Check("fMaxRange 8000: 9000 units not", sameBut(g_sightGot, a, 9000.f));
			a = pair(3000.f, 100);
			a.sneaking = 1;
			CallSightSite(&a, frame);
			Check("bSneaking 0: a sneaking target keeps the game's distance", sameBut(g_sightGot, a, 3000.f));
			Check("fMaxRange 8000: the radius of NPC targets is 8000", RadiusRead() == 8000.f);
		}
		// (c) the measurement's keys: bOn 0, bLog 1. The formula gets the game's call; every row with the player, one in
		// three between NPCs.
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, "bOn = 0\r\nbLog = 1\r\niLogEvery = 3");
		Frames(45);
		{
			Check("bLog: the sight log is there", GetFileAttributesA(sightPath.c_str()) != INVALID_FILE_ATTRIBUTES);
			Check("bLog with bOn 0: the radius of NPC targets is the game's", RadiusRead() == 3066.f);
			sight::Args a = pair(2500.f, 80);
			int v = CallSightSite(&a, frame);                         // an NPC looks at the player
			Check("bLog with bOn 0: the formula gets the game's distance and the caller its value",
				sameBut(g_sightGot, a, 2500.f) && g_sightEbpSeen == frameAt && v == modelOf(a, 2500.f));
			setPair(g_player, g_npc2);
			a = pair(1200.f, 30);
			a.sneaking = 1;
			a.moving = 1;
			int v2 = CallSightSite(&a, frame);                        // the player looks at an NPC
			setPair(g_npc2, g_npc2);
			for (int i = 0; i < 7; i++) {                             // between NPCs: rows for the 1st, 4th and 7th
				sight::Args b = pair(500.f + 100.f * float(i), 60);
				CallSightSite(&b, frame);
			}
			setPair(g_npc2, g_player);
			Frames(50);
			std::vector<std::string> rows = Split(ReadAll(sightPath), '\n');
			for (std::string& r : rows)                           // the file is written in text mode: CR LF
				if (!r.empty() && r.back() == '\r') r.pop_back();
			std::vector<std::string> head = rows.empty() ? std::vector<std::string>() : Split(rows[0], ',');
			Check("sight log: 26 columns in the header", head.size() == 26 && head[6] == "dist" && head[25] == "v");
			int playerRows = 0, npcRows = 0, wrong = 0;
			std::string first, second;
			for (size_t i = 1; i < rows.size(); i++) {
				if (rows[i].empty()) continue;
				std::vector<std::string> c = Split(rows[i], ',');
				if (c.size() != 26) { wrong++; continue; }
				if (c[5] == "1" || c[5] == "2") {
					playerRows++;
					(first.empty() ? first : second) = rows[i];
				}
				else if (c[5] == "0") npcRows++;
				else wrong++;
			}
			Check("sight log: two rows with the player, three between NPCs, none malformed", playerRows == 2 && npcRows == 3 &&
				wrong == 0);
			char want[256], playerText[16];
			UInt32 playerRef = At<UInt32>(g_player, kFormRefId);
			_snprintf_s(playerText, sizeof(playerText), _TRUNCATE, "%08X", playerRef);
			// from, looker, target, who, dist, k, why, light, seen, los, out, inv, per, sneak, sval, sneaking, moving, running
			_snprintf_s(want, sizeof(want), _TRUNCATE, "%08X,%08X,%s,2,2500.0,1.000,1,80,1,1,1,0,5,50,50,0,0,0", from,
				0x00104C81u, playerText);
			std::vector<std::string> c = Split(first, ',');
			std::string mid;
			for (size_t i = 2; i < 20 && c.size() == 26; i++) mid += (i > 2 ? "," : "") + c[i];
			Check("sight log: the NPC's row names the caller, the looker, the player, the game's distance, k 1 for bOn 0 and "
				"the arguments", mid == want);
			{
				sight::Args m = pair(2500.f, 80);
				float t[3];
				m.soundOut = &t[0];
				m.sightOut = &t[1];
				m.perceptionOut = &t[2];
				model::SightV(m, g_sightGs);
				_snprintf_s(want, sizeof(want), _TRUNCATE, "%.3f,%.3f,%.3f", double(t[0]), double(t[1]), double(t[2]));
			}
			Check("sight log: the row has the formula's three terms and the caller's value", c.size() == 26 &&
				c[22] + "," + c[23] + "," + c[24] == want && atoi(c[25].c_str()) == v);
			c = Split(second, ',');
			Check("sight log: the player's own look: who 1, the player first, sneaking and moving, its value",
				c.size() == 26 && c[5] == "1" && c[3] == playerText && c[17] == "1" && c[18] == "1" &&
				atoi(c[25].c_str()) == v2);
		}
		// (d) faults: a caller's frame that cannot be read. Three of them switch this part off and nothing else.
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none,
			"bOn = 1\r\nfDayMult = 4\r\nfNightMult = 2\r\niLightDay = 60\r\niLightNight = 20\r\nbLog = 1");
		Frames(45);
		{
			int plainFaults = Count(ReadAll(logPath), "] FAULT ");
			char* bad = reinterpret_cast<char*>(0x10);
			for (int i = 0; i < 3; i++) {
				sight::Args a = pair(4000.f, 100);
				int v = CallSightSite(&a, bad);
				Check("a frame that cannot be read (v29): the looker is not known, so with bPlayerLooks 0 the formula gets the "
					"game's distance and the caller its value", sameBut(g_sightGot, a, 4000.f) && v == modelOf(a, 4000.f) &&
					v == -15);
			}
			std::string log = ReadAll(logPath);
			Check("NVCombat.log: three sight faults, [Sight] off, and no fault of the plugin's other parts",
				Count(log, "SIGHT FAULT ") == 3 && Count(log, "[Sight] is OFF after three faults") == 1 &&
				Count(log, "] FAULT ") == plainFaults);
			sight::Args a = pair(4000.f, 100);
			CallSightSite(&a, frame);
			Check("after three faults the call goes straight to the formula with the game's distance",
				sameBut(g_sightGot, a, 4000.f) && g_sightRetSeen == kSiteSightFormula + 5);
			Check("after three faults the radius is the game's at once", RadiusRead() == 3066.f);
			Frames(45);
			Check("after three faults the radius stays the game's although bOn is 1", RadiusRead() == 3066.f);
			int fovCalls = g_fovCalls;
			Frames(3);
			Check("after three sight faults the camera's calls still run", g_fovCalls > fovCalls);
		}
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
	}

	// ---- version 31: [Rumble] (docs/feature-plan.md, F6, "Rumble, read and designed", "Version 31, to build", item 2).
	// The function at 0xA255B0 with its first bytes as read and a stub behind them; the call places as set before the load.
	{
		const std::string logPath = g_dir + "NVCombat.log";
		const char* none = nullptr;
		UInt8* code = reinterpret_cast<UInt8*>(kRumbleFn);
		const UInt32 struck = rumble::kCallSites[7], pain = rumble::kCallSites[11], melee = rumble::kCallSites[8],
			shake = rumble::kCallSites[12], fire = rumble::kCallSites[0], lockpick = rumble::kCallSites[3];
		// (a) one byte of the entry not as read: bOn and bLog ask for the patch, and nothing is written
		code[5] = 0x75;
		// version 32: fDeath set too, for the death with the entry not patched below
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 1\r\nbLog = 1\r\nfDeath = 0.6");
		Frames(45);
		{
			std::string log = ReadAll(logPath);
			Check("rumble, one byte of the entry changed: nothing is written, the log says [Rumble] does nothing",
				code[0] == 0x55 && code[5] == 0x75 && Count(log, "[Rumble] does nothing: the rumble function at 0x00A255B0 does "
				"not start as read") == 1 && Count(log, "[Rumble] installed") == 0);
			RumbleCall c = Rumble(struck, 0.75f, 0.75f, 300);
			Check("rumble, not patched: a call reaches the function as it came", c.arrived && c.allSame && c.ecxOk && c.espOk);
			// version 32: a death with bOn 1 and fDeath 0.6 but the entry not the plugin's: no call
			int ran = g_rumbleRan;
			At<UInt32>(g_player, kActorLifeState) = 1;
			Frame();
			At<UInt32>(g_player, kActorLifeState) = 0;
			Frames(2);
			Check("death, the entry not patched: no call, and the log says why", g_rumbleRan == ran &&
				Count(ReadAll(logPath), "rumble: death (life state 1): not sent, the rumble function's entry is not the plugin's") == 1);
		}
		// (b) the entry as read: patched at the next read of the file; 0x78FC36 is no call yet
		code[5] = 0x74;
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 1\r\nbLog = 1\r\nfStruck = 0.5\r\nfPain = 0\r\nfShake = 3");
		Frames(45);
		{
			UInt32 target = kRumbleFn + 5 + At<int>(kRumbleFn + 1);
			UInt32 lo = reinterpret_cast<UInt32>(g_image), hi = lo + g_imageSize;
			std::string log = ReadAll(logPath);
			Check("rumble patched: a jump out of the game's code and a no-op over the first six bytes, the rest as it was",
				code[0] == 0xE9 && (target < lo || target >= hi) && code[5] == 0x90 &&
				memcmp(code + 6, kRumbleEntryBytes + 6, 3) == 0 && code[9] == 0x8B && code[10] == 0xE5 && code[11] == 0x5D);
			// the places are checked at each try, so (a)'s try wrote the note too
			Check("rumble patched: NVCombat.log has the install line with 12 of the 13 places and the note on 0x78FC36 at each try",
				Count(log, "[Rumble] installed: the entry of 0x00A255B0 jumps to NVCombat; 12 of the 13 call places as read") == 1 &&
				Count(log, "the call place 0x0078FC36 (lock pick) is NOT a call of 0x00A255B0") == 2);
		}
		// (c) to (i): bOn 1 with fStruck 0.5, fPain 0, fShake 3 and the other keys as built in
		{
			RumbleCall c = Rumble(struck, 0.75f, 0.75f, 300);
			Check("rumble, struck, fStruck 0.5: arrives with 0.375 and 0.375, the other five arguments, ECX and ESP as they came",
				c.arrived && c.left == 0.375f && c.right == 0.375f && c.othersSame && c.ecxOk && c.espOk);
			c = Rumble(pain, 0.75f, 0.75f, 500);
			Check("rumble, pain, fPain 0: dropped, the function does not run, ESP where the caller expects it", !c.arrived && c.espOk);
			c = Rumble(melee, 0.5f, 0.5f, 300);
			Check("rumble, melee hit, key 1: passed with its seven arguments", c.arrived && c.allSame && c.ecxOk && c.espOk);
			c = Rumble(shake, 0.5f, 0.25f, 1250);
			Check("rumble, shake, fShake 3: 1.5 cut to 1, and 0.75", c.arrived && c.left == 1.f && c.right == 0.75f &&
				c.othersSame && c.espOk);
			c = Rumble(fire, 0.5f, 1.f, 330);
			Check("rumble, fire, built-in 0: dropped", !c.arrived && c.espOk);
			c = Rumble(kRumbleOtherSite, 0.4f, 0.4f, 200, 1);
			Check("rumble, a place no kind names, fOther 0: dropped", !c.arrived && c.espOk);
			PutRumbleCall(kRumbleLateSite);
			c = Rumble(kRumbleLateSite, 0.5f, 0.f, 250);
			Check("rumble, the lock pick place that was no call at the patch: counted as other, dropped", !c.arrived && c.espOk);
			c = Rumble(lockpick, 0.1f, 0.f, 250);
			Check("rumble, the other lock pick place, key 1: passed", c.arrived && c.allSame && c.espOk);
		}
		// (j) bOn 0, bLog 1: every call passes as it came and is written down, up to 400 lines
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none, "bOn = 0\r\nbLog = 1\r\nfPain = 0");
		Frames(45);
		{
			RumbleCall c = Rumble(pain, 0.75f, 0.75f, 500, 1);
			Check("rumble, bOn 0 and bLog 1: pain with fPain 0 passes with its seven arguments", c.arrived && c.allSame &&
				c.ecxOk && c.espOk);
			int passed = 0;
			for (int i = 0; i < 400; i++) {
				c = Rumble(struck, 0.75f, 0.75f, 300);
				passed += c.arrived && c.allSame && c.espOk ? 1 : 0;
			}
			Check("rumble, bOn 0 and bLog 1: 400 more struck calls, each passed as it came", passed == 400);
		}
		// (k) bOn 0 and bLog 0: the hook passes everything on and writes nothing
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none, "bOn = 0\r\nbLog = 0\r\nfStruck = 0");
		Frames(45);
		{
			int lines = Count(ReadAll(logPath), "rumble: ");
			RumbleCall c = Rumble(struck, 0.75f, 0.75f, 300);
			Check("rumble, bOn and bLog 0: a struck call with fStruck 0 passes as it came, and no line is written", c.arrived &&
				c.allSame && c.ecxOk && c.espOk && Count(ReadAll(logPath), "rumble: ") == lines);
		}
		// the log's lines and the exit line
		Message(2);   // kMessage_ExitToMainMenu: the counts
		{
			std::string log = ReadAll(logPath);
			Check("rumble log: struck scaled",
				Count(log, "rumble: struck from 0x0089CF33, left 0.750, right 0.750, 300 ms, forced 0: scaled to 0.375 0.375") == 1);
			Check("rumble log: pain dropped, then passed and forced",
				Count(log, "rumble: pain from 0x008A7F0B, left 0.750, right 0.750, 500 ms, forced 0: dropped") == 1 &&
				Count(log, "rumble: pain from 0x008A7F0B, left 0.750, right 0.750, 500 ms, forced 1: passed") == 1);
			Check("rumble log: melee hit passed, shake scaled to 1, fire dropped",
				Count(log, "rumble: melee hit from 0x0089CFD3, left 0.500, right 0.500, 300 ms, forced 0: passed") == 1 &&
				Count(log, "rumble: shake from 0x008D1B27, left 0.500, right 0.250, 1250 ms, forced 0: scaled to 1.000 0.750") == 1 &&
				Count(log, "rumble: fire from 0x00524134, left 0.500, right 1.000, 330 ms, forced 0: dropped") == 1);
			Check("rumble log: the place no kind names and the late lock pick place are other, dropped; the lock pick passed",
				Count(log, "rumble: other from 0x00A25705, left 0.400, right 0.400, 200 ms, forced 1: dropped") == 1 &&
				Count(log, "rumble: other from 0x0078FC3B, left 0.500, right 0.000, 250 ms, forced 0: dropped") == 1 &&
				Count(log, "rumble: lock pick from 0x0078F576, left 0.100, right 0.000, 250 ms, forced 0: passed") == 1);
			// lines 1 to 8 are (c) to (i), 9 is the pain of (j), 10 to 400 the first 391 of its struck calls
			Check("rumble log: 400 lines, the cap's line once, then only counts (392 struck lines)",
				Count(log, "rumble: struck from ") == 392 && Count(log, "rumble: 400 lines written") == 1);
			Check("rumble log: the exit line counts every call the hook saw, by kind",
				Count(log, "rumble: 409 calls (by kind: passed, scaled, dropped): struck 400 1 0, pain 1 0 1, block 0 0 0, shake 0 1 0, "
					"melee hit 1 0 0, hit blocked 0 0 0, lock pick 1 0 0, fire 0 0 1, script 0 0 0, other 0 0 2; 9 of them without "
					"a line") == 1);
		}
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
	}

	// ---- version 32: the death rumble (docs/feature-plan.md, F6, "Version 32, to build", item 2). The entry is the
	// plugin's since version 31's part; the input object's pointer was set before the load. The plugin's own call goes past
	// its hook into the game's function, so it reaches StubRumble.
	{
		const std::string logPath = g_dir + "NVCombat.log";
		const char* none = nullptr;
		UInt32& life = At<UInt32>(g_player, kActorLifeState);
		const int faults = Count(ReadAll(logPath), "] FAULT ");
		// one camera frame with the player's life state at `state`: how many calls reached the game's function
		auto step = [&](UInt32 state) {
			memset(g_rumbleGot, 0xCD, sizeof(g_rumbleGot));
			g_rumbleThisSeen = nullptr;
			int ran = g_rumbleRan;
			life = state;
			Frame();
			return g_rumbleRan - ran;
		};
		// several frames in this order (a sum of step() calls has no fixed order in C++)
		auto steps = [&](std::initializer_list<UInt32> states) {
			int calls = 0;
			for (UInt32 state : states) calls += step(state);
			return calls;
		};
		// the last frame's call: its seven arguments are the death rumble's, and ECX was the input object. Read right after
		// the frame of the call: the next step() clears what arrived.
		auto sent = [&](float strength, UInt32 ms) {
			float l, r;
			memcpy(&l, &g_rumbleGot[0], 4);
			memcpy(&r, &g_rumbleGot[1], 4);
			return l == strength && r == strength && g_rumbleGot[2] == ms && g_rumbleGot[3] == 0 && g_rumbleGot[4] == 0 &&
				g_rumbleGot[5] == 0 && g_rumbleGot[6] == 1 && g_rumbleThisSeen == g_rumbleInput;
		};
		const char* deathOn = "bOn = 1\r\nbLog = 1\r\nfDeath = 0.6\r\nfDeathTime = 1.5\r\nfOther = 0";
		life = 0;
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none, deathOn);
		Frames(45);
		Check("death: the entry still the plugin's at the start", At<UInt8>(kRumbleFn) == 0xE9);
		int n = step(1);
		Check("death 0 to 1: one call, 0.6 on both motors for 1500 ms, then 0, 0, 0 and forced, ECX the input object; fOther 0 "
			"does not drop it", n == 1 && sent(0.6f, 1500));
		n = steps({ 1, 1, 2, 2 });
		Check("death: no call while the state stays 1, at 1 to 2, or while it stays 2", n == 0);
		n = step(0);
		Check("death 2 to 0: no call", n == 0);
		n = step(2);
		Check("death 0 to 2: one call with the same arguments", n == 1 && sent(0.6f, 1500));
		n = steps({ 0, 4, 0, 6, 0 });
		Check("death: no call at 0 to 4 or 0 to 6", n == 0);
		// a frame whose player has another vtable, then the state 1: only noted
		At<UInt32>(g_player, 0) = 0;
		n = step(0);
		At<UInt32>(g_player, 0) = kVtblPlayer;
		n += step(1);
		Check("death: no call in the first frame after a frame without a valid player (its vtable not the player's), though "
			"the state went from 0 to 1", n == 0);
		n = steps({ 1, 0 });
		Check("death: no call while it stays 1, nor at 1 to 0", n == 0);
		// a frame without a player at all, then the state 2: only noted
		At<char*>(kPlayerPtr) = nullptr;
		n = step(0);
		At<char*>(kPlayerPtr) = g_player;
		n += step(2);
		Check("death: no call in the first frame after a frame without a player, though the state went from 0 to 2", n == 0);
		n = step(0);
		n += step(1);
		Check("death: after those, 0 to 1 calls again", n == 1 && sent(0.6f, 1500));
		step(0);
		// fDeath 0, bOn 0, a null input object: no call, and the line says why
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 1\r\nbLog = 1\r\nfDeath = 0\r\nfDeathTime = 1.5");
		Frames(45);
		n = step(1);
		step(0);
		Check("death with fDeath 0: no call", n == 0);
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 0\r\nbLog = 1\r\nfDeath = 0.6\r\nfDeathTime = 1.5");
		Frames(45);
		n = step(2);
		step(0);
		Check("death with bOn 0: no call", n == 0);
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none, deathOn);
		Frames(45);
		At<char*>(kInputObjectPtr) = nullptr;
		n = step(1);
		step(0);
		At<char*>(kInputObjectPtr) = g_rumbleInput;
		Check("death with a null input object: no call", n == 0);
		// bOn and bLog 0 with fDeath 1: [Rumble] is off, so nothing at all, not even a count
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 0\r\nbLog = 0\r\nfDeath = 1");
		Frames(45);
		n = step(1);
		step(0);
		Check("death with bOn and bLog 0: no call", n == 0);
		// fDeathTime held to 2 s, fDeath to 1, and no log line with bLog 0
		WriteIni(off, aimOff, "bLog = 1", none, none, none, none, none, none, none, none, none,
			"bOn = 1\r\nbLog = 0\r\nfDeath = 3\r\nfDeathTime = 5");
		Frames(45);
		int lines = Count(ReadAll(logPath), "rumble: death");
		n = step(1);
		const bool right = n == 1 && sent(1.f, 2000);
		step(0);
		Check("death with fDeath 3 and fDeathTime 5: one call, 1 on both motors for 2000 ms; no line with bLog 0", right &&
			Count(ReadAll(logPath), "rumble: death") == lines);
		Message(2);   // kMessage_ExitToMainMenu: the counts again, now with the deaths
		{
			std::string log = ReadAll(logPath);
			Check("death log: three deaths sent at 0.6 for 1500 ms",
				Count(log, "rumble: death, left 0.600, right 0.600, 1500 ms: sent") == 3);
			Check("death log: one line each for the entry not the plugin's, fDeath 0, bOn 0 and the null input object",
				Count(log, "rumble: death (life state 1): not sent, the rumble function's entry is not the plugin's") == 1 &&
				Count(log, "rumble: death (life state 1): not sent, fDeath is 0") == 1 &&
				Count(log, "rumble: death (life state 2): not sent, bOn is 0") == 1 &&
				Count(log, "rumble: death (life state 1): not sent, no input object (the pointer at 0x011F35CC is null)") == 1);
			Check("death log: no other death line", Count(log, "rumble: death") == 7);
			// version 31's 409 calls, and the deaths: 3 sent with a line and 1 without; 4 not sent (bOn and bLog 0 counts none)
			Check("death log: the exit line counts the deaths, four sent and four not sent",
				Count(log, "rumble: 409 calls (by kind: passed, scaled, dropped): struck 400 1 0, pain 1 0 1, block 0 0 0, shake 0 1 "
					"0, melee hit 1 0 0, hit blocked 0 0 0, lock pick 1 0 0, fire 0 0 1, script 0 0 0, other 0 0 2; 9 of them without "
					"a line (bLog's cap 400); death: 4 sent, 4 not sent") == 1);
			Check("death: no fault in this part", Count(log, "] FAULT ") == faults);
		}
		WriteIni(off, aimOff, "bLog = 1");
		Frames(45);
	}

	printf("\n%s\n", g_failed ? "STUB TEST FAILED" : "STUB TEST PASSED");
	return g_failed ? 1 : 0;
}
