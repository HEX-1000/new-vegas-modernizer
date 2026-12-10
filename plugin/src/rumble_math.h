// Versions 31 and 32 (docs/feature-plan.md, F6, "Rumble, read and designed", "The death rumble, read and designed"): the
// pure parts of [Rumble]. No game access
// here; plugin/test/test_math.cpp tests these, plugin/test/test_stub.cpp the same through the DLL.
#pragma once

namespace rumble {

// The engine's one rumble function, 0xA255B0 (thiscall, the input object in ECX; seven stack arguments, ret 0x1C):
// (float left, float right, int ms, int a4, int a5, bool a6, bool force). Each call is sorted by its return address.
enum Kind {
	kStruck,      // a hit on the player that is not blocked, outside VATS
	kPain,        // the player's pain reaction; a fall with damage comes here too
	kBlock,       // the player is the target in the hit function's block branch
	kShake,       // the camera shake (an explosion, a shake from text)
	kMeleeHit,    // the player's hit without a projectile lands (three calls, two in VATS)
	kHitBlocked,  // the player is the attacker in the block branch, no projectile
	kLockpick,    // the lock menu, on a pad
	kFire,        // the player's shot (two calls in the weapon's fire function)
	kScript,      // the script command SetRumble (JAM's weapon wheel, any mod's script)
	kOther,       // every call that does not come from the 13 places: a plugin's (Stewie's Pip-Boy tabs)
	kKinds
};

// The INI's key and the log's word for each kind, in the order of Kind.
static const char* const kKeys[kKinds] = { "fStruck", "fPain", "fBlock", "fShake", "fMeleeHit", "fHitBlocked", "fLockpick",
	"fFire", "fScript", "fOther" };
static const char* const kNames[kKinds] = { "struck", "pain", "block", "shake", "melee hit", "hit blocked", "lock pick",
	"fire", "script", "other" };

// The 13 calls of 0xA255B0 in the exe, read in its image of 2026-11-25, and the kind of each. A call's return address
// is its address plus 5.
const int kCalls = 13;
static const unsigned kCallSites[kCalls] = { 0x0052412F, 0x0052416F, 0x005DB19C, 0x0078F571, 0x0078FC36, 0x0089C72D,
	0x0089C7AD, 0x0089CF2E, 0x0089CFCE, 0x0089D040, 0x0089D0AA, 0x008A7F06, 0x008D1B22 };
static const int kCallKinds[kCalls] = { kFire, kFire, kScript, kLockpick, kLockpick, kBlock, kHitBlocked, kStruck, kMeleeHit,
	kMeleeHit, kMeleeHit, kPain, kShake };

// The call place a return address belongs to (0 to 12), or -1.
inline int PlaceOf(unsigned returnAddress) {
	for (int i = 0; i < kCalls; i++)
		if (returnAddress == kCallSites[i] + 5) return i;
	return -1;
}
inline int KindOf(unsigned returnAddress) {
	int i = PlaceOf(returnAddress);
	return i < 0 ? kOther : kCallKinds[i];
}

inline const char* NameOf(int kind) { return kind >= 0 && kind < kKinds ? kNames[kind] : "?"; }

// [Rumble]. The built-in values are the design's: hits, pain (and so a fall), blocks, the shake, the player's melee
// impact and the lock pick on; shots, scripts and other plugins off. With bOn 0 every call passes unchanged.
struct Cfg {
	bool on = false;    // bOn: the keys act
	bool log = false;   // bLog: one line in NVCombat.log per call
	float k[kKinds] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 0.f, 0.f, 0.f };
	// Version 32: the plugin's own rumble at the player's death (fDeath, both motors, 0 is none; fDeathTime in seconds)
	float death = 0.f;
	float deathTime = 0.8f;
};

// What happens to one call.
enum Verdict { kPassed, kScaled, kDropped };
struct Result {
	int verdict = kPassed;
	float left = 0.f, right = 0.f;   // what the engine's function gets (for kDropped: the call does not reach it)
};

// A strength times the kind's key, cut to 1 (full speed).
inline float Scaled(float strength, float k) {
	float v = strength * k;
	return v > 1.f ? 1.f : v;
}

// The rule: with bOn 0 the call passes as it came. Else a key of 0 drops it (a negative key or one that is not a
// number reads as 0), and any other key multiplies both strengths, a product above 1 being 1. A call whose two
// strengths come out as they came is passed, else scaled.
inline Result Apply(const Cfg& c, int kind, float left, float right) {
	Result r;
	r.left = left;
	r.right = right;
	if (!c.on) return r;
	float k = kind >= 0 && kind < kKinds ? c.k[kind] : c.k[kOther];
	if (!(k > 0.f)) {
		r.verdict = kDropped;
		return r;
	}
	r.left = Scaled(left, k);
	r.right = Scaled(right, k);
	r.verdict = r.left == left && r.right == right ? kPassed : kScaled;
	return r;
}

// bLog: the first kLogLines calls get a line each; after that the calls are only counted, and the exit line gives the
// count per kind and the calls that got no line.
const int kLogLines = 400;
inline bool LineDue(long call) { return call <= kLogLines; }

// ---- version 32 (docs/feature-plan.md, F6, "The death rumble, read and designed", "Version 32, to build"): the engine
// asks for no rumble when the player dies (the pain function returns early for a dying actor), so the plugin makes one.
// The player's life state (actor +0x108): 1 and 2 are the dying and the dead.
inline bool Dying(unsigned life) { return life == 1 || life == 2; }

// A death starts in the frame in which the state is 1 or 2 after a frame in which it was neither.
inline bool DeathDue(unsigned previous, unsigned now) { return Dying(now) && !Dying(previous); }

// The last frame's state, kept frame to frame. The first frame after the plugin's start and the first after a frame
// without a valid player only note the state and send nothing: a load into a dead player or a player read for the first
// time is no death the user saw start.
struct DeathWatch {
	bool known = false;
	unsigned last = 0;
	// `valid`: the player could be read this frame. True in the frame a death starts.
	bool Step(bool valid, unsigned life) {
		if (!valid) {
			known = false;
			return false;
		}
		const bool due = known && DeathDue(last, life);
		known = true;
		last = life;
		return due;
	}
};

// fDeath to both motors' strength: below 0 (or not a number) is 0, above 1 is 1.
inline float DeathStrength(float f) {
	if (!(f > 0.f)) return 0.f;
	return f > 1.f ? 1.f : f;
}

// fDeathTime in seconds to the call's milliseconds: 0.1 to 2 s (not a number reads as the built-in 0.8 s). The cap of
// 2 s: whether the rumble timers run during the reload's loading screen was not read.
const float kDeathTimeMin = 0.1f, kDeathTimeMax = 2.f, kDeathTimeBuiltIn = 0.8f;
inline int DeathMs(float seconds) {
	if (!(seconds == seconds)) seconds = kDeathTimeBuiltIn;
	if (seconds < kDeathTimeMin) seconds = kDeathTimeMin;
	if (seconds > kDeathTimeMax) seconds = kDeathTimeMax;
	return int(seconds * 1000.f + 0.5f);
}

} // namespace rumble
