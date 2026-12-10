// The movement rules of docs/movement-design.md as plain functions. Step M1: the three speeds. No game
// access here, so the same code is compiled into the plugin and into the host test.
#pragma once

#include <cmath>

namespace mv {

// eWeaponType 8 (two-hand handle: minigun, flamer) and 9 (launcher)
inline bool IsHeavyWeapon(int weaponType) { return weaponType == 8 || weaponType == 9; }

// Which weapon terms the engine's speed formula gets ([Move] iWeaponPenalty):
//   0  none: no holstered bonus, no two-hand penalty
//   1  as 0, but a drawn heavy weapon keeps the engine's penalty
//   2  the engine's rules
// `weapon` false passes no weapon; `holstered` is passed as it stands here.
struct Terms { bool weapon, holstered; };

inline Terms WeaponTerms(int mode, int weaponType, bool holstered) {
	Terms t;
	if (mode >= 2) {
		t.weapon = true;
		t.holstered = holstered;
		return t;
	}
	t.holstered = false;
	t.weapon = mode == 1 && !holstered && IsHeavyWeapon(weaponType);
	return t;
}

// The engine's result is SpeedMult / 100 x fMoveBaseSpeed x (legs, armor, sneak, weapon terms), times
// fMoveRunMult for the run. These factors put the wanted speed in the place of the base.
inline float WalkScale(float walkSpeed, float baseSpeed) {
	return baseSpeed > 0.01f ? walkSpeed / baseSpeed : 1.f;
}

inline float RunScale(float runSpeed, float baseSpeed, float runMult) {
	float engine = baseSpeed * runMult;
	return engine > 0.01f ? runSpeed / engine : 1.f;
}

// The speed the engine wants for a movement word, from its two cached speeds (swimming and flying apart)
inline float WantedSpeed(unsigned word, float walk, float run) {
	if (!(word & 0x0F)) return 0.f;
	return (word & 0x200) ? run : walk;
}

// ---- step M2: weight at the start and the stop. One number per actor, the current speed v, moves toward
// the speed the engine wants. The engine gets v where it sets the animation's pace, and keeps the last
// direction in its movement word while v falls after the keys are released.

const unsigned kWordDirections = 0x0F;   // 1 forward, 2 backward, 4 left, 8 right
const unsigned kWordWalking = 0x100, kWordRunning = 0x200, kWordGait = 0x300;

// The engine's run speed counts as the sprint when it is this far above the run speed its formula gave.
// Enhanced Movement's perk gives 1.62; a perk that adds 10 % stays a run.
const float kSprintRatio = 1.25f;

// Start values since 2026-11-26 (the user's verdict after port step S3: half the first times, which were
// 473, 242, 100 and 0.45 s).
struct WeightCfg {
	float accel = 946.f;            // units/s2 toward a walk or a run: the run from standing takes 0.22 s for 10 to 90 %
	float accelSprintLow = 484.f;   // toward the sprint while under the run speed: the run speed after 0.55 s
	float accelSprintHigh = 200.f;  // toward the sprint above the run speed: the full sprint after 1.37 s
	float stopTime = 0.225f;        // seconds for 90 to 10 % of the speed the keys were released at
	float decel = 473.f;            // units/s2 toward a lower speed while still moving (sprint to run)
	float decelAim = 1400.f;        // the same while aiming: a run reaches the aim speed in 0.12 s
	float stopEndSpeed = 20.f;      // units/s: under it the engine's own blend to standing takes over
	// units/s: under it a run plays the walk clip, so the low end is steps and not a slow run; 0 = off.
	// One value while the keys are held and one for the stop.
	float gaitSwitchStart = 0.f;
	float gaitSwitchStop = 150.f;
};

enum WeightState {
	kW_Off = 0,      // the layer is off
	kW_Idle = 1,     // standing
	kW_Steady = 2,   // moving at the wanted speed
	kW_Rise = 3,     // moving, under the wanted speed
	kW_Fall = 4,     // moving, above the wanted speed
	kW_Stop = 5,     // keys released, the last direction is kept while the speed falls
	kW_Air = 6,      // not managed: in the air
	kW_Other = 7,    // not managed: swimming, seated, knocked down, dead, VATS, controls off, after a break
};

struct Weight {
	float v = 0.f;           // the current speed, units per second
	float stopRate = 0.f;    // units/s2 of the stop that is running; 0 = none
	unsigned held = 0;       // direction and gait bits of the last word that moved
	int state = kW_Idle;
};

inline bool IsSprint(float w, float runBase, bool running) {
	return running && runBase > 1.f && w > runBase * kSprintRatio;
}

// One frame toward a higher wanted speed. Toward the sprint the rate changes at the run speed, and a
// frame that crosses it uses both rates for their share of the time.
inline float Rise(const WeightCfg& c, float v, float w, float runBase, bool running, float dt) {
	bool sprint = IsSprint(w, runBase, running);
	if (sprint && v < runBase) {
		float need = c.accelSprintLow > 0.f ? (runBase - v) / c.accelSprintLow : 0.f;
		if (need >= dt) return v + c.accelSprintLow * dt;
		v = runBase;
		dt -= need;
	}
	v += (sprint ? c.accelSprintHigh : c.accel) * dt;
	return v < w ? v : w;
}

inline void Rest(Weight& s) {
	s.v = 0.f;
	s.stopRate = 0.f;
	s.held = 0;
	s.state = kW_Idle;
}

// A frame the plugin does not manage (in the air, swimming, seated, ...): v is the engine's speed.
inline void FollowEngine(Weight& s, unsigned word, float w, int state) {
	s.v = w;
	s.stopRate = 0.f;
	s.held = (word & kWordDirections) ? word & (kWordDirections | kWordGait) : 0;
	s.state = state;
}

// One control frame of an actor on the ground. `word` is the engine's movement word, `w` the speed the
// engine wants for it (0 without a direction bit; the aim factor is in it), `runBase` the run speed
// without the sprint, `dt` the game's seconds. Returns the word the engine is to see: the same, or with
// the last direction and gait kept while the stop runs, or with the walk in place of the run under the
// gait switch.
//
// The stop falls in a straight line. From the run speed up it takes stopTime for 90 to 10 % of the speed
// the keys were released at (a run and a sprint stop in the same time); under the run speed it uses the
// run's deceleration, so a walk stops sooner. `aiming` picks the rate toward a lower speed while moving.
inline unsigned StepWeight(Weight& s, const WeightCfg& c, unsigned word, float w, float runBase, float dt,
	bool aiming = false) {
	unsigned out = word;
	if (!(dt > 0.f)) dt = 0.f;
	if (word & kWordDirections) {
		s.held = word & (kWordDirections | kWordGait);
		s.stopRate = 0.f;
		if (w > s.v) {
			s.v = Rise(c, s.v, w, runBase, (word & kWordRunning) != 0, dt);
			s.state = s.v < w ? kW_Rise : kW_Steady;
		}
		else if (w < s.v) {
			s.v -= (aiming ? c.decelAim : c.decel) * dt;
			if (s.v <= w) s.v = w;
			s.state = s.v > w ? kW_Fall : kW_Steady;
		}
		else s.state = kW_Steady;
	}
	else if (s.held && s.v > c.stopEndSpeed) {
		if (s.stopRate <= 0.f) {
			float from = s.v > runBase ? s.v : runBase;
			s.stopRate = c.stopTime > 0.001f ? from * 0.8f / c.stopTime : 1.0e9f;
		}
		s.v -= s.stopRate * dt;
		if (s.v > c.stopEndSpeed) {
			s.state = kW_Stop;
			out = (word & ~(kWordDirections | kWordGait)) | s.held;
		}
		else Rest(s);
	}
	else Rest(s);
	float gaitSwitch = s.state == kW_Stop ? c.gaitSwitchStop : c.gaitSwitchStart;
	if ((out & kWordDirections) && (out & kWordRunning) && s.v < gaitSwitch)
		out = (out & ~kWordGait) | kWordWalking;
	return out;
}

// ---- Agility (docs/movement-design.md, "Agility"; version 8). With d = Agility - 5 and Agility cut to 1 to
// 10: the run speed (and the sprint on top of it) and the walk speed change by a share per point, and the
// player's start and stop are quicker or slower by a share per point.
struct AgilityCfg {
	float runPerPoint = 0.025f;     // the Wild Card list's value for its own rule
	float walkPerPoint = 0.f;       // a walk is a pace a person chooses
	float accelPerPoint = 0.06f;
};

const float kAgilityMid = 5.f;

inline float CutAgility(float agility) {
	if (!(agility == agility)) return kAgilityMid;          // not a number: no effect
	return agility < 1.f ? 1.f : agility > 10.f ? 10.f : agility;
}

// The factor on a speed: 1 + d x perPoint.
inline float AgilitySpeedFactor(float agility, float perPoint) {
	float f = 1.f + (CutAgility(agility) - kAgilityMid) * perPoint;
	return f < 0.1f ? 0.1f : f;
}

// The factor on the player's start and stop, cut to 0.5 to 2.
inline float AgilityAccelFactor(float agility, float perPoint) {
	float f = 1.f + (CutAgility(agility) - kAgilityMid) * perPoint;
	return f < 0.5f ? 0.5f : f > 2.f ? 2.f : f;
}

// The weight settings for that factor: the four rates times it, the stop time over it. decelAim follows
// the aim camera's time and stays.
inline WeightCfg ScaleWeight(WeightCfg c, float factor) {
	if (!(factor > 0.f)) return c;
	c.accel *= factor;
	c.accelSprintLow *= factor;
	c.accelSprintHigh *= factor;
	c.decel *= factor;
	c.stopTime /= factor;
	return c;
}

// ---- angles, for probe T and step M3. Radians; the game's heading runs clockwise from north, 0 to 2 pi.
const float kPi = 3.14159265358979f;

inline float WrapPi(float a) {            // into -pi .. pi
	while (a > kPi) a -= 2.f * kPi;
	while (a < -kPi) a += 2.f * kPi;
	return a;
}

inline float Wrap2Pi(float a) {           // into 0 .. 2 pi
	while (a >= 2.f * kPi) a -= 2.f * kPi;
	while (a < 0.f) a += 2.f * kPi;
	return a;
}

inline float Radians(float degrees) { return degrees * kPi / 180.f; }

// ---- step M3 (version 11): the turn toward the direction of travel (docs/movement-design.md, "M3"). The
// body's yaw is the player's real heading. The view is the heading plus a channel the plugin writes (the
// seated rotation), so the body can turn while the view stays. No game access here: the caller reads the
// heading and the view and writes the heading and the channel after each step.
const unsigned kWordForward = 1, kWordBackward = 2, kWordLeft = 4, kWordRight = 8;
const unsigned kWordTurnBits = 0x30;       // the engine's turn-on-the-spot bits
const unsigned kWordKeyboard = 0x40;       // the keys made the word; clear in a word the pad's stick made

struct TurnCfg {
	float tauRun = 0.29f;       // seconds: the turn's time constant at run speed (45 degrees of 90 after 0.2 s)
	float tauStand = 0.14f;     // the same from standing; between the two by speed
	float aimTurnTime = 0.1f;   // seconds for the body to come to the view on aim (an attack brings it at once)
	float pivotAngle = 135.f;   // degrees: a wanted direction further than this from the body, at speed, is a reverse
	float attackHold = 1.f;     // seconds the body stays with the view after the last attack frame
};

enum TurnMode {
	kT_Off = 0,      // the layer is off
	kT_View = 1,     // the body is the view's: nothing is written, the engine's word passes
	kT_Rule = 2,     // the body turns toward the keys (or stands while the view turns around it)
	kT_Closing = 3,  // the body comes to the view within aimTurnTime
	kT_Brake = 4,    // a reverse: no direction is passed until the speed is under a quarter of the run speed
	kT_Pivot = 5,    // a reverse: the turn after the brake, at the standing rate
};

struct Turn {
	bool own = false;        // the body's yaw is the plugin's: the caller writes the heading and the channel
	float body = 0.f;        // the body's yaw as last decided, radians, 0 to 2 pi
	int phase = 0;           // the reverse: 0 none, 1 the brake, 2 the turn after it
	float closeLeft = 0.f;   // seconds left of a closing to the view; 0 = none runs
	float hold = 0.f;        // seconds left of the attack hold
	float want = -1.f;       // the wanted direction of this frame, or -1 when there is none (for the log)
	int mode = kT_Off;
};

struct TurnIn {
	float view = 0.f;        // the view's yaw now: the heading plus the channel
	float heading = 0.f;     // the player's heading now
	unsigned word = 0;       // the engine's movement word
	float v = 0.f;           // the current speed, units per second
	float runSpeed = 0.f;    // the run speed without the sprint
	float dt = 0.f;
	bool snap = false;       // the body is the view at once (first person, seated, VATS, dialogue, ...)
	bool toView = false;     // the body goes to the view within aimTurnTime (aim, swimming, controls off)
	bool attacking = false;  // an attack runs: the body is the view at once (version 13), and the hold starts again
	bool canBrake = false;   // a reverse may brake first: on the ground, with the weight layer managing the speed
	// Version 20, the pad (docs/movement-design.md, "M3", "The pad"). `pad`: the stick made the word (PadWord)
	// and the pad's rule is on. A direction the step writes into such a word comes with kWordKeyboard, so the
	// engine moves the character by the word and not along the stick as seen from the body.
	bool pad = false;
	bool haveStick = false;  // `stick` holds the stick's angle; without it the word's one direction bit is the direction
	float stick = 0.f;       // radians clockwise from forward, as KeysAngle gives for the keys
};

struct TurnOut {
	unsigned word = 0;       // the word the engine (and the weight layer) is to see
	bool released = false;   // the body was the plugin's and is the view's from this frame on
};

// The view's yaw from what the game holds (version 13; docs/movement-design.md, "M3", "The shot"): the
// heading plus the seated rotation. Whoever turns the player between two control frames turns the heading
// by an angle. A script reads the heading and writes it back with its angle added (B42 Recoil does, in each
// frame of a recoil), and the engine's own turn (0x931D30: the mouse, the stick) does the same since version
// 13 hides the seated rotation from it (main.cpp, TurnByLookHook). The view has then turned by that angle.
// Version 12 took every heading it had not left as the view itself, which was right for the engine's turn
// as it was (look heading + angle) and wrong for a script's: the view jumped to the body.
// One case is not a turn: the player was put in another place and given a heading with it (a door, a
// script's MoveTo). That heading is where the player faces there, so it is the view, and the caller makes
// it the body's yaw as well (PlaceTurn).
// `left` is the heading as the caller's last write left it and `haveLeft` says there is one; `placed` says
// the player is further from the place of that write than a frame of travel explains (FarApart).
const float kHeadingMoved = 0.0001f;       // radians: a heading further than this from `left` was written by others
const float kPlacedDistance = 256.f;       // units: sprinting covers 44 in a frame of 0.1 s
inline bool HeadingMoved(float heading, bool haveLeft, float left) {
	return haveLeft && fabsf(WrapPi(heading - left)) > kHeadingMoved;
}
inline bool FarApart(const float* a, const float* b) {
	float x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2];
	return x * x + y * y + z * z > kPlacedDistance * kPlacedDistance;
}
inline float ViewYaw(float heading, float seat, bool haveLeft, float left, bool placed) {
	return placed && HeadingMoved(heading, haveLeft, left) ? Wrap2Pi(heading) : Wrap2Pi(heading + seat);
}

// A seated rotation the caller wrote and another plugin has cut (version 14; docs/movement-design.md, "M3",
// "The talk"). Stewie's Tweaks (bTurnFurtherWhileSeated) cuts the field to +-2 rad at the end of every switch
// to first person: it is the limit that tweak gives a seated player's look in first person. While the player
// stands the field is the caller's angle from the body to the view, and a cut one would move the view toward
// the body by up to 65 degrees. True when `found` is exactly that limit on the side of `wrote` and `wrote`
// lies beyond it: the caller then puts its own value back.
const float kSeatCut = 2.f;                // radians (the tweak writes the constant itself)
inline bool SeatCut(float found, float wrote) {
	return (wrote > kSeatCut && found == kSeatCut) || (wrote < -kSeatCut && found == -kSeatCut);
}

// A seated rotation the caller wrote and the engine has cleared (version 15; docs/movement-design.md, "M3",
// "The seat"). The engine writes zero into the field when the player takes a seat, and where a sit ends or
// fails (its function 0x5098C0, six callers). It expects zero there for a standing player, so the write is
// not meant to move the view. True when `found` is exactly zero and `wrote` was an angle: the caller then
// keeps the view and brings the body to it.
inline bool SeatCleared(float found, float wrote) {
	return found == 0.f && fabsf(wrote) > kHeadingMoved;
}
// Seconds the body stays with the view after such a clearing (the caller sets Turn::hold): the engine places
// the player at the seat in the frames that follow, and a body turning to the keys in between would be turned
// back by the plugin against the heading the seat gives. A drawn weapon is put away before the player sits,
// 0.67 s in version 14's run.
const float kSeatHold = 2.f;

// The getting up after a knockdown (version 17; docs/movement-design.md, "M3", "The getting up"). While the
// player is knocked down the engine's heading setter does nothing, so the mouse, a script and the plugin
// cannot turn the heading. The engine itself writes a new one, once, in the frame the character starts to get
// up: the way the body came to lie (the logs of version 15's run: +88.16, -4.43 and -14.9 degrees), with the
// place unchanged. The camera turned by that angle in one frame, with no input from the player.
// GetUpTurn is that angle: how far the heading moved since the camera frame before, or zero when it did not
// move or the player is in another place (a heading that comes with a new place is where the player faces
// there). GetUpSeat is the seated rotation that gives the angle back, so the view stays where it was.
inline float GetUpTurn(float heading, float before, const float* pos, const float* posBefore) {
	float turn = WrapPi(heading - before);
	return fabsf(turn) > kHeadingMoved && !FarApart(pos, posBefore) ? turn : 0.f;
}
inline float GetUpSeat(float seat, float turn) { return WrapPi(seat - turn); }

// The keys' angle from a word's direction bits, clockwise from forward: W 0, D 90, S 180, A -90 degrees,
// two keys between. False when no direction is left (none set, or opposite ones).
inline bool KeysAngle(unsigned word, float& angle) {
	int y = ((word & kWordForward) ? 1 : 0) - ((word & kWordBackward) ? 1 : 0);
	int x = ((word & kWordRight) ? 1 : 0) - ((word & kWordLeft) ? 1 : 0);
	if (!x && !y) return false;
	angle = atan2f(float(x), float(y));
	return true;
}

// The direction bits nearest to an angle (clockwise from forward): one of the word's eight directions.
inline unsigned DirectionBits(float angle) {
	static const unsigned kBits[8] = { kWordForward, kWordForward | kWordRight, kWordRight, kWordBackward | kWordRight,
		kWordBackward, kWordBackward | kWordLeft, kWordLeft, kWordForward | kWordLeft };
	int i = int(floorf(WrapPi(angle) / (kPi / 4.f) + 0.5f));
	return kBits[((i % 8) + 8) % 8];
}

// ---- version 20: the pad (docs/movement-design.md, "M3", "The pad"; engine.h, kMoveKeyboard).
// A word the pad's stick made: no kWordKeyboard and a direction. The engine sets one direction bit in it, the
// stick's nearer axis, and moves the character along the stick itself as seen from the body.
inline bool PadWord(unsigned word) { return !(word & kWordKeyboard) && (word & kWordDirections); }

// One axis of the stick as the engine's control function cuts it (0x941147 to 0x9411CF): a raw value whose
// absolute value is under 7849 is zero, the rest is whole hundredths of the full push, cut toward zero.
const int kStickDeadZone = 7849;
inline float StickAxis(int raw) {
	if (raw > -kStickDeadZone && raw < kStickDeadZone) return 0.f;
	return float(raw * 100 / 32767) / 100.f;
}

// The stick's angle, clockwise from forward (x to the right, y forward). False with both axes at zero.
inline bool StickAngle(float x, float y, float& angle) {
	if (x == 0.f && y == 0.f) return false;
	angle = atan2f(x, y);
	return true;
}

// Whether a stick's angle can be the one the engine made the word from: within a quarter turn of the word's
// direction bit. The engine takes forward or backward within 59.5 degrees of that axis (fForwardBias 1.7) and
// left or right within 30.5; a quarter turn holds for any bias. An angle that does not fit comes from values
// the control function did not see (another plugin's, or a state read at another moment), and the caller then
// keeps the word's own direction.
inline bool StickFits(unsigned word, float angle) {
	float bit = 0.f;
	return KeysAngle(word, bit) && fabsf(WrapPi(angle - bit)) <= kPi / 2.f + 0.001f;
}

// The one direction bit nearest to an angle (clockwise from forward): forward, right, backward or left.
inline unsigned DirectionBit(float angle) {
	static const unsigned kBits[4] = { kWordForward, kWordRight, kWordBackward, kWordLeft };
	int i = int(floorf(WrapPi(angle) / (kPi / 2.f) + 0.5f));
	return kBits[((i % 4) + 4) % 4];
}

// The turn's time constant for a speed: tauStand at rest, tauRun from the run speed up.
inline float TurnTau(const TurnCfg& c, float v, float runSpeed) {
	float k = runSpeed > 1.f ? v / runSpeed : 1.f;
	k = k < 0.f ? 0.f : k > 1.f ? 1.f : k;
	return c.tauStand + (c.tauRun - c.tauStand) * k;
}

// One control frame. Afterwards: while s.own, the caller writes s.body as the heading and view - s.body
// into the channel; when the result says released, it writes the view as the heading and zero into the
// channel, once; otherwise it writes nothing.
//
// The rule (s.mode kT_Rule): the wanted direction is the view plus the keys' angle; the body turns toward
// it by the share 1 - exp(-dt / tau) of what is left, and the engine gets "forward" as the only direction.
// With no key the body keeps its yaw, so the view turns around the standing character. A wanted direction
// more than pivotAngle from the body at speed is a reverse in three phases, so the speed does not swing
// around the threshold: the brake (no direction is passed, the weight layer's stop runs, the body keeps its
// yaw) until the speed is under a quarter of the run speed, then the turn at the standing rate, and the
// plain rule again under 45 degrees.
//
// Version 20, a pad frame (in.pad): the stick's own angle stands in for the keys' (in.stick; the word carries
// one bit, the stick's nearer axis), and every word the step writes a direction into, or takes the direction
// out of, gets kWordKeyboard: the engine then moves the character along the word's direction, as it does for
// the keys. Left without that bit, it moves the character along the stick as seen from the body, and a body
// turned to face the travel ran backward (version 19, on the pad). While the body is the view's (kT_View) the
// word passes as the engine made it, and the stick moves the character as in the unmodded game. During a
// closing the word gets one direction bit, not two: the engine's sideways share of a two-key word takes its
// speed from a vector that holds the stick's values on a pad frame (0x9EA0EF).
inline TurnOut StepTurn(Turn& s, const TurnCfg& c, const TurnIn& in) {
	TurnOut out;
	out.word = in.word;
	float dt = in.dt > 0.f ? in.dt : 0.f;
	s.want = -1.f;
	if (in.attacking) s.hold = c.attackHold;
	else if (s.hold > 0.f) s.hold = s.hold > dt ? s.hold - dt : 0.f;

	float keys = 0.f;
	bool moving = KeysAngle(in.word, keys);
	if (moving && in.pad && in.haveStick) keys = in.stick;
	bool toView = in.toView || in.attacking || s.hold > 0.f;
	// An attack brings the body to the view at once (version 13): a script that reads the player's heading
	// when the shot leaves, and compares later headings with it, then reads the view (B42 Recoil's return).
	if (in.snap || in.attacking || (toView && !s.own)) {
		out.released = s.own;
		s.own = false;
		s.phase = 0;
		s.closeLeft = 0.f;
		s.body = Wrap2Pi(in.view);
		s.mode = kT_View;
		return out;
	}
	if (toView) {
		s.phase = 0;
		float diff = WrapPi(in.view - s.body);
		if (s.closeLeft <= 0.f) s.closeLeft = c.aimTurnTime;
		// the tenth of a millisecond keeps the last frame from depending on how the frame times add up
		if (dt >= s.closeLeft - 0.0001f || fabsf(diff) < 0.0005f) {
			out.released = true;
			s.own = false;
			s.closeLeft = 0.f;
			s.body = Wrap2Pi(in.view);
			s.mode = kT_View;
			return out;
		}
		s.body = Wrap2Pi(s.body + diff * dt / s.closeLeft);
		s.closeLeft -= dt;
		// until the body is there, the engine moves it in the direction nearest to the keys' as seen from it
		if (moving && in.pad)
			out.word = (in.word & ~kWordDirections) | DirectionBit(in.view + keys - s.body) | kWordKeyboard;
		else if (moving) out.word = (in.word & ~kWordDirections) | DirectionBits(in.view + keys - s.body);
		s.mode = kT_Closing;
		return out;
	}

	s.closeLeft = 0.f;
	if (!s.own) {
		s.own = true;
		s.body = Wrap2Pi(in.heading);
		s.phase = 0;
	}
	out.word = in.word & ~kWordTurnBits;
	s.mode = kT_Rule;
	if (!moving) {
		s.phase = 0;
		return out;
	}
	if (in.pad) out.word |= kWordKeyboard;     // the brake's word and the rule's "forward" both move by the word
	float wanted = in.view + keys;
	s.want = Wrap2Pi(wanted);
	float diff = WrapPi(wanted - s.body);
	float pivot = Radians(c.pivotAngle), quarter = in.runSpeed * 0.25f;
	if (s.phase == 0 && in.canBrake && fabsf(diff) > pivot && in.v > quarter) s.phase = 1;
	if (s.phase == 1) {
		if (fabsf(diff) <= pivot) s.phase = 0;                    // the keys came back
		else if (!in.canBrake || in.v <= quarter) s.phase = 2;
		else {
			out.word &= ~kWordDirections;
			s.mode = kT_Brake;
			return out;
		}
	}
	if (s.phase == 2 && fabsf(diff) < Radians(45.f)) s.phase = 0;
	float tau = s.phase == 2 ? c.tauStand : TurnTau(c, in.v, in.runSpeed);
	float share = tau > 0.0001f ? 1.f - expf(-dt / tau) : 1.f;
	s.body = Wrap2Pi(s.body + diff * share);
	out.word = (out.word & ~kWordDirections) | kWordForward;
	if (s.phase == 2) s.mode = kT_Pivot;
	return out;
}

// The player was put in another place with a heading (ViewYaw): the body's yaw is that heading, and a
// reverse or a closing that ran belongs to the place before.
inline void PlaceTurn(Turn& s, float heading) {
	s.body = Wrap2Pi(heading);
	s.phase = 0;
	s.closeLeft = 0.f;
}

} // namespace mv
