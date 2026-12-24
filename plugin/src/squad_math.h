// Version 24 (docs/feature-plan.md, F3, "Version 24"): the pure parts of the squad log's new columns and of the
// flank notice. No game access here; plugin/test/test_math.cpp tests these, plugin/test/test_stub.cpp the same
// through the DLL.
#pragma once

namespace sq {

// The threshold of the engine's ratio test (0x9A1380) for a confidence level: the table's value (0 for a level
// at or past the table's end, as 0x47EEB0 gives it), less the state's modifier when the value is above 0.
inline float Threshold(const float* table, int levels, int confidence, float modifier) {
	float t = confidence >= 0 && confidence < levels ? table[confidence] : 0.f;
	if (t > 0.f) t -= modifier;
	return t;
}

// The test's answer: the man counts as outmatched when the threshold is above his ratio.
inline bool Outmatched(float threshold, float ratio) { return threshold > ratio; }

// A goal's type: its index in the engine's goal table, or -2 for a goal that is not in it.
inline int GoalType(const unsigned* table, int count, unsigned goal) {
	for (int i = 0; i < count; i++)
		if (table[i] == goal) return i;
	return -2;
}

// A group's strategy became flank (2) between two updates. `before` is -1 for a group not seen before.
inline bool FlankStarted(int before, int now) { return now == 2 && before != 2; }

// The flank notice: the player gets it with any one of the three values at or above its key. The values are
// the current ones, cut to their range (SPECIAL 1 to 10, a skill 0 to 100).
struct NoticeNeeds { int perception, survival, intelligence; };
inline bool NoticeQualifies(float perception, float survival, float intelligence, const NoticeNeeds& n) {
	return perception >= float(n.perception) || survival >= float(n.survival) || intelligence >= float(n.intelligence);
}

// At most one notice per `cooldown` seconds; `last` is below 0 before the first one.
inline bool NoticeDue(double now, double last, float cooldown) { return last < 0.0 || now - last >= double(cooldown); }

// ---- version 25 (docs/feature-plan.md, F3, "Version 25, the design"): the ratio gate and the memory of men
// who fled

// The engine weighs a man only while the time since his hit stamp is under 120 s (0x9A10A7). A value that is
// not a number shuts the gate too, as the engine's comparison does.
const float kGateSeconds = 120.f;
inline bool GateShut(float sinceHit) { return !(sinceHit < kGateSeconds); }

// The log's `hurt`: seconds since the hit stamp on the game's clock; -1 while the stamp is the constructor's
// -FLT_MAX (nobody has hit the man in this fight).
inline float HurtSeconds(float clock, float stamp) { return stamp > -1e30f ? clock - stamp : -1.f; }

// One man the plugin has seen with the Flee goal: his ref id, when it last saw him fleeing (the plugin's
// clock), and the combat state of the fight in which it saw him last (or made his weigh due last).
struct Fled { unsigned ref; double last; const void* state; };

// His entry, whether or not he is still remembered; null for a man never seen fleeing.
inline Fled* FledEntry(Fled* list, int size, unsigned ref) {
	if (!ref) return nullptr;
	for (int i = 0; i < size; i++)
		if (list[i].ref == ref) return &list[i];
	return nullptr;
}

// Remembered: seen fleeing within `memory` seconds before `now`.
inline bool FledRemembered(const Fled* f, double now, double memory) { return f && now - f->last <= memory; }

// Seen fleeing now, in the fight of `state`: his entry is renewed, or he takes an empty place, or the place of
// the man seen fleeing longest ago.
inline Fled* FledNote(Fled* list, int size, unsigned ref, double now, const void* state) {
	if (!ref || size <= 0) return nullptr;
	Fled* slot = FledEntry(list, size, ref);
	if (!slot) {
		Fled* empty = nullptr;
		Fled* oldest = nullptr;
		for (int i = 0; i < size; i++) {
			if (!list[i].ref) { if (!empty) empty = &list[i]; }
			else if (!oldest || list[i].last < oldest->last) oldest = &list[i];
		}
		slot = empty ? empty : oldest;
	}
	slot->ref = ref;
	slot->last = now;
	slot->state = state;
	return slot;
}

// A later fight: his state is not the one in which he was last seen fleeing or last made due.
inline bool FledNewFight(const Fled* f, const void* state) { return f && state && f->state != state; }

// ---- version 26 (docs/feature-plan.md, F3, "After step 7b", item 4, and "Version 26, built"): the flight place
// (engine.h, "The flight place"), the man's home, and the rally.

// The answer of 0x99EBE0, as the log and the CSV's `fplace` name it. The engine's five, in its order of trying;
// then the plugin's two; -1 for a man with no answer yet, 7 for an answer the plugin could not read (the place
// did not change, or the function said no); version 27: 8 for no place, so that he fights on (bNoPlaceFight).
enum FleeBranch {
	kFleeNone = -1, kFleeNothing = 0, kFleeAlly = 1, kFleeDoor = 2, kFleeCover = 3, kFleeDestination = 4,
	kFleeHome = 5,        // bFleeHome: home where the engine found nothing
	kFleeHomeFirst = 6,   // fHelpless: home before the ally, the door and cover
	kFleeUnread = 7,
	kFleeFightsOn = 8,    // bNoPlaceFight: nothing, and FindCombatLocation is told the place failed
	kFleeAway = 9,        // version 40: a rival's escape, the away point (F11, "The weak man's escape, decided", item 5c)
	kFleeStands = 10,     // version 41, third build: the man who stays out, where he stands (F11, "After the second stopped
	                      // run, decided", item 2)
	kFleeGround = 11      // version 44: a held man's hidden place (F13, "What goes in before the play, decided", item 5)
};
inline const char* FleeBranchName(int b) {
	static const char* const names[] = { "nothing", "ally", "door", "cover", "destination", "home", "home first", "unread",
		"no place, he fights on", "the away point", "where he stands", "hidden ground" };
	return b >= 0 && b <= 11 ? names[b] : "none";
}

// The place as the plugin reads it (engine.h, "The place").
struct PlaceView { float x, y, z; const void* space; const void* ref; unsigned flags; };
inline bool PlacePointZero(const PlaceView& p) { return p.x == 0.f && p.y == 0.f && p.z == 0.f; }
inline bool PlaceSame(const PlaceView& a, const PlaceView& b) {
	return a.x == b.x && a.y == b.y && a.z == b.z && a.space == b.space && a.ref == b.ref && a.flags == b.flags;
}

// Which way out the engine took, read from the place before and after its call. `destSet`, `destRef` and
// `destPoint` are the state's destination (destPoint may be null when destRef is set). Cover needs a path object
// (`pathObject`); a door is never tried for type 10 (`doorPossible` false then). With both possible the far side of
// a door lies in another cell or worldspace than the man (`manSpace`), cover in his. Claude's reading of 0x99EBE0;
// the log's name, not a fact the plugin acts on, except "nothing".
inline int FleeBranchOf(const PlaceView& before, const PlaceView& after, bool destSet, const void* destRef,
	const float* destPoint, bool pathObject, bool doorPossible, const void* manSpace) {
	if ((after.flags & 1u) && !(before.flags & 1u)) return kFleeNothing;
	if (PlaceSame(before, after)) return kFleeUnread;
	if (destSet) {
		if (destRef && after.ref == destRef) return kFleeDestination;
		if (!destRef && destPoint && after.x == destPoint[0] && after.y == destPoint[1] && after.z == destPoint[2])
			return kFleeDestination;
	}
	if (after.ref) return kFleeAlly;
	if (PlacePointZero(after)) return kFleeUnread;
	if (!pathObject) return doorPossible ? kFleeDoor : kFleeUnread;
	if (!doorPossible) return kFleeCover;
	return after.space && after.space != manSpace ? kFleeDoor : kFleeCover;
}

// Whether the man's home can be his flight place: 0 yes, else why not (HomeRefusalName). `sameSpace`: his
// start lies in the cell or worldspace he is in now. The distances are in game units; the target's two are read
// only with a target. Farther from the target than he is, strictly: a man standing at home does not go there.
enum HomeRefusal { kHomeOk = 0, kHomeNoStart = 1, kHomeOtherSpace = 2, kHomeNearTarget = 3, kHomeNotFarther = 4,
	kHomeTooFar = 5 };
inline const char* HomeRefusalName(int r) {
	static const char* const names[] = { "usable", "no start", "another cell or worldspace", "too near his target",
		"not farther from his target than he is", "too far from him" };
	return r >= 0 && r <= 5 ? names[r] : "unknown";
}
inline int HomeCheck(bool haveStart, bool sameSpace, bool haveTarget, float homeToTarget, float manToTarget,
	float homeToMan, float minFromTarget, float maxFromMan) {
	if (!haveStart) return kHomeNoStart;
	if (!sameSpace) return kHomeOtherSpace;
	if (haveTarget) {
		if (!(homeToTarget >= minFromTarget)) return kHomeNearTarget;
		if (!(homeToTarget > manToTarget)) return kHomeNotFarther;
	}
	if (!(homeToMan <= maxFromMan)) return kHomeTooFar;
	return kHomeOk;
}

// fHelpless: a man whose ratio is under `share` of his threshold. Off with a share of 0; a threshold at or under
// 0 (a man who never counts as outmatched) or a ratio not yet weighed (below 0) is never helpless.
inline bool Helpless(float ratio, float threshold, float share) {
	return share > 0.f && threshold > 0.f && ratio >= 0.f && ratio < share * threshold;
}
// The plugin's answer: home first for a helpless man in place of the ally, the door, cover or nothing (a
// destination the state holds stays); home where the engine found nothing with bFleeHome; else the engine's.
inline int FleeAnswer(int engine, bool homeUsable, bool helplessFirst, bool fleeHome) {
	if (!homeUsable) return engine;
	if (helplessFirst && (engine == kFleeAlly || engine == kFleeDoor || engine == kFleeCover || engine == kFleeNothing))
		return kFleeHomeFirst;
	if (fleeHome && engine == kFleeNothing) return kFleeHome;
	return engine;
}
// Version 27, bNoPlaceFight: a flight whose place is still nothing after the plugin's answer (no home given) gets
// no place. Only in FindCombatLocation (`findSite`) and only for the flight's type 12 (the Flee goal; type 10 is
// HideFromTarget's, step 8's log and CSV), and only when the engine's function answered. The hook then answers 0
// for it, FindCombatLocation takes its own way for a failed place (0x99B459, as when the path test fails) and
// CombatActionMove cannot run (0x97C490) in this planning pass. In the direct flee a 0 would leave the state's
// +0xD8 at 1 with no procedure (0x97E8EC, 0x97E917), so it is never given there.
inline bool NoPlaceFights(bool key, bool findSite, int type, bool answered, int out) {
	return key && findSite && type == 12 && answered && out == kFleeNothing;
}

// One man's last flight place and his rallies, by his ref id. `state`: the fight of that answer. The point and
// `space` are the place as the man got it; `ally` and `allyRef` are kept for the ally branch, whose place moves
// with the ally. `rallies` holds the starts of his last rallies (0: none). Version 27: `rallyWeighed`, the gate has
// answered for the running rally; `rallyDueWrites`, the group updates of this rally that made his weigh due.
const int kRallyKeep = 4;
struct Flight {
	unsigned ref; const void* state; double at; int branch, type;
	float x, y, z; const void* space; const void* ally; unsigned allyRef;
	bool rallying; double rallyStart; float rallyStamp; double rallies[kRallyKeep];
	bool rallyWeighed; int rallyDueWrites;
	double lineAt; int linesHeld;      // the log's last flight line for him, and answers since it that got none
};
inline Flight* FlightEntry(Flight* list, int size, unsigned ref) {
	if (!ref) return nullptr;
	for (int i = 0; i < size; i++)
		if (list[i].ref == ref) return &list[i];
	return nullptr;
}
// His entry, or an empty one, or the one whose last answer is oldest (cleared for him).
inline Flight* FlightNote(Flight* list, int size, unsigned ref) {
	if (!ref || size <= 0) return nullptr;
	Flight* slot = FlightEntry(list, size, ref);
	if (slot) return slot;
	Flight* empty = nullptr;
	Flight* oldest = nullptr;
	for (int i = 0; i < size; i++) {
		if (!list[i].ref) { if (!empty) empty = &list[i]; }
		else if (!oldest || list[i].at < oldest->at) oldest = &list[i];
	}
	slot = empty ? empty : oldest;
	*slot = Flight();
	slot->ref = ref;
	slot->branch = kFleeNone;
	slot->lineAt = -1e9;
	return slot;
}
// A place the rally can be measured against: an answer with a point (an ally, a door's far side, cover, a
// destination, home); not nothing and not an unread one.
inline bool FlightHasPlace(const Flight& f) {
	return f.branch == kFleeAlly || f.branch == kFleeDoor || f.branch == kFleeCover || f.branch == kFleeDestination ||
		f.branch == kFleeHome || f.branch == kFleeHomeFirst;
}
inline int RalliesWithin(const Flight& f, double now, double memory) {
	int n = 0;
	for (int i = 0; i < kRallyKeep; i++)
		if (f.rallies[i] > 0.0 && now - f.rallies[i] <= memory) n++;
	return n;
}
inline void RallyNote(Flight& f, double now) {
	int k = 0;
	for (int i = 1; i < kRallyKeep; i++)
		if (f.rallies[i] < f.rallies[k]) k = i;
	f.rallies[k] = now;
}
// A rally starts for a man still with the Flee goal in the fight of his last answer, who came within `arrive`
// units of its place (in the same space), has not been hit for `quiet` seconds (`hurt` below 0: nobody hit him in
// this fight), and has had fewer than `max` rallies within the memory.
inline bool RallyStarts(bool fleeing, bool sameFight, bool hasPlace, bool sameSpace, float dist, float arrive, float hurt,
	float quiet, int ralliesWithin, int max) {
	return fleeing && sameFight && hasPlace && sameSpace && dist <= arrive && (hurt < 0.f || hurt >= quiet) &&
		ralliesWithin < max;
}
// A running rally ends: 1 its time is over, 2 a hit damaged him (his stamp is not the one at the start), 3 his
// fight is another one. 0: it goes on.
enum RallyEnd { kRallyGoesOn = 0, kRallyTimeOver = 1, kRallyHit = 2, kRallyOtherFight = 3 };
inline int RallyEnds(double start, double now, float time, float stampAtStart, float stamp, bool sameFight) {
	if (!sameFight) return kRallyOtherFight;
	if (stamp != stampAtStart) return kRallyHit;
	if (now - start >= double(time)) return kRallyTimeOver;
	return kRallyGoesOn;
}
// What the gate answers for a rallying man: well past its 120 s, so the engine leaves his ratio at 100.
const float kRallyGateSeconds = 1000.f;
// Version 27: the rally's weigh is kept due. The state's update (0x998DEB to 0x998E21) calls the renewal when the
// weigh's timer is over and then starts the timer again with 7.5 s; the renewal returns at once while the state's
// byte +0xD8 (`fst`) is 1 (0x9A107D), without asking the gate. So a length of 0 written while he still runs (fst 1)
// is spent on a renewal that does nothing, and the gate is asked 7.5 s later. The plugin writes it while the rally
// holds, the gate has not yet answered for it, and fst is not 1: at the rally's start and at each group update.
inline bool RallyWeighDue(bool weighed, int fst) { return !weighed && fst != 1; }

} // namespace sq
