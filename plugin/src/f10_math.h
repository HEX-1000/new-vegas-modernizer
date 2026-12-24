// F10 (version 30): the flight decision (docs/feature-plan.md, F10, "The design", "The design, changed", "The roster,
// step 2, done" and "Version 30, built"). The pure parts: the roster's table and its runtime key, the confidence rules,
// the draws, and the verdict. Version 33 ("The fight wishes, designed"): fNerveScale, fOwnHealth, bFledHolds and the
// fire hold. No game access here; plugin/test/test_math.cpp tests these, plugin/test/test_stub.cpp
// the hooks through the DLL.
#pragma once

#include <cmath>
#include <cstdlib>
#include <cstring>

#include "tactics_math.h"

namespace f10 {

// ---- the kinds and the base table (NVCombat_F10.txt, written by tools/f10_table.py)

// A kind's flight mode (F10, "The design, changed", item 2). kEntry is the roster's `by_entry`: a base whose kind is
// the kind of the entry its leveled list picks at spawn; it is never a verdict's mode.
enum Mode { kFull = 0, kReposition = 1, kNone = 2, kEntry = 3 };
inline const char* ModeName(int m) {
	static const char* const names[] = { "full", "reposition", "none", "entry" };
	return m >= 0 && m <= 3 ? names[m] : "?";
}
inline int ModeOf(const char* text) {
	if (!strcmp(text, "full")) return kFull;
	if (!strcmp(text, "reposition")) return kReposition;
	if (!strcmp(text, "none")) return kNone;
	if (!strcmp(text, "entry")) return kEntry;
	return -1;
}

const int kKindName = 32;
struct Kind { char name[kKindName]; int mode; float judgement, nerve, recover; tac::Doctrine doctrine; };   // doctrine: version 46

// A base's flags: a named line of the roster; its game confidence 4 is read as 3 (`as3`, the user's choice B with
// Claude's guard, F10, "The roster, step 2, done", item 6); it is guarded (it has a script of its own, or a quest,
// dialogue line, package, terminal or script names it or one of its placed references): an entry spawned through it
// is not read as 3 either.
enum BaseFlag { kNamed = 1, kAs3 = 2, kGuard = 4 };
// `key`: the form ID as the game has it (the plugin's load index in the top byte), after the names are resolved.
struct Base { unsigned key; unsigned short kind; unsigned char flags, pad; };

const int kMaxKinds = 160;
const int kCreatureTypes = 8;   // Animal, Mutated Animal, Mutated Insect, Abomination, Super Mutant, Feral Ghoul, Robot, Giant

struct Table {
	Kind kinds[kMaxKinds];
	int kindCount = 0;
	Base* bases = nullptr;       // sorted by key
	int baseCount = 0;
	Base* classes = nullptr;     // a class's form ID -> kind (flags unused); sorted
	int classCount = 0;
	int creatureType[kCreatureTypes];
	int npcDefault = -1, creatureDefault = -1;
	// what the parse met
	int lines = 0, badLines = 0, unknownPlugin = 0, unknownKind = 0;
	char firstBad[96] = "";
	char firstUnknownPlugin[96] = "";
};

inline void FreeTable(Table& t) {
	free(t.bases);
	free(t.classes);
	t.bases = t.classes = nullptr;
	t.baseCount = t.classCount = 0;
	t.kindCount = 0;
	t.npcDefault = t.creatureDefault = -1;
	for (int& k : t.creatureType) k = -1;
}

inline int KindIndex(const Table& t, const char* name) {
	for (int i = 0; i < t.kindCount; i++)
		if (!strcmp(t.kinds[i].name, name)) return i;
	return -1;
}

// The plugin's load index for a plugin's file name (case is ignored), or -1 when it is not loaded.
typedef int (*ModIndexFn)(const char* name, void* context);

inline int CompareBase(const void* a, const void* b) {
	unsigned x = static_cast<const Base*>(a)->key, y = static_cast<const Base*>(b)->key;
	return x < y ? -1 : x > y ? 1 : 0;
}

// Splits a line at tabs, in place; returns the field count (at most `max`).
inline int SplitTabs(char* line, char** fields, int max) {
	int n = 0;
	char* p = line;
	while (n < max) {
		fields[n++] = p;
		char* tab = strchr(p, '\t');
		if (!tab) break;
		*tab = 0;
		p = tab + 1;
	}
	return n;
}

// Version 46: one of a K line's last seven values: the whole field a number from lo to hi.
inline bool FieldIn(const char* text, double lo, double hi, float& out) {
	char* end;
	const double v = strtod(text, &end);
	out = float(v);
	return end != text && !*end && v >= lo && v <= hi;   // false for a NaN too
}
// Their seven fields: the weights of Run, Creep, Round and Wait, the flank's chance, high ground's, the patience's factor.
inline bool ReadDoctrine(char* const* f, tac::Doctrine& d) {
	double sum = 0.0;
	for (int i = 0; i < tac::kPatterns; i++) {
		if (!FieldIn(f[i], 0.0, 1e9, d.weight[i])) return false;
		sum += d.weight[i];
	}
	d.set = sum > 0.0 && FieldIn(f[4], 0.0, 1.0, d.flank) && FieldIn(f[5], 0.0, 1.0, d.high) && FieldIn(f[6], 0.25, 4.0, d.patience);
	return d.set;
}
// How many kinds have them.
inline int DoctrineKinds(const Table& t) {
	int n = 0;
	for (int i = 0; i < t.kindCount; i++) n += t.kinds[i].doctrine.set ? 1 : 0;
	return n;
}

inline void NoteBad(Table& t, const char* line) {
	if (!t.badLines++) strncpy_s(t.firstBad, sizeof(t.firstBad), line, _TRUNCATE);
}

// Parses the table (tools/f10_table.py writes it; its head says the format):
//   K <tab> kind <tab> mode <tab> judgement <tab> nerve <tab> recover, and since version 46 seven fields more or none:
//     run <tab> creep <tab> round <tab> wait <tab> flank <tab> high <tab> patience (tools/f13_bykind.py writes them)
//   B <tab> plugin <tab> form ID (6 hex digits, the plugin's own) <tab> kind <tab> flags (n named, 3 as3, g guard; - none)
//   C <tab> plugin <tab> class form ID <tab> kind
//   T <tab> creature type (0 to 7) <tab> kind
//   D <tab> npc_default kind <tab> creature_default kind
// A line starting with ';' is a comment. A base or class of a plugin that is not loaded is left out (counted). Returns
// false when the text holds no kind at all. `text` holds len + 1 bytes and is changed (fields are cut in place).
inline bool ParseTable(char* text, size_t len, ModIndexFn modIndex, void* context, Table& t) {
	FreeTable(t);
	int capBases = 0, capClasses = 0;
	// first pass: count, so one allocation serves
	for (size_t i = 0; i < len; i++) {
		if (i == 0 || text[i - 1] == '\n') {
			if (text[i] == 'B') capBases++;
			else if (text[i] == 'C') capClasses++;
		}
	}
	t.bases = static_cast<Base*>(malloc(sizeof(Base) * (capBases ? capBases : 1)));
	t.classes = static_cast<Base*>(malloc(sizeof(Base) * (capClasses ? capClasses : 1)));
	if (!t.bases || !t.classes) { FreeTable(t); return false; }
	char cachedName[128] = "";
	int cachedIndex = -1;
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
		t.lines++;
		char copy[96];
		strncpy_s(copy, sizeof(copy), line, _TRUNCATE);
		char* f[14];                   // one more than the longest line has, so that a longer one shows
		int count = SplitTabs(line, f, 14);
		char type = f[0][0];
		if (f[0][1] != 0) { NoteBad(t, copy); continue; }
		if (type == 'K') {
			if ((count != 6 && count != 13) || t.kindCount >= kMaxKinds) { NoteBad(t, copy); continue; }
			Kind& k = t.kinds[t.kindCount];
			strncpy_s(k.name, sizeof(k.name), f[1], _TRUNCATE);
			k.mode = ModeOf(f[2]);
			char* e1; char* e2; char* e3;
			k.judgement = float(strtod(f[3], &e1));
			k.nerve = float(strtod(f[4], &e2));
			k.recover = float(strtod(f[5], &e3));
			if (k.mode < 0 || e1 == f[3] || e2 == f[4] || e3 == f[5]) { NoteBad(t, copy); continue; }
			memset(&k.doctrine, 0, sizeof(k.doctrine));
			if (count == 13 && !ReadDoctrine(f + 6, k.doctrine)) { NoteBad(t, copy); continue; }
			t.kindCount++;
		} else if (type == 'B' || type == 'C') {
			if (count < 4) { NoteBad(t, copy); continue; }
			char* e;
			unsigned local = unsigned(strtoul(f[2], &e, 16));
			int kind = KindIndex(t, f[3]);
			if (e == f[2] || local > 0xFFFFFF) { NoteBad(t, copy); continue; }
			if (kind < 0) { t.unknownKind++; continue; }
			int index;
			if (cachedName[0] && !_stricmp(cachedName, f[1])) index = cachedIndex;
			else {
				index = modIndex ? modIndex(f[1], context) : -1;
				strncpy_s(cachedName, sizeof(cachedName), f[1], _TRUNCATE);
				cachedIndex = index;
			}
			if (index < 0 || index > 0xFE) {
				if (!t.unknownPlugin++) strncpy_s(t.firstUnknownPlugin, sizeof(t.firstUnknownPlugin), f[1], _TRUNCATE);
				continue;
			}
			Base b;
			b.key = (unsigned(index) << 24) | local;
			b.kind = static_cast<unsigned short>(kind);
			b.flags = 0;
			b.pad = 0;
			if (type == 'B') {
				const char* fl = count >= 5 ? f[4] : "-";
				for (const char* c = fl; *c; c++) {
					if (*c == 'n') b.flags |= kNamed;
					else if (*c == '3') b.flags |= kAs3;
					else if (*c == 'g') b.flags |= kGuard;
				}
				t.bases[t.baseCount++] = b;
			} else t.classes[t.classCount++] = b;
		} else if (type == 'T') {
			if (count < 3) { NoteBad(t, copy); continue; }
			int ct = atoi(f[1]);
			int kind = KindIndex(t, f[2]);
			if (ct < 0 || ct >= kCreatureTypes) { NoteBad(t, copy); continue; }
			if (kind < 0) { t.unknownKind++; continue; }
			t.creatureType[ct] = kind;
		} else if (type == 'D') {
			if (count < 3) { NoteBad(t, copy); continue; }
			t.npcDefault = KindIndex(t, f[1]);
			t.creatureDefault = KindIndex(t, f[2]);
			if (t.npcDefault < 0 || t.creatureDefault < 0) t.unknownKind++;
		} else NoteBad(t, copy);
	}
	qsort(t.bases, size_t(t.baseCount), sizeof(Base), CompareBase);
	qsort(t.classes, size_t(t.classCount), sizeof(Base), CompareBase);
	return t.kindCount > 0;
}

inline const Base* FindIn(const Base* list, int count, unsigned key) {
	int lo = 0, hi = count - 1;
	while (lo <= hi) {
		int mid = (lo + hi) / 2;
		if (list[mid].key == key) return &list[mid];
		if (list[mid].key < key) lo = mid + 1;
		else hi = mid - 1;
	}
	return nullptr;
}
inline const Base* FindBase(const Table& t, unsigned key) { return key ? FindIn(t.bases, t.baseCount, key) : nullptr; }

// ---- the runtime key (F10, "The roster, step 2, done", item 4)

// What the plugin reads from the actor: the base the reference had before the spawn swapped it (ExtraLeveledCreature
// +0xC, else the reference's base), the entry the leveled list picked (+0x10, else 0), the reference's base now (a
// temporary form for a leveled spawn), whether that base is a creature, its class's form ID (an NPC's) or creature
// type (a creature's; -1 unknown).
struct KeyIn { unsigned placed, picked, base; bool creature; unsigned cls; int ctype; };
enum Source { kSrcNamed = 0, kSrcEntry = 1, kSrcPlaced = 2, kSrcBase = 3, kSrcClass = 4, kSrcType = 5, kSrcDefault = 6,
	kSrcNone = 7 };
inline const char* SourceName(int s) {
	static const char* const names[] = { "named line", "picked entry", "placed base", "base", "class", "creature type",
		"default", "none" };
	return s >= 0 && s <= 7 ? names[s] : "?";
}
// key (version 34): the form ID of the base row that gave the kind; 0 when a class, a creature type or a fallback gave it
struct KeyOut { int kind; int source; bool as3; unsigned key; };

inline bool Usable(const Table& t, const Base* b) { return b && t.kinds[b->kind].mode != kEntry; }

// The placed base when it has a named line, else the picked entry's base, else the placed base, else the base now,
// else class or creature type, else npc_default or creature_default. `as3` comes from the row that gives the kind,
// and is withdrawn when the placed base is another row that is guarded.
inline KeyOut ResolveKey(const Table& t, const KeyIn& in) {
	KeyOut out = { -1, kSrcNone, false, 0u };
	const Base* placed = FindBase(t, in.placed);
	const Base* row = nullptr;
	if (placed && (placed->flags & kNamed)) { row = placed; out.source = kSrcNamed; }
	if (!row && in.picked) {
		const Base* e = FindBase(t, in.picked);
		if (Usable(t, e)) { row = e; out.source = kSrcEntry; }
	}
	if (!row && Usable(t, placed)) { row = placed; out.source = kSrcPlaced; }
	if (!row && in.base != in.placed) {
		const Base* b = FindBase(t, in.base);
		if (Usable(t, b)) { row = b; out.source = kSrcBase; }
	}
	if (row) {
		out.kind = row->kind;
		out.key = row->key;
		out.as3 =(row->flags & kAs3) && !(placed && placed != row && (placed->flags & kGuard));
		return out;
	}
	if (!in.creature && in.cls) {
		const Base* c = FindIn(t.classes, t.classCount, in.cls);
		if (c && t.kinds[c->kind].mode != kEntry) { out.kind = c->kind; out.source = kSrcClass; return out; }
	}
	if (in.creature && in.ctype >= 0 && in.ctype < kCreatureTypes && t.creatureType[in.ctype] >= 0) {
		out.kind = t.creatureType[in.ctype];
		out.source = kSrcType;
		return out;
	}
	out.kind = in.creature ? t.creatureDefault : t.npcDefault;
	out.source = out.kind >= 0 ? kSrcDefault : kSrcNone;
	return out;
}

// ---- the confidence rules (F10, "The roster, step 2, done", item 6, for version 30)

// `current`: his confidence now (actor value 1, which a script's SetAV changes); `form`: his base form's own value (the
// record, or the leveled spawn's temporary form); `start` and `now`: the combat state's +0xC8 (his value when the fight
// started) and +0xC9 (the engine raises it by one step for a fleeing man, 0x9A1280). (a) a value above 4 is 4; (b) 4
// is read as 3 only for an `as3` base whose value still equals the form's; (c) a value of 0 the form does not have (a
// script lowered it) gives way at once. `own` is his confidence for the mode's cap, `eff` adds the engine's raise in
// this fight (at most 4) for the nerve.
struct Conf { int own, eff; bool script0, read3; };
inline Conf ConfRules(int current, int form, bool as3, int start, int now) {
	Conf c;
	c.own = current < 0 ? 0 : current > 4 ? 4 : current;
	c.read3 = c.own == 4 && current == form && as3;
	if (c.read3) c.own = 3;
	c.script0 = current == 0 && form != 0;
	int raise = start >= 0 && start <= 4 && now >= 0 && now <= 4 && now > start ? now - start : 0;
	c.eff = c.own + raise > 4 ? 4 : c.own + raise;
	return c;
}

// The mode a man gets: a full-mode kind with confidence 4 gets "reposition" at most (the user's word, item 3).
// Version 39 (docs/feature-plan.md, F11, "Decided", item 2): with [F10] bNoGiveWay (`noGiveWay`) a full-mode kind gets
// reposition from confidence 1 on, unless the kind is one of sGiveWayKinds (`giveWayKind`); confidence 0 keeps full.
inline int ModeFor(int kindMode, int own, bool noGiveWay = false, bool giveWayKind = false) {
	if (kindMode != kFull) return kindMode;
	if (own >= 4) return kReposition;
	return noGiveWay && !giveWayKind && own >= 1 ? kReposition : kFull;
}

// ---- the draws (F10, "The design", items 5 and 8): fixed for a man, an enemy and a fight

inline unsigned Mix(unsigned h) {
	h ^= h >> 16; h *= 0x85EBCA6Bu;
	h ^= h >> 13; h *= 0xC2B2AE35u;
	h ^= h >> 16;
	return h;
}
inline unsigned Hash3(unsigned a, unsigned b, unsigned c) {
	return Mix(Mix(Mix(a * 0x9E3779B1u + 0x7F4A7C15u) ^ b) + c * 0x27D4EB2Fu);
}
// In (0, 1).
inline double Unit(unsigned h) { return (double(h) + 0.5) / 4294967296.0; }
// A normal draw, held to -3 to 3.
inline float NormalOf(unsigned man, unsigned enemy, unsigned fight) {
	double u1 = Unit(Hash3(man, enemy, fight)), u2 = Unit(Hash3(fight ^ 0x5BD1E995u, man, enemy));
	double z = std::sqrt(-2.0 * std::log(u1)) * std::cos(6.283185307179586 * u2);
	return float(z < -3.0 ? -3.0 : z > 3.0 ? 3.0 : z);
}
// A draw from -1 to 1 for the man in this fight.
inline float SpreadOf(unsigned man, unsigned fight) { return float(2.0 * Unit(Hash3(man, fight, 0xA511E9B3u)) - 1.0); }
// Version 45: his draw for the shooter's role in this fight, in (0, 1).
inline double RoleDraw(unsigned man, unsigned fight) { return Unit(Hash3(man, fight, 0x45F1A9C3u)); }

// ---- the verdict (F10, "The design", items 4 to 9, and "The design, changed", items 2 and 3)

struct Cfg {
	float errorMax = 0.7f, judgePerception = 0.05f, judgeIntelligence = 0.05f, judgeLevel = 0.01f;
	float reachFloor = 0.5f, rememberWeight = 0.7f, allyNear = 1000.f, allyFar = 3000.f;
	float conf[5] = { 2.f, 1.4f, 1.f, 0.7f, 0.4f };
	float hurt = 1.f, nerveSpread = 0.2f, regain = 1.5f;
	// version 33 (docs/feature-plan.md, F10, "The fight wishes, designed", items 2 and 3); the defaults are version 32
	float nerveScale = 1.f;      // fNerveScale: multiplies every threshold
	float ownHealth = 1.f;       // fOwnHealth: the share of his own wounds that counts against his own side
	int fledHolds = 0;           // bFledHolds (0 or 1; an int, so the struct has no padding for the tests' memcmp)
};

// One enemy as the man knows him: `known` 0 not counted, 1 detected now (or every target, for a man not in high
// process), 2 remembered. `strength` is his true value as the engine's group sum takes it; `reach` his weapon's reach in
// units; `dist` units from the man; `z` the man's draw for him.
enum Known { kUnknown = 0, kNow = 1, kRemembered = 2 };
struct Enemy { float strength, dist, reach, z; int known; };
struct Ally { float strength, dist; };

struct ManIn {
	int mode;                   // after ModeFor
	float kindJudgement, kindNerve, recover;
	int conf;                   // Conf.eff
	float perception, intelligence, level, health;   // health: his share, 0 to 1
	float strength, reach;      // his own
	float u;                    // SpreadOf
	bool high;                  // in high process
	bool gaveWay;               // his last verdict was "give way" (full mode)
	bool repoActive;            // a reposition of his runs (reposition mode)
	bool repoAllowed;           // a new reposition may start now
};

enum Why { kWhyOdds = 0, kWhyNoEnemy = 1, kWhyModeNone = 2, kWhyRepoHealth = 3, kWhyRepoRuns = 4, kWhyRepoNotNow = 5,
	kWhyRepoNoReach = 6, kWhyRally = 7, kWhyScriptFight = 8, kWhyScript0 = 9, kWhyLowRepo = 10, kWhyRepoRefused = 11,
	kWhyLastStand = 12, kWhyEscape = 13, kWhyEscapeOff = 14, kWhyCornered = 15 };
inline const char* WhyName(int w) {
	static const char* const names[] = { "the odds", "no enemy known", "mode none", "reposition: hurt and in reach",
		"reposition runs", "reposition: not yet again", "reposition: no enemy reaches him", "a rally holds",
		"a script started his fight", "a script set his confidence to 0", "reposition: not in high process",
		"reposition: no cover or ally near enough", "a rival's last stand", "a rival's escape",
		"a rival's escape: no place",     // version 40: "no place far enough" until version 39
		"a rival's escape: cornered" };   // version 41, fourth build
	return w >= 0 && w <= 15 ? names[w] : "?";
}

struct Result {
	int verdict;                // 0 fight, 1 give way (or reposition)
	int why;
	float own, est, trueSum, R, thr, J, sigma, nearest;
	int known, remembered, canReach;
};

inline float Clamp01(float v) { return v < 0.f ? 0.f : v > 1.f ? 1.f : v; }

// The share of a man's strength that reaches another `dist` units away: reach over distance, at most 1, at least the
// floor.
inline float ReachShare(float reach, float dist, float floor) {
	if (!(dist > 0.f)) return 1.f;
	float s = reach / dist;
	return s > 1.f ? 1.f : s < floor ? floor : s;
}
// An ally counts whole within `whole` units, nothing beyond `none`, a straight line between. (`near` and `far` are
// macros of windows.h.)
inline float AllyWeight(float dist, float whole, float none) {
	if (dist <= whole) return 1.f;
	if (dist >= none || none <= whole) return 0.f;
	return (none - dist) / (none - whole);
}
inline float Judgement(const ManIn& m, const Cfg& c) {
	return Clamp01(m.kindJudgement + c.judgePerception * (m.perception - 5.f) + c.judgeIntelligence * (m.intelligence - 5.f) +
		c.judgeLevel * (m.level - 10.f));
}
inline float Nerve(const ManIn& m, const Cfg& c) {
	int k = m.conf < 0 ? 0 : m.conf > 4 ? 4 : m.conf;
	return m.kindNerve * c.conf[k] * c.nerveScale * (1.f + c.hurt * (1.f - Clamp01(m.health))) *
		(1.f + c.nerveSpread * m.u);
}
// Version 33 (fOwnHealth): what his own strength is multiplied by. His strength already falls with his health share h;
// strength / max(h, 0.05) is his strength at full health, and of that 1 - fOwnHealth x (1 - h) counts. At 1 (version 32)
// the factor is 1 whatever h is, so the engine's value stands unchanged; at 0 he counts himself at full health.
inline float OwnFactor(float health, float ownHealth) {
	if (!(ownHealth < 1.f)) return 1.f;
	float h = Clamp01(health);
	return (1.f - Clamp01(ownHealth) * (1.f - h)) / (h > 0.05f ? h : 0.05f);
}
// Version 33 (bFledHolds): a full-mode man whose verdict to give way stands counts every enemy he knows or remembers whole.
inline bool CountsWhole(const ManIn& m, const Cfg& c) { return c.fledHolds && m.gaveWay && m.mode == kFull; }

inline Result Judge(const ManIn& m, const Enemy* enemies, int enemyCount, const Ally* allies, int allyCount, const Cfg& c) {
	Result r;
	memset(&r, 0, sizeof(r));
	r.verdict = 0;
	r.why = kWhyOdds;
	r.nearest = -1.f;
	r.J = Judgement(m, c);
	r.sigma = c.errorMax * (1.f - r.J);
	r.thr = Nerve(m, c);
	bool whole = CountsWhole(m, c);
	for (int i = 0; i < enemyCount; i++) {
		const Enemy& e = enemies[i];
		if (e.known == kUnknown) continue;
		r.known++;
		if (e.known == kRemembered) r.remembered++;
		if (e.reach >= e.dist) r.canReach++;
		if (r.nearest < 0.f || e.dist < r.nearest) r.nearest = e.dist;
		r.trueSum += e.strength;
		float w = e.known == kRemembered && !whole ? c.rememberWeight : 1.f;
		float share = whole ? 1.f : ReachShare(e.reach, e.dist, c.reachFloor);
		r.est += e.strength * std::exp(r.sigma * e.z) * share * w;
	}
	r.own = m.strength * OwnFactor(m.health, c.ownHealth) *
		(r.nearest >= 0.f ? ReachShare(m.reach, r.nearest, c.reachFloor) : 1.f);
	for (int i = 0; i < allyCount; i++) r.own += allies[i].strength * AllyWeight(allies[i].dist, c.allyNear, c.allyFar);
	r.R = r.est > 0.f ? r.own / r.est : 1e9f;
	if (m.mode == kNone) { r.why = kWhyModeNone; return r; }
	if (m.mode == kReposition && !m.high) { r.why = kWhyLowRepo; return r; }
	if (m.mode == kReposition && m.repoActive) { r.verdict = 1; r.why = kWhyRepoRuns; return r; }
	if (!r.known) { r.why = kWhyNoEnemy; return r; }
	if (m.mode == kReposition) {
		if (!(m.health < m.recover)) { r.why = kWhyOdds; return r; }
		if (!r.canReach) { r.why = kWhyRepoNoReach; return r; }
		if (!m.repoAllowed) { r.why = kWhyRepoNotNow; return r; }
		r.verdict = 1;
		r.why = kWhyRepoHealth;
		return r;
	}
	r.verdict = (m.gaveWay ? r.R < r.thr * c.regain : r.R < r.thr) ? 1 : 0;
	return r;
}

// The overrides, in this order: a script that set his confidence to 0 sends him away (as the engine does, whatever his
// mode); a rally that holds keeps him; a fight a script started keeps him until the first damaging hit after the order
// ([Squad] bScriptFight). Version 34: a rival of rank [Rival] iRankMax makes his last stand: after the script's 0, before
// the rally (the field is last, so the initializers of the three before it stay as they were). Version 39: a running rival's
// escape sends him away, after the last stand and before the rally (F11, "Decided", item 3: the override order). Version
// 41, fourth build (F11, "After the stopped sitting, decided", item 2): a man who stays out and was cornered in this fight
// fights, after the last stand and before the escape.
struct Overrides { bool script0, rally, scriptFight, lastStand, escape, cornered; };
inline Result Decide(const ManIn& m, const Enemy* enemies, int enemyCount, const Ally* allies, int allyCount, const Cfg& c,
	const Overrides& o) {
	Result r = Judge(m, enemies, enemyCount, allies, allyCount, c);
	if (o.script0) { r.verdict = 1; r.why = kWhyScript0; }
	else if (o.lastStand) { r.verdict = 0; r.why = kWhyLastStand; }
	else if (o.cornered) { r.verdict = 0; r.why = kWhyCornered; }
	else if (o.escape) { r.verdict = 1; r.why = kWhyEscape; }
	else if (o.rally) { r.verdict = 0; r.why = kWhyRally; }
	else if (o.scriptFight) { r.verdict = 0; r.why = kWhyScriptFight; }
	return r;
}

// ---- a man's record: his last verdict, his memory of enemies, his repositions (behind the plugin's squad lock)

const int kSeenMax = 16, kRepoStarts = 8;
struct Seen { unsigned ref; double last; bool carried; };
struct Man {
	unsigned ref;
	const void* state;          // the fight his verdict and memory belong to
	double touched;
	// the verdict
	double madeAt;
	int verdict, why, mode, kind, source, conf;
	bool gaveWay, read3;
	float health;
	Result r;
	int targets;                // the group's targets the verdict took
	// the enemies he knew: detected in this fight, or carried from a flight into it
	Seen seen[kSeenMax];
	double carryUntil;
	// the reposition
	bool repoWanted, repoActive;
	double repoAt, repoStart;   // the last start or refusal; the running one's start
	double starts[kRepoStarts];
	int lineVerdict;            // the verdict the last log line told
	// version 33: his level of his controller's target at the verdict (-1: not read) and the group's value of it
	int targetLevel, targetValue;
	// version 33: the fire hold of this fight (FireHoldStart, FireHoldUpdate, FireHoldOn)
	int hold;                   // HoldState
	int holdEnd;                // HoldEnd, once it is over
	double holdStart, holdOverAt;
	float holdLen;
	int holdMoves, holdAttacks; // moves with fire dropped and plain attacks raised during it
	// version 39: the rival's escape in this fight (F11, "Decided", item 3): its start, whether he had one, how it ended
	// (EscapeEnd). Version 40 (F11, "The weak man's escape, decided", item 5): the away point's turn (0, 1, 2) and when it was
	// last turned; a Flee goal was seen during the escape (the turn's rule is over); he got away and stays in the world, so
	// he keeps the escape's verdict for the rest of the fight; he may leave (item 3's list held at his last verdict, for
	// [Rival] iDebugMake 3); the last place line written for him. The refusals counted per man (escNoSeen) are gone: version
	// 40 counts the group's decisions.
	double escStart;
	bool escHad;
	int escEnd;
	int escTurn;
	double escTurnAt;
	bool escFleeSeen, escStaysOut, escMay;
	double escPlaceLineAt;
	// version 41 (F11, "Version 41, to build", step 2): at his last verdict he was the original of a rival's record that
	// is away and stays in the world, and his controller's target was the player or a teammate, so he keeps away as the
	// man who stays out; set again at each verdict. The line that says so is written once per fight.
	bool escKept, escKeptLogged;
	// version 41, third build (F11, "After the second stopped run, decided", item 2): the man who stays out's try of this
	// fight (0 to 2: the away point at that turn; 3: where he stands) and whether the last place given to him in this fight
	// was an away point
	int escTry;
	bool escAwayLast;
	// version 41, fourth build (F11, "After the stopped sitting, decided", item 2): he stayed out and was cornered in this
	// fight; he fights for the rest of it (EscapeCornered)
	bool escCornered;
	// version 47: whether he would attack the player on sight (rival_math.h, Sight), asked once per fight on the main thread;
	// he gave way before the answer was there, so he is noted as a candidate when it comes
	int sight;
	bool sightWait;
	// version 42 (F13, "The first build, designed"): the melee hold of this fight and what the range calls need
	tac::Man tac;
};
// He stays out (the escape's verdict and place without a running escape): version 40's "got away, stays out" for the
// rest of the fight he left, or version 41's original that keeps away. Version 41, fourth build: not once he is cornered.
inline bool StaysOut(const Man& m) { return !m.escCornered && (m.escStaysOut || m.escKept); }
// Version 41, second build (F11, "After the stopped first run, decided", item 2): whether the original of a record that is
// away keeps away at this verdict. His controller's target is none, the player's side (the player, or an NPC or creature
// with the teammate flag) or another actor; sideInGroup: the player's side is among his group's targets. With no target he
// keeps away when the player's side is among them (the first verdict of a new fight comes before his controller has one).
enum StayTarget { kStayTargetNone = 0, kStayTargetPlayerSide = 1, kStayTargetOther = 2 };
inline bool KeepsAway(int target, bool sideInGroup) {
	return target == kStayTargetPlayerSide || (target == kStayTargetNone && sideInGroup);
}

// ---- the fire hold (version 33; docs/feature-plan.md, F10, "The fight wishes, designed", item 5)
// At his first verdict of a fight at which he knows an enemy, a man in mode full or reposition who has not been damaged in
// this fight and whose nearest known enemy is beyond fFireHoldNear starts a hold of fFireHoldTime x (0.5 + J) seconds.
// During it the planner's move with fire is dropped and a plain ranged attack costs more. It is over, for the rest of the
// fight, when its time is up, when a hit damages him, or when the nearest enemy he knows comes within fFireHoldNear.
enum HoldState { kHoldUndecided = 0, kHoldNone = 1, kHoldOn = 2, kHoldOver = 3 };
enum HoldEnd { kHoldEndNone = 0, kHoldEndTime = 1, kHoldEndHit = 2, kHoldEndNear = 3 };
inline const char* HoldEndName(int e) {
	static const char* const names[] = { "-", "its time", "a hit damaged him", "an enemy within fFireHoldNear" };
	return e >= 0 && e <= 3 ? names[e] : "?";
}
// The state's hit stamp is -FLT_MAX until a hit damages him in this fight.
inline bool HitInFight(float stamp) { return stamp > -1e30f; }
inline bool EnemyNear(float nearest, float near_) { return nearest >= 0.f && nearest <= near_; }
// Decides the hold once per fight, at the first verdict with a known enemy; true when it starts now.
inline bool FireHoldStart(Man& m, int mode, int known, bool hit, float nearest, float J, double t, float time, float near_) {
	if (m.hold != kHoldUndecided || known <= 0) return false;
	if (mode == kNone || hit || EnemyNear(nearest, near_) || !(time > 0.f)) { m.hold = kHoldNone; return false; }
	m.hold = kHoldOn;
	m.holdStart = t;
	m.holdLen = time * (0.5f + Clamp01(J));
	m.holdEnd = kHoldEndNone;
	m.holdMoves = m.holdAttacks = 0;
	return true;
}
// At each verdict while it is on: true when it is over now (holdEnd says why).
inline bool FireHoldUpdate(Man& m, double t, bool hit, float nearest, float near_) {
	if (m.hold != kHoldOn) return false;
	int end = t - m.holdStart >= double(m.holdLen) ? kHoldEndTime : hit ? kHoldEndHit :
		EnemyNear(nearest, near_) ? kHoldEndNear : kHoldEndNone;
	if (end == kHoldEndNone) return false;
	m.hold = kHoldOver;
	m.holdEnd = end;
	m.holdOverAt = t < m.holdStart + double(m.holdLen) ? t : m.holdStart + double(m.holdLen);
	return true;
}
// For the cost calls between two verdicts: on, and its time not up.
inline bool FireHoldOn(const Man& m, double t) {
	return m.hold == kHoldOn && t >= m.holdStart && t - m.holdStart < double(m.holdLen);
}

inline void ManReset(Man& m, unsigned ref) {
	memset(&m, 0, sizeof(m));
	m.ref = ref;
	m.touched = m.madeAt = m.repoAt = m.repoStart = -1e9;
	m.verdict = m.lineVerdict = -1;
	m.mode = m.kind = m.conf = -1;
	m.source = kSrcNone;
	m.health = -1.f;
	for (double& s : m.starts) s = -1e9;
	m.targetLevel = -1;
	m.hold = kHoldUndecided;
	m.escStart = m.escTurnAt = m.escPlaceLineAt = -1e9;
	tac::Reset(m.tac);
}
inline Man* ManFind(Man* list, int n, unsigned ref) {
	for (int i = 0; i < n; i++)
		if (list[i].ref == ref && ref) return &list[i];
	return nullptr;
}
// His record, or a new one in place of the record touched longest ago.
inline Man* ManNote(Man* list, int n, unsigned ref, double t) {
	Man* m = ManFind(list, n, ref);
	if (!m) {
		m = &list[0];
		for (int i = 1; i < n; i++)
			if (list[i].touched < m->touched) m = &list[i];
		ManReset(*m, ref);
	}
	m->touched = t;
	return m;
}
// A verdict that is fresh for this fight: its value, else -1.
inline int FreshVerdict(const Man* m, const void* state, double t, float fresh) {
	if (!m || m->state != state || m->verdict < 0 || t - m->madeAt > fresh || t < m->madeAt) return -1;
	return m->verdict;
}
// A new fight: the verdict, the hold and the reposition start again; the enemies of the last fight are carried when he
// fled within the memory of men who fled (carryUntil: when that memory ends), else forgotten.
inline void ManNewFight(Man& m, const void* state, bool fled, double carryUntil) {
	if (m.state == state) return;
	m.state = state;
	m.verdict = -1;
	m.gaveWay = m.repoWanted = m.repoActive = false;
	m.carryUntil = fled ? carryUntil : -1e9;
	m.hold = kHoldUndecided;            // version 33: the fire hold is decided again in the new fight
	m.holdEnd = kHoldEndNone;
	m.holdMoves = m.holdAttacks = 0;
	m.escStart = -1e9;                  // version 39: the escape is decided again in the new fight
	m.escHad = false;
	m.sight = 0;   // version 47
	m.sightWait = false;
	m.escEnd = 0;
	m.escTurn = 0;                      // version 40
	m.escTurnAt = m.escPlaceLineAt = -1e9;
	m.escFleeSeen = m.escStaysOut = m.escMay = false;
	m.escKept = m.escKeptLogged = false;   // version 41
	m.escTry = 0;                       // version 41, third build: a new fight starts at the straight point again
	m.escAwayLast = false;
	m.escCornered = false;              // version 41, fourth build: a new fight, he keeps away again
	tac::Reset(m.tac);                  // version 42: the held seconds start again
	for (Seen& s : m.seen) {
		if (!s.ref) continue;
		if (fled) s.carried = true;
		else s = Seen{ 0, 0.0, false };
	}
}
inline void Remember(Man& m, unsigned enemy, double t) {
	Seen* slot = nullptr;
	for (Seen& s : m.seen)
		if (s.ref == enemy) { slot = &s; break; }
	if (!slot)
		for (Seen& s : m.seen)
			if (!s.ref) { slot = &s; break; }
	if (!slot) {
		slot = &m.seen[0];
		for (Seen& s : m.seen)
			if (s.last < slot->last) slot = &s;
	}
	slot->ref = enemy;
	slot->last = t;
	slot->carried = false;
}
// What he knows of an enemy he does not detect now: remembered within `memory` seconds of his last detection in this
// fight, or carried from a flight until carryUntil.
inline int MemoryKnown(const Man& m, unsigned enemy, double t, float memory) {
	for (const Seen& s : m.seen) {
		if (s.ref != enemy || !enemy) continue;
		if (s.carried) return t <= m.carryUntil ? kRemembered : kUnknown;
		return t - s.last <= memory ? kRemembered : kUnknown;
	}
	return kUnknown;
}
// A new reposition may start: none started or refused within `wait` seconds, fewer than `max` started within `memory`.
inline int RepoStartsWithin(const Man& m, double t, float memory) {
	int n = 0;
	for (double s : m.starts)
		if (t - s <= memory && t >= s) n++;
	return n;
}
inline bool RepoAllowed(const Man& m, double t, float wait, float memory, int max) {
	return t - m.repoAt >= wait && RepoStartsWithin(m, t, memory) < max;
}
inline void RepoStarted(Man& m, double t) {
	m.repoWanted = false;
	m.repoActive = true;
	m.repoAt = m.repoStart = t;
	double* oldest = &m.starts[0];
	for (double& s : m.starts)
		if (s < *oldest) oldest = &s;
	*oldest = t;
}
// Refused (no cover or ally near enough): he fights on, and the wait starts.
inline void RepoRefused(Man& m, double t) {
	m.repoWanted = false;
	m.repoActive = false;
	m.repoAt = t;
	m.verdict = 0;
	m.why = kWhyRepoRefused;
	m.gaveWay = false;
}
// Version 41, fourth build: the man who stays out is cornered at the flight place's call (EscapePlace's kEscWhyCornered):
// he fights now and for the rest of this fight (Overrides.cornered at each later verdict; ManNewFight clears it).
inline void EscapeCornered(Man& m) {
	m.escCornered = true;
	m.verdict = 0;
	m.why = kWhyCornered;
	m.gaveWay = false;
}
// The reposition's place: cover or an ally's place, at most `max` units from him.
inline bool RepoPlaceOk(bool cover, bool ally, float dist, float max) { return (cover || ally) && dist >= 0.f && dist <= max; }

// ---- version 39: the rival's escape (docs/feature-plan.md, F11, "Decided", item 3). Version 40: the weak man's escape
// (F11, "The weak man's escape, decided"; "Version 40, to build", step 1). With [F10] bNoGiveWay 1 no full-mode man of
// confidence 1 to 3 gives way on the odds. When a group has lost a share of its men, its weakest man may break off once and
// run away from the player: one decision per group and fight, at most one man at a time, for at most fEscapeTime. Version
// 39's test by the man's own wounds and odds (fEscapeHealth, fEscapeNerve, a draw per man) and its choice of places
// (fEscapeMinPlace) are gone.

struct EscapeCfg {
	// version 41 (F11, "After version 40's take, decided", item 5): 1.0 and 300 (0.5 and 600 in 40)
	float chance = 1.f;            // fEscapeChance: the group's draw must be under this; 0 turns the escape off (0.35 in 39)
	float gap = 300.f;             // fEscapeGap: seconds from the last escape's start to the next one's (180 in 39)
	float time = 60.f;             // fEscapeTime: seconds an escape runs at most
	int group = 3;                 // iEscapeGroup: the group's peak of men must be at least this
	float losses = 0.33f;          // fEscapeLosses: the men lost must be at least this share of the peak
	float away = 3500.f;           // fEscapeAway: his home must lie this far from the player; beyond it, out of view, he got away
	float run = 3000.f;            // fEscapeRun: the away point lies this far beyond him, on the line from the player
	float tryTime = 6.f;           // fEscapeTry: an escape whose man has had no Flee goal within this of its start is called off
	// version 41, third build: the place of the man who stays out (EscapePlace). 0: the second build's (the escape's places);
	// 1: where he stands when far or when three away points gave no Flee goal; 2: as 1, his home in its stead when it lies
	// at least `away` from the player and the home check's only refusal is "not farther from his target than he is"
	int stay = 1;                  // iEscapeStay
	// version 41, fourth build (F11, "After the stopped sitting, decided", item 2): where the man who stays out would stand
	// with the player in his space nearer than this, he is cornered and fights; 0 turns it off (the third build)
	float cornerNear = 1000.f;     // fCornerNear
};

// ---- the group's record (item 4): its men now and at its peak, and its one decision per fight (behind the squad lock)
// The men are the members that are NPC records and not dead; a dead man leaves the count, so the count falls as men die.
const double kGroupForget = 30.0;  // a group not seen for this long starts again as a new fight
struct Group {
	const void* ptr;               // the engine's group; null: a free record
	double seen;                   // the clock at its last update
	int peak, now;                 // the largest count of men in this fight, and the count at the last update
	bool decided;                  // its decision in this fight is made
	unsigned seed;                 // taken when the record is made: the group's draw is fixed for the group and the fight
	bool returned;                 // a returned rival under iRankMax is among its men at the last update
};
inline Group* GroupFind(Group* list, int n, const void* ptr) {
	for (int i = 0; i < n; i++)
		if (ptr && list[i].ptr == ptr) return &list[i];
	return nullptr;
}
// Notes a group at its update: its record, or a new one in the place of a free record or of the one seen longest ago. A
// record not seen for kGroupForget is made new: a new fight. `made` tells whether the record is new.
inline Group* GroupNote(Group* list, int n, const void* ptr, int men, bool returned, double t, unsigned seed, bool& made) {
	Group* g = GroupFind(list, n, ptr);
	made = !g || t - g->seen > kGroupForget;
	if (!g) {
		g = &list[0];
		for (int i = 0; i < n; i++) {
			if (!list[i].ptr) { g = &list[i]; break; }
			if (list[i].seen < g->seen) g = &list[i];
		}
	}
	if (made) {
		g->ptr = ptr;
		g->peak = 0;
		g->decided = false;
		g->seed = seed;
	}
	g->seen = t;
	g->now = men;
	if (men > g->peak) g->peak = men;
	g->returned = returned;
	return g;
}
// Ready (item 4): the peak is at least iEscapeGroup, the men lost are at least fEscapeLosses of the peak, and at least 2 men
// are left (the last man of a group never leaves). For a returned rival's party the peak need only be 2 and he may be the
// last man.
inline bool GroupReady(const Group& g, const EscapeCfg& e) {
	int lost = g.peak - g.now;
	bool losses = float(lost) >= e.losses * float(g.peak);   // fEscapeLosses 0: ready without a loss
	if (g.returned) return g.peak >= 2 && g.now >= 1 && losses;
	return g.peak >= e.group && g.now >= 2 && losses;
}
// The group's draw, in (0, 1): fixed for the group and the fight (the seed is new with each new record).
inline double GroupDraw(unsigned group, unsigned seed) { return Unit(Hash3(group, seed, 0xE5CA9E02u)); }

// ---- the weakest man (item 3)
// The engine's strength with his wounds taken out: the state's +0xD0 over his health share (at least 0.05). Not above 0
// (a new state's -1, a weapon term of 0): -1, not ranked.
inline float FullStrength(float strength, float health) {
	if (!(strength > 0.f)) return -1.f;
	return strength / (health > 0.05f ? health : 0.05f);
}
struct Ranked {
	float value;                   // FullStrength
	unsigned ref;
	bool man;                      // an NPC record (a dog or a creature is not ranked)
	bool own;                      // a returned rival under iRankMax (he has his own slot)
};
// The weakest man of a list: a returned rival under iRankMax when there is one (whatever his value; the lower ID of two),
// else the man with the lowest value above 0, equal values to the lower reference ID. -1: nobody can be ranked.
inline int Weakest(const Ranked* list, int n) {
	int best = -1;
	for (int i = 0; i < n; i++)
		if (list[i].man && list[i].own && (best < 0 || list[i].ref < list[best].ref)) best = i;
	if (best >= 0) return best;
	for (int i = 0; i < n; i++) {
		if (!list[i].man || !(list[i].value > 0.f)) continue;
		if (best < 0 || list[i].value < list[best].value || (list[i].value == list[best].value && list[i].ref < list[best].ref))
			best = i;
	}
	return best;
}

// ---- the decision (items 3 and 4)
// Why no escape starts. kEscYes: it starts. Three kinds of no (EscapeSpends): his own, which spend the group's decision
// (kEscNoRival to kEscNoHad); not ready, which leave it open (kEscNoGroup, kEscNoValue, kEscNoHigh, kEscNoTarget); the
// counted ones, which spend it (from kEscNoOff). kEscNoWeakest: he is not his group's weakest and decides nothing.
enum EscapeNo { kEscYes = 0, kEscNoGroup = 1, kEscNoValue = 2, kEscNoWeakest = 3,
	kEscNoRival = 4, kEscNoMode = 5, kEscNoConf = 6, kEscNoScript = 7, kEscNoLastStand = 8, kEscNoHad = 9,
	kEscNoHigh = 10, kEscNoTarget = 11,
	kEscNoOff = 12, kEscNoSlot = 13, kEscNoRuns = 14, kEscNoGap = 15, kEscNoDraw = 16 };
inline const char* EscapeNoName(int n) {
	static const char* const names[] = { "it starts", "the group not ready", "no man of the group has a strength value",
		"not the weakest", "he cannot become a rival", "not a full-mode kind", "confidence not 1 to 3", "a script started his fight",
		"his last stand", "he had one in this fight", "not in high process", "his target is not the player or a teammate",
		"fEscapeChance 0", "no rival slot", "another escape runs", "fEscapeGap", "the draw" };
	return n >= 0 && n <= 16 ? names[n] : "?";
}
// The decision is made (spent) by a start, by his own no and by a counted no.
inline bool EscapeSpends(int no) { return no == kEscYes || (no >= kEscNoRival && no <= kEscNoHad) || no >= kEscNoOff; }
// The decisions without a start the "f10 test:" line counts, in its order: the weakest man may not leave (his own no), no
// slot, another running, the gap, the draw (fEscapeChance 0 counts with the draw: no draw is under it). -1: not counted.
const int kEscCounted = 5;
inline int EscapeCountIndex(int no) {
	if (no >= kEscNoRival && no <= kEscNoHad) return 0;
	if (no == kEscNoSlot) return 1;
	if (no == kEscNoRuns) return 2;
	if (no == kEscNoGap) return 3;
	if (no == kEscNoDraw || no == kEscNoOff) return 4;
	return -1;
}

struct EscapeIn {
	bool forced;                   // [Rival] iDebugMake 3: his group, the gap and the draw are not asked
	bool groupReady;               // GroupReady, and its decision is open
	bool ranked;                   // a man of his group can be ranked (Weakest found one)
	bool weakest;                  // he is that man
	bool rival;                    // he can become a rival (F7's item 2, with bParented) and his base has an E line
	int mode38;                    // the mode version 38 gives him (ModeFor without bNoGiveWay): full for a full-mode kind
	int conf;                      // his confidence after F10's rules (Conf.own)
	bool scriptFight, lastStand;
	bool had;                      // he had an escape in this fight
	bool high;                     // in high process
	bool target;                   // his controller's target is the player or a teammate of the player
	bool slot;                     // a rival slot is free, or he is a returned rival under iRankMax
	bool runs;                     // an escape runs
	double sinceLast;              // seconds since the last escape started (large: none yet)
	double draw;                   // GroupDraw
};
// He may leave (item 3's list without the slot): what iDebugMake 3 asks of the man it picks.
inline bool EscapeMayLeave(const EscapeIn& in) {
	return in.rival && in.mode38 == kFull && in.conf >= 1 && in.conf <= 3 && !in.scriptFight && !in.lastStand && !in.had &&
		in.high && in.target;
}
inline int EscapeStart(const EscapeIn& in, const EscapeCfg& e) {
	if (!in.forced) {
		if (!in.groupReady) return kEscNoGroup;
		if (!in.ranked) return kEscNoValue;
		if (!in.weakest) return kEscNoWeakest;
	}
	if (!in.rival) return kEscNoRival;
	if (in.mode38 != kFull) return kEscNoMode;
	if (in.conf < 1 || in.conf > 3) return kEscNoConf;
	if (in.scriptFight) return kEscNoScript;
	if (in.lastStand) return kEscNoLastStand;
	if (in.had) return kEscNoHad;
	if (!in.high) return kEscNoHigh;
	if (!in.target) return kEscNoTarget;
	if (!in.forced && !(e.chance > 0.f)) return kEscNoOff;
	if (!in.slot) return kEscNoSlot;
	if (in.runs) return kEscNoRuns;
	if (!in.forced && in.sinceLast < double(e.gap)) return kEscNoGap;
	if (!in.forced && !(in.draw < double(e.chance))) return kEscNoDraw;
	return kEscYes;
}
// How an escape ended.
enum EscapeEnd { kEscEndNone = 0, kEscEndAway = 1, kEscEndDead = 2, kEscEndOff = 3, kEscEndTime = 4, kEscEndLoad = 5 };
inline const char* EscapeEndName(int e) {
	static const char* const names[] = { "-", "he got away", "he is dead", "called off", "fEscapeTime is over", "a load" };
	return e >= 0 && e <= 5 ? names[e] : "?";
}
inline bool EscapeTimeOver(double start, double t, float time) { return t - start >= double(time); }
// The escape is called off: he fights on now; `gaveWay` stays, so his next verdict ends the candidate ("went back to the
// fight").
inline void EscapeCalledOff(Man& m) {
	m.verdict = 0;
	m.why = kWhyEscapeOff;
	m.escEnd = kEscEndOff;
}
// A start in his record: the turn's rule starts at turn 0.
inline void EscapeStarted(Man& m, double t) {
	m.escHad = true;
	m.escStart = m.escTurnAt = t;
	m.escEnd = kEscEndNone;
	m.escTurn = 0;
	m.escFleeSeen = m.escStaysOut = false;
}

// ---- how he leaves (item 5)
// The away point: on the line from the player through him, `run` beyond him, at his height. `turn` 0, 1, 2 turns the line by
// 0, +40 and -40 degrees (counter-clockwise seen from above; x east, y north). A man on the player's spot (within 1 unit in
// the plane) runs along the player's look (`lookHeading`: radians clockwise from north).
const float kEscTurnRad = 0.6981317f;   // 40 degrees
inline void AwayPoint(const float* player, const float* man, float run, int turn, float lookHeading, float* out) {
	float dx = man[0] - player[0], dy = man[1] - player[1];
	float len = std::sqrt(dx * dx + dy * dy);
	if (len < 1.f) { dx = std::sin(lookHeading); dy = std::cos(lookHeading); }
	else { dx /= len; dy /= len; }
	float a = turn == 1 ? kEscTurnRad : turn == 2 ? -kEscTurnRad : 0.f;
	float c = std::cos(a), s = std::sin(a);
	out[0] = man[0] + (dx * c - dy * s) * run;
	out[1] = man[1] + (dx * s + dy * c) * run;
	out[2] = man[2];
}
// The turn's rule, at each verdict while his escape runs (not at its start): a Flee goal seen once ends the rule; no Flee
// goal within fEscapeTry of the start calls the escape off; 2 s after the start or the last turn without one, the next turn.
enum EscTurn { kEscTurnKeep = 0, kEscTurnNext = 1, kEscTurnOff = 2, kEscTurnFlee = 3 };
const double kEscTurnWait = 2.0;
inline int EscapeTurn(Man& m, double t, bool fleeGoal, float tryTime) {
	if (m.escFleeSeen) return kEscTurnKeep;
	if (fleeGoal) { m.escFleeSeen = true; return kEscTurnFlee; }
	if (t - m.escStart >= double(tryTime)) return kEscTurnOff;
	if (m.escTurn < 2 && t - m.escTurnAt >= kEscTurnWait) {
		m.escTurn++;
		m.escTurnAt = t;
		return kEscTurnNext;
	}
	return kEscTurnKeep;
}
// The fourth way to get away, for the man whose escape runs: in the player's space, farther than fEscapeAway and out of
// the player's view, whether the fight is quiet or not. F7's three ways (rival_math.h, AwayCheck) come first.
inline bool EscapeGotAway(bool sameSpace, float dist, bool outOfView, float away) {
	return sameSpace && dist > away && outOfView;
}

// ---- version 41, third build (F11, "After the second stopped run, decided", item 2; "Version 41, the third build", step
// 1): the place at FindCombatLocation's call of a man whose escape runs or who stays out. The man whose escape runs keeps
// version 40's: a door the engine found; outdoors his home when it passes the home check and lies at least fEscapeAway from
// the player; the away point at his escape's turn; else refused (no place in this pass, he fights on). The man who stays
// out (with iEscapeStay 1 or 2): the door; outdoors his home as before; where he stands when he is at least fAwayFar from
// the player; nearer, the away point at his try (straight, +40, -40); after the third try, where he stands; indoors without
// a door, or the player not in his space: where he stands. With iEscapeStay 2 his home in the place of where he stands
// outdoors with the player in his space, when its only refusal is "not farther" (or none) and it lies at least
// fEscapeAway from the player. With iEscapeStay 0 he gets the running man's places (the second build). The engine's
// function without an answer: refused, for both (as built).
enum EscPlace { kEscPlaceRefused = 0, kEscPlaceDoor = 1, kEscPlaceHome = 2, kEscPlaceAway = 3, kEscPlaceStands = 4 };
// Why: a refusal's reason, or why he stands, or kEscWhyStay2 for the home iEscapeStay 2 gives in the place of standing
// (with the reason he would have stood in `stood`).
// Version 41, fourth build: kEscWhyCornered, a refusal where he would stand (the reason he would have stood in `stood`).
enum EscWhy { kEscWhyNone = 0, kEscWhyNoAnswer = 1, kEscWhyIndoors = 2, kEscWhyNoPlayer = 3, kEscWhyFar = 4,
	kEscWhyTries = 5, kEscWhyStay2 = 6, kEscWhyCornered = 7 };
const int kEscTries = 3;               // straight, +40, -40; the fourth ask on gives where he stands
struct EscPlaceIn {
	bool staysOut;                     // the man who stays out (else his escape runs)
	bool answer;                       // the engine's function answered
	bool door;                         // its answer is a door
	bool interior;                     // he is indoors
	bool playerHere;                   // the player is in his space
	bool homeOk;                       // the home check passes (sq::kHomeOk)
	bool homeNotFarther;               // its refusal is "not farther from his target than he is" (sq::kHomeNotFarther)
	float homeToPlayer;                // -1: not known
	float toPlayer;                    // his distance from the player; -1: not known
	int tryNo;                         // the man who stays out's try (0 to kEscTries)
	int turn;                          // the running escape's turn (0 to 2)
	int stay;                          // iEscapeStay
	float cornerNear;                  // version 41, fourth build: fCornerNear (0: off)
};
struct EscPlaceOut { int place, turn, why, stood; };
// Version 41, fourth build (F11, "After the stopped sitting, decided", item 2): where the man who stays out would stand,
// he is cornered when the player is in his space and nearer to him than fCornerNear (above 0): refused, kEscWhyCornered,
// with the reason he would have stood in `stood`. Else where he stands.
inline void EscapeStandsOrCornered(const EscPlaceIn& in, EscPlaceOut& o) {
	if (in.cornerNear > 0.f && in.playerHere && in.toPlayer >= 0.f && in.toPlayer < in.cornerNear) {
		o.place = kEscPlaceRefused;
		o.stood = o.why;
		o.why = kEscWhyCornered;
		return;
	}
	o.place = kEscPlaceStands;
}
inline EscPlaceOut EscapePlace(const EscPlaceIn& in, float away, float awayFar) {
	const bool third = in.staysOut && in.stay > 0;
	EscPlaceOut o = { kEscPlaceRefused, 0, kEscWhyNone, kEscWhyNone };
	if (in.answer && in.door) { o.place = kEscPlaceDoor; return o; }
	if (!in.answer) { o.why = kEscWhyNoAnswer; return o; }
	if (in.interior) {
		o.why = kEscWhyIndoors;
		if (third) EscapeStandsOrCornered(in, o);
		return o;
	}
	if (in.homeOk && in.homeToPlayer >= away) { o.place = kEscPlaceHome; return o; }
	if (!in.playerHere) {
		o.why = kEscWhyNoPlayer;
		if (third) EscapeStandsOrCornered(in, o);
		return o;
	}
	if (!third) { o.place = kEscPlaceAway; o.turn = in.turn; return o; }
	if (in.toPlayer >= awayFar) o.why = kEscWhyFar;
	else if (in.tryNo >= kEscTries) o.why = kEscWhyTries;
	else { o.place = kEscPlaceAway; o.turn = in.tryNo; return o; }
	if (in.stay == 2 && (in.homeOk || in.homeNotFarther) && in.homeToPlayer >= away) {
		o.place = kEscPlaceHome;
		o.stood = o.why;
		o.why = kEscWhyStay2;
		return o;
	}
	EscapeStandsOrCornered(in, o);
	return o;
}
// The man who stays out's try, at each ask: when the last place given to him in this fight was an away point and he has
// no Flee goal now, the next, up to kEscTries; with a Flee goal it is kept. ManNewFight sets it to 0.
inline int EscapeTryNext(int tryNo, bool awayLast, bool fleeGoal) {
	if (!awayLast || fleeGoal) return tryNo;
	return tryNo < kEscTries ? tryNo + 1 : kEscTries;
}

// ---- a fight a script started ([Squad] bScriptFight; docs/feature-plan.md, F3, "After F3", item 6)

const double kBindSeconds = 10.0;
struct Order {
	unsigned ref;
	double at;                  // the plugin's clock
	float clock;                // the game's clock (the hit stamp's)
	const void* before;
	const void* bound;
	bool pending, ended;
	int lines;
	double window;              // version 34: seconds in which a pending order binds (10, or [Rival] fPartyOrder)
};
// Notes StartCombat's order: a state he holds after the call and did not hold before is the script's fight; with none
// yet, the first new state within `window` is (OrderBinds); the same state as before adds nothing (null). A pending
// order noted again keeps the larger of its window and the new one (a rival's party order outlives the plugin's own
// StartCombat lines, which StartCombat's hook notes with 10 s).
inline Order* OrderNote(Order* list, int n, unsigned ref, double t, float clock, const void* before, const void* after,
	double window = kBindSeconds) {
	if (!ref || (after && after == before)) return nullptr;
	Order* o = nullptr;
	for (int i = 0; i < n && !o; i++)
		if (list[i].ref == ref) o = &list[i];
	if (o && o->pending && !after && o->window > window) window = o->window;
	if (!o) {
		o = &list[0];
		for (int i = 1; i < n; i++)
			if (list[i].at < o->at) o = &list[i];
	}
	o->ref = ref;
	o->at = t;
	o->clock = clock;
	o->before = before;
	o->bound = after;
	o->pending = after == nullptr;
	o->ended = false;
	o->lines = 0;
	o->window = window;
	return o;
}
inline Order* OrderFind(Order* list, int n, unsigned ref) {
	for (int i = 0; i < n; i++)
		if (list[i].ref == ref && ref) return &list[i];
	return nullptr;
}
// Binds a pending order to the first new state seen for him within its window; true when it binds now.
inline bool OrderBinds(Order& o, const void* state, double t) {
	if (!o.pending || !state || state == o.before) return false;
	if (t - o.at > o.window) { o.pending = false; return false; }
	o.bound = state;
	o.pending = false;
	return true;
}
// The script's fight holds for this state until the first damaging hit after the order (the hit stamp is the game's
// clock at his last damaging hit).
inline bool ScriptHolds(Order& o, const void* state, float stamp) {
	if (o.ended || !o.bound || o.bound != state) return false;
	if (stamp > o.clock) { o.ended = true; return false; }
	return true;
}

} // namespace f10
