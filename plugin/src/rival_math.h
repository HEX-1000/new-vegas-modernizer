// F7 (version 34; version 35: a man with an enable parent, docs/feature-plan.md, F7, "Version 35, to build"): rivals
// (docs/feature-plan.md, F7, "The design" and "Version 34, to build"). The pure parts: the table
// (NVCombat_Rivals.txt, written by tools/f7_table.py), the candidate's rules, getting away, the rival slots and their
// names, the days, the player's trail and the return's point, the weapon, the texts, the hunt's ticks, the ends, the
// leftovers and the co-save record. No game access here; plugin/test/test_math.cpp tests these, plugin/test/test_stub.cpp
// the plugin's use of them through the DLL.
#pragma once

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace rival {

// The plugin's load index for a plugin's file name (case is ignored), or -1 when it is not loaded (as f10::ModIndexFn).
typedef int (*ModIndexFn)(const char* name, void* context);

const int kBandLen = 16, kWordLen = 24, kNameLen = 24, kTextLen = 160;
const int kMaxBands = 48, kMaxNames = 1024, kMaxWeapons = 64, kMaxLines = 64;   // version 47: 16 and 256 before
const int kSlots = 8;            // rival records ([Rival] iMax is at most this)
const int kCandidates = 8;       // men who gave way, watched until they get away (the oldest gives way to a new one)
const int kLeftovers = 24;       // references to put away once they are found (version 47; 16 before)
const int kPartyMax = 6;         // the rival and up to five escorts (version 47; 4 before)
const float kSideStep = 120.f;   // version 47: members who share a trail point stand this far apart
const int kTrailMax = 64;        // the player's trail
const float kTrailStep = 400.f;  // units between two trail points
const float kTrailJump = 2000.f; // a move of more than this in one frame is a door, fast travel or a console move
const int kRankTop = 3;          // the table's ranks are 1 to 3
const float kHurtShare = 0.6f;   // a man whose health share was under this when he got away is hurt
const double kTravelEvery = 10.0, kEngageEvery = 5.0, kHuntLogEvery = 10.0, kLineAfter = 4.0;

// ---- the table

// Version 41: kTxtGone, the original who stayed in the world is found dead before the return (F11, "After version 40's take,
// decided", item 4).
enum TextKey { kTxtEscape = 0, kTxtReturn, kTxtReturnParty, kTxtReturnAgain, kTxtReturnAgainParty, kTxtAgain, kTxtDead,
	kTxtGone, kTextCount };
inline const char* TextKeyName(int k) {
	static const char* const names[] = { "escape", "return", "return_party", "return_again", "return_again_party", "again",
		"dead", "gone" };
	return k >= 0 && k < kTextCount ? names[k] : "?";
}
inline int TextKeyOf(const char* s) {
	for (int k = 0; k < kTextCount; k++)
		if (!strcmp(s, TextKeyName(k))) return k;
	return -1;
}

struct EBase { unsigned key; int band; };                 // key: the form ID as the game has it (load index on top)
// Version 47: `faction`, the band's class (f; g, a gang, without it): it picks the party's size.
struct Band { char id[kBandLen]; char word[kWordLen]; bool faction; };
struct Name { int band; int sex; char text[kNameLen]; };  // sex 0 m, 1 f
struct Weapon { bool melee; int rank; unsigned weapon, list; };   // list 0 for melee: the weapon alone is added
struct Line { int rank; bool hurt; char text[kTextLen]; };

struct Table {
	int version = 0;
	EBase* bases = nullptr;      // sorted by key
	int baseCount = 0;
	Band bands[kMaxBands];
	int bandCount = 0;
	Name names[kMaxNames];
	int nameCount = 0;
	Weapon weapons[kMaxWeapons];
	int weaponCount = 0;
	char texts[kTextCount][kTextLen];
	bool haveText[kTextCount] = {};
	Line lines[kMaxLines];
	int lineCount = 0;
	// what the parse met
	int total = 0, badLines = 0, unknownPlugin = 0;
	char firstBad[96] = "";
	char firstUnknownPlugin[96] = "";
};

inline void FreeTable(Table& t) {
	free(t.bases);
	t.bases = nullptr;
	t.baseCount = t.bandCount = t.nameCount = t.weaponCount = t.lineCount = 0;
	t.version = 0;
	for (bool& h : t.haveText) h = false;
	t.total = t.badLines = t.unknownPlugin = 0;
	t.firstBad[0] = t.firstUnknownPlugin[0] = 0;
}

inline int BandIndex(const Table& t, const char* id) {
	for (int i = 0; i < t.bandCount; i++)
		if (!strcmp(t.bands[i].id, id)) return i;
	return -1;
}

// Version 47: a band beyond version 41's six gang bands. Such a band works only with the on-sight test ([Rival] bOnSight).
inline bool WiderBand(const char* id) {
	static const char* const first[] = { "pg", "fiend", "jackal", "viper", "raider", "scorpion" };
	for (const char* f : first)
		if (!strcmp(id, f)) return false;
	return true;
}

inline int CompareE(const void* a, const void* b) {
	unsigned x = static_cast<const EBase*>(a)->key, y = static_cast<const EBase*>(b)->key;
	return x < y ? -1 : x > y ? 1 : 0;
}
inline const EBase* FindE(const Table& t, unsigned key) {
	int lo = 0, hi = t.baseCount - 1;
	while (key && lo <= hi) {
		int mid = (lo + hi) / 2;
		if (t.bases[mid].key == key) return &t.bases[mid];
		if (t.bases[mid].key < key) lo = mid + 1;
		else hi = mid - 1;
	}
	return nullptr;
}

// Splits a line at tabs, in place; returns the field count (at most `max`). The last field keeps any further tabs.
inline int SplitTabs(char* line, char** fields, int max) {
	int n = 0;
	char* p = line;
	while (n < max) {
		fields[n++] = p;
		if (n == max) break;
		char* tab = strchr(p, '\t');
		if (!tab) break;
		*tab = 0;
		p = tab + 1;
	}
	return n;
}

struct Resolver {
	ModIndexFn fn;
	void* context;
	char cachedName[128];
	int cachedIndex;
	// the form ID as the game has it, or 0 when the plugin is not loaded (counted)
	unsigned Key(Table& t, const char* plugin, unsigned local) {
		int index;
		if (cachedName[0] && !_stricmp(cachedName, plugin)) index = cachedIndex;
		else {
			index = fn ? fn(plugin, context) : -1;
			strncpy_s(cachedName, sizeof(cachedName), plugin, _TRUNCATE);
			cachedIndex = index;
		}
		if (index < 0 || index > 0xFE) {
			if (!t.unknownPlugin++) strncpy_s(t.firstUnknownPlugin, sizeof(t.firstUnknownPlugin), plugin, _TRUNCATE);
			return 0;
		}
		return (unsigned(index) << 24) | local;
	}
};

inline bool HexId(const char* s, unsigned& out) {
	char* e;
	unsigned long v = strtoul(s, &e, 16);
	if (e == s || *e || v > 0xFFFFFF) return false;
	out = unsigned(v);
	return true;
}
inline void NoteBad(Table& t, const char* line) {
	if (!t.badLines++) strncpy_s(t.firstBad, sizeof(t.firstBad), line, _TRUNCATE);
}

// Parses the table (tools/f7_table.py writes it; its head says the format). A B line must come before the E and N lines
// of its band. A line of a plugin that is not loaded is left out (counted: a W line whose weapon or list is not loaded
// is left out whole). Returns true when the version is 1 and at least one E line was kept. `text` holds len + 1 bytes
// and is changed (fields are cut in place).
inline bool ParseTable(char* text, size_t len, ModIndexFn modIndex, void* context, Table& t) {
	FreeTable(t);
	int cap = 0;
	for (size_t i = 0; i < len; i++)
		if ((i == 0 || text[i - 1] == '\n') && text[i] == 'E') cap++;
	t.bases = static_cast<EBase*>(malloc(sizeof(EBase) * (cap ? cap : 1)));
	if (!t.bases) return false;
	Resolver r = { modIndex, context, "", -1 };
	size_t pos = 0;
	while (pos < len) {
		size_t end = pos;
		while (end < len && text[end] != '\n') end++;
		text[end] = 0;                 // the buffer holds len + 1 bytes
		char* line = text + pos;
		size_t n = end - pos;
		pos = end + 1;
		if (n && line[n - 1] == '\r') line[--n] = 0;
		if (!n || line[0] == ';') continue;
		t.total++;
		char copy[96];
		strncpy_s(copy, sizeof(copy), line, _TRUNCATE);
		char* f[8];
		int count = SplitTabs(line, f, 8);
		char type = f[0][0];
		if (f[0][1] != 0) { NoteBad(t, copy); continue; }
		if (type == 'V') {
			if (count < 2) { NoteBad(t, copy); continue; }
			t.version = atoi(f[1]);
		} else if (type == 'B') {
			bool faction = count >= 4 && !strcmp(f[3], "f");   // version 47: the class, g without the field
			if (count < 3 || t.bandCount >= kMaxBands || !f[1][0] || BandIndex(t, f[1]) >= 0 ||
				(count >= 4 && !faction && strcmp(f[3], "g"))) { NoteBad(t, copy); continue; }
			Band& b = t.bands[t.bandCount++];
			strncpy_s(b.id, sizeof(b.id), f[1], _TRUNCATE);
			strncpy_s(b.word, sizeof(b.word), f[2], _TRUNCATE);
			b.faction = faction;
		} else if (type == 'E') {
			unsigned local;
			int band = count >= 4 ? BandIndex(t, f[3]) : -1;
			if (count < 4 || !HexId(f[2], local) || band < 0) { NoteBad(t, copy); continue; }
			unsigned key = r.Key(t, f[1], local);
			if (!key) continue;
			t.bases[t.baseCount].key = key;
			t.bases[t.baseCount].band = band;
			t.baseCount++;
		} else if (type == 'N') {
			int band = count >= 4 ? BandIndex(t, f[1]) : -1;
			bool sexOk = count >= 4 && (!strcmp(f[2], "m") || !strcmp(f[2], "f"));
			if (count < 4 || band < 0 || !sexOk || !f[3][0] || t.nameCount >= kMaxNames) { NoteBad(t, copy); continue; }
			Name& nm = t.names[t.nameCount++];
			nm.band = band;
			nm.sex = f[2][0] == 'f' ? 1 : 0;
			strncpy_s(nm.text, sizeof(nm.text), f[3], _TRUNCATE);
		} else if (type == 'W') {
			unsigned wl, ll = 0;
			int rank = count >= 3 ? atoi(f[2]) : 0;
			bool melee = count >= 2 && !strcmp(f[1], "m");
			bool clsOk = count >= 2 && (melee || !strcmp(f[1], "g"));
			bool listOk = count >= 7 && (melee ? !strcmp(f[5], "-") && !strcmp(f[6], "-") : HexId(f[6], ll));
			if (count < 7 || !clsOk || rank < 1 || rank > kRankTop || !HexId(f[4], wl) || !listOk ||
				t.weaponCount >= kMaxWeapons) { NoteBad(t, copy); continue; }
			unsigned weapon = r.Key(t, f[3], wl);
			unsigned list = melee ? 0u : r.Key(t, f[5], ll);
			if (!weapon || (!melee && !list)) continue;
			Weapon& w = t.weapons[t.weaponCount++];
			w.melee = melee;
			w.rank = rank;
			w.weapon = weapon;
			w.list = list;
		} else if (type == 'T') {
			int k = count >= 3 ? TextKeyOf(f[1]) : -1;
			if (k < 0 || !f[2][0]) { NoteBad(t, copy); continue; }
			strncpy_s(t.texts[k], sizeof(t.texts[k]), f[2], _TRUNCATE);
			t.haveText[k] = true;
		} else if (type == 'Q') {
			int rank = count >= 4 ? atoi(f[1]) : 0;
			bool hurt = count >= 4 && !strcmp(f[2], "hurt");
			bool condOk = count >= 4 && (hurt || !strcmp(f[2], "any"));
			if (count < 4 || rank < 1 || rank > kRankTop || !condOk || !f[3][0] || t.lineCount >= kMaxLines) {
				NoteBad(t, copy);
				continue;
			}
			Line& l = t.lines[t.lineCount++];
			l.rank = rank;
			l.hurt = hurt;
			strncpy_s(l.text, sizeof(l.text), f[3], _TRUNCATE);
		} else NoteBad(t, copy);
	}
	qsort(t.bases, size_t(t.baseCount), sizeof(EBase), CompareE);
	return t.version == 1 && t.baseCount > 0;
}

// ---- the draws: everything picked "by his seed" comes from one hash, salted by what is picked

inline unsigned Hash(unsigned x) {
	x ^= x >> 16;
	x *= 0x7FEB352Du;
	x ^= x >> 15;
	x *= 0x846CA68Bu;
	x ^= x >> 16;
	return x;
}
// A man's seed: his reference ID and the game day (whole days) he got away on.
inline unsigned SeedOf(unsigned ref, double day) {
	return Hash(ref ^ Hash(unsigned(int(std::floor(day))) + 0x9E3779B9u));
}
inline float Unit(unsigned seed, unsigned salt) { return float(Hash(seed ^ Hash(salt)) >> 8) / 16777216.f; }   // 0 to 1
inline int Pick(unsigned seed, unsigned salt, int n) { return n > 0 ? int(Hash(seed ^ Hash(salt)) % unsigned(n)) : -1; }
enum Salt { kSaltName = 1, kSaltDue = 0x100, kSaltWeapon = 0x200, kSaltLine = 0x300, kSaltEscort = 0x400 };

// ---- the settings ([Rival]; config.h reads them, docs/feature-plan.md, F7, "The design", item 13)

struct Cfg {
	bool on = false;               // bOn
	bool log = false;              // bLog
	int max = 3;                   // iMax: rivals at a time (at most kSlots)
	int rankMax = 3;               // iRankMax: from this rank on he makes his last stand
	float returnDaysMin = 2.f, returnDaysMax = 4.f;   // fReturnDaysMin, fReturnDaysMax: game days until he is due
	float retryDays = 0.5f;        // fRetryDays: a failed or withdrawn return comes again after this
	float forgetDays = 30.f;       // fForgetDays: days after the due day without a return, then the record ends
	float gapDays = 1.f;           // fGapDays: days between two returns of any rival
	float territory = 0.f;         // fTerritory: above 0 the player must be within this of the rival's ground
	float candidateTime = 600.f;   // fCandidateTime: seconds a candidate is watched
	float awayQuiet = 30.f;        // fAwayQuiet: seconds without the player among any group's targets
	float awayNear = 1500.f, awayFar = 6000.f;        // fAwayNear, fAwayFar
	float viewAngle = 75.f;        // fViewAngle: degrees off the look heading from which a place is out of view
	float spawnMin = 3500.f, spawnMax = 7000.f;       // fSpawnMin, fSpawnMax: the return's point from the player
	float clearRadius = 3000.f;    // fClearRadius: no other living actor this near the player; 0 off
	int escorts[kRankTop] = { 2, 3, 3 };              // iEscorts1 to iEscorts3: a gang's band (1, 2, 3 until version 46)
	int escortsFaction[kRankTop] = { 4, 5, 5 };       // version 47: iEscortsFaction1 to iEscortsFaction3
	bool onSight = false;          // version 47: bOnSight: only a man who would attack the player on sight becomes a rival
	float partyOrder = 1800.f;     // fPartyOrder: the StartCombat order's window for the party
	int approach = 1;              // iApproach: 1 TravelToRef then StartCombat within fEngage; 0 StartCombat at once
	float engage = 2200.f;         // fEngage
	float taunt = 1500.f;          // fTaunt
	float lostTime = 180.f;        // fLostTime
	float lostDistance = 15000.f;  // fLostDistance
	bool noteEscape = true;        // bNoteEscape: the escape message
	float messageSeconds = 5.f;    // fMessageSeconds
	float debugReturnSeconds = 0.f;   // fDebugReturnSeconds (takes only)
	int debugMake = 0;             // iDebugMake (takes only)
	// version 35 (F7, "A man with an enable parent, decided"): bParented. 1: a man whose reference has an enable state
	// parent can become a rival; his original is not put away and stays in the world. 0: such a man cannot become one.
	bool parented = true;
	// version 49 (F13, "After the long play, decided", items 4 and 5). bParentedAway 1 (it needs bParented 1): the original
	// of such a man is put away by the engine's disable list and held away while his record lives. bParentWorld 1: a rival
	// returns also in a parent of the worldspace he got away in.
	bool parentedAway = false, parentWorld = false;
};

// ---- the candidate (the design's items 2 and 3)

struct CandIn {
	bool npc, alive, teammate;      // an NPC, alive, a teammate of the player
	bool targetPlayer, targetTeammate;   // his controller's target
	bool hasE;                      // the base F10 took his kind from has an E line
	bool parented;                  // version 35: his reference has an enable state parent
};
// He can be a rival at all, whatever his target: what decides whether he is kept for iDebugMake. `parentedOk`: bParented.
inline bool CanBeRival(const CandIn& c, bool parentedOk) {
	return c.npc && c.alive && !c.teammate && c.hasE && (parentedOk || !c.parented);
}
inline bool CanBeCandidate(const CandIn& c, bool parentedOk) {
	return CanBeRival(c, parentedOk) && (c.targetPlayer || c.targetTeammate);
}

// ---- on sight (version 47; docs/feature-plan.md, F7, "Version 47, to build: the wider rivals", step 2, and
// reference/wildcard/f7/onsight/reads.md): the last rule of the game's own test (0x8B06D0), the man's aggression against
// what his factions say about the player's. Left out on purpose: the player's crimes against him, the faction's flag "the
// player is an enemy" that a hit sets, and the present fight. So a friendly faction's man the player hit gives no.

enum Relation { kNeutral = 0, kEnemy = 1, kAlly = 2, kFriend = 3 };
inline const char* RelationName(int r) {
	static const char* const names[] = { "neutral", "enemy", "ally", "friend" };
	return r >= 0 && r <= 3 ? names[r] : "?";
}
// Adds one faction pair's entry to what the pairs before it gave (0x8B8740). An ally's entry is the last word.
inline int RelationAdd(int before, int entry) {
	if (before == kNeutral) return entry;
	if (before == kEnemy) return entry ? entry : before;
	return entry == kAlly ? entry : before;
}
inline bool AttacksOnSight(int aggression, int relation) {
	if (aggression >= 3) return true;
	if (aggression == 2) return relation == kNeutral || relation == kEnemy;
	return aggression == 1 && relation == kEnemy;
}
enum Sight { kSightNone = 0, kSightNo = 1, kSightYes = 2 };   // the answer for a man in one fight; none: not asked yet

struct Candidate {
	unsigned ref;                   // 0: a free place
	unsigned base;                  // the E base
	int band, sex;
	bool melee;                     // the weapon in his hand was a melee weapon (types 0 to 2; none counts as a gun)
	float health;                   // his health share
	double t;                       // the plugin's clock when he was noted
	float pos[3];
	unsigned space;                 // the form ID of his space (an interior cell or a worldspace)
	bool interior;
	float home[3];
	unsigned homeSpace;             // 0: no home
	bool debugAway;                 // iDebugMake 2: he gets away at once and is put away in view
	unsigned parent;                // version 35: his enable state parent's form ID; 0 none
};
inline Candidate* CandidateFind(Candidate* list, int n, unsigned ref) {
	for (int i = 0; i < n; i++)
		if (ref && list[i].ref == ref) return &list[i];
	return nullptr;
}
// Notes a candidate: his own place again, else a free one, else the oldest's.
inline Candidate* CandidateNote(Candidate* list, int n, const Candidate& c) {
	Candidate* slot = CandidateFind(list, n, c.ref);
	for (int i = 0; i < n && !slot; i++)
		if (!list[i].ref) slot = &list[i];
	if (!slot) {
		slot = &list[0];
		for (int i = 1; i < n; i++)
			if (list[i].t < slot->t) slot = &list[i];
	}
	*slot = c;
	return slot;
}
inline int CandidateCount(const Candidate* list, int n) {
	int k = 0;
	for (int i = 0; i < n; i++) k += list[i].ref ? 1 : 0;
	return k;
}

// ---- getting away (item 4)

inline float Dist(const float* a, const float* b) {
	float dx = a[0] - b[0], dy = a[1] - b[1], dz = a[2] - b[2];
	return std::sqrt(dx * dx + dy * dy + dz * dz);
}
inline float WrapPi(float a) {
	const float pi = 3.14159265f;
	while (a > pi) a -= 2.f * pi;
	while (a < -pi) a += 2.f * pi;
	return a;
}
// A place is out of view when the direction to it is more than `angleDeg` off the look heading (radians, clockwise
// from north, +y); height and walls are not counted. A place where the eye stands is in view.
inline bool OutOfView(const float* eye, float lookHeading, const float* p, float angleDeg) {
	float dx = p[0] - eye[0], dy = p[1] - eye[1];
	if (dx == 0.f && dy == 0.f) return false;
	float off = WrapPi(std::atan2(dx, dy) - lookHeading);
	return std::fabs(off) > angleDeg * 3.14159265f / 180.f;
}

// Version 40: kAwayEscape, the fourth way, only for the man whose rival's escape runs (f10_math.h, EscapeGotAway); AwayCheck
// keeps its three ways for every candidate.
enum Away { kStay = 0, kAwayGone = 1, kAwaySpace = 2, kAwayFar = 3, kAwayQuiet = 4, kAwayDead = 5, kAwayDebug = 6,
	kAwayEscape = 7 };
inline const char* AwayName(int a) {
	static const char* const names[] = { "not yet", "not in memory", "in another space than the player",
		"farther than fAwayFar", "out of view, beyond fAwayNear, the fight quiet", "dead", "debug",
		"out of view, beyond fEscapeAway (a rival's escape)" };
	return a >= 0 && a <= 7 ? names[a] : "?";
}
struct AwayIn { bool inMemory, dead, sameSpace, quiet, outOfView; float dist; };
// The candidate got away (kAwayGone to kAwayQuiet), is dead (kAwayDead: the candidate ends), or not yet (kStay).
inline int AwayCheck(const AwayIn& a, float near_, float far_) {
	if (!a.inMemory) return kAwayGone;
	if (a.dead) return kAwayDead;
	if (!a.sameSpace) return kAwaySpace;
	if (a.dist > far_) return kAwayFar;
	if (a.quiet && a.dist > near_ && a.outOfView) return kAwayQuiet;
	return kStay;
}
// A man may be put away (disabled) now: he is in memory and alive (the caller's test), in another space than the player,
// farther than fAwayFar or out of view, and no dialogue menu is open.
inline bool PutAwayNow(bool sameSpace, float dist, bool outOfView, bool dialog, float far_) {
	return !dialog && (!sameSpace || dist > far_ || outOfView);
}

// ---- the rival slots (items 4, 5 and 9), saved

enum SlotState { kFree = 0, kAway = 1, kOut = 2 };
inline const char* SlotStateName(int s) { return s == kFree ? "free" : s == kAway ? "away" : s == kOut ? "out" : "?"; }
// kPutStays (version 35; version 34 wrote 3 as "refused"): the original is not put away and stays in the world, because
// his reference has an enable state parent or the engine refused Disable.
// kPutHeld (version 49): an original with an enable state parent, put away by the engine's disable list and held away while
// the record lives. While something has switched it on again it is treated as one that stays (Stays). Version 48 and older
// ones do not understand a record that holds a 4 and read no rival from it.
enum PutState { kPutNone = 0, kPutPending = 1, kPutDone = 2, kPutStays = 3, kPutHeld = 4 };
inline bool Stays(int put) { return put == kPutStays || put == kPutHeld; }
struct Slot {
	int state;
	char name[kNameLen];
	unsigned base;                  // the E base
	char band[kBandLen];            // the band's id (the table's index may change between two sessions)
	int sex;
	bool melee, hurt;
	int returns;                    // his rank after his last return
	unsigned seed;
	double awayDay, dueDay;         // GameDaysPassed when he last got away; when he is due
	unsigned world;                 // the worldspace he returns in; 0 until the player stands in an exterior
	float ground[3];
	bool haveGround;
	unsigned original;              // the reference to put away (the original, or himself after he got away again)
	int put;                        // PutState of `original` (kPutStays: it stays in the world)
	unsigned party[kPartyMax];      // while out: the rival first, then his escorts
	int partyCount;
	bool messageShown, lineShown;
	double dueReal;                 // fDebugReturnSeconds: the plugin's clock at which he is due; 0 none. Not saved.
	bool putNow;                    // iDebugMake 2: the original is put away also in view. Not saved.
};
struct Store {
	Slot slots[kSlots];
	double lastReturnDay;           // GameDaysPassed at the last return of any rival
	unsigned left[kLeftovers];
	int leftCount;
};
inline void SlotClear(Slot& s) { memset(&s, 0, sizeof(s)); }
inline void StoreClear(Store& st) {
	memset(&st, 0, sizeof(st));
	st.lastReturnDay = -1e9;
}
inline int ActiveRivals(const Store& st) {
	int n = 0;
	for (const Slot& s : st.slots) n += s.state != kFree ? 1 : 0;
	return n;
}
inline int FreeSlot(const Store& st, int max) {
	int lim = max < kSlots ? max : kSlots;
	if (ActiveRivals(st) >= lim) return -1;
	for (int i = 0; i < kSlots; i++)
		if (st.slots[i].state == kFree) return i;
	return -1;
}
inline bool PartyOut(const Store& st) {
	for (const Slot& s : st.slots)
		if (s.state == kOut) return true;
	return false;
}
// The slot whose party (out) holds `ref`, with his place in it (0 the rival); -1 none.
inline int SlotOfMember(const Store& st, unsigned ref, int& member) {
	member = -1;
	for (int i = 0; ref && i < kSlots; i++) {
		const Slot& s = st.slots[i];
		if (s.state != kOut) continue;
		for (int k = 0; k < s.partyCount; k++)
			if (s.party[k] == ref) { member = k; return i; }
	}
	return -1;
}

// ---- leftovers (item 9)

// Adds a reference; true when the list was full and its oldest was dropped for it.
inline bool LeftAdd(Store& st, unsigned ref) {
	if (!ref) return false;
	for (int i = 0; i < st.leftCount; i++)
		if (st.left[i] == ref) return false;
	bool dropped = false;
	if (st.leftCount >= kLeftovers) {
		memmove(&st.left[0], &st.left[1], sizeof(unsigned) * (kLeftovers - 1));
		st.leftCount = kLeftovers - 1;
		dropped = true;
	}
	st.left[st.leftCount++] = ref;
	return dropped;
}
inline bool LeftRemove(Store& st, unsigned ref) {
	for (int i = 0; i < st.leftCount; i++) {
		if (st.left[i] != ref) continue;
		memmove(&st.left[i], &st.left[i + 1], sizeof(unsigned) * (st.leftCount - i - 1));
		st.leftCount--;
		return true;
	}
	return false;
}
enum LeftAct { kLeftWait = 0, kLeftDrop = 1, kLeftPutAway = 2 };
// One leftover's second: not in memory waits; found dead is dropped; found alive is put away when the player's fight is
// quiet and he is in another space, farther than fAwayFar or out of view.
inline int LeftCheck(bool inMemory, bool dead, bool quiet, bool sameSpace, float dist, bool outOfView, float far_) {
	if (!inMemory) return kLeftWait;
	if (dead) return kLeftDrop;
	if (quiet && (!sameSpace || dist > far_ || outOfView)) return kLeftPutAway;
	return kLeftWait;
}

// ---- the name (item 4)

inline bool NameUsed(const Store& st, const char* name, int skip) {
	for (int i = 0; i < kSlots; i++)
		if (i != skip && st.slots[i].state != kFree && !_stricmp(st.slots[i].name, name)) return true;
	return false;
}
// A name of his band and sex that no living rival has, picked by his seed; else any of his band no living rival has; else
// any of his band and sex; -1 when the band has no name at all.
inline int PickName(const Table& t, int band, int sex, unsigned seed, const Store& st, int skip) {
	int idx[kMaxNames];
	for (int pass = 0; pass < 3; pass++) {
		int n = 0;
		for (int i = 0; i < t.nameCount; i++) {
			const Name& nm = t.names[i];
			if (nm.band != band) continue;
			if (pass != 1 && nm.sex != sex) continue;
			if (pass != 2 && NameUsed(st, nm.text, skip)) continue;
			idx[n++] = i;
		}
		if (n) return idx[Pick(seed, kSaltName, n)];
	}
	return -1;
}

// ---- the days (item 5)

inline double DueDay(double day, unsigned seed, int returns, float lo, float hi) {
	if (hi < lo) hi = lo;
	return day + double(lo) + double(Unit(seed, kSaltDue + unsigned(returns))) * double(hi - lo);
}
inline double DueReal(double now, float debugSeconds) { return debugSeconds > 0.f ? now + double(debugSeconds) : 0.0; }
inline bool IsDue(const Slot& s, double day, double now, const Cfg& c) {
	if (s.state != kAway) return false;
	if (c.debugReturnSeconds > 0.f && s.dueReal > 0.0 && now >= s.dueReal) return true;
	return day >= s.dueDay;
}
inline bool Forgotten(const Slot& s, double day, float forgetDays) {
	return s.state == kAway && day > s.dueDay + double(forgetDays);
}

// He got away: a free slot (the caller found it) becomes his record. `name` is the picked name. `world`: his
// worldspace's form ID (0 for an interior: the first exterior worldspace the player stands in afterwards).
// `listAway` (version 49): bParentedAway works, so an original with an enable parent is put away too.
inline void Escape(Slot& s, const Candidate& c, const char* bandId, const char* name, double day, double now,
	unsigned world, const Cfg& cfg, bool listAway = false) {
	SlotClear(s);
	s.state = kAway;
	strncpy_s(s.name, sizeof(s.name), name, _TRUNCATE);
	s.base = c.base;
	strncpy_s(s.band, sizeof(s.band), bandId, _TRUNCATE);
	s.sex = c.sex;
	s.melee = c.melee;
	s.hurt = c.health < kHurtShare;
	s.returns = 0;
	s.seed = SeedOf(c.ref, day);
	s.awayDay = day;
	s.dueDay = DueDay(day, s.seed, 0, cfg.returnDaysMin, cfg.returnDaysMax);
	s.dueReal = DueReal(now, cfg.debugReturnSeconds);
	s.world = world;
	// his ground: his home when it lies in his worldspace, else where he gave way (an exterior), else where the player
	// comes out (NoteWorld)
	if (world && c.homeSpace == world) { memcpy(s.ground, c.home, sizeof(s.ground)); s.haveGround = true; }
	else if (world && !c.interior) { memcpy(s.ground, c.pos, sizeof(s.ground)); s.haveGround = true; }
	s.original = c.ref;
	s.put = c.parent && !listAway ? kPutStays : kPutPending;   // version 35: a man with an enable parent stays in the world
}
// Version 35: the slot of a living record (away or out) whose original stays in the world and is `ref`; -1 none.
inline int StaysOriginal(const Store& st, unsigned ref) {
	for (int i = 0; ref && i < kSlots; i++) {
		const Slot& s = st.slots[i];
		if ((s.state == kAway || s.state == kOut) && Stays(s.put) && s.original == ref) return i;
	}
	return -1;
}
// Version 35: a record whose original stays ends when that original is found dying or dead (life state 1 or 2) before
// the return. Not IsDead's "not 0": the watch lasts days, and other states are not death.
inline bool StayEnds(const Slot& s, bool inMemory, unsigned lifeState) {
	return s.state == kAway && Stays(s.put) && s.original && inMemory && (lifeState == 1 || lifeState == 2);
}
// Version 35: the living records whose original stays in the world (for the load's line).
inline int StayingCount(const Store& st) {
	int n = 0;
	for (const Slot& s : st.slots) n += s.state != kFree && Stays(s.put) && s.original ? 1 : 0;
	return n;
}
// Version 49: those of them that are held away (kPutHeld).
inline int HeldCount(const Store& st) {
	int n = 0;
	for (const Slot& s : st.slots) n += s.state != kFree && s.put == kPutHeld && s.original ? 1 : 0;
	return n;
}
// Version 49: the hold of one slot's original, not saved. At most kHoldPuts put-aways of one original in kHoldTime seconds:
// something that switches him on again and again wins.
const int kHoldPuts = 5;
const double kHoldTime = 600.0;
struct Hold {
	unsigned ref;                   // the original the rest is about
	double at[kHoldPuts];           // the last put-aways' times, the oldest first
	int puts;
	bool read;                      // his bit was read in this game (false after a load, until he is found in memory)
	bool back;                      // he was found switched on, and the line about it is written
};
inline void HoldFor(Hold& h, unsigned ref) {
	if (h.ref == ref) return;
	memset(&h, 0, sizeof(h));
	h.ref = ref;
}
// He is to be put away at `t`: noted and true, or false when that is one too many (the hold is given up).
inline bool HoldPut(Hold& h, unsigned ref, double t) {
	HoldFor(h, ref);
	if (h.puts == kHoldPuts) {
		if (t - h.at[0] <= kHoldTime) return false;
		for (int k = 1; k < kHoldPuts; k++) h.at[k - 1] = h.at[k];
		h.puts--;
	}
	h.at[h.puts++] = t;
	return true;
}
// A rival who gave way in an interior gets the first exterior worldspace the player stands in, and that place as ground.
inline bool NoteWorld(Slot& s, unsigned playerWorld, const float* pos) {
	if (s.state == kFree || s.world || !playerWorld) return false;
	s.world = playerWorld;
	if (!s.haveGround) { memcpy(s.ground, pos, sizeof(s.ground)); s.haveGround = true; }
	return true;
}

// ---- the worldspace he returns in (version 49)

const int kParentSteps = 4;
// The parents of a rival's worldspace, the nearest first; read from the game when his worldspace is set, not saved.
struct Parents { unsigned world; unsigned up[kParentSteps]; int n; };
// The player's worldspace is the rival's or, with `parents` (bParentWorld), one of its parents. Never one of its children.
inline bool WorldFits(unsigned world, unsigned playerWorld, const Parents* parents) {
	if (!world || !playerWorld) return false;
	if (playerWorld == world) return true;
	if (!parents || parents->world != world) return false;
	for (int k = 0; k < parents->n && k < kParentSteps; k++)
		if (parents->up[k] == playerWorld) return true;
	return false;
}

// ---- when he returns (item 6)

enum Wait { kGo = 0, kWaitParty, kWaitGap, kWaitWorld, kWaitTerritory, kWaitFight, kWaitMenu, kWaitControls, kWaitTrail,
	kWaitClear, kWaitNotDue };
inline const char* WaitName(int w) {
	static const char* const names[] = { "nothing", "a party out", "the gap since the last return", "the worldspace",
		"the territory", "the fight not quiet", "a menu", "the controls or a seat", "no trail point", "the place not clear",
		"his day" };
	return w >= 0 && w <= 10 ? names[w] : "?";
}
struct ReturnIn {
	bool partyOut;
	double day, lastReturnDay;
	bool exterior;
	unsigned playerWorld;
	float playerPos[3];
	bool quiet, menu, controls;     // controls: the player's controls are disabled or he is seated
	const Parents* parents;         // version 49: of the rival's worldspace; null with bParentWorld 0
};
// What a due rival waits for before the trail and the place are looked at (kGo: those two are next).
inline int ReturnWait(const Slot& s, const ReturnIn& in, const Cfg& c) {
	if (in.partyOut) return kWaitParty;
	if (c.debugReturnSeconds <= 0.f && in.day - in.lastReturnDay < double(c.gapDays)) return kWaitGap;
	if (!in.exterior || !WorldFits(s.world, in.playerWorld, in.parents)) return kWaitWorld;
	if (c.territory > 0.f && s.haveGround && Dist(in.playerPos, s.ground) > c.territory) return kWaitTerritory;
	if (!in.quiet) return kWaitFight;
	if (in.menu) return kWaitMenu;
	if (in.controls) return kWaitControls;
	return kGo;
}

// ---- the player's trail (item 6), not saved

struct Trail {
	float p[kTrailMax][3];
	int count, head;                // head: the newest point's index
	unsigned space;                 // the space the points lie in
	float last[3];                  // the player's place in the frame before
	bool haveLast;
};
inline void TrailClear(Trail& tr) {
	tr.count = tr.head = 0;
	tr.haveLast = false;
	tr.space = 0;
}
// The point `age` steps older than the newest (0 the newest); null beyond the trail.
inline const float* TrailAt(const Trail& tr, int age) {
	if (age < 0 || age >= tr.count) return nullptr;
	return tr.p[(tr.head - age + kTrailMax) % kTrailMax];
}
enum TrailEvent { kTrailKept = 0, kTrailAdded = 1, kTrailEmptied = 2 };
// One frame: emptied when the player's space changes, when he leaves the exterior, when he moves more than kTrailJump in
// one frame; a point is added while he is on the ground, kTrailStep or more from the newest point.
inline int TrailFrame(Trail& tr, const float* pos, unsigned space, bool exterior, bool onGround) {
	int ev = kTrailKept;
	if (!exterior || !space) {
		if (tr.count) ev = kTrailEmptied;
		TrailClear(tr);
		return ev;
	}
	if (tr.space != space || (tr.haveLast && Dist(pos, tr.last) > kTrailJump)) {
		if (tr.count) ev = kTrailEmptied;
		tr.count = tr.head = 0;
		tr.space = space;
	}
	memcpy(tr.last, pos, sizeof(tr.last));
	tr.haveLast = true;
	if (!onGround) return ev;
	if (tr.count && Dist(pos, TrailAt(tr, 0)) < kTrailStep) return ev;
	tr.head = tr.count ? (tr.head + 1) % kTrailMax : 0;
	memcpy(tr.p[tr.head], pos, sizeof(tr.p[tr.head]));
	if (tr.count < kTrailMax) tr.count++;
	return ev == kTrailEmptied ? kTrailEmptied : kTrailAdded;   // emptied, then its first new point
}
// The rival's point: the newest trail point between `lo` and `hi` from the player in a straight line and out of view;
// its age, or -1.
inline int PickPoint(const Trail& tr, const float* player, float look, float lo, float hi, float viewDeg) {
	for (int age = 0; age < tr.count; age++) {
		const float* p = TrailAt(tr, age);
		float d = Dist(player, p);
		if (d >= lo && d <= hi && OutOfView(player, look, p, viewDeg)) return age;
	}
	return -1;
}
// Version 47: escort i (0 first) takes the next older point after the rival's while the points stay between `lo` and `hi`
// from the player; when they run out, the escorts left share the last one, each kSideStep to the side of the one before
// (square to the line from the player). Nobody stands beyond `hi`: a place past it is pulled in on its line to the player.
inline void EscortPlace(const Trail& tr, int rivalAge, int i, const float* player, float lo, float hi, float* out) {
	int last = rivalAge, taken = 0;
	while (taken <= i) {
		const float* p = TrailAt(tr, last + 1);
		float d = p ? Dist(player, p) : -1.f;
		if (!p || d < lo || d > hi) break;
		last++;
		taken++;
	}
	const float* p = TrailAt(tr, last);
	memcpy(out, p, sizeof(float) * 3);
	if (taken > i) return;
	float side = kSideStep * float(i - taken + 1);
	float dx = p[0] - player[0], dy = p[1] - player[1], len = std::sqrt(dx * dx + dy * dy);
	if (len < 1.f) { dx = 0.f; dy = 1.f; len = 1.f; }
	out[0] += dy / len * side;
	out[1] -= dx / len * side;
	float d = Dist(player, out);
	if (d > hi)
		for (int k = 0; k < 3; k++) out[k] = player[k] + (out[k] - player[k]) * (hi - 1.f) / d;
}

// ---- the party (item 7)

inline int RankOf(int returns) { return returns < 1 ? 1 : returns > kRankTop ? kRankTop : returns; }
inline int EscortsFor(int returns, bool faction, const Cfg& c) {
	int n = (faction ? c.escortsFaction : c.escorts)[RankOf(returns) - 1];
	return n < 0 ? 0 : n > kPartyMax - 1 ? kPartyMax - 1 : n;
}
// One weapon of his class and rank, by his seed; a rank the table lacks takes the next lower one; -1 none.
inline int PickWeapon(const Table& t, bool melee, int returns, unsigned seed) {
	for (int rank = RankOf(returns); rank >= 1; rank--) {
		int idx[kMaxWeapons], n = 0;
		for (int i = 0; i < t.weaponCount; i++)
			if (t.weapons[i].melee == melee && t.weapons[i].rank == rank) idx[n++] = i;
		if (n) return idx[Pick(seed, kSaltWeapon + unsigned(returns), n)];
	}
	return -1;
}
// An escort's base: an E base of his band, picked by seed, not his own base when the band has another; 0 none.
inline unsigned PickEscortBase(const Table& t, int band, unsigned own, unsigned seed, int returns, int i) {
	int others = 0, all = 0;
	for (int k = 0; k < t.baseCount; k++) {
		if (t.bases[k].band != band) continue;
		all++;
		if (t.bases[k].key != own) others++;
	}
	bool skipOwn = others > 0;
	int n = skipOwn ? others : all;
	int want = Pick(seed, kSaltEscort + unsigned(returns) * 8u + unsigned(i), n);
	for (int k = 0; want >= 0 && k < t.baseCount; k++) {
		if (t.bases[k].band != band || (skipOwn && t.bases[k].key == own)) continue;
		if (want-- == 0) return t.bases[k].key;
	}
	return 0;
}
// His line: one Q line of his rank whose condition holds (a "hurt" line only for a man who was hurt), by seed; -1 none.
inline int PickLine(const Table& t, int returns, bool hurt, unsigned seed) {
	int rank = RankOf(returns), idx[kMaxLines], n = 0;
	for (int i = 0; i < t.lineCount; i++)
		if (t.lines[i].rank == rank && (!t.lines[i].hurt || hurt)) idx[n++] = i;
	return n ? idx[Pick(seed, kSaltLine + unsigned(returns), n)] : -1;
}

// ---- the texts (items 4, 8 and 9)

// {when}: "not long ago" under 0.75 game days, "a day ago" under 1.5, else "N days ago".
inline void WhenText(char* out, size_t size, double days) {
	if (days < 0.75) _snprintf_s(out, size, _TRUNCATE, "not long ago");
	else if (days < 1.5) _snprintf_s(out, size, _TRUNCATE, "a day ago");
	else _snprintf_s(out, size, _TRUNCATE, "%d days ago", int(days + 0.5));
}
// The return's text key: return, return_party, from rank 2 return_again, return_again_party.
inline int ReturnTextKey(int returns, int escorts) {
	if (returns >= 2) return escorts > 0 ? kTxtReturnAgainParty : kTxtReturnAgain;
	return escorts > 0 ? kTxtReturnParty : kTxtReturn;
}
// Replaces {name}, {kind} and {when}; any other brace is copied as it is.
inline void FormatText(char* out, size_t size, const char* tmpl, const char* name, const char* kind, const char* when) {
	size_t n = 0;
	if (!size) return;
	for (const char* p = tmpl; *p && n + 1 < size;) {
		const char* put = nullptr;
		size_t skip = 0;
		if (!strncmp(p, "{name}", 6)) { put = name; skip = 6; }
		else if (!strncmp(p, "{kind}", 6)) { put = kind; skip = 6; }
		else if (!strncmp(p, "{when}", 6)) { put = when; skip = 6; }
		if (put) {
			for (const char* q = put; *q && n + 1 < size; q++) out[n++] = *q;
			p += skip;
		} else out[n++] = *p++;
	}
	out[n] = 0;
}

// ---- the hunt (item 8)

struct Member { bool inMemory, alive, controller; float dist; };
// Runtime only, one per slot; emptied when a party is made and at a load.
struct PartyRun {
	double madeAt, messageAt, huntLogAt, lostSince;
	double travelAt[kPartyMax], engageAt[kPartyMax];
};
inline void RunReset(PartyRun& r, double t) {
	r.madeAt = t;
	r.messageAt = r.huntLogAt = -1e9;
	r.lostSince = -1.0;
	for (int i = 0; i < kPartyMax; i++) r.travelAt[i] = r.engageAt[i] = -1e9;
}
struct HuntOut { bool travel[kPartyMax], engage[kPartyMax]; bool message, line, logLine; };
// One second of an out party; m[0] is the rival. Sets the slot's message and line flags when they are shown.
inline HuntOut HuntTick(PartyRun& r, Slot& s, const Member* m, int n, double t, const Cfg& c) {
	HuntOut o;
	memset(&o, 0, sizeof(o));
	// iApproach 1: beyond fEngage TravelToRef every 10 s, within it StartCombat at most once in 5 s. iApproach 0: every
	// member gets StartCombat at the party's first tick and the engine's search brings him; after that, within fEngage,
	// as with 1.
	for (int i = 0; i < n && i < kPartyMax; i++) {
		if (!m[i].inMemory || !m[i].alive || m[i].controller) continue;
		bool first = r.engageAt[i] < -1e8 && r.travelAt[i] < -1e8;
		if (c.approach != 1 && first) { o.engage[i] = true; r.engageAt[i] = t; }
		else if (m[i].dist > c.engage) {
			if (c.approach == 1 && t - r.travelAt[i] >= kTravelEvery) { o.travel[i] = true; r.travelAt[i] = t; }
		} else if (t - r.engageAt[i] >= kEngageEvery) { o.engage[i] = true; r.engageAt[i] = t; }
	}
	const Member& rv = m[0];
	bool here = n > 0 && rv.inMemory && rv.alive;
	if (here && !s.messageShown && (rv.controller || rv.dist <= c.engage)) {
		o.message = true;
		s.messageShown = true;
		r.messageAt = t;
	}
	if (here && s.messageShown && !s.lineShown && rv.controller && rv.dist <= c.taunt && t - r.messageAt >= kLineAfter) {
		o.line = true;
		s.lineShown = true;
	}
	if (t - r.huntLogAt >= kHuntLogEvery) { o.logLine = true; r.huntLogAt = t; }
	return o;
}

// ---- how it ends (item 9)

// Lost: the player out of the party's worldspace exterior, farther than fLostDistance from the rival, or the rival not in
// memory, for fLostTime without a break. True when the party is to be withdrawn now.
inline bool LostTick(PartyRun& r, bool lostNow, double t, float lostTime) {
	if (!lostNow) { r.lostSince = -1.0; return false; }
	if (r.lostSince < 0.0) r.lostSince = t;
	return t - r.lostSince >= double(lostTime);
}
// The escorts (members 1 on) go to the leftovers; returns how many oldest leftovers were dropped for them.
inline int EscortsToLeftovers(Slot& s, Store& st) {
	int dropped = 0;
	for (int k = 1; k < s.partyCount; k++) dropped += LeftAdd(st, s.party[k]) ? 1 : 0;
	return dropped;
}
// He died: the record ends.
inline int RivalDied(Slot& s, Store& st) {
	int dropped = EscortsToLeftovers(s, st);
	SlotClear(s);
	return dropped;
}
// He got away again: away with a new due day; his reference is put away like an original; `returns` stays.
inline int AwayAgain(Slot& s, Store& st, double day, double now, const Cfg& c) {
	int dropped = EscortsToLeftovers(s, st);
	s.original = s.partyCount ? s.party[0] : 0;
	s.put = s.original ? kPutPending : kPutNone;
	s.state = kAway;
	s.awayDay = day;
	s.dueDay = DueDay(day, s.seed, s.returns, c.returnDaysMin, c.returnDaysMax);
	s.dueReal = DueReal(now, c.debugReturnSeconds);
	s.partyCount = 0;
	memset(s.party, 0, sizeof(s.party));
	s.messageShown = s.lineShown = false;
	return dropped;
}
// Withdrawn (lost): this return does not count; every member goes to the leftovers; due again after fRetryDays.
inline int Withdraw(Slot& s, Store& st, double day, double now, const Cfg& c) {
	int dropped = 0;
	for (int k = 0; k < s.partyCount; k++) dropped += LeftAdd(st, s.party[k]) ? 1 : 0;
	if (s.returns > 0) s.returns--;
	s.state = kAway;
	s.dueDay = day + double(c.retryDays);
	s.dueReal = DueReal(now, c.debugReturnSeconds);
	if (s.put != kPutHeld) {        // version 49: an original held away stays held, the record lives on
		s.original = 0;
		s.put = kPutNone;
	}
	s.partyCount = 0;
	memset(s.party, 0, sizeof(s.party));
	s.messageShown = s.lineShown = false;
	return dropped;
}
// A return that failed (the spawn): due again after fRetryDays.
inline void Retry(Slot& s, double day, double now, const Cfg& c) {
	s.dueDay = day + double(c.retryDays);
	s.dueReal = DueReal(now, c.debugReturnSeconds);
}
// The last stand: the rivals (members 0) of out parties whose rank is iRankMax or more; returns how many (at most n).
inline int LastStandRefs(const Store& st, int rankMax, unsigned* out, int n) {
	int k = 0;
	for (const Slot& s : st.slots)
		if (s.state == kOut && s.partyCount > 0 && s.returns >= rankMax && k < n) out[k++] = s.party[0];
	return k;
}

// ---- what turns the part off (item 10): the first cause that holds, or null when every part is there
// Version 38: the first 16 bytes of the game's form lookup (0x4839C0) are no cause. The plugin never calls that
// function; it walks the form map itself, and lookupPlayer is the walk's own test. The bytes the check asked for were
// Stewie's Tweaks' inline ([Inlines] bMisc 1), so the part was off in every game without it.
struct ReadyIn {
	bool console;          // the console interface is there
	unsigned consoleVersion;
	bool script, serialization, spawnCompiled, table, lookupPlayer;
};
inline const char* ReadyWhy(const ReadyIn& r) {
	if (!r.console) return "the console interface is missing";
	if (r.consoleVersion < 3) return "the console interface is older than version 3";
	if (!r.script) return "the script interface is missing";
	if (!r.serialization) return "the serialization interface is missing";
	if (!r.spawnCompiled) return "the spawn function did not compile";
	if (!r.table) return "the table is missing or has no base";
	if (!r.lookupPlayer) return "the form map does not give the player for form 0x14";
	return nullptr;
}
// Version 38: what the form lookup's first 16 bytes are, for the log only. lab: the run read in the `lab` image
// (Stewie's inline); engine: the game's own function (M2, bMisc 0).
inline const char* LookupKind(const unsigned char* at, const unsigned char* lab, const unsigned char* engine) {
	if (!memcmp(at, lab, 16)) return "as read in lab (Stewie's Tweaks' inline)";
	if (!memcmp(at, engine, 16)) return "the engine's own";
	return "other";
}

// ---- the co-save record (item 12): type NVRV. Version 1 (plugin versions 34 to 46): 4 party references per slot, 16
// leftovers. Version 2 (plugin version 47): 6 and 24. Both are read, 2 is written; an older plugin drops a version 2 record.

const unsigned kRecordType = ('N' << 24) | ('V' << 16) | ('R' << 8) | 'V';
const unsigned kRecordVersion = 2;
const int kPartyV1 = 4, kLeftoversV1 = 16;

struct Writer {
	unsigned char* p;
	size_t cap, n;
	bool ok;
	void Bytes(const void* v, size_t k) {
		if (n + k > cap) { ok = false; return; }
		memcpy(p + n, v, k);
		n += k;
	}
	void U8(unsigned v) { unsigned char b = static_cast<unsigned char>(v); Bytes(&b, 1); }
	void U32(unsigned v) { Bytes(&v, 4); }
	void F32(float v) { Bytes(&v, 4); }
	void F64(double v) { Bytes(&v, 8); }
};
struct Reader {
	const unsigned char* p;
	size_t len, n;
	bool ok;
	void Bytes(void* v, size_t k) {
		if (n + k > len) { ok = false; memset(v, 0, k); return; }
		memcpy(v, p + n, k);
		n += k;
	}
	unsigned U8() { unsigned char b = 0; Bytes(&b, 1); return b; }
	unsigned U32() { unsigned v = 0; Bytes(&v, 4); return v; }
	float F32() { float v = 0.f; Bytes(&v, 4); return v; }
	double F64() { double v = 0.0; Bytes(&v, 8); return v; }
};
// The record's size for version 2.
const size_t kSlotBytes = 1 + kNameLen + 4 + kBandLen + 1 + 1 + 1 + 4 + 4 + 8 + 8 + 4 + 12 + 1 + 4 + 1 + 1 + 4 * kPartyMax + 1 + 1;
const size_t kRecordBytes = 4 + kSlots * kSlotBytes + 8 + 4 + 4 * kLeftovers;

// Writes the store; returns the bytes written, 0 when `cap` is too small.
inline size_t Pack(const Store& st, unsigned char* buf, size_t cap) {
	Writer w = { buf, cap, 0, true };
	w.U32(kSlots);
	for (const Slot& s : st.slots) {
		w.U8(unsigned(s.state));
		w.Bytes(s.name, kNameLen);
		w.U32(s.base);
		w.Bytes(s.band, kBandLen);
		w.U8(unsigned(s.sex));
		w.U8(s.melee ? 1u : 0u);
		w.U8(s.hurt ? 1u : 0u);
		w.U32(unsigned(s.returns));
		w.U32(s.seed);
		w.F64(s.awayDay);
		w.F64(s.dueDay);
		w.U32(s.world);
		for (int k = 0; k < 3; k++) w.F32(s.ground[k]);
		w.U8(s.haveGround ? 1u : 0u);
		w.U32(s.original);
		w.U8(unsigned(s.put));
		w.U8(unsigned(s.partyCount));
		for (int k = 0; k < kPartyMax; k++) w.U32(s.party[k]);
		w.U8(s.messageShown ? 1u : 0u);
		w.U8(s.lineShown ? 1u : 0u);
	}
	w.F64(st.lastReturnDay);
	w.U32(unsigned(st.leftCount));
	for (int k = 0; k < kLeftovers; k++) w.U32(st.left[k]);
	return w.ok ? w.n : 0;
}

// Takes a form ID as stored in the save and gives it for the current load order; false when its plugin is not loaded.
typedef bool (*ResolveFn)(unsigned id, unsigned* out, void* context);
struct UnpackOut { bool ok; int rivals, dropped, leftovers, lostRefs; };
// Reads a record into the store (emptied first). A wrong version or a short record empties it and gives ok false. A
// rival whose base does not resolve is dropped (counted); a reference or worldspace that does not resolve becomes 0.
inline UnpackOut Unpack(Store& st, const unsigned char* buf, size_t len, unsigned version, ResolveFn resolve, void* ctx) {
	UnpackOut o = { false, 0, 0, 0, 0 };
	StoreClear(st);
	if (version != 1 && version != kRecordVersion) return o;
	const int party = version == 1 ? kPartyV1 : kPartyMax, leftovers = version == 1 ? kLeftoversV1 : kLeftovers;
	Reader r = { buf, len, 0, true };
	if (r.U32() != unsigned(kSlots)) return o;
	auto fix = [&](unsigned id) -> unsigned {
		if (!id) return 0;
		unsigned out = 0;
		if (resolve && !resolve(id, &out, ctx)) { o.lostRefs++; return 0; }
		return resolve ? out : id;
	};
	for (Slot& s : st.slots) {
		s.state = int(r.U8());
		r.Bytes(s.name, kNameLen);
		s.name[kNameLen - 1] = 0;
		s.base = r.U32();
		r.Bytes(s.band, kBandLen);
		s.band[kBandLen - 1] = 0;
		s.sex = int(r.U8());
		s.melee = r.U8() != 0;
		s.hurt = r.U8() != 0;
		s.returns = int(r.U32());
		s.seed = r.U32();
		s.awayDay = r.F64();
		s.dueDay = r.F64();
		s.world = r.U32();
		for (int k = 0; k < 3; k++) s.ground[k] = r.F32();
		s.haveGround = r.U8() != 0;
		s.original = r.U32();
		s.put = int(r.U8());
		s.partyCount = int(r.U8());
		for (int k = 0; k < party; k++) s.party[k] = r.U32();
		s.messageShown = r.U8() != 0;
		s.lineShown = r.U8() != 0;
		s.dueReal = 0.0;
		if (s.state < kFree || s.state > kOut || s.partyCount < 0 || s.partyCount > party || s.put < kPutNone ||
			s.put > kPutHeld) r.ok = false;
	}
	st.lastReturnDay = r.F64();
	st.leftCount = int(r.U32());
	for (int k = 0; k < leftovers; k++) st.left[k] = r.U32();
	if (st.leftCount < 0 || st.leftCount > leftovers) r.ok = false;
	if (!r.ok || r.n != len) { StoreClear(st); return o; }
	for (Slot& s : st.slots) {
		if (s.state == kFree) { SlotClear(s); continue; }
		unsigned base = 0;
		if (resolve && !resolve(s.base, &base, ctx)) { SlotClear(s); o.dropped++; continue; }
		if (resolve) s.base = base;
		s.world = fix(s.world);
		s.original = fix(s.original);
		if (!s.original && (s.put == kPutPending || s.put == kPutHeld)) s.put = kPutNone;
		int kept = 0;
		for (int k = 0; k < s.partyCount; k++) {
			unsigned id = fix(s.party[k]);
			if (id || k == 0) s.party[kept++] = id;   // the rival keeps his place 0, also as 0
		}
		for (int k = kept; k < kPartyMax; k++) s.party[k] = 0;
		s.partyCount = kept;
		o.rivals++;
	}
	int kept = 0;
	for (int k = 0; k < st.leftCount; k++) {
		unsigned id = fix(st.left[k]);
		if (id) st.left[kept++] = id;
	}
	for (int k = kept; k < kLeftovers; k++) st.left[k] = 0;
	st.leftCount = kept;
	o.leftovers = kept;
	o.ok = true;
	return o;
}

} // namespace rival
