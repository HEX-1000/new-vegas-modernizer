// Version 28 (docs/feature-plan.md, F8, "The design" and "Version 28, built"): the pure parts of NPC sight by
// light. No game access here; plugin/test/test_math.cpp tests these, plugin/test/test_stub.cpp the same through
// the DLL.
#pragma once

namespace sight {

// The sight formula's 25 arguments in their stack order (0x642ED0, cdecl; its one call, 0x8A152D in 0x8A0D10,
// pushes them and removes 0x64 bytes after it). Read in the exe's image of 2026-11-25: the formula's use of each
// one and the caller's source of it. A flag is a byte the caller widens to 32 bits. The struct is the stack's
// layout only on x86 (pointers of 4 bytes); main.cpp checks its size.
struct Args {
	int perception;        //  1 the looker's Perception (actor value 6)
	int sneak;             //  2 the target's Sneak (actor value 42)
	unsigned los;          //  3 line of sight (0x88B880); 1 also under the looker's perk of entry point 0x45
	unsigned seen;         //  4 line of sight inside the view cone (fDetectionViewCone); the sight term's factor
	float distance;        //  5 looker to target, units (x fImprovedDetectModifier under that perk)
	int light;             //  6 the target's light level (x fDetectionNightEyeBonus and at most 100 under the
	                       //    looker's Night Eye; no cap without it)
	int lightCut;          //  7 0 from this caller: a percentage taken off the sight term
	unsigned invisible;    //  8 the target is invisible or has Chameleon (a Stealth Boy): sight x fSneakStealthBoyMult
	int bootWeight;        //  9 x fSneakBootWeightMult + fSneakBootWeightBase, the noise of a moving target
	unsigned moving;       // 10 the target moves
	unsigned sneaking;     // 11 the target sneaks: his sneak value is taken off the Perception term
	unsigned running;      // 12 the target runs (fSneakRunningMult, fSneakLightRunMult)
	unsigned sleeping;     // 13 the looker sleeps (fSneakSleepBonus)
	unsigned alert;        // 14 the looker is alert (fSneakAlertMod)
	int actionNoise;       // 15 the target's action noise (x fSneakActionMult)
	int size;              // 16 above 1 the sight term grows by fDetectionLargeActorSizeMult per step (read from the
	                       //    looker; not read further)
	unsigned outdoors;     // 17 the looker's cell is an exterior: Dmax x fSneakExteriorDistanceMult
	unsigned combat;       // 18 the looker fights another target (fSneakCombatMod)
	int ambush;            // 19 1 the looker ambushes this target, 2 another one (fSneakAmbush*Mod)
	float* soundOut;       // 20 the formula writes its sound term here
	float* sightOut;       // 21 its sight term
	float* perceptionOut;  // 22 its Perception term
	int lookerLevel;       // 23
	int targetLevel;       // 24
	int armorPenalty;      // 25 i(Heavy|Medium)ArmorStealthPenalty, taken off the sneak value
};

// [Sight]. The four start values as set after the measurement's session 1 (F8, "After measurement session 1");
// with bOn 0 they do nothing.
struct Cfg {
	bool on = false;         // bOn: the scale
	float dayMult = 5.f;     // fDayMult: k at or above iLightDay
	float nightMult = 2.f;   // fNightMult: k at or below iLightNight
	int lightDay = 70;       // iLightDay
	int lightNight = 15;     // iLightNight
	float maxRange = 0.f;    // fMaxRange: units; a pair farther apart is not scaled; 0 = no limit
	bool sneaking = true;    // bSneaking: a sneaking target is scaled too
	bool interiors = false;  // bInteriors: a looker in an interior is scaled too
	bool playerLooks = false; // bPlayerLooks (version 29): the player's own look at an NPC is scaled too
	bool log = false;        // bLog: NVCombat_sight.csv
	int logEvery = 20;       // iLogEvery: every Nth row between NPCs; every row with the player
};

// k(light): fNightMult at or below iLightNight, fDayMult at or above iLightDay, a straight line between. With
// iLightDay at or below iLightNight there is nothing between, so no division by zero.
inline float K(const Cfg& c, int light) {
	if (light >= c.lightDay) return c.dayMult;
	if (light <= c.lightNight) return c.nightMult;
	float u = float(light - c.lightNight) / float(c.lightDay - c.lightNight);
	return c.nightMult + u * (c.dayMult - c.nightMult);
}

// Why a call is scaled or not; the log's `why`.
enum Why { kApplied = 0, kOff, kNotSeen, kInvisible, kIndoors, kSneaking, kBeyondMax, kOne, kPlayerLooks };

// Who looks at whom, as read from the pair's frame (main.cpp, SightFrameRead); the log's `who`.
enum Who { kWhoUnknown = -1, kWhoNpcs = 0, kWhoPlayerLooks = 1, kWhoPlayerSeen = 2 };

// The design's rule (F8, "The design", items 1, 4 and 5). "Seen" is the fourth argument, and a target under a
// Stealth Boy is not seen: the formula takes his sight term away (fSneakStealthBoyMult 0), and a larger d would
// only raise the Perception and sound terms. A distance that is not a number is not scaled. Version 29: the
// player's own look at an NPC (the call from 0x96C5B6, compared with fPlayerDetectActorValue) is scaled only with
// bPlayerLooks; a looker who cannot be read may be the player, so he is not scaled either.
inline int Applies(const Cfg& c, const Args& a, float k, int who) {
	if (!c.on) return kOff;
	if (!c.playerLooks && who != kWhoNpcs && who != kWhoPlayerSeen) return kPlayerLooks;
	if (!a.seen) return kNotSeen;
	if (a.invisible) return kInvisible;
	if (!a.outdoors && !c.interiors) return kIndoors;
	if (a.sneaking && !c.sneaking) return kSneaking;
	if (!(a.distance == a.distance) || (c.maxRange > 0.f && !(a.distance <= c.maxRange))) return kBeyondMax;
	if (!(k > 0.f) || k == 1.f) return kOne;
	return kApplied;
}

// The distance handed to the formula: every range at that light is k times the game's.
inline float Scaled(float distance, float k) { return distance / k; }

// Hook B's setting object holds this in place of fSneakMaxDistance's value for the radius of NPC targets (the
// code doubles it outdoors, 0x8E47A4): the game's value times the larger k, never less than the game's value, and
// with fMaxRange at most fMaxRange (exact indoors, wider than needed outdoors). `scale` is false while the scale
// is off or cannot act; the game's value then stands.
inline float RadiusValue(const Cfg& c, float game, bool scale) {
	if (!scale || !c.on) return game;
	float k = c.dayMult > c.nightMult ? c.dayMult : c.nightMult;
	float v = game * k;
	if (c.maxRange > 0.f && v > c.maxRange) v = c.maxRange;
	return v > game ? v : game;
}

// The formula's sneak value (0x642EF1 to 0x642F51): the Sneak skill, the levels' difference (target less looker)
// times iSneakLevelBonus, the start bonus (iSneakStartBonus less the target's level times
// iSneakStartBonusLevelPenatly, not below 0; 0x647B70 is the larger of two), less the armour penalty.
inline int SneakValue(const Args& a, int levelBonus, int startBonus, int startPenalty) {
	int start = startBonus - a.targetLevel * startPenalty;
	return a.sneak + (a.targetLevel - a.lookerLevel) * levelBonus + (start > 0 ? start : 0) - a.armorPenalty;
}

// Between NPCs the log keeps the first row and then every Nth; `n` counts such calls from 1.
inline bool NpcRowDue(long n, int every) { return every <= 1 || (n - 1) % every == 0; }

} // namespace sight
