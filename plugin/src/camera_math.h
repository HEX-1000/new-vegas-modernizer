// The camera rules of docs/camera-design.md as plain functions. No game access here, so the same code is
// compiled into the plugin and into the host test (plugin/test/test_math.cpp).
#pragma once

#include <cmath>

namespace cam {

const float kPi = 3.14159265358979f;

inline float Clamp(float x, float lo, float hi) { return x < lo ? lo : x > hi ? hi : x; }

// aim weight a from the transition variable u in [0, 1]
inline float Smoothstep(float u) {
	u = Clamp(u, 0.f, 1.f);
	return u * u * (3.f - 2.f * u);
}

// One frame of the aim transition: u rises at 1 / inTime while aim is on, falls at 1 / outTime while off.
inline float StepAim(float u, bool on, float dt, float inTime, float outTime) {
	if (dt <= 0.f) return u;
	u += on ? dt / inTime : -dt / outTime;
	return Clamp(u, 0.f, 1.f);
}

// FOV(a) = 2 atan(tan(rest / 2) / zoom^a), in the engine's FOV number (degrees). The zoom grows
// geometrically with a, so the picture's size on a log scale follows a.
inline float AimFov(float restFov, float zoom, float a) {
	float half = restFov * 0.5f * kPi / 180.f;
	return 2.f * atanf(tanf(half) / powf(zoom, a)) * 180.f / kPi;
}

// How far the camera moves forward along its view axis. b = how far the engine's camera is behind the eye
// point along that axis. Zero once the engine's camera is closer than the aim distance; never passes the eye.
inline float Advance(float a, float b, float aimDistance) {
	float room = b - aimDistance;
	return room > 0.f ? a * room : 0.f;
}

// Outside aim the engine's value keeps its ratio to the player's FOV setting.
inline float RestScaled(float engineFov, float restFov, float baseFov) { return engineFov * restFov / baseFov; }

// Version 51: the zoom that gives the same aim FOV from another rest FOV: tan(new / 2) / zoom' = tan(rest / 2) / zoom.
inline float ZoomFor(float restFov, float zoom, float newRestFov) {
	return zoom * tanf(newRestFov * 0.5f * kPi / 180.f) / tanf(restFov * 0.5f * kPi / 180.f);
}

// Version 51: the world FOV in first person from the menu's slider. The engine zooms from its own FOV (base) to the
// weapon's sight FOV, an absolute value (0x95DE30). At rest the picture gets `first`; at the sight FOV and below it
// (a weapon mod's zoom, a scope) it gets the engine's own value, so an aim looks as it does without the slider; between
// the two it goes evenly. An aim never widens the picture. Above base (another mod's widening) the difference is kept.
inline float FirstFov(float engineFov, float baseFov, float first, float sightFov) {
	if (first == baseFov) return engineFov;
	if (engineFov >= baseFov) return engineFov + (first - baseFov);
	float out;
	if (!(sightFov > 1.f && sightFov < baseFov)) out = RestScaled(engineFov, first, baseFov);
	else if (engineFov <= sightFov) out = engineFov;
	else out = sightFov + (engineFov - sightFov) * (first - sightFov) / (baseFov - sightFov);
	return out < first ? out : first;
}

enum WeaponClass { kClass_None = 0, kClass_Pistol = 1, kClass_Rifle = 2 };

// eWeaponType: 3 one-hand pistol, 4 one-hand energy pistol; 5 rifle, 6 automatic, 7 energy rifle,
// 8 two-hand handle, 9 launcher; 0 to 2 melee and 10 to 13 thrown and mines have no aim camera.
inline WeaponClass ClassOf(int weaponType) {
	if (weaponType == 3 || weaponType == 4) return kClass_Pistol;
	if (weaponType >= 5 && weaponType <= 9) return kClass_Rifle;
	return kClass_None;
}

// First / third person FOV weight v in [0, 1]: moves to its target over switchTime, or jumps on a cut.
inline float StepView(float v, float target, float dt, float switchTime, bool snap) {
	if (snap) return target;
	if (dt <= 0.f) return v;
	float step = dt / switchTime;
	if (v < target) return v + step > target ? target : v + step;
	return v - step < target ? target : v - step;
}

// The same weight while the engine moves its camera between the eye and the chase distance (the view key):
// how far the camera has come. `behind` is the camera's distance behind the eye along the view axis.
inline float TravelWeight(float behind, float chase) {
	return chase > 1.f ? Clamp(behind / chase, 0.f, 1.f) : 0.f;
}

// Shoulder swap (docs/camera-design.md, "Shoulder swap"; version 8). p is 0 on the right shoulder and 1 on
// the left. It moves toward the wanted shoulder at 1 / swapTime, so a press during the glide turns it back
// from where it is.
inline float StepSwap(float p, bool left, float dt, float swapTime) {
	if (dt <= 0.f) return p;
	if (swapTime <= 0.001f) return left ? 1.f : 0.f;
	p += left ? dt / swapTime : -dt / swapTime;
	return Clamp(p, 0.f, 1.f);
}

// The factor on the rest side: +1 on the right shoulder, -1 on the left, by smoothstep between them.
inline float SwapSign(float p) { return 1.f - 2.f * Smoothstep(p); }

// Power armor (docs/camera-design.md, "Power armor"; version 9). A body of this scale or larger has an aim
// side and an aim distance of its own. A scale that is not a number is not large.
inline bool LargeBody(float scale, float minScale) { return scale >= minScale; }

// The side before the swap's sign: the rest side at aim weight 0, the aim side at 1. Until version 16 only a
// large body had an aim side; since version 17 every body has one ([Aim] fSide), so the rest pose can stand
// further to the side than the aim picture has room for.
inline float AimSide(float restSide, float aimSide, float a) {
	return restSide + Clamp(a, 0.f, 1.f) * (aimSide - restSide);
}

// Sneak walk at aim (docs/camera-design.md, "Sneak walk at aim"; version 16). The sneak walk carries the
// upper body higher than the still sneak and the eye point does not follow, so at the aim distance the head
// leaves the picture. p in [0, 1] is how far the camera has gone up: it rises at 1 / inTime while the player
// sneaks and walks and falls at 1 / outTime otherwise. A time of zero is a jump.
inline float StepRaise(float p, bool on, float dt, float inTime, float outTime) {
	if (dt <= 0.f) return p;
	if (on) p = inTime > 0.001f ? p + dt / inTime : 1.f;
	else p = outTime > 0.001f ? p - dt / outTime : 0.f;
	return Clamp(p, 0.f, 1.f);
}

// The height to write. Version 18: the height goes from the rest height to the aim height with the aim weight,
// as the side goes to the aim side ([Aim] fHeight; docs/camera-design.md, "Aim height"), so a lower rest pose
// keeps the aim picture. On top of it, the sneak walk's raise times the aim weight and the walk's weight. At
// rest the camera is far enough behind for the head to show, so without the aim nothing moves.
inline float AimHeight(float restHeight, float aimHeight, float raise, float a, float p) {
	a = Clamp(a, 0.f, 1.f);
	return restHeight + a * (aimHeight - restHeight) + raise * a * Smoothstep(p);
}

// Version 19: the aim height by weapon class and state (docs/camera-design.md, "Aim height by weapon class and
// state"). One weapon class's row: the height at full aim standing, the height at full aim sneaking, and what
// the sneak walk adds to the sneaking height.
struct AimRow { float stand, sneak, walkRaise; };

// The rifle's row for a rifle, the pistol's for every other class. A class of none never aims, so its row is
// never shown.
inline const AimRow& RowOf(const AimRow& pistol, const AimRow& rifle, int cls) {
	return cls == kClass_Rifle ? rifle : pistol;
}

// The height at full aim before the sneak walk's raise: from the standing height to the sneaking one with the
// sneak's weight q in [0, 1] (StepRaise moves it, both ways in one time), by smoothstep.
inline float StanceHeight(const AimRow& row, float q) {
	return row.stand + Smoothstep(q) * (row.sneak - row.stand);
}

// The height to write for a row: AimHeight with the row's stance height and the row's raise.
inline float RowHeight(float restHeight, const AimRow& row, float a, float q, float p) {
	return AimHeight(restHeight, StanceHeight(row, q), row.walkRaise, a, p);
}

// Version 18, the view key (docs/camera-design.md, "The view key and the chase distance"). At the key's press
// the engine stores the chase distance, and at its release it switches the view only if the chase distance is
// still that number. So while the key is down the distance of a frame is the one the engine has, and the
// plugin writes none. An engine value that is not a usable distance is not taken.
inline float HeldDistance(bool keyDown, float engineChase, float wanted) {
	return keyDown && engineChase > 1.f && engineChase < 10000.f ? engineChase : wanted;
}

// ---- Version 17: the dynamic camera (docs/camera-design.md, "Dynamic camera"). Two layers add small changes
// of side, height, distance and FOV to the rest pose: the state layer (a weapon is drawn, the player sneaks,
// the player sprints) and the motion layer (the camera trails the player's travel). Every moving value follows
// its target through a critically damped spring.

// A value on a critically damped spring: no overshoot from rest, and the same curve at every frame rate (the
// step below is the exact solution for a target that stands still during the step).
struct Spring {
	float x = 0.f;           // the value
	float v = 0.f;           // its rate, per second
};

// `time` is the seconds after which 95 % of a step is done: (1 + wt) exp(-wt) = 0.05 at wt = 4.7439.
const float kSpring95 = 4.7439f;

inline void StepSpring(Spring& s, float target, float time, float dt) {
	if (!(dt > 0.f)) return;
	if (!(time > 0.001f)) {
		s.x = target;
		s.v = 0.f;
		return;
	}
	float w = kSpring95 / time;
	float y = s.x - target;
	float e = expf(-w * dt);
	float k = (s.v + w * y) * dt;
	s.x = target + (y + k) * e;
	s.v = (s.v - w * k) * e;
}

// One row of the state layer: what it adds to the rest pose at weight 1, and its spring's time.
struct DynRow { float side, height, distance, fov, time; };

// Start values of the design (2026-11-29), open to the take.
struct DynCfg {
	float strength = 1.f;        // scales both layers: 0 the rest pose only, 1 subtle, 2 strong
	DynRow drawn = { 6.f, -3.f, -15.f, 0.f, 0.6f };
	DynRow sneak = { 4.f, 0.f, -15.f, 0.f, 0.6f };
	DynRow sprint = { 0.f, -2.f, 12.f, 4.f, 0.8f };
	float sprintFrom = 1.05f;    // the sprint's weight is 0 up to this multiple of the run speed
	float sprintFull = 1.30f;    //   and 1 from this one
	float trailForward = 10.f;   // units the distance grows at the run speed forward
	float trailBackward = 6.f;   // units it shrinks at the run speed backward
	float trailSide = 6.f;       // units the side moves against a side step at the run speed
	float trailFov = 2.f;        // degrees the FOV widens at the run speed
	float trailTime = 0.25f;     // seconds: the motion layer's spring
	float maxSide = 10.f;        // the motion layer's limits, so the character stays in the picture
	float maxIn = 10.f;
	float maxOut = 20.f;
	float maxFov = 6.f;
};

struct DynState {
	Spring drawn, sneak, sprint;         // the rows' weights, 0 to 1
	Spring side, distance, fov;          // the motion layer's values
};

struct DynIn {
	bool drawn = false;      // a weapon is out
	bool sneaking = false;
	float forward = 0.f;     // the player's travel along the camera's view axis, as a share of the run speed
	float right = 0.f;       // the same to the camera's right
	float dt = 0.f;
};

// What the two layers add at this moment, before the aim takes its share away. `side` belongs to the shoulder
// (the caller turns its sign with the shoulder swap); `trailSide` is in the camera's own right and keeps its
// sign on either shoulder.
struct DynOut {
	float side = 0.f, height = 0.f, distance = 0.f, fov = 0.f;
	float trailSide = 0.f;
};

// The sprint's weight from the speed as a share of the run speed.
inline float SprintWeight(float ratio, float from, float full) {
	if (!(full > from)) return ratio >= from ? 1.f : 0.f;
	return Clamp((ratio - from) / (full - from), 0.f, 1.f);
}

// One camera frame of both layers.
inline void StepDynamic(DynState& s, const DynCfg& c, const DynIn& in) {
	float fwd = in.forward == in.forward ? in.forward : 0.f, right = in.right == in.right ? in.right : 0.f;
	float speed = sqrtf(fwd * fwd + right * right);
	StepSpring(s.drawn, in.drawn ? 1.f : 0.f, c.drawn.time, in.dt);
	StepSpring(s.sneak, in.sneaking ? 1.f : 0.f, c.sneak.time, in.dt);
	StepSpring(s.sprint, SprintWeight(speed, c.sprintFrom, c.sprintFull), c.sprint.time, in.dt);
	float k = c.strength;
	StepSpring(s.side, Clamp(-c.trailSide * right * k, -c.maxSide, c.maxSide), c.trailTime, in.dt);
	StepSpring(s.distance, Clamp((fwd >= 0.f ? c.trailForward : c.trailBackward) * fwd * k, -c.maxIn, c.maxOut), c.trailTime,
		in.dt);
	StepSpring(s.fov, Clamp(c.trailFov * speed * k, 0.f, c.maxFov), c.trailTime, in.dt);
}

inline DynOut DynamicOut(const DynState& s, const DynCfg& c) {
	float d = Clamp(s.drawn.x, 0.f, 1.f), n = Clamp(s.sneak.x, 0.f, 1.f), p = Clamp(s.sprint.x, 0.f, 1.f), k = c.strength;
	DynOut o;
	o.side = k * (d * c.drawn.side + n * c.sneak.side + p * c.sprint.side);
	o.height = k * (d * c.drawn.height + n * c.sneak.height + p * c.sprint.height);
	o.distance = k * (d * c.drawn.distance + n * c.sneak.distance + p * c.sprint.distance) +
		Clamp(s.distance.x, -c.maxIn, c.maxOut);
	o.fov = k * (d * c.drawn.fov + n * c.sneak.fov + p * c.sprint.fov) + Clamp(s.fov.x, 0.f, c.maxFov);
	o.trailSide = Clamp(s.side.x, -c.maxSide, c.maxSide);
	return o;
}

// The share of the two layers that is left at aim weight a: all of it at rest, none at full aim.
inline float DynGate(float a) { return 1.f - Clamp(a, 0.f, 1.f); }

// The point a local offset (x right, y forward, z up) lands on for a heading measured clockwise from +y.
inline void LocalToWorld(const float local[3], float heading, float out[3]) {
	float c = cosf(heading), s = sinf(heading);
	out[0] = local[0] * c + local[1] * s;
	out[1] = -local[0] * s + local[1] * c;
	out[2] = local[2];
}

inline void WorldToLocal(const float world[3], float heading, float out[3]) {
	float c = cosf(heading), s = sinf(heading);
	out[0] = world[0] * c - world[1] * s;
	out[1] = world[0] * s + world[1] * c;
	out[2] = world[2];
}

} // namespace cam
