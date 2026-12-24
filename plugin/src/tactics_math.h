// Version 42 (docs/feature-plan.md, F13, "The first build, designed"): the melee hold and the far shot, the rules only.
// Nothing here reads the game; main.cpp gives the inputs and keeps the state behind the squad lock. Distances are in game
// units, headings in radians clockwise from north (x east, y north), times in seconds of the plugin's clock.
// Version 44 (F13, "What goes in before the play, decided", items 4 and 5): the ground and the four patterns.
// Version 45 (the same, item 6): the shooter's place, a flank role with a place on the target's side or on high ground.
// Version 46 (the same, item 7): by kind, the doctrine table's own numbers in the formulas' place.
// Version 48 (F13, "After the short start, decided", items 3, 5 and 7): the hop's rest, the hold of a man who was seen, and the
// Round's reach.
// Version 50 (F13, "After the long play, decided", item 6): the hold by sight, the short gun's flank only from near enough, and the
// high ground's tests apart.
#pragma once

#include <cmath>

namespace tac {

const float kStartFactor = 1.5f;   // a hold starts only beyond this times fMeleeRush
const double kRushTime = 8.0;      // a rush goes on this long after its last cause; a hit or a comrade's run counts as long

struct Cfg {
	bool hold = false;             // bMeleeHold
	float rush = 1200.f;           // fMeleeRush
	float view = 50.f;             // fMeleeView: degrees to each side of the player's look
	float lookAway = 2.f;          // fMeleeLookAway
	float holdTime = 40.f;         // fMeleeHoldTime: times 0.5 + J
	float join = 3000.f;           // fMeleeJoin
	float fireCover = 2000.f;      // fMeleeFireCover
	float coverMax = 1500.f;       // fMeleeCoverMax
	bool range = false;            // bRange
	float rangeClose = 2.f;        // fRangeClose: times the weapon's record maximum
	float rangeFire = 4.f;         // fRangeFire
	bool log = false;              // bLog
	// version 43 (F13, "After the first run, decided", items 3 and 5); both need bMeleeHold
	bool holdSight = false;        // bHoldSight: the aim test asks for a line of sight
	float sightTime = 3.f;         // fHoldSightTime: in the last so many seconds
	bool thrown = false;           // bHoldThrown: a man with a grenade in hand is of the rule, and the grenade attacks are held
	// version 44; bGround needs bMeleeHold, bPatterns needs bGround
	bool ground = false;           // bGround: a held man hides on ground his target cannot see
	float groundMax = 1500.f;      // fGroundMax: in coverMax's place while ground is on
	int sources = 7;               // iGroundSources: 1 the unseen places, 2 the engine's cover, 4 the ring
	int rays = 24;                 // iGroundRays: view tests an ask
	float head = 75.f;             // fGroundHead: a crouched man's head over the point
	bool patterns = false;         // bPatterns
	float hopRest = 4.f;           // fHopRest
	float hopMax = 900.f;          // fHopMax
	float hopGain = 250.f;         // fHopGain
	float sideGain = 15.f;         // fSideGain: degrees
	float waitNear = 2500.f;       // fWaitNear
	int debugPattern = -1;         // iDebugPattern
	// version 45; bFlankShort needs bFlankPlace. None of them needs bMeleeHold
	bool flankPlace = false;       // bFlankPlace: a gun man with the flank role gets a point on his target's side
	bool flankShort = false;       // bFlankShort: a man with a short gun may get that role from the plugin
	bool highGround = false;       // bHighGround: a man with a rifle may get it, with a point on high ground
	float shortGun = 1024.f;       // fShortGun: the record maximum up to which a gun is short
	float longGun = 1500.f;        // fLongGun: the record maximum from which a rifle is long
	float highMin = 150.f;         // fHighMin: over the target's feet
	float highWalk = 1500.f;       // fHighWalk
	float roleTime = 25.f;         // fRoleTime
	bool debugRoles = false;       // bDebugRoles: every draw for a role passes
	bool byKind = false;           // version 46, bByKind: the Doctrine of a man's kind, where the table has one
	// version 48; bHops needs bPatterns
	bool hops = false;             // bHops: a hopping man's Hide lasts fHopRest and gives its place up at the end
	float roundReach = 1e9f;       // RoundReach of the values above, set when the settings are read; until then no limit
	// version 50; bHoldSeen needs bPatterns (without it every gang is Run)
	bool holdSeen = false;         // bHoldSeen: a man of a gang that creeps, goes round or waits is held once he is seen
	float flankFar = 3500.f;       // fFlankFar: no draw for the short gun's flank while his target is farther away
};

inline bool MeleeType(int type) { return type >= 0 && type <= 2; }   // eWeaponType: hand to hand, one hand, two hands
inline bool GunType(int type) { return type >= 3 && type <= 9; }     // pistols, rifles, handle, launcher; 10 and up are thrown

inline bool ThrownType(int type) { return type == 10 || type == 13; }   // version 43: grenade, thrown weapon; no mines (11, 12)

// ---- the melee hold (item 3 of the design)

enum State { kNone = 0, kHeld = 1, kFree = 2, kRush = 3 };
enum Reason {
	kWhyScope = 0,       // no melee man of the rule, or no drawn gun against him
	kWhyPatience = 1,
	kWhyNear = 2,        // a
	kWhyHit = 3,         // b
	kWhyJoins = 4,       // c
	kWhyRushOn = 5,      // a rush kept for its 8 s
	kWhyFireCover = 6,
	kWhyClose = 7,       // within the start factor, and not held
	kWhyPointed = 8,
	kWhyWaits = 9,       // the gun turned away less than fMeleeLookAway ago
	kWhyMovesOn = 10,
	kWhyUnseen = 11,     // version 43: the gun is on him, but there is no line of sight
	kWhyAmbush = 12,     // version 44: his gang waits (Wait), and the target is in the band
	kWhyGo = 13,         // version 44: the waiting gang goes in together
	kWhyHidden = 14,     // version 48: the gun is on him, and he is out of sight at the place of a hold in which he was seen
	kWhySeen = 15,       // version 50: his gang keeps to hidden ground, and his target has had a line of sight on him
	kReasons = 16
};
inline const char* StateName(int s) {
	static const char* const names[] = { "none", "held", "free", "rush" };
	return s >= 0 && s <= 3 ? names[s] : "?";
}
inline const char* ReasonName(int r) {
	static const char* const names[kReasons] = {
		"the rule does not take him now (no melee man of the rule, or no drawn gun against him)",
		"his patience is over, for the rest of this fight",
		"he rushes: the target is near",
		"he rushes: a hit damaged him",
		"he rushes: he joins another melee man of his group who is near the target",
		"he rushes on",
		"fire cover: a gun man of his group stands near the target",
		"too near for a hold to start",
		"the gun points at him",
		"the gun has just turned away, he waits",
		"the gun does not point at him, he moves on",
		"the target cannot see him, he moves on",
		"he waits in ambush",
		"he rushes: his gang goes in together",
		"hidden: the gun is on him and he is out of sight at his place",
		"his gang keeps to hidden ground: the target has a line on him",
	};
	return r >= 0 && r < kReasons ? names[r] : "?";
}

// ---- version 44: the ground's and the patterns' numbers that are not keys
const int kRingFactors = 3, kRingDirections = 8, kRingPoints = kRingFactors * kRingDirections;
const float kClimb = 400.f;          // a ring point more than this above or below him is left out
const double kUnseenAge = 20.0;      // an unseen place is used this long
const float kUnseenApart = 200.f;    // and none is kept within this of another
const double kSearchGap = 3.0;       // at most one search per man in this time
const double kTakeTime = 3.0;        // a place whose plan does not hide him by then has failed
const double kTakeAfter = 0.5;       // his plan is not read sooner: it is still the one that asked
const int kTries = 3;                // failed places until he is left to version 43's rules
const float kFailedNear = 150.f;     // no point within this of a failed one is offered
const float kArrived = 120.f;
const double kSettle = 1.0;          // a line of sight counts against a place this long after the arrival (he still runs)
const double kLookGap = 1.0;         // a view test for the place of a man on his way
const int kRaysPerSecond = 200;
const double kNoGroundTime = 10.0;   // Wait does not hold a man this long after a search found nothing
const double kNoGroundWide = 20.0;   // version 50: nor does bHoldSeen this long after it
const double kPatternTime = 30.0;    // a gang's pattern is kept this long after its last use
const double kRestSlack = 1.5;       // version 48, with bHops: a rest is over this much before fHopRest, because an arrival is
                                     // noted up to one verdict late and the ask comes at the Hide's end
const float kChest = 96.f;           // about what the engine adds to a standing target actor's point (0.75 x 128)
const float kBody = 40.f, kBodyTop = 140.f;   // a man's body for OwnBodyInWay: its half width, its height

enum Pattern { kPatNone = -1, kPatRun = 0, kPatCreep = 1, kPatRound = 2, kPatWait = 3, kPatterns = 4 };
inline const char* PatternName(int p) {
	static const char* const names[] = { "Run", "Creep", "Round", "Wait" };
	return p >= 0 && p < kPatterns ? names[p] : "none";
}
// Version 46: what a K line of the doctrine table may say of its kind. A rule that gets none (null) uses its formula.
struct Doctrine {
	bool set;                // the line has the seven fields
	float weight[kPatterns];
	float flank, high;       // the chances of the two roles
	float patience;          // a factor on the hold's patience
};
enum Source { kSrcNone = 0, kSrcOwn = 1, kSrcComrade = 2, kSrcRing = 3, kSrcCover = 4, kSources = 5 };
inline const char* SourceName(int s) {
	static const char* const names[] = { "where he stands", "his unseen place", "a comrade's unseen place", "a ring point",
		"the engine's cover" };
	return s >= 0 && s < kSources ? names[s] : "?";
}

// Version 44: a place where a man stood while there was no line of sight between him and his target.
struct Unseen { float p[3]; const void* space; double t; };
const int kUnseenKept = 3;

// Version 44: the place the rule gave a held man, of this fight.
struct Place {
	int src;                 // Source; kSrcNone: none
	float p[3];
	unsigned target;         // the target it hides him from
	double givenAt, takenAt, reachedAt;   // below -1e8: not yet
	double lookedAt;         // the last view test of the place
	int hidden;              // its answer: 1 hidden, 0 seen, -1 none
	float failed[4][3];      // the points that failed, the oldest overwritten
	int tries;               // failed places of this fight
	double searchAt, noGroundAt;
};

struct In {
	bool scope;          // he is a melee man of the rule and his target, in his space, has a drawn gun
	float dist;          // to his controller's target
	bool aimed;          // the gun's direction is on him (version 42's "the gun points at him")
	bool sight;          // version 43: a line of sight between the two in the window (SightWindow); true without bHoldSight
	bool seen;           // version 48: a sight row with a line of sight in the window (Seen); false when no pairs are noted
	float sinceHit;      // seconds since the last hit that damaged him; below 0: none in this fight
	float sinceJoin;     // seconds since another melee man of his group was near the same target; below 0: none
	bool fireCover;
	float J;             // F10's judgement
	double t;
	float maxGap;        // the most one step adds to the held seconds (a menu stops the verdicts, not the clock)
	// version 44
	bool ground;         // he has a place of the ground rule that has not failed
	int pattern;         // his gang's Pattern; Run without bPatterns
	float noGround;      // seconds since a search found nothing (0 for a man the rule gave up on); below 0: none
	float sinceGo;       // seconds since his gang's go; below 0: none
	const Doctrine* doctrine;   // version 46: his kind's; null: the formulas
};

// Version 45: the shooter's role of this fight. The plugin's (kind) and the place the plugin gave for the flank, which a man
// with the engine's flank role gets too.
struct Role {
	int kind;                // RoleKind; kRoleNone: no role of the plugin's
	bool taken;              // his plan was Flank with a place
	double givenAt, at;      // the start, the last step
	float ran;               // seconds it ran, without a menu's time
	unsigned gun;            // the weapon form he got it with
	float startPos[3], startBearing;   // where he stood, and his bearing from the target
	int noPlan;              // roles of this fight without a Flank plan
	int end;                 // RoleEnd of the last one
	double endAt;            // below -1e8: none yet
	float endPos[3];
	bool drawn;              // a draw that did not pass was written down
	Place place;             // src a Shot; `tries` the places that failed
	float targetAt[3];       // where the target stood at the search
	double lineAt;           // the log's: the last line on a place, and its Shot
	int lineWas;
};

struct Man {
	int state, reason;
	double heldFor;      // held seconds of this fight
	double at;           // the last step
	double awayAt;       // while held: the first step at which the gun did not point at him; below 0: it points at him
	bool seenInHold;     // version 48: his target has seen him in this hold (In.seen at one of its verdicts)
	double rushAt;       // the last step at which a, b or c held
	int rushCause;       // Reason of that step
	float patience;      // of the last step in scope
	bool over;           // his patience is over
	// not of the rule: what main.cpp keeps for the range calls and the log
	bool people;         // at his last verdict: an NPC record of a kind with a mode, in high process, not a teammate
	float rangeCap;      // the last absolute maximum the range rule gave him; 0 none
	// version 43: his target at the last verdict, and when the detection update last asked for the pair, in either
	// direction: any row, and one with a line of sight; below -1e8 none (SightTarget, SightNote)
	unsigned target;
	double lookAt, seeAt;
	double placeLineAt;
	int placeWas;
	// version 44: his place, where he stood unseen (the newest first), his gang's pattern, the group of his last verdict,
	// and whether this step asks for the gang's go
	Place place;
	Unseen unseen[kUnseenKept];
	int pattern;
	const void* group;
	bool askGo;
	Role role;               // version 45
};
inline void PlaceEnd(Place& p) {   // the failed points, the tries and the search's time stay
	p.src = kSrcNone;
	p.p[0] = p.p[1] = p.p[2] = 0.f;
	p.target = 0;
	p.givenAt = p.takenAt = p.reachedAt = p.lookedAt = -1e9;
}
inline void PlaceReset(Place& p) {
	PlaceEnd(p);
	p.hidden = -1;
	for (auto& f : p.failed) f[0] = f[1] = f[2] = 1e9f;
	p.tries = 0;
	p.searchAt = p.noGroundAt = -1e9;
}
inline void UnseenClear(Unseen* list) {
	for (int i = 0; i < kUnseenKept; i++) {
		list[i].p[0] = list[i].p[1] = list[i].p[2] = 0.f;
		list[i].space = nullptr;
		list[i].t = -1e9;
	}
}
inline void RoleReset(Role& r) {
	r.kind = r.noPlan = r.end = r.lineWas = 0;
	r.taken = r.drawn = false;
	r.givenAt = r.at = r.endAt = r.lineAt = -1e9;
	r.ran = r.startBearing = 0.f;
	r.gun = 0;
	for (int i = 0; i < 3; i++) r.startPos[i] = r.endPos[i] = r.targetAt[i] = 0.f;
	PlaceReset(r.place);
}
inline void Reset(Man& m) {
	m.state = kNone;
	m.reason = kWhyScope;
	m.heldFor = 0.0;
	m.at = m.awayAt = -1.0;
	m.rushAt = m.placeLineAt = -1e9;
	m.rushCause = kWhyScope;
	m.patience = 0.f;
	m.over = m.people = m.seenInHold = false;
	m.rangeCap = 0.f;
	m.placeWas = -1;
	m.target = 0;
	m.lookAt = m.seeAt = -1e9;
	PlaceReset(m.place);
	UnseenClear(m.unseen);
	m.pattern = kPatNone;
	m.group = nullptr;
	m.askGo = false;
	RoleReset(m.role);
}

inline float Patience(float holdTime, float J, const Doctrine* d = nullptr) {
	return holdTime * (0.5f + (J < 0.f ? 0.f : J > 1.f ? 1.f : J)) * (d ? d->patience : 1.f);
}

// ---- version 43: the pair's line of sight
// His target of this verdict; another one starts the two times again.
inline void SightTarget(Man& m, unsigned target) {
	if (m.target == target) return;
	m.target = target;
	m.lookAt = m.seeAt = -1e9;
	m.seenInHold = false;          // version 48: seen by the old target
	UnseenClear(m.unseen);         // version 44: unseen by the old target
}
inline void SightNote(Man& m, bool los, double t) {
	m.lookAt = t;
	if (los) m.seeAt = t;
}
// Seconds since one of the two times; -1 for none.
inline float Since(double at, double t) { return at < -1e8 ? -1.f : t > at ? float(t - at) : 0.f; }
// Whether the aim test may take the pair as seen: a row with a line of sight came in the window, or no row at all (the
// detection update does not ask every pair, and then the direction alone decides, as in version 42).
inline bool SightWindow(float sinceRow, float sinceSeen, float window) {
	if (sinceRow < 0.f || sinceRow > window) return true;
	return sinceSeen >= 0.f && sinceSeen <= window;
}
// Version 48: a sight row with a line of sight came in the window. Unlike SightWindow it does not take a pair without a row.
inline bool Seen(float sinceSeen, float window) { return sinceSeen >= 0.f && sinceSeen <= window; }

// One verdict's step; true when the state changed. The first rule that matches wins.
inline bool Step(Man& m, const In& in, const Cfg& c) {
	const int before = m.state;
	const bool wasHeld = before == kHeld;
	m.askGo = false;
	if (wasHeld && in.t > m.at) {
		double gap = in.t - m.at;
		m.heldFor += gap < double(in.maxGap) ? gap : double(in.maxGap);
	}
	m.at = in.t;
	auto set = [&](int state, int reason) {
		m.state = state;
		m.reason = reason;
		if (state != kHeld) { m.awayAt = -1.0; m.seenInHold = false; }
		else if (in.seen) m.seenInHold = true;
		return state != before;
	};
	if (!in.scope) return set(kNone, kWhyScope);
	m.patience = Patience(c.holdTime, in.J, in.doctrine);
	if (m.over || m.heldFor >= double(m.patience)) {
		m.askGo = !m.over && in.pattern == kPatWait;   // version 44: one man's patience ends, the gang goes
		m.over = true;
		return set(kFree, kWhyPatience);
	}
	const int cause = in.dist <= c.rush ? kWhyNear : in.sinceHit >= 0.f && in.sinceHit <= float(kRushTime) ? kWhyHit :
		in.sinceJoin >= 0.f && in.sinceJoin <= float(kRushTime) && in.dist <= c.join ? kWhyJoins : kWhyScope;
	if (cause != kWhyScope) {
		m.rushAt = in.t;
		m.rushCause = cause;
		m.askGo = in.pattern == kPatWait && cause != kWhyJoins;
		return set(kRush, cause);
	}
	// version 44: the go lasts kRushTime by itself, so it is no cause of "he rushes on"
	if (in.sinceGo >= 0.f && in.sinceGo <= float(kRushTime) && in.dist <= c.join) return set(kRush, kWhyGo);
	if (in.t - m.rushAt <= kRushTime) return set(kRush, kWhyRushOn);
	if (in.fireCover) return set(kFree, kWhyFireCover);
	if (!wasHeld && in.dist <= c.rush * kStartFactor) return set(kFree, kWhyClose);
	// version 44: the ambush holds him in its band whatever the gun does, while the ground gives him a place
	if (in.pattern == kPatWait && in.dist <= c.waitNear && in.dist > c.rush * kStartFactor &&
		!(in.noGround >= 0.f && in.noGround < float(kNoGroundTime))) {
		m.awayAt = -1.0;
		return set(kHeld, kWhyAmbush);
	}
	// version 50: a gang that keeps to hidden ground holds a man who was seen, wherever the gun points, and out of sight at the
	// place of such a hold; with no ground near him the aim's rule below is all there is
	const bool keeps = in.pattern == kPatCreep || in.pattern == kPatRound || in.pattern == kPatWait;
	if (c.holdSeen && keeps && !(in.noGround >= 0.f && in.noGround < float(kNoGroundWide)) &&
		(in.seen || (wasHeld && in.ground && m.seenInHold))) {
		m.awayAt = -1.0;
		return set(kHeld, in.seen ? kWhySeen : kWhyHidden);
	}
	if (wasHeld && m.reason == kWhySeen && !in.aimed) return set(kFree, kWhyMovesOn);   // no gun was on him, so no wait for it
	// version 43: at once, the window was the wait. Version 44: not a man with a place; version 48: and only one who was seen in
	// this hold, so a man held by the direction alone is free at the next verdict, place or not
	const bool hides = in.ground && m.seenInHold;
	if (in.aimed && !in.sight && !hides) return set(kFree, kWhyUnseen);
	if (in.aimed) {
		m.awayAt = -1.0;
		return set(kHeld, in.sight ? kWhyPointed : kWhyHidden);
	}
	if (!wasHeld) return set(kFree, kWhyMovesOn);
	if (m.awayAt < 0.0) m.awayAt = in.t;
	if (in.t - m.awayAt < double(c.lookAway)) return set(kHeld, kWhyWaits);
	return set(kFree, kWhyMovesOn);
}

// The player's gun points at a man: his bearing from the player lies within `viewDeg` of the look heading.
inline bool PointedAt(const float* player, const float* man, float heading, float viewDeg) {
	const float dx = man[0] - player[0], dy = man[1] - player[1];
	if (dx * dx + dy * dy < 1.f) return true;
	const float pi = 3.14159265f;
	float d = std::fmod(std::atan2(dx, dy) - heading, 2.f * pi);
	if (d > pi) d -= 2.f * pi;
	if (d < -pi) d += 2.f * pi;
	return std::fabs(d) <= viewDeg * pi / 180.f;
}

// The groups' rush stamps, by the engine's group pointer: which melee man was within fMeleeRush of which target, and when.
struct Stamp { const void* group; unsigned ref, target; double t; };
inline void StampNote(Stamp* list, int n, const void* group, unsigned ref, unsigned target, double t) {
	Stamp* slot = &list[0];
	for (int i = 0; i < n; i++) {
		if (list[i].group == group && list[i].ref == ref) { slot = &list[i]; break; }
		if (list[i].t < slot->t) slot = &list[i];
	}
	slot->group = group;
	slot->ref = ref;
	slot->target = target;
	slot->t = t;
}
// Seconds since another man than `ref` of this group was near this target; -1 for none.
inline float StampSince(const Stamp* list, int n, const void* group, unsigned ref, unsigned target, double t) {
	float best = -1.f;
	for (int i = 0; i < n; i++) {
		const Stamp& s = list[i];
		if (!s.group || s.group != group || s.ref == ref || s.target != target || t < s.t) continue;
		const float age = float(t - s.t);
		if (best < 0.f || age < best) best = age;
	}
	return best;
}
inline void StampClear(Stamp* list, int n) {
	for (int i = 0; i < n; i++) { list[i].group = nullptr; list[i].ref = list[i].target = 0; list[i].t = -1e9; }
}

// ---- version 44: the ground ("What goes in before the play, decided", item 5). Nothing here casts a ray: main.cpp asks the
// engine for the view tests and the heights.

const float kPi = 3.14159265f;
inline float Wrap(float a) {
	a = std::fmod(a, 2.f * kPi);
	return a > kPi ? a - 2.f * kPi : a < -kPi ? a + 2.f * kPi : a;
}
inline float Bearing(const float* from, const float* to) { return std::atan2(to[0] - from[0], to[1] - from[1]); }
inline float Apart(const float* a, const float* b) {
	const float x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2];
	return std::sqrt(x * x + y * y + z * z);
}

// The side a man goes round a target, +1 clockwise or -1, by his reference: always the same, and mixed within a gang whose
// references follow one another.
inline float SideOf(unsigned ref) { return (ref * 2654435761u) >> 31 ? 1.f : -1.f; }

// What a search looks for: a first place, or the hop of one of the two patterns that hop.
enum Look { kLookFirst = 0, kLookCreep = 1, kLookRound = 2 };
inline const char* LookName(int l) { return l == kLookCreep ? "a Creep hop" : l == kLookRound ? "a Round hop" : "a first place"; }

// The bearing of the ring's first direction from the man: away from the target, toward it, or toward it turned 90 degrees
// to his side (clockwise round the target is a turn to the left of the way to it).
inline float FirstBearing(int look, const float* man, const float* target, float side) {
	const float to = Bearing(man, target);
	return look == kLookFirst ? to + kPi : look == kLookRound ? to - side * kPi / 2.f : to;
}
// The ring's point i (0 to 23), x and y: the near circle first, and in each circle the first bearing, then 45, 90 and 135
// degrees to each side of it, then 180. So the points come in the order of their distance over the ground.
inline void RingPoint(int i, const float* centre, float first, float limit, float* xy) {
	static const float factor[kRingFactors] = { 0.25f, 0.5f, 0.9f };
	static const float turn[kRingDirections] = { 0.f, 45.f, -45.f, 90.f, -90.f, 135.f, -135.f, 180.f };
	const float a = first + turn[i % kRingDirections] * kPi / 180.f, r = limit * factor[i / kRingDirections];
	xy[0] = centre[0] + r * std::sin(a);
	xy[1] = centre[1] + r * std::cos(a);
}

// Degrees a point lies round the target from the man, positive toward his side.
inline float SideGain(const float* man, const float* target, const float* point, float side) {
	return Wrap(Bearing(target, point) - Bearing(target, man)) * side * 180.f / kPi;
}
// Whether a point is of the kind the search looks for.
inline bool PointFits(int look, const float* man, const float* target, const float* point, float side, const Cfg& c) {
	const float way = Apart(man, point);
	if (look == kLookFirst) return way <= c.groundMax && std::fabs(point[2] - man[2]) <= kClimb;
	const float now = Apart(man, target), then = Apart(point, target);
	if (way > c.hopMax || then <= c.rush) return false;
	return look == kLookCreep ? now - then >= c.hopGain : SideGain(man, target, point, side) >= c.sideGain && then <= now + 100.f;
}

// The man's own body stands between the target's eyes and his head at the point: the view test without a target actor
// would stop at him.
inline bool OwnBodyInWay(const float* target, const float* man, const float* point, float head) {
	const float dx = point[0] - target[0], dy = point[1] - target[1], len2 = dx * dx + dy * dy;
	if (len2 < 1.f) return false;
	const float k = ((man[0] - target[0]) * dx + (man[1] - target[1]) * dy) / len2;
	if (k <= 0.f || k >= 1.f) return false;
	const float ox = target[0] + k * dx - man[0], oy = target[1] + k * dy - man[1];
	if (ox * ox + oy * oy > kBody * kBody) return false;
	const float eye = target[2] + kChest, z = eye + k * (point[2] + head - eye);
	return z >= man[2] - kBody && z <= man[2] + kBodyTop;
}

// The unseen places: the newest first; one within kUnseenApart of the new place gives way to it, and the oldest falls out.
inline void UnseenNote(Unseen* list, const float* p, const void* space, double t) {
	int gone = kUnseenKept - 1;
	for (int i = 0; i < kUnseenKept; i++)
		if (list[i].t > -1e8 && list[i].space == space && Apart(list[i].p, p) < kUnseenApart) { gone = i; break; }
	for (int i = gone; i > 0; i--) list[i] = list[i - 1];
	list[0].p[0] = p[0]; list[0].p[1] = p[1]; list[0].p[2] = p[2];
	list[0].space = space;
	list[0].t = t;
}

// ---- the man's place
inline bool GaveUp(const Place& p) { return p.tries >= kTries; }
inline bool NearFailed(const Place& p, const float* at) {
	const int n = p.tries < 4 ? p.tries : 4;
	for (int i = 0; i < n; i++) if (Apart(p.failed[i], at) <= kFailedNear) return true;
	return false;
}
inline void PlaceGive(Place& p, int src, const float* at, unsigned target, double t) {
	PlaceEnd(p);
	p.src = src;
	p.p[0] = at[0]; p.p[1] = at[1]; p.p[2] = at[2];
	p.target = target;
	p.givenAt = t;
	p.hidden = src == kSrcCover ? -1 : 1;
	if (src != kSrcCover) p.lookedAt = t;
}
inline void PlaceFail(Place& p) {
	float* f = p.failed[p.tries % 4];
	f[0] = p.p[0]; f[1] = p.p[1]; f[2] = p.p[2];
	p.tries++;
	PlaceEnd(p);
}
enum PlaceEvent { kPlaceSame = 0, kPlaceTaken = 1, kPlaceArrived = 2, kPlaceFailed = 3, kPlaceSeen = 4 };
// The place at an ask or a verdict: `goal` 1 his plan hides him, 0 another plan or none, -1 not read (an ask: the plan is
// always the one that asks, so it neither takes nor fails a place); `way` his distance from the place; `seeAt` the pair's last row with a line of sight. At most
// one change a call, the ends first.
inline int PlaceStep(Place& p, int goal, float way, double seeAt, double t) {
	if (p.src == kSrcNone) return kPlaceSame;
	const bool taken = p.takenAt > -1e8, there = p.reachedAt > -1e8;
	if (there && seeAt > p.reachedAt + kSettle) { p.hidden = 0; PlaceEnd(p); return kPlaceSeen; }
	if (!taken) {
		if (goal == 1 && t - p.givenAt >= kTakeAfter) { p.takenAt = t; return kPlaceTaken; }
		if (goal == 0 && t - p.givenAt > kTakeTime) { PlaceFail(p); return kPlaceFailed; }
	}
	if (!there && way <= kArrived) { p.reachedAt = t; return kPlaceArrived; }
	return kPlaceSame;
}
// A view test of the place is due: a man on his way to a point of the plugin's.
inline bool LookDue(const Place& p, double t) {
	return p.src != kSrcNone && p.src != kSrcCover && p.reachedAt < -1e8 && t - p.lookedAt >= kLookGap;
}
// Its answer; true when it ends the place.
inline bool PlaceLooked(Place& p, bool hidden, double t) {
	p.lookedAt = t;
	p.hidden = hidden ? 1 : 0;
	if (hidden) return false;
	PlaceEnd(p);
	return true;
}
inline bool SearchDue(const Place& p, double t) { return !GaveUp(p) && t - p.searchAt >= kSearchGap; }
// The hop of a pattern at this distance from the target, kLookFirst for none: for HopDue, and for the handler that gives a
// hopping man's Hide its rest. Version 48: a Round man beyond the Round's reach hops as Creep.
inline int HopLook(int pattern, float dist, const Cfg& c) {
	if (pattern == kPatCreep || (pattern == kPatWait && dist > c.waitNear)) return kLookCreep;
	return pattern != kPatRound ? kLookFirst : dist > c.roundReach ? kLookCreep : kLookRound;
}
// The largest distance from the target, in steps of 10 units from 6,000 down, at which one of the ring's points is a Round hop
// on flat ground; 0 for none.
inline float RoundReach(const Cfg& c) {
	const float target[3] = { 0.f, 0.f, 0.f };
	for (int d = 6000; d > 0; d -= 10) {
		const float man[3] = { 0.f, float(d), 0.f }, first = FirstBearing(kLookRound, man, target, 1.f);
		for (int i = 0; i < kRingPoints; i++) {
			float p[3] = { 0.f, 0.f, 0.f };
			RingPoint(i, man, first, c.hopMax, p);
			if (PointFits(kLookRound, man, target, p, 1.f, c)) return float(d);
		}
	}
	return 0.f;
}
// The hop a man at his place is due, kLookFirst for none.
inline int HopDue(const Place& p, int pattern, float dist, const Cfg& c, double t) {
	const double rest = double(c.hopRest) - (c.hops ? kRestSlack : 0.0);
	if (p.src == kSrcNone || p.reachedAt < -1e8 || t - p.reachedAt < rest || !SearchDue(p, t)) return kLookFirst;
	return HopLook(pattern, dist, c);
}
// In.noGround for the step.
inline float NoGround(const Place& p, double t) { return GaveUp(p) ? 0.f : Since(p.noGroundAt, t); }

// ---- the patterns (item 5 f): one per group and target
inline void PatternWeights(float J, float* w, const Doctrine* d = nullptr) {
	if (d) {                       // version 46
		for (int i = 0; i < kPatterns; i++) w[i] = d->weight[i];
		return;
	}
	J = J < 0.f ? 0.f : J > 1.f ? 1.f : J;
	w[kPatRun] = 1.f - J;
	w[kPatCreep] = 0.5f + 0.5f * J;
	w[kPatRound] = 0.25f + J;
	w[kPatWait] = 0.5f;
}
inline int PatternDraw(const float* w, double u) {   // u from 0 to 1
	const double sum = double(w[0]) + w[1] + w[2] + w[3];
	double at = 0.0;
	for (int i = 0; i < kPatterns - 1; i++) {
		at += w[i];
		if (u * sum < at) return i;
	}
	return kPatWait;
}
struct Gang { const void* group; unsigned target; int pattern; double usedAt, goAt; };
inline void GangClear(Gang* list, int n) {
	for (int i = 0; i < n; i++) { list[i].group = nullptr; list[i].target = 0; list[i].pattern = kPatNone; list[i].usedAt = list[i].goAt = -1e9; }
}
// The gang's entry against this target, used now; null when it has none or was not used for kPatternTime.
inline Gang* GangFind(Gang* list, int n, const void* group, unsigned target, double t) {
	for (int i = 0; i < n; i++) {
		Gang& g = list[i];
		if (!group || g.group != group || g.target != target) continue;
		if (t - g.usedAt > kPatternTime) return nullptr;
		g.usedAt = t;
		return &g;
	}
	return nullptr;
}
inline Gang* GangNote(Gang* list, int n, const void* group, unsigned target, int pattern, double t) {
	Gang* slot = &list[0];
	for (int i = 0; i < n; i++) {
		if (list[i].group == group && list[i].target == target) { slot = &list[i]; break; }
		if (list[i].usedAt < slot->usedAt) slot = &list[i];
	}
	slot->group = group;
	slot->target = target;
	slot->pattern = pattern;
	slot->usedAt = t;
	slot->goAt = -1e9;
	return slot;
}
// The gang goes in together, and runs for the rest of the fight.
inline void GangGo(Gang& g, double t) { g.goAt = t; g.pattern = kPatRun; }

// ---- version 45: the shooter's place ("What goes in before the play, decided", item 6). The numbers that are not keys:
const float kSideTurn[3] = { 70.f, 100.f, 45.f };   // degrees round the target, to his side first, then to the other
const int kSidePoints = 6;
const float kSideShare = 0.8f, kSideLeast = 600.f;  // of his closing distance; the least distance of a side point
const float kFarOut = 1.3f;            // bFlankShort: beyond this times his closing distance
const float kHighFar = 1500.f;         // high ground lies at least this far from the target,
const float kHighOver = 100.f;         // and this much above where he stands
const int kHighTests = 6;
const double kRoleAgain = 30.0;        // no new role this long after the last one,
const float kRoleMoved = 500.f;        // unless he has moved this far since
const float kRoleThere = 200.f;        // of his place: the role is done
const float kRoleNear = 384.f;         // an enemy this near ends it (the engine's rule for its own roles)
const double kRolePlan = 3.0;          // no Flank plan with a place by then: the role ends
const int kRoleTries = 2;              // roles without a plan, then none in this fight
const float kTargetMoved = 600.f;      // a place is kept while the target is within this of where he stood

enum RoleKind { kRoleNone = 0, kRoleFlank = 1, kRoleHigh = 2 };
inline const char* RoleName(int k) {
	return k == kRoleFlank ? "the flank for a short gun" : k == kRoleHigh ? "high ground for a rifle" : "none";
}
enum RoleEndWhy { kRoleEndArrived = 0, kRoleEndNear = 1, kRoleEndTime = 2, kRoleEndGun = 3, kRoleEndNoPlan = 4,
	kRoleEndNoPlace = 5, kRoleEndStrategy = 6, kRoleEndScope = 7, kRoleEnds = 8 };
inline const char* RoleEndName(int e) {
	static const char* const names[kRoleEnds] = { "he is at his place", "an enemy is near", "fRoleTime is over",
		"he holds another weapon", "no Flank plan", "no high ground with a view", "his group runs a strategy of the engine's",
		"the rule does not take him now (his verdict, or no target in his space)" };
	return e >= 0 && e < kRoleEnds ? names[e] : "?";
}
enum Shot { kShotNone = 0, kShotSide = 1, kShotHigh = 2, kShotEngine = 3 };   // Role.place.src

inline bool RifleType(int type) { return type >= 5 && type <= 7; }
inline float Closing(float recordMax, const Cfg& c) { return recordMax * c.rangeClose; }
// A side point's distance from the target.
inline float SideDistance(float dist, float recordMax, const Cfg& c) {
	const float want = kSideShare * Closing(recordMax, c), d = dist < want ? dist : want;
	return d < kSideLeast ? kSideLeast : d;
}
// Degrees round the target of side point i, positive toward his side.
inline float SideTurn(int i) { return i < 3 ? kSideTurn[i] : -kSideTurn[i - 3]; }
// Side point i (0 to 5), x and y.
inline void SidePoint(int i, const float* man, const float* target, float d, float side, float* xy) {
	const float a = Bearing(target, man) + SideTurn(i) * side * kPi / 180.f;
	xy[0] = target[0] + d * std::sin(a);
	xy[1] = target[1] + d * std::cos(a);
}
// Version 50: the first test a point of high ground does not pass, for the search's line.
enum HighWhy { kHighOk = 0, kHighUnderTarget = 1, kHighUnderHim = 2, kHighNear = 3, kHighBeyond = 4, kHighWhys = 5 };
inline int HighTest(const float* point, const float* man, const float* target, float recordMax, const Cfg& c) {
	const float d = Apart(point, target);
	return !(point[2] >= target[2] + c.highMin) ? kHighUnderTarget : !(point[2] >= man[2] + kHighOver) ? kHighUnderHim :
		!(d >= kHighFar) ? kHighNear : !(d <= Closing(recordMax, c)) ? kHighBeyond : kHighOk;
}
inline bool HighFits(const float* point, const float* man, const float* target, float recordMax, const Cfg& c) {
	return HighTest(point, man, target, recordMax, c) == kHighOk;
}
// The up to kHighTests highest of n points, the highest first; the earlier one of two as high. Their indexes; the count back.
inline int HighPick(const float (*points)[3], int n, int* out) {
	int found = 0;
	for (int i = 0; i < n; i++) {
		int at = found;
		while (at > 0 && points[out[at - 1]][2] < points[i][2]) at--;
		if (at >= kHighTests) continue;
		for (int k = found < kHighTests ? found : kHighTests - 1; k > at; k--) out[k] = out[k - 1];
		out[at] = i;
		if (found < kHighTests) found++;
	}
	return found;
}

struct RoleIn {
	bool scope;              // of the rule (people, an NPC of a kind with a mode, high process), a verdict to fight, a living
	                         // target in his space
	bool strategy;           // his group runs a strategy of the engine's
	int engineRole;          // the engine's role of his, 0 without a strategy
	int type;                // his weapon; `gun` its form, 0 when it is no gun
	unsigned gun;
	float recordMax, dist;   // the weapon's; to his target
	float nearest;           // to the nearest of his target and his group's; below 0: none
	int others;              // living men of his group beside him who are in the fight
	bool outdoors;
	bool heights;            // the terrain's height can be asked
	bool goalFlank;          // his plan's goal
	float pos[3], target[3];
	float J;
	double u;                // his draw of this fight, 0 to 1
	double t;
	float maxGap;            // the most one step adds to `ran`
	const Doctrine* doctrine;   // version 46: his kind's; null: the formulas
};
inline float RoleChance(int kind, float J, const Doctrine* d = nullptr) {
	if (d) return kind == kRoleFlank ? d->flank : kind == kRoleHigh ? d->high : 0.f;   // version 46
	J = J < 0.f ? 0.f : J > 1.f ? 1.f : J;
	return kind == kRoleFlank ? 0.3f + 0.5f * J : kind == kRoleHigh ? 0.2f + 0.6f * J : 0.f;
}
// The role he may get now, before the draw.
inline int MayRole(const Role& r, const RoleIn& in, const Cfg& c) {
	if (r.kind != kRoleNone || !in.scope || in.strategy || in.engineRole || !in.gun || !GunType(in.type) || !(in.recordMax > 0.f))
		return kRoleNone;
	if (r.noPlan >= kRoleTries || GaveUp(r.place) || (in.nearest >= 0.f && in.nearest <= kRoleNear)) return kRoleNone;
	if (r.endAt > -1e8 && in.t - r.endAt < kRoleAgain && Apart(in.pos, r.endPos) < kRoleMoved) return kRoleNone;
	if (c.flankPlace && c.flankShort && in.recordMax <= c.shortGun)
		return in.others >= 1 && in.dist > kFarOut * Closing(in.recordMax, c) && in.dist <= c.flankFar ? kRoleFlank : kRoleNone;
	if (c.highGround && RifleType(in.type) && in.recordMax >= c.longGun && in.outdoors && in.heights) return kRoleHigh;
	return kRoleNone;
}
inline void RoleGive(Role& r, int kind, const RoleIn& in) {
	r.kind = kind;
	r.taken = false;
	r.givenAt = r.at = in.t;
	r.ran = 0.f;
	r.gun = in.gun;
	for (int i = 0; i < 3; i++) r.startPos[i] = in.pos[i];
	r.startBearing = Bearing(in.target, in.pos);
	r.lineAt = -1e9;
	PlaceEnd(r.place);
}
inline void RoleStop(Role& r, int why, const float* pos, double t) {
	r.kind = kRoleNone;
	r.end = why;
	r.endAt = t;
	if (why == kRoleEndNoPlan) r.noPlan++;
	for (int i = 0; i < 3; i++) r.endPos[i] = pos[i];
	PlaceEnd(r.place);
}
// One verdict's step for the place and a role that runs: true when the role ended (r.end). `event` is the place's change
// (PlaceEvent). A man with the engine's flank role has a place and no role of the plugin's.
inline bool RoleStep(Role& r, const RoleIn& in, const Cfg& c, int& event) {
	event = kPlaceSame;
	if (r.kind == kRoleNone && in.engineRole != kRoleFlank) { PlaceEnd(r.place); return false; }
	event = PlaceStep(r.place, in.goalFlank ? 1 : 0, Apart(in.pos, r.place.p), -1e9, in.t);
	if (r.kind == kRoleNone) return false;
	if (in.t > r.at) {
		const float gap = float(in.t - r.at);
		r.ran += gap < in.maxGap ? gap : in.maxGap;
	}
	r.at = in.t;
	if (event == kPlaceTaken) r.taken = true;
	auto stop = [&](int why) { RoleStop(r, why, in.pos, in.t); return true; };
	if (in.gun != r.gun) return stop(kRoleEndGun);
	if (!in.scope) return stop(kRoleEndScope);
	if (in.strategy) return stop(kRoleEndStrategy);
	if (in.nearest >= 0.f && in.nearest <= kRoleNear) return stop(kRoleEndNear);
	if (r.place.src != kShotNone && Apart(in.pos, r.place.p) <= kRoleThere) return stop(kRoleEndArrived);
	if (r.ran >= c.roleTime) return stop(kRoleEndTime);
	if (event == kPlaceFailed || (!r.taken && r.place.src == kShotNone && in.t - r.givenAt > kRolePlan)) return stop(kRoleEndNoPlan);
	return false;
}
// The point of an earlier ask stands: the same target, near where he stood.
inline bool ShotStands(const Role& r, int src, unsigned target, const float* targetPos) {
	return r.place.src == src && r.place.target == target && Apart(r.targetAt, targetPos) <= kTargetMoved;
}

// ---- the far shot (item 5 of the design)

struct Range { float min, max, absolute; };
// The engine's three values cut by the weapon's record maximum. False (and nothing changed) for a weapon that is no gun or
// has no maximum.
inline bool RangeCut(int type, float recordMax, float close, float fire, Range& r) {
	if (!GunType(type) || !(recordMax > 0.f)) return false;
	if (r.max > recordMax * close) r.max = recordMax * close;
	if (r.absolute > recordMax * fire) r.absolute = recordMax * fire;
	if (r.min > 0.5f * r.max) r.min = 0.5f * r.max;
	return true;
}

} // namespace tac
