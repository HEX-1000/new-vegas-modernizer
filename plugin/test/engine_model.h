// A model of the engine's speed formula for people (0x647D10 and 0x647F00), as read from the process image
// on 2026-11-25. For the tests only: the host test checks the plugin's rules against it, and the stub test
// puts it at the game's addresses. Armor and crippled legs are left out; the plugin does not touch them.
#pragma once

#include <cmath>

#include "../src/sight_math.h"

namespace model {

struct Gs {
	float base = 77.f, runMult = 4.f, sneak = 0.57f, noWeapon = 1.1f, twoHand = 0.1f, heavy = 0.1f;
};

// 0x646CB0, by its jump table: types 2, 5, 6, 8 and 9. Type 7 (energy rifle) is not in it.
inline bool TwoHanded(int type) { return type == 2 || type == 5 || type == 6 || type == 8 || type == 9; }

// weaponType -1: no weapon passed
inline float Walk(const Gs& g, float speedMult, int weaponType, bool sneaking, bool holstered, bool isCharacter) {
	float penalty = 0.f;
	if (weaponType >= 0 && !holstered && TwoHanded(weaponType)) {
		if (weaponType == 8 || weaponType == 9) penalty += g.heavy;
		else if (weaponType != 2) penalty += g.twoHand;
	}
	float speed = speedMult * 0.01f * g.base;
	if (isCharacter && holstered) speed *= g.noWeapon;
	speed *= 1.f - penalty;
	if (sneaking) speed *= g.sneak;
	return speed < 0.f ? 0.f : speed;
}

inline float Run(const Gs& g, float speedMult, int weaponType, bool sneaking, bool holstered, bool isCharacter) {
	return Walk(g, speedMult, weaponType, sneaking, holstered, isCharacter) * g.runMult;
}

// The yaw part of the engine's look code for the player (case 0 of 0x9445B0: 0x945D97 to 0x945F95), as read
// from the process image on 2026-11-28. `turn` is the mouse's or the stick's turn of one control frame in
// radians, after the engine's scaling. With no turn nothing is written. With the player alive:
//   sit state 4 (seated): the seated rotation (player +0x6E4) takes the turn and is kept within -pi/2 .. pi/2;
//   sit state 0: 0x931D30 passes "look heading + turn" to the heading's setter (virtual +0x2C4). The look
//     heading is the virtual +0x2BC (0x953F20): the heading plus the seated rotation, brought into 0 .. 2 pi
//     (0x4B1480). The seated rotation is left as it is, so with one that is not zero the heading jumps by it;
//   any other sit state: nothing.
// Left out: the vanity camera (the turn goes into the orbit yaw there) and two more conditions that skip the
// turn (0x8A7570 returning 10, 0x93A740 returning true), which were not read further.
// `seatHidden`: plugin version 13 stands where 0x931D30 calls the look heading and, while it holds the view
// in the seated rotation, makes that call with the seated rotation at zero. The heading then takes the turn
// alone.
const float kTwoPi = 6.2831854820251465f, kHalfPi = 1.5707963705062866f;

inline float Angle2Pi(float a) {           // 0x4B1480
	if (a < 0.f) return fmodf(a + kTwoPi, kTwoPi);
	if (a >= kTwoPi) return fmodf(a, kTwoPi);
	return a;
}

inline void LookYaw(float& heading, float& seat, float turn, unsigned sitState, unsigned lifeState,
	bool seatHidden = false) {
	if (turn == 0.f || lifeState != 0) return;
	if (sitState == 4) {
		seat += turn;
		if (seat < -kHalfPi) seat = -kHalfPi;
		else if (seat > kHalfPi) seat = kHalfPi;
	}
	// the setter brings the sum into 0 .. 2 pi
	else if (sitState == 0) heading = Angle2Pi(Angle2Pi(heading + (seatHidden ? 0.f : seat)) + turn);
}

// The heading's setter (the actor's virtual +0x2C4: 0x8A6A00, then 0x931B60), as read from the process image on
// 2026-11-28: it writes the heading only while the life state is 0 or 4 and the actor is not knocked down. In the
// frame logs of version 15's run the heading stayed through the knocked states 1, 5 and 6 although every control
// frame passed the view to the setter.
inline bool SetterTakes(int knocked, unsigned lifeState) {
	return knocked == 0 && (lifeState == 0 || lifeState == 4);
}

// The getting up after a knockdown, as read in the frame logs of reference/wildcard/p2/v15/knock/ (push90,
// push180 and the take with [Turn] off): the knocked state is 1 while the body flies and lies, 5 for two frames,
// 6 while the character gets up, then 0. The engine writes a new heading once, in the frame the state goes from
// 5 to 6, with the player's place unchanged: the old heading plus the angle to the way the body came to lie
// (`lie`: +1.5387, -0.0773 and -0.26 rad in the three takes). That write does not go through the setter above.
inline void GetUpWrite(float& heading, int knockedBefore, int knockedNow, float lie) {
	if (knockedBefore == 5 && knockedNow == 6) heading = Angle2Pi(heading + lie);
}

// The view key (control 0xD) in the player's update (0x942C46 to 0x942E05 in the function that starts at
// 0x93E860), as read from the process image on 2026-11-29. While the key is down: in the first frame (the
// vanity flag 0x11E07B8 is clear) the engine sets the wanted view to third person, raises the flag and stores
// the chase distance (0x11E0B5C) in 0x11E0BBC (0x942CED); in every frame it adds the frame's seconds to the
// hold time (0x11E07C8). In the first frame without the key it clears the flag, and switches the view
// (0x950110) only if the hold time is under fVanityModeDelay (0x11CDE8C; 0.25 in the image) and the chase
// distance is still the stored number (0x942D82: an exact comparison of the two floats). Left out: the
// conditions in front (VATS, the controls' flag 0x10, 0x702360, the byte 0x11A3B31), 0x4B71D0, which skips the
// comparison when it returns true (its first test is the byte 0x11D8A84, 0 in the image; not read further),
// and the case of a key that went down in first person (the press itself asks for third person, and the
// release then switches nothing).
struct ViewKey {
	bool flag = false;       // 0x11E07B8
	float stored = 0.f;      // 0x11E0BBC
	float held = 0.f;        // 0x11E07C8
};

// One frame of the player's update with the key down or up. True when this frame's release switched the view.
inline bool ViewKeyFrame(ViewKey& k, bool down, float chase, float dt, float delay = 0.25f) {
	if (down) {
		if (!k.flag) {
			k.flag = true;
			k.stored = chase;
		}
		k.held += dt;
		return false;
	}
	if (!k.flag) return false;
	k.flag = false;
	bool tap = k.held < delay;
	k.held = 0.f;
	return tap && chase == k.stored;
}

// The pad's way through the player's control function and the mover's update, as read from the process image
// on 2026-11-30 (the image of 2026-11-25; plugin version 20).
// The stick (0x941111 to 0x9411E3, 0x9413E7 to 0x941405): the left stick's two 16-bit values (0xA23390 with 7
// and 8); one whose absolute value is under 7849 becomes 0; then value x 100 / 32767 in whole numbers, and
// that over 100 as a float.
inline float PadAxis(int raw) {
	int a = raw < 0 ? -raw : raw;
	if (a < 0x1EA9) raw = 0;
	return float(raw * 100 / 0x7FFF) / 100.f;
}

// The word's direction (0x94144D to 0x94154C): forward or backward when |y x fForwardBias| > |x| (the setting
// at 0x11E0B94, 1.7 in the image), else left or right; one bit, or none with the stick at rest. The pad's way
// never sets 0x40. Left out: how the word gets its walk or run bit (the stick's length against 0.95 and 0.8,
// the run control, the aim, a carried body) and the sneak bit; the caller passes those bits in `gait`.
inline unsigned PadWord(float x, float y, unsigned gait, float forwardBias = 1.7f) {
	unsigned word = 0;
	if (fabsf(y * forwardBias) > fabsf(x)) word = y < 0.f ? 2u : y > 0.f ? 1u : 0u;
	else word = x < 0.f ? 4u : x > 0.f ? 8u : 0u;
	return word ? word | gait : 0u;
}

// The mover's update (0x9E9E50, the PlayerMover's virtual +0x14, called at 0x942830 after the control function
// gave the mover its vector at 0x94280B): which way the character travels this frame, as a yaw. The update
// takes the animation's travel of the frame, in the body's axes; when the word has a direction, the vector and
// the travel are not zero and the word's 0x40 is clear, it gives the travel the vector's direction and keeps
// its length (0x9E9F92 to 0x9EA05F). The vector is the stick's x and y times a speed on the pad (0x941550 to
// 0x94197D) and one fixed axis times the speed for the keys (0x941B87). Here the animation's travel is taken
// along the word's direction bits, which is what the game's clips do (a forward clip travels forward).
// False when the word has no direction. Left out: the share the update adds for a word with two keys
// (0x9EA062 to 0x9EA1B9), the air, the flying state.
inline bool MoverTravel(unsigned word, float vecX, float vecY, float heading, float& yaw) {
	int y = ((word & 1) ? 1 : 0) - ((word & 2) ? 1 : 0), x = ((word & 8) ? 1 : 0) - ((word & 4) ? 1 : 0);
	if (!(word & 0xF) || (!x && !y)) return false;
	bool stick = !(word & 0x40) && (vecX != 0.f || vecY != 0.f);
	yaw = Angle2Pi(heading + (stick ? atan2f(vecX, vecY) : atan2f(float(x), float(y))));
	return true;
}

// The engine's group strategies as far as plugin version 21 leans on them (read from the process image on
// 2026-12-01; src/engine.h, "the engine's group strategies"). Not run in the game.
//
// 0x9905A0 fills the lowest and the highest detection level in a group's info block. Both lines compare the
// same way round, so the highest stays where it started.
struct GroupExtremes { int lowest = 0x7FFFFFFF; int highest = int(0x80000000); };
inline GroupExtremes GroupDetection(const int* level, int members) {
	GroupExtremes e;
	for (int i = 0; i < members; i++) {
		if (level[i] < e.lowest) e.lowest = level[i];
		if (level[i] < e.highest) e.highest = level[i];      // 0x990626: cmp edx, [ecx+0x10]; jge
	}
	return e;
}
inline int HighestDetection(const int* level, int members) {     // what the value is meant to be
	int best = int(0x80000000);
	for (int i = 0; i < members; i++) if (level[i] > best) best = level[i];
	return best;
}

// Flank's start test (0x9908B0). `guns`: members whose longest reach is a gun's or a thrown weapon's (the
// first list); `others`: the rest (the second list). `rested`: no flank started in the last 30 s, or the last
// strategy was another one. `mixed`: 0x9899A0, the two sides stand among each other.
inline bool FlankCanStart(int guns, int others, bool rested, int highest, bool mixed) {
	return guns + others >= 3 && guns >= 1 && rested && highest > 0 && !mixed;
}
// How many members Flank's start (0x990930) gives the flank role: every member of the second list, and of the
// first list the part above one half of the group, counted on the first list and cut to a whole number; those
// are the ones farthest from the list's middle point (0x990640 sorts by that distance).
inline int FlankRoles(int guns, int others) {
	int total = guns + others;
	if (!total) return 0;
	float share = float(guns) / float(total);
	int extra = share > 0.5f ? int((share - 0.5f) * float(guns)) : 0;
	return others + extra;
}

// The pick (0x9900F0; engine.h, "The pick"), read from the process image on 2026-12-01. `canStart[i]`: the
// answer of strategy i's start test (0 fall back, 1 advance, 2 flank, 3 ambush); `running`: the group's running
// strategy, -1 for none. Returns the strategy the group runs after the pick. The walk goes from 0 to 3: the
// running one ends it and stays; the first other one whose test passes starts. So a strategy earlier in the
// order replaces a running one that stands later, and the running one's own test is not asked.
inline int Pick(const bool canStart[4], int running) {
	for (int i = 0; i < 4; i++) {
		if (i == running) return running;
		if (canStart[i]) return i;
	}
	return -1;
}
// Plugin version 22 at Advance's start test ([Squad] bFlankFirst): the engine's answer, and "no" while Flank
// runs or Flank's own test passes.
inline bool AdvanceAnswer(bool engine, int running, bool flankCanStart) {
	return engine && running != 2 && !flankCanStart;
}
inline int PickFlankFirst(const bool canStart[4], int running) {
	const bool c[4] = { canStart[0], AdvanceAnswer(canStart[1], running, canStart[2]), canStart[2], canStart[3] };
	return Pick(c, running);
}

// Version 23 (engine.h, "The pick's info block"; read from the process image on 2026-12-01, after step 4).
// The pick's info block (0x990320) reads the combat controller and the combat state of every member with no
// test. `state[i]`: member i has an actor, a controller and a state. False is the crash of step 4, fight E:
// the player is a member and has no controller.
inline bool InfoBlockReads(const bool* state, int members) {
	for (int i = 0; i < members; i++) if (!state[i]) return false;
	return true;
}
// The plugin's guard at the group's strategy update: does the engine's function run? The engine does nothing
// for a group of one, and builds no info block while its setting keeps it from picking.
inline bool UpdateRuns(bool enginePicks, const bool* state, int members) {
	return !enginePicks || members < 2 || InfoBlockReads(state, members);
}
// Advance's start test (0x990D60) as far as the member counts go: two or more in the first list. The rest
// (60 s, everyone detects, each gunman 1,024 units away) is `open`.
inline bool AdvanceCanStart(int guns, bool open) { return guns >= 2 && open; }
// The plugin's answer at Advance's go-on test (the vtable's third entry; the engine's is "a member has role
// 4"). `startedSmall`: the advance started with fewer than three members who count. `counted`, `guns`,
// `highest`, `mixed`: the group now; the answer is no when Flank's own start test would pass (its 30 s are
// over: the last strategy is another one).
inline bool AdvanceGoesOn(bool engine, bool flankFirst, bool flank, bool forced, bool startedSmall, int counted,
	int guns, int highest, bool mixed) {
	if (!engine) return false;
	if (!flankFirst || !flank || forced || !startedSmall) return true;
	return !FlankCanStart(guns, counted - guns, true, highest, mixed);
}
// A group whose members join one by one, all with guns, all detecting the enemy from afar (step 4, fight D).
// The first pick comes with the second member (0x98D1A0 sets the timer of a group of one to "due"), then a
// pick every 5 s; a running strategy is asked every 1 s whether it goes on. `joined[i]`: the second at which
// member i joins. Returns the strategy the group runs at second `until`, -1 for none. Members keep the
// advance role for the whole time, as fight D's two did. Advance rests 60 s after the last pick it ran at.
inline int GatheringGroup(const int* joined, int total, int until, bool flankFirst, bool goOnRule) {
	int running = -1, lastType = -1, lastPick = -1000, nextPick = -1;
	bool asPair = false;         // (`small` is a macro of the Windows headers)
	for (int t = 0; t <= until; t++) {
		int members = 0;
		for (int i = 0; i < total; i++) if (joined[i] <= t) members++;
		if (members < 2) { running = -1; nextPick = t; continue; }       // the timer stays "due"
		if (t >= nextPick) {
			bool advance = AdvanceCanStart(members, true) && !(lastType == 1 && t - lastPick < 60);
			bool flank = FlankCanStart(members, 0, !(lastType == 2 && t - lastPick < 30), 50, false);
			const bool can[4] = { false, advance, flank, false };
			int before = running;
			running = flankFirst ? PickFlankFirst(can, running) : Pick(can, running);
			if (running == 1 && before != 1) asPair = members < 3;
			if (running >= 0) { lastType = running; lastPick = t; }
			nextPick = t + 5;
		}
		if (running == 1 && !AdvanceGoesOn(true, flankFirst, true, false, goOnRule && asPair, members, members, 50, false))
			running = -1;
	}
	return running;
}

// ---- version 28: the sight formula 0x642ED0, as read from the image of 2026-11-25 on 2026-12-03 (docs/feature-plan.md,
// F8). The settings are the exe's values, fSneakMaxDistance the copy's (The AI Merge Lite). 0x404010 is the larger of two
// floats, 0x647B70 of two ints, 0xEC9AC0 pow, 0xEC62C0 a cast to int toward zero.
struct SightGs {
	float maxDistance = 3066.f, exteriorMult = 2.f, attenuation = 2.f, baseValue = -35.f;
	float lightMod = 0.f, lightMult = 1.4f, lightMoveMult = 0.01f, lightRunMult = 0.2f, largeSizeMult = 1.f;
	float stealthBoyMult = 0.f, perMin = 10.f, perMax = 90.f, alertMod = 0.2f, sleepBonus = -0.2f, combatMod = -0.4f;
	float ambushTarget = 2.5f, ambushNonTarget = 0.f, skillMult = 0.5f, soundLosMult = 0.1f, soundsMult = 1.6f;
	float bootBase = 12.f, bootMult = 0.5f, runningMult = 1.5f, actionMult = 2.f;
	int levelBonus = 5, startBonus = 50, startPenalty = 10;
};

inline float Larger(float a, float b) { return a > b ? a : b; }

// Writes the three terms through the argument's pointers and returns the formula's value (the detection update counts
// the target as seen above fSneakSeenMin, 0).
inline int SightV(const sight::Args& a, const SightGs& g) {
	int start = g.startBonus - a.targetLevel * g.startPenalty;
	int sneak = a.sneak + (a.targetLevel - a.lookerLevel) * g.levelBonus + (start > 0 ? start : 0) - a.armorPenalty;
	float ambush = a.ambush == 1 ? g.ambushTarget : a.ambush == 2 ? g.ambushNonTarget : 0.f;
	float per = ((g.perMax - g.perMin) * float(double(a.perception) / 10.0) + g.perMin) *
		(1.f + float(a.alert) * g.alertMod + float(a.sleeping) * g.sleepBonus + float(a.combat) * g.combatMod + ambush);
	float dmax = a.outdoors ? g.maxDistance * g.exteriorMult : g.maxDistance;
	float d = float(pow(double(Larger((dmax - a.distance) / dmax, 0.f)), double(g.attenuation)));
	float dSound = !a.los && a.ambush != 1 ? d * g.soundLosMult : d;
	float move = float(a.moving) * (float(a.bootWeight) * g.bootMult + g.bootBase) * (a.running ? g.runningMult : 1.f);
	float sound = Larger(dSound * g.soundsMult * (float(int(g.actionMult) * a.actionNoise) + move), 0.f);
	float lightMove = 1.f + float(a.moving) * g.lightMoveMult + float(a.running) * g.lightRunMult;
	float light = (float(a.light) + g.lightMod) * g.lightMult;
	float cut = float((100 - a.lightCut) / 100);   // an int division, as the game's idiv
	float size = a.size > 1 ? 1.f + float(a.size - 1) * g.largeSizeMult : 1.f;
	float seen = a.invisible ? 0.f : float(a.seen);
	float sight = Larger(seen * d * lightMove * light * cut * size, 0.f);
	if (a.invisible) sight *= g.stealthBoyMult;
	float perTerm = (per * d - float(sneak * int(a.sneaking))) * g.skillMult;
	if (a.soundOut) *a.soundOut = sound;
	if (a.sightOut) *a.sightOut = sight;
	if (a.perceptionOut) *a.perceptionOut = perTerm;
	float v = g.baseValue + sound + sight + perTerm;
	if (v > 0.f && v < 1.f) return 1;
	return int(v);
}

// A looker of Perception 5 and level 5, neither alert nor asleep nor fighting, and a target of Sneak 50 and level 5 who stands
// still, makes no noise and is seen outdoors at the given light: the design's estimate (F8, "How the game computes
// sight", item 4).
inline sight::Args SightPair(float distance, int light) {
	sight::Args a = {};
	a.perception = 5;
	a.sneak = 50;
	a.los = 1;
	a.seen = 1;
	a.distance = distance;
	a.light = light;
	a.outdoors = 1;
	a.size = 1;
	a.lookerLevel = 5;
	a.targetLevel = 5;
	return a;
}

} // namespace model
