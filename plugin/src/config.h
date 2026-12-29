// NVCombat.ini: settings, their start values from docs/camera-design.md and docs/movement-design.md, and a
// small INI reader.
// No game access here; plugin/test/test_math.cpp tests the reader.
#pragma once

#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "camera_math.h"
#include "f10_math.h"
#include "move_math.h"
#include "rival_math.h"
#include "rumble_math.h"
#include "sight_math.h"

namespace cfg {

// Version 39: [F10] sGiveWayKinds holds up to 16 kind names of NVCombat_F10.txt (each under 32 characters), comma-separated.
const int kGiveWayKindsMax = 16;
const size_t kGiveWayText = 192;

struct Settings {
	// [Camera]: rest camera and third-person FOV (stage 1). Since version 8 the values of the FOV 90 camera
	// (docs/camera-design.md, "Rest camera"; picked by the user in port step S2b). Before: 65, 38, -15, 215.
	bool camEnable = false;
	float restFov = 90.f;            // fixed by the design (the user, 2026-11-26)
	float restSide = 38.f;           // design range 34 to 66
	float restHeight = -15.f;        // design range -23 to -11
	float restDistance = 179.f;      // design range 100 to 215 (160 to 215 until version 16)
	float switchFovTime = 0.2f;
	int swapKey = 45;                // shoulder swap: a DirectInput scan code (45 is X), 0 = no key
	float swapTime = 0.25f;          // seconds for the side to glide to the other shoulder
	// Version 10: the engine's fAutoAimMaxDegrees3rdPerson, written while [Camera] is on. The engine turns a
	// shot toward the crosshair's point by at most this angle; its own 10 leaves a shot beside the crosshair
	// when the target is close and the camera far to the side (docs/camera-design.md, "Where a shot goes").
	float shotMaxDegrees = 60.f;     // design range 10 to 90
	// [Aim]: aim camera (stage 2)
	bool aimEnable = false;
	float inTime = 0.154f;
	float outTime = 0.275f;
	float aimDistance = 45.f;        // design range 25 to 70; 45 by the aim framing sweep of 2026-11-23 (54 before)
	float zoomPistol = 2.135f;       // aim FOV 50.2 from rest 90 (1.36 gave the same from 65)
	float zoomRifle = 2.716f;        // aim FOV 40.4 from rest 90 (1.73 from 65)
	int signal = 0;                  // 0 process flag +0x228, 1 sight node and weapon out, 2 engine FOV drop
	int eyeSource = 1;               // 0 player+0xDD4, 1 player position + first-person eye offset
	// Version 16: the sneak walk at aim (docs/camera-design.md, "Sneak walk at aim"). The camera's height goes
	// up by this much, times the aim weight, while the player sneaks and walks. Start values, open to the take.
	float sneakWalkRaise = 15.f;     // design range 0 to 25; 0 = no raise
	float sneakWalkInTime = 0.25f;   // seconds for the camera to go up when the walk starts
	float sneakWalkOutTime = 0.3f;   // seconds for it to come down when the walk ends
	// Version 17: the side at full aim, for every body (docs/camera-design.md, "Dynamic camera", item 1). The
	// side goes from fRestSide to this with the aim weight, so a rest pose further to the side keeps the aim
	// picture of now. A large body has its own ([PowerArmor] fAimSide).
	float aimSide = 38.f;            // design range 34 to 50
	// Version 18: the height at full aim, for every body (docs/camera-design.md, "Aim height"). The height goes
	// from fRestHeight to this with the aim weight, so a lower rest pose keeps the aim picture; the sneak walk's
	// raise adds on top. Built in as the rest height of now; the design's start value for the take is -10.
	float aimHeight = -15.f;         // design range -15 to 0
	// Version 19: the aim height by weapon class and state (docs/camera-design.md, "Aim height by weapon class
	// and state"). One row per class: the height at full aim standing ([Aim] fHeightPistol, fHeightRifle), the
	// height sneaking (fSneakHeightPistol, fSneakHeightRifle) and what the sneak walk adds to the sneaking
	// height (fSneakWalkRaisePistol, fSneakWalkRaiseRifle). A key that is missing takes the value of version
	// 18's key: a standing height is fHeight, a sneaking height is its class's standing height, a raise is
	// fSneakWalkRaise. So an INI of version 18 gives version 18's pictures.
	cam::AimRow aimPistol = { -15.f, -15.f, 15.f };
	cam::AimRow aimRifle = { -15.f, -15.f, 15.f };
	float sneakHeightTime = 0.25f;   // seconds from the standing height to the sneaking one and back; range 0.1 to 0.6
	// [Dynamic]: the dynamic camera (version 17; docs/camera-design.md, "Dynamic camera"). It acts only with
	// [Camera] on. Start values of the design, open to the take.
	bool dynEnable = false;
	cam::DynCfg dyn;
	// [PowerArmor]: the aim camera of a large body (version 9; docs/camera-design.md, "Power armor"). It acts
	// only with [Camera] and [Aim] on. Start values from the take of 2026-11-27 (candidate B on the user's sheet).
	bool paEnable = true;
	float paMinScale = 1.05f;        // the player's scale from which it applies (Titans of The New West: 1.10 to 1.14)
	float paAimSide = 70.f;          // design range 38 to 90; the side at full aim, in place of fRestSide
	float paAimDistance = 110.f;     // design range 45 to 130; in place of [Aim] fDistance
	// [Move]: step M1 of docs/movement-design.md, the speeds of people. Start values, open to the play test.
	bool moveEnable = false;
	int moveActors = 1;              // 0 the player only, 1 every person (creatures never)
	float walkSpeed = 119.f;         // units per second at SpeedMult 100
	float runSpeed = 266.f;
	int weaponPenalty = 1;           // 0 none, 1 a drawn heavy weapon keeps the engine's penalty, 2 the engine's rules
	// [Weight]: step M2, the player's start and stop. Start values, open to the play test.
	bool weightEnable = false;
	mv::WeightCfg weight;
	float aimMovePistol = 1.f;       // the wanted speed while aiming, as a share of the walk speed
	float aimMoveRifle = 0.69f;      // 82 units/s against 119
	// [Agility]: speed by Agility for people, start and stop by Agility for the player (version 8;
	// docs/movement-design.md, "Agility"). The speeds need [Move], the start and stop need [Weight].
	bool agilityEnable = false;
	mv::AgilityCfg agility;
	// [Turn]: step M3, the turn toward the direction of travel (version 11; docs/movement-design.md, "M3").
	// Start values from the Mafia clips, open to the play test.
	bool turnEnable = false;
	mv::TurnCfg turn;
	int turnStates = 1;              // 1 every third-person state, 0 only with a weapon out and not sneaking
	// Version 17: when a knocked down player gets up, the engine turns the body; with this on the view stays
	// where it was and the body takes the turn (docs/movement-design.md, "M3", "The getting up"). 0 is
	// version 16: the view turns with the body.
	bool turnGetUp = true;
	// Version 20: on the pad the stick's own angle is the wanted direction, and a word the turn writes a
	// direction into moves the character by that direction (docs/movement-design.md, "M3", "The pad"). 0 is
	// version 19: the word's one direction bit, and the engine moves the character along the stick as seen
	// from the body.
	bool turnStick = true;
	// [Debug]
	bool log = false;                // one CSV row per camera frame
	bool probeFov = false;           // stage 0, question 5: pass the rest FOV although [Camera] is off
	int probeWrite = 0;              // stage 0, question 4: a change of this value does one write (see README)
	bool logMove = false;            // the movement columns of the frame log and the speed formula lines
	// probe T of docs/movement-design.md, "M3" (needs bLogMove for its columns):
	//   1 the orbit yaw is fProbeTurnDeg, 2 the seated rotation is fProbeTurnDeg (both written every
	//   camera frame in third person outside the vanity camera), 3 the heading turns at fProbeTurnRate
	//   while a direction key is held, 4 as 3 and the orbit yaw takes the turn back so the view stays,
	//   5 as 4 with the seated rotation in place of the orbit yaw
	int probeTurn = 0;
	float probeTurnDeg = 90.f;
	float probeTurnRate = 90.f;      // degrees per second
	float firstFov = 0.f;            // version 51: the world FOV in first person, from the menu only; 0 leaves the engine's
	int probeSwap = 0;               // a change to another number than 0 while the game runs swaps the shoulder once, as the key does
	// [Squad] (version 21): the engine's own group strategies (engine.h, "the engine's group strategies")
	bool squadEnable = false;        // the engine's setting bDisableCombatGroupStrategies is held at 0
	bool squadFlank = false;         // Flank's start test gets the group's real highest detection level
	bool squadAmbush = false;        // the same for Ambush
	bool squadFlankFirst = false;    // version 22: Advance does not start while Flank runs or could start
	bool squadLog = false;           // NVCombat_squad.csv and the strategy lines in NVCombat.log
	float squadLogInterval = 0.5f;   // seconds between two rows of one group
	// Version 24: the flank notice (docs/feature-plan.md, F3, "After step 5b", item 6). When a group that has the
	// player among its targets starts a flank, the player gets one HUD message if the character notices it.
	bool noticeEnable = false;       // [Squad] bFlankNotice
	int noticePerception = 7;        // any one of the three at or above its value; 11, 101 and 11 mean never
	int noticeSurvival = 50;
	int noticeIntelligence = 8;
	float noticeCooldown = 20.f;     // seconds from one notice to the next at least
	char noticeText[48] = "They are moving to flank you.";   // [Squad] sNoticeText; 47 characters, no ; or #
	// Version 25 (docs/feature-plan.md, F3, "Version 25, the design"): the engine's ratio gate. It weighs a man
	// only within 120 s after a hit damaged him; these keys open it.
	bool squadWeighOnSight = false;  // [Squad] bWeighOnSight: every man, from the start of his fight
	bool squadFledRemember = false;  // [Squad] bFledRemember: a man seen fleeing, also in a later fight
	float squadFledMemory = 300.f;   // [Squad] fFledMemory: seconds after he was last seen fleeing
	// Version 26 (docs/feature-plan.md, F3, "After step 7b", item 4): where a man flees, and whether he takes up
	// the fight from there. With [Squad] bLog the plugin logs every flight place the engine chooses.
	bool squadFleeHome = false;      // [Squad] bFleeHome: home where the engine found no place
	float homeMinFromTarget = 1000.f; // [Squad] fHomeMinFromTarget: units his home must lie from his target at least
	float homeMaxDistance = 8000.f;  // [Squad] fHomeMaxDistance: units his home may lie from him at most
	float squadHelpless = 0.f;       // [Squad] fHelpless: a ratio under this share of his threshold sends him home
	                                 //   first; 0 off (0.5 is meant when on)
	bool squadRally = false;         // [Squad] bRally: a man who reached his flight place fights from there
	float rallyArrive = 300.f;       // [Squad] fRallyArrive: units from the place that count as arrived
	float rallyQuiet = 4.f;          // [Squad] fRallyQuiet: seconds without a damaging hit before a rally starts
	float rallyTime = 25.f;          // [Squad] fRallyTime: seconds a rally lasts at most
	int rallyMax = 2;                // [Squad] iRallyMax: rallies per man within fFledMemory
	// Version 27 (docs/feature-plan.md, F3, "After step 8", item 9b)
	bool squadNoPlaceFight = false;  // [Squad] bNoPlaceFight: a flight with no place gets none, and he fights on
	// [Sight] (version 28; docs/feature-plan.md, F8, "The design"): NPC sight by light (sight_math.h)
	sight::Cfg sight;
	// Version 30 (docs/feature-plan.md, F3, "After F3", item 6)
	bool scriptFight = false;        // [Squad] bScriptFight: a fight a script starts with StartCombat keeps the game's start
	// [F10] (version 30; docs/feature-plan.md, F10, "The design" and "The design, changed"): the flight decision
	struct F10Set {
		bool on = false;             // bOn: the ratio test answers with F10's verdict
		bool log = false;            // bLog: the verdicts' lines and the squad CSV's F10 columns
		float interval = 1.f;        // fInterval: seconds between two verdicts of one man
		float fresh = 3.f;           // fFresh: a verdict older than this is not used (the engine's answer stands)
		float memory = 20.f;         // fMemory: seconds an enemy he no longer detects still counts (remembered)
		int knownLevel = 2;          // iKnownLevel: the detection level from which an enemy counts (2 noticed, 3 seen)
		float meleeReach = 250.f;    // fMeleeReach: units a man with a melee weapon, no weapon or an unread one reaches
		float repositionMax = 1500.f;   // fRepositionMax: a reposition's place is at most this far from him
		float repositionWait = 30.f;    // fRepositionWait: seconds between two repositions of one man
		// version 33 (docs/feature-plan.md, F10, "The fight wishes, designed"); the defaults are version 32
		int knownValue = 0;          // iKnownValue: his controller's target also counts as known at this group's
		                             //   detection value or more; 0 off (1 is the design's start value)
		bool fireHold = false;       // bFireHold: at a fight's start a man takes a position before he fires
		float fireHoldTime = 6.f;    // fFireHoldTime: the hold's seconds, times 0.5 + J
		float fireHoldNear = 700.f;  // fFireHoldNear: units; an enemy this near starts no hold and ends one
		float fireHoldCost = 2.f;    // fFireHoldCost: added to a plain ranged attack's cost during the hold
		// version 39 (docs/feature-plan.md, F11, "Decided", items 2 and 3); 0 and the defaults below are version 38
		bool noGiveWay = false;      // bNoGiveWay: a full-mode man of confidence 1 to 3 never gives way on the odds
		char giveWayKinds[kGiveWayText] = "civilian,brahmin,critter";   // sGiveWayKinds: kinds that still give way
		// version 40 (F11, "The weak man's escape, decided", item 6): fEscapeChance, fEscapeGap, fEscapeTime, iEscapeGroup,
		// fEscapeLosses, fEscapeAway, fEscapeRun, fEscapeTry; version 39's fEscapeHealth, fEscapeNerve and fEscapeMinPlace
		// are no longer read. Version 41 (F11, "After version 40's take, decided", item 5): fEscapeChance 1 and fEscapeGap
		// 300 by default (EscapeCfg)
		f10::EscapeCfg esc;
		f10::Cfg c;                  // the verdict's values (f10_math.h)
	} f10;
	// [Tactics] (version 42; docs/feature-plan.md, F13, "The first build, designed"): the melee hold and the far shot
	// (tactics_math.h). Both read F10's record, so they need [F10] bOn. Version 43: bHoldSight, fHoldSightTime, bHoldThrown.
	// Version 44: the ground and the patterns. Version 45: the shooter's place. Version 48: bHops.
	// Version 50: bHoldSeen, fFlankFar.
	tac::Cfg tactics;
	// [Rumble] (version 31; docs/feature-plan.md, F6, "Rumble, read and designed"): the pad's rumble by kind
	// (rumble_math.h)
	rumble::Cfg rumble;
	// [Rival] (version 34; docs/feature-plan.md, F7, "The design", item 13): rivals (rival_math.h)
	rival::Cfg rival;
	// [Probe] (version 36; docs/feature-plan.md, F7, "The load crash, the watch inside NVCombat"): the load watch
	// (probe.h). Off by default; with bLoadWatch 0 nothing of it runs.
	struct ProbeSet {
		bool loadWatch = false;      // bLoadWatch: arm at each load's start, disarm at its end
		char form[48] = "";          // sForm: a form ID in hex; slot 0 is its object in the form map
		char addr1[48] = "";         // sAddr1, sAddr2: addresses in hex; slots 1 and 2
		char addr2[48] = "";
	} probe;
	// [Fix] (version 37; docs/feature-plan.md, F7, "The load crash, the guard at Set3D"): the guard at Set3D's call of
	// 0x56C7D0 (set3d_guard.h). On by default.
	struct FixSet {
		bool set3dGuard = true;      // bSet3DGuard: the reference's address is stored only in a BSFadeNode
		int set3dGuardLog = 32;      // iSet3DGuardLog: the most guard lines per game start
	} fix;
};

// Version 51: the camera sliders on the pause menu's Tweaks page (lStewieAl's Tweaks; plugin/NVCombat.json). Their
// values live in [NVCombat Camera] of nvse_stewie_tweaks.ini. While bEnable is 1 each value that is there takes the
// place of its key of NVCombat.ini; a value that is missing leaves the key as it is.
const char* const kMenuSection = "NVCombat Camera";
enum MenuValue { kMenu_Distance, kMenu_DrawnDistance, kMenu_Strength, kMenu_Fov, kMenu_FirstFov, kMenu_Side, kMenu_Height,
	kMenuValues };
struct MenuKey { const char* key; float lo, hi; };   // the slider's range, the same as in NVCombat.json
const MenuKey kMenuKeys[kMenuValues] = {
	{ "fDistance", 60.f, 215.f }, { "fDrawnDistance", -30.f, 60.f }, { "fStrength", 0.f, 3.f }, { "fFOV", 65.f, 100.f },
	{ "fFirstFOV", 60.f, 110.f }, { "fSide", 20.f, 80.f }, { "fHeight", -35.f, 0.f },
};
struct Menu {
	bool on = false;
	bool haveOn = false;             // bEnable is in the file
	bool have[kMenuValues] = {};
	float v[kMenuValues] = {};
};

// True when a value the speed hooks use differs: the engine's cached speeds are stale then. [Weight]
// switched on counts too: the next calculation gives the plugin the player's run speed without the sprint.
inline bool MoveDiffers(const Settings& a, const Settings& b) {
	return a.moveEnable != b.moveEnable || a.moveActors != b.moveActors || a.walkSpeed != b.walkSpeed ||
		a.runSpeed != b.runSpeed || a.weaponPenalty != b.weaponPenalty || a.weightEnable != b.weightEnable ||
		a.agilityEnable != b.agilityEnable || a.agility.runPerPoint != b.agility.runPerPoint ||
		a.agility.walkPerPoint != b.agility.walkPerPoint;
}

struct Range { const char* section; const char* key; float lo, hi; };

// Values outside these design ranges still apply (within the hard limits in Load) but are reported.
// Since version 8 the ranges of the FOV 90 camera (docs/camera-design.md, "Rest camera" and "FOV";
// docs/wildcard-port.md, step S2b). Version 17: the rest distance from 100 (the closer rest poses of
// "Dynamic camera"), the aim side, and the dynamic camera's strength and times. Version 18: the aim height.
// Version 19: the aim heights and the sneak walk's raises by weapon class, and the time between two stances.
const Range kDesignRanges[] = {
	{ "Camera", "fRestFOV", 90.f, 90.f }, { "Camera", "fRestSide", 34.f, 66.f },
	{ "Camera", "fRestHeight", -23.f, -11.f }, { "Camera", "fRestDistance", 100.f, 215.f },
	{ "Camera", "fShotMaxDegrees", 10.f, 90.f },
	{ "Aim", "fDistance", 25.f, 70.f }, { "Aim", "fZoomPistol", 1.36f, 2.135f }, { "Aim", "fZoomRifle", 1.73f, 2.716f },
	{ "Aim", "fInTime", 0.154f, 0.25f },
	{ "Aim", "fSneakWalkRaise", 0.f, 25.f }, { "Aim", "fSneakWalkInTime", 0.1f, 0.6f },
	{ "Aim", "fSneakWalkOutTime", 0.1f, 0.6f }, { "Aim", "fSide", 34.f, 50.f }, { "Aim", "fHeight", -15.f, 0.f },
	// version 19: a raise up to 28, the sneak walk's full raise as measured in version 16's take
	{ "Aim", "fHeightPistol", -15.f, 0.f }, { "Aim", "fHeightRifle", -15.f, 0.f },
	{ "Aim", "fSneakHeightPistol", -15.f, 0.f }, { "Aim", "fSneakHeightRifle", -15.f, 0.f },
	{ "Aim", "fSneakWalkRaisePistol", 0.f, 28.f }, { "Aim", "fSneakWalkRaiseRifle", 0.f, 28.f },
	{ "Aim", "fSneakHeightTime", 0.1f, 0.6f },
	{ "Dynamic", "fStrength", 0.f, 2.f }, { "Dynamic", "fDrawnTime", 0.2f, 1.5f },
	{ "Dynamic", "fSneakTime", 0.2f, 1.5f }, { "Dynamic", "fSprintTime", 0.2f, 1.5f },
	{ "Dynamic", "fTrailTime", 0.1f, 0.6f },
	{ "PowerArmor", "fAimSide", 38.f, 90.f }, { "PowerArmor", "fAimDistance", 45.f, 130.f },
	{ "Turn", "fTurnTauRun", 0.15f, 0.45f }, { "Turn", "fTurnTauStand", 0.07f, 0.25f },
	{ "Turn", "fAimTurnTime", 0.05f, 0.2f }, { "Turn", "fPivotAngle", 110.f, 180.f },
	{ "Turn", "fAttackHold", 0.f, 2.f },
};

class Ini {
public:
	// Reads "key = value" lines under "[Section]" headers. ';' and '#' start a comment. Names are matched
	// without case. Returns false if the text holds no section at all.
	bool Parse(const char* text, size_t len) {
		count_ = 0;
		char section[kName] = "";
		bool anySection = false;
		size_t pos = 0;
		while (pos < len) {
			size_t end = pos;
			while (end < len && text[end] != '\n') end++;
			char line[256];
			size_t n = end - pos < sizeof(line) - 1 ? end - pos : sizeof(line) - 1;
			memcpy(line, text + pos, n);
			line[n] = 0;
			pos = end + 1;
			for (char* c = line; *c; c++) if (*c == ';' || *c == '#') { *c = 0; break; }
			char* s = Trim(line);
			if (*s == '[') {
				char* close = strchr(s, ']');
				if (!close) continue;
				*close = 0;
				Copy(section, Trim(s + 1));
				anySection = true;
				continue;
			}
			char* eq = strchr(s, '=');
			if (!eq || count_ >= kMax) continue;
			*eq = 0;
			Entry& e = entries_[count_];
			Copy(e.section, section);
			Copy(e.key, Trim(s));
			strncpy_s(e.value, kValue, Trim(eq + 1), _TRUNCATE);
			if (e.key[0] && e.value[0]) count_++;
		}
		return anySection;
	}

	bool Find(const char* section, const char* key, float& out) const {
		for (int i = 0; i < count_; i++) {
			if (_stricmp(entries_[i].section, section) || _stricmp(entries_[i].key, key)) continue;
			char* endp = nullptr;
			double v = strtod(entries_[i].value, &endp);
			if (endp == entries_[i].value) return false;
			out = float(v);
			return true;
		}
		return false;
	}

	float Float(const char* section, const char* key, float def, float lo, float hi) const {
		float v = def;
		Find(section, key, v);
		if (!(v == v)) v = def;
		return cam::Clamp(v, lo, hi);
	}
	bool Bool(const char* section, const char* key, bool def) const {
		float v = def ? 1.f : 0.f;
		Find(section, key, v);
		return v != 0.f;
	}
	int Int(const char* section, const char* key, int def, int lo, int hi) const {
		return int(Float(section, key, float(def), float(lo), float(hi)));
	}
	// Version 24: a text value. A pair of double quotes around it is taken off. Leaves `out` as it is when the key
	// is missing. A value is kept to 191 characters (47 until version 38), and ';' or '#' ends it (they start a comment).
	bool Text(const char* section, const char* key, char* out, size_t size) const {
		for (int i = 0; i < count_; i++) {
			if (_stricmp(entries_[i].section, section) || _stricmp(entries_[i].key, key)) continue;
			const char* v = entries_[i].value;
			size_t n = strlen(v);
			if (n >= 2 && v[0] == '"' && v[n - 1] == '"') { v++; n -= 2; }
			if (!n || !size) return false;
			if (n > size - 1) n = size - 1;
			memcpy(out, v, n);
			out[n] = 0;
			return true;
		}
		return false;
	}

private:
	// kMax: 96 until version 16; 192 until version 29; 256 until version 43; version 30's file has 155 keys, version 39's 223,
	// version 44's 254. kValue: 48 until
	// version 38; version 39's sGiveWayKinds holds up to 16 names (an Ini is 110 KB: every Ini is static).
	enum { kMax = 384, kName = 48, kValue = 192 };
	struct Entry { char section[kName]; char key[kName]; char value[kValue]; };
	Entry entries_[kMax];
	int count_ = 0;

	static char* Trim(char* s) {
		while (*s == ' ' || *s == '\t' || *s == '\r') s++;
		char* e = s + strlen(s);
		while (e > s && (e[-1] == ' ' || e[-1] == '\t' || e[-1] == '\r')) *--e = 0;
		return s;
	}
	static void Copy(char dst[kName], const char* src) {
		strncpy_s(dst, kName, src, _TRUNCATE);
	}
};

// Version 51: the lines of one section in an INI text, from its header to the next one. The menu's file has far more
// keys than an Ini holds, so only the section goes to Parse. False when the section is not there.
inline bool FindSection(const char* text, size_t len, const char* name, size_t& from, size_t& to) {
	size_t nameLen = strlen(name);
	bool in = false;
	for (size_t pos = 0; pos < len;) {
		size_t end = pos;
		while (end < len && text[end] != '\n') end++;
		size_t s = pos;
		while (s < end && (text[s] == ' ' || text[s] == '\t')) s++;
		if (s < end && text[s] == '[') {
			if (in) { to = pos; return true; }
			if (end - s >= nameLen + 2 && !_strnicmp(text + s + 1, name, nameLen) && text[s + 1 + nameLen] == ']') {
				in = true;
				from = pos;
			}
		}
		pos = end + 1;
	}
	to = len;
	return in;
}

inline Menu LoadMenu(const char* text, size_t len, Ini& ini) {
	Menu m;
	size_t from = 0, to = 0;
	if (!FindSection(text, len, kMenuSection, from, to) || !ini.Parse(text + from, to - from)) return m;
	float on = 0.f;
	m.haveOn = ini.Find(kMenuSection, "bEnable", on);
	m.on = on != 0.f;
	for (int i = 0; i < kMenuValues; i++) {
		float v = 0.f;
		if (!ini.Find(kMenuSection, kMenuKeys[i].key, v) || !(v == v)) continue;
		m.have[i] = true;
		m.v[i] = cam::Clamp(v, kMenuKeys[i].lo, kMenuKeys[i].hi);
	}
	return m;
}

inline bool MenuDiffers(const Menu& a, const Menu& b) {
	if (a.on != b.on || a.haveOn != b.haveOn) return true;
	for (int i = 0; i < kMenuValues; i++) if (a.have[i] != b.have[i] || a.v[i] != b.v[i]) return true;
	return false;
}

// The settings with the menu's values in place. The zooms are worked out again, so the aim FOVs stay NVCombat.ini's.
inline Settings WithMenu(const Settings& file, const Menu& m) {
	Settings s = file;
	if (!m.on) return s;
	if (m.have[kMenu_Distance]) s.restDistance = m.v[kMenu_Distance];
	if (m.have[kMenu_DrawnDistance]) s.dyn.drawn.distance = m.v[kMenu_DrawnDistance];
	if (m.have[kMenu_Strength]) s.dyn.strength = m.v[kMenu_Strength];
	if (m.have[kMenu_Fov]) {
		s.restFov = m.v[kMenu_Fov];
		s.zoomPistol = cam::Clamp(cam::ZoomFor(file.restFov, file.zoomPistol, s.restFov), 1.f, 8.f);
		s.zoomRifle = cam::Clamp(cam::ZoomFor(file.restFov, file.zoomRifle, s.restFov), 1.f, 8.f);
	}
	if (m.have[kMenu_FirstFov]) s.firstFov = m.v[kMenu_FirstFov];
	if (m.have[kMenu_Side]) s.restSide = m.v[kMenu_Side];
	if (m.have[kMenu_Height]) s.restHeight = m.v[kMenu_Height];
	return s;
}

// What the settings file gives now for a slider: the value the plugin writes for a key the menu's file lacks. The menu
// shows a missing key as 0.
inline float MenuStart(const Settings& file, int i, float baseFov) {
	float v = i == kMenu_Distance ? file.restDistance : i == kMenu_DrawnDistance ? file.dyn.drawn.distance :
		i == kMenu_Strength ? file.dyn.strength : i == kMenu_Fov ? file.restFov : i == kMenu_FirstFov ? baseFov :
		i == kMenu_Side ? file.restSide : file.restHeight;
	return cam::Clamp(v, kMenuKeys[i].lo, kMenuKeys[i].hi);
}

// Missing keys keep the start values above. The limits here are what the code can run with, not the
// design's tuning ranges.
inline Settings Load(const Ini& ini) {
	Settings s;
	s.camEnable = ini.Bool("Camera", "bEnable", s.camEnable);
	s.restFov = ini.Float("Camera", "fRestFOV", s.restFov, 30.f, 140.f);
	s.restSide = ini.Float("Camera", "fRestSide", s.restSide, -150.f, 150.f);
	s.restHeight = ini.Float("Camera", "fRestHeight", s.restHeight, -150.f, 150.f);
	s.restDistance = ini.Float("Camera", "fRestDistance", s.restDistance, 20.f, 600.f);
	s.switchFovTime = ini.Float("Camera", "fSwitchFovTime", s.switchFovTime, 0.01f, 3.f);
	s.swapKey = ini.Int("Camera", "iSwapKey", s.swapKey, 0, 255);
	s.swapTime = ini.Float("Camera", "fSwapTime", s.swapTime, 0.f, 3.f);
	s.shotMaxDegrees = ini.Float("Camera", "fShotMaxDegrees", s.shotMaxDegrees, 0.f, 180.f);
	s.aimEnable = ini.Bool("Aim", "bEnable", s.aimEnable);
	s.inTime = ini.Float("Aim", "fInTime", s.inTime, 0.01f, 3.f);
	s.outTime = ini.Float("Aim", "fOutTime", s.outTime, 0.01f, 3.f);
	s.aimDistance = ini.Float("Aim", "fDistance", s.aimDistance, 0.f, 600.f);
	s.zoomPistol = ini.Float("Aim", "fZoomPistol", s.zoomPistol, 1.f, 8.f);
	s.zoomRifle = ini.Float("Aim", "fZoomRifle", s.zoomRifle, 1.f, 8.f);
	s.signal = ini.Int("Aim", "iSignal", s.signal, 0, 2);
	s.eyeSource = ini.Int("Aim", "iEyeSource", s.eyeSource, 0, 1);
	s.sneakWalkRaise = ini.Float("Aim", "fSneakWalkRaise", s.sneakWalkRaise, 0.f, 60.f);
	s.sneakWalkInTime = ini.Float("Aim", "fSneakWalkInTime", s.sneakWalkInTime, 0.f, 3.f);
	s.sneakWalkOutTime = ini.Float("Aim", "fSneakWalkOutTime", s.sneakWalkOutTime, 0.f, 3.f);
	s.aimSide = ini.Float("Aim", "fSide", s.aimSide, -150.f, 150.f);
	s.aimHeight = ini.Float("Aim", "fHeight", s.aimHeight, -150.f, 150.f);
	// version 19: a missing key takes version 18's value (see Settings)
	s.aimPistol.stand = ini.Float("Aim", "fHeightPistol", s.aimHeight, -150.f, 150.f);
	s.aimRifle.stand = ini.Float("Aim", "fHeightRifle", s.aimHeight, -150.f, 150.f);
	s.aimPistol.sneak = ini.Float("Aim", "fSneakHeightPistol", s.aimPistol.stand, -150.f, 150.f);
	s.aimRifle.sneak = ini.Float("Aim", "fSneakHeightRifle", s.aimRifle.stand, -150.f, 150.f);
	s.aimPistol.walkRaise = ini.Float("Aim", "fSneakWalkRaisePistol", s.sneakWalkRaise, 0.f, 60.f);
	s.aimRifle.walkRaise = ini.Float("Aim", "fSneakWalkRaiseRifle", s.sneakWalkRaise, 0.f, 60.f);
	s.sneakHeightTime = ini.Float("Aim", "fSneakHeightTime", s.sneakHeightTime, 0.f, 3.f);
	s.dynEnable = ini.Bool("Dynamic", "bEnable", s.dynEnable);
	s.dyn.strength = ini.Float("Dynamic", "fStrength", s.dyn.strength, 0.f, 4.f);
	struct RowKeys { cam::DynRow* row; const char* side; const char* height; const char* distance; const char* fov;
		const char* time; };
	const RowKeys rows[] = {
		{ &s.dyn.drawn, "fDrawnSide", "fDrawnHeight", "fDrawnDistance", "fDrawnFOV", "fDrawnTime" },
		{ &s.dyn.sneak, "fSneakSide", "fSneakHeight", "fSneakDistance", "fSneakFOV", "fSneakTime" },
		{ &s.dyn.sprint, "fSprintSide", "fSprintHeight", "fSprintDistance", "fSprintFOV", "fSprintTime" },
	};
	for (const RowKeys& r : rows) {
		r.row->side = ini.Float("Dynamic", r.side, r.row->side, -60.f, 60.f);
		r.row->height = ini.Float("Dynamic", r.height, r.row->height, -60.f, 60.f);
		r.row->distance = ini.Float("Dynamic", r.distance, r.row->distance, -100.f, 100.f);
		r.row->fov = ini.Float("Dynamic", r.fov, r.row->fov, -20.f, 20.f);
		r.row->time = ini.Float("Dynamic", r.time, r.row->time, 0.f, 5.f);
	}
	s.dyn.sprintFrom = ini.Float("Dynamic", "fSprintFrom", s.dyn.sprintFrom, 0.5f, 5.f);
	s.dyn.sprintFull = ini.Float("Dynamic", "fSprintFull", s.dyn.sprintFull, 0.5f, 5.f);
	s.dyn.trailForward = ini.Float("Dynamic", "fTrailForward", s.dyn.trailForward, -60.f, 60.f);
	s.dyn.trailBackward = ini.Float("Dynamic", "fTrailBackward", s.dyn.trailBackward, -60.f, 60.f);
	s.dyn.trailSide = ini.Float("Dynamic", "fTrailSide", s.dyn.trailSide, -60.f, 60.f);
	s.dyn.trailFov = ini.Float("Dynamic", "fTrailFOV", s.dyn.trailFov, -20.f, 20.f);
	s.dyn.trailTime = ini.Float("Dynamic", "fTrailTime", s.dyn.trailTime, 0.f, 5.f);
	s.dyn.maxSide = ini.Float("Dynamic", "fTrailMaxSide", s.dyn.maxSide, 0.f, 60.f);
	s.dyn.maxIn = ini.Float("Dynamic", "fTrailMaxIn", s.dyn.maxIn, 0.f, 100.f);
	s.dyn.maxOut = ini.Float("Dynamic", "fTrailMaxOut", s.dyn.maxOut, 0.f, 100.f);
	s.dyn.maxFov = ini.Float("Dynamic", "fTrailMaxFOV", s.dyn.maxFov, 0.f, 20.f);
	s.paEnable = ini.Bool("PowerArmor", "bEnable", s.paEnable);
	s.paMinScale = ini.Float("PowerArmor", "fMinScale", s.paMinScale, 0.1f, 10.f);
	s.paAimSide = ini.Float("PowerArmor", "fAimSide", s.paAimSide, -150.f, 150.f);
	s.paAimDistance = ini.Float("PowerArmor", "fAimDistance", s.paAimDistance, 0.f, 600.f);
	s.moveEnable = ini.Bool("Move", "bEnable", s.moveEnable);
	s.moveActors = ini.Int("Move", "iActors", s.moveActors, 0, 1);
	s.walkSpeed = ini.Float("Move", "fWalkSpeed", s.walkSpeed, 10.f, 1000.f);
	s.runSpeed = ini.Float("Move", "fRunSpeed", s.runSpeed, 10.f, 2000.f);
	s.weaponPenalty = ini.Int("Move", "iWeaponPenalty", s.weaponPenalty, 0, 2);
	s.weightEnable = ini.Bool("Weight", "bEnable", s.weightEnable);
	s.weight.accel = ini.Float("Weight", "fAccel", s.weight.accel, 1.f, 100000.f);
	s.weight.accelSprintLow = ini.Float("Weight", "fAccelSprintLow", s.weight.accelSprintLow, 1.f, 100000.f);
	s.weight.accelSprintHigh = ini.Float("Weight", "fAccelSprintHigh", s.weight.accelSprintHigh, 1.f, 100000.f);
	s.weight.stopTime = ini.Float("Weight", "fStopTime", s.weight.stopTime, 0.01f, 5.f);
	s.weight.decel = ini.Float("Weight", "fDecel", s.weight.decel, 1.f, 100000.f);
	s.weight.decelAim = ini.Float("Weight", "fDecelAim", s.weight.decelAim, 1.f, 100000.f);
	s.weight.stopEndSpeed = ini.Float("Weight", "fStopEndSpeed", s.weight.stopEndSpeed, 0.f, 200.f);
	s.weight.gaitSwitchStart = ini.Float("Weight", "fGaitSwitchStart", s.weight.gaitSwitchStart, 0.f, 1000.f);
	s.weight.gaitSwitchStop = ini.Float("Weight", "fGaitSwitchStop", s.weight.gaitSwitchStop, 0.f, 1000.f);
	s.aimMovePistol = ini.Float("Weight", "fAimMoveMultPistol", s.aimMovePistol, 0.1f, 2.f);
	s.aimMoveRifle = ini.Float("Weight", "fAimMoveMultRifle", s.aimMoveRifle, 0.1f, 2.f);
	s.agilityEnable = ini.Bool("Agility", "bEnable", s.agilityEnable);
	s.agility.runPerPoint = ini.Float("Agility", "fRunPerPoint", s.agility.runPerPoint, 0.f, 0.1f);
	s.agility.walkPerPoint = ini.Float("Agility", "fWalkPerPoint", s.agility.walkPerPoint, 0.f, 0.1f);
	s.agility.accelPerPoint = ini.Float("Agility", "fAccelPerPoint", s.agility.accelPerPoint, 0.f, 0.2f);
	s.turnEnable = ini.Bool("Turn", "bEnable", s.turnEnable);
	s.turn.tauRun = ini.Float("Turn", "fTurnTauRun", s.turn.tauRun, 0.01f, 3.f);
	s.turn.tauStand = ini.Float("Turn", "fTurnTauStand", s.turn.tauStand, 0.01f, 3.f);
	s.turn.aimTurnTime = ini.Float("Turn", "fAimTurnTime", s.turn.aimTurnTime, 0.f, 2.f);
	s.turn.pivotAngle = ini.Float("Turn", "fPivotAngle", s.turn.pivotAngle, 90.f, 180.f);
	s.turn.attackHold = ini.Float("Turn", "fAttackHold", s.turn.attackHold, 0.f, 10.f);
	s.turnStates = ini.Int("Turn", "iStates", s.turnStates, 0, 1);
	s.turnGetUp = ini.Bool("Turn", "bGetUpKeepsView", s.turnGetUp);
	s.turnStick = ini.Bool("Turn", "bStick", s.turnStick);
	s.log = ini.Bool("Debug", "bLog", s.log);
	s.probeFov = ini.Bool("Debug", "bProbeFov", s.probeFov);
	s.probeWrite = ini.Int("Debug", "iProbeWrite", s.probeWrite, 0, 9);
	s.logMove = ini.Bool("Debug", "bLogMove", s.logMove);
	s.probeTurn = ini.Int("Debug", "iProbeTurn", s.probeTurn, 0, 5);
	s.probeTurnDeg = ini.Float("Debug", "fProbeTurnDeg", s.probeTurnDeg, -360.f, 360.f);
	s.probeTurnRate = ini.Float("Debug", "fProbeTurnRate", s.probeTurnRate, -720.f, 720.f);
	s.probeSwap = ini.Int("Debug", "iProbeSwap", s.probeSwap, 0, 1000000);
	s.squadEnable = ini.Bool("Squad", "bEnable", s.squadEnable);
	s.squadFlank = ini.Bool("Squad", "bFlank", s.squadFlank);
	s.squadAmbush = ini.Bool("Squad", "bAmbush", s.squadAmbush);
	s.squadFlankFirst = ini.Bool("Squad", "bFlankFirst", s.squadFlankFirst);
	s.squadLog = ini.Bool("Squad", "bLog", s.squadLog);
	s.squadLogInterval = ini.Float("Squad", "fLogInterval", s.squadLogInterval, 0.05f, 10.f);
	s.noticeEnable = ini.Bool("Squad", "bFlankNotice", s.noticeEnable);
	s.noticePerception = ini.Int("Squad", "iNoticePerception", s.noticePerception, 0, 11);
	s.noticeSurvival = ini.Int("Squad", "iNoticeSurvival", s.noticeSurvival, 0, 101);
	s.noticeIntelligence = ini.Int("Squad", "iNoticeIntelligence", s.noticeIntelligence, 0, 11);
	s.noticeCooldown = ini.Float("Squad", "fNoticeCooldown", s.noticeCooldown, 0.f, 600.f);
	ini.Text("Squad", "sNoticeText", s.noticeText, sizeof(s.noticeText));
	s.squadWeighOnSight = ini.Bool("Squad", "bWeighOnSight", s.squadWeighOnSight);
	s.squadFledRemember = ini.Bool("Squad", "bFledRemember", s.squadFledRemember);
	s.squadFledMemory = ini.Float("Squad", "fFledMemory", s.squadFledMemory, 0.1f, 3600.f);
	// version 26
	s.squadFleeHome = ini.Bool("Squad", "bFleeHome", s.squadFleeHome);
	s.homeMinFromTarget = ini.Float("Squad", "fHomeMinFromTarget", s.homeMinFromTarget, 0.f, 50000.f);
	s.homeMaxDistance = ini.Float("Squad", "fHomeMaxDistance", s.homeMaxDistance, 0.f, 100000.f);
	s.squadHelpless = ini.Float("Squad", "fHelpless", s.squadHelpless, 0.f, 1.f);
	s.squadRally = ini.Bool("Squad", "bRally", s.squadRally);
	s.rallyArrive = ini.Float("Squad", "fRallyArrive", s.rallyArrive, 10.f, 5000.f);
	s.rallyQuiet = ini.Float("Squad", "fRallyQuiet", s.rallyQuiet, 0.f, 120.f);
	s.rallyTime = ini.Float("Squad", "fRallyTime", s.rallyTime, 0.5f, 600.f);
	s.rallyMax = ini.Int("Squad", "iRallyMax", s.rallyMax, 0, 4);   // 4: the starts a man's entry keeps (sq::kRallyKeep)
	// version 27
	s.squadNoPlaceFight = ini.Bool("Squad", "bNoPlaceFight", s.squadNoPlaceFight);
	// version 28
	sight::Cfg& v = s.sight;
	v.on = ini.Bool("Sight", "bOn", v.on);
	v.dayMult = ini.Float("Sight", "fDayMult", v.dayMult, 0.1f, 50.f);
	v.nightMult = ini.Float("Sight", "fNightMult", v.nightMult, 0.1f, 50.f);
	v.lightDay = ini.Int("Sight", "iLightDay", v.lightDay, -100, 1000);
	v.lightNight = ini.Int("Sight", "iLightNight", v.lightNight, -100, 1000);
	v.maxRange = ini.Float("Sight", "fMaxRange", v.maxRange, 0.f, 100000.f);
	v.sneaking = ini.Bool("Sight", "bSneaking", v.sneaking);
	v.interiors = ini.Bool("Sight", "bInteriors", v.interiors);
	v.playerLooks = ini.Bool("Sight", "bPlayerLooks", v.playerLooks);   // version 29
	v.log = ini.Bool("Sight", "bLog", v.log);
	v.logEvery = ini.Int("Sight", "iLogEvery", v.logEvery, 1, 100000);
	// version 30
	s.scriptFight = ini.Bool("Squad", "bScriptFight", s.scriptFight);
	Settings::F10Set& f = s.f10;
	f.on = ini.Bool("F10", "bOn", f.on);
	f.log = ini.Bool("F10", "bLog", f.log);
	f.interval = ini.Float("F10", "fInterval", f.interval, 0.1f, 30.f);
	f.fresh = ini.Float("F10", "fFresh", f.fresh, 0.2f, 60.f);
	f.memory = ini.Float("F10", "fMemory", f.memory, 0.f, 600.f);
	f.knownLevel = ini.Int("F10", "iKnownLevel", f.knownLevel, 1, 3);
	f.meleeReach = ini.Float("F10", "fMeleeReach", f.meleeReach, 1.f, 20000.f);
	f.repositionMax = ini.Float("F10", "fRepositionMax", f.repositionMax, 0.f, 100000.f);
	f.repositionWait = ini.Float("F10", "fRepositionWait", f.repositionWait, 0.f, 3600.f);
	f10::Cfg& c = f.c;
	c.errorMax = ini.Float("F10", "fErrorMax", c.errorMax, 0.f, 5.f);
	c.judgePerception = ini.Float("F10", "fJudgePerception", c.judgePerception, -1.f, 1.f);
	c.judgeIntelligence = ini.Float("F10", "fJudgeIntelligence", c.judgeIntelligence, -1.f, 1.f);
	c.judgeLevel = ini.Float("F10", "fJudgeLevel", c.judgeLevel, -1.f, 1.f);
	c.reachFloor = ini.Float("F10", "fReachFloor", c.reachFloor, 0.f, 1.f);
	c.rememberWeight = ini.Float("F10", "fRememberWeight", c.rememberWeight, 0.f, 2.f);
	c.allyNear = ini.Float("F10", "fAllyNear", c.allyNear, 0.f, 100000.f);
	c.allyFar = ini.Float("F10", "fAllyFar", c.allyFar, 0.f, 100000.f);
	static const char* const confKeys[5] = { "fConf0", "fConf1", "fConf2", "fConf3", "fConf4" };
	for (int k = 0; k < 5; k++) c.conf[k] = ini.Float("F10", confKeys[k], c.conf[k], 0.f, 100.f);
	c.hurt = ini.Float("F10", "fHurt", c.hurt, 0.f, 10.f);
	c.nerveSpread = ini.Float("F10", "fNerveSpread", c.nerveSpread, 0.f, 1.f);
	c.regain = ini.Float("F10", "fRegain", c.regain, 1.f, 10.f);
	// version 33
	f.knownValue = ini.Int("F10", "iKnownValue", f.knownValue, 0, 100);
	c.nerveScale = ini.Float("F10", "fNerveScale", c.nerveScale, 0.05f, 4.f);
	c.ownHealth = ini.Float("F10", "fOwnHealth", c.ownHealth, 0.f, 1.f);
	c.fledHolds = ini.Bool("F10", "bFledHolds", c.fledHolds != 0) ? 1 : 0;
	f.fireHold = ini.Bool("F10", "bFireHold", f.fireHold);
	f.fireHoldTime = ini.Float("F10", "fFireHoldTime", f.fireHoldTime, 0.f, 60.f);
	f.fireHoldNear = ini.Float("F10", "fFireHoldNear", f.fireHoldNear, 0.f, 10000.f);
	f.fireHoldCost = ini.Float("F10", "fFireHoldCost", f.fireHoldCost, 0.f, 100.f);
	// version 39
	f.noGiveWay = ini.Bool("F10", "bNoGiveWay", f.noGiveWay);
	ini.Text("F10", "sGiveWayKinds", f.giveWayKinds, sizeof(f.giveWayKinds));
	f10::EscapeCfg& e = f.esc;
	e.chance = ini.Float("F10", "fEscapeChance", e.chance, 0.f, 1.f);
	e.gap = ini.Float("F10", "fEscapeGap", e.gap, 0.f, 3600.f);
	e.time = ini.Float("F10", "fEscapeTime", e.time, 5.f, 600.f);
	// version 40
	e.group = ini.Int("F10", "iEscapeGroup", e.group, 2, 32);
	e.losses = ini.Float("F10", "fEscapeLosses", e.losses, 0.f, 1.f);
	e.away = ini.Float("F10", "fEscapeAway", e.away, 500.f, 10000.f);
	e.run = ini.Float("F10", "fEscapeRun", e.run, 500.f, 8000.f);
	e.tryTime = ini.Float("F10", "fEscapeTry", e.tryTime, 2.f, 30.f);
	// version 41, third build
	e.stay = ini.Int("F10", "iEscapeStay", e.stay, 0, 2);
	// version 41, fourth build
	e.cornerNear = ini.Float("F10", "fCornerNear", e.cornerNear, 0.f, 3000.f);
	// version 42
	tac::Cfg& tc = s.tactics;
	tc.hold = ini.Bool("Tactics", "bMeleeHold", tc.hold);
	tc.rush = ini.Float("Tactics", "fMeleeRush", tc.rush, 800.f, 4000.f);
	tc.view = ini.Float("Tactics", "fMeleeView", tc.view, 0.f, 180.f);
	tc.lookAway = ini.Float("Tactics", "fMeleeLookAway", tc.lookAway, 0.f, 30.f);
	tc.holdTime = ini.Float("Tactics", "fMeleeHoldTime", tc.holdTime, 0.f, 600.f);
	tc.join = ini.Float("Tactics", "fMeleeJoin", tc.join, 0.f, 20000.f);
	tc.fireCover = ini.Float("Tactics", "fMeleeFireCover", tc.fireCover, 0.f, 20000.f);
	tc.coverMax = ini.Float("Tactics", "fMeleeCoverMax", tc.coverMax, 0.f, 20000.f);
	tc.range = ini.Bool("Tactics", "bRange", tc.range);
	tc.rangeClose = ini.Float("Tactics", "fRangeClose", tc.rangeClose, 0.5f, 40.f);
	tc.rangeFire = ini.Float("Tactics", "fRangeFire", tc.rangeFire, tc.rangeClose, 1000.f);
	tc.log = ini.Bool("Tactics", "bLog", tc.log);
	// version 43
	tc.holdSight = ini.Bool("Tactics", "bHoldSight", tc.holdSight);
	tc.sightTime = ini.Float("Tactics", "fHoldSightTime", tc.sightTime, 0.5f, 30.f);
	tc.thrown = ini.Bool("Tactics", "bHoldThrown", tc.thrown);
	// version 44
	tc.ground = ini.Bool("Tactics", "bGround", tc.ground);
	tc.groundMax = ini.Float("Tactics", "fGroundMax", tc.groundMax, 300.f, 3000.f);
	tc.sources = ini.Int("Tactics", "iGroundSources", tc.sources, 0, 7);
	tc.rays = ini.Int("Tactics", "iGroundRays", tc.rays, 4, 64);
	tc.head = ini.Float("Tactics", "fGroundHead", tc.head, 20.f, 150.f);
	tc.patterns = ini.Bool("Tactics", "bPatterns", tc.patterns);
	tc.hopRest = ini.Float("Tactics", "fHopRest", tc.hopRest, 1.f, 60.f);
	tc.hopMax = ini.Float("Tactics", "fHopMax", tc.hopMax, 200.f, 3000.f);
	tc.hopGain = ini.Float("Tactics", "fHopGain", tc.hopGain, 50.f, 1000.f);
	tc.sideGain = ini.Float("Tactics", "fSideGain", tc.sideGain, 5.f, 90.f);
	tc.waitNear = ini.Float("Tactics", "fWaitNear", tc.waitNear, tc.rush * tac::kStartFactor, 6000.f);
	tc.debugPattern = ini.Int("Tactics", "iDebugPattern", tc.debugPattern, -1, 3);
	// version 45
	tc.flankPlace = ini.Bool("Tactics", "bFlankPlace", tc.flankPlace);
	tc.flankShort = ini.Bool("Tactics", "bFlankShort", tc.flankShort);
	tc.highGround = ini.Bool("Tactics", "bHighGround", tc.highGround);
	tc.shortGun = ini.Float("Tactics", "fShortGun", tc.shortGun, 300.f, 3000.f);
	tc.longGun = ini.Float("Tactics", "fLongGun", tc.longGun, tc.shortGun, 20000.f);
	tc.highMin = ini.Float("Tactics", "fHighMin", tc.highMin, 50.f, 1000.f);
	tc.highWalk = ini.Float("Tactics", "fHighWalk", tc.highWalk, 300.f, 4000.f);
	tc.roleTime = ini.Float("Tactics", "fRoleTime", tc.roleTime, 5.f, 120.f);
	tc.debugRoles = ini.Bool("Tactics", "bDebugRoles", tc.debugRoles);
	tc.byKind = ini.Bool("Tactics", "bByKind", tc.byKind);   // version 46
	tc.hops = ini.Bool("Tactics", "bHops", tc.hops);         // version 48
	tc.roundReach = tac::RoundReach(tc);
	// version 50
	tc.holdSeen = ini.Bool("Tactics", "bHoldSeen", tc.holdSeen);
	tc.flankFar = ini.Float("Tactics", "fFlankFar", tc.flankFar, 1000.f, 20000.f);
	// version 31: a key below 0 reads as 0 (the call is dropped); above 10 as 10
	rumble::Cfg& r = s.rumble;
	r.on = ini.Bool("Rumble", "bOn", r.on);
	r.log = ini.Bool("Rumble", "bLog", r.log);
	for (int k = 0; k < rumble::kKinds; k++) r.k[k] = ini.Float("Rumble", rumble::kKeys[k], r.k[k], 0.f, 10.f);
	// version 32: the death rumble's strength (0 to 1) and time (0.1 to 2 s)
	r.death = ini.Float("Rumble", "fDeath", r.death, 0.f, 1.f);
	r.deathTime = ini.Float("Rumble", "fDeathTime", r.deathTime, rumble::kDeathTimeMin, rumble::kDeathTimeMax);
	// version 34
	rival::Cfg& v7 = s.rival;
	v7.on = ini.Bool("Rival", "bOn", v7.on);
	v7.log = ini.Bool("Rival", "bLog", v7.log);
	v7.max = ini.Int("Rival", "iMax", v7.max, 0, rival::kSlots);
	v7.rankMax = ini.Int("Rival", "iRankMax", v7.rankMax, 1, 99);
	v7.returnDaysMin = ini.Float("Rival", "fReturnDaysMin", v7.returnDaysMin, 0.f, 365.f);
	v7.returnDaysMax = ini.Float("Rival", "fReturnDaysMax", v7.returnDaysMax, 0.f, 365.f);
	v7.retryDays = ini.Float("Rival", "fRetryDays", v7.retryDays, 0.f, 365.f);
	v7.forgetDays = ini.Float("Rival", "fForgetDays", v7.forgetDays, 0.f, 3650.f);
	v7.gapDays = ini.Float("Rival", "fGapDays", v7.gapDays, 0.f, 365.f);
	v7.territory = ini.Float("Rival", "fTerritory", v7.territory, 0.f, 1000000.f);
	v7.candidateTime = ini.Float("Rival", "fCandidateTime", v7.candidateTime, 1.f, 36000.f);
	v7.awayQuiet = ini.Float("Rival", "fAwayQuiet", v7.awayQuiet, 0.f, 3600.f);
	v7.awayNear = ini.Float("Rival", "fAwayNear", v7.awayNear, 0.f, 100000.f);
	v7.awayFar = ini.Float("Rival", "fAwayFar", v7.awayFar, 0.f, 100000.f);
	v7.viewAngle = ini.Float("Rival", "fViewAngle", v7.viewAngle, 0.f, 180.f);
	v7.spawnMin = ini.Float("Rival", "fSpawnMin", v7.spawnMin, 0.f, 100000.f);
	v7.spawnMax = ini.Float("Rival", "fSpawnMax", v7.spawnMax, 0.f, 100000.f);
	v7.clearRadius = ini.Float("Rival", "fClearRadius", v7.clearRadius, 0.f, 100000.f);
	static const char* const escortKeys[rival::kRankTop] = { "iEscorts1", "iEscorts2", "iEscorts3" };
	for (int k = 0; k < rival::kRankTop; k++)
		v7.escorts[k] = ini.Int("Rival", escortKeys[k], v7.escorts[k], 0, rival::kPartyMax - 1);
	// version 47: a faction's band; the on-sight test
	static const char* const factionKeys[rival::kRankTop] = { "iEscortsFaction1", "iEscortsFaction2", "iEscortsFaction3" };
	for (int k = 0; k < rival::kRankTop; k++)
		v7.escortsFaction[k] = ini.Int("Rival", factionKeys[k], v7.escortsFaction[k], 0, rival::kPartyMax - 1);
	v7.onSight = ini.Bool("Rival", "bOnSight", v7.onSight);
	v7.partyOrder = ini.Float("Rival", "fPartyOrder", v7.partyOrder, 10.f, 36000.f);
	v7.approach = ini.Int("Rival", "iApproach", v7.approach, 0, 1);
	v7.engage = ini.Float("Rival", "fEngage", v7.engage, 0.f, 100000.f);
	v7.taunt = ini.Float("Rival", "fTaunt", v7.taunt, 0.f, 100000.f);
	v7.lostTime = ini.Float("Rival", "fLostTime", v7.lostTime, 1.f, 36000.f);
	v7.lostDistance = ini.Float("Rival", "fLostDistance", v7.lostDistance, 0.f, 1000000.f);
	v7.noteEscape = ini.Bool("Rival", "bNoteEscape", v7.noteEscape);
	v7.messageSeconds = ini.Float("Rival", "fMessageSeconds", v7.messageSeconds, 0.5f, 60.f);
	v7.debugReturnSeconds = ini.Float("Rival", "fDebugReturnSeconds", v7.debugReturnSeconds, 0.f, 36000.f);
	v7.debugMake = ini.Int("Rival", "iDebugMake", v7.debugMake, 0, 3);   // version 40: 3 (F11, "Version 40, to build", step 6)
	v7.parented = ini.Bool("Rival", "bParented", v7.parented);   // version 35
	v7.parentedAway = ini.Bool("Rival", "bParentedAway", v7.parentedAway);   // version 49
	v7.parentWorld = ini.Bool("Rival", "bParentWorld", v7.parentWorld);
	// version 36
	s.probe.loadWatch = ini.Bool("Probe", "bLoadWatch", s.probe.loadWatch);
	ini.Text("Probe", "sForm", s.probe.form, sizeof(s.probe.form));
	ini.Text("Probe", "sAddr1", s.probe.addr1, sizeof(s.probe.addr1));
	ini.Text("Probe", "sAddr2", s.probe.addr2, sizeof(s.probe.addr2));
	// version 37
	s.fix.set3dGuard = ini.Bool("Fix", "bSet3DGuard", s.fix.set3dGuard);
	s.fix.set3dGuardLog = ini.Int("Fix", "iSet3DGuardLog", s.fix.set3dGuardLog, 0, 100000);
	return s;
}

// Version 36: a [Probe] value in hex ("FF0023E5" or "0x2627B000"). False when it is empty, holds anything else than
// hex digits, or is 0.
inline bool ParseHex(const char* s, unsigned& out) {
	out = 0;
	if (!s) return false;
	while (*s == ' ' || *s == '\t') s++;
	if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) s += 2;
	if (!*s) return false;
	unsigned long long v = 0;
	int digits = 0;
	for (; *s && *s != ' ' && *s != '\t'; s++) {
		char c = *s;
		int d = c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1;
		if (d < 0 || ++digits > 8) return false;
		v = v * 16 + unsigned(d);
	}
	while (*s == ' ' || *s == '\t') s++;
	if (*s || !v) return false;
	out = unsigned(v);
	return true;
}

// Writes one note per value outside its design range into buf; returns the number of notes.
inline int DesignNotes(const Ini& ini, char* buf, size_t size) {
	int notes = 0;
	size_t used = 0;
	if (size) buf[0] = 0;
	for (const Range& r : kDesignRanges) {
		float v;
		if (!ini.Find(r.section, r.key, v) || (v >= r.lo && v <= r.hi)) continue;
		int n = _snprintf_s(buf + used, size - used, _TRUNCATE, "%s[%s] %s = %g is outside the design range %g to %g",
			notes ? "; " : "", r.section, r.key, v, r.lo, r.hi);
		if (n > 0) used += n;
		notes++;
	}
	return notes;
}

} // namespace cfg
