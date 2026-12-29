// Host test for the camera rules, the movement rules and the INI reader (no game). Built and run by
// build.cmd before the DLL. Each check names the number in docs/camera-design.md or docs/movement-design.md
// it stands for.

#include <cfloat>
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <initializer_list>
#include <limits>

#include "../src/camera_math.h"
#include "../src/move_math.h"
#include "../src/squad_math.h"
#include "../src/sight_math.h"
#include "../src/config.h"
#include "../src/rival_math.h"
#include "engine_model.h"

static int g_failed = 0;

int TestProbe();   // version 36: test_probe.cpp (probe.h needs windows.h, kept out of this file)
int TestGuard();   // version 37: test_guard.cpp (set3d_guard.h, likewise)

static void Near(const char* what, double got, double want, double tol) {
	bool ok = fabs(got - want) <= tol;
	printf("%s %s: %.4f (expected %.4f +- %.4f)\n", ok ? "ok  " : "FAIL", what, got, want, tol);
	g_failed += !ok;
}

static void True(const char* what, bool ok) {
	printf("%s %s\n", ok ? "ok  " : "FAIL", what);
	g_failed += !ok;
}

// ---- version 45: the shooter's place ("What goes in before the play, decided", item 6; src/tactics_math.h)
static void TestShooter() {
	using namespace tac;
	Cfg c;
	c.flankPlace = c.flankShort = c.highGround = true;
	auto near1 = [](float a, float b) { return fabs(a - b) < 0.5f; };
	True("45 D: 960, 1,040, 1,229 and his own 5,000 at 5,000 from the target; 900 at 900; not under 600", near1(SideDistance(5000.f, 600.f, c),
		960.f) && near1(SideDistance(5000.f, 650.f, c), 1040.f) && near1(SideDistance(5000.f, 768.f, c), 1228.8f) &&
		near1(SideDistance(5000.f, 3548.f, c), 5000.f) && near1(SideDistance(900.f, 768.f, c), 900.f) &&
		near1(SideDistance(300.f, 768.f, c), 600.f));

	// the six points: 1000 from a target at (100, 200), its man north or east of it, turned by the expected degrees
	const float target[3] = { 100.f, 200.f, 0.f };
	auto points = [&](float bearing, float side) {
		const float man[3] = { target[0] + 4000.f * sinf(bearing * kPi / 180.f), target[1] + 4000.f * cosf(bearing * kPi / 180.f), 0.f };
		const float turns[kSidePoints] = { 70.f, 100.f, 45.f, -70.f, -100.f, -45.f };
		bool ok = true;
		for (int i = 0; i < kSidePoints; i++) {
			float xy[2];
			SidePoint(i, man, target, 1000.f, side, xy);
			const float a = (bearing + side * turns[i]) * kPi / 180.f;
			ok = ok && near1(xy[0], target[0] + 1000.f * sinf(a)) && near1(xy[1], target[1] + 1000.f * cosf(a));
		}
		return ok;
	};
	True("45 side points: 70, 100 and 45 degrees to his side, then to the other; two bearings, both sides", points(0.f, 1.f) &&
		points(0.f, -1.f) && points(90.f, 1.f) && points(90.f, -1.f));

	// who may get a role: a 9 mm pistol (768, closing 1,536) with a comrade
	RoleIn pistol = {};
	pistol.scope = true; pistol.type = 3; pistol.gun = 0x4353; pistol.recordMax = 768.f; pistol.dist = 1.4f * 1536.f;
	pistol.nearest = pistol.dist; pistol.others = 1; pistol.outdoors = pistol.heights = true; pistol.t = 100.0; pistol.maxGap = 1.5f;
	pistol.target[1] = pistol.dist; pistol.J = 0.5f;
	RoleIn rifle = pistol;
	rifle.type = 5; rifle.recordMax = 3548.f; rifle.others = 0;
	Man blank = {};
	Reset(blank);
	const Role none = blank.role;
	auto may = [&](RoleIn in) { return MayRole(none, in, c); };
	RoleIn x = pistol;
	x.dist = 1.2f * 1536.f;
	const bool nearer = may(x) == kRoleNone;
	x = pistol; x.others = 0;
	True("45 who: a pistol man at 1.4 times his closing distance, not at 1.2, not alone", may(pistol) == kRoleFlank && nearer &&
		may(x) == kRoleNone);
	auto without = [&](void (*change)(RoleIn&), const RoleIn& of) { RoleIn y = of; change(y); return may(y) == kRoleNone; };
	True("45 who: not a man with the engine's role, in a strategy, a melee man, a thrower, out of the rule, with an enemy at 384",
		without([](RoleIn& y) { y.engineRole = 1; }, pistol) && without([](RoleIn& y) { y.strategy = true; }, pistol) &&
		without([](RoleIn& y) { y.type = 2; }, pistol) && without([](RoleIn& y) { y.type = 13; }, pistol) &&
		without([](RoleIn& y) { y.gun = 0; }, pistol) && without([](RoleIn& y) { y.scope = false; }, pistol) &&
		without([](RoleIn& y) { y.nearest = 384.f; }, pistol) && !without([](RoleIn& y) { y.nearest = 385.f; }, pistol));
	True("45 who: a rifle outdoors, alone too; not indoors, not without the height, not a pistol of 1,500, not a rifle of 1,499",
		may(rifle) == kRoleHigh && without([](RoleIn& y) { y.outdoors = false; }, rifle) && without([](RoleIn& y) { y.heights = false; },
		rifle) && without([](RoleIn& y) { y.type = 3; y.recordMax = 1500.f; }, rifle) && without([](RoleIn& y) { y.recordMax = 1499.f; },
		rifle) && !without([](RoleIn& y) { y.recordMax = 1500.f; y.type = 7; }, rifle));
	Cfg off = c;
	off.flankPlace = off.highGround = false;
	True("45 who: bFlankShort needs bFlankPlace; bHighGround 0 gives none", MayRole(none, pistol, off) == kRoleNone && MayRole(none,
		rifle, off) == kRoleNone);
	True("45 chances: 0.3 to 0.8 and 0.2 to 0.8", near1(100.f * RoleChance(kRoleFlank, 0.f), 30.f) && near1(100.f * RoleChance(kRoleFlank,
		1.f), 80.f) && near1(100.f * RoleChance(kRoleHigh, 0.f), 20.f) && near1(100.f * RoleChance(kRoleHigh, 1.f), 80.f));

	Cfg farther = c;
	farther.flankFar = 6000.f;
	x = pistol; x.dist = 3500.f;
	const bool at3500 = may(x) == kRoleFlank;
	x.dist = 3501.f;
	RoleIn y = rifle;
	y.dist = 6000.f;
	True("50 who: a pistol man within fFlankFar (3,500) of his target, not one unit beyond; farther with a larger value; a rifle's role does "
		"not ask", at3500 && may(x) == kRoleNone && MayRole(none, x, farther) == kRoleFlank && may(y) == kRoleHigh);

	// high ground: the filter's limits and the order
	const float man[3] = { 0.f, 0.f, 0.f }, enemy[3] = { 0.f, 5000.f, 0.f };
	auto fits = [&](float py, float pz, const float* he, float R) { const float p[3] = { 0.f, py, pz }; return HighFits(p, he, enemy, R, c); };
	const float manUp[3] = { 0.f, 0.f, 60.f };
	True("45 high ground: 150 over the target, 100 over him, 1,500 from the target, within his closing distance", fits(1000.f, 150.f, man,
		3548.f) && !fits(1000.f, 149.f, man, 3548.f) && fits(1000.f, 160.f, manUp, 3548.f) && !fits(1000.f, 159.f, manUp, 3548.f) &&
		!fits(3520.f, 160.f, man, 3548.f) && fits(3500.f, 160.f, man, 3548.f) && fits(2020.f, 160.f, man, 1500.f) &&
		!fits(1990.f, 160.f, man, 1500.f));
	auto test50 = [&](float py, float pz, const float* he, float R) { const float p[3] = { 0.f, py, pz }; return HighTest(p, he, enemy, R, c); };
	True("50 high ground: each point under the first test it does not pass", test50(1000.f, 160.f, man, 3548.f) == kHighOk &&
		test50(1000.f, 149.f, man, 3548.f) == kHighUnderTarget && test50(1000.f, 159.f, manUp, 3548.f) == kHighUnderHim &&
		test50(3520.f, 160.f, man, 3548.f) == kHighNear && test50(1990.f, 160.f, man, 1500.f) == kHighBeyond &&
		test50(3520.f, 100.f, manUp, 3548.f) == kHighUnderTarget);
	const float hills[8][3] = { { 0, 0, 200 }, { 0, 0, 500 }, { 0, 0, 300 }, { 0, 0, 500 }, { 0, 0, 150 }, { 0, 0, 900 }, { 0, 0, 160 },
		{ 0, 0, 250 } };
	int order[kHighTests];
	True("45 high ground: the six highest, the highest first, the earlier of two as high", HighPick(hills, 8, order) == 6 && order[0] == 5 &&
		order[1] == 1 && order[2] == 3 && order[3] == 2 && order[4] == 7 && order[5] == 0 && HighPick(hills, 2, order) == 2 &&
		order[0] == 1 && HighPick(hills, 0, order) == 0);

	// the role's course
	int event = 0;
	auto given = [&](int kind, const RoleIn& in) { Role r = none; RoleGive(r, kind, in); return r; };
	auto ends = [&](void (*change)(RoleIn&), int why) {
		Role r = given(kRoleFlank, pistol);
		RoleIn y = pistol;
		y.t += 0.5;
		if (RoleStep(r, y, c, event) || r.kind != kRoleFlank) return false;
		change(y);
		return RoleStep(r, y, c, event) && r.kind == kRoleNone && r.end == why && r.place.src == kShotNone;
	};
	True("45 end: another weapon, no weapon, an enemy at 384, a strategy, out of the rule", ends([](RoleIn& y) { y.gun = 0x99; },
		kRoleEndGun) && ends([](RoleIn& y) { y.gun = 0; }, kRoleEndGun) && ends([](RoleIn& y) { y.nearest = 384.f; }, kRoleEndNear) &&
		ends([](RoleIn& y) { y.strategy = true; }, kRoleEndStrategy) && ends([](RoleIn& y) { y.scope = false; }, kRoleEndScope));
	const float p[3] = { 1000.f, 0.f, 0.f };
	Role r = given(kRoleFlank, pistol);
	x = pistol; x.t = 101.0;
	PlaceGive(r.place, kShotSide, p, 14, 101.0);
	x.t = 101.6; x.goalFlank = true;
	const bool taken = !RoleStep(r, x, c, event) && event == kPlaceTaken && r.taken;
	x.t = 103.0; x.pos[0] = 799.f;
	const bool on = !RoleStep(r, x, c, event);
	x.t = 104.0; x.pos[0] = 801.f;
	True("45 end: taken with a Flank plan 0.5 s later; at his place within 200", taken && on && RoleStep(r, x, c, event) && r.end ==
		kRoleEndArrived && r.noPlan == 0);
	r = given(kRoleHigh, rifle);
	x = rifle; x.goalFlank = true;
	PlaceGive(r.place, kShotHigh, p, 14, 100.0);
	bool ran = true;
	for (int i = 1; i <= 24; i++) { x.t = 100.0 + i; ran = ran && !RoleStep(r, x, c, event); }
	x.t = 1000.0;                                  // a menu of 15 minutes adds 1.5 s
	True("45 end: fRoleTime, without a menu's time", ran && RoleStep(r, x, c, event) && r.end == kRoleEndTime && near1(r.ran, 25.5f));
	r = given(kRoleFlank, pistol);
	x = pistol; x.t = 103.0;
	const bool waits = !RoleStep(r, x, c, event);
	x.t = 103.1;
	const bool noPlace = RoleStep(r, x, c, event) && r.end == kRoleEndNoPlan && r.noPlan == 1;
	x.t = 133.0;
	const bool early = MayRole(r, x, c) == kRoleNone;
	x.pos[0] = 499.f;
	const bool near499 = MayRole(r, x, c) == kRoleNone;
	x.pos[0] = 500.f;
	const bool far500 = MayRole(r, x, c) == kRoleFlank;
	x.pos[0] = 0.f; x.t = 133.2;
	const bool later = MayRole(r, x, c) == kRoleFlank;
	True("45 end: no place asked for in 3 s is no plan; no new role for 30 s or 500 units", waits && noPlace && early && near499 &&
		far500 && later);
	RoleGive(r, kRoleFlank, x);
	PlaceGive(r.place, kShotSide, p, 14, x.t + 1.0);
	x.t += 4.0;
	const bool still = !RoleStep(r, x, c, event);
	x.t += 0.1;
	const bool second = RoleStep(r, x, c, event) && event == kPlaceFailed && r.end == kRoleEndNoPlan && r.noPlan == 2;
	x.t += 500.0;
	True("45 end: a place without a Flank plan 3 s later is no plan; after the second none in this fight", still && second &&
		NearFailed(r.place, p) && MayRole(r, x, c) == kRoleNone);

	// the engine's flank role: a place, no role of the plugin's
	r = none;
	PlaceGive(r.place, kShotSide, p, 14, 100.0);
	x = pistol; x.strategy = true; x.engineRole = kRoleFlank; x.goalFlank = true; x.t = 101.0;
	const bool engines = !RoleStep(r, x, c, event) && event == kPlaceTaken && r.place.src == kShotSide && r.kind == kRoleNone;
	x.engineRole = 0;
	True("45 the engine's flank role: its place is followed and ends with the role", engines && !RoleStep(r, x, c, event) &&
		r.place.src == kShotNone);
	r = none;
	PlaceGive(r.place, kShotSide, p, 14, 100.0);
	const float moved599[3] = { 599.f, 0.f, 0.f }, moved601[3] = { 601.f, 0.f, 0.f };
	True("45 place: kept while the target is the same and within 600 of where it stood", ShotStands(r, kShotSide, 14, moved599) &&
		!ShotStands(r, kShotSide, 14, moved601) && !ShotStands(r, kShotSide, 15, moved599) && !ShotStands(r, kShotHigh, 14, moved599));
	int low = 0;
	for (unsigned id = 0xF1000; id < 0xF1000 + 1000; id++) low += f10::RoleDraw(id, 0x1234560) < 0.3;
	True("45 draw: 0.3 passes about 300 of 1,000 men, the same for the same man and fight", low > 250 && low < 350 &&
		f10::RoleDraw(7, 9) == f10::RoleDraw(7, 9) && f10::RoleDraw(7, 9) != f10::RoleDraw(7, 10));
}

// ---- version 42: the melee hold and the far shot (docs/feature-plan.md, F13, "The first build, designed", items 3 and 5;
// src/tactics_math.h)
static void TestTactics() {
	using namespace tac;
	auto close = [](double a, double b) { return fabs(a - b) < 1e-3; };
	const Cfg c;
	// a melee man 3000 units out, the gun on him, unhurt, J 0.2 (patience 28 s), at t 100
	In far;
	memset(&far, 0, sizeof(far));
	far.scope = far.aimed = far.sight = true;   // sight: as version 42, which did not ask
	far.dist = 3000.f;
	far.sinceHit = far.sinceJoin = -1.f;
	far.J = 0.2f;
	far.t = 100.0;
	far.maxGap = 3.f;
	far.noGround = far.sinceGo = -1.f;          // version 44: no ground, Run (0), no go
	auto fresh = [] { Man m; memset(&m, 0, sizeof(m)); Reset(m); return m; };
	auto one = [&](In in) { Man m = fresh(); Step(m, in, c); return m; };
	auto is = [](const Man& m, int state, int reason) { return m.state == state && m.reason == reason; };
	In x = far;

	// the order of the rules, each with the one before it not holding
	x.scope = false;
	Man held = one(far);
	Man out = held;
	out.heldFor = 5.0;
	x.t = 101.0;
	True("42 hold: out of the rule's scope: none, and the held seconds are kept (one more, he was held until now)",
		Step(out, x, c) && is(out, kNone, kWhyScope) && close(out.heldFor, 6.0));
	Man tired = fresh();
	tired.heldFor = 28.0;
	x = far;
	x.dist = 500.f;
	x.sinceHit = 1.f;
	Step(tired, x, c);
	const bool over = is(tired, kFree, kWhyPatience) && tired.over;
	x = far;
	x.t = 200.0;
	Step(tired, x, c);
	True("42 hold: patience over goes before a near target and a hit, and lasts for the fight", over &&
		is(tired, kFree, kWhyPatience));
	x = far; x.dist = 1200.f; x.sinceHit = 1.f;
	True("42 hold: a, the target within 1200", is(one(x), kRush, kWhyNear));
	x = far; x.sinceHit = 8.f; x.sinceJoin = 1.f;
	Man hit = one(x);
	x.sinceHit = 8.1f; x.sinceJoin = -1.f;
	True("42 hold: b, a hit up to 8 s ago, not 8.1", is(hit, kRush, kWhyHit) && is(one(x), kHeld, kWhyPointed));
	x = far; x.sinceJoin = 8.f; x.fireCover = true;
	Man joins = one(x);
	x.dist = 3001.f; x.fireCover = false;
	True("42 hold: c, a comrade near the target up to 8 s ago, for a man within 3000 and not at 3001",
		is(joins, kRush, kWhyJoins) && is(one(x), kHeld, kWhyPointed));
	x = far; x.dist = 1000.f;
	Man rush = one(x);
	x = far; x.dist = 2500.f; x.fireCover = true; x.t = 108.0;
	Step(rush, x, c);
	const bool kept = is(rush, kRush, kWhyRushOn) && rush.rushCause == kWhyNear;
	x.t = 108.1;
	Step(rush, x, c);
	const bool cover = is(rush, kFree, kWhyFireCover);
	x.fireCover = false; x.t = 109.0;
	Step(rush, x, c);
	True("42 hold: a rush is kept 8 s after its cause, before the fire cover, and not longer", kept && cover &&
		is(rush, kHeld, kWhyPointed));
	x = far; x.dist = 1700.f; x.fireCover = true;
	True("42 hold: fire cover goes before the band", is(one(x), kFree, kWhyFireCover));
	x.fireCover = false;
	Man band = one(x);
	Man inside = held;
	x.t = 101.0;
	Step(inside, x, c);
	x.dist = 1201.f; x.t = 102.0;
	Step(inside, x, c);
	const bool goesOn = is(inside, kHeld, kWhyPointed);
	x.dist = 1200.f; x.t = 103.0;
	Step(inside, x, c);
	x = far; x.dist = 1800.f;
	const bool at1800 = is(one(x), kFree, kWhyClose);
	x.dist = 1801.f;
	True("42 hold: from 1200 to 1800 no hold starts for a free man, and a hold that is on goes on until 1200",
		is(band, kFree, kWhyClose) && goesOn && is(inside, kRush, kWhyNear) && at1800 && is(one(x), kHeld, kWhyPointed));
	x = far; x.aimed = false;
	True("42 hold: a gun that does not point at him starts no hold", is(one(x), kFree, kWhyMovesOn));

	// the gun turns away: held for 2 s from the first step that sees it, then free; it points again: held again
	Man m = held;
	x.t = 101.0; Step(m, x, c);
	const bool waits = is(m, kHeld, kWhyWaits);
	x.t = 102.9; Step(m, x, c);
	const bool still = is(m, kHeld, kWhyWaits);
	x.t = 103.0; Step(m, x, c);
	const bool moves = is(m, kFree, kWhyMovesOn) && close(m.heldFor, 3.0);
	x.t = 110.0; x.aimed = true; Step(m, x, c);
	const bool counted = is(m, kHeld, kWhyPointed) && close(m.heldFor, 3.0);
	x.t = 111.0; x.aimed = false; Step(m, x, c);
	x.t = 112.0; x.aimed = true; Step(m, x, c);
	x.t = 113.0; x.aimed = false; Step(m, x, c);
	x.t = 114.5; Step(m, x, c);
	True("42 hold: free 2 s after the gun turned away, held again when it is back; a look back starts the 2 s again; a "
		"second counts only from a held step", waits && still && moves && counted && is(m, kHeld, kWhyWaits) &&
		close(m.heldFor, 7.5));
	Man gap = held;
	x = far; x.t = 160.0;
	Step(gap, x, c);
	True("42 hold: a minute in a menu counts as 3 s", close(gap.heldFor, 3.0) && gap.state == kHeld);
	auto patience = [&](float J) {
		Man p = fresh();
		In y = far;
		y.J = J;
		for (int k = 0; k <= 100; k++) { y.t = 100.0 + k; Step(p, y, c); if (p.over) return k; }
		return -1;
	};
	True("42 hold: the patience is 20 s at J 0, 28 at 0.2, 60 at 1", patience(0.f) == 20 && patience(0.2f) == 28 &&
		patience(1.f) == 60);

	// ---- version 43 ("After the first run, decided", items 3 and 5): the line of sight in the aim test
	x = far; x.sight = false;
	const bool never = is(one(x), kFree, kWhyUnseen);
	Man lost = held;
	x.t = 101.0;
	Step(lost, x, c);
	const bool atOnce = is(lost, kFree, kWhyUnseen) && close(lost.heldFor, 1.0);
	x.t = 102.0; x.sight = true;
	Step(lost, x, c);
	True("43 sight: the gun's direction without a line of sight holds nobody and frees a held man at that verdict; with one "
		"he is held again", never && atOnce && is(lost, kHeld, kWhyPointed));
	x = far; x.sight = false; x.aimed = false;
	Man turned = held;
	x.t = 101.0;
	Step(turned, x, c);
	True("43 sight: a gun that turns away keeps its wait, seen or not", is(turned, kHeld, kWhyWaits));
	x = far; x.sight = false; x.dist = 1000.f;
	const bool rushes = is(one(x), kRush, kWhyNear);
	x = far; x.sight = false; x.fireCover = true;
	const bool covered = is(one(x), kFree, kWhyFireCover);
	x = far; x.sight = false; x.dist = 1700.f;
	True("43 sight: the rush, the fire cover and the band go before it", rushes && covered && is(one(x), kFree, kWhyClose));
	True("43 window: a line of sight 2.9 s ago is in the 3 s, one 3.1 s ago is not", SightWindow(0.2f, 2.9f, 3.f) &&
		!SightWindow(0.2f, 3.1f, 3.f) && !SightWindow(0.2f, -1.f, 3.f));
	True("43 window: no row for the pair, or none in the 3 s: the direction alone decides", SightWindow(-1.f, -1.f, 3.f) &&
		SightWindow(3.1f, 3.1f, 3.f) && SightWindow(3.1f, -1.f, 3.f) && !SightWindow(2.9f, -1.f, 3.f));
	Man pair = fresh();
	SightTarget(pair, 14);
	const bool nothing = Since(pair.lookAt, 50.0) == -1.f && Since(pair.seeAt, 50.0) == -1.f;
	SightNote(pair, true, 50.0);
	SightNote(pair, false, 51.0);
	SightTarget(pair, 14);
	const bool both = close(Since(pair.lookAt, 52.0), 1.0) && close(Since(pair.seeAt, 52.0), 2.0) && Since(pair.lookAt, 50.5) == 0.f;
	SightTarget(pair, 15);
	True("43 times: a row with a line of sight sets both, one without it the row's; another target starts them again", nothing &&
		both && pair.lookAt < -1e8 && pair.seeAt < -1e8);
	True("43 thrown: grenades (10) and thrown weapons (13); no launcher (9) and no mines (11, 12)", !ThrownType(9) &&
		ThrownType(10) && !ThrownType(11) && !ThrownType(12) && ThrownType(13));

	// ---- version 44 ("What goes in before the play, decided", items 4 and 5): the step with the ground and the patterns
	// Version 48 ("After the short start, decided", item 5): only one who was seen in this hold, with a reason of its own
	x = far; x.seen = true;
	const Man watched = one(x);
	x = far; x.sight = false; x.ground = true;
	Man hides = watched;
	x.t = 101.0; Step(hides, x, c);
	const bool behind = is(hides, kHeld, kWhyHidden);
	x.sight = x.seen = true; x.t = 101.5; Step(hides, x, c);
	const bool again = is(hides, kHeld, kWhyPointed);
	x.sight = x.seen = false;
	x.aimed = false; x.t = 102.0; Step(hides, x, c);
	const bool looksAway = is(hides, kHeld, kWhyWaits);
	x.t = 104.0; Step(hides, x, c);
	True("44 ground: an aimed man out of sight at a place of the rule is held; the look away frees him after 2 s (48: he was seen "
		"in this hold, reason 14; 8 again with a line of sight)", behind && again && looksAway && is(hides, kFree, kWhyMovesOn) &&
		!hides.seenInHold);
	Man byLook = held;                          // held by the direction alone: no sight row of the pair had come
	x.aimed = true; x.t = 101.0;
	Step(byLook, x, c);
	True("48 hold: held at his first verdict without a sight row, with a place and rows without a line of sight at his second: free, "
		"reason 11", !held.seenInHold && is(byLook, kFree, kWhyUnseen));
	x.t = 105.0; x.sight = true;                // the rows run out: the direction alone again, no line of sight
	Step(hides, x, c);
	const bool newHold = is(hides, kHeld, kWhyPointed) && !hides.seenInHold;
	x.t = 106.0; x.sight = false;
	Step(hides, x, c);
	Man noPlace = watched;
	x.t = 101.0; x.ground = false;
	Step(noPlace, x, c);
	True("48 hold: a new hold by the direction alone is not \"seen\" and ends with reason 11; without a place a man who was seen is "
		"free with reason 11, as in version 47", newHold && is(hides, kFree, kWhyUnseen) && is(noPlace, kFree, kWhyUnseen));
	{
		In y = far;
		y.pattern = kPatWait; y.dist = 2400.f; y.ground = true;
		Man waiting = one(y);
		const bool first12 = is(waiting, kHeld, kWhyAmbush);
		y.sight = false; y.t = 101.0;
		Step(waiting, y, c);
		Man other = watched;
		SightTarget(other, 77);
		True("48 hold: Wait in the band has reason 12 as before, seen or not; another target has not seen him; the window needs a row",
			first12 && is(waiting, kHeld, kWhyAmbush) && watched.seenInHold && !other.seenInHold && Seen(2.9f, 3.f) &&
			!Seen(3.1f, 3.f) && !Seen(-1.f, 3.f));
	}
	// ---- version 50 ("After the long play, decided", item 6): the hold by sight. `was` is version 48's rule, bHoldSeen 0
	{
		Cfg on = c;
		on.holdSeen = true;
		struct Seq { Man now, was; };
		auto start = [&] { return Seq{ fresh(), fresh() }; };
		auto step = [&](Seq& s, const In& in) { Step(s.now, in, on); Step(s.was, in, c); };
		auto pairIs = [&](const Seq& s, int state, int reason, int state0, int reason0) {
			return is(s.now, state, reason) && is(s.was, state0, reason0);
		};
		auto first = [&](In in) { Seq s = start(); step(s, in); return s; };
		In y = far;                                 // seen by his target, whose gun points elsewhere
		y.aimed = false; y.seen = true; y.pattern = kPatCreep;
		const Seq creep = first(y);
		In z = y; z.pattern = kPatRound;
		const Seq round50 = first(z);
		z.pattern = kPatWait; z.dist = 2600.f;
		const Seq wait50 = first(z);
		True("50 hold by sight: a Creep man who is seen and not aimed at is held, reason 15; so are a Round man and a Wait man beyond his "
			"band; bHoldSeen 0: free, as in version 48", pairIs(creep, kHeld, kWhySeen, kFree, kWhyMovesOn) && pairIs(round50, kHeld, kWhySeen,
			kFree, kWhyMovesOn) && pairIs(wait50, kHeld, kWhySeen, kFree, kWhyMovesOn) && creep.now.seenInHold);
		z = y; z.pattern = kPatRun;
		const Seq run50 = first(z);
		z.pattern = kPatNone;
		const Seq none50 = first(z);
		z = y; z.pattern = kPatRun; z.aimed = true;
		const Seq runAimed = first(z);
		True("50 hold by sight: a Run man is free, and held by the gun on him alone; a man without a pattern is free", pairIs(run50, kFree,
			kWhyMovesOn, kFree, kWhyMovesOn) && pairIs(none50, kFree, kWhyMovesOn, kFree, kWhyMovesOn) && pairIs(runAimed, kHeld, kWhyPointed,
			kHeld, kWhyPointed));
		z = y; z.seen = false;
		const Seq unseen50 = first(z);
		z = y; z.pattern = kPatWait; z.dist = 2400.f;
		const Seq band50 = first(z);
		z = y; z.dist = 1700.f;
		const Seq close50 = first(z);
		Seq keeps50 = creep;
		z.t = 101.0; step(keeps50, z);
		True("50 hold by sight: unseen he comes on; the Wait band keeps reason 12; no hold starts within 1.5 times fMeleeRush, and one that "
			"runs goes on there", pairIs(unseen50, kFree, kWhyMovesOn, kFree, kWhyMovesOn) && pairIs(band50, kHeld, kWhyAmbush, kHeld,
			kWhyAmbush) && pairIs(close50, kFree, kWhyClose, kFree, kWhyClose) && pairIs(keeps50, kHeld, kWhySeen, kFree, kWhyClose));

		// a search that found nothing: free at that verdict, without fMeleeLookAway; the aim's rule is still there
		Seq bare = creep;
		z = y; z.t = 101.0; z.noGround = 0.5f;
		step(bare, z);
		const bool atOnce50 = pairIs(bare, kFree, kWhyMovesOn, kFree, kWhyMovesOn);
		z.t = 102.0; z.noGround = 19.9f; step(bare, z);
		const bool still50 = pairIs(bare, kFree, kWhyMovesOn, kFree, kWhyMovesOn);
		z.t = 103.0; z.noGround = 20.f; step(bare, z);
		True("50 hold by sight: after a search that found nothing he is free at that verdict, for 20 s, then held again", atOnce50 && still50 &&
			pairIs(bare, kHeld, kWhySeen, kFree, kWhyMovesOn));
		Seq aimedBare = creep;
		z = y; z.t = 101.0; z.noGround = 0.5f; z.aimed = true;
		step(aimedBare, z);
		z = y; z.pattern = kPatWait; z.dist = 2400.f; z.noGround = 11.f;
		const Seq bandBare = first(z);
		True("50 hold by sight: without ground a gun on him holds him, reason 8; the Wait band's 10 s stay", pairIs(aimedBare, kHeld, kWhyPointed,
			kHeld, kWhyPointed) && pairIs(bandBare, kHeld, kWhyAmbush, kHeld, kWhyAmbush));

		// out of sight at his place, and out of sight without one
		Seq hidden50 = creep;
		z = y; z.seen = false; z.ground = true; z.t = 101.0;
		step(hidden50, z);
		const bool at14 = pairIs(hidden50, kHeld, kWhyHidden, kFree, kWhyMovesOn);
		z.t = 110.0; step(hidden50, z);
		const bool stays14 = pairIs(hidden50, kHeld, kWhyHidden, kFree, kWhyMovesOn);
		z.seen = true; z.t = 111.0; step(hidden50, z);
		const bool again15 = pairIs(hidden50, kHeld, kWhySeen, kFree, kWhyMovesOn);
		Seq lost50 = creep;
		z.seen = z.ground = false; z.t = 101.0; step(lost50, z);
		const bool gone50 = pairIs(lost50, kFree, kWhyMovesOn, kFree, kWhyMovesOn);
		Seq aimedLost = creep;
		z.aimed = true; z.sight = false; step(aimedLost, z);
		True("50 hold by sight: hidden at his place he is held with reason 14, seen again with 15; out of sight without a place he moves on at "
			"once, with the gun his way as reason 11", at14 && stays14 && again15 && gone50 && pairIs(aimedLost, kFree, kWhyUnseen, kFree,
			kWhyUnseen));

		// what ends the hold
		Seq worn50 = creep;
		z = y; z.ground = true;
		int over50 = -1;
		for (int k = 1; k <= 100 && over50 < 0; k++) { z.t = 100.0 + k; z.seen = k % 5 == 0; step(worn50, z); if (worn50.now.over) over50 = k; }
		const bool patience50 = over50 == 28 && pairIs(worn50, kFree, kWhyPatience, kFree, kWhyMovesOn);
		z.t += 60.0; z.seen = true; step(worn50, z);
		const bool lasts50 = is(worn50.now, kFree, kWhyPatience);
		auto then = [&](void (*change)(In&), int state, int reason) {
			Seq s = creep;
			In w = y;
			w.t = 101.0;
			change(w);
			step(s, w);
			return pairIs(s, state, reason, state, reason);
		};
		True("50 hold by sight: his patience of 28 s frees him for the rest of the fight; a near target, a hit, a comrade's rush, the go and fire "
			"cover go before it", patience50 && lasts50 && then([](In& w) { w.dist = 1200.f; }, kRush, kWhyNear) &&
			then([](In& w) { w.sinceHit = 1.f; }, kRush, kWhyHit) && then([](In& w) { w.sinceJoin = 1.f; }, kRush, kWhyJoins) &&
			then([](In& w) { w.sinceGo = 1.f; }, kRush, kWhyGo) && then([](In& w) { w.fireCover = true; }, kFree, kWhyFireCover) &&
			then([](In& w) { w.scope = false; }, kNone, kWhyScope));
		bool named = kReasons == 16;
		for (int k = 0; k < kReasons; k++) named = named && strlen(ReasonName(k)) > 5;
		True("50 hold by sight: the reason has its name", named && !strcmp(ReasonName(kWhySeen), "his gang keeps to hidden ground: the target has "
			"a line on him"));
	}
	auto ambush = [&](float dist, float noGround) {
		In y = far;
		y.aimed = false; y.pattern = kPatWait; y.dist = dist; y.noGround = noGround;
		return one(y);
	};
	True("44 Wait: held without the gun on him at 2,400, free at 2,600, too near at 1,700", is(ambush(2400.f, -1.f), kHeld,
		kWhyAmbush) && is(ambush(2600.f, -1.f), kFree, kWhyMovesOn) && is(ambush(1700.f, -1.f), kFree, kWhyClose));
	True("44 Wait: no ground 5 s ago does not hold him, 11 s ago does", is(ambush(2400.f, 5.f), kFree, kWhyMovesOn) &&
		is(ambush(2400.f, 11.f), kHeld, kWhyAmbush));
	auto go = [&](float dist, float since) { In y = far; y.dist = dist; y.sinceGo = since; return one(y); };
	True("44 go: a man at 2,400 rushes for 8 s, one beyond fMeleeJoin does not", is(go(2400.f, 0.f), kRush, kWhyGo) &&
		is(go(2400.f, 8.f), kRush, kWhyGo) && is(go(2400.f, 8.1f), kHeld, kWhyPointed) && is(go(3001.f, 1.f), kHeld, kWhyPointed));
	x = far; x.pattern = kPatWait; x.dist = 1000.f;
	const bool goNear = one(x).askGo;
	x.dist = 2400.f; x.sinceHit = 1.f;
	const bool goHit = one(x).askGo;
	x.sinceHit = -1.f; x.sinceJoin = 1.f;
	const bool goJoins = one(x).askGo;
	x.sinceJoin = -1.f;
	Man worn = one(x);
	worn.heldFor = 28.0;
	x.t = 101.0; Step(worn, x, c);
	const bool goWorn = worn.askGo && worn.over;
	x.t = 102.0; Step(worn, x, c);
	const bool once = !worn.askGo;
	x = far; x.dist = 1000.f;
	True("44 go: asked for by a near target, a hit and a patience that ends, once; not by a comrade's rush, not in Run", goNear &&
		goHit && !goJoins && goWorn && once && !one(x).askGo);
	Gang gangs[3];
	GangClear(gangs, 3);
	int ga = 0, gb = 0;
	GangNote(gangs, 3, &ga, 14, kPatWait, 10.0);
	Gang* found1 = GangFind(gangs, 3, &ga, 14, 39.0);
	const bool kept30 = found1 && found1->pattern == kPatWait && GangFind(gangs, 3, &ga, 14, 68.9) == found1;
	if (found1) GangGo(*found1, 69.0);
	True("44 gangs: kept until 30 s after the last use; another group or target has none; Run after the go", kept30 &&
		found1->pattern == kPatRun && close(Since(found1->goAt, 70.0), 1.0) && !GangFind(gangs, 3, &gb, 14, 69.0) &&
		!GangFind(gangs, 3, &ga, 15, 69.0) && !GangFind(gangs, 3, &ga, 14, 99.1));

	// the weights and the draw
	auto weights = [&](float J, float run, float creep, float round) {
		float w[kPatterns];
		PatternWeights(J, w);
		return close(w[0], run) && close(w[1], creep) && close(w[2], round) && close(w[3], 0.5);
	};
	True("44 weights: at J 0, 0.2, 0.65 and 1", weights(0.f, 1.f, 0.5f, 0.25f) && weights(0.2f, 0.8f, 0.6f, 0.45f) &&
		weights(0.65f, 0.35f, 0.825f, 0.9f) && weights(1.f, 0.f, 1.f, 1.25f));
	const float even[kPatterns] = { 1.f, 1.f, 1.f, 1.f };
	const float onlyCreep[kPatterns] = { 0.f, 1.f, 0.f, 0.f };
	True("44 draw: at the three borders, and a weight of 0 is not drawn", PatternDraw(even, 0.0) == kPatRun && PatternDraw(even, 0.249) ==
		kPatRun && PatternDraw(even, 0.25) == kPatCreep && PatternDraw(even, 0.499) == kPatCreep && PatternDraw(even, 0.5) ==
		kPatRound && PatternDraw(even, 0.749) == kPatRound && PatternDraw(even, 0.75) == kPatWait && PatternDraw(even, 1.0) ==
		kPatWait && PatternDraw(onlyCreep, 0.0) == kPatCreep && PatternDraw(onlyCreep, 0.99) == kPatCreep);

	// the ring, the sides, the class tests. The man at the origin, his target 3000 units north of him
	const float o[3] = { 0.f, 0.f, 0.f }, north[3] = { 0.f, 3000.f, 0.f };
	auto ring = [&](int i, float first, float ex, float ey) {
		float xy[2];
		RingPoint(i, o, first, 1000.f, xy);
		return fabs(xy[0] - ex) < 0.1f && fabs(xy[1] - ey) < 0.1f;
	};
	const float away = FirstBearing(kLookFirst, o, north, 1.f), toward = FirstBearing(kLookCreep, o, north, 1.f);
	const float d45 = 250.f * 0.70710678f;
	True("44 ring: away from the target first, 45, 90 and 135 degrees to both sides, then toward it; the three circles",
		ring(0, away, 0.f, -250.f) && ring(1, away, -d45, -d45) && ring(2, away, d45, -d45) && ring(3, away, -250.f, 0.f) &&
		ring(4, away, 250.f, 0.f) && ring(5, away, -d45, d45) && ring(6, away, d45, d45) && ring(7, away, 0.f, 250.f) &&
		ring(8, away, 0.f, -500.f) && ring(16, away, 0.f, -900.f) && ring(23, away, 0.f, 900.f));
	True("44 ring: a Creep hop looks toward the target first, a Round hop across the way to it, on his side", ring(0, toward, 0.f, 250.f) &&
		ring(0, FirstBearing(kLookRound, o, north, 1.f), -250.f, 0.f) && ring(0, FirstBearing(kLookRound, o, north, -1.f), 250.f, 0.f));
	bool ordered = true;
	float lastWay = 0.f;
	for (int i = 0; i < kRingPoints; i++) {
		float p3[3] = { 0.f, 0.f, 0.f };
		RingPoint(i, o, 1.f, 900.f, p3);
		const float way = Apart(p3, o);
		ordered = ordered && way >= lastWay - 0.1f;
		lastWay = way;
	}
	True("44 ring: the points come in the order of their distance", ordered);
	int clockwise = 0;
	bool same = true;
	for (unsigned id = 0x000F1000; id < 0x000F1000 + 100; id++) {
		clockwise += SideOf(id) > 0.f;
		same = same && SideOf(id) == SideOf(id);
	}
	True("44 side: both sides over 100 references, the same for the same one", same && clockwise >= 30 && clockwise <= 70);
	auto fits = [&](int look, float px, float py, float pz, float side) {
		const float p3[3] = { px, py, pz };
		return PointFits(look, o, north, p3, side, c);
	};
	True("44 first place: within 1,500 and 400 up or down", fits(kLookFirst, 0.f, -1499.f, 0.f, 1.f) && !fits(kLookFirst, 0.f, -1501.f, 0.f,
		1.f) && fits(kLookFirst, 500.f, 0.f, 400.f, 1.f) && !fits(kLookFirst, 500.f, 0.f, -401.f, 1.f));
	Cfg wide = c;
	wide.hopMax = 3000.f;
	const float at1199[3] = { 0.f, 1801.f, 0.f }, at1201[3] = { 0.f, 1799.f, 0.f };
	True("44 Creep hop: a gain of 251 and not of 249, within 900, not inside fMeleeRush", fits(kLookCreep, 0.f, 251.f, 0.f, 1.f) &&
		!fits(kLookCreep, 0.f, 249.f, 0.f, 1.f) && fits(kLookCreep, 0.f, 899.f, 0.f, 1.f) && !fits(kLookCreep, 0.f, 901.f, 0.f, 1.f) &&
		!PointFits(kLookCreep, o, north, at1199, 1.f, wide) && PointFits(kLookCreep, o, north, at1201, 1.f, wide));
	auto round = [&](float degrees, float radius, float side) {   // a point `degrees` clockwise round the target from the man
		const float b = kPi + degrees * kPi / 180.f;
		const float p3[3] = { north[0] + radius * sinf(b), north[1] + radius * cosf(b), 0.f };
		return PointFits(kLookRound, o, north, p3, side, c);
	};
	True("44 Round hop: 16 degrees to his side and not 14, not to the other side, at most 100 farther from the target",
		round(16.f, 3000.f, 1.f) && !round(14.f, 3000.f, 1.f) && !round(16.f, 3000.f, -1.f) && round(-16.f, 3000.f, -1.f) &&
		round(16.f, 3099.f, 1.f) && !round(16.f, 3101.f, 1.f));
	{
		const float me1[3] = { 0.f, 1100.f, 0.f }, target1[3] = { 0.f, 0.f, 0.f };
		auto at20 = [&](float radius) {
			const float p3[3] = { radius * sinf(20.f * kPi / 180.f), radius * cosf(20.f * kPi / 180.f), 0.f };
			return PointFits(kLookRound, me1, target1, p3, 1.f, c);
		};
		const float me2[3] = { 0.f, 1300.f, 0.f };
		const float in[3] = { 1199.f * sinf(0.35f), 1199.f * cosf(0.35f), 0.f }, ok2[3] = { 1201.f * sinf(0.35f), 1201.f * cosf(0.35f), 0.f };
		True("44 Round hop: not inside fMeleeRush", !at20(1190.f) && !PointFits(kLookRound, me2, target1, in, 1.f, c) &&
			PointFits(kLookRound, me2, target1, ok2, 1.f, c));
	}
	const float eyesAt[3] = { 0.f, 3000.f, 0.f }, behindHim[3] = { 0.f, -500.f, 0.f }, beside[3] = { 500.f, 0.f, 0.f },
		before[3] = { 0.f, 500.f, 0.f };
	True("44 own body: in the way of a point behind him, not of one beside or before him", OwnBodyInWay(eyesAt, o, behindHim, 75.f) &&
		!OwnBodyInWay(eyesAt, o, beside, 75.f) && !OwnBodyInWay(eyesAt, o, before, 75.f));

	// the unseen places
	Man spots = fresh();
	int here = 0, there = 0;
	auto note = [&](float px, double t, const void* space) { const float p3[3] = { px, 0.f, 0.f }; UnseenNote(spots.unseen, p3, space, t); };
	note(0.f, 1.0, &here); note(100.f, 2.0, &here);
	const bool moved = spots.unseen[0].p[0] == 100.f && spots.unseen[1].t < -1e8;
	note(500.f, 3.0, &here); note(1000.f, 4.0, &here); note(1500.f, 5.0, &here);
	const bool oldest = spots.unseen[0].p[0] == 1500.f && spots.unseen[1].p[0] == 1000.f && spots.unseen[2].p[0] == 500.f;
	note(1450.f, 6.0, &there);
	const bool space2 = spots.unseen[1].p[0] == 1500.f;
	SightTarget(spots, 77);
	True("44 unseen places: one within 200 gives way, the fourth pushes the oldest out, another space is another place; another "
		"target clears them", moved && oldest && space2 && spots.unseen[0].t < -1e8);

	// the man's place
	Place pl = fresh().place;
	const float p1[3] = { 500.f, 0.f, 0.f };
	const bool none1 = PlaceStep(pl, 1, 0.f, -1e9, 10.0) == kPlaceSame && SearchDue(pl, 10.0);
	pl.searchAt = 10.0;
	PlaceGive(pl, kSrcRing, p1, 14, 10.0);
	const bool gap3 = !SearchDue(pl, 12.9) && SearchDue(pl, 13.0);
	Place take = pl;
	const bool early = PlaceStep(take, 1, 500.f, -1e9, 10.4) == kPlaceSame;
	const bool taken = PlaceStep(take, 1, 400.f, -1e9, 10.6) == kPlaceTaken && PlaceStep(take, 0, 300.f, -1e9, 20.0) == kPlaceSame;
	const bool arrived = PlaceStep(take, 1, 120.f, -1e9, 21.0) == kPlaceArrived && PlaceStep(take, 1, 0.f, 21.5, 22.0) == kPlaceSame;
	True("44 place: taken when his plan hides him 0.5 s later or more, arrived within 120; a line of sight at the arrival does "
		"not count", none1 && gap3 && early && taken && arrived && take.hidden == 1);
	Place seen1 = take;
	True("44 place: a line of sight 1 s after the arrival ends it", PlaceStep(seen1, 1, 0.f, 22.1, 22.2) == kPlaceSeen &&
		seen1.src == kSrcNone && seen1.hidden == 0 && seen1.tries == 0);
	Cfg h = c;
	const bool rests = HopDue(take, kPatCreep, 3000.f, h, 24.9) == kLookFirst && HopDue(take, kPatCreep, 3000.f, h, 25.0) == kLookCreep;
	Place busy = take;
	busy.searchAt = 23.0;
	True("44 hop: due fHopRest after the arrival and 3 s after the last search; Creep, Round, Wait beyond fWaitNear only, not Run",
		rests && HopDue(busy, kPatCreep, 3000.f, h, 25.5) == kLookFirst && HopDue(take, kPatRound, 3000.f, h, 25.0) == kLookRound &&
		HopDue(take, kPatWait, 2600.f, h, 25.0) == kLookCreep && HopDue(take, kPatWait, 2400.f, h, 25.0) == kLookFirst &&
		HopDue(take, kPatRun, 3000.f, h, 25.0) == kLookFirst && HopDue(pl, kPatCreep, 3000.f, h, 25.0) == kLookFirst);
	// version 48 ("After the short start, decided", items 3 and 7): the rest's slack with bHops, the Round's reach. He arrived at 21.0
	h.hops = true;
	True("48 hop: with bHops and fHopRest 4 not due 2.4 s after the arrival, due 2.6 s after it; still 3 s after the last search",
		h.hopRest == 4.f && HopDue(take, kPatCreep, 3000.f, h, 23.4) == kLookFirst && HopDue(take, kPatCreep, 3000.f, h, 23.6) ==
		kLookCreep && HopDue(busy, kPatCreep, 3000.f, h, 25.9) == kLookFirst && HopDue(busy, kPatCreep, 3000.f, h, 26.0) == kLookCreep);
	h.roundReach = RoundReach(h);
	const float reach = h.roundReach;
	printf("the Round's reach with the built values: %.0f units\n", reach);
	Cfg h3 = h;
	h3.hopMax = 3000.f;
	True("48 reach: within 100 units of 2,710 with the built values, farther with a longer hop", fabs(reach - 2710.f) <= 100.f &&
		RoundReach(h3) > reach);
	True("48 reach: a Round man 10 units inside it looks for a Round hop, 10 beyond it for a Creep hop", HopDue(take, kPatRound,
		reach - 10.f, h, 25.0) == kLookRound && HopDue(take, kPatRound, reach + 10.f, h, 25.0) == kLookCreep);
	True("48 who hops: Creep, Round, Wait beyond fWaitNear; not Run, not Wait within it, not a man without a pattern",
		HopLook(kPatCreep, 3000.f, h) == kLookCreep && HopLook(kPatRound, 2000.f, h) == kLookRound && HopLook(kPatWait, 2600.f, h) ==
		kLookCreep && HopLook(kPatWait, 2500.f, h) == kLookFirst && HopLook(kPatRun, 3000.f, h) == kLookFirst &&
		HopLook(kPatNone, 3000.f, h) == kLookFirst);
	Place way1 = pl;
	const bool lookGap = !LookDue(way1, 10.9) && LookDue(way1, 11.0) && !LookDue(take, 40.0);
	const bool stillHidden = !PlaceLooked(way1, true, 11.0) && way1.src == kSrcRing && !LookDue(way1, 11.9);
	True("44 place: one view test a second on his way; seen ends it", lookGap && stillHidden && PlaceLooked(way1, false, 12.0) &&
		way1.src == kSrcNone && way1.hidden == 0);
	Place fails = pl;
	const bool waits3 = PlaceStep(fails, 0, 500.f, -1e9, 13.0) == kPlaceSame && PlaceStep(fails, -1, 500.f, -1e9, 13.1) == kPlaceSame;
	const bool failed1 = PlaceStep(fails, 0, 500.f, -1e9, 13.1) == kPlaceFailed && fails.src == kSrcNone && fails.tries == 1;
	const float near149[3] = { 649.f, 0.f, 0.f }, near151[3] = { 651.f, 0.f, 0.f };
	const bool offered = NearFailed(fails, near149) && !NearFailed(fails, near151) && !GaveUp(fails);
	for (int k = 0; k < 2; k++) { PlaceGive(fails, kSrcRing, p1, 14, 20.0 + 10 * k); PlaceStep(fails, 0, 500.f, -1e9, 24.0 + 10 * k); }
	True("44 place: not taken within 3 s fails; no point within 150 of it; the third failure gives up: no search, no ground", waits3 &&
		failed1 && offered && GaveUp(fails) && !SearchDue(fails, 1000.0) && NoGround(fails, 1000.0) == 0.f && NoGround(pl, 1000.0) == -1.f);

	// the bearing
	const float me[3] = { 100.f, 200.f, 0.f };
	auto at = [&](float heading, float off) {      // a man 3000 units out at heading + off degrees
		const float a = (heading + off) * 3.14159265f / 180.f;
		const float man[3] = { me[0] + 3000.f * sinf(a), me[1] + 3000.f * cosf(a), 50.f };
		return PointedAt(me, man, heading * 3.14159265f / 180.f, 50.f);
	};
	True("42 aim: 0 and 49 degrees yes, 51 and 180 no, to both sides", at(90.f, 0.f) && at(90.f, 49.f) && at(90.f, -49.f) &&
		!at(90.f, 51.f) && !at(90.f, -51.f) && !at(90.f, 180.f));
	True("42 aim: the same across north and across south", at(350.f, 49.f) && !at(350.f, 51.f) && at(10.f, -49.f) &&
		!at(10.f, -51.f) && at(170.f, 49.f) && !at(170.f, 51.f) && at(-20.f, 49.f) && !at(-20.f, 51.f));

	// the group's stamps
	Stamp list[3];
	StampClear(list, 3);
	int g1 = 0, g2 = 0;
	StampNote(list, 3, &g1, 1, 14, 10.0);
	StampNote(list, 3, &g1, 2, 14, 12.0);
	StampNote(list, 3, &g1, 1, 14, 13.0);
	True("42 stamps: another man of the group at the same target, the latest; not his own, not another group's or target's",
		close(StampSince(list, 3, &g1, 1, 14, 15.0), 3.0) && close(StampSince(list, 3, &g1, 2, 14, 15.0), 2.0) &&
		StampSince(list, 3, &g2, 3, 14, 15.0) < 0.f && StampSince(list, 3, &g1, 3, 15, 15.0) < 0.f);
	StampNote(list, 3, &g2, 5, 14, 14.0);
	StampNote(list, 3, &g2, 6, 14, 15.0);
	True("42 stamps: a full list gives the oldest place", close(StampSince(list, 3, &g1, 9, 14, 15.0), 2.0) &&
		StampSince(list, 3, &g1, 1, 14, 15.0) < 0.f);

	// the range rule with the AI Merge's values: maximum x 40, absolute maximum x 100 of that
	auto cut = [&](int type, float R, float mn, Range& r) {
		r = Range{ mn, R * 40.f, R * 4000.f };
		return RangeCut(type, R, c.rangeClose, c.rangeFire, r);
	};
	Range r;
	bool ok = cut(5, 600.f, 128.f, r) && r.min == 128.f && r.max == 1200.f && r.absolute == 2400.f;
	ok = ok && cut(3, 768.f, 256.f, r) && r.min == 256.f && r.max == 1536.f && r.absolute == 3072.f;
	ok = ok && cut(9, 3548.f, 256.f, r) && r.max == 7096.f && r.absolute == 14192.f;
	True("42 range: 600, 768 and 3548 close in to twice and fire within four times", ok);
	True("42 range: melee (2) and thrown weapons (10), and a weapon without a maximum, are left alone",
		!cut(2, 768.f, 256.f, r) && r.max == 30720.f && !cut(10, 768.f, 256.f, r) && r.absolute == 3072000.f &&
		!RangeCut(3, 0.f, 2.f, 4.f, r) && r.max == 30720.f);
	r = Range{ 900.f, 30720.f, 3072000.f };
	RangeCut(3, 768.f, 2.f, 4.f, r);
	const bool half = r.min == 768.f;
	r = Range{ 256.f, 1000.f, 1000.f };
	RangeCut(3, 768.f, 2.f, 4.f, r);
	True("42 range: a minimum above half the new maximum becomes that half; a projectile's shorter reach stays", half &&
		r.min == 256.f && r.max == 1000.f && r.absolute == 1000.f);

	// the INI
	static cfg::Ini ini;
	const char* high = "[Tactics]\nbMeleeHold = 1\nfMeleeRush = 9000\nfMeleeView = 200\nfMeleeLookAway = 99\n"
		"fMeleeHoldTime = 9999\nfMeleeJoin = 99999\nfMeleeFireCover = 99999\nfMeleeCoverMax = 99999\nbRange = 1\n"
		"fRangeClose = 99\nfRangeFire = 9999\nbLog = 1\nbHoldSight = 1\nfHoldSightTime = 99\nbHoldThrown = 1\n"
		"bGround = 1\nfGroundMax = 9999\niGroundSources = 99\niGroundRays = 999\nfGroundHead = 999\nbPatterns = 1\nfHopRest = 999\n"
		"fHopMax = 99999\nfHopGain = 9999\nfSideGain = 999\nfWaitNear = 99999\niDebugPattern = 9\n"
		"bFlankPlace = 1\nbFlankShort = 1\nbHighGround = 1\nfShortGun = 9999\nfLongGun = 99999\nfHighMin = 9999\n"
		"fHighWalk = 9999\nfRoleTime = 999\nbDebugRoles = 1\nbByKind = 1\nbHops = 1\nbHoldSeen = 1\nfFlankFar = 99999\n";
	ini.Parse(high, strlen(high));
	static cfg::Settings s;
	s = cfg::Load(ini);
	True("[Tactics] read and cut from above", s.tactics.hold && s.tactics.range && s.tactics.log && s.tactics.rush == 4000.f &&
		s.tactics.view == 180.f && s.tactics.lookAway == 30.f && s.tactics.holdTime == 600.f && s.tactics.join == 20000.f &&
		s.tactics.fireCover == 20000.f && s.tactics.coverMax == 20000.f && s.tactics.rangeClose == 40.f &&
		s.tactics.rangeFire == 1000.f && s.tactics.holdSight && s.tactics.thrown && s.tactics.sightTime == 30.f);
	True("[Tactics] version 44's keys cut from above", s.tactics.ground && s.tactics.groundMax == 3000.f && s.tactics.sources == 7 &&
		s.tactics.rays == 64 && s.tactics.head == 150.f && s.tactics.patterns && s.tactics.hopRest == 60.f && s.tactics.hopMax ==
		3000.f && s.tactics.hopGain == 1000.f && s.tactics.sideGain == 90.f && s.tactics.waitNear == 6000.f && s.tactics.debugPattern == 3);
	True("[Tactics] version 45's keys cut from above", s.tactics.flankPlace && s.tactics.flankShort && s.tactics.highGround &&
		s.tactics.shortGun == 3000.f && s.tactics.longGun == 20000.f && s.tactics.highMin == 1000.f && s.tactics.highWalk ==
		4000.f && s.tactics.roleTime == 120.f && s.tactics.debugRoles && s.tactics.byKind);
	True("[Tactics] version 48: bHops is read, and the Round's reach is that of the values read", s.tactics.hops &&
		s.tactics.roundReach == RoundReach(s.tactics) && s.tactics.roundReach < 6001.f);
	True("[Tactics] version 50's keys read and cut from above", s.tactics.holdSeen && s.tactics.flankFar == 20000.f);
	const char* low = "[Tactics]\nfMeleeRush = 1\nfMeleeView = -1\nfMeleeLookAway = -1\nfMeleeHoldTime = -1\n"
		"fMeleeJoin = -1\nfMeleeFireCover = -1\nfMeleeCoverMax = -1\nfRangeClose = 0\nfRangeFire = 0\nfHoldSightTime = 0\n"
		"fGroundMax = 0\niGroundSources = -1\niGroundRays = 0\nfGroundHead = 0\nfHopRest = 0\nfHopMax = 0\nfHopGain = 0\n"
		"fSideGain = 0\nfWaitNear = 0\niDebugPattern = -9\nfShortGun = 0\nfLongGun = 0\nfHighMin = 0\nfHighWalk = 0\n"
		"fRoleTime = 0\nfFlankFar = 0\n";
	ini.Parse(low, strlen(low));
	s = cfg::Load(ini);
	True("[Tactics] cut from below; fRangeFire not below fRangeClose", !s.tactics.hold && s.tactics.rush == 800.f &&
		s.tactics.view == 0.f && s.tactics.lookAway == 0.f && s.tactics.holdTime == 0.f && s.tactics.join == 0.f &&
		s.tactics.fireCover == 0.f && s.tactics.coverMax == 0.f && s.tactics.rangeClose == 0.5f && s.tactics.rangeFire == 0.5f &&
		!s.tactics.holdSight && !s.tactics.thrown && s.tactics.sightTime == 0.5f);
	True("[Tactics] version 44's keys cut from below; fWaitNear not below 1.5 times fMeleeRush", !s.tactics.ground && !s.tactics.patterns &&
		s.tactics.groundMax == 300.f && s.tactics.sources == 0 && s.tactics.rays == 4 && s.tactics.head == 20.f && s.tactics.hopRest ==
		1.f && s.tactics.hopMax == 200.f && s.tactics.hopGain == 50.f && s.tactics.sideGain == 5.f && s.tactics.waitNear == 1200.f &&
		s.tactics.debugPattern == -1);
	True("[Tactics] version 45's keys cut from below; fLongGun not below fShortGun", !s.tactics.flankPlace && !s.tactics.flankShort &&
		!s.tactics.highGround && s.tactics.shortGun == 300.f && s.tactics.longGun == 300.f && s.tactics.highMin == 50.f &&
		s.tactics.highWalk == 300.f && s.tactics.roleTime == 5.f && !s.tactics.debugRoles);
	True("[Tactics] version 50's keys cut from below", !s.tactics.holdSeen && s.tactics.flankFar == 1000.f);
	FILE* file = nullptr;
	fopen_s(&file, "NVCombat.ini", "rb");
	static char text[65536];
	const size_t len = file ? fread(text, 1, sizeof(text), file) : 0;
	if (file) fclose(file);
	static const char* const keys[] = { "bMeleeHold", "fMeleeRush", "fMeleeView", "fMeleeLookAway", "fMeleeHoldTime",
		"fMeleeJoin", "fMeleeFireCover", "fMeleeCoverMax", "bRange", "fRangeClose", "fRangeFire", "bLog",
		"bHoldSight", "fHoldSightTime", "bHoldThrown", "bGround", "fGroundMax", "iGroundSources", "iGroundRays", "fGroundHead",
		"bPatterns", "fHopRest", "fHopMax", "fHopGain", "fSideGain", "fWaitNear", "iDebugPattern",
		"bFlankPlace", "bFlankShort", "bHighGround", "fShortGun", "fLongGun", "fHighMin", "fHighWalk", "fRoleTime", "bDebugRoles", "bByKind", "bHops",
		"bHoldSeen", "fFlankFar" };
	int found = 0;
	float v, last = -1.f;
	const bool parsed = len > 0 && len < sizeof(text) && ini.Parse(text, len);
	for (const char* key : keys) found += ini.Find("Tactics", key, v) ? 1 : 0;
	s = cfg::Load(ini);
	True("the settings file names version 44's twelve [Tactics] keys at their built-in values", !s.tactics.ground && !s.tactics.patterns &&
		s.tactics.groundMax == c.groundMax && s.tactics.sources == c.sources && s.tactics.rays == c.rays && s.tactics.head == c.head &&
		s.tactics.hopRest == c.hopRest && s.tactics.hopMax == c.hopMax && s.tactics.hopGain == c.hopGain && s.tactics.sideGain ==
		c.sideGain && s.tactics.waitNear == c.waitNear && s.tactics.debugPattern == c.debugPattern);
	True("the settings file names version 45's nine [Tactics] keys at their built-in values", !s.tactics.flankPlace &&
		!s.tactics.flankShort && !s.tactics.highGround && s.tactics.shortGun == c.shortGun && s.tactics.longGun == c.longGun &&
		s.tactics.highMin == c.highMin && s.tactics.highWalk == c.highWalk && s.tactics.roleTime == c.roleTime && !s.tactics.debugRoles);
	True("the settings file names the 40 [Tactics] keys, version 50's two and version 43's fifteen at their built-in values, the switches 0, and its last "
		"key is within the reader's 384", parsed && found == 40 && !s.tactics.holdSeen && s.tactics.flankFar == c.flankFar && !s.tactics.byKind && !s.tactics.hops && !s.tactics.holdSight && !s.tactics.thrown && s.tactics.sightTime == c.sightTime &&
		 !s.tactics.hold && !s.tactics.range && !s.tactics.log &&
		s.tactics.rush == c.rush && s.tactics.view == c.view && s.tactics.lookAway == c.lookAway &&
		s.tactics.holdTime == c.holdTime && s.tactics.join == c.join && s.tactics.fireCover == c.fireCover &&
		s.tactics.coverMax == c.coverMax && s.tactics.rangeClose == c.rangeClose && s.tactics.rangeFire == c.rangeFire &&
		ini.Find("Fix", "iSet3DGuardLog", last) && last == 32.f);
}

// Runs a full transition at a fixed frame rate and returns its 10 to 90 % time in frames, read from the
// aim weight by linear interpolation between frames (as the oracle's `curve` does on the picture).
static double Time1090(bool in, float length, double fps) {
	float dt = float(1.0 / fps);
	float u = in ? 0.f : 1.f;
	double prevA = in ? 0.0 : 1.0, t10 = -1.0, t90 = -1.0;
	for (int frame = 1; frame < 1000; frame++) {
		u = cam::StepAim(u, in, dt, length, length);
		double a = cam::Smoothstep(u);
		double p = in ? a : 1.0 - a, pp = in ? prevA : 1.0 - prevA;   // progress 0 to 1
		if (t10 < 0.0 && p >= 0.1) t10 = frame - 1 + (0.1 - pp) / (p - pp);
		if (t90 < 0.0 && p >= 0.9) { t90 = frame - 1 + (0.9 - pp) / (p - pp); break; }
		prevA = a;
	}
	return (t90 - t10) * 60.0 / fps;   // in frames of a 60 fps recording
}

// ---- version 46: by kind (docs/feature-plan.md, F13, "Version 46, to build", steps 1 to 3)
static void TestByKind() {
	using namespace f10;
	auto close = [](double a, double b) { return fabs(a - b) < 1e-5; };
	auto modIndex = [](const char*, void*) -> int { return 0; };
	static Table t;
	// one K line of the kind "fiend" and a plain one after it; true when the first is read, `d` its doctrine
	tac::Doctrine d;
	auto line = [&](const char* values, int bad) {
		char text[256];
		_snprintf_s(text, sizeof(text), _TRUNCATE, "K\tfiend\tfull\t0.2\t0.45\t0.2%s\nK\tciv\tfull\t0.3\t1.6\t0.5\n", values);
		const bool ok = ParseTable(text, strlen(text), modIndex, nullptr, t);
		const bool read = KindIndex(t, "fiend") == 0;
		const int civ = KindIndex(t, "civ");
		if (read) d = t.kinds[0].doctrine;
		return ok && t.badLines == bad && civ >= 0 && !t.kinds[civ].doctrine.set && read;
	};
	auto refused = [&](const char* values) { t.badLines = 0; return !line(values, 1) && t.badLines == 1 && t.kindCount == 1; };
	t.badLines = 0;
	const bool thirteen = line("\t25\t20\t20.5\t35\t0.5\t0.2\t0.9", 0);
	True("46 table: a K line of thirteen fields gives its seven values, and the one after it, of six, none", thirteen && d.set &&
		close(d.weight[0], 25) && close(d.weight[1], 20) && close(d.weight[2], 20.5) && close(d.weight[3], 35) && close(d.flank, 0.5) &&
		close(d.high, 0.2) && close(d.patience, 0.9) && close(t.kinds[0].recover, 0.2) && DoctrineKinds(t) == 1);
	t.badLines = 0;
	const bool six = line("", 0) && !d.set && DoctrineKinds(t) == 0 && close(t.kinds[0].judgement, 0.2) && close(t.kinds[0].nerve, 0.45);
	t.badLines = 0;
	const bool crlf = line("\t0\t0\t1\t0\t0\t1\t0.25\r", 0) && d.set && close(d.patience, 0.25);
	t.badLines = 0;
	const bool four = line("\t0\t0\t1\t0\t0\t1\t4", 0) && d.set && close(d.patience, 4.0);
	True("46 table: six fields as before; the limits themselves and a CR LF are read", six && crlf && four);
	True("46 table: errors: 7, 12 and 14 fields", refused("\t25") && refused("\t25\t20\t20\t35\t0.5\t0.2") &&
		refused("\t25\t20\t20\t35\t0.5\t0.2\t0.9\t1"));
	True("46 table: errors: a negative weight, four weights of 0, a chance of 1.2 and of -0.1, a factor of 0.2 and of 4.1",
		refused("\t25\t-20\t20\t35\t0.5\t0.2\t0.9") && refused("\t0\t0\t0\t0\t0.5\t0.2\t0.9") && refused("\t25\t20\t20\t35\t1.2\t0.2\t0.9") &&
		refused("\t25\t20\t20\t35\t0.5\t-0.1\t0.9") && refused("\t25\t20\t20\t35\t0.5\t0.2\t0.2") &&
		refused("\t25\t20\t20\t35\t0.5\t0.2\t4.1"));
	True("46 table: errors: an empty field, a word, a number with a tail, nan", refused("\t25\t\t20\t35\t0.5\t0.2\t0.9") &&
		refused("\t25\tx\t20\t35\t0.5\t0.2\t0.9") && refused("\t25\t20\t20\t35\t0.5x\t0.2\t0.9") && refused("\t25\t20\t20\t35\t0.5\t0.2\tnan"));

	// the use: a kind's numbers, and the formulas without them
	const tac::Doctrine fiend = { true, { 25.f, 20.f, 20.f, 35.f }, 0.5f, 0.2f, 1.5f };
	float w[tac::kPatterns], f[tac::kPatterns];
	tac::PatternWeights(0.9f, w, &fiend);
	tac::PatternWeights(0.9f, f);
	True("46 use: the weights are the table's whatever J is, and the formula's without the fields", w[0] == 25.f && w[1] == 20.f && w[2] == 20.f &&
		w[3] == 35.f && close(f[0], 0.1) && close(f[1], 0.95) && close(f[2], 1.15) && close(f[3], 0.5));
	int drawn[tac::kPatterns] = {};
	for (int k = 0; k < 1000; k++) drawn[tac::PatternDraw(w, (k + 0.5) / 1000.0)]++;
	True("46 use: a Fiend gang's draw over 1,000 even steps: 250 Run, 200 Creep, 200 Round, 350 Wait", drawn[0] == 250 && drawn[1] == 200 &&
		drawn[2] == 200 && drawn[3] == 350);
	True("46 use: the two chances", tac::RoleChance(tac::kRoleFlank, 1.f, &fiend) == 0.5f && tac::RoleChance(tac::kRoleHigh, 1.f, &fiend) ==
		0.2f && tac::RoleChance(tac::kRoleNone, 1.f, &fiend) == 0.f && close(tac::RoleChance(tac::kRoleFlank, 1.f), 0.8));
	auto held = [&](const tac::Doctrine* of) {     // the whole seconds he is held with the gun on him, at J 0.2
		tac::Man m;
		memset(&m, 0, sizeof(m));
		tac::Reset(m);
		tac::In in;
		memset(&in, 0, sizeof(in));
		in.scope = in.aimed = in.sight = true;
		in.dist = 3000.f;
		in.sinceHit = in.sinceJoin = in.noGround = in.sinceGo = -1.f;
		in.J = 0.2f;
		in.maxGap = 3.f;
		in.doctrine = of;
		const tac::Cfg c;
		for (int k = 0; k <= 100; k++) { in.t = 100.0 + k; tac::Step(m, in, c); if (m.over) return k; }
		return -1;
	};
	True("46 use: the patience at J 0.2 is 28 s by the formula and 42 with the factor 1.5", held(nullptr) == 28 && held(&fiend) == 42);

	// the release's table: as it is, and with its K lines cut to the six fields of version 41's
	static char text[400000], old[400000];
	FILE* file = nullptr;
	fopen_s(&file, "NVCombat_F10.txt", "rb");
	const size_t len = file ? fread(text, 1, sizeof(text) - 1, file) : 0;
	if (file) fclose(file);
	size_t n = 0;
	int tabs = 0;
	bool k = false;
	for (size_t i = 0; i < len; i++) {
		if (i == 0 || text[i - 1] == '\n') { k = text[i] == 'K'; tabs = 0; }
		if (text[i] == '\t') tabs++;
		if (!k || tabs < 6 || text[i] == '\n') old[n++] = text[i];
	}
	const bool whole = len > 0 && len < sizeof(text) - 1;
	t.badLines = t.unknownKind = 0;
	const bool now = ParseTable(text, len, modIndex, nullptr, t) && t.badLines == 0 && t.unknownKind == 0 && t.kindCount == 94 &&
		DoctrineKinds(t) == 29;
	const int ranger = KindIndex(t, "ncr_ranger"), civilian = KindIndex(t, "civilian");
	const bool values = ranger >= 0 && civilian >= 0 && close(t.kinds[ranger].doctrine.weight[0], 5) &&
		close(t.kinds[ranger].doctrine.patience, 1.5) && close(t.kinds[ranger].judgement, 0.85) && !t.kinds[civilian].doctrine.set;
	const int bases = t.baseCount;
	const bool before = ParseTable(old, n, modIndex, nullptr, t) && t.badLines == 0 && t.unknownKind == 0 && t.kindCount == 94 &&
		DoctrineKinds(t) == 0 && t.baseCount == bases;
	True("46 table: the plugin's own table: 94 kinds, 29 with the seven values, no error; with six fields a line, as version 41 had it, none "
		"with them and no error", whole && now && values && before);
	FreeTable(t);
}

// ---- F10 (version 30): the flight decision (docs/feature-plan.md, F10, "The design", "The design, changed" and "The
// roster, step 2, done"; src/f10_math.h)
// Its own function, so that its locals stay out of main's frame. Version 30 made an Ini 36.9 KB (256 keys; 27.6 KB with
// 192), and with the 35 of them that lay on main's stack the test ended in a stack overflow before its first line
// (0xC00000FD, 2026-12-03). Every Ini of this file is static since then.
static void TestF10() {
	using namespace f10;
	auto close = [](float a, float b) { return fabs(a - b) < 1e-5f; };

	// the table's text, as tools/f10_table.py writes it, with the faults a hand could add
	static Table t;
	static char text[] =
		"; a comment\n"
		"K\tncr_ranger\tfull\t0.85\t0.45\t0.4\r\n"
		"K\tjackal\tfull\t0.25\t0.7\t0.3\n"
		"K\tmachine\tnone\t0.5\t1\t0\n"
		"K\tn_benny\treposition\t0.6\t0.5\t0.35\n"
		"K\tby_entry\tentry\t0\t0\t0\n"
		"K\tnpc_default\tfull\t0.5\t0.6\t0.3\n"
		"K\tcreature_default\tfull\t0.3\t0.7\t0.3\n"
		"D\tnpc_default\tcreature_default\n"
		"C\tFalloutNV.esm\t08D424\tncr_ranger\n"
		"T\t6\tmachine\n"
		"B\tFalloutNV.esm\t174084\tncr_ranger\t-\n"
		"B\tFalloutNV.esm\t1689CF\tjackal\t3\n"
		"B\tFalloutNV.esm\t10596D\tn_benny\tng\n"
		"B\tfalloutnv.ESM\t000ABC\tby_entry\t-\n"
		"B\tMod.esp\t000801\tjackal\tg\n"
		"B\tMissing.esp\t000802\tjackal\t-\n"
		"B\tFalloutNV.esm\t000900\tno_such_kind\t-\n"
		"X\twhat\n"
		"K\tbroken\tfull\tx\t1\t0\n";
	auto modIndex = [](const char* name, void*) -> int {
		if (!_stricmp(name, "FalloutNV.esm")) return 0;
		if (!_stricmp(name, "Mod.esp")) return 0x1B;
		return -1;
	};
	bool parsed = ParseTable(text, sizeof(text) - 1, modIndex, nullptr, t);
	const int kRanger = 0, kJackal = 1, kMachine = 2, kBenny = 3, kNpcDefault = 5, kCreatureDefault = 6;
	True("F10 table: 7 kinds, 5 bases, 1 class, a creature type and the two fallbacks", parsed && t.kindCount == 7 &&
		t.baseCount == 5 && t.classCount == 1 && t.creatureType[6] == kMachine && t.creatureType[0] == -1 &&
		KindIndex(t, "machine") == kMachine && t.npcDefault == kNpcDefault && t.creatureDefault == kCreatureDefault);
	True("F10 table: 19 lines; 2 not understood (the first is kept), 1 of a plugin that is not loaded, 1 of an unknown kind",
		t.lines == 19 && t.badLines == 2 && !strcmp(t.firstBad, "X\twhat") && t.unknownPlugin == 1 &&
		!strcmp(t.firstUnknownPlugin, "Missing.esp") && t.unknownKind == 1);
	True("F10 table: a kind's values, from a line that ends in CR LF; the four modes", !strcmp(t.kinds[kRanger].name, "ncr_ranger") &&
		t.kinds[kRanger].mode == kFull && close(t.kinds[kRanger].judgement, 0.85f) && close(t.kinds[kRanger].nerve, 0.45f) &&
		close(t.kinds[kRanger].recover, 0.4f) && t.kinds[kMachine].mode == kNone && t.kinds[kBenny].mode == kReposition &&
		t.kinds[4].mode == kEntry);
	{
		const Base* mod = FindBase(t, 0x1B000801);
		const Base* jackal = FindBase(t, 0x001689CF);
		const Base* benny = FindBase(t, 0x0010596D);
		True("F10 table: the bases sorted by form ID, the plugin's load index on top (its name in any case); the flags",
			t.bases[0].key == 0x00000ABC && t.bases[4].key == 0x1B000801 && mod && mod->kind == kJackal && mod->flags == kGuard &&
			jackal && jackal->flags == kAs3 && benny && benny->flags == (kNamed | kGuard) && !FindBase(t, 0x1B000802) &&
			!FindBase(t, 0x00000900) && !FindBase(t, 0));
	}

	// the runtime key ("The roster, step 2, done", item 4)
	auto key = [&](unsigned placed, unsigned picked, unsigned base, bool creature, unsigned cls, int ctype) {
		KeyIn in = { placed, picked, base, creature, cls, ctype };
		return ResolveKey(t, in);
	};
	KeyOut k = key(0x0010596D, 0x001689CF, 0xFF000123, false, 0, -1);
	True("F10 key: a placed base with a named line comes before the picked entry", k.kind == kBenny && k.source == kSrcNamed && !k.as3);
	k = key(0x00000ABC, 0x001689CF, 0xFF000123, false, 0, -1);
	True("F10 key: else the picked entry's base, with its `as3`", k.kind == kJackal && k.source == kSrcEntry && k.as3);
	True("F10 key (version 34): the row's form ID comes with it", k.key == 0x001689CF);
	k = key(0x1B000801, 0x001689CF, 0xFF000123, false, 0, -1);
	True("F10 key: the entry's `as3` is withdrawn when the placed base is guarded", k.kind == kJackal && k.source == kSrcEntry &&
		!k.as3);
	k = key(0x001689CF, 0, 0x001689CF, false, 0, -1);
	True("F10 key: else the placed base", k.kind == kJackal && k.source == kSrcPlaced && k.as3);
	k = key(0x00999999, 0, 0x00174084, false, 0, -1);
	True("F10 key: else the base he has now", k.kind == kRanger && k.source == kSrcBase && !k.as3);
	k = key(0x00000ABC, 0, 0x00000ABC, false, 0x0008D424, -1);
	True("F10 key: a `by_entry` base gives no kind by itself: his class", k.kind == kRanger && k.source == kSrcClass);
	True("F10 key (version 34): a class gives no row's form ID", k.key == 0);
	k = key(0x00000ABC, 0x00000ABC, 0x00000ABC, false, 0x00012345, -1);
	True("F10 key: a class without a line: npc_default", k.kind == kNpcDefault && k.source == kSrcDefault);
	k = key(0x00999999, 0, 0x00999999, true, 0, 6);
	True("F10 key: a creature the table does not list: its creature type", k.kind == kMachine && k.source == kSrcType);
	k = key(0x00999999, 0, 0x00999999, true, 0x0008D424, 3);
	True("F10 key: a creature type without a line: creature_default (a creature has no class)", k.kind == kCreatureDefault &&
		k.source == kSrcDefault);
	{
		static Table empty;
		static char nothing[] = "; only a comment\nB\tFalloutNV.esm\t174084\tncr_ranger\t-\n";
		bool ok = ParseTable(nothing, sizeof(nothing) - 1, modIndex, nullptr, empty);
		KeyIn in = { 0x00174084, 0, 0x00174084, false, 0x0008D424, -1 };
		KeyOut none = ResolveKey(empty, in);
		True("F10 table: a text without a kind is refused, and no key gives a kind from it", !ok && empty.kindCount == 0 &&
			empty.baseCount == 0 && empty.unknownKind == 1 && none.kind == -1 && none.source == kSrcNone);
		FreeTable(empty);
	}

	// the confidence rules ("The roster, step 2, done", item 6)
	{
		Conf c = ConfRules(4, 4, true, 4, 4);
		True("F10 confidence: 4 on an `as3` base whose value is his form's is read as 3", c.own == 3 && c.read3 && c.eff == 3 &&
			!c.script0);
		c = ConfRules(4, 4, false, 4, 4);
		True("F10 confidence: 4 on another base stays 4", c.own == 4 && !c.read3 && c.eff == 4);
		c = ConfRules(4, 3, true, 3, 4);
		True("F10 confidence: 4 that a script gave him (his form has 3) stays 4", c.own == 4 && !c.read3);
		c = ConfRules(100, 4, true, 4, 4);
		True("F10 confidence: a value above 4 is 4, and not read as 3 (Dean's 100)", c.own == 4 && !c.read3 && c.eff == 4);
		c = ConfRules(0, 2, false, 2, 2);
		True("F10 confidence: 0 that his form does not have: a script sends him away", c.own == 0 && c.script0);
		c = ConfRules(0, 0, false, 0, 0);
		True("F10 confidence: 0 that his form has is only Cowardly", c.own == 0 && !c.script0 && c.eff == 0);
		c = ConfRules(2, 2, false, 2, 3);
		True("F10 confidence: the engine's raise for a fleeing man in this fight adds to the nerve's value", c.own == 2 && c.eff == 3);
		c = ConfRules(3, 3, false, 2, 4);
		True("F10 confidence: the raised value ends at 4", c.own == 3 && c.eff == 4);
		c = ConfRules(-3, 2, false, 2, 2);
		True("F10 confidence: a value below 0 is 0", c.own == 0 && !c.script0);
		True("F10 mode: a full kind at confidence 4 gets reposition at most; below 4 it stays full; none and reposition stay",
			ModeFor(kFull, 4) == kReposition && ModeFor(kFull, 3) == kFull && ModeFor(kNone, 4) == kNone &&
			ModeFor(kReposition, 2) == kReposition);
	}

	// the draws ("The design", items 5 and 8)
	const int kDraws = 20000;
	const unsigned kEnemyRef = 0x00000014u, kFight = 0x1A2B3C40u, kFirstMan = 0xFF000A00u;
	{
		double sum = 0.0, squares = 0.0, lo = 0.0, hi = 0.0, usum = 0.0, ulo = 1.0, uhi = -1.0;
		for (int i = 1; i <= kDraws; i++) {
			double z = NormalOf(kFirstMan + unsigned(i), kEnemyRef, kFight);
			sum += z;
			squares += z * z;
			if (z < lo) lo = z;
			if (z > hi) hi = z;
			double u = SpreadOf(kFirstMan + unsigned(i), kFight);
			usum += u;
			if (u < ulo) ulo = u;
			if (u > uhi) uhi = u;
		}
		double mean = sum / kDraws;
		Near("F10 draws: the mean of 20,000 men's draws for one enemy in one fight", mean, 0.0, 0.03);
		Near("F10 draws: their spread", sqrt(squares / kDraws - mean * mean), 1.0, 0.03);
		True("F10 draws: held to -3 to 3", lo >= -3.0 && hi <= 3.0 && lo < -2.0 && hi > 2.0);
		Near("F10 draws: the nerve's draw, its mean", usum / kDraws, 0.0, 0.02);
		True("F10 draws: the nerve's draw stays inside -1 to 1 and comes near both ends", ulo > -1.0 && uhi < 1.0 && ulo < -0.99 &&
			uhi > 0.99);
		True("F10 draws: the same man, enemy and fight give the same draw; another fight, or the two swapped, another",
			NormalOf(1, 2, 3) == NormalOf(1, 2, 3) && NormalOf(1, 2, 3) != NormalOf(1, 2, 4) && NormalOf(1, 2, 3) != NormalOf(2, 1, 3) &&
			SpreadOf(1, 3) == SpreadOf(1, 3) && SpreadOf(1, 3) != SpreadOf(1, 4));
	}

	// the verdict ("The design", items 4 to 9)
	Cfg cfg10;
	auto man = [](int mode, float judgement, float nerve, int conf) {
		ManIn m;
		memset(&m, 0, sizeof(m));
		m.mode = mode;
		m.kindJudgement = judgement;
		m.kindNerve = nerve;
		m.recover = 0.4f;
		m.conf = conf;
		m.perception = 5.f;
		m.intelligence = 5.f;
		m.level = 10.f;
		m.health = 1.f;
		m.strength = 100.f;
		m.reach = 1000.f;
		m.high = true;
		m.repoAllowed = true;
		return m;
	};
	// one enemy of strength 100, 500 units off, both in reach of each other
	auto gaveWay = [&](ManIn m, float own, int n) {
		int count = 0;
		m.strength = own;
		for (int i = 1; i <= n; i++) {
			Enemy e = { 100.f, 500.f, 1000.f, NormalOf(kFirstMan + unsigned(i), kEnemyRef, kFight), kNow };
			count += Judge(m, &e, 1, nullptr, 0, cfg10).verdict;
		}
		return count;
	};
	{
		ManIn ranger = man(kFull, 0.85f, 0.45f, 3);       // level 15, Perception 6, Intelligence 5
		ranger.perception = 6.f;
		ranger.level = 15.f;
		ranger.strength = 47.25f;                          // the true odds 1.5 times his nerve
		Enemy e = { 100.f, 500.f, 1000.f, 0.f, kNow };
		Result v = Judge(ranger, &e, 1, nullptr, 0, cfg10);
		Near("F10: a Ranger of level 15: judgement 0.85 + 0.05 (Perception 6) + 0.05 (level 15)", v.J, 0.95, 1e-5);
		Near("F10: his error: fErrorMax 0.7 times (1 - J)", v.sigma, 0.035, 1e-5);
		Near("F10: his nerve at confidence 3, unhurt: 0.45 times 0.7", v.thr, 0.315, 1e-5);
		Near("F10: with a draw of 0 his R is the true odds", v.R, 0.4725, 1e-5);
		True("F10: the numbers a verdict keeps: one enemy known, who reaches him, 500 units off, the true sum 100",
			v.known == 1 && v.remembered == 0 && v.canReach == 1 && v.nearest == 500.f && v.trueSum == 100.f &&
			close(v.est, 100.f) && close(v.own, 47.25f) && v.verdict == 0 && v.why == kWhyOdds);
		True("F10: the Ranger at odds 1.5 times his nerve never gives way, at two thirds of it always (20,000 draws each)",
			gaveWay(ranger, 47.25f, kDraws) == 0 && gaveWay(ranger, 21.f, kDraws) == kDraws);
		ManIn jackal = man(kFull, 0.25f, 0.7f, 3);         // level 5, Perception 6, Intelligence 4
		jackal.perception = 6.f;
		jackal.intelligence = 4.f;
		jackal.level = 5.f;
		v = Judge(jackal, &e, 1, nullptr, 0, cfg10);
		Near("F10: a Jackal of level 5: judgement 0.25 + 0.05 - 0.05 - 0.05", v.J, 0.2, 1e-5);
		Near("F10: his error", v.sigma, 0.56, 1e-5);
		Near("F10: his nerve at confidence 3: 0.7 times 0.7", v.thr, 0.49, 1e-5);
		// he gives way when e^(0.56 z) is above 1.5, z above 0.724: 23.45 % of a normal draw
		Near("F10: the Jackal at odds 1.5 times his nerve gives way about one time in four (\"The design\", item 12)",
			gaveWay(jackal, 73.5f, kDraws) / double(kDraws), 0.2345, 0.02);
		Near("F10: and at two thirds of his nerve he stays about one time in four",
			1.0 - gaveWay(jackal, 32.6667f, kDraws) / double(kDraws), 0.2345, 0.02);
		ManIn sage = man(kFull, 0.95f, 1.f, 2);
		sage.perception = 10.f;
		e.z = 3.f;
		v = Judge(sage, &e, 1, nullptr, 0, cfg10);
		True("F10: judgement ends at 1: no error, whatever the draw", v.J == 1.f && v.sigma == 0.f && v.est == 100.f);
		ManIn fool = man(kFull, 0.1f, 1.f, 2);
		fool.perception = 1.f;
		fool.intelligence = 1.f;
		fool.level = 1.f;
		v = Judge(fool, &e, 1, nullptr, 0, cfg10);
		Near("F10: judgement ends at 0: the whole error, a draw of 3 makes the enemy e^2.1 times what he is", v.est,
			100.0 * exp(2.1), 0.01);
		True("F10: ... and J is 0", v.J == 0.f && close(v.sigma, 0.7f));
	}
	{
		// the nerve
		ManIn m = man(kFull, 0.5f, 1.f, 0);
		float got[6];
		for (int c = 0; c < 6; c++) {
			m.conf = c;
			got[c] = Nerve(m, cfg10);
		}
		True("F10 nerve: fConf0 to fConf4, Cowardly to Foolhardy: 2, 1.4, 1, 0.7, 0.4 times the kind's; a value above 4 as 4",
			close(got[0], 2.f) && close(got[1], 1.4f) && close(got[2], 1.f) && close(got[3], 0.7f) && close(got[4], 0.4f) &&
			got[5] == got[4]);
		m.conf = 2;
		m.health = 0.5f;
		Near("F10 nerve: at half health 1.5 times (fHurt 1)", Nerve(m, cfg10), 1.5, 1e-5);
		m.health = 0.f;
		Near("F10 nerve: at no health twice", Nerve(m, cfg10), 2.0, 1e-5);
		m.health = 1.f;
		m.u = 1.f;
		Near("F10 nerve: the draw's upper end: 1.2 times (fNerveSpread 0.2)", Nerve(m, cfg10), 1.2, 1e-5);
		m.u = -1.f;
		Near("F10 nerve: its lower end: 0.8 times", Nerve(m, cfg10), 0.8, 1e-5);
	}
	{
		// reach and allies
		Near("F10 reach: a melee man (250 units) 2,800 units off counts half (fReachFloor)", ReachShare(250.f, 2800.f, 0.5f), 0.5, 0.0);
		Near("F10 reach: a rifleman in range counts whole", ReachShare(3000.f, 1500.f, 0.5f), 1.0, 0.0);
		Near("F10 reach: 1,000 units of reach at 1,600: 0.625", ReachShare(1000.f, 1600.f, 0.5f), 0.625, 1e-6);
		Near("F10 reach: no distance: whole", ReachShare(250.f, 0.f, 0.5f), 1.0, 0.0);
		True("F10 allies: whole within fAllyNear, half at the middle, nothing from fAllyFar on",
			AllyWeight(1000.f, 1000.f, 3000.f) == 1.f && AllyWeight(2000.f, 1000.f, 3000.f) == 0.5f &&
			AllyWeight(3000.f, 1000.f, 3000.f) == 0.f && AllyWeight(9000.f, 1000.f, 3000.f) == 0.f &&
			AllyWeight(1500.f, 1000.f, 1000.f) == 0.f);
		ManIn m = man(kFull, 1.f, 1.f, 2);                 // no error, nerve 1
		m.reach = 250.f;                                   // a melee man
		Enemy es[3] = {
			{ 200.f, 2800.f, 250.f, 2.f, kNow },           // melee and far: half
			{ 100.f, 1000.f, 3000.f, -1.f, kRemembered },  // a rifleman he only remembers: 0.7
			{ 500.f, 100.f, 3000.f, 0.f, kUnknown } };     // one he does not know of: not counted
		Ally al[3] = { { 50.f, 500.f }, { 40.f, 2000.f }, { 1000.f, 3000.f } };
		Result v = Judge(m, es, 3, al, 3, cfg10);
		Near("F10: his estimate: 200 at half reach + 100 remembered at fRememberWeight 0.7", v.est, 170.0, 1e-3);
		Near("F10: his own side: 100 at half reach against the nearest known enemy + 50 + 40 at half + 0", v.own, 120.0, 1e-3);
		Near("F10: R", v.R, 120.0 / 170.0, 1e-5);
		True("F10: two of three enemies known, one remembered, one reaches him, the nearest 1,000 units off, true sum 300; "
			"he gives way (R under his nerve 1)", v.known == 2 && v.remembered == 1 && v.canReach == 1 && v.nearest == 1000.f &&
			v.trueSum == 300.f && v.verdict == 1 && v.why == kWhyOdds);
		es[0].known = es[1].known = kUnknown;
		v = Judge(m, es, 3, al, 3, cfg10);
		True("F10: no enemy known: fight", v.verdict == 0 && v.why == kWhyNoEnemy && v.known == 0 && v.est == 0.f);
	}
	{
		// the hold ("The design", item 9)
		ManIn m = man(kFull, 1.f, 0.45f, 3);               // nerve 0.315, no error
		Enemy e = { 100.f, 500.f, 1000.f, 0.f, kNow };
		m.strength = 40.f;                                 // R 0.4: above 0.315, under 0.315 times fRegain 1.5
		bool fights = Judge(m, &e, 1, nullptr, 0, cfg10).verdict == 0;
		m.gaveWay = true;
		bool keeps = Judge(m, &e, 1, nullptr, 0, cfg10).verdict == 1;
		m.strength = 48.f;                                 // R 0.48: above 0.4725
		bool back = Judge(m, &e, 1, nullptr, 0, cfg10).verdict == 0;
		True("F10 hold: R 0.4 against a nerve of 0.315: a man who fights goes on; one who gave way keeps that until R "
			"reaches 0.4725 (fRegain 1.5)", fights && keeps && back);
	}
	{
		// version 33 ("The fight wishes, designed", items 2 and 3): fOwnHealth, fNerveScale, bFledHolds
		Enemy e = { 100.f, 500.f, 1000.f, 0.f, kNow };
		ManIn m = man(kFull, 1.f, 1.f, 2);                 // no error, nerve 1
		m.health = 0.2f;
		m.strength = 40.f;                                 // 200 at full health: twice his enemy
		Cfg v32;                                           // fOwnHealth 1, fHurt 1
		Result a = Judge(m, &e, 1, nullptr, 0, v32);
		Cfg wish;
		wish.ownHealth = 0.f;
		wish.hurt = 0.f;
		Result b = Judge(m, &e, 1, nullptr, 0, wish);
		Near("F10 33: at health 0.2 with fOwnHealth 0 he counts himself at full health (200)", b.own, 200.0, 1e-3);
		True("F10 33: twice his enemy at full health, at health 0.2: gives way with fOwnHealth 1 and fHurt 1 (R 0.4, threshold "
			"1.8), fights with 0 and 0 (R 2, threshold 1)", a.verdict == 1 && close(a.R, 0.4f) && close(a.thr, 1.8f) &&
			b.verdict == 0 && close(b.R, 2.f) && close(b.thr, 1.f));
		Near("F10 33: fOwnHealth 0.5 at health 0.2 counts 0.6 of his full strength", OwnFactor(0.2f, 0.5f) * 40.f, 120.0, 1e-3);
		True("F10 33: fOwnHealth 1 leaves his strength as the engine gives it, at any health (also under 0.05)",
			OwnFactor(0.2f, 1.f) == 1.f && OwnFactor(0.01f, 1.f) == 1.f && OwnFactor(1.f, 0.f) == 1.f);
		Near("F10 33: under health 0.05 the full strength is taken as 20 times the current", OwnFactor(0.01f, 0.f), 20.0, 1e-4);

		m = man(kFull, 1.f, 1.f, 2);
		Cfg scaled;
		scaled.nerveScale = 0.4f;
		m.strength = 50.f;
		Result c50 = Judge(m, &e, 1, nullptr, 0, scaled);
		m.strength = 20.f;
		Result c20 = Judge(m, &e, 1, nullptr, 0, scaled);
		True("F10 33: fNerveScale 0.4, nerve 1, confidence 2: threshold 0.4; he fights at R 0.5 and gives way at R 0.2",
			close(c50.thr, 0.4f) && c50.verdict == 0 && close(c50.R, 0.5f) && c20.verdict == 1 && close(c20.R, 0.2f));

		// a man who gave way: his enemy is remembered and stands where his reach share is 0.5
		m = man(kFull, 1.f, 1.f, 2);                       // his reach 1000 units
		m.strength = 30.f;
		Result sent = Judge(m, &e, 1, nullptr, 0, cfg10);  // R 0.3 under 1
		m.gaveWay = true;
		Cfg held;
		held.fledHolds = 1;
		Enemy far2 = { 100.f, 2000.f, 1000.f, 0.f, kRemembered }, far5 = { 100.f, 5000.f, 1000.f, 0.f, kRemembered };
		Result h2 = Judge(m, &far2, 1, nullptr, 0, held), h5 = Judge(m, &far5, 1, nullptr, 0, held);
		Result o2 = Judge(m, &far2, 1, nullptr, 0, cfg10);
		True("F10 33: bFledHolds: the man who gave way counts his remembered enemy whole: his R (0.15) is not above the R that "
			"sent him away (0.3) and the same at 2000 and 5000 units; without it R rises (0.43)", sent.verdict == 1 &&
			close(sent.R, 0.3f) && h2.R <= sent.R && h2.R == h5.R && close(h2.est, 100.f) && h2.verdict == 1 &&
			o2.R > sent.R && close(o2.est, 35.f));
		m.gaveWay = false;
		Result fresh2 = Judge(m, &far2, 1, nullptr, 0, held);
		m.gaveWay = true;
		m.mode = kReposition;
		Result repo2 = Judge(m, &far2, 1, nullptr, 0, held);
		True("F10 33: bFledHolds counts whole only for a man in mode full whose verdict to give way stands",
			close(fresh2.est, 35.f) && close(repo2.est, 35.f));
	}
	{
		// version 33 ("The fight wishes, designed", item 5): the fire hold
		Man h;
		ManReset(h, 0xC1);
		int s1 = 0, s2 = 0;
		ManNewFight(h, &s1, false, -1e9);
		bool none0 = !FireHoldStart(h, kFull, 0, false, -1.f, 0.21f, 10.0, 6.f, 700.f) && h.hold == kHoldUndecided;
		bool started = FireHoldStart(h, kFull, 1, false, 2000.f, 0.21f, 11.0, 6.f, 700.f);
		True("F10 33 hold: no enemy known decides nothing; at the first verdict with one he holds for 6 x (0.5 + J) s, 4.26 s "
			"for a ganger (J 0.21)", none0 && started && h.hold == kHoldOn && close(h.holdLen, 4.26f) && FireHoldOn(h, 11.0) &&
			FireHoldOn(h, 15.2) && !FireHoldOn(h, 15.3));
		True("F10 33 hold: decided once: a later verdict starts no second one", !FireHoldStart(h, kFull, 1, false, 2000.f,
			0.21f, 12.0, 6.f, 700.f) && h.holdStart == 11.0);
		bool on = !FireHoldUpdate(h, 14.0, false, 1500.f, 700.f) && h.hold == kHoldOn;
		bool over = FireHoldUpdate(h, 15.5, false, 1500.f, 700.f);
		True("F10 33 hold: over after its length, held 4.26 s", on && over && h.hold == kHoldOver && h.holdEnd == kHoldEndTime &&
			close(float(h.holdOverAt - h.holdStart), 4.26f) && !FireHoldOn(h, 12.0) &&
			!FireHoldStart(h, kFull, 1, false, 2000.f, 0.21f, 16.0, 6.f, 700.f) && !FireHoldUpdate(h, 17.0, true, 100.f, 700.f));
		ManNewFight(h, &s2, false, -1e9);
		FireHoldStart(h, kFull, 1, false, 2000.f, 0.85f, 20.0, 6.f, 700.f);
		bool ranger = close(h.holdLen, 8.1f);
		bool hit = FireHoldUpdate(h, 21.0, true, 2000.f, 700.f) && h.holdEnd == kHoldEndHit && !FireHoldOn(h, 21.5);
		True("F10 33 hold: a new fight decides again; a ranger (J 0.85) holds 8.1 s; a hit that damages him ends it for good",
			ranger && hit && !FireHoldStart(h, kFull, 1, false, 2000.f, 0.85f, 22.0, 6.f, 700.f) && h.hold == kHoldOver);
		ManNewFight(h, &s1, false, -1e9);
		FireHoldStart(h, kReposition, 2, false, 900.f, 1.f, 30.0, 6.f, 700.f);
		bool repo = h.hold == kHoldOn && close(h.holdLen, 9.f);
		bool nearEnd = FireHoldUpdate(h, 31.0, false, 650.f, 700.f) && h.holdEnd == kHoldEndNear && close(float(h.holdOverAt), 31.f);
		True("F10 33 hold: mode reposition holds too; an enemy he knows within fFireHoldNear ends it", repo && nearEnd);
		ManNewFight(h, &s2, false, -1e9);
		bool machine = !FireHoldStart(h, kNone, 1, false, 2000.f, 0.5f, 40.0, 6.f, 700.f) && h.hold == kHoldNone;
		ManNewFight(h, &s1, false, -1e9);
		bool wasHit = !FireHoldStart(h, kFull, 1, true, 2000.f, 0.5f, 40.0, 6.f, 700.f) && h.hold == kHoldNone;
		ManNewFight(h, &s2, false, -1e9);
		bool close700 = !FireHoldStart(h, kFull, 1, false, 700.f, 0.5f, 40.0, 6.f, 700.f) && h.hold == kHoldNone &&
			!FireHoldStart(h, kFull, 1, false, 2000.f, 0.5f, 41.0, 6.f, 700.f);
		True("F10 33 hold: none for mode none, none for a man already hit in this fight, none with the enemy at fFireHoldNear "
			"at the start (and none later in that fight)", machine && wasHit && close700);
		True("F10 33 hold: the state's hit stamp counts as a hit once it is set", !HitInFight(-FLT_MAX) && HitInFight(0.f) &&
			HitInFight(-5.f));
	}
	{
		// the modes ("The design, changed", items 2 and 3)
		Enemy e = { 1000.f, 500.f, 1000.f, 0.f, kNow };    // ten times his strength
		ManIn m = man(kNone, 1.f, 1.f, 2);
		Result v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 mode none: fights at any odds", v.verdict == 0 && v.why == kWhyModeNone && close(v.R, 0.1f));
		m = man(kReposition, 1.f, 1.f, 4);
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: unhurt he fights at any odds", v.verdict == 0 && v.why == kWhyOdds);
		m.health = 0.4f;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: at `recover` itself he still fights", v.verdict == 0 && v.why == kWhyOdds);
		m.health = 0.3f;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: under `recover` with an enemy who reaches him: he repositions", v.verdict == 1 &&
			v.why == kWhyRepoHealth);
		e.reach = 250.f;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: no known enemy reaches him: he fights", v.verdict == 0 && v.why == kWhyRepoNoReach);
		e.reach = 1000.f;
		m.repoAllowed = false;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: not yet again: he fights", v.verdict == 0 && v.why == kWhyRepoNotNow);
		m.repoAllowed = true;
		m.high = false;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: a man not in high process fights (the direct flee cannot be refused)", v.verdict == 0 &&
			v.why == kWhyLowRepo);
		m.high = true;
		m.repoActive = true;
		m.health = 1.f;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: one that runs goes on", v.verdict == 1 && v.why == kWhyRepoRuns);
		m.repoActive = false;
		m.health = 0.3f;
		e.known = kUnknown;
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 reposition: no enemy known: he fights", v.verdict == 0 && v.why == kWhyNoEnemy);
	}
	{
		// the overrides ("The design", item 10; "The roster, step 2, done", item 6c)
		Enemy e = { 1000.f, 500.f, 1000.f, 0.f, kNow };
		ManIn m = man(kFull, 1.f, 1.f, 2);                 // R 0.1 under 1: he gives way
		Overrides plain = { false, false, false }, rally = { false, true, false }, script = { false, false, true },
			zero = { true, true, true };
		Result v = Decide(m, &e, 1, nullptr, 0, cfg10, plain);
		bool gives = v.verdict == 1 && v.why == kWhyOdds;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, rally);
		bool held = v.verdict == 0 && v.why == kWhyRally && close(v.R, 0.1f);
		v = Decide(m, &e, 1, nullptr, 0, cfg10, script);
		bool scripted = v.verdict == 0 && v.why == kWhyScriptFight;
		True("F10 overrides: a rally that holds and a fight a script started keep a man who would give way", gives && held &&
			scripted);
		v = Decide(m, &e, 1, nullptr, 0, cfg10, zero);
		bool sent = v.verdict == 1 && v.why == kWhyScript0;
		m.mode = kNone;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, zero);
		True("F10 overrides: a confidence of 0 a script set sends him away before both, in every mode", sent && v.verdict == 1 &&
			v.why == kWhyScript0);
		// version 34: a rival's last stand keeps him; the script's 0 still sends him away; the other cases are unchanged
		// with the new field false (the three initializers above leave it false)
		m.mode = kFull;
		Overrides last = { false, false, false, true }, lastZero = { true, false, false, true }, lastRally = { false, true, true, true };
		v = Decide(m, &e, 1, nullptr, 0, cfg10, last);
		bool stands = v.verdict == 0 && v.why == kWhyLastStand && !strcmp(WhyName(kWhyLastStand), "a rival's last stand");
		v = Decide(m, &e, 1, nullptr, 0, cfg10, lastZero);
		bool zeroFirst = v.verdict == 1 && v.why == kWhyScript0;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, lastRally);
		True("F10 overrides (version 34): a rival's last stand keeps him, after the script's 0 and before the rally",
			stands && zeroFirst && v.verdict == 0 && v.why == kWhyLastStand && !plain.lastStand && !rally.lastStand &&
			!script.lastStand && !zero.lastStand && !strcmp(WhyName(16), "?"));
		// version 39: a running rival's escape sends him away after the last stand and before the rally; the script's 0 and
		// the last stand come first; the four initializers above leave it false
		Overrides esc = { false, false, false, false, true }, escRally = { false, true, true, false, true },
			escLast = { false, false, false, true, true }, escZero = { true, false, false, false, true };
		m.mode = kReposition;                              // as bNoGiveWay gives him; the escape needs no odds
		v = Decide(m, &e, 1, nullptr, 0, cfg10, esc);
		bool away = v.verdict == 1 && v.why == kWhyEscape && !strcmp(WhyName(kWhyEscape), "a rival's escape");
		v = Decide(m, &e, 1, nullptr, 0, cfg10, escRally);
		bool overRally = v.verdict == 1 && v.why == kWhyEscape;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, escLast);
		bool lastFirst = v.verdict == 0 && v.why == kWhyLastStand;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, escZero);
		True("F10 overrides (version 39): a running escape sends him away over a rally and a script fight; the last stand and "
			"the script's 0 come first", away && overRally && lastFirst && v.verdict == 1 && v.why == kWhyScript0 &&
			!plain.escape && !last.escape && !strcmp(WhyName(kWhyEscapeOff), "a rival's escape: no place"));
		// version 41, fourth build: a cornered man fights, after the script's 0 and the last stand, before the escape; the
		// initializers above leave it false
		Overrides cor = { false, false, false, false, true, true }, corZero = { true, false, false, false, true, true },
			corLast = { false, false, false, true, true, true };
		m.mode = kFull;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, cor);
		bool corFights = v.verdict == 0 && v.why == kWhyCornered;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, corZero);
		bool corZeroFirst = v.verdict == 1 && v.why == kWhyScript0;
		v = Decide(m, &e, 1, nullptr, 0, cfg10, corLast);
		True("F10 overrides (version 41, fourth build): a cornered man fights over the escape; the script's 0 and the last "
			"stand come first", corFights && corZeroFirst && v.verdict == 0 && v.why == kWhyLastStand && !esc.cornered &&
			!last.cornered && !plain.cornered && !strcmp(WhyName(kWhyCornered), "a rival's escape: cornered"));
	}
	{
		// version 39 (docs/feature-plan.md, F11, "Decided", item 2): bNoGiveWay
		True("F10 39 mode: without bNoGiveWay every mode is version 38's",
			ModeFor(kFull, 4, false, false) == kReposition && ModeFor(kFull, 3, false, false) == kFull &&
			ModeFor(kFull, 1, false, true) == kFull && ModeFor(kFull, 0, false, false) == kFull &&
			ModeFor(kNone, 2, false, false) == kNone && ModeFor(kReposition, 2, false, false) == kReposition);
		True("F10 39 mode: with bNoGiveWay a full-mode kind of confidence 1 to 3 gets reposition; confidence 0 keeps full; a kind "
			"of sGiveWayKinds keeps full below 4; none and reposition stay",
			ModeFor(kFull, 1, true, false) == kReposition && ModeFor(kFull, 2, true, false) == kReposition &&
			ModeFor(kFull, 3, true, false) == kReposition && ModeFor(kFull, 4, true, false) == kReposition &&
			ModeFor(kFull, 0, true, false) == kFull && ModeFor(kFull, 3, true, true) == kFull &&
			ModeFor(kFull, 4, true, true) == kReposition && ModeFor(kNone, 3, true, false) == kNone &&
			ModeFor(kReposition, 0, true, false) == kReposition);
		Enemy e = { 1000.f, 500.f, 1000.f, 0.f, kNow };    // ten times his strength: R 0.1, his threshold 0.7
		ManIn m = man(kFull, 1.f, 1.f, 3);
		Result v38 = Judge(m, &e, 1, nullptr, 0, cfg10);
		m.mode = ModeFor(kFull, 3, true, false);
		Result v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 39: a full-mode man of confidence 3 at R 0.1 under his threshold 0.7: gives way in version 38, fights with "
			"bNoGiveWay", v38.verdict == 1 && v38.why == kWhyOdds && v.verdict == 0 && v.why == kWhyOdds && close(v.R, 0.1f));
		m.health = 0.3f;                                   // under his kind's recover 0.4
		v = Judge(m, &e, 1, nullptr, 0, cfg10);
		True("F10 39: the same man hurt under `recover` repositions", v.verdict == 1 && v.why == kWhyRepoHealth);
		ManIn zero = man(ModeFor(kFull, 0, true, false), 1.f, 1.f, 0), listed = man(ModeFor(kFull, 3, true, true), 1.f, 1.f, 3);
		Result z = Judge(zero, &e, 1, nullptr, 0, cfg10), l = Judge(listed, &e, 1, nullptr, 0, cfg10);
		True("F10 39: a man of confidence 0 and a man of a listed kind give way on the odds as before", z.verdict == 1 &&
			z.why == kWhyOdds && l.verdict == 1 && l.why == kWhyOdds);
	}
	{
		// version 40 (F11, "The weak man's escape, decided"; "Version 40, to build", step 1): the weak man's escape
		EscapeCfg ec;
		True("F10 40 escape: the defaults (version 41: fEscapeChance 1, fEscapeGap 300): fEscapeTime 60, iEscapeGroup 3, "
			"fEscapeLosses 0.33, fEscapeAway 3500, fEscapeRun 3000, fEscapeTry 6", ec.chance == 1.f && ec.gap == 300.f &&
			ec.time == 60.f &&
			ec.group == 3 && close(ec.losses, 0.33f) && ec.away == 3500.f && ec.run == 3000.f && ec.tryTime == 6.f);
		ec.chance = 0.5f;   // version 41: the cases below were written for version 40's defaults and keep them
		ec.gap = 600.f;

		// the group's peak, losses and the two-left rule (item 4)
		auto ready = [&](int peak, int now, bool returned) {
			Group g;
			memset(&g, 0, sizeof(g));
			g.ptr = &g; g.peak = peak; g.now = now; g.returned = returned;
			return GroupReady(g, ec);
		};
		True("F10 40 group: a peak of 2 is never ready", !ready(2, 2, false) && !ready(2, 1, false) && !ready(2, 0, false));
		True("F10 40 group: of 3, one lost is ready (2 left); two lost is not (one man left)", !ready(3, 3, false) &&
			ready(3, 2, false) && !ready(3, 1, false));
		True("F10 40 group: of 4, one lost is not ready; two lost is (2 left); three lost is not", !ready(4, 3, false) &&
			ready(4, 2, false) && !ready(4, 1, false));
		True("F10 40 group: of 5, two lost (3 left) and three lost (2 left) are ready; one lost is not", !ready(5, 4, false) &&
			ready(5, 3, false) && ready(5, 2, false) && !ready(5, 1, false));
		True("F10 40 group: of 7, three lost is ready; two lost is not", !ready(7, 5, false) && ready(7, 4, false));
		True("F10 40 group: of 10, four lost is ready; three lost is not", !ready(10, 7, false) && ready(10, 6, false));
		True("F10 40 group: a returned rival's party: a peak of 2 with one lost is ready, he may be the last man; nobody lost is "
			"not", ready(2, 1, true) && !ready(2, 2, true) && ready(3, 1, true) && !ready(1, 1, true));
		EscapeCfg two = ec;
		two.group = 2;
		Group g2;
		memset(&g2, 0, sizeof(g2));
		g2.peak = 2; g2.now = 1;
		True("F10 40 group: iEscapeGroup 2 still keeps the last man (2 of 2 lost one: one left)", !GroupReady(g2, two));

		// the records: a peak kept, made new after 30 s, the oldest taken when full
		Group list[3];
		memset(list, 0, sizeof(list));
		int a = 0, b = 0, c = 0, d = 0;
		bool made = false;
		Group* ga = GroupNote(list, 3, &a, 4, false, 10.0, 111u, made);
		bool first = made && ga->peak == 4 && ga->now == 4 && ga->seed == 111u && !ga->decided;
		ga->decided = true;
		GroupNote(list, 3, &a, 2, false, 20.0, 222u, made);
		bool kept = !made && ga->peak == 4 && ga->now == 2 && ga->seed == 111u && ga->decided && GroupReady(*ga, ec);
		GroupNote(list, 3, &a, 3, false, 50.0, 333u, made);
		bool fresh = !made && ga->peak == 4;            // 30 s after 20: not yet
		GroupNote(list, 3, &a, 3, false, 80.01, 444u, made);
		bool renewed = made && ga->peak == 3 && ga->now == 3 && ga->seed == 444u && !ga->decided;
		GroupNote(list, 3, &b, 5, false, 81.0, 1u, made);
		GroupNote(list, 3, &c, 5, false, 82.0, 2u, made);
		Group* gd = GroupNote(list, 3, &d, 6, false, 83.0, 3u, made);
		True("F10 40 group records: the first note makes the record with its seed; the peak stays as men die and the decision "
			"stays; at 30 s it is the same fight, after 30 s a new one (new peak, new seed, decision open); a fourth group takes "
			"the record seen longest ago", first && kept && fresh && renewed && made && gd == ga && gd->ptr == &d &&
			GroupFind(list, 3, &a) == nullptr && GroupFind(list, 3, &b) != nullptr && gd->peak == 6);
		True("F10 40 group: the draw is fixed for a group and a fight, differs between two fights, in (0, 1)",
			GroupDraw(7u, 111u) == GroupDraw(7u, 111u) && GroupDraw(7u, 111u) != GroupDraw(7u, 444u) &&
			GroupDraw(7u, 111u) > 0.0 && GroupDraw(7u, 111u) < 1.0);

		// the weakest man (item 3)
		Near("F10 40 strength at full health: 50 at health 0.25 is 200", FullStrength(50.f, 0.25f), 200.0, 1e-4);
		Near("F10 40 strength at full health: the health share counts at least 0.05", FullStrength(50.f, 0.01f), 1000.0, 1e-3);
		True("F10 40 strength at full health: a value not above 0 (a new state's -1, 0) is -1, not ranked",
			FullStrength(-1.f, 1.f) == -1.f && FullStrength(0.f, 1.f) == -1.f);
		Ranked men[] = { { 300.f, 0x30, true, false }, { 120.f, 0x22, true, false }, { 120.f, 0x21, true, false },
			{ 50.f, 0x40, false, false }, { -1.f, 0x10, true, false } };
		True("F10 40 weakest: the lowest value; a tie goes to the lower ID; a dog (not a man) and a man without a value are not "
			"ranked", Weakest(men, 5) == 2);
		Ranked withOwn[] = { { 300.f, 0x30, true, false }, { 9000.f, 0x50, true, true }, { 120.f, 0x21, true, false } };
		True("F10 40 weakest: a returned rival under iRankMax is the weakest of his party whatever his value",
			Weakest(withOwn, 3) == 1);
		Ranked none[] = { { -1.f, 0x30, true, false }, { 80.f, 0x40, false, false } };
		True("F10 40 weakest: nobody ranked: -1", Weakest(none, 2) == -1 && Weakest(men, 0) == -1);

		// the decision: one case per no, each with whether the decision is spent
		EscapeIn all;
		memset(&all, 0, sizeof(all));
		all.groupReady = true; all.ranked = true; all.weakest = true; all.rival = true; all.mode38 = kFull; all.conf = 3;
		all.high = true; all.target = true; all.slot = true; all.sinceLast = 1e9; all.draw = 0.2;
		bool starts = EscapeStart(all, ec) == kEscYes && EscapeSpends(kEscYes);
		struct Off { int no; bool spends; EscapeIn in; };
		auto with = [&](void (*f)(EscapeIn&)) { EscapeIn x = all; f(x); return x; };
		Off offs[] = {
			{ kEscNoGroup, false, with([](EscapeIn& x) { x.groupReady = false; x.conf = 4; }) },
			{ kEscNoValue, false, with([](EscapeIn& x) { x.ranked = false; x.weakest = false; }) },
			{ kEscNoWeakest, false, with([](EscapeIn& x) { x.weakest = false; x.conf = 4; }) },
			{ kEscNoRival, true, with([](EscapeIn& x) { x.rival = false; }) },
			{ kEscNoMode, true, with([](EscapeIn& x) { x.mode38 = kReposition; }) },
			{ kEscNoMode, true, with([](EscapeIn& x) { x.mode38 = kNone; }) },
			{ kEscNoConf, true, with([](EscapeIn& x) { x.conf = 4; }) },
			{ kEscNoConf, true, with([](EscapeIn& x) { x.conf = 0; }) },
			{ kEscNoScript, true, with([](EscapeIn& x) { x.scriptFight = true; }) },
			{ kEscNoLastStand, true, with([](EscapeIn& x) { x.lastStand = true; }) },
			{ kEscNoHad, true, with([](EscapeIn& x) { x.had = true; }) },
			{ kEscNoHigh, false, with([](EscapeIn& x) { x.high = false; }) },
			{ kEscNoTarget, false, with([](EscapeIn& x) { x.target = false; }) },
			{ kEscNoSlot, true, with([](EscapeIn& x) { x.slot = false; }) },
			{ kEscNoRuns, true, with([](EscapeIn& x) { x.runs = true; }) },
			{ kEscNoGap, true, with([](EscapeIn& x) { x.sinceLast = 599.9; }) },
			{ kEscNoDraw, true, with([](EscapeIn& x) { x.draw = 0.5; }) } };
		int right = 0;
		for (const Off& o : offs) {
			int got = EscapeStart(o.in, ec);
			if (got == o.no && EscapeSpends(got) == o.spends) right++;
			else printf("     escape case %s: got %s\n", EscapeNoName(o.no), EscapeNoName(got));
		}
		True("F10 40 escape: it starts only with every condition; each one switched off stops it with its own reason, and "
			"his own no and the counted ones spend the group's decision while not ready leaves it open (17 cases: the group "
			"is asked first, then whether he is the weakest; confidence 4 or 0, a second time, the gap of 600 s)", starts &&
			right == int(_countof(offs)));
		EscapeCfg offCfg = ec;
		offCfg.chance = 0.f;
		EscapeIn gapDone = all;
		gapDone.sinceLast = 600.0;
		True("F10 40 escape: fEscapeChance 0 turns it off and spends the decision; the gap is over at 600 s",
			EscapeStart(all, offCfg) == kEscNoOff && EscapeSpends(kEscNoOff) && EscapeStart(gapDone, ec) == kEscYes);
		EscapeIn forced = all;
		forced.forced = true; forced.groupReady = false; forced.ranked = false; forced.weakest = false;
		forced.sinceLast = 1.0; forced.draw = 0.99;
		EscapeIn forcedNoSlot = forced, forced4 = forced, forcedRuns = forced;
		forcedNoSlot.slot = false;
		forced4.conf = 4;
		forcedRuns.runs = true;
		True("F10 40 escape, iDebugMake 3: forced, his group, the gap, the draw and fEscapeChance 0 are not asked; a slot, no "
			"running escape and item 3's list are", EscapeStart(forced, ec) == kEscYes && EscapeStart(forced, offCfg) == kEscYes &&
			EscapeStart(forcedNoSlot, ec) == kEscNoSlot && EscapeStart(forced4, ec) == kEscNoConf &&
			EscapeStart(forcedRuns, ec) == kEscNoRuns);
		True("F10 40 escape: he may leave (item 3's list) for iDebugMake 3", EscapeMayLeave(all) && !EscapeMayLeave(forced4) &&
			!EscapeMayLeave(with([](EscapeIn& x) { x.target = false; })) && !EscapeMayLeave(with([](EscapeIn& x) { x.had = true; })));
		True("F10 40 escape: the log counts the decisions without a start: may not leave, no slot, another running, the gap, the "
			"draw (fEscapeChance 0 with it); nothing else", EscapeCountIndex(kEscNoRival) == 0 && EscapeCountIndex(kEscNoHad) == 0 &&
			EscapeCountIndex(kEscNoSlot) == 1 && EscapeCountIndex(kEscNoRuns) == 2 && EscapeCountIndex(kEscNoGap) == 3 &&
			EscapeCountIndex(kEscNoDraw) == 4 && EscapeCountIndex(kEscNoOff) == 4 && EscapeCountIndex(kEscYes) == -1 &&
			EscapeCountIndex(kEscNoHigh) == -1 && EscapeCountIndex(kEscNoWeakest) == -1 && kEscCounted == 5);
		True("F10 40 escape: it ends after fEscapeTime", !EscapeTimeOver(100.0, 159.9, 60.f) && EscapeTimeOver(100.0, 160.0, 60.f));

		// the away point (item 5c)
		const float player[3] = { 0.f, 0.f, 0.f }, him[3] = { 1000.f, 0.f, 50.f };
		float p0[3], p1[3], p2[3], pz[3];
		AwayPoint(player, him, 3000.f, 0, 0.f, p0);
		AwayPoint(player, him, 3000.f, 1, 0.f, p1);
		AwayPoint(player, him, 3000.f, 2, 0.f, p2);
		const float onPlayer[3] = { 0.f, 0.5f, 20.f };
		AwayPoint(player, onPlayer, 3000.f, 0, 1.5707963f, pz);   // the player looks east
		auto unit = [](float x, float y) { return fabs(x - y) < 0.01f; };   // units: a float near 3000 has 0.0002 steps
		True("F10 40 away point: turn 0 lies 3000 units beyond him on the line from the player, at his height",
			unit(p0[0], 4000.f) && unit(p0[1], 0.f) && p0[2] == 50.f);
		True("F10 40 away point: turn 1 is turned +40 degrees (counter-clockwise), turn 2 -40, both 3000 from him",
			unit(p1[0], 1000.f + 3000.f * 0.76604444f) && unit(p1[1], 3000.f * 0.64278761f) &&
			unit(p2[0], p1[0]) && unit(p2[1], -p1[1]) && p1[2] == 50.f);
		True("F10 40 away point: a man on the player's spot runs along the player's look", fabs(pz[0] - 3000.f) < 0.1f &&
			fabs(pz[1] - 0.5f) < 0.1f && pz[2] == 20.f);

		// the turn's rule and the call-off
		Man tm;
		ManReset(tm, 0xE2);
		int s0 = 0;
		ManNewFight(tm, &s0, false, -1e9);
		EscapeStarted(tm, 100.0);
		bool started = tm.escHad && tm.escStart == 100.0 && tm.escTurn == 0 && !tm.escFleeSeen && tm.escEnd == kEscEndNone;
		int r1 = EscapeTurn(tm, 101.0, false, 6.f);            // 1 s: nothing yet
		int r2 = EscapeTurn(tm, 102.0, false, 6.f);            // 2 s: turn 1
		int r3 = EscapeTurn(tm, 103.5, false, 6.f);            // 1.5 s after the turn: nothing
		int r4 = EscapeTurn(tm, 104.0, false, 6.f);            // 2 s after it: turn 2
		int r5 = EscapeTurn(tm, 105.9, false, 6.f);            // no turn 3
		int r6 = EscapeTurn(tm, 106.0, false, 6.f);            // fEscapeTry: called off
		True("F10 40 turn's rule: turns at 2 s and 4 s, no third turn, called off at fEscapeTry 6 s without a Flee goal",
			started && r1 == kEscTurnKeep && r2 == kEscTurnNext && r3 == kEscTurnKeep && r4 == kEscTurnNext && tm.escTurn == 2 &&
			r5 == kEscTurnKeep && r6 == kEscTurnOff);
		Man fm;
		ManReset(fm, 0xE3);
		ManNewFight(fm, &s0, false, -1e9);
		EscapeStarted(fm, 100.0);
		int f1 = EscapeTurn(fm, 102.5, false, 6.f);
		int f2 = EscapeTurn(fm, 103.0, true, 6.f);
		int f3 = EscapeTurn(fm, 110.0, false, 6.f);
		True("F10 40 turn's rule: a Flee goal seen once ends the rule (no call-off later, the turn stays)", f1 == kEscTurnNext &&
			f2 == kEscTurnFlee && fm.escFleeSeen && f3 == kEscTurnKeep && fm.escTurn == 1);

		// version 41, third build (F11, "After the second stopped run, decided", item 2; "Version 41, the third build", step 1):
		// the place of the man who stays out. Base: he stays out, the engine answered with no door, outdoors, the player in his
		// space, his home refused (2000 from the player), 7000 units out, try 0, iEscapeStay 1; fEscapeAway 3500, fAwayFar 6000.
		True("F10 41c: iEscapeStay is 1 by default", EscapeCfg().stay == 1);
		EscPlaceIn pb;
		memset(&pb, 0, sizeof(pb));
		pb.staysOut = true; pb.answer = true; pb.playerHere = true; pb.homeToPlayer = 2000.f; pb.toPlayer = 7000.f; pb.stay = 1;
		auto at = [&](void (*f)(EscPlaceIn&)) { EscPlaceIn x = pb; f(x); return EscapePlace(x, 3500.f, 6000.f); };
		auto is = [](EscPlaceOut o, int place, int turn, int why) { return o.place == place && o.turn == turn && o.why == why; };
		True("F10 41c place: a door the engine found comes first, outdoors and indoors, for both men",
			is(at([](EscPlaceIn& x) { x.door = true; }), kEscPlaceDoor, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.door = true; x.interior = true; }), kEscPlaceDoor, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.door = true; x.staysOut = false; }), kEscPlaceDoor, 0, kEscWhyNone));
		True("F10 41c place: his home when it passes the home check and lies at least fEscapeAway from the player; not when "
			"nearer", is(at([](EscPlaceIn& x) { x.homeOk = true; x.homeToPlayer = 4000.f; }), kEscPlaceHome, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.homeOk = true; x.homeToPlayer = 3500.f; }), kEscPlaceHome, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.homeOk = true; x.homeToPlayer = 3400.f; }), kEscPlaceStands, 0, kEscWhyFar));
		True("F10 41c place: at least fAwayFar out, his home refused: where he stands, at every try (6000 stands, 5999 does not)",
			is(at([](EscPlaceIn&) {}), kEscPlaceStands, 0, kEscWhyFar) &&
			is(at([](EscPlaceIn& x) { x.tryNo = 2; }), kEscPlaceStands, 0, kEscWhyFar) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 6000.f; }), kEscPlaceStands, 0, kEscWhyFar) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 5999.f; }), kEscPlaceAway, 0, kEscWhyNone));
		True("F10 41c place: 2000 units out: the away point at his try (straight, +40, -40), then where he stands",
			is(at([](EscPlaceIn& x) { x.toPlayer = 2000.f; }), kEscPlaceAway, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 2000.f; x.tryNo = 1; }), kEscPlaceAway, 1, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 2000.f; x.tryNo = 2; }), kEscPlaceAway, 2, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 2000.f; x.tryNo = 3; }), kEscPlaceStands, 0, kEscWhyTries) &&
			is(at([](EscPlaceIn& x) { x.toPlayer = 2000.f; x.tryNo = 2; x.turn = 0; }), kEscPlaceAway, 2, kEscWhyNone));
		True("F10 41c place: indoors without a door, or the player not in his space: where he stands",
			is(at([](EscPlaceIn& x) { x.interior = true; }), kEscPlaceStands, 0, kEscWhyIndoors) &&
			is(at([](EscPlaceIn& x) { x.interior = true; x.homeOk = true; x.homeToPlayer = 4000.f; }), kEscPlaceStands, 0,
				kEscWhyIndoors) &&
			is(at([](EscPlaceIn& x) { x.playerHere = false; x.toPlayer = -1.f; x.homeToPlayer = -1.f; }), kEscPlaceStands, 0,
				kEscWhyNoPlayer));
		True("F10 41c place: the engine's function without an answer: refused, as built", is(at([](EscPlaceIn& x) {
			x.answer = false; }), kEscPlaceRefused, 0, kEscWhyNoAnswer) && is(at([](EscPlaceIn& x) { x.answer = false;
			x.staysOut = false; }), kEscPlaceRefused, 0, kEscWhyNoAnswer));
		// the man whose escape runs: version 40's answers in the same inputs (his turn, not the try)
		True("F10 41c place, the man whose escape runs: far out the away point at his turn; indoors and without the player "
			"refused; his home and the door as before; the try is not read",
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.turn = 2; x.tryNo = 3; }), kEscPlaceAway, 2, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.toPlayer = 2000.f; x.turn = 1; }), kEscPlaceAway, 1, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.interior = true; }), kEscPlaceRefused, 0, kEscWhyIndoors) &&
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.playerHere = false; }), kEscPlaceRefused, 0, kEscWhyNoPlayer) &&
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.homeOk = true; x.homeToPlayer = 4000.f; }), kEscPlaceHome, 0,
				kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.staysOut = false; x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f; }),
				kEscPlaceAway, 0, kEscWhyNone));
		True("F10 41c place, iEscapeStay 0: the man who stays out gets the running man's answers (the second build)",
			is(at([](EscPlaceIn& x) { x.stay = 0; }), kEscPlaceAway, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.stay = 0; x.tryNo = 3; x.toPlayer = 2000.f; }), kEscPlaceAway, 0, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.stay = 0; x.interior = true; }), kEscPlaceRefused, 0, kEscWhyIndoors) &&
			is(at([](EscPlaceIn& x) { x.stay = 0; x.playerHere = false; }), kEscPlaceRefused, 0, kEscWhyNoPlayer));
		const EscPlaceOut s2far = at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f; });
		const EscPlaceOut s2tries = at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f;
			x.toPlayer = 2000.f; x.tryNo = 3; });
		True("F10 41c place, iEscapeStay 2: far, his home refused only as \"not farther\" and 7000 from the player: his home in "
			"the place of where he stands; after three tries the same", s2far.place == kEscPlaceHome &&
			s2far.why == kEscWhyStay2 && s2far.stood == kEscWhyFar && s2tries.place == kEscPlaceHome &&
			s2tries.why == kEscWhyStay2 && s2tries.stood == kEscWhyTries);
		True("F10 41c place, iEscapeStay 2: where he stands when his home has another refusal, lies under fEscapeAway from the "
			"player, or he is indoors or without the player; the away point while he has tries",
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeToPlayer = 7000.f; }), kEscPlaceStands, 0, kEscWhyFar) &&
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 3000.f; }), kEscPlaceStands, 0,
				kEscWhyFar) &&
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f; x.interior = true; }),
				kEscPlaceStands, 0, kEscWhyIndoors) &&
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f; x.playerHere = false; }),
				kEscPlaceStands, 0, kEscWhyNoPlayer) &&
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f; x.toPlayer = 2000.f;
				x.tryNo = 1; }), kEscPlaceAway, 1, kEscWhyNone) &&
			is(at([](EscPlaceIn& x) { x.stay = 2; x.homeOk = true; x.homeToPlayer = 3000.f; }), kEscPlaceStands, 0, kEscWhyFar));
		// the try
		True("F10 41c try: the next only after an away point without a Flee goal; kept with a Flee goal; stays at 3",
			EscapeTryNext(0, false, false) == 0 && EscapeTryNext(0, true, false) == 1 && EscapeTryNext(1, true, true) == 1 &&
			EscapeTryNext(1, true, false) == 2 && EscapeTryNext(2, true, false) == 3 && EscapeTryNext(3, true, false) == 3 &&
			EscapeTryNext(3, false, false) == 3 && kEscTries == 3);
		Man ym;
		ManReset(ym, 0xE4);
		int sy = 0;
		ManNewFight(ym, &s0, false, -1e9);
		ym.escTry = 3;
		ym.escAwayLast = true;
		ManNewFight(ym, &s0, false, -1e9);
		const bool sameKept = ym.escTry == 3 && ym.escAwayLast;
		ManNewFight(ym, &sy, false, -1e9);
		True("F10 41c try: a new fight starts at the straight point again; the same fight keeps it", sameKept &&
			ym.escTry == 0 && !ym.escAwayLast);

		// version 41, fourth build (F11, "After the stopped sitting, decided", item 2; "Version 41, the fourth build", step 1):
		// the cornered man. The same base with fCornerNear 1000.
		True("F10 41d: fCornerNear is 1000 by default", EscapeCfg().cornerNear == 1000.f);
		auto atc = [&](void (*f)(EscPlaceIn&)) { EscPlaceIn x = pb; x.cornerNear = 1000.f; f(x); return EscapePlace(x, 3500.f,
			6000.f); };
		auto atOff = [&](void (*f)(EscPlaceIn&)) { EscPlaceIn x = pb; f(x); return EscapePlace(x, 3500.f, 6000.f); };
		auto sameOut = [](EscPlaceOut a, EscPlaceOut b) { return a.place == b.place && a.turn == b.turn && a.why == b.why &&
			a.stood == b.stood; };
		const EscPlaceOut c999 = atc([](EscPlaceIn& x) { x.toPlayer = 999.f; x.tryNo = 3; });
		const EscPlaceOut cIn = atc([](EscPlaceIn& x) { x.interior = true; x.toPlayer = 300.f; });
		True("F10 41d place: tries spent, 2000 out: where he stands; 1000: where he stands; 999: cornered (refused, the reason "
			"he would have stood kept); indoors without a door at 300 with the player in his space: cornered",
			is(atc([](EscPlaceIn& x) { x.toPlayer = 2000.f; x.tryNo = 3; }), kEscPlaceStands, 0, kEscWhyTries) &&
			is(atc([](EscPlaceIn& x) { x.toPlayer = 1000.f; x.tryNo = 3; }), kEscPlaceStands, 0, kEscWhyTries) &&
			is(c999, kEscPlaceRefused, 0, kEscWhyCornered) && c999.stood == kEscWhyTries &&
			is(cIn, kEscPlaceRefused, 0, kEscWhyCornered) && cIn.stood == kEscWhyIndoors);
		True("F10 41d place: not cornered at fAwayFar and beyond, with the player in another space (outdoors or indoors), with a "
			"try still open, at a door or at a home that may be his place",
			is(atc([](EscPlaceIn&) {}), kEscPlaceStands, 0, kEscWhyFar) &&
			is(atc([](EscPlaceIn& x) { x.playerHere = false; x.toPlayer = -1.f; }), kEscPlaceStands, 0, kEscWhyNoPlayer) &&
			is(atc([](EscPlaceIn& x) { x.playerHere = false; x.toPlayer = 300.f; }), kEscPlaceStands, 0, kEscWhyNoPlayer) &&
			is(atc([](EscPlaceIn& x) { x.interior = true; x.playerHere = false; x.toPlayer = -1.f; }), kEscPlaceStands, 0,
				kEscWhyIndoors) &&
			is(atc([](EscPlaceIn& x) { x.toPlayer = 300.f; x.tryNo = 2; }), kEscPlaceAway, 2, kEscWhyNone) &&
			is(atc([](EscPlaceIn& x) { x.toPlayer = 300.f; x.tryNo = 3; x.door = true; }), kEscPlaceDoor, 0, kEscWhyNone) &&
			is(atc([](EscPlaceIn& x) { x.toPlayer = 300.f; x.tryNo = 3; x.homeOk = true; x.homeToPlayer = 4000.f; }),
				kEscPlaceHome, 0, kEscWhyNone) &&
			is(atc([](EscPlaceIn& x) { x.toPlayer = 300.f; x.answer = false; }), kEscPlaceRefused, 0, kEscWhyNoAnswer));
		const EscPlaceOut c2home = atc([](EscPlaceIn& x) { x.stay = 2; x.homeNotFarther = true; x.homeToPlayer = 7000.f;
			x.toPlayer = 300.f; x.tryNo = 3; });
		const EscPlaceOut c2none = atc([](EscPlaceIn& x) { x.stay = 2; x.homeToPlayer = 7000.f; x.toPlayer = 300.f; x.tryNo = 3; });
		True("F10 41d place, iEscapeStay 2: his home when it may stand in for where he stands; without one, cornered",
			c2home.place == kEscPlaceHome && c2home.why == kEscWhyStay2 && c2home.stood == kEscWhyTries &&
			is(c2none, kEscPlaceRefused, 0, kEscWhyCornered) && c2none.stood == kEscWhyTries);
		// fCornerNear 0, iEscapeStay 0 and the man whose escape runs: the answers as built, row by row
		void (*const rows[])(EscPlaceIn&) = {
			[](EscPlaceIn& x) { x.toPlayer = 999.f; x.tryNo = 3; },
			[](EscPlaceIn& x) { x.interior = true; x.toPlayer = 300.f; },
			[](EscPlaceIn& x) { x.toPlayer = 300.f; x.tryNo = 1; },
			[](EscPlaceIn& x) { x.stay = 2; x.homeToPlayer = 7000.f; x.toPlayer = 300.f; x.tryNo = 3; },
			[](EscPlaceIn& x) { x.playerHere = false; x.toPlayer = -1.f; },
			[](EscPlaceIn&) {} };
		bool stay0Same = true, runsSame = true, offStands = true;
		for (auto f : rows) {
			EscPlaceIn x = pb; f(x);
			EscPlaceIn x0 = x; x0.cornerNear = 0.f;
			EscPlaceIn x1 = x; x1.cornerNear = 1000.f;
			const EscPlaceOut o0 = EscapePlace(x0, 3500.f, 6000.f);
			if (o0.why == kEscWhyCornered || o0.stood != kEscWhyNone) offStands = false;
			EscPlaceIn st0 = x0, st1 = x1; st0.stay = st1.stay = 0;
			stay0Same = stay0Same && sameOut(EscapePlace(st0, 3500.f, 6000.f), EscapePlace(st1, 3500.f, 6000.f));
			EscPlaceIn ru0 = x0, ru1 = x1; ru0.staysOut = ru1.staysOut = false;
			runsSame = runsSame && sameOut(EscapePlace(ru0, 3500.f, 6000.f), EscapePlace(ru1, 3500.f, 6000.f));
		}
		True("F10 41d place: fCornerNear 0 gives the third build's answer in each row; iEscapeStay 0 and the man whose escape "
			"runs are not changed by fCornerNear", offStands && stay0Same && runsSame &&
			is(atOff([](EscPlaceIn& x) { x.toPlayer = 999.f; x.tryNo = 3; }), kEscPlaceStands, 0, kEscWhyTries) &&
			is(atOff([](EscPlaceIn& x) { x.interior = true; x.toPlayer = 300.f; }), kEscPlaceStands, 0, kEscWhyIndoors) &&
			is(atOff([](EscPlaceIn& x) { x.stay = 2; x.homeToPlayer = 7000.f; x.toPlayer = 300.f; x.tryNo = 3; }),
				kEscPlaceStands, 0, kEscWhyTries));
		// his record
		Man cm;
		ManReset(cm, 0xE5);
		int sc = 0, sd = 0;
		ManNewFight(cm, &sc, false, -1e9);
		cm.verdict = 1; cm.why = kWhyEscape; cm.gaveWay = true; cm.escKept = true;
		const bool keptBefore = StaysOut(cm);
		EscapeCornered(cm);
		const bool setNow = cm.escCornered && cm.verdict == 0 && cm.why == kWhyCornered && !cm.gaveWay && !StaysOut(cm) &&
			cm.escKept;
		ManNewFight(cm, &sc, false, -1e9);
		const bool corSameFight = cm.escCornered;
		ManNewFight(cm, &sd, false, -1e9);
		cm.escStaysOut = true;
		True("F10 41d record: cornered sets the verdict 0 with its reason and gaveWay false; he no longer stays out; the same "
			"fight keeps it, a new fight clears it", keptBefore && setNow && corSameFight && !cm.escCornered && StaysOut(cm));

		// the away test of item 5: F7's three ways, then the fourth for the escaping man
		rival::AwayIn ai = { true, false, true, false, true, 4000.f };   // in memory, alive, his space, not quiet, out of view
		bool f7stays = rival::AwayCheck(ai, 1500.f, 6000.f) == rival::kStay;
		True("F10 40 away test: the fourth way: out of view beyond fEscapeAway, the fight not quiet (F7's three ways keep him)",
			f7stays && EscapeGotAway(ai.sameSpace, ai.dist, ai.outOfView, 3500.f) &&
			!EscapeGotAway(true, 3400.f, true, 3500.f) && !EscapeGotAway(true, 5000.f, false, 3500.f) &&
			!EscapeGotAway(false, 5000.f, true, 3500.f) && !strcmp(rival::AwayName(rival::kAwayEscape),
				"out of view, beyond fEscapeAway (a rival's escape)"));
		rival::AwayIn far = ai, quiet = ai, gone = ai;
		far.dist = 6500.f; far.outOfView = false;
		quiet.quiet = true; quiet.dist = 2000.f;
		gone.inMemory = false;
		True("F10 40 away test: F7's three ways stand for every candidate", rival::AwayCheck(far, 1500.f, 6000.f) ==
			rival::kAwayFar && rival::AwayCheck(quiet, 1500.f, 6000.f) == rival::kAwayQuiet &&
			rival::AwayCheck(gone, 1500.f, 6000.f) == rival::kAwayGone);

		// his record
		Man em;
		ManReset(em, 0xE1);
		int s1 = 0, s2 = 0;
		ManNewFight(em, &s1, false, -1e9);
		EscapeStarted(em, 50.0);
		em.escTurn = 2; em.escFleeSeen = true; em.escStaysOut = true; em.escMay = true; em.escPlaceLineAt = 60.0;
		em.verdict = 1; em.gaveWay = true;
		EscapeCalledOff(em);
		bool off = em.verdict == 0 && em.why == kWhyEscapeOff && em.gaveWay && em.escEnd == kEscEndOff && em.escHad;
		ManNewFight(em, &s1, false, -1e9);
		bool same = em.escHad && em.escStaysOut && em.escTurn == 2;
		ManNewFight(em, &s2, false, -1e9);
		True("F10 40 escape, his record: called off he fights now and his gaveWay stays (the next verdict ends the candidate); "
			"the same fight keeps the flags, a new fight clears the turn, the Flee goal seen, stays out and may leave",
			off && same && !em.escHad && em.escEnd == kEscEndNone && em.escStart < -1e8 && em.escTurn == 0 && !em.escFleeSeen &&
			!em.escStaysOut && !em.escMay && em.escPlaceLineAt < -1e8 && !strcmp(EscapeEndName(kEscEndAway), "he got away"));

		// version 41 (F11, "Version 41, to build", step 2): the original that keeps away
		Man km;
		ManReset(km, 0xE2);
		ManNewFight(km, &s1, false, -1e9);
		const bool noFlag = !StaysOut(km) && !km.escKept && !km.escKeptLogged;
		km.escKept = km.escKeptLogged = true;
		const bool keptNow = StaysOut(km);
		ManNewFight(km, &s1, false, -1e9);
		const bool sameFight = km.escKept && km.escKeptLogged;
		ManNewFight(km, &s2, false, -1e9);
		const bool cleared = !km.escKept && !km.escKeptLogged && !StaysOut(km);
		km.escStaysOut = true;
		True("F10 41 escape, his record: he stays out when he got away in this fight (version 40) or keeps away (version 41); "
			"the same fight keeps both flags, a new fight clears them", noFlag && keptNow && sameFight && cleared && StaysOut(km));

		// version 41, second build (F11, "After the stopped first run, decided", item 2): the four rows of the rule
		True("F10 41 keeps away: his target the player's side, whatever his group's targets", KeepsAway(kStayTargetPlayerSide, true)
			&& KeepsAway(kStayTargetPlayerSide, false));
		True("F10 41 keeps away: his target another actor: judged as his gang, whatever his group's targets",
			!KeepsAway(kStayTargetOther, true) && !KeepsAway(kStayTargetOther, false));
		True("F10 41 keeps away: no target, the player's side among his group's targets: he keeps away",
			KeepsAway(kStayTargetNone, true));
		True("F10 41 keeps away: no target, the player's side not among his group's targets (or none): judged as his gang",
			!KeepsAway(kStayTargetNone, false));
	}
	{
		// a man's record: his verdict's age, the records' places, his memory of enemies
		static Man men[4];
		for (Man& m : men) ManReset(m, 0);
		int s1 = 0, s2 = 0;
		True("F10 record: an empty list finds nobody, and a ref of 0 never", !ManFind(men, 4, 0xA1) && !ManFind(men, 4, 0));
		Man* a = ManNote(men, 4, 0xA1, 10.0);
		True("F10 record: a new record: no verdict, no fight, no reposition", a && ManFind(men, 4, 0xA1) == a && a->verdict == -1 &&
			a->state == nullptr && !a->repoActive && !a->repoWanted && a->touched == 10.0 &&
			FreshVerdict(a, &s1, 10.0, 3.f) == -1);
		a->state = &s1;
		a->verdict = 1;
		a->madeAt = 10.0;
		True("F10 record: a verdict is fresh for fFresh seconds in its own fight only", FreshVerdict(a, &s1, 12.9, 3.f) == 1 &&
			FreshVerdict(a, &s1, 13.1, 3.f) == -1 && FreshVerdict(a, &s2, 11.0, 3.f) == -1 &&
			FreshVerdict(nullptr, &s1, 11.0, 3.f) == -1 && FreshVerdict(a, &s1, 9.0, 3.f) == -1);
		ManNote(men, 4, 0xA2, 11.0);
		ManNote(men, 4, 0xA3, 12.0);
		ManNote(men, 4, 0xA4, 13.0);
		Man* five = ManNote(men, 4, 0xA5, 14.0);
		True("F10 record: a fifth man takes the record touched longest ago", five == a && !ManFind(men, 4, 0xA1) &&
			five->verdict == -1 && five->state == nullptr);
		ManNote(men, 4, 0xA2, 15.0);
		Man* six = ManNote(men, 4, 0xA6, 16.0);
		True("F10 record: a man touched again is kept", ManFind(men, 4, 0xA2) && !ManFind(men, 4, 0xA3) && six->ref == 0xA6);

		Man m;
		ManReset(m, 0xB1);
		ManNewFight(m, &s1, false, -1e9);
		Remember(m, 0xE1, 100.0);
		True("F10 memory: an enemy he no longer detects counts as remembered for fMemory (20 s), then not at all",
			MemoryKnown(m, 0xE1, 120.0, 20.f) == kRemembered && MemoryKnown(m, 0xE1, 120.5, 20.f) == kUnknown &&
			MemoryKnown(m, 0xE2, 101.0, 20.f) == kUnknown && MemoryKnown(m, 0, 101.0, 20.f) == kUnknown);
		m.verdict = 1;
		m.gaveWay = true;
		ManNewFight(m, &s1, true, 400.0);
		True("F10 memory: the same fight again changes nothing", m.verdict == 1 && m.gaveWay && m.carryUntil < 0.0);
		ManNewFight(m, &s2, true, 400.0);
		True("F10 memory: a new fight starts without a verdict or a hold", m.state == &s2 && m.verdict == -1 && !m.gaveWay);
		True("F10 memory: a man who fled carries his enemies into it until the memory of his flight ends",
			MemoryKnown(m, 0xE1, 399.0, 20.f) == kRemembered && MemoryKnown(m, 0xE1, 401.0, 20.f) == kUnknown);
		Remember(m, 0xE1, 395.0);
		True("F10 memory: once he detects a carried enemy in the new fight, fMemory counts again from there",
			MemoryKnown(m, 0xE1, 415.0, 20.f) == kRemembered && MemoryKnown(m, 0xE1, 416.0, 20.f) == kUnknown);
		ManNewFight(m, &s1, false, -1e9);
		True("F10 memory: a man who did not flee forgets the enemies of the last fight", MemoryKnown(m, 0xE1, 396.0, 20.f) == kUnknown);
		for (unsigned e = 0; e < unsigned(kSeenMax); e++) Remember(m, 0xC00 + e, 500.0 + e);
		Remember(m, 0xD00, 600.0);
		True("F10 memory: with 16 enemies kept, a new one takes the place of the one detected longest ago",
			MemoryKnown(m, 0xC00, 501.0, 20.f) == kUnknown && MemoryKnown(m, 0xC01, 501.0, 20.f) == kRemembered &&
			MemoryKnown(m, 0xD00, 601.0, 20.f) == kRemembered);

		// his repositions ("The design, changed", item 3): one per fRepositionWait, iRallyMax within fFledMemory
		Man r;
		ManReset(r, 0xB2);
		bool first = RepoAllowed(r, 100.0, 30.f, 300.f, 2);
		RepoStarted(r, 100.0);
		True("F10 reposition's count: the first is allowed; while it runs and for fRepositionWait (30 s) no other starts",
			first && r.repoActive && !r.repoWanted && !RepoAllowed(r, 129.0, 30.f, 300.f, 2) &&
			RepoAllowed(r, 130.0, 30.f, 300.f, 2) && RepoStartsWithin(r, 130.0, 300.f) == 1);
		RepoStarted(r, 131.0);
		True("F10 reposition's count: after two within fFledMemory (300 s) no third; one start older than that frees a place",
			!RepoAllowed(r, 170.0, 30.f, 300.f, 2) && RepoStartsWithin(r, 170.0, 300.f) == 2 &&
			RepoAllowed(r, 401.0, 30.f, 300.f, 2) && RepoStartsWithin(r, 432.0, 300.f) == 0);
		r.verdict = 1;
		r.gaveWay = true;
		RepoRefused(r, 500.0);
		True("F10 reposition's count: a refused one: he fights, and the wait starts", r.verdict == 0 && r.why == kWhyRepoRefused &&
			!r.repoActive && !r.repoWanted && !r.gaveWay && !RepoAllowed(r, 529.0, 30.f, 300.f, 2) &&
			RepoAllowed(r, 530.0, 30.f, 300.f, 2));
		True("F10 reposition's place: cover or an ally at most fRepositionMax away; nothing else",
			RepoPlaceOk(true, false, 1000.f, 1500.f) && RepoPlaceOk(false, true, 1500.f, 1500.f) &&
			!RepoPlaceOk(true, false, 1600.f, 1500.f) && !RepoPlaceOk(false, false, 100.f, 1500.f) &&
			!RepoPlaceOk(true, false, -1.f, 1500.f));
	}
	{
		// a fight a script started ([Squad] bScriptFight)
		static Order orders[2];
		int s1 = 0, s2 = 0, s3 = 0;
		Order* o = OrderNote(orders, 2, 0xB1, 50.0, 1000.f, &s1, &s2);
		True("F10 order: StartCombat gave him a new combat state: that fight is the script's until the first hit after the order",
			o && o->bound == &s2 && !o->pending && ScriptHolds(*o, &s2, -FLT_MAX) && ScriptHolds(*o, &s2, 999.f) &&
			!ScriptHolds(*o, &s1, -FLT_MAX) && !ScriptHolds(*o, &s3, -FLT_MAX));
		True("F10 order: a hit that damaged him after the order ends it for good", !ScriptHolds(*o, &s2, 1001.f) && o->ended &&
			!ScriptHolds(*o, &s2, 999.f));
		True("F10 order: the state he held already adds nothing; nor does a ref of 0", !OrderNote(orders, 2, 0xB2, 51.0, 1001.f,
			&s1, &s1) && !OrderNote(orders, 2, 0, 51.0, 1001.f, nullptr, &s1) && !OrderFind(orders, 2, 0xB2));
		Order* p = OrderNote(orders, 2, 0xB2, 60.0, 1010.f, &s1, nullptr);
		True("F10 order: no state yet: the order waits; the state he had before does not bind it", p && p->pending &&
			!p->bound && !OrderBinds(*p, &s1, 61.0) && !OrderBinds(*p, nullptr, 61.0) && !ScriptHolds(*p, &s1, -FLT_MAX));
		True("F10 order: the first new state within 10 s binds it, once", OrderBinds(*p, &s3, 65.0) && p->bound == &s3 &&
			!p->pending && !OrderBinds(*p, &s2, 66.0) && ScriptHolds(*p, &s3, -FLT_MAX) && OrderFind(orders, 2, 0xB2) == p);
		Order* q = OrderNote(orders, 2, 0xB3, 70.0, 1020.f, nullptr, nullptr);
		True("F10 order: a third man's order takes the older order's place", q == o && q->ref == 0xB3 && !OrderFind(orders, 2, 0xB1) &&
			q->pending && !q->ended);
		True("F10 order: a waiting order older than 10 s binds nothing", !OrderBinds(*q, &s2, 80.5) && !q->pending &&
			!ScriptHolds(*q, &s2, -FLT_MAX));
		// version 34: the window. A rival's party order waits fPartyOrder; the plugin's own StartCombat line, which the hook
		// notes with 10 s and no state yet, keeps the larger window; a state bound by the hook's note takes 10 s as before
		static Order w[2];
		Order* r = OrderNote(w, 2, 0xC1, 100.0, 2000.f, nullptr, nullptr, 1800.0);
		bool wide = r && r->pending && r->window == 1800.0;
		Order* r2 = OrderNote(w, 2, 0xC1, 400.0, 2100.f, nullptr, nullptr);
		bool kept = r2 == r && r->pending && r->window == 1800.0 && r->at == 400.0;
		True("F10 order (version 34): a party order waits its own window; a later pending note keeps the larger one",
			wide && kept && !OrderBinds(*r, &s1, 2200.5 + 1800.0) && !r->pending);
		Order* r3 = OrderNote(w, 2, 0xC2, 100.0, 2000.f, nullptr, nullptr, 1800.0);
		True("F10 order (version 34): within the window a new state binds it after 10 s", OrderBinds(*r3, &s2, 1000.0) &&
			r3->bound == &s2 && ScriptHolds(*r3, &s2, 1999.f));
		Order* r4 = OrderNote(w, 2, 0xC3, 100.0, 2000.f, nullptr, nullptr);
		True("F10 order (version 34): the hook's note alone: the window is 10 s", r4 && r4->window == kBindSeconds &&
			!OrderBinds(*r4, &s2, 110.5));
	}
	{
		// the keys
		static cfg::Ini fini;
		const char* ftext = "[Squad]\nbScriptFight = 1\n[F10]\nbOn = 1\nbLog = 1\nfInterval = 0.5\nfFresh = 2\nfMemory = 30\n"
			"iKnownLevel = 3\nfMeleeReach = 300\nfRepositionMax = 1200\nfRepositionWait = 45\nfErrorMax = 0.6\n"
			"fJudgePerception = 0.04\nfJudgeIntelligence = 0.03\nfJudgeLevel = 0.02\nfReachFloor = 0.4\nfRememberWeight = 0.8\n"
			"fAllyNear = 900\nfAllyFar = 2500\nfConf0 = 3\nfConf1 = 1.5\nfConf2 = 1.1\nfConf3 = 0.8\nfConf4 = 0\nfHurt = 0.5\n"
			"fNerveSpread = 0.1\nfRegain = 2\n";
		fini.Parse(ftext, strlen(ftext));
		cfg::Settings s = cfg::Load(fini);
		const cfg::Settings::F10Set& f = s.f10;
		True("[F10] read: the switches and the plugin's own values; [Squad] bScriptFight", s.scriptFight && f.on && f.log &&
			f.interval == 0.5f && f.fresh == 2.f && f.memory == 30.f && f.knownLevel == 3 && f.meleeReach == 300.f &&
			f.repositionMax == 1200.f && f.repositionWait == 45.f);
		True("[F10] read: the verdict's values", close(f.c.errorMax, 0.6f) && close(f.c.judgePerception, 0.04f) &&
			close(f.c.judgeIntelligence, 0.03f) && close(f.c.judgeLevel, 0.02f) && close(f.c.reachFloor, 0.4f) &&
			close(f.c.rememberWeight, 0.8f) && f.c.allyNear == 900.f && f.c.allyFar == 2500.f && f.c.conf[0] == 3.f &&
			f.c.conf[1] == 1.5f && close(f.c.conf[2], 1.1f) && close(f.c.conf[3], 0.8f) && f.c.conf[4] == 0.f &&
			f.c.hurt == 0.5f && close(f.c.nerveSpread, 0.1f) && f.c.regain == 2.f);
		// version 33
		static cfg::Ini wini;
		const char* wtext = "[F10]\niKnownValue = 1\nfNerveScale = 0.4\nfOwnHealth = 0\nbFledHolds = 1\nbFireHold = 1\n"
			"fFireHoldTime = 8\nfFireHoldNear = 900\nfFireHoldCost = 3\nfHurt = 0\n";
		wini.Parse(wtext, strlen(wtext));
		const cfg::Settings w = cfg::Load(wini);
		True("[F10] read (version 33): iKnownValue, fNerveScale, fOwnHealth, bFledHolds, bFireHold and its three values, fHurt",
			w.f10.knownValue == 1 && close(w.f10.c.nerveScale, 0.4f) && w.f10.c.ownHealth == 0.f && w.f10.c.fledHolds == 1 &&
			w.f10.fireHold && w.f10.fireHoldTime == 8.f && w.f10.fireHoldNear == 900.f && w.f10.fireHoldCost == 3.f &&
			w.f10.c.hurt == 0.f);
		// version 39
		static cfg::Ini v39;
		// version 40: version 39's fEscapeHealth, fEscapeNerve and fEscapeMinPlace are no longer read; five keys are new
		const char* v39text = "[F10]\nbNoGiveWay = 1\nsGiveWayKinds = civilian, brahmin\nfEscapeHealth = 0.4\nfEscapeNerve = 1.5\n"
			"fEscapeChance = 0.25\nfEscapeGap = 90\nfEscapeTime = 30\nfEscapeMinPlace = 3000\niEscapeGroup = 4\n"
			"fEscapeLosses = 0.5\nfEscapeAway = 4000\nfEscapeRun = 2500\nfEscapeTry = 8\n";
		v39.Parse(v39text, strlen(v39text));
		const cfg::Settings s39 = cfg::Load(v39);
		True("[F10] read (version 40): bNoGiveWay, sGiveWayKinds and the eight escape values; version 39's three are not read",
			s39.f10.noGiveWay && !strcmp(s39.f10.giveWayKinds, "civilian, brahmin") && s39.f10.esc.chance == 0.25f &&
			s39.f10.esc.gap == 90.f && s39.f10.esc.time == 30.f && s39.f10.esc.group == 4 && s39.f10.esc.losses == 0.5f &&
			s39.f10.esc.away == 4000.f && s39.f10.esc.run == 2500.f && s39.f10.esc.tryTime == 8.f);
		static cfg::Ini cut39;
		const char* cut39text = "[F10]\nfEscapeChance = 5\nfEscapeGap = 9999\nfEscapeTime = 1\niEscapeGroup = 1\n"
			"fEscapeLosses = 2\nfEscapeAway = 100\nfEscapeRun = 100\nfEscapeTry = 1\n";
		cut39.Parse(cut39text, strlen(cut39text));
		const cfg::Settings c39 = cfg::Load(cut39);
		static cfg::Ini cut39b;
		const char* cut39btext = "[F10]\nfEscapeChance = -1\nfEscapeGap = -5\nfEscapeTime = 9999\niEscapeGroup = 99\n"
			"fEscapeLosses = -1\nfEscapeAway = 99999\nfEscapeRun = 99999\nfEscapeTry = 99\n";
		cut39b.Parse(cut39btext, strlen(cut39btext));
		const cfg::Settings b39 = cfg::Load(cut39b);
		True("[F10] cut (version 40): fEscapeChance 0 to 1, fEscapeGap 0 to 3600, fEscapeTime 5 to 600, iEscapeGroup 2 to 32, "
			"fEscapeLosses 0 to 1, fEscapeAway 500 to 10000, fEscapeRun 500 to 8000, fEscapeTry 2 to 30",
			c39.f10.esc.chance == 1.f && c39.f10.esc.gap == 3600.f && c39.f10.esc.time == 5.f && c39.f10.esc.group == 2 &&
			c39.f10.esc.losses == 1.f && c39.f10.esc.away == 500.f && c39.f10.esc.run == 500.f && c39.f10.esc.tryTime == 2.f &&
			b39.f10.esc.chance == 0.f && b39.f10.esc.gap == 0.f && b39.f10.esc.time == 600.f && b39.f10.esc.group == 32 &&
			b39.f10.esc.losses == 0.f && b39.f10.esc.away == 10000.f && b39.f10.esc.run == 8000.f && b39.f10.esc.tryTime == 30.f);
		// version 41, third build: iEscapeStay 0 to 2, 1 by default
		static cfg::Ini stayRead, stayLow, stayHigh;
		const char* stayText = "[F10]\niEscapeStay = 2\n", *stayLowText = "[F10]\niEscapeStay = -1\n",
			*stayHighText = "[F10]\niEscapeStay = 9\n";
		stayRead.Parse(stayText, strlen(stayText));
		stayLow.Parse(stayLowText, strlen(stayLowText));
		stayHigh.Parse(stayHighText, strlen(stayHighText));
		True("[F10] iEscapeStay (version 41, third build): read; cut to 0 and 2; 1 without the key",
			cfg::Load(stayRead).f10.esc.stay == 2 && cfg::Load(stayLow).f10.esc.stay == 0 &&
			cfg::Load(stayHigh).f10.esc.stay == 2 && s39.f10.esc.stay == 1);
		// version 41, fourth build: fCornerNear 0 to 3000, 1000 by default
		static cfg::Ini cornerRead, cornerLow, cornerHigh;
		const char* cornerText = "[F10]\nfCornerNear = 1400\n", *cornerLowText = "[F10]\nfCornerNear = -50\n",
			*cornerHighText = "[F10]\nfCornerNear = 9000\n";
		cornerRead.Parse(cornerText, strlen(cornerText));
		cornerLow.Parse(cornerLowText, strlen(cornerLowText));
		cornerHigh.Parse(cornerHighText, strlen(cornerHighText));
		True("[F10] fCornerNear (version 41, fourth build): read; cut to 0 and 3000; 1000 without the key",
			cfg::Load(cornerRead).f10.esc.cornerNear == 1400.f && cfg::Load(cornerLow).f10.esc.cornerNear == 0.f &&
			cfg::Load(cornerHigh).f10.esc.cornerNear == 3000.f && s39.f10.esc.cornerNear == 1000.f);
		static cfg::Ini long39;
		const char* longText = "[F10]\nsGiveWayKinds = civilian,brahmin,critter,kind_four,kind_five,kind_six,kind_seven,"
			"kind_eight,kind_nine,kind_ten,kind_eleven,kind_twelve,kind_thirteen,kind_fourteen,kind_fifteen,kind_sixteen\n";
		long39.Parse(longText, strlen(longText));
		const cfg::Settings l39 = cfg::Load(long39);
		True("[F10] read (version 39): sGiveWayKinds of 16 names (172 characters) is read whole; the reader keeps 191",
			strlen(l39.f10.giveWayKinds) == 172 && !strcmp(l39.f10.giveWayKinds + strlen(l39.f10.giveWayKinds) - 12, "kind_sixteen"));
		static cfg::Ini cut;
		const char* ctext = "[F10]\nfInterval = 0\nfFresh = 0\niKnownLevel = 9\nfRegain = 0.5\nfNerveSpread = 3\nfReachFloor = 2\n"
			"iKnownValue = 500\nfNerveScale = 0\nfOwnHealth = 2\nfFireHoldTime = 99\nfFireHoldNear = 20000\nfFireHoldCost = 500\n";
		cut.Parse(ctext, strlen(ctext));
		const cfg::Settings c = cfg::Load(cut);
		True("[F10] cut: fInterval to 0.1, fFresh to 0.2, iKnownLevel to 3, fRegain to 1, fNerveSpread and fReachFloor to 1",
			close(c.f10.interval, 0.1f) && close(c.f10.fresh, 0.2f) && c.f10.knownLevel == 3 && c.f10.c.regain == 1.f &&
			c.f10.c.nerveSpread == 1.f && c.f10.c.reachFloor == 1.f);
		True("[F10] cut (version 33): iKnownValue to 100, fNerveScale to 0.05, fOwnHealth to 1, fFireHoldTime to 60, "
			"fFireHoldNear to 10000, fFireHoldCost to 100", c.f10.knownValue == 100 && close(c.f10.c.nerveScale, 0.05f) &&
			c.f10.c.ownHealth == 1.f && c.f10.fireHoldTime == 60.f && c.f10.fireHoldNear == 10000.f &&
			c.f10.fireHoldCost == 100.f);
		static cfg::Ini neg;
		const char* ntext = "[F10]\niKnownValue = -3\nfOwnHealth = -1\nfFireHoldTime = -1\nfFireHoldNear = -5\nfFireHoldCost = -2\n";
		neg.Parse(ntext, strlen(ntext));
		const cfg::Settings n = cfg::Load(neg);
		True("[F10] cut (version 33): values below the range to 0", n.f10.knownValue == 0 && n.f10.c.ownHealth == 0.f &&
			n.f10.fireHoldTime == 0.f && n.f10.fireHoldNear == 0.f && n.f10.fireHoldCost == 0.f);
		static cfg::Ini old29;
		const char* otext = "[Squad]\nbEnable = 1\nbRally = 1\n[Sight]\nbOn = 1\n";
		old29.Parse(otext, strlen(otext));
		const cfg::Settings d = cfg::Load(old29);
		const Cfg builtIn = Cfg();
		True("an INI of version 29 leaves F10 off and its values built in (\"The design\": 1 s, 3 s, 20 s, level 2; 0.7, 0.05, "
			"0.05, 0.01, 0.5, 0.7, 1000, 3000, 2 1.4 1 0.7 0.4, 1, 0.2, 1.5; reposition 1500 units, 30 s)", !d.scriptFight &&
			!d.f10.on && !d.f10.log && d.f10.interval == 1.f && d.f10.fresh == 3.f && d.f10.memory == 20.f &&
			d.f10.knownLevel == 2 && d.f10.meleeReach == 250.f && d.f10.repositionMax == 1500.f && d.f10.repositionWait == 30.f &&
			memcmp(&d.f10.c, &builtIn, sizeof(builtIn)) == 0 && close(builtIn.errorMax, 0.7f) &&
			close(builtIn.judgePerception, 0.05f) && close(builtIn.judgeIntelligence, 0.05f) && close(builtIn.judgeLevel, 0.01f) &&
			builtIn.reachFloor == 0.5f && close(builtIn.rememberWeight, 0.7f) && builtIn.allyNear == 1000.f &&
			builtIn.allyFar == 3000.f && builtIn.conf[0] == 2.f && close(builtIn.conf[1], 1.4f) && builtIn.conf[2] == 1.f &&
			close(builtIn.conf[3], 0.7f) && close(builtIn.conf[4], 0.4f) && builtIn.hurt == 1.f && close(builtIn.nerveSpread, 0.2f) &&
			builtIn.regain == 1.5f);
		True("an INI without the version 33 keys is version 32: iKnownValue 0, fNerveScale 1, fOwnHealth 1, bFledHolds 0, "
			"bFireHold 0 (6 s, 700 units, 2)", d.f10.knownValue == 0 && builtIn.nerveScale == 1.f && builtIn.ownHealth == 1.f &&
			builtIn.fledHolds == 0 && !d.f10.fireHold && d.f10.fireHoldTime == 6.f && d.f10.fireHoldNear == 700.f &&
			d.f10.fireHoldCost == 2.f);
		True("an INI without the version 39 and 40 keys is version 38: bNoGiveWay 0, sGiveWayKinds civilian,brahmin,critter, the "
			"escape's defaults of version 41", !d.f10.noGiveWay && !strcmp(d.f10.giveWayKinds, "civilian,brahmin,critter") &&
			d.f10.esc.chance == 1.f && d.f10.esc.gap == 300.f && d.f10.esc.time == 60.f && d.f10.esc.group == 3 &&
			close(d.f10.esc.losses, 0.33f) && d.f10.esc.away == 3500.f && d.f10.esc.run == 3000.f && d.f10.esc.tryTime == 6.f);
		True("the move layer does not see the F10 keys", !cfg::MoveDiffers(s, d));
		FILE* file = nullptr;
		fopen_s(&file, "NVCombat.ini", "rb");
		if (file) {
			static char buf30[65536];
			size_t len = fread(buf30, 1, sizeof(buf30), file);
			fclose(file);
			static cfg::Ini shipped30;
			bool ok = len < sizeof(buf30) && shipped30.Parse(buf30, len);
			const cfg::Settings sh = cfg::Load(shipped30);
			float on = -1.f, logs = -1.f, script = -1.f, last = -1.f;
			True("the settings file parses (version 30) and has [F10] and bScriptFight off, every F10 value as built in, and "
				"its last key within the reader's 256", ok && shipped30.Find("F10", "bOn", on) && on == 0.f &&
				shipped30.Find("F10", "bLog", logs) && logs == 0.f && shipped30.Find("Squad", "bScriptFight", script) &&
				script == 0.f && shipped30.Find("F10", "fRegain", last) && last == 1.5f && sh.f10.interval == 1.f &&
				sh.f10.fresh == 3.f && sh.f10.memory == 20.f && sh.f10.knownLevel == 2 && sh.f10.meleeReach == 250.f &&
				sh.f10.repositionMax == 1500.f && sh.f10.repositionWait == 30.f && memcmp(&sh.f10.c, &builtIn, sizeof(builtIn)) == 0);
			float v = -1.f;
			static const char* const keys[] = { "fInterval", "fFresh", "fMemory", "iKnownLevel", "fMeleeReach", "fRepositionMax",
				"fRepositionWait", "fErrorMax", "fJudgePerception", "fJudgeIntelligence", "fJudgeLevel", "fReachFloor",
				"fRememberWeight", "fAllyNear", "fAllyFar", "fConf0", "fConf1", "fConf2", "fConf3", "fConf4", "fHurt",
				"fNerveSpread", "fRegain", "iKnownValue", "fNerveScale", "fOwnHealth", "bFledHolds", "bFireHold", "fFireHoldTime",
				"fFireHoldNear", "fFireHoldCost" };
			int found = 0;
			for (const char* name : keys) found += shipped30.Find("F10", name, v) ? 1 : 0;
			True("the settings file names every [F10] key (33 with bOn and bLog; version 33's eight)", found == 31);
			True("the settings file (version 33): the new keys at version 32's values", sh.f10.knownValue == 0 &&
				!sh.f10.fireHold && sh.f10.fireHoldTime == 6.f && sh.f10.fireHoldNear == 700.f && sh.f10.fireHoldCost == 2.f);
			static const char* const keys39[] = { "bNoGiveWay", "fEscapeChance", "fEscapeGap", "fEscapeTime", "iEscapeGroup",
				"fEscapeLosses", "fEscapeAway", "fEscapeRun", "fEscapeTry" };
			static const char* const gone39[] = { "fEscapeHealth", "fEscapeNerve", "fEscapeMinPlace" };
			int found39 = 0, left39 = 0;
			for (const char* name : keys39) found39 += shipped30.Find("F10", name, v) ? 1 : 0;
			for (const char* name : gone39) left39 += shipped30.Find("F10", name, v) ? 1 : 0;
			char kinds39[cfg::kGiveWayText] = "";
			True("the settings file (version 40) names bNoGiveWay, sGiveWayKinds and the escape's eight keys at their defaults "
				"(bNoGiveWay 0, civilian,brahmin,critter; version 41: fEscapeChance 1, fEscapeGap 300); version 39's three are out",
				found39 == 9 && left39 == 0 &&
				shipped30.Text("F10", "sGiveWayKinds", kinds39, sizeof(kinds39)) && !strcmp(kinds39, "civilian,brahmin,critter") &&
				!sh.f10.noGiveWay && sh.f10.esc.chance == 1.f && sh.f10.esc.gap == 300.f && sh.f10.esc.time == 60.f &&
				sh.f10.esc.group == 3 && close(sh.f10.esc.losses, 0.33f) && sh.f10.esc.away == 3500.f && sh.f10.esc.run == 3000.f &&
				sh.f10.esc.tryTime == 6.f);
			True("the settings file (version 41, third build) names iEscapeStay at its default 1",
				shipped30.Find("F10", "iEscapeStay", v) && v == 1.f && sh.f10.esc.stay == 1);
			True("the settings file (version 41, fourth build) names fCornerNear at its default 1000",
				shipped30.Find("F10", "fCornerNear", v) && v == 1000.f && sh.f10.esc.cornerNear == 1000.f);
			char notes30[512];
			True("the settings file still writes no note (version 30)", cfg::DesignNotes(shipped30, notes30, sizeof(notes30)) == 0);
		}
		else True("plugin\\NVCombat.ini opens (version 30)", false);
	}
	FreeTable(t);
}

// ---- version 31: [Rumble] (docs/feature-plan.md, F6, "Rumble, read and designed", "Version 31, to build", item 1;
// src/rumble_math.h)
static void TestRumble() {
	using namespace rumble;
	// field by field: Cfg has padding after its two bools, so memcmp would compare bytes nobody set
	auto same = [](const Cfg& a, const Cfg& b) {
		if (a.on != b.on || a.log != b.log) return false;
		for (int k = 0; k < kKinds; k++) if (a.k[k] != b.k[k]) return false;
		return true;
	};
	// the 13 return addresses, each the call's address plus 5, and their kinds as the design names them
	struct { unsigned ret; int kind; } calls[kCalls] = {
		{ 0x524134, kFire }, { 0x524174, kFire }, { 0x5DB1A1, kScript }, { 0x78F576, kLockpick }, { 0x78FC3B, kLockpick },
		{ 0x89C732, kBlock }, { 0x89C7B2, kHitBlocked }, { 0x89CF33, kStruck }, { 0x89CFD3, kMeleeHit },
		{ 0x89D045, kMeleeHit }, { 0x89D0AF, kMeleeHit }, { 0x8A7F0B, kPain }, { 0x8D1B27, kShake } };
	for (int i = 0; i < kCalls; i++) {
		char what[96];
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble: return address 0x%08X is %s (place %d)", calls[i].ret,
			NameOf(calls[i].kind), i);
		True(what, KindOf(calls[i].ret) == calls[i].kind && PlaceOf(calls[i].ret) == i);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble: 0x%08X and 0x%08X, one byte off, are other", calls[i].ret - 1,
			calls[i].ret + 1);
		True(what, KindOf(calls[i].ret - 1) == kOther && KindOf(calls[i].ret + 1) == kOther && PlaceOf(calls[i].ret + 1) < 0);
	}
	True("rumble: the call's own address (not plus 5) and 0 are other", KindOf(0x89CF2E) == kOther && KindOf(0) == kOther);
	int perKind[kKinds] = {};
	for (int i = 0; i < kCalls; i++) perKind[kCallKinds[i]]++;
	True("rumble: two fire places, one script, two lock pick, one block, one hit blocked, one struck, three melee hit, one "
		"pain, one shake", perKind[kFire] == 2 && perKind[kScript] == 1 && perKind[kLockpick] == 2 && perKind[kBlock] == 1 &&
		perKind[kHitBlocked] == 1 && perKind[kStruck] == 1 && perKind[kMeleeHit] == 3 && perKind[kPain] == 1 &&
		perKind[kShake] == 1 && perKind[kOther] == 0);

	// the rule: each key at 0, 0.5, 1 and 3, for every kind, with the struck rumble's 0.75 on the left and 0.5 on the right
	for (int kind = 0; kind < kKinds; kind++) {
		Cfg c;
		c.on = true;
		char what[128];
		c.k[kind] = 0.f;
		Result r = Apply(c, kind, 0.75f, 0.5f);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble %s, key 0: dropped", NameOf(kind));
		True(what, r.verdict == kDropped);
		c.k[kind] = 0.5f;
		r = Apply(c, kind, 0.75f, 0.5f);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble %s, key 0.5: scaled to 0.375 and 0.25", NameOf(kind));
		True(what, r.verdict == kScaled && r.left == 0.375f && r.right == 0.25f);
		c.k[kind] = 1.f;
		r = Apply(c, kind, 0.75f, 0.5f);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble %s, key 1: passed as it came", NameOf(kind));
		True(what, r.verdict == kPassed && r.left == 0.75f && r.right == 0.5f);
		c.k[kind] = 3.f;
		r = Apply(c, kind, 0.75f, 0.5f);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble %s, key 3: 2.25 and 1.5 cut to 1", NameOf(kind));
		True(what, r.verdict == kScaled && r.left == 1.f && r.right == 1.f);
		r = Apply(c, kind, 0.1f, 0.f);
		_snprintf_s(what, sizeof(what), _TRUNCATE, "rumble %s, key 3: 0.1 and 0 give 0.3 and 0", NameOf(kind));
		True(what, r.verdict == kScaled && fabs(r.left - 0.3f) < 1e-6f && r.right == 0.f);
	}
	{
		Cfg c;
		c.on = true;
		c.k[kStruck] = -1.f;
		True("rumble: a negative key reads as 0 (dropped)", Apply(c, kStruck, 0.75f, 0.75f).verdict == kDropped);
		c.k[kStruck] = std::numeric_limits<float>::quiet_NaN();
		True("rumble: a key that is not a number reads as 0 (dropped)", Apply(c, kStruck, 0.75f, 0.75f).verdict == kDropped);
		c.k[kStruck] = 1.f;
		Result r = Apply(c, kStruck, 1.5f, 0.2f);
		True("rumble: key 1 and a strength of 1.5 (a weapon record's): cut to 1, so scaled", r.verdict == kScaled &&
			r.left == 1.f && r.right == 0.2f);
		Cfg off;
		off.k[kFire] = 0.f;
		r = Apply(off, kFire, 0.5f, 1.f);
		True("rumble, bOn 0: a kind whose key is 0 passes as it came", r.verdict == kPassed && r.left == 0.5f && r.right == 1.f);
		off.k[kShake] = 3.f;
		r = Apply(off, kShake, 0.5f, 0.5f);
		True("rumble, bOn 0: a kind whose key is 3 passes as it came", r.verdict == kPassed && r.left == 0.5f && r.right == 0.5f);
		Cfg built;
		True("rumble: the built-in values are the design's (bOn 0, bLog 0; struck, pain, block, shake, melee hit, hit blocked "
			"and lock pick 1; fire, script and other 0)", !built.on && !built.log && built.k[kStruck] == 1.f &&
			built.k[kPain] == 1.f && built.k[kBlock] == 1.f && built.k[kShake] == 1.f && built.k[kMeleeHit] == 1.f &&
			built.k[kHitBlocked] == 1.f && built.k[kLockpick] == 1.f && built.k[kFire] == 0.f && built.k[kScript] == 0.f &&
			built.k[kOther] == 0.f);
		built.on = true;
		True("rumble, the built-in values with bOn: a shot, the weapon wheel and a Pip-Boy tab are dropped, a hit passes",
			Apply(built, KindOf(0x524134), 0.5f, 1.f).verdict == kDropped &&
			Apply(built, KindOf(0x5DB1A1), 0.5f, 0.5f).verdict == kDropped &&
			Apply(built, KindOf(0x10074A80), 0.4f, 0.4f).verdict == kDropped &&
			Apply(built, KindOf(0x89CF33), 0.75f, 0.75f).verdict == kPassed);
	}

	// the INI: every key; a key below 0 reads as 0, above 10 as 10; no section gives the built-in values
	static cfg::Ini rini;   // static: an Ini is 37 KB (see TestF10)
	const char* rtext = "[Rumble]\nbOn = 1\nbLog = 1\nfStruck = 0.5\nfPain = 2\nfBlock = 0\nfShake = 3\nfMeleeHit = 0.25\n"
		"fHitBlocked = -1\nfLockpick = 20\nfFire = 0.1\nfScript = 1\nfOther = 0.75\n";
	rini.Parse(rtext, strlen(rtext));
	const Cfg r = cfg::Load(rini).rumble;
	True("[Rumble] read: every key; fHitBlocked -1 reads as 0, fLockpick 20 as 10", r.on && r.log && r.k[kStruck] == 0.5f &&
		r.k[kPain] == 2.f && r.k[kBlock] == 0.f && r.k[kShake] == 3.f && r.k[kMeleeHit] == 0.25f && r.k[kHitBlocked] == 0.f &&
		r.k[kLockpick] == 10.f && fabs(r.k[kFire] - 0.1f) < 1e-6f && r.k[kScript] == 1.f && r.k[kOther] == 0.75f);
	static cfg::Ini nini;
	const char* ntext = "[F10]\nbOn = 1\n";
	nini.Parse(ntext, strlen(ntext));
	const Cfg n = cfg::Load(nini).rumble;
	const Cfg builtIn;
	True("no [Rumble] section: the built-in values", same(n, builtIn));
	True("the move layer does not see the [Rumble] keys", !cfg::MoveDiffers(cfg::Load(rini), cfg::Load(nini)));

	// the settings file: [Rumble] with bOn and bLog off and every key as built in; still no design note; the reader's 256
	// keys hold it
	FILE* file = nullptr;
	fopen_s(&file, "NVCombat.ini", "rb");
	if (file) {
		static char buf31[65536];
		size_t len = fread(buf31, 1, sizeof(buf31), file);
		fclose(file);
		static cfg::Ini shipped31;
		bool ok = len < sizeof(buf31) && shipped31.Parse(buf31, len);
		float on = -1.f, logs = -1.f, v = -1.f;
		int found = 0;
		for (int k = 0; k < kKinds; k++) found += shipped31.Find("Rumble", kKeys[k], v) ? 1 : 0;
		const Cfg sh = cfg::Load(shipped31).rumble;
		True("the settings file parses (version 31) and has [Rumble] with bOn 0, bLog 0 and all ten keys as built in", ok &&
			shipped31.Find("Rumble", "bOn", on) && on == 0.f && shipped31.Find("Rumble", "bLog", logs) && logs == 0.f &&
			found == kKinds && same(sh, builtIn));
		float last = -1.f;
		True("the settings file's last [Rumble] key is read (within the reader's 256 keys)",
			shipped31.Find("Rumble", "fOther", last) && last == 0.f);
		char notes31[512];
		True("the settings file still writes no note (version 31)", cfg::DesignNotes(shipped31, notes31, sizeof(notes31)) == 0);
	}
	else True("plugin\\NVCombat.ini opens (version 31)", false);
}

// ---- version 32: the death rumble (docs/feature-plan.md, F6, "Version 32, to build", item 1; src/rumble_math.h)
static void TestDeathRumble() {
	using namespace rumble;
	// every pair of the states 0 to 6: due only when now is 1 or 2 and previous is neither
	int due = 0;
	bool allRight = true;
	for (unsigned p = 0; p <= 6; p++)
		for (unsigned n = 0; n <= 6; n++) {
			const bool want = (n == 1 || n == 2) && !(p == 1 || p == 2);
			const bool got = DeathDue(p, n);
			due += got ? 1 : 0;
			if (got != want) {
				char what[96];
				_snprintf_s(what, sizeof(what), _TRUNCATE, "death: the pair %u to %u is %s", p, n, want ? "due" : "not due");
				True(what, false);
				allRight = false;
			}
		}
	True("death: of the 49 pairs of the states 0 to 6, the 10 from 0, 3, 4, 5 or 6 to 1 or 2 are due", allRight && due == 10);
	True("death: 0 to 1 and 0 to 2 due; 1 to 2, 2 to 1, 2 to 0, 0 to 4 and 0 to 6 not", DeathDue(0, 1) && DeathDue(0, 2) &&
		!DeathDue(1, 2) && !DeathDue(2, 1) && !DeathDue(2, 0) && !DeathDue(0, 4) && !DeathDue(0, 6));

	// the watch over frames: the first frame and the first after a frame without a valid player send nothing
	{
		DeathWatch w;
		True("death watch: the first frame, already dying, sends nothing", !w.Step(true, 1));
		True("death watch: the state stays 1, then 2: nothing", !w.Step(true, 1) && !w.Step(true, 2) && !w.Step(true, 2));
		True("death watch: back to 0, then 1: one", !w.Step(true, 0) && w.Step(true, 1) && !w.Step(true, 1));
		True("death watch: 2 to 0 and 0 to 2: one, at the 2", !w.Step(true, 0) && w.Step(true, 2) && !w.Step(true, 2));
		True("death watch: 0, then a frame without a player, then 1: nothing", !w.Step(true, 0) && !w.Step(false, 0) &&
			!w.Step(true, 1));
		True("death watch: after that 0 and 1 again: one", !w.Step(true, 0) && w.Step(true, 1));
		True("death watch: 0 to 4, 4 to 6, 6 to 0: nothing", !w.Step(true, 0) && !w.Step(true, 4) && !w.Step(true, 6) &&
			!w.Step(true, 0));
		DeathWatch fresh;
		True("death watch: the first frame alive, then dying: one", !fresh.Step(true, 0) && fresh.Step(true, 1));
	}

	// fDeath at 0, 0.5, 1 and 3 (and below 0, not a number); fDeathTime at 0, 0.8 and 5 (and not a number)
	True("death strength: fDeath 0 is 0, 0.5 is 0.5, 1 is 1, 3 is 1", DeathStrength(0.f) == 0.f && DeathStrength(0.5f) == 0.5f &&
		DeathStrength(1.f) == 1.f && DeathStrength(3.f) == 1.f);
	True("death strength: below 0 and not a number are 0", DeathStrength(-1.f) == 0.f &&
		DeathStrength(std::numeric_limits<float>::quiet_NaN()) == 0.f);
	True("death time: 0 s is 100 ms, 0.8 s is 800 ms, 5 s is 2000 ms", DeathMs(0.f) == 100 && DeathMs(0.8f) == 800 &&
		DeathMs(5.f) == 2000);
	True("death time: 0.1 s is 100, 2 s is 2000, not a number is 800", DeathMs(0.1f) == 100 && DeathMs(2.f) == 2000 &&
		DeathMs(std::numeric_limits<float>::quiet_NaN()) == 800);

	// the INI: both keys read and held to their ranges; without them the built-in values (no death rumble, 0.8 s)
	{
		const Cfg built;
		True("death: the built-in values are fDeath 0 and fDeathTime 0.8", built.death == 0.f && built.deathTime == 0.8f);
		static cfg::Ini a, b, none;
		const char* ta = "[Rumble]\nbOn = 1\nfDeath = 0.6\nfDeathTime = 1.5\n";
		const char* tb = "[Rumble]\nfDeath = 3\nfDeathTime = 0\n";
		const char* tn = "[Rumble]\nbOn = 1\nfStruck = 1.5\n";
		a.Parse(ta, strlen(ta));
		b.Parse(tb, strlen(tb));
		none.Parse(tn, strlen(tn));
		const Cfg ra = cfg::Load(a).rumble, rb = cfg::Load(b).rumble, rn = cfg::Load(none).rumble;
		True("[Rumble] read: fDeath 0.6, fDeathTime 1.5", fabs(ra.death - 0.6f) < 1e-6f && ra.deathTime == 1.5f);
		True("[Rumble] read: fDeath 3 reads as 1, fDeathTime 0 as 0.1", rb.death == 1.f && fabs(rb.deathTime - 0.1f) < 1e-6f);
		True("[Rumble] without the two keys: fDeath 0 (no death rumble), fDeathTime 0.8", rn.death == 0.f &&
			rn.deathTime == 0.8f && rn.on);
	}

	// the settings file: both keys there, fDeath 0 and fDeathTime 0.8, within the reader's 256 keys
	FILE* file = nullptr;
	fopen_s(&file, "NVCombat.ini", "rb");
	if (file) {
		static char buf32[65536];
		size_t len = fread(buf32, 1, sizeof(buf32), file);
		fclose(file);
		static cfg::Ini shipped32;
		bool ok = len < sizeof(buf32) && shipped32.Parse(buf32, len);
		float d = -1.f, t = -1.f;
		True("the settings file (version 32) has [Rumble] fDeath 0 and fDeathTime 0.8, the last one read within the reader's "
			"256 keys", ok && shipped32.Find("Rumble", "fDeath", d) && d == 0.f && shipped32.Find("Rumble", "fDeathTime", t) &&
			fabs(t - 0.8f) < 1e-6f);
		const Cfg sh = cfg::Load(shipped32).rumble;
		True("the settings file (version 32) loads with bOn 0 and no death rumble", !sh.on && sh.death == 0.f);
		char notes32[512];
		True("the settings file still writes no note (version 32)", cfg::DesignNotes(shipped32, notes32, sizeof(notes32)) == 0);
	}
	else True("plugin\\NVCombat.ini opens (version 32)", false);
}

// ---- F7 (version 34): rivals (docs/feature-plan.md, F7, "The design" and "Version 34, to build", step 3; src/rival_math.h)
static void TestRival() {
	using namespace rival;
	static Table t;
	static char text[] =
		"; a comment\n"
		"V\t1\r\n"
		"B\tjackal\tJackal\n"
		"B\tfiend\tFiend\n"
		"E\tFalloutNV.esm\t1689CF\tjackal\n"
		"E\tFalloutNV.esm\t000ABC\tjackal\n"
		"E\tMod.esp\t000801\tfiend\n"
		"E\tMissing.esp\t000802\tfiend\n"
		"E\tFalloutNV.esm\t000900\tno_band\n"
		"N\tjackal\tm\tRusty\n"
		"N\tjackal\tm\tDune\n"
		"N\tjackal\tf\tVera\n"
		"N\tfiend\tm\tNeedle\n"
		"N\tfiend\tx\tBad\n"
		"W\tg\t1\tFalloutNV.esm\t004321\tFalloutNV.esm\t03029C\n"
		"W\tg\t2\tFalloutNV.esm\t0CD539\tFalloutNV.esm\t0CE976\n"
		"W\tm\t1\tFalloutNV.esm\t11A8B9\t-\t-\n"
		"W\tm\t3\tFalloutNV.esm\t004352\t-\t-\n"
		"W\tg\t3\tMissing.esp\t000001\tFalloutNV.esm\t000002\n"
		"W\tg\t4\tFalloutNV.esm\t000003\tFalloutNV.esm\t000004\n"
		"T\tescape\t{name} the {kind} got away.\n"
		"T\treturn\t{name} is back ({when}).\n"
		"T\treturn_party\t{name} is back with friends.\n"
		"T\treturn_again\t{name} again.\n"
		"T\treturn_again_party\t{name} again with friends.\n"
		"T\tagain\t{name} ran again.\n"
		"T\tdead\t{name} is dead.\n"
		"T\tnope\tx\n"
		"Q\t1\tany\tYou again.\n"
		"Q\t1\thurt\tYou cut me.\n"
		"Q\t2\tany\tTwice now.\n"
		"Q\t4\tany\tToo high.\n"
		"Z\twhat\n";
	auto modIndex = [](const char* name, void*) -> int {
		if (!_stricmp(name, "FalloutNV.esm")) return 0;
		if (!_stricmp(name, "Mod.esp")) return 0x1B;
		return -1;
	};
	bool parsed = ParseTable(text, sizeof(text) - 1, modIndex, nullptr, t);
	{
		// version 47: the band's class
		static Table cls;
		static char withClass[] = "V\t1\nB\tncr\tsoldier\tf\nB\tslaver\tslaver\tg\nB\tpg\tPowder Ganger\nB\tx\tX\tq\n"
			"E\tFalloutNV.esm\t000001\tncr\n";
		bool a = ParseTable(withClass, sizeof(withClass) - 1, modIndex, nullptr, cls);
		True("rival table (version 47): the class f, g, none (g); another letter is not understood", a && cls.bandCount == 3 &&
			cls.bands[0].faction && !cls.bands[1].faction && !cls.bands[2].faction && cls.badLines == 1 &&
			!strcmp(cls.bands[0].word, "soldier"));
		FreeTable(cls);
		True("rival table (version 47): version 41's six bands are not wider bands; the others are", !WiderBand("pg") &&
			!WiderBand("fiend") && !WiderBand("jackal") && !WiderBand("viper") && !WiderBand("raider") &&
			!WiderBand("scorpion") && WiderBand("ncr") && WiderBand("slaver") && WiderBand(""));
	}
	// version 47: the on-sight test
	True("rival on sight: aggression 3 always; 2 against an enemy or a neutral; 1 only against an enemy; 0 never",
		AttacksOnSight(3, kAlly) && AttacksOnSight(2, kNeutral) && AttacksOnSight(2, kEnemy) && !AttacksOnSight(2, kAlly) &&
		!AttacksOnSight(2, kFriend) && AttacksOnSight(1, kEnemy) && !AttacksOnSight(1, kNeutral) && !AttacksOnSight(1, kFriend) &&
		!AttacksOnSight(0, kEnemy));
	True("rival on sight: the pairs' entries add up as the game adds them: a later entry replaces neutral and enemy, only an "
		"ally replaces a friend", RelationAdd(kNeutral, kEnemy) == kEnemy && RelationAdd(kEnemy, kNeutral) == kEnemy &&
		RelationAdd(kEnemy, kFriend) == kFriend && RelationAdd(kFriend, kEnemy) == kFriend && RelationAdd(kFriend, kAlly) == kAlly);
	True("rival table: version 1, 2 bands, 3 bases (one of Mod.esp), 4 names, 4 weapons, 7 texts, 3 lines", parsed &&
		t.version == 1 && t.bandCount == 2 && t.baseCount == 3 && t.nameCount == 4 && t.weaponCount == 4 && t.lineCount == 3 &&
		t.haveText[kTxtEscape] && t.haveText[kTxtDead] && !strcmp(t.bands[0].word, "Jackal"));
	True("rival table: 6 lines not understood (the first kept); 2 of a plugin that is not loaded (a W line left out whole)",
		t.badLines == 6 && !strcmp(t.firstBad, "E\tFalloutNV.esm\t000900\tno_band") && t.unknownPlugin == 2 &&
		!strcmp(t.firstUnknownPlugin, "Missing.esp"));
	True("rival table: the bases sorted, the load index on top; a base not in the table is not found",
		t.bases[0].key == 0x00000ABC && t.bases[2].key == 0x1B000801 && FindE(t, 0x001689CF) &&
		FindE(t, 0x001689CF)->band == 0 && FindE(t, 0x1B000801)->band == 1 && !FindE(t, 0x00000802) && !FindE(t, 0));
	True("rival table: a gun has its list, a melee weapon none", !t.weapons[0].melee && t.weapons[0].weapon == 0x00004321 &&
		t.weapons[0].list == 0x0003029C && t.weapons[2].melee && t.weapons[2].list == 0 && t.weapons[3].rank == 3);
	{
		// version 41: the text "gone"; a table without its line has none (the plugin then writes the log line only)
		static Table gone;
		static char withGone[] = "V\t1\nB\tpg\tPowder Ganger\nE\tFalloutNV.esm\t000001\tpg\n"
			"T\tgone\tThe {kind} who got away from you is dead.\n";
		bool a = ParseTable(withGone, sizeof(withGone) - 1, modIndex, nullptr, gone);
		char out[kTextLen + kNameLen * 2];
		FormatText(out, sizeof(out), gone.texts[kTxtGone], "Rex", gone.bands[0].word, "a day ago");
		True("rival table (version 41): the text \"gone\" is read and its {kind} is the band's word; a table without the line "
			"has no such text", a && gone.badLines == 0 && gone.haveText[kTxtGone] && !gone.haveText[kTxtDead] &&
			!strcmp(out, "The Powder Ganger who got away from you is dead.") && !t.haveText[kTxtGone] && kTextCount == 8 &&
			TextKeyOf("gone") == kTxtGone && !strcmp(TextKeyName(kTxtGone), "gone"));
		FreeTable(gone);
	}
	{
		static Table bad;
		static char v2[] = "V\t2\nB\tj\tJ\nE\tFalloutNV.esm\t000001\tj\n";
		static char none[] = "V\t1\nB\tj\tJ\nE\tMissing.esp\t000001\tj\n";
		bool a = ParseTable(v2, sizeof(v2) - 1, modIndex, nullptr, bad);
		bool b = ParseTable(none, sizeof(none) - 1, modIndex, nullptr, bad);
		True("rival table: another version, or no E line kept, is refused", !a && !b);
		FreeTable(bad);
	}

	// the candidate (item 2 and 3)
	CandIn ci = { true, true, false, true, false, true, false };
	bool player = CanBeCandidate(ci, true) && CanBeCandidate(ci, false);
	ci.targetPlayer = false; ci.targetTeammate = true;
	bool mate = CanBeCandidate(ci, true) && CanBeCandidate(ci, false);
	ci.targetTeammate = false;
	bool other = CanBeCandidate(ci, true) || CanBeCandidate(ci, false);
	bool otherKept = CanBeRival(ci, true) && CanBeRival(ci, false);
	ci.targetPlayer = true; ci.hasE = false;
	bool noE = CanBeCandidate(ci, true) || CanBeRival(ci, true);
	ci.hasE = true; ci.teammate = true;
	bool teammate = CanBeCandidate(ci, true) || CanBeRival(ci, true);
	ci.teammate = false; ci.npc = false;
	bool creature = CanBeCandidate(ci, true) || CanBeRival(ci, true);
	ci.npc = true; ci.alive = false;
	bool dead = CanBeCandidate(ci, true) || CanBeRival(ci, true);
	True("rival candidate: his target the player or a teammate; not another man (who is still kept for iDebugMake); not "
		"without an E line, a teammate, a creature or a dead man; with no enable parent bParented changes nothing",
		player && mate && !other && otherKept && !noE && !teammate && !creature && !dead);
	ci.alive = true; ci.parented = true;
	bool parentedOn = CanBeCandidate(ci, true) && CanBeRival(ci, true);
	bool parentedOff = CanBeCandidate(ci, false) || CanBeRival(ci, false);
	True("rival candidate (version 35): a man with an enable parent is one with bParented 1, and neither one nor kept with 0",
		parentedOn && !parentedOff);
	{
		static Candidate list[3];
		memset(list, 0, sizeof(list));
		Candidate c = {};
		for (unsigned i = 0; i < 3; i++) { c.ref = 0xF1 + i; c.t = 10.0 + i; CandidateNote(list, 3, c); }
		c.ref = 0xF2; c.t = 20.0;
		CandidateNote(list, 3, c);
		c.ref = 0xF9; c.t = 21.0;
		CandidateNote(list, 3, c);
		True("rival candidate: kept in his own place when noted again; a new one takes the oldest's place when all are full",
			CandidateCount(list, 3) == 3 && !CandidateFind(list, 3, 0xF1) && CandidateFind(list, 3, 0xF2)->t == 20.0 &&
			CandidateFind(list, 3, 0xF9) && !CandidateFind(list, 3, 0));
	}

	// getting away (item 4)
	{
		float eye[3] = { 0.f, 0.f, 0.f }, ahead[3] = { 0.f, 1000.f, 0.f }, side[3] = { 1000.f, 1000.f, 0.f },
			back[3] = { 0.f, -1000.f, 0.f }, right[3] = { 1000.f, 0.f, 0.f };
		True("rival view: ahead and 45 degrees off are in view; 90 degrees off and behind are out of view (75 degrees)",
			!OutOfView(eye, 0.f, ahead, 75.f) && !OutOfView(eye, 0.f, side, 75.f) && OutOfView(eye, 0.f, right, 75.f) &&
			OutOfView(eye, 0.f, back, 75.f) && !OutOfView(eye, 1.5708f, right, 75.f) && !OutOfView(eye, 0.f, eye, 75.f));
		float ten[3] = { 173.6f, 984.8f, 0.f };
		True("rival view: the heading wraps (looking at 350 degrees, a place at 10 degrees is in view)",
			!OutOfView(eye, 6.1087f, ten, 75.f));
		AwayIn a = { true, false, true, true, true, 2000.f };
		int quiet = AwayCheck(a, 1500.f, 6000.f);
		a.quiet = false;
		int loud = AwayCheck(a, 1500.f, 6000.f);
		a.quiet = true; a.outOfView = false;
		int seen = AwayCheck(a, 1500.f, 6000.f);
		a.outOfView = true; a.dist = 1400.f;
		int near_ = AwayCheck(a, 1500.f, 6000.f);
		a.dist = 6500.f; a.quiet = false; a.outOfView = false;
		int far_ = AwayCheck(a, 1500.f, 6000.f);
		a.dist = 100.f; a.sameSpace = false;
		int space = AwayCheck(a, 1500.f, 6000.f);
		a.inMemory = false;
		int gone = AwayCheck(a, 1500.f, 6000.f);
		a.inMemory = true; a.sameSpace = true; a.dead = true;
		int died = AwayCheck(a, 1500.f, 6000.f);
		True("rival away: out of memory, another space, beyond fAwayFar, or quiet, beyond fAwayNear and out of view",
			gone == kAwayGone && space == kAwaySpace && far_ == kAwayFar && quiet == kAwayQuiet);
		True("rival away: not yet while the fight is loud, while he is in view, or within fAwayNear; dead ends him",
			loud == kStay && seen == kStay && near_ == kStay && died == kAwayDead);
		True("rival put-away: another space, beyond fAwayFar or out of view, and no dialogue", PutAwayNow(false, 10.f, false, false,
			6000.f) && PutAwayNow(true, 7000.f, false, false, 6000.f) && PutAwayNow(true, 10.f, true, false, 6000.f) &&
			!PutAwayNow(true, 10.f, false, false, 6000.f) && !PutAwayNow(false, 10.f, true, true, 6000.f));
	}

	// slots, names, days (items 4 and 5)
	static Store st;
	StoreClear(st);
	Cfg c;
	{
		Candidate a = {};
		a.ref = 0x0012345; a.base = 0x001689CF; a.band = 0; a.sex = 0; a.health = 0.5f;
		a.pos[0] = 100.f; a.space = 0xDA726; a.interior = false;
		int slot = FreeSlot(st, c.max);
		int name = PickName(t, 0, 0, SeedOf(a.ref, 3.2), st, -1);
		bool firstName = name >= 0 && t.names[name].band == 0 && t.names[name].sex == 0;
		Escape(st.slots[slot], a, "jackal", t.names[name].text, 3.2, 50.0, 0xDA726, c);
		Slot& s = st.slots[slot];
		True("rival escape: a free slot; a name of his band and sex; hurt under 0.6; due 2 to 4 days on; the ground where he "
			"gave way; the original to put away", slot == 0 && firstName && s.state == kAway && s.hurt && s.dueDay >= 5.2 &&
			s.dueDay <= 7.2 && s.haveGround && s.ground[0] == 100.f && s.original == 0x0012345 && s.put == kPutPending &&
			s.dueReal == 0.0 && s.returns == 0);
		int second = PickName(t, 0, 0, SeedOf(0x999, 1.0), st, -1);
		True("rival name: a second jackal man gets the other man's name, not the one in use", second >= 0 &&
			_stricmp(t.names[second].text, s.name) != 0 && t.names[second].sex == 0);
		Escape(st.slots[1], a, "jackal", t.names[second].text, 3.2, 50.0, 0xDA726, c);
		int third = PickName(t, 0, 0, SeedOf(0x998, 1.0), st, -1);
		True("rival name: both men's names in use: a woman's name of his band that nobody has", third >= 0 &&
			!strcmp(t.names[third].text, "Vera"));
		Escape(st.slots[2], a, "jackal", "Vera", 3.2, 50.0, 0xDA726, c);
		int fourth = PickName(t, 0, 0, SeedOf(0x997, 1.0), st, -1);
		True("rival name: every name in use: one of his band and sex all the same; a band with no name: none", fourth >= 0 &&
			t.names[fourth].sex == 0 && t.names[fourth].band == 0 && PickName(t, 5, 0, 1u, st, -1) == -1);
		True("rival slots: iMax 3 reached: no free slot; iMax 4 gives the fourth", FreeSlot(st, 3) == -1 && FreeSlot(st, 4) == 3 &&
			ActiveRivals(st) == 3);
		SlotClear(st.slots[1]);
		SlotClear(st.slots[2]);
		True("rival slots: a freed slot is free again", FreeSlot(st, 3) == 1 && ActiveRivals(st) == 1);
		double due = s.dueDay;
		ReturnIn in = {};
		in.day = due - 0.01; in.lastReturnDay = -1e9; in.exterior = true; in.playerWorld = 0xDA726; in.quiet = true;
		True("rival due: not before his day, on it yes", !IsDue(s, due - 0.01, 60.0, c) && IsDue(s, due, 60.0, c));
		True("rival forgotten: fForgetDays (30) after the due day", !Forgotten(s, due + 30.0, 30.f) && Forgotten(s, due + 30.01, 30.f));
		Cfg dbg = c;
		dbg.debugReturnSeconds = 20.f;
		Slot d = s;
		d.dueReal = DueReal(50.0, 20.f);
		True("rival fDebugReturnSeconds: due that many real seconds after he got away, and the gap does not count",
			!IsDue(d, 0.0, 69.0, dbg) && IsDue(d, 0.0, 70.0, dbg) && ReturnWait(d, in, dbg) == kGo);
		in.day = due;
		in.lastReturnDay = due - 0.5;
		int gap = ReturnWait(s, in, c);
		in.lastReturnDay = due - 1.0;
		int go = ReturnWait(s, in, c);
		in.partyOut = true;
		int party = ReturnWait(s, in, c);
		in.partyOut = false; in.playerWorld = 0x13B308;
		int world = ReturnWait(s, in, c);
		in.playerWorld = 0xDA726; in.exterior = false;
		int inside = ReturnWait(s, in, c);
		in.exterior = true; in.quiet = false;
		int fight = ReturnWait(s, in, c);
		in.quiet = true; in.menu = true;
		int menu = ReturnWait(s, in, c);
		in.menu = false; in.controls = true;
		int controls = ReturnWait(s, in, c);
		in.controls = false;
		Cfg terr = c;
		terr.territory = 5000.f;
		in.playerPos[0] = 100.f + 6000.f;
		int far_ = ReturnWait(s, in, terr);
		in.playerPos[0] = 100.f + 4000.f;
		int near_ = ReturnWait(s, in, terr);
		True("rival return waits for: a party out, the gap (fGapDays 1), the worldspace, an interior, the fight, a menu, the "
			"controls, the territory", gap == kWaitGap && go == kGo && party == kWaitParty && world == kWaitWorld &&
			inside == kWaitWorld && fight == kWaitFight && menu == kWaitMenu && controls == kWaitControls &&
			far_ == kWaitTerritory && near_ == kGo);
		// a man who gave way in an interior: his worldspace and ground are the first exterior the player stands in
		Candidate inn = a;
		inn.interior = true; inn.homeSpace = 0;
		Escape(st.slots[1], inn, "jackal", "Dune", 3.2, 50.0, 0, c);
		Slot& u = st.slots[1];
		float out[3] = { 7.f, 8.f, 9.f };
		bool waits = !u.world && !u.haveGround && ReturnWait(u, in, c) == kWaitWorld;
		True("rival interior: no worldspace until the player stands in an exterior; then that one and that place",
			waits && NoteWorld(u, 0xDA726, out) && u.world == 0xDA726 && u.ground[0] == 7.f && !NoteWorld(u, 0x13B308, out) &&
			u.world == 0xDA726);
		// his home, when it lies in his worldspace, is his ground
		Candidate h = a;
		h.homeSpace = 0xDA726; h.home[0] = 555.f;
		Escape(st.slots[2], h, "jackal", "Rusty", 3.2, 50.0, 0xDA726, c);
		True("rival ground: his home when it lies in his worldspace", st.slots[2].ground[0] == 555.f);
		SlotClear(st.slots[1]);
		SlotClear(st.slots[2]);
		True("rival due day: two draws of one seed agree; the next return's draw differs", DueDay(1.0, 7u, 0, 2.f, 4.f) ==
			DueDay(1.0, 7u, 0, 2.f, 4.f) && DueDay(1.0, 7u, 1, 2.f, 4.f) != DueDay(1.0, 7u, 0, 2.f, 4.f));
	}

	// the trail and the point (item 6)
	{
		static Trail tr;
		TrailClear(tr);
		float p[3] = { 0.f, 0.f, 0.f };
		int added = 0;
		for (int i = 0; i < 100; i++) {   // 100 frames, 200 units each, northward: a point each 400 units
			p[1] = 200.f * float(i);
			added += TrailFrame(tr, p, 0xDA726, true, true) == kTrailAdded;
		}
		True("rival trail: a point each 400 units; 64 kept, the newest first", added == 50 && tr.count == 50 &&
			TrailAt(tr, 0)[1] == 19600.f && TrailAt(tr, 1)[1] == 19200.f);
		for (int i = 100; i < 200; i++) {
			p[1] = 200.f * float(i);
			TrailFrame(tr, p, 0xDA726, true, true);
		}
		True("rival trail: at most 64 points", tr.count == 64 && TrailAt(tr, 0)[1] == 39600.f && TrailAt(tr, 63)[1] ==
			39600.f - 63 * 400.f && !TrailAt(tr, 64));
		p[1] += 100.f;
		bool air = TrailFrame(tr, p, 0xDA726, true, false) == kTrailKept;
		// the player stands at the trail's head, looking north (the way he walked): the points behind him are out of view
		float look = 0.f;
		const float* head = TrailAt(tr, 0);
		float at[3] = { head[0], head[1] + 100.f, 0.f };
		int age = PickPoint(tr, at, look, 3500.f, 7000.f, 75.f);
		auto escortAt = [&](const Trail& trail, int from, int i, int want) {
			float out[3];
			EscortPlace(trail, from, i, at, 3500.f, 7000.f, out);
			return !memcmp(out, TrailAt(trail, want), sizeof(out));
		};
		bool between = age >= 0 && Dist(at, TrailAt(tr, age)) >= 3500.f && Dist(at, TrailAt(tr, age)) <= 7000.f && age == 9;
		True("rival point: the newest trail point between fSpawnMin and fSpawnMax and out of view; the escorts the older ones",
			air && between && escortAt(tr, age, 0, 10) && escortAt(tr, age, 2, 12));
		True("rival point: looking back along the trail, every point is in view: none", PickPoint(tr, at, 3.14159f, 3500.f, 7000.f,
			75.f) == -1);
		float far_[3] = { at[0], at[1] + 50000.f, 0.f };
		True("rival point: the whole trail farther than fSpawnMax: none", PickPoint(tr, far_, 0.f, 3500.f, 7000.f, 75.f) == -1);
		// version 47: five escorts on a trail with one, three and six points in range (the rival's is the first of them); the
		// player at the origin looks north, the trail lies south of him
		for (int points : { 1, 3, 6 }) {
			static Trail s;
			TrailClear(s);
			float q[3] = { 0.f, -(3600.f + 400.f * float(points - 1)), 0.f }, origin[3] = { 0.f, 0.f, 0.f };
			for (int i = 0; i < points; i++, q[1] += 400.f) TrailFrame(s, q, 0xDA726, true, true);
			bool ok = s.count == points && PickPoint(s, origin, 0.f, 3500.f, 7000.f, 75.f) == 0;
			for (int i = 0; i < 5; i++) {
				float out[3];
				EscortPlace(s, 0, i, origin, 3500.f, 7000.f, out);
				int own = i + 1 < points ? i + 1 : points - 1;            // his point, or the last one
				float side = i + 1 < points ? 0.f : 120.f * float(i + 2 - points);
				ok = ok && fabs(std::fabs(out[0]) - side) < 0.1f && fabs(out[1] + 3600.f + 400.f * float(own)) < 0.1f;
			}
			char what[120];
			sprintf_s(what, "rival point (version 47): five escorts, %d point(s) in range: one each, the rest 120 units apart at the "
				"last", points);
			True(what, ok);
		}
		{
			static Trail s;   // points at 6200, 6600, 7000 and 7400 units: the last is out of range
			TrailClear(s);
			float q[3] = { 0.f, -7400.f, 0.f }, origin[3] = { 0.f, 0.f, 0.f };
			for (int i = 0; i < 4; i++, q[1] += 400.f) TrailFrame(s, q, 0xDA726, true, true);
			bool ok = s.count == 4;
			float far1 = 0.f, x = 0.f;
			for (int i = 0; i < 5; i++) {
				float out[3];
				EscortPlace(s, 0, i, origin, 3500.f, 7000.f, out);
				float d = Dist(origin, out);
				far1 = d > far1 ? d : far1;
				if (i > 1) { ok = ok && std::fabs(out[0]) > x + 110.f; x = std::fabs(out[0]); }
			}
			True("rival point (version 47): nobody stands beyond fSpawnMax, also not to the side of a point that lies on it", ok &&
				far1 <= 7000.f);
		}
		p[1] += 2500.f;
		bool jump = TrailFrame(tr, p, 0xDA726, true, true) == kTrailEmptied && tr.count == 1;
		p[1] += 400.f;
		TrailFrame(tr, p, 0xDA726, true, true);
		bool space = TrailFrame(tr, p, 0x13B308, true, true) == kTrailEmptied && tr.count == 1 && tr.space == 0x13B308;
		bool inside = TrailFrame(tr, p, 0x1234, false, true) == kTrailEmptied && tr.count == 0;
		True("rival trail: emptied at a jump of more than 2000 units, a change of space and an interior", jump && space && inside);
	}

	// the party (item 7)
	{
		bool r1 = !t.weapons[PickWeapon(t, false, 1, 5u)].melee && t.weapons[PickWeapon(t, false, 1, 5u)].rank == 1;
		bool r2 = t.weapons[PickWeapon(t, false, 2, 5u)].rank == 2;
		bool r3 = t.weapons[PickWeapon(t, false, 3, 5u)].rank == 2;   // no gun of rank 3 is loaded: rank 2
		bool m1 = t.weapons[PickWeapon(t, true, 1, 5u)].melee && t.weapons[PickWeapon(t, true, 2, 5u)].rank == 1 &&
			t.weapons[PickWeapon(t, true, 3, 5u)].rank == 3;
		True("rival weapon: by his class and rank; a rank the table lacks takes the next lower one", r1 && r2 && r3 && m1);
		True("rival escorts (version 47): 2, 3, 3 by rank for a gang's band, 4, 5, 5 for a faction's", EscortsFor(1, false, c) == 2 &&
			EscortsFor(2, false, c) == 3 && EscortsFor(3, false, c) == 3 && EscortsFor(7, false, c) == 3 &&
			EscortsFor(1, true, c) == 4 && EscortsFor(2, true, c) == 5 && EscortsFor(3, true, c) == 5 && EscortsFor(7, true, c) == 5);
		unsigned e = PickEscortBase(t, 0, 0x001689CF, 9u, 1, 0);
		True("rival escort's base: of his band, not his own when the band has another; the band's only base all the same",
			e == 0x00000ABC && PickEscortBase(t, 1, 0x1B000801, 9u, 1, 0) == 0x1B000801 && PickEscortBase(t, 4, 0, 9u, 1, 0) == 0);
		int any = 0, hurt = 0;
		for (unsigned s = 0; s < 40; s++) {
			int l = PickLine(t, 1, false, s);
			any += l >= 0 && !t.lines[l].hurt;
			l = PickLine(t, 1, true, s);
			hurt += l >= 0 && t.lines[l].hurt;
		}
		True("rival line: of his rank; a hurt line only for a man who was hurt; none for a rank with no line", any == 40 &&
			hurt > 0 && hurt < 40 && t.lines[PickLine(t, 2, false, 1u)].rank == 2 && PickLine(t, 3, true, 1u) == -1);
	}

	// the texts
	{
		char w[32], out[kTextLen];
		WhenText(w, sizeof(w), 0.5);
		bool a = !strcmp(w, "not long ago");
		WhenText(w, sizeof(w), 1.2);
		bool b = !strcmp(w, "a day ago");
		WhenText(w, sizeof(w), 2.6);
		True("rival {when}: not long ago, a day ago, 3 days ago", a && b && !strcmp(w, "3 days ago"));
		FormatText(out, sizeof(out), t.texts[kTxtEscape], "Rusty", "Jackal", "");
		bool esc = !strcmp(out, "Rusty the Jackal got away.");
		FormatText(out, sizeof(out), t.texts[kTxtReturn], "Rusty", "Jackal", "a day ago");
		True("rival text: {name}, {kind} and {when} replaced; any other brace kept", esc && !strcmp(out,
			"Rusty is back (a day ago).") && (FormatText(out, sizeof(out), "{x} {name}", "A", "", ""), !strcmp(out, "{x} A")));
		True("rival text: return, return_party, return_again, return_again_party", ReturnTextKey(1, 0) == kTxtReturn &&
			ReturnTextKey(1, 1) == kTxtReturnParty && ReturnTextKey(2, 0) == kTxtReturnAgain &&
			ReturnTextKey(3, 3) == kTxtReturnAgainParty);
		FormatText(out, 8, "{name} is here", "Rusty", "", "");
		True("rival text: cut to the buffer", !strcmp(out, "Rusty i"));
	}

	// the hunt (item 8)
	{
		Slot s = {};
		s.state = kOut;
		PartyRun r;
		RunReset(r, 100.0);
		Member m[2] = { { true, true, false, 5000.f }, { true, true, false, 1000.f } };
		HuntOut o = HuntTick(r, s, m, 2, 100.0, c);
		bool first = o.travel[0] && !o.engage[0] && o.engage[1] && !o.travel[1] && !o.message && o.logLine;
		o = HuntTick(r, s, m, 2, 105.0, c);
		bool wait = !o.travel[0] && o.engage[1] && !o.logLine;
		o = HuntTick(r, s, m, 2, 109.0, c);
		bool none = !o.travel[0] && !o.engage[1];
		o = HuntTick(r, s, m, 2, 110.0, c);
		True("rival hunt (iApproach 1): TravelToRef beyond fEngage every 10 s; StartCombat within it at most once in 5 s; "
			"the log line every 10 s", first && wait && none && o.travel[0] && o.engage[1] && o.logLine);
		m[0].dist = 2000.f;
		o = HuntTick(r, s, m, 2, 111.0, c);
		bool msg = o.message && s.messageShown && !o.line;
		m[0].controller = true;
		m[0].dist = 1400.f;
		o = HuntTick(r, s, m, 2, 114.0, c);
		bool early = !o.message && !o.line && !o.engage[0] && !o.travel[0];
		o = HuntTick(r, s, m, 2, 115.0, c);
		bool line = o.line && s.lineShown;
		o = HuntTick(r, s, m, 2, 116.0, c);
		True("rival hunt: the message once, when he is within fEngage or fights; his line once, 4 s after it, when he fights "
			"within fTaunt; a man who fights gets no order", msg && early && line && !o.message && !o.line);
		Slot s2 = {};
		PartyRun r2;
		RunReset(r2, 0.0);
		Member far_[1] = { { true, true, true, 3000.f } };
		o = HuntTick(r2, s2, far_, 1, 1.0, c);
		bool ctl = o.message && !o.line;
		far_[0].dist = 1600.f;
		o = HuntTick(r2, s2, far_, 1, 9.0, c);
		True("rival hunt: a controller alone shows the message; the line waits until within fTaunt", ctl && !o.line);
		Cfg zero = c;
		zero.approach = 0;
		Slot s3 = {};
		PartyRun r3;
		RunReset(r3, 0.0);
		Member z[2] = { { true, true, false, 5000.f }, { false, false, false, 0.f } };
		o = HuntTick(r3, s3, z, 2, 1.0, zero);
		bool once = o.engage[0] && !o.travel[0] && !o.engage[1];
		o = HuntTick(r3, s3, z, 2, 7.0, zero);
		True("rival hunt (iApproach 0): StartCombat for each member at the first tick, no TravelToRef; a man not in memory gets "
			"nothing", once && !o.engage[0] && !o.travel[0]);
	}

	// version 35: a man with an enable parent (docs/feature-plan.md, F7, "Version 35, to build", step 1)
	{
		static Store vs;
		StoreClear(vs);
		Candidate a = {};
		a.ref = 0x0016A9A7; a.base = 0x001689CF; a.health = 1.f; a.space = 0xDA726; a.parent = 0x16020914;
		Escape(vs.slots[0], a, "jackal", "Gage", 3.0, 0.0, 0xDA726, c);
		Candidate b = a;
		b.ref = 0x0012346; b.parent = 0;
		Escape(vs.slots[1], b, "jackal", "Rusty", 3.0, 0.0, 0xDA726, c);
		const Slot& g = vs.slots[0];
		True("rival escape (version 35): with an enable parent the original stays (put 3) from the start; without one it is "
			"to be put away", g.state == kAway && g.original == 0x0016A9A7 && g.put == kPutStays && kPutStays == 3 &&
			vs.slots[1].put == kPutPending);
		bool found = StaysOriginal(vs, 0x0016A9A7) == 0 && StaysOriginal(vs, 0x0012346) == -1 && StaysOriginal(vs, 0) == -1 &&
			StaysOriginal(vs, 0x999) == -1;
		vs.slots[0].state = kOut;
		bool out = StaysOriginal(vs, 0x0016A9A7) == 0;
		vs.slots[0].state = kFree;
		bool freed = StaysOriginal(vs, 0x0016A9A7) == -1;
		vs.slots[0].state = kAway;
		True("rival staying original: found in a living record (away or out) whose original stays; not in a record to put "
			"away, a free one, for 0 or another reference", found && out && freed);
		bool ends = StayEnds(g, true, 1) && StayEnds(g, true, 2);
		bool not3 = !StayEnds(g, true, 3) && !StayEnds(g, true, 0) && !StayEnds(g, false, 2);
		vs.slots[0].state = kOut;
		bool afterReturn = !StayEnds(g, true, 2);
		vs.slots[0].state = kAway;
		bool pending = !StayEnds(vs.slots[1], true, 2);
		True("rival staying original: found with life state 1 or 2 while away, the record ends; not with 0 or 3, not out of "
			"memory, not after his return, not for an original to put away", ends && not3 && afterReturn && pending);
		True("rival staying originals counted for the load's line", StayingCount(vs) == 1);
		// a record that version 34 packed: put 3 was its "refused"; the layout is the same, so these bytes are its bytes
		static unsigned char buf[2048];
		size_t n = Pack(vs, buf, sizeof(buf));
		bool put3 = n == kRecordBytes;
		const size_t putAt = 4 + 1 + kNameLen + 4 + kBandLen + 1 + 1 + 1 + 4 + 4 + 8 + 8 + 4 + 12 + 1 + 4;
		put3 = put3 && buf[putAt] == 3 && buf[kSlotBytes + putAt] == 1;
		static Store back;
		UnpackOut u = Unpack(back, buf, n, kRecordVersion, nullptr, nullptr);
		True("rival record (version 35; version 2 since version 47): a record with put 3 unpacks as a staying original",
			kRecordVersion == 2 && put3 && u.ok && u.rivals == 2 && back.slots[0].put == kPutStays &&
			back.slots[0].original == 0x0016A9A7 && StaysOriginal(back, 0x0016A9A7) == 0 && StayingCount(back) == 1);
		buf[putAt] = 4;
		UnpackOut held = Unpack(back, buf, n, kRecordVersion, nullptr, nullptr);
		True("rival record (version 49): put 4 unpacks as an original held away, in both counts", held.ok && held.rivals == 2 &&
			back.slots[0].put == kPutHeld && StayingCount(back) == 1 && HeldCount(back) == 1 && HeldCount(vs) == 0);
		buf[putAt] = 5;
		UnpackOut bad = Unpack(back, buf, n, kRecordVersion, nullptr, nullptr);
		True("rival record: a put state above 4 is not understood", !bad.ok);
	}

	// version 49: the original with an enable parent put away and held away (F13, "Version 49, to build", step 3)
	{
		static Store vs;
		StoreClear(vs);
		Candidate a = {};
		a.ref = 0x000FF565; a.base = 0x001689CF; a.health = 1.f; a.space = 0x148C05; a.parent = 0x16086754;
		Escape(vs.slots[0], a, "fiend", "Hex", 3.0, 0.0, 0x148C05, c, true);
		Candidate b = a;
		b.ref = 0x0012346; b.parent = 0;
		Escape(vs.slots[1], b, "fiend", "Rusty", 3.0, 0.0, 0xDA726, c, true);
		Slot& g = vs.slots[0];
		bool pending = g.put == kPutPending && vs.slots[1].put == kPutPending && StaysOriginal(vs, a.ref) == -1;
		Escape(vs.slots[2], a, "fiend", "Old", 3.0, 0.0, 0x148C05, c);
		True("rival escape (version 49): with the key on an original with an enable parent is to be put away; without it it "
			"stays (put 3)", pending && vs.slots[2].put == kPutStays && !c.parentedAway && !c.parentWorld && kPutHeld == 4);
		SlotClear(vs.slots[2]);
		g.put = kPutHeld;
		bool away = StaysOriginal(vs, a.ref) == 0 && StayEnds(g, true, 1) && StayEnds(g, true, 2) && !StayEnds(g, true, 0) &&
			!StayEnds(g, false, 2) && StayingCount(vs) == 1 && HeldCount(vs) == 1;
		g.state = kOut;
		bool out = StaysOriginal(vs, a.ref) == 0 && !StayEnds(g, true, 1);
		True("rival held original: found, counted and ended like one that stays; not ended while his party is out", away && out);
		g.partyCount = 2; g.party[0] = 0xFF000070; g.party[1] = 0xFF000071; g.returns = 1;
		Withdraw(g, vs, 6.0, 0.0, c);
		bool kept = g.state == kAway && g.original == 0x000FF565 && g.put == kPutHeld && vs.leftCount == 2 && g.returns == 0;
		g.state = kOut; g.partyCount = 1; g.party[0] = 0xFF000072;
		AwayAgain(g, vs, 7.0, 0.0, c);
		True("rival held original: kept when the party is called off; when the rival gets away again his own reference takes its "
			"place", kept && g.original == 0xFF000072 && g.put == kPutPending);
		Hold h = {};
		bool five = true;
		for (int k = 0; k < 5; k++) five = five && HoldPut(h, a.ref, 100.0 * k);
		bool sixth = HoldPut(h, a.ref, 600.0);
		bool later = HoldPut(h, a.ref, 600.5) && !HoldPut(h, a.ref, 700.0) && HoldPut(h, a.ref, 700.5);
		True("rival hold: five put-aways of one original in 600 s, the sixth is refused; after 600 s from the first there is room "
			"for one again", five && !sixth && later);
		True("rival hold: another original starts a count of his own", HoldPut(h, b.ref, 701.0) && h.puts == 1 && h.ref == b.ref);
		Parents up = { 0x148C05, { 0xDA726, 0xDA727, 0xDA728, 0xDA729 }, 4 };
		Slot w = {};
		w.state = kAway; w.world = 0x148C05;
		ReturnIn in = {};
		in.day = 9.0; in.lastReturnDay = -1e9; in.exterior = true; in.quiet = true; in.playerWorld = 0xDA726;
		bool off = ReturnWait(w, in, c) == kWaitWorld;
		in.parents = &up;
		bool parent = ReturnWait(w, in, c) == kGo;
		in.playerWorld = 0xDA729;
		bool fourth = ReturnWait(w, in, c) == kGo;
		in.playerWorld = 0x148C05;
		bool own = ReturnWait(w, in, c) == kGo;
		in.playerWorld = 0x13B308;
		bool elsewhere = ReturnWait(w, in, c) == kWaitWorld;
		in.playerWorld = 0xDA726; in.exterior = false;
		bool inside = ReturnWait(w, in, c) == kWaitWorld;
		True("rival return (version 49): in his worldspace or one of its parents, up to four; not in another one, not in an "
			"interior; without the parents' list only in his own", off && parent && fourth && own && elsewhere && inside);
		Parents none = { 0xDA726, {}, 0 };
		True("rival return (version 49): a man of the Mojave does not return in the yard, its child; another worldspace's list "
			"does not count", !WorldFits(0xDA726, 0x148C05, &none) && !WorldFits(0xDA726, 0xDA727, &up) && !WorldFits(0, 0, &up));
	}

	// the ends (item 9)
	{
		StoreClear(st);
		Slot& s = st.slots[0];
		s.state = kOut; s.returns = 1; s.seed = 3u; strcpy_s(s.name, "Rusty");
		s.party[0] = 0xFF000010; s.party[1] = 0xFF000011; s.party[2] = 0xFF000012; s.partyCount = 3;
		s.messageShown = s.lineShown = true;
		int member = -1;
		True("rival party: a member is found in his slot", SlotOfMember(st, 0xFF000011, member) == 0 && member == 1 &&
			SlotOfMember(st, 0xABC, member) == -1 && PartyOut(st));
		AwayAgain(s, st, 10.0, 0.0, c);
		True("rival away again: away with a new due day, `returns` kept, his reference to put away, the escorts left over",
			s.state == kAway && s.returns == 1 && s.dueDay >= 12.0 && s.dueDay <= 14.0 && s.original == 0xFF000010 &&
			s.put == kPutPending && st.leftCount == 2 && st.left[0] == 0xFF000011 && !s.messageShown && s.partyCount == 0 &&
			!PartyOut(st));
		s.state = kOut; s.returns = 3; s.party[0] = 0xFF000020; s.partyCount = 1;
		Slot& s2 = st.slots[1];
		s2.state = kOut; s2.returns = 2; s2.party[0] = 0xFF000030; s2.partyCount = 1;
		unsigned refs[4];
		int n = LastStandRefs(st, 3, refs, 4);
		True("rival last stand: only the rival (not his escorts) of rank iRankMax or more", n == 1 && refs[0] == 0xFF000020 &&
			LastStandRefs(st, 2, refs, 4) == 2);
		s.party[1] = 0xFF000021; s.partyCount = 2;
		RivalDied(s, st);
		True("rival dead: the record ends; his escorts are left over", s.state == kFree && st.leftCount == 3 &&
			st.left[2] == 0xFF000021);
		s2.party[1] = 0xFF000031; s2.partyCount = 2;
		PartyRun r;
		RunReset(r, 0.0);
		bool a = !LostTick(r, true, 10.0, 180.f) && !LostTick(r, true, 189.0, 180.f);
		bool b = !LostTick(r, false, 190.0, 180.f) && !LostTick(r, true, 200.0, 180.f) && LostTick(r, true, 380.0, 180.f);
		Withdraw(s2, st, 20.0, 0.0, c);
		True("rival lost: fLostTime without a break; then withdrawn: `returns` back by one, due after fRetryDays, every member "
			"left over", a && b && s2.state == kAway && s2.returns == 1 && s2.dueDay == 20.5 && st.leftCount == 5 &&
			s2.original == 0 && s2.put == kPutNone);
		Retry(s2, 30.0, 0.0, c);
		True("rival failed return: due again after fRetryDays", s2.dueDay == 30.5);
		{
			// version 35: the original stays; AwayAgain and Withdraw overwrite `original` and `put` as before
			static Store vs;
			StoreClear(vs);
			Slot& v = vs.slots[1];
			v.state = kOut; v.original = 0x0016A9A7; v.put = kPutStays; v.party[0] = 0xFF000060; v.partyCount = 1;
			AwayAgain(v, vs, 5.0, 0.0, c);
			bool again = v.original == 0xFF000060 && v.put == kPutPending;
			v.state = kOut; v.original = 0x0016A9A7; v.put = kPutStays; v.party[0] = 0xFF000061; v.partyCount = 1;
			Withdraw(v, vs, 6.0, 0.0, c);
			True("rival (version 35): away again and withdrawn overwrite a staying original as before", again &&
				v.original == 0 && v.put == kPutNone);
		}
		for (unsigned i = 0; i < 22; i++) LeftAdd(st, 0xFF000100 + i);
		True("rival leftovers: at most 24, the oldest dropped; a ref already there not twice; a ref removed",
			st.leftCount == 24 && st.left[0] == 0xFF000030 && !LeftAdd(st, 0xFF000100) && LeftRemove(st, 0xFF000105) &&
			st.leftCount == 23 && !LeftRemove(st, 0xFF000105));
		True("rival leftovers: not in memory waits; found dead dropped; found alive put away when quiet and away from the "
			"player's eye; in view and near waits", LeftCheck(false, false, true, true, 10.f, false, 6000.f) == kLeftWait &&
			LeftCheck(true, true, false, true, 10.f, false, 6000.f) == kLeftDrop &&
			LeftCheck(true, false, true, true, 10.f, true, 6000.f) == kLeftPutAway &&
			LeftCheck(true, false, true, false, 10.f, false, 6000.f) == kLeftPutAway &&
			LeftCheck(true, false, false, true, 10.f, true, 6000.f) == kLeftWait &&
			LeftCheck(true, false, true, true, 10.f, false, 6000.f) == kLeftWait);
	}

	// the record (item 12)
	{
		StoreClear(st);
		Candidate a = {};
		a.ref = 0x0012345; a.base = 0x1B000801; a.health = 0.9f; a.pos[1] = 7.f;
		Escape(st.slots[2], a, "fiend", "Needle", 4.0, 0.0, 0x1B000ABC, c);
		st.slots[2].returns = 2;
		Escape(st.slots[5], a, "fiend", "Gone", 4.0, 0.0, 0, c);
		st.slots[5].base = 0x22000001;   // a plugin that is not loaded at the next load
		st.slots[3].state = kOut; st.slots[3].base = 0x001689CF; strcpy_s(st.slots[3].name, "Rusty");
		st.slots[3].party[0] = 0xFF000040; st.slots[3].party[1] = 0x22000002; st.slots[3].party[2] = 0xFF000042;
		st.slots[3].partyCount = 3;
		st.lastReturnDay = 3.5;
		LeftAdd(st, 0xFF000050);
		LeftAdd(st, 0x22000003);
		static unsigned char buf[4096];
		size_t n = Pack(st, buf, sizeof(buf));
		True("rival record: packed to its fixed size; a buffer too small gives 0", n == kRecordBytes &&
			Pack(st, buf, kRecordBytes - 1) == 0);
		// at the next load the save's index 0x1B is 0x1C now; 0x22 is not loaded
		auto resolve = [](unsigned id, unsigned* out, void*) -> bool {
			unsigned top = id >> 24;
			if (top == 0xFF || top == 0) { *out = id; return true; }
			if (top == 0x1B) { *out = (0x1Cu << 24) | (id & 0xFFFFFF); return true; }
			return false;
		};
		static Store back;
		UnpackOut u = Unpack(back, buf, n, 2, resolve, nullptr);
		const Slot& b2 = back.slots[2];
		True("rival record: unpacked with the load order's indexes; a rival whose base does not resolve dropped; a reference "
			"that does not resolve left out", u.ok && u.rivals == 2 && u.dropped == 1 && back.slots[5].state == kFree &&
			b2.state == kAway && b2.base == 0x1C000801 && b2.world == 0x1C000ABC && b2.returns == 2 && !strcmp(b2.name, "Needle") &&
			b2.dueDay == st.slots[2].dueDay && b2.original == 0x0012345 && b2.put == kPutPending && back.lastReturnDay == 3.5 &&
			back.slots[3].partyCount == 2 && back.slots[3].party[1] == 0xFF000042 && back.leftCount == 1 &&
			back.left[0] == 0xFF000050 && u.lostRefs == 2);		static Store same;
		UnpackOut v = Unpack(same, buf, n, 2, nullptr, nullptr);
		const Slot &x = same.slots[2], &y = st.slots[2];
		True("rival record: without a resolver every field comes back as packed", v.ok && v.rivals == 3 &&
			x.state == y.state && !strcmp(x.name, y.name) && x.base == y.base && !strcmp(x.band, y.band) && x.sex == y.sex &&
			x.melee == y.melee && x.hurt == y.hurt && x.returns == y.returns && x.seed == y.seed && x.awayDay == y.awayDay &&
			x.dueDay == y.dueDay && x.world == y.world && !memcmp(x.ground, y.ground, sizeof(x.ground)) &&
			x.haveGround == y.haveGround && x.original == y.original && x.put == y.put && x.partyCount == y.partyCount &&
			same.slots[3].partyCount == 3 && same.slots[3].party[1] == 0x22000002 && same.leftCount == 2);
		UnpackOut w = Unpack(same, buf, n, 3, resolve, nullptr);
		bool emptied = ActiveRivals(same) == 0 && same.leftCount == 0;
		UnpackOut sh = Unpack(same, buf, n - 1, 2, resolve, nullptr);
		True("rival record: a wrong version or a short record gives an empty store", !w.ok && emptied && !sh.ok &&
			ActiveRivals(same) == 0);

		// version 47: a version 1 record (4 party references per slot, 16 leftovers), made from the version 2 bytes by cutting
		// the two places of each slot and the eight leftovers it did not have; every place it had is filled
		StoreClear(st);
		for (int i = 0; i < kSlots; i++) {
			Slot& s = st.slots[i];
			Escape(s, a, "fiend", "Needle", 4.0 + i, 0.0, 0x1B000ABC, c);
			if (i % 2) {
				s.state = kOut;
				s.partyCount = 4;
				for (unsigned k = 0; k < 4; k++) s.party[k] = 0xFF001000 + 16u * unsigned(i) + k;
				s.messageShown = true;
				s.lineShown = i == 3;
				s.returns = i;
			}
		}
		st.lastReturnDay = 11.25;
		for (unsigned k = 0; k < 16; k++) LeftAdd(st, 0xFF002000 + k);
		n = Pack(st, buf, sizeof(buf));
		static unsigned char v1[4096];
		size_t n1 = 4;
		memcpy(v1, buf, 4);
		const size_t cut = kSlotBytes - 2 - 8;   // the slot up to its fifth party reference
		for (int i = 0; i < kSlots; i++) {
			const unsigned char* from = buf + 4 + size_t(i) * kSlotBytes;
			memcpy(v1 + n1, from, cut);
			memcpy(v1 + n1 + cut, from + kSlotBytes - 2, 2);
			n1 += cut + 2;
		}
		memcpy(v1 + n1, buf + 4 + size_t(kSlots) * kSlotBytes, 8 + 4 + 4 * 16);
		n1 += 8 + 4 + 4 * 16;
		UnpackOut old = Unpack(same, v1, n1, 1, nullptr, nullptr);
		static unsigned char again[4096];
		size_t n2 = Pack(same, again, sizeof(again));
		True("rival record (version 47): a version 1 record of its old size (984 bytes) is read, and written back as version 2 it "
			"keeps every field", n1 == 984 && old.ok && old.rivals == kSlots && old.leftovers == 16 && n2 == n &&
			!memcmp(again, buf, n));
		True("rival record (version 47): version 1's bytes are not read as version 2, nor version 2's as version 1",
			!Unpack(same, v1, n1, 2, nullptr, nullptr).ok && !Unpack(same, buf, n, 1, nullptr, nullptr).ok);
	}
	FreeTable(t);

	// what turns the part off (item 10): each cause alone, the first in the design's order when several hold
	// (version 38: seven causes; the form lookup's bytes are none of them)
	{
		ReadyIn all = { true, 3u, true, true, true, true, true };
		const char* none = ReadyWhy(all);
		int named = 0;
		for (int k = 0; k < 7; k++) {
			ReadyIn r = all;
			switch (k) {
			case 0: r.console = false; break;
			case 1: r.consoleVersion = 2; break;
			case 2: r.script = false; break;
			case 3: r.serialization = false; break;
			case 4: r.spawnCompiled = false; break;
			case 5: r.table = false; break;
			case 6: r.lookupPlayer = false; break;
			}
			named += ReadyWhy(r) != nullptr ? 1 : 0;
		}
		ReadyIn two = all;
		two.script = false;
		two.table = false;
		True("rival OFF: every part there gives none; each of the seven causes alone is named; of two the first",
			!none && named == 7 && !strcmp(ReadyWhy(two), "the script interface is missing"));
	}
	// version 38: the form lookup's first 16 bytes named for the log: lab's run, the engine's own, anything else other
	{
		const unsigned char lab[16] = { 0x3E, 0x8B, 0x0D, 0xC0, 0x54, 0x1C, 0x01, 0x8B, 0x44, 0x24, 0x04, 0x33, 0xD2, 0xF7,
			0x71, 0x04 };
		const unsigned char engine[16] = { 0x55, 0x8B, 0xEC, 0x51, 0xC7, 0x45, 0xFC, 0x00, 0x00, 0x00, 0x00, 0x83, 0x3D,
			0xC0, 0x54, 0x1C };
		unsigned char hooked[16];
		memcpy(hooked, engine, 16);
		hooked[0] = 0xE9;                // a jump written over the first byte
		unsigned char lastOff[16];
		memcpy(lastOff, lab, 16);
		lastOff[15] = 0x00;              // the 16th byte counts
		True("rival: the form lookup's bytes: lab's run, the engine's own, a jump over the first byte and lab's run with "
			"the 16th byte changed are named lab, engine's own, other, other",
			!strcmp(LookupKind(lab, lab, engine), "as read in lab (Stewie's Tweaks' inline)") &&
			!strcmp(LookupKind(engine, lab, engine), "the engine's own") && !strcmp(LookupKind(hooked, lab, engine), "other") &&
			!strcmp(LookupKind(lastOff, lab, engine), "other"));
	}

	// the keys (item 13)
	{
		static cfg::Ini ini, none;
		const char* text7 = "[Rival]\nbOn = 1\nbLog = 1\niMax = 12\niRankMax = 2\nfReturnDaysMin = 0.1\nfReturnDaysMax = 0.2\n"
			"fRetryDays = 0.05\nfForgetDays = 3\nfGapDays = 0\nfTerritory = 9000\nfCandidateTime = 60\nfAwayQuiet = 10\n"
			"fAwayNear = 1000\nfAwayFar = 5000\nfViewAngle = 60\nfSpawnMin = 3000\nfSpawnMax = 6000\nfClearRadius = 0\n"
			"iEscorts1 = 0\niEscorts2 = 5\niEscorts3 = 2\nfPartyOrder = 900\niApproach = 0\nfEngage = 2000\nfTaunt = 1000\n"
			"fLostTime = 60\nfLostDistance = 12000\nbNoteEscape = 0\nfMessageSeconds = 3\nfDebugReturnSeconds = 20\niDebugMake = 2\n"
			"bParented = 0\niEscortsFaction1 = 3\niEscortsFaction2 = 9\niEscortsFaction3 = 0\nbOnSight = 1\n"
			"bParentedAway = 1\nbParentWorld = 1\n";
		ini.Parse(text7, strlen(text7));
		none.Parse("", 0);
		const rival::Cfg v = cfg::Load(ini).rival, d = cfg::Load(none).rival;
		True("[Rival] read: every key; iMax 12 reads as 8, iEscortsFaction2 9 as 5", v.on && v.log && v.max == 8 && v.rankMax == 2 &&
			fabs(v.returnDaysMin - 0.1f) < 1e-6f && fabs(v.returnDaysMax - 0.2f) < 1e-6f && fabs(v.retryDays - 0.05f) < 1e-6f &&
			v.forgetDays == 3.f && v.gapDays == 0.f && v.territory == 9000.f && v.candidateTime == 60.f && v.awayQuiet == 10.f &&
			v.awayNear == 1000.f && v.awayFar == 5000.f && v.viewAngle == 60.f && v.spawnMin == 3000.f && v.spawnMax == 6000.f &&
			v.clearRadius == 0.f && v.escorts[0] == 0 && v.escorts[1] == 5 && v.escorts[2] == 2 &&
			v.escortsFaction[0] == 3 && v.escortsFaction[1] == 5 && v.escortsFaction[2] == 0 && v.onSight && v.partyOrder == 900.f &&
			v.approach == 0 && v.engage == 2000.f && v.taunt == 1000.f && v.lostTime == 60.f && v.lostDistance == 12000.f &&
			!v.noteEscape && v.messageSeconds == 3.f && v.debugReturnSeconds == 20.f && v.debugMake == 2 && !v.parented &&
			v.parentedAway && v.parentWorld);
		True("[Rival] without the section: the design's values, off", !d.on && !d.log && d.max == 3 && d.rankMax == 3 &&
			d.returnDaysMin == 2.f && d.returnDaysMax == 4.f && d.retryDays == 0.5f && d.forgetDays == 30.f && d.gapDays == 1.f &&
			d.territory == 0.f && d.candidateTime == 600.f && d.awayQuiet == 30.f && d.awayNear == 1500.f && d.awayFar == 6000.f &&
			d.viewAngle == 75.f && d.spawnMin == 3500.f && d.spawnMax == 7000.f && d.clearRadius == 3000.f && d.escorts[0] == 2 &&
			d.escorts[1] == 3 && d.escorts[2] == 3 && d.escortsFaction[0] == 4 && d.escortsFaction[1] == 5 &&
			d.escortsFaction[2] == 5 && !d.onSight && d.partyOrder == 1800.f && d.approach == 1 && d.engage == 2200.f &&
			d.taunt == 1500.f && d.lostTime == 180.f && d.lostDistance == 15000.f && d.noteEscape && d.messageSeconds == 5.f &&
			d.debugReturnSeconds == 0.f && d.debugMake == 0 && d.parented && !d.parentedAway && !d.parentWorld);
		static cfg::Ini make3, make4;   // version 40: iDebugMake 3 starts an escape; above 3 reads as 3
		make3.Parse("[Rival]\niDebugMake = 3\n", strlen("[Rival]\niDebugMake = 3\n"));
		make4.Parse("[Rival]\niDebugMake = 7\n", strlen("[Rival]\niDebugMake = 7\n"));
		True("[Rival] iDebugMake (version 40): 3 is read; 7 reads as 3", cfg::Load(make3).rival.debugMake == 3 &&
			cfg::Load(make4).rival.debugMake == 3);
		FILE* file = nullptr;
		fopen_s(&file, "NVCombat.ini", "rb");
		if (file) {
			static char buf[65536];
			size_t len = fread(buf, 1, sizeof(buf), file);
			fclose(file);
			static cfg::Ini shipped;
			bool ok = len < sizeof(buf) && shipped.Parse(buf, len);
			float last = -1.f;
			const rival::Cfg s = cfg::Load(shipped).rival;
			True("the settings file (version 35) has [Rival] with bOn 0, bParented 1 and the design's values, the last key read "
				"within the reader's 256 keys", ok && shipped.Find("Rival", "bParented", last) && last == 1.f && !s.on && !s.log &&
				s.max == d.max && s.spawnMin == d.spawnMin && s.partyOrder == d.partyOrder && !memcmp(s.escorts, d.escorts, sizeof(s.escorts)) &&
				!memcmp(s.escortsFaction, d.escortsFaction, sizeof(s.escortsFaction)) && shipped.Find("Rival", "bOnSight", last) &&
				last == 0.f && !s.onSight && shipped.Find("Rival", "bParentedAway", last) && last == 0.f &&
				shipped.Find("Rival", "bParentWorld", last) && last == 0.f && !s.parentedAway && !s.parentWorld &&
				s.messageSeconds == d.messageSeconds && s.noteEscape && s.parented);
			char notes[512];
			True("the settings file still writes no note (version 34)", cfg::DesignNotes(shipped, notes, sizeof(notes)) == 0);
		}
		else True("plugin\\NVCombat.ini opens (version 34)", false);
	}
}

int main() {
	// "Transition": fInTime 0.154 s gives 5.63 frames 10 to 90 %, fOutTime 0.275 s gives 10.04.
	Near("aim in, 10-90 % at 60 fps, frames", Time1090(true, 0.154f, 60.0), 5.63, 0.15);
	Near("aim out, 10-90 % at 60 fps, frames", Time1090(false, 0.275f, 60.0), 10.04, 0.15);
	// "Frame rate": the same times in seconds at 120 fps, within one recorded frame.
	Near("aim in at 120 fps, in 60 fps frames", Time1090(true, 0.154f, 120.0), 5.63, 0.15);
	Near("aim out at 120 fps, in 60 fps frames", Time1090(false, 0.275f, 120.0), 10.04, 0.15);

	// "Transition": released halfway, u turns back from where it is; the way back takes u * fOutTime.
	{
		float u = 0.f;
		for (int i = 0; i < 4; i++) u = cam::StepAim(u, true, 1.f / 60.f, 0.154f, 0.275f);
		float reached = u;
		int frames = 0;
		while (u > 0.f && frames < 1000) { u = cam::StepAim(u, false, 1.f / 60.f, 0.154f, 0.275f); frames++; }
		Near("way back after 4 frames of aim, frames", frames, ceil(reached * 0.275 * 60.0), 0.01);
		True("no time passes while dt is zero", cam::StepAim(0.5f, true, 0.f, 0.154f, 0.275f) == 0.5f);
	}

	// "FOV": aim FOV for rest 65 and Z 1.41 / 1.78, as the engine's number.
	Near("aim FOV pistol", cam::AimFov(65.f, 1.41f, 1.f), 48.63, 0.01);
	Near("aim FOV rifle", cam::AimFov(65.f, 1.78f, 1.f), 39.39, 0.01);
	Near("aim FOV at a = 0 is the rest FOV", cam::AimFov(65.f, 1.78f, 0.f), 65.0, 0.001);
	{
		// the zoom grows geometrically with a: half way is the square root of Z
		double half = tan(65.0 / 2 * cam::kPi / 180) / tan(cam::AimFov(65.f, 1.78f, 0.5f) / 2 * cam::kPi / 180);
		Near("zoom at a = 0.5", half, sqrt(1.78), 0.001);
	}
	// "FOV": outside aim the engine's value keeps its ratio; the engine's pistol zoom 65 at 75 becomes 56.33.
	Near("rest-scaled engine value", cam::RestScaled(65.f, 65.f, 75.f), 56.333, 0.001);
	Near("rest-scaled player FOV", cam::RestScaled(75.f, 65.f, 75.f), 65.0, 0.0001);

	// "Position": forward move from b; zero once the engine's camera is closer than the aim distance.
	Near("advance, full aim, b 215, distance 54", cam::Advance(1.f, 215.f, 54.f), 161.0, 0.0001);
	Near("advance, half weight", cam::Advance(0.5f, 215.f, 54.f), 80.5, 0.0001);
	Near("advance with a wall behind (b 40)", cam::Advance(1.f, 40.f, 54.f), 0.0, 0.0);
	Near("advance with the camera in front of the eye", cam::Advance(1.f, -10.f, 54.f), 0.0, 0.0);

	// weapon classes (eWeaponType)
	True("types 3, 4 are pistols", cam::ClassOf(3) == cam::kClass_Pistol && cam::ClassOf(4) == cam::kClass_Pistol);
	True("types 5 to 9 are rifles", cam::ClassOf(5) == cam::kClass_Rifle && cam::ClassOf(9) == cam::kClass_Rifle);
	True("melee, thrown and unknown types have no aim camera", cam::ClassOf(0) == cam::kClass_None &&
		cam::ClassOf(2) == cam::kClass_None && cam::ClassOf(10) == cam::kClass_None && cam::ClassOf(-1) == cam::kClass_None);

	// first / third person FOV weight: 0.2 s at 60 fps is 12 frames; a cut jumps
	{
		float v = 0.f;
		int frames = 0;
		while (v < 1.f && frames < 100) { v = cam::StepView(v, 1.f, 1.f / 60.f, 0.2f, false); frames++; }
		Near("view fade, frames", frames, 12, 1.0);
		True("view weight jumps on a cut", cam::StepView(0.3f, 0.f, 1.f / 60.f, 0.2f, true) == 0.f);
	}

	// the same weight during the engine's move between the views: the camera's travel over the chase distance
	Near("travel weight half way", cam::TravelWeight(107.5f, 215.f), 0.5, 0.0001);
	Near("travel weight at the chase distance", cam::TravelWeight(215.f, 215.f), 1.0, 0.0);
	Near("travel weight past the chase distance", cam::TravelWeight(260.f, 215.f), 1.0, 0.0);
	Near("travel weight with the camera in front of the eye", cam::TravelWeight(-3.74f, 215.f), 0.0, 0.0);
	Near("travel weight without a chase distance", cam::TravelWeight(50.f, 0.f), 0.0, 0.0);

	// heading is clockwise from +y: facing east (pi / 2), "forward" is +x and "right" is -y
	{
		float fwd[3] = { 0.f, 10.f, 120.f }, w[3], back[3];
		cam::LocalToWorld(fwd, cam::kPi / 2, w);
		Near("local forward at heading 90, world x", w[0], 10.0, 0.0001);
		Near("local forward at heading 90, world y", w[1], 0.0, 0.0001);
		float right[3] = { 10.f, 0.f, 0.f };
		cam::LocalToWorld(right, cam::kPi / 2, w);
		Near("local right at heading 90, world y", w[1], -10.0, 0.0001);
		float any[3] = { 3.f, -7.f, 119.6f };
		cam::LocalToWorld(any, 1.234f, w);
		cam::WorldToLocal(w, 1.234f, back);
		Near("world to local undoes local to world (x)", back[0], 3.0, 0.0001);
		Near("world to local undoes local to world (y)", back[1], -7.0, 0.0001);
	}

	// INI reader
	{
		const char* text =
			"; comment\r\n"
			"[Camera]\r\n"
			"bEnable = 1\r\n"
			"fRestSide=40.5 ; tuned\r\n"
			"fRestDistance = 9999\r\n"
			"[aim]\r\n"
			"BENABLE=1\r\n"
			"fDistance = 80\r\n"
			"fInTime = abc\r\n"
			"[Debug]\r\n"
			"iProbeWrite = 2\r\n";
		static cfg::Ini ini;
		True("INI with sections parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("bool read", s.camEnable && s.aimEnable && !s.log);
		Near("value with a comment after it", s.restSide, 40.5, 0.0001);
		Near("value above the hard limit is clamped", s.restDistance, 600.0, 0.0001);
		Near("missing key keeps the start value", s.restHeight, -15.0, 0.0001);
		Near("value that is not a number keeps the start value", s.inTime, 0.154, 0.0001);
		True("int read", s.probeWrite == 2);
		char notes[512];
		int n = cfg::DesignNotes(ini, notes, sizeof(notes));
		True("two values outside the design range are reported", n == 2 && strstr(notes, "fRestDistance") &&
			strstr(notes, "fDistance"));
		static cfg::Ini empty;
		True("text without a section is refused", !empty.Parse("bEnable = 1\n", 12));
		cfg::Settings d;
		True("built-in values: both layers off", !d.camEnable && !d.aimEnable && !d.probeFov && d.probeWrite == 0);
		True("built-in values: movement off, start speeds 119 and 266", !d.moveEnable && !d.logMove && d.moveActors == 1 &&
			d.walkSpeed == 119.f && d.runSpeed == 266.f && d.weaponPenalty == 1);
		True("a missing [Move] section leaves the layer off", !s.moveEnable && s.walkSpeed == 119.f);
		const char* move =
			"[Move]\nbEnable = 1\niActors = 0\nfWalkSpeed = 110\nfRunSpeed = 99999\niWeaponPenalty = 7\n"
			"[Debug]\nbLogMove = 1\n";
		static cfg::Ini mini;
		True("INI with [Move] parses", mini.Parse(move, strlen(move)));
		cfg::Settings m = cfg::Load(mini);
		True("[Move] read", m.moveEnable && m.moveActors == 0 && m.logMove);
		Near("[Move] fWalkSpeed", m.walkSpeed, 110.0, 0.0001);
		Near("[Move] fRunSpeed above the hard limit is clamped", m.runSpeed, 2000.0, 0.0001);
		True("[Move] iWeaponPenalty above 2 is clamped", m.weaponPenalty == 2);
		True("a changed [Move] value marks the cached speeds stale", cfg::MoveDiffers(m, d) && !cfg::MoveDiffers(d, d));
		cfg::Settings logOnly = d;
		logOnly.logMove = true;
		True("the movement log alone does not", !cfg::MoveDiffers(logOnly, d));
	}

	// Movement, step M1 (docs/movement-design.md, "M1"). The plugin passes the engine's formula on without
	// the weapon terms and scales the result. `model` is the engine's formula as read from the game.
	{
		model::Gs g;
		struct Case { const char* name; int type; bool holstered; };
		const Case cases[] = { { "holstered pistol", 3, true }, { "pistol out", 3, false }, { "rifle out", 5, false },
			{ "holstered rifle", 5, true }, { "automatic out", 6, false }, { "fists", -1, true } };
		// what the engine does today in `lab`: 84.7 holstered, 77 with a pistol, 69.3 with a rifle
		Near("engine walk, holstered", model::Walk(g, 100.f, 3, false, true, true), 84.7, 0.01);
		Near("engine walk, pistol out", model::Walk(g, 100.f, 3, false, false, true), 77.0, 0.01);
		Near("engine walk, rifle out", model::Walk(g, 100.f, 5, false, false, true), 69.3, 0.01);
		Near("engine run, holstered", model::Run(g, 100.f, 3, false, true, true), 338.8, 0.01);
		float ws = mv::WalkScale(119.f, g.base), rs = mv::RunScale(266.f, g.base, g.runMult);
		for (const Case& c : cases) {
			mv::Terms t = mv::WeaponTerms(1, c.type, c.holstered);
			char what[96];
			snprintf(what, sizeof(what), "walk 119, %s", c.name);
			Near(what, model::Walk(g, 100.f, t.weapon ? c.type : -1, false, t.holstered, true) * ws, 119.0, 0.01);
			snprintf(what, sizeof(what), "run 266, %s", c.name);
			Near(what, model::Run(g, 100.f, t.weapon ? c.type : -1, false, t.holstered, true) * rs, 266.0, 0.01);
		}
		// heavy weapons (type 8 handle, 9 launcher) keep the engine's penalty while drawn, with iWeaponPenalty 1
		mv::Terms heavy = mv::WeaponTerms(1, 8, false);
		True("iWeaponPenalty 1: a drawn heavy weapon is passed on", heavy.weapon && !heavy.holstered);
		Near("walk with a drawn minigun", model::Walk(g, 100.f, 8, false, heavy.holstered, true) * ws, 107.1, 0.01);
		Near("run with a drawn launcher", model::Run(g, 100.f, 9, false, false, true) * rs, 239.4, 0.01);
		mv::Terms heavyAway = mv::WeaponTerms(1, 8, true);
		True("iWeaponPenalty 1: a holstered heavy weapon has no term", !heavyAway.weapon && !heavyAway.holstered);
		mv::Terms none = mv::WeaponTerms(0, 8, false);
		True("iWeaponPenalty 0: no term for a heavy weapon either", !none.weapon && !none.holstered);
		mv::Terms engine = mv::WeaponTerms(2, 5, true);
		True("iWeaponPenalty 2: the engine's rules", engine.weapon && engine.holstered);
		Near("iWeaponPenalty 2: holstered walk keeps the engine's bonus", model::Walk(g, 100.f, 5, false, true, true) * ws,
			130.9, 0.01);
		// what stays the engine's: sneaking and SpeedMult
		Near("sneak walk falls out at 68", model::Walk(g, 100.f, -1, true, false, true) * ws, 67.83, 0.01);
		Near("sneak run falls out at 152", model::Run(g, 100.f, -1, true, false, true) * rs, 151.62, 0.01);
		Near("SpeedMult 80 still slows the walk", model::Walk(g, 80.f, -1, false, false, true) * ws, 95.2, 0.01);
		// changed engine settings (another mod) do not move the result
		model::Gs other;
		other.base = 90.f;
		other.runMult = 3.5f;
		Near("walk with fMoveBaseSpeed 90", model::Walk(other, 100.f, -1, false, false, true) * mv::WalkScale(119.f, other.base),
			119.0, 0.01);
		Near("run with fMoveBaseSpeed 90 and fMoveRunMult 3.5",
			model::Run(other, 100.f, -1, false, false, true) * mv::RunScale(266.f, other.base, other.runMult), 266.0, 0.01);
		Near("a zero base speed leaves the engine's result", mv::WalkScale(119.f, 0.f), 1.0, 0.0);
		Near("a zero run multiplier leaves the engine's result", mv::RunScale(266.f, 77.f, 0.f), 1.0, 0.0);
		// the engine's speed for a movement word
		Near("wanted speed, no direction", mv::WantedSpeed(0x200, 119.f, 266.f), 0.0, 0.0);
		Near("wanted speed, forward and running", mv::WantedSpeed(0x201, 119.f, 266.f), 266.0, 0.0);
		Near("wanted speed, left and walking", mv::WantedSpeed(0x104, 119.f, 266.f), 119.0, 0.0);
	}

	// Movement, step M2 (docs/movement-design.md, "M2"): the current speed v moves toward the wanted speed.
	// Words: 0x0241 forward and running, 0x0141 forward and walking, 0x0240 standing with "always run" on.
	{
		const float kWalk = 119.f, kRun = 266.f, kSprint = 430.92f;
		const unsigned kFwdRun = 0x0241, kFwdWalk = 0x0141, kStand = 0x0240;
		struct Sim {
			mv::Weight s;
			mv::WeightCfg c;
			double t = 0.0, dist = 0.0;
			unsigned out = 0;
			float fps;
			explicit Sim(float f) : fps(f) {}
			// the distance of a frame is taken at the mean of the speed before and after it
			void Step(unsigned word, float w, float runBase = 266.f) {
				float before = s.v;
				out = mv::StepWeight(s, c, word, w, runBase, 1.f / fps);
				t += 1.0 / fps;
				dist += 0.5 * (before + s.v) / fps;
			}
			// time and distance until v passes `level` (rising or falling), by linear interpolation in the frame
			double Until(unsigned word, float w, float level, bool rising, double* at = nullptr, float runBase = 266.f) {
				for (int i = 0; i < 100000; i++) {
					float before = s.v;
					double t0 = t, d0 = dist;
					Step(word, w, runBase);
					bool passed = rising ? s.v >= level : s.v <= level;
					if (passed) {
						double share = s.v == before ? 1.0 : (level - before) / (s.v - before);
						if (at) *at = d0 + (dist - d0) * share;
						return t0 + (t - t0) * share;
					}
					if (s.v == before && s.state != mv::kW_Rise && s.state != mv::kW_Fall && s.state != mv::kW_Stop) break;
				}
				return -1.0;
			}
		};
		for (float fps : { 60.f, 144.f }) {
			char what[96];
			// run from standing: 10 to 90 % in 0.225 s (0.8 x 266 / 946)
			Sim a(fps);
			double t10 = a.Until(kFwdRun, kRun, 0.1f * kRun, true);
			double t90 = a.Until(kFwdRun, kRun, 0.9f * kRun, true);
			snprintf(what, sizeof(what), "run from standing, 10 to 90 %%, s (%.0f fps)", fps);
			Near(what, t90 - t10, 0.225, 0.005);
			while (a.s.state != mv::kW_Steady) a.Step(kFwdRun, kRun);
			True("the run ends steady at the wanted speed", a.s.v == kRun && a.out == kFwdRun);
			// stop from the run: 90 to 10 % in 0.225 s, 30 units after 90 %, the direction kept on the way
			double d90 = 0.0, dEnd = 0.0;
			double s90 = a.Until(kStand, 0.f, 0.9f * kRun, false, &d90);
			True("during the stop the engine sees the last direction and gait", a.out == kFwdRun && a.s.state == mv::kW_Stop);
			double s10 = a.Until(kStand, 0.f, 0.1f * kRun, false);
			snprintf(what, sizeof(what), "stop from the run, 90 to 10 %%, s (%.0f fps)", fps);
			Near(what, s10 - s90, 0.225, 0.005);
			while (a.s.state == mv::kW_Stop) a.Step(kStand, 0.f);
			dEnd = a.dist;
			snprintf(what, sizeof(what), "stop from the run, units after 90 %% (%.0f fps)", fps);
			Near(what, dEnd - d90, 30.1, 1.5);
			True("after the stop the word passes and v is zero", a.out == kStand && a.s.v == 0.f && a.s.state == mv::kW_Idle);
			// sprint from standing: the run speed after 0.55 s, 90 % of the sprint after 1.16 s
			Sim b(fps);
			double tRun = b.Until(kFwdRun, kSprint, kRun, true);
			double tSprint = b.Until(kFwdRun, kSprint, 0.9f * kSprint, true);
			snprintf(what, sizeof(what), "sprint from standing: run speed after, s (%.0f fps)", fps);
			Near(what, tRun, 0.55, 0.02);
			snprintf(what, sizeof(what), "sprint from standing: 90 %% after, s (%.0f fps)", fps);
			Near(what, tSprint, 1.16, 0.03);
			while (b.s.state != mv::kW_Steady) b.Step(kFwdRun, kSprint);
			// stop from the sprint: the same 0.225 s, 49 units after 90 %
			double p90 = 0.0;
			double q90 = b.Until(kStand, 0.f, 0.9f * kSprint, false, &p90);
			double q10 = b.Until(kStand, 0.f, 0.1f * kSprint, false);
			snprintf(what, sizeof(what), "stop from the sprint, 90 to 10 %%, s (%.0f fps)", fps);
			Near(what, q10 - q90, 0.225, 0.005);
			while (b.s.state == mv::kW_Stop) b.Step(kStand, 0.f);
			snprintf(what, sizeof(what), "stop from the sprint, units after 90 %% (%.0f fps)", fps);
			Near(what, b.dist - p90, 48.9, 2.0);
		}
		{
			// run to sprint, and back to the run when Shift is released
			Sim a(60.f);
			a.s.v = kRun;
			double t = a.Until(kFwdRun, kSprint, 0.9f * kSprint, true);
			Near("run to sprint: 90 % of the sprint after, s", t, 0.61, 0.03);
			while (a.s.state != mv::kW_Steady) a.Step(kFwdRun, kSprint);
			double t0 = a.t;
			Near("sprint to run, s", a.Until(kFwdRun, kRun, kRun, false) - t0, (kSprint - kRun) / 473.0, 0.02);
			True("the fall toward a lower speed ends steady, still moving", a.s.v == kRun && a.out == kFwdRun);
			// walk to run
			Sim b(60.f);
			b.s.v = kWalk;
			double w10 = b.Until(kFwdRun, kRun, kWalk + 0.1f * (kRun - kWalk), true);
			double w90 = b.Until(kFwdRun, kRun, kWalk + 0.9f * (kRun - kWalk), true);
			Near("walk to run, 10 to 90 %, s", w90 - w10, 0.124, 0.01);
			// a perk that adds 10 % to the run is not the sprint: the run's own rate
			True("10 % above the run speed is a run", !mv::IsSprint(kRun * 1.1f, kRun, true) && mv::IsSprint(kSprint, kRun, true));
			True("no sprint while walking or without a run speed", !mv::IsSprint(kSprint, kRun, false) && !mv::IsSprint(kSprint, 0.f, true));
			// stop from a walk: the run's deceleration, so it is short
			Sim c(60.f);
			c.s.v = kWalk;
			c.Step(kFwdWalk, kWalk);
			double d0 = c.dist, t1 = c.t;
			while (true) { c.Step(0x0040, 0.f); if (c.s.state != mv::kW_Stop) break; }
			Near("stop from a walk, s", c.t - t1, (kWalk - 20.0) / (0.8 * kRun / 0.225), 0.03);
			Near("stop from a walk, units", c.dist - d0, 7.3, 1.0);
			// a key pressed again during the stop: v goes on from where it is
			Sim d(60.f);
			d.s.v = kRun;
			d.Step(kFwdRun, kRun);
			for (int i = 0; i < 12; i++) d.Step(kStand, 0.f);
			float mid = d.s.v;
			d.Step(0x0242, kRun);   // backward now
			True("a new key during the stop: no jump in v, the new direction passes",
				d.s.v > mid && d.s.v < mid + 20.f && d.out == 0x0242 && d.s.state == mv::kW_Rise);
			// aim during a run: the engine gives the walk word, the speed falls at fDecel
			Sim e(60.f);
			e.s.v = kRun;
			double te = e.Until(kFwdWalk, kWalk * 0.69f, kWalk * 0.69f, false);
			Near("run to the rifle's aim walk, s", te, (kRun - kWalk * 0.69) / 473.0, 0.02);
			// with the aim flag the fall uses fDecelAim (version 7)
			mv::Weight ea;
			mv::WeightCfg eac;
			ea.v = kRun;
			int aimFrames = 0;
			while (ea.v > kWalk * 0.69f + 0.01f && aimFrames < 1000) {
				mv::StepWeight(ea, eac, kFwdWalk, kWalk * 0.69f, kRun, 1.f / 60.f, true);
				aimFrames++;
			}
			Near("run to the rifle's aim walk with the aim flag, s", aimFrames / 60.0, (kRun - kWalk * 0.69) / 1400.0, 0.02);
			True("angles: wrap into -pi..pi and 0..2pi, degrees to radians",
				fabs(mv::WrapPi(3.5f) - (3.5f - 2.f * mv::kPi)) < 1e-5 && fabs(mv::WrapPi(-3.5f) - (2.f * mv::kPi - 3.5f)) < 1e-5 &&
				fabs(mv::Wrap2Pi(-0.5f) - (2.f * mv::kPi - 0.5f)) < 1e-5 && fabs(mv::Wrap2Pi(7.f) - (7.f - 2.f * mv::kPi)) < 1e-5 &&
				fabs(mv::Radians(180.f) - mv::kPi) < 1e-6);
			// the gait switch: under it a run plays the walk clip
			Sim g(60.f);
			g.c.gaitSwitchStart = 150.f;
			g.c.gaitSwitchStop = 0.f;
			g.Step(kFwdRun, kRun);
			True("gait switch at the start: the walk word at the low end", g.out == kFwdWalk);
			while (g.s.v < 150.f) g.Step(kFwdRun, kRun);
			True("gait switch at the start: the run word above it", g.out == kFwdRun);
			while (g.s.state != mv::kW_Steady) g.Step(kFwdRun, kRun);
			while (g.s.v > 100.f) g.Step(kStand, 0.f);
			True("gait switch for the stop off: the run word is kept to the end", g.out == kFwdRun && g.s.state == mv::kW_Stop);
			// the stop's own value (150 as built): the last part of a stop is walking steps
			Sim h(60.f);
			h.s.v = kRun;
			h.Step(kFwdRun, kRun);
			while (h.s.v > 160.f) h.Step(kStand, 0.f);
			True("gait switch for the stop: the run word above it", h.out == kFwdRun && h.s.state == mv::kW_Stop);
			while (h.s.v > 100.f) h.Step(kStand, 0.f);
			True("gait switch for the stop: the walk word under it, the direction kept", h.out == kFwdWalk);
			Sim k(60.f);
			k.Step(kFwdRun, kRun);
			True("the stop's value does not touch a start", k.out == kFwdRun);
			// no time, no change; a frame that is not managed follows the engine
			Sim z(60.f);
			z.s.v = 100.f;
			mv::StepWeight(z.s, z.c, kFwdRun, kRun, kRun, 0.f);
			True("no time passes while dt is zero", z.s.v == 100.f);
			mv::FollowEngine(z.s, kFwdRun, kRun, mv::kW_Air);
			True("not managed: v is the engine's speed", z.s.v == kRun && z.s.state == mv::kW_Air && z.s.held == 0x0201);
			mv::FollowEngine(z.s, kStand, 0.f, mv::kW_Air);
			z.Step(kStand, 0.f);
			True("landing with no key: nothing is held", z.out == kStand && z.s.v == 0.f);
		}
		// the settings
		const char* weight = "[Weight]\nbEnable = 1\nfAccel = 300\nfStopTime = 0.6\nfGaitSwitchStart = 140\nfGaitSwitchStop = 90\n"
			"fAimMoveMultRifle = 0.8\n";
		static cfg::Ini wini;
		True("INI with [Weight] parses", wini.Parse(weight, strlen(weight)));
		cfg::Settings w = cfg::Load(wini), d;
		True("[Weight] read", w.weightEnable && w.weight.accel == 300.f && w.weight.stopTime == 0.6f &&
			w.weight.gaitSwitchStart == 140.f && w.weight.gaitSwitchStop == 90.f && w.aimMoveRifle == 0.8f);
		True("[Weight] missing keys keep the start values", w.weight.accelSprintLow == 484.f && w.weight.accelSprintHigh == 200.f &&
			w.weight.decel == 473.f && w.weight.stopEndSpeed == 20.f && w.aimMovePistol == 1.f);
		True("built-in values: weight off", !d.weightEnable && d.weight.accel == 946.f && d.weight.stopTime == 0.225f &&
			d.weight.gaitSwitchStart == 0.f && d.weight.gaitSwitchStop == 150.f && d.aimMoveRifle == 0.69f);
		True("[Weight] switched on marks the cached speeds stale", cfg::MoveDiffers(w, d));
		// version 7: the fall while aiming, and probe T's switches
		const char* v7 = "[Weight]\nfDecelAim = 900\n[Debug]\niProbeTurn = 4\nfProbeTurnDeg = 180\nfProbeTurnRate = -45\n";
		static cfg::Ini v7ini;
		True("INI with fDecelAim and the probe T keys parses", v7ini.Parse(v7, strlen(v7)));
		cfg::Settings p7 = cfg::Load(v7ini);
		True("fDecelAim and probe T read", p7.weight.decelAim == 900.f && p7.probeTurn == 4 && p7.probeTurnDeg == 180.f &&
			p7.probeTurnRate == -45.f);
		True("built-in values: fDecelAim 1400, probe T off", d.weight.decelAim == 1400.f && d.probeTurn == 0);
	}

	// Version 8: the built-in values are the FOV 90 camera's (docs/camera-design.md, "Rest camera", "FOV").
	{
		cfg::Settings d;
		True("built-in camera: FOV 90, side 38, height -15, distance 179", d.restFov == 90.f && d.restSide == 38.f &&
			d.restHeight == -15.f && d.restDistance == 179.f);
		True("built-in aim: distance 45, zoom 2.135 and 2.716", d.aimDistance == 45.f && d.zoomPistol == 2.135f &&
			d.zoomRifle == 2.716f);
		Near("aim FOV pistol from rest 90", cam::AimFov(d.restFov, d.zoomPistol, 1.f), 50.20, 0.01);
		Near("aim FOV rifle from rest 90", cam::AimFov(d.restFov, d.zoomRifle, 1.f), 40.43, 0.01);
		const char* text = "[Camera]\nfRestFOV = 65\nfRestSide = 50\nfRestHeight = -20\nfRestDistance = 179\n"
			"[Aim]\nfDistance = 45\nfZoomPistol = 1.2\nfZoomRifle = 2.716\nfInTime = 0.2\n";
		static cfg::Ini ini;
		True("INI with the FOV 90 keys parses", ini.Parse(text, strlen(text)));
		char notes[512];
		int n = cfg::DesignNotes(ini, notes, sizeof(notes));
		True("design ranges of the FOV 90 camera: FOV 65 and zoom 1.2 are reported, the rest is inside", n == 2 &&
			strstr(notes, "fRestFOV") && strstr(notes, "fZoomPistol"));
	}

	// Version 8: Agility (docs/movement-design.md, "Agility"). d = Agility - 5, Agility cut to 1 to 10.
	{
		const float kWalk = 119.f, kRun = 266.f, kPerk = 1.62f;
		const unsigned kFwdRun = 0x0241, kFwdWalk = 0x0141, kStand = 0x0240;
		mv::AgilityCfg ac;
		True("Agility start values: run 0.025, walk 0, start and stop 0.06 per point", ac.runPerPoint == 0.025f &&
			ac.walkPerPoint == 0.f && ac.accelPerPoint == 0.06f);
		Near("run factor at Agility 1", mv::AgilitySpeedFactor(1.f, ac.runPerPoint), 0.9, 1e-6);
		Near("run factor at Agility 5", mv::AgilitySpeedFactor(5.f, ac.runPerPoint), 1.0, 0.0);
		Near("run factor at Agility 10", mv::AgilitySpeedFactor(10.f, ac.runPerPoint), 1.125, 1e-6);
		Near("walk factor at Agility 10", mv::AgilitySpeedFactor(10.f, ac.walkPerPoint), 1.0, 0.0);
		Near("start and stop factor at Agility 1", mv::AgilityAccelFactor(1.f, ac.accelPerPoint), 0.76, 1e-6);
		Near("start and stop factor at Agility 10", mv::AgilityAccelFactor(10.f, ac.accelPerPoint), 1.30, 1e-6);
		True("Agility is cut to 1 to 10", mv::AgilitySpeedFactor(0.f, 0.025f) == mv::AgilitySpeedFactor(1.f, 0.025f) &&
			mv::AgilitySpeedFactor(25.f, 0.025f) == mv::AgilitySpeedFactor(10.f, 0.025f) &&
			mv::AgilitySpeedFactor(-3.f, 0.025f) == mv::AgilitySpeedFactor(1.f, 0.025f));
		Near("a fractional Agility counts as it is", mv::AgilitySpeedFactor(6.5f, 0.025f), 1.0375, 1e-6);
		float nan = float(sqrt(-1.0));
		True("an Agility that is not a number changes nothing", mv::AgilitySpeedFactor(nan, 0.025f) == 1.f &&
			mv::AgilityAccelFactor(nan, 0.06f) == 1.f);
		Near("the start and stop factor is cut to 0.5", mv::AgilityAccelFactor(1.f, 0.2f), 0.5, 0.0);
		Near("the start and stop factor is cut to 2", mv::AgilityAccelFactor(10.f, 0.3f), 2.0, 0.0);
		Near("a speed factor never falls under 0.1", mv::AgilitySpeedFactor(1.f, 0.5f), 0.1, 1e-6);
		{
			mv::WeightCfg base, scaled = mv::ScaleWeight(base, 1.3f);
			True("the factor scales the four rates and divides the stop time", fabs(scaled.accel - 946.f * 1.3f) < 0.01 &&
				fabs(scaled.accelSprintLow - 484.f * 1.3f) < 0.01 && fabs(scaled.accelSprintHigh - 200.f * 1.3f) < 0.01 &&
				fabs(scaled.decel - 473.f * 1.3f) < 0.01 && fabs(scaled.stopTime - 0.225f / 1.3f) < 1e-6);
			True("the fall while aiming and the other values are not scaled", scaled.decelAim == base.decelAim &&
				scaled.stopEndSpeed == base.stopEndSpeed && scaled.gaitSwitchStop == base.gaitSwitchStop);
			mv::WeightCfg same = mv::ScaleWeight(base, 1.f), bad = mv::ScaleWeight(base, 0.f);
			True("factor 1 and a factor that is not above zero change nothing", same.accel == base.accel &&
				same.stopTime == base.stopTime && bad.accel == base.accel && bad.stopTime == base.stopTime);
		}
		// What port step S3b expects at Agility 1, 5 and 10, with the weights judged in S3 (946, 484, 200,
		// 0.225 s) and the sprint as the perk's 1.62 on the run. The numbers printed here are the ones in
		// docs/movement-design.md, "Agility", and docs/wildcard-port.md, step S3b.
		struct Expect { float agility, run, sprint, start, stop, stopUnits, walkStart, sprintRun, sprintFull; };
		const Expect expect[] = {
			{ 1.f, 239.4f, 387.83f, 0.266f, 0.296f, 35.6f, 0.132f, 0.651f, 1.627f },
			{ 5.f, 266.f, 430.92f, 0.225f, 0.225f, 30.1f, 0.101f, 0.550f, 1.374f },
			{ 10.f, 299.25f, 484.79f, 0.195f, 0.173f, 26.1f, 0.077f, 0.476f, 1.189f },
		};
		for (const Expect& e : expect) {
			char what[112];
			float run = kRun * mv::AgilitySpeedFactor(e.agility, ac.runPerPoint);
			float walk = kWalk * mv::AgilitySpeedFactor(e.agility, ac.walkPerPoint);
			float sprint = run * kPerk;
			mv::WeightCfg c = mv::ScaleWeight(mv::WeightCfg(), mv::AgilityAccelFactor(e.agility, ac.accelPerPoint));
			snprintf(what, sizeof(what), "Agility %.0f: run speed", e.agility);
			Near(what, run, e.run, 0.01);
			snprintf(what, sizeof(what), "Agility %.0f: walk speed", e.agility);
			Near(what, walk, 119.0, 0.0);
			snprintf(what, sizeof(what), "Agility %.0f: sprint speed", e.agility);
			Near(what, sprint, e.sprint, 0.02);
			// 60 fps; a level's time and distance are read by linear interpolation inside the frame that passes it
			struct Run {
				mv::Weight s;
				mv::WeightCfg c;
				double t = 0.0, dist = 0.0, atT = 0.0, atDist = 0.0;
				void Step(unsigned word, float w, float runBase) {
					float before = s.v;
					mv::StepWeight(s, c, word, w, runBase, 1.f / 60.f);
					t += 1.0 / 60.0;
					dist += 0.5 * (before + s.v) / 60.0;
				}
				void Until(unsigned word, float w, float runBase, float level, bool rising) {
					for (int i = 0; i < 100000; i++) {
						float before = s.v;
						double t0 = t, d0 = dist;
						Step(word, w, runBase);
						if (rising ? s.v >= level : s.v <= level) {
							double share = s.v == before ? 1.0 : (level - before) / (s.v - before);
							atT = t0 + (t - t0) * share;
							atDist = d0 + (dist - d0) * share;
							return;
						}
					}
				}
			};
			Run a;
			a.c = c;
			a.Until(kFwdRun, run, run, 0.1f * run, true);
			double t10 = a.atT;
			a.Until(kFwdRun, run, run, 0.9f * run, true);
			snprintf(what, sizeof(what), "Agility %.0f: run from standing, 10 to 90 %%, s", e.agility);
			Near(what, a.atT - t10, e.start, 0.004);
			while (a.s.state != mv::kW_Steady) a.Step(kFwdRun, run, run);
			a.Until(kStand, 0.f, run, 0.9f * run, false);
			double s90 = a.atT, d90 = a.atDist;
			a.Until(kStand, 0.f, run, 0.1f * run, false);
			snprintf(what, sizeof(what), "Agility %.0f: stop from the run, 90 to 10 %%, s", e.agility);
			Near(what, a.atT - s90, e.stop, 0.004);
			while (a.s.state == mv::kW_Stop) a.Step(kStand, 0.f, run);
			snprintf(what, sizeof(what), "Agility %.0f: stop from the run, units after 90 %%", e.agility);
			Near(what, a.dist - d90, e.stopUnits, 1.0);
			Run b;
			b.c = c;
			b.Until(kFwdWalk, walk, run, 0.1f * walk, true);
			t10 = b.atT;
			b.Until(kFwdWalk, walk, run, 0.9f * walk, true);
			snprintf(what, sizeof(what), "Agility %.0f: walk from standing, 10 to 90 %%, s", e.agility);
			Near(what, b.atT - t10, e.walkStart, 0.004);
			Run d;
			d.c = c;
			d.Until(kFwdRun, sprint, run, run, true);
			snprintf(what, sizeof(what), "Agility %.0f: sprint from standing, the run speed after, s", e.agility);
			Near(what, d.atT, e.sprintRun, 0.01);
			d.Until(kFwdRun, sprint, run, sprint, true);
			snprintf(what, sizeof(what), "Agility %.0f: sprint from standing, the full sprint after, s", e.agility);
			Near(what, d.atT, e.sprintFull, 0.02);
			True("the sprint is still the sprint at this Agility", mv::IsSprint(sprint, run, true));
		}
		// the settings
		cfg::Settings d;
		True("built-in values: [Agility] off", !d.agilityEnable && d.agility.runPerPoint == 0.025f && d.agility.walkPerPoint == 0.f &&
			d.agility.accelPerPoint == 0.06f);
		const char* text = "[Agility]\nbEnable = 1\nfRunPerPoint = 0.03\nfWalkPerPoint = 0.01\nfAccelPerPoint = 9\n";
		static cfg::Ini ini;
		True("INI with [Agility] parses", ini.Parse(text, strlen(text)));
		cfg::Settings a = cfg::Load(ini);
		True("[Agility] read", a.agilityEnable && a.agility.runPerPoint == 0.03f && a.agility.walkPerPoint == 0.01f);
		Near("[Agility] fAccelPerPoint above the hard limit is clamped", a.agility.accelPerPoint, 0.2, 1e-6);
		True("[Agility] switched on marks the cached speeds stale", cfg::MoveDiffers(a, d));
		cfg::Settings r = d;
		r.agility.runPerPoint = 0.03f;
		True("a changed speed share marks them stale too", cfg::MoveDiffers(r, d));
		cfg::Settings acc = d;
		acc.agility.accelPerPoint = 0.1f;
		True("the start and stop share alone does not", !cfg::MoveDiffers(acc, d));
		const char* v7ini = "[Move]\nbEnable = 1\n[Weight]\nbEnable = 1\n";
		static cfg::Ini old;
		True("an INI of version 7 parses", old.Parse(v7ini, strlen(v7ini)));
		True("a missing [Agility] section leaves the layer off", !cfg::Load(old).agilityEnable);
	}

	// Version 8: the shoulder swap (docs/camera-design.md, "Shoulder swap")
	{
		Near("swap sign on the right shoulder", cam::SwapSign(0.f), 1.0, 0.0);
		Near("swap sign on the left shoulder", cam::SwapSign(1.f), -1.0, 0.0);
		Near("swap sign half way: the camera is behind the head", cam::SwapSign(0.5f), 0.0, 1e-6);
		float p = 0.f;
		int frames = 0;
		while (p < 1.f && frames < 1000) { p = cam::StepSwap(p, true, 1.f / 60.f, 0.25f); frames++; }
		Near("swap glide of 0.25 s at 60 fps, frames", frames, 15, 1.0);
		p = 0.f;
		for (int i = 0; i < 6; i++) p = cam::StepSwap(p, true, 1.f / 60.f, 0.25f);
		float mid = p;
		p = cam::StepSwap(p, false, 1.f / 60.f, 0.25f);
		True("a press during the glide turns it back from where it is", p < mid && p > mid - 0.1f);
		True("no time passes while dt is zero", cam::StepSwap(0.3f, true, 0.f, 0.25f) == 0.3f);
		True("a swap time of zero jumps", cam::StepSwap(0.f, true, 1.f / 60.f, 0.f) == 1.f && cam::StepSwap(1.f, false, 1.f / 60.f, 0.f) == 0.f);
		cfg::Settings d;
		True("built-in values: swap key 45 (X), 0.25 s", d.swapKey == 45 && d.swapTime == 0.25f && d.probeSwap == 0);
		const char* text = "[Camera]\niSwapKey = 0\nfSwapTime = 0.4\n[Debug]\niProbeSwap = 3\n";
		static cfg::Ini ini;
		True("INI with the swap keys parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("swap keys read", s.swapKey == 0 && s.swapTime == 0.4f && s.probeSwap == 3);
	}

	// Version 9: the aim camera of a large body (docs/camera-design.md, "Power armor")
	{
		cfg::Settings d;
		True("built-in values: [PowerArmor] on, from scale 1.05, aim side 70, aim distance 110", d.paEnable &&
			d.paMinScale == 1.05f && d.paAimSide == 70.f && d.paAimDistance == 110.f);
		True("scale 1.04 is not a large body", !cam::LargeBody(1.04f, d.paMinScale));
		True("scale 1.05 is", cam::LargeBody(1.05f, d.paMinScale));
		True("T-45d (1.10), T-51b (1.12) and the heaviest class (1.14) are", cam::LargeBody(1.10f, d.paMinScale) &&
			cam::LargeBody(1.12f, d.paMinScale) && cam::LargeBody(1.14f, d.paMinScale));
		True("the jumpsuit (1.00) is not", !cam::LargeBody(1.f, d.paMinScale));
		float nan = float(sqrt(-1.0));
		True("a scale that is not a number is not", !cam::LargeBody(nan, d.paMinScale));
		// the side at aim weight 0, 0.5 and 1, on both shoulders (SwapSign 1 and -1)
		const float right = cam::SwapSign(0.f), left = cam::SwapSign(1.f);
		Near("side at a = 0, right shoulder", cam::AimSide(d.restSide, d.paAimSide, 0.f) * right, 38.0, 0.0);
		Near("side at a = 0.5, right shoulder", cam::AimSide(d.restSide, d.paAimSide, 0.5f) * right, 54.0, 1e-5);
		Near("side at a = 1, right shoulder", cam::AimSide(d.restSide, d.paAimSide, 1.f) * right, 70.0, 0.0);
		Near("side at a = 0, left shoulder", cam::AimSide(d.restSide, d.paAimSide, 0.f) * left, -38.0, 0.0);
		Near("side at a = 0.5, left shoulder", cam::AimSide(d.restSide, d.paAimSide, 0.5f) * left, -54.0, 1e-5);
		Near("side at a = 1, left shoulder", cam::AimSide(d.restSide, d.paAimSide, 1.f) * left, -70.0, 0.0);
		Near("an aim weight above 1 gives the aim side", cam::AimSide(38.f, 70.f, 1.5f), 70.0, 0.0);
		Near("an aim side under the rest side is followed too", cam::AimSide(50.f, 40.f, 0.5f), 45.0, 1e-5);
		// the forward move with the rest distance of the FOV 90 camera
		Near("advance at full aim, b 179, power armor distance 110", cam::Advance(1.f, 179.f, d.paAimDistance), 69.0, 0.0001);
		Near("advance with a wall at 90, closer than 110", cam::Advance(1.f, 90.f, d.paAimDistance), 0.0, 0.0);
		// the settings
		const char* text = "[PowerArmor]\nbEnable = 0\nfMinScale = 1.2\nfAimSide = 95\nfAimDistance = 40\n";
		static cfg::Ini ini;
		True("INI with [PowerArmor] parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("[PowerArmor] read", !s.paEnable && s.paMinScale == 1.2f && s.paAimSide == 95.f && s.paAimDistance == 40.f);
		char notes[512];
		int n = cfg::DesignNotes(ini, notes, sizeof(notes));
		True("aim side 95 and aim distance 40 are outside the design ranges", n == 2 && strstr(notes, "[PowerArmor] fAimSide") &&
			strstr(notes, "[PowerArmor] fAimDistance"));
		const char* v8ini = "[Camera]\nbEnable = 1\n[Aim]\nbEnable = 1\n";
		static cfg::Ini old;
		True("an INI of version 8 parses", old.Parse(v8ini, strlen(v8ini)));
		cfg::Settings o = cfg::Load(old);
		True("a missing [PowerArmor] section gives the built-in values", o.paEnable && o.paMinScale == 1.05f &&
			o.paAimSide == 70.f && o.paAimDistance == 110.f);
		True("and writes no note", cfg::DesignNotes(old, notes, sizeof(notes)) == 0);
		True("the move layer does not see [PowerArmor]", !cfg::MoveDiffers(s, d));
	}

	// Version 16: the sneak walk at aim (docs/camera-design.md, "Sneak walk at aim")
	{
		cfg::Settings d;
		True("built-in values: raise 15, up in 0.25 s, down in 0.3 s", d.sneakWalkRaise == 15.f &&
			d.sneakWalkInTime == 0.25f && d.sneakWalkOutTime == 0.3f);
		// the height by the aim weight and the walk's weight
		Near("height at rest, walking: the rest height", cam::AimHeight(-15.f, -15.f, 15.f, 0.f, 1.f), -15.0, 0.0);
		Near("height at full aim, not walking: the rest height", cam::AimHeight(-15.f, -15.f, 15.f, 1.f, 0.f), -15.0, 0.0);
		Near("height at full aim, walking: the rest height plus the raise", cam::AimHeight(-15.f, -15.f, 15.f, 1.f, 1.f), 0.0, 0.0);
		Near("height at half the aim weight, walking", cam::AimHeight(-15.f, -15.f, 15.f, 0.5f, 1.f), -7.5, 1e-5);
		Near("height at full aim, the walk's weight halfway (smoothstep 0.5)", cam::AimHeight(-15.f, -15.f, 15.f, 1.f, 0.5f), -7.5,
			1e-5);
		Near("height at full aim, the walk's weight at a quarter (smoothstep 0.15625)", cam::AimHeight(-15.f, -15.f, 15.f, 1.f, 0.25f),
			-15.0 + 15.0 * 0.15625, 1e-5);
		Near("an aim weight above 1 gives the full raise", cam::AimHeight(-15.f, -15.f, 15.f, 1.5f, 1.f), 0.0, 0.0);
		Near("a raise of 0 moves nothing", cam::AimHeight(-15.f, -15.f, 0.f, 1.f, 1.f), -15.0, 0.0);
		// the walk's weight over time at 60 frames a second
		float p = 0.f;
		for (int i = 0; i < 6; i++) p = cam::StepRaise(p, true, 1.f / 60.f, d.sneakWalkInTime, d.sneakWalkOutTime);
		Near("walk weight after 0.1 s of 0.25", p, 0.4, 1e-5);
		for (int i = 0; i < 12; i++) p = cam::StepRaise(p, true, 1.f / 60.f, d.sneakWalkInTime, d.sneakWalkOutTime);
		Near("walk weight after 0.3 s: full", p, 1.0, 0.0);
		for (int i = 0; i < 9; i++) p = cam::StepRaise(p, false, 1.f / 60.f, d.sneakWalkInTime, d.sneakWalkOutTime);
		Near("walk weight 0.15 s after the walk's end: half", p, 0.5, 1e-5);
		p = cam::StepRaise(p, true, 1.f / 60.f, d.sneakWalkInTime, d.sneakWalkOutTime);
		True("a walk that starts again turns the weight back from where it is", p > 0.5f && p < 0.6f);
		for (int i = 0; i < 30; i++) p = cam::StepRaise(p, false, 1.f / 60.f, d.sneakWalkInTime, d.sneakWalkOutTime);
		Near("walk weight long after the walk's end: 0", p, 0.0, 0.0);
		Near("no time passed (a menu): the weight stays", cam::StepRaise(0.3f, true, 0.f, 0.25f, 0.3f), 0.3, 1e-6);
		Near("an up time of 0 is a jump", cam::StepRaise(0.f, true, 1.f / 60.f, 0.f, 0.3f), 1.0, 0.0);
		Near("a down time of 0 is a jump", cam::StepRaise(1.f, false, 1.f / 60.f, 0.25f, 0.f), 0.0, 0.0);
		// the settings
		const char* text = "[Aim]\nfSneakWalkRaise = 30\nfSneakWalkInTime = 0.05\nfSneakWalkOutTime = 0.4\n";
		static cfg::Ini ini;
		True("INI with the sneak walk keys parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("sneak walk keys read", s.sneakWalkRaise == 30.f && s.sneakWalkInTime == 0.05f && s.sneakWalkOutTime == 0.4f);
		char notes[512];
		int n = cfg::DesignNotes(ini, notes, sizeof(notes));
		True("raise 30 and up time 0.05 are outside the design ranges", n == 2 && strstr(notes, "[Aim] fSneakWalkRaise") &&
			strstr(notes, "[Aim] fSneakWalkInTime"));
		const char* offText = "[Aim]\nfSneakWalkRaise = 0\n";
		static cfg::Ini offIni;
		True("INI with the raise at 0 parses", offIni.Parse(offText, strlen(offText)));
		True("a raise of 0 is read and writes no note", cfg::Load(offIni).sneakWalkRaise == 0.f &&
			cfg::DesignNotes(offIni, notes, sizeof(notes)) == 0);
		const char* v15ini = "[Camera]\nbEnable = 1\n[Aim]\nbEnable = 1\nfDistance = 45\n";
		static cfg::Ini old;
		True("an INI of version 15 parses", old.Parse(v15ini, strlen(v15ini)));
		cfg::Settings o = cfg::Load(old);
		True("missing sneak walk keys give the built-in values", o.sneakWalkRaise == 15.f && o.sneakWalkInTime == 0.25f &&
			o.sneakWalkOutTime == 0.3f);
		True("and write no note", cfg::DesignNotes(old, notes, sizeof(notes)) == 0);
		True("the move layer does not see the sneak walk keys", !cfg::MoveDiffers(s, d));
	}

	// Version 10: the shot limit (docs/camera-design.md, "Where a shot goes")
	{
		cfg::Settings d;
		True("built-in value: shot limit 60 degrees", d.shotMaxDegrees == 60.f);
		const char* text = "[Camera]\nfShotMaxDegrees = 25\n";
		static cfg::Ini ini;
		True("INI with fShotMaxDegrees parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("fShotMaxDegrees read", s.shotMaxDegrees == 25.f);
		char notes[512];
		True("25 is inside the design range", cfg::DesignNotes(ini, notes, sizeof(notes)) == 0);
		const char* wide = "[Camera]\nfShotMaxDegrees = 120\n";
		static cfg::Ini w;
		True("INI with a wide limit parses", w.Parse(wide, strlen(wide)));
		True("120 applies and is reported", cfg::Load(w).shotMaxDegrees == 120.f &&
			cfg::DesignNotes(w, notes, sizeof(notes)) == 1 && strstr(notes, "[Camera] fShotMaxDegrees"));
		const char* far_ = "[Camera]\nfShotMaxDegrees = 400\n";
		static cfg::Ini f;
		True("INI with a limit beyond a half turn parses", f.Parse(far_, strlen(far_)));
		True("the limit never passes 180", cfg::Load(f).shotMaxDegrees == 180.f);
		const char* v9ini = "[Camera]\nbEnable = 1\n[Aim]\nbEnable = 1\n[PowerArmor]\nbEnable = 1\n";
		static cfg::Ini old;
		True("an INI of version 9 parses", old.Parse(v9ini, strlen(v9ini)));
		True("a missing fShotMaxDegrees gives 60 and no note", cfg::Load(old).shotMaxDegrees == 60.f &&
			cfg::DesignNotes(old, notes, sizeof(notes)) == 0);
		True("the move layer does not see the shot limit", !cfg::MoveDiffers(s, d));
		// The document's table. A shot starts at the weapon (launchSide to the right of the body's axis,
		// launchDepth in front of the player's position) and is turned toward the crosshair's point, which is
		// `side` to the right at the target's depth. The crosshair is true from the depth at which the turn
		// needed equals the limit. Launch point of the take: side - tan(10 degrees) x depth = 12.1, depth 40 assumed.
		const double kPi = 3.14159265358979323846;
		const double launchDepth = 40.0, launchSide = 12.1 + tan(10.0 * kPi / 180.0) * launchDepth;
		auto need = [&](double side, double depth) { return atan2(side - launchSide, depth - launchDepth) * 180.0 / kPi; };
		auto trueFrom = [&](double side, double limit) { return launchDepth + (side - launchSide) / tan(limit * kPi / 180.0); };
		Near("launch side for depth 40", launchSide, 19.15, 0.01);
		Near("turn needed in the take, side 69.7, wall 158 units ahead", need(69.7, 157.9), 23.2, 0.1);
		Near("turn needed in the take, side 37.9, wall 174 units ahead", need(37.9, 174.0), 8.0, 0.1);
		Near("side 70, limit 10: true from 327 units (4.7 m)", trueFrom(69.7, 10.0), 326.7, 0.5);
		Near("side 70, limit 30: true from 128 units", trueFrom(69.7, 30.0), 127.6, 0.5);
		Near("side 70, limit 45: true from 91 units", trueFrom(69.7, 45.0), 90.6, 0.5);
		Near("side 70, limit 60: true from 69 units (1.0 m)", trueFrom(69.7, 60.0), 69.2, 0.5);
		Near("side 38, limit 10: true from 146 units (2.1 m)", trueFrom(37.9, 10.0), 146.3, 0.5);
		Near("side 38, limit 60: true from 51 units", trueFrom(37.9, 60.0), 50.8, 0.5);
	}

	// ---- step M3 (version 11): the turn toward the direction of travel ("M3": the rule, "Decided from probe T")
	{
		const double kRad = 3.14159265358979323846 / 180.0;
		auto deg = [&](float rad) { return double(rad) / kRad; };
		const float kHalfPi = mv::kPi / 2.f, kFrame = 1.f / 60.f;
		float a = 0.f;
		// rule 2: the keys' angle (word bits: 1 forward, 2 backward, 4 left, 8 right)
		True("keys W: 0 degrees", mv::KeysAngle(0x0241, a) && fabs(deg(a)) < 0.001);
		True("keys D: 90", mv::KeysAngle(0x0248, a) && fabs(deg(a) - 90.0) < 0.001);
		True("keys S: 180", mv::KeysAngle(0x0242, a) && fabs(fabs(deg(a)) - 180.0) < 0.001);
		True("keys A: -90", mv::KeysAngle(0x0244, a) && fabs(deg(a) + 90.0) < 0.001);
		True("keys W and D: 45", mv::KeysAngle(0x0249, a) && fabs(deg(a) - 45.0) < 0.001);
		True("keys S and A: -135", mv::KeysAngle(0x0246, a) && fabs(deg(a) + 135.0) < 0.001);
		True("no key: no angle", !mv::KeysAngle(0x0240, a));
		True("opposite keys: no angle", !mv::KeysAngle(0x0243, a) && !mv::KeysAngle(0x024C, a));
		// the word's eight directions
		{
			const unsigned want[8] = { 1, 9, 8, 10, 2, 6, 4, 5 };
			bool all = true;
			for (int i = 0; i < 8; i++) all = all && mv::DirectionBits(float(i * 45.0 * kRad)) == want[i];
			True("direction bits at 0, 45, 90, 135, 180, 225, 270 and 315 degrees", all);
			True("direction bits: 20 degrees is forward, 25 forward and right, -100 left",
				mv::DirectionBits(float(20.0 * kRad)) == 1 && mv::DirectionBits(float(25.0 * kRad)) == 9 &&
				mv::DirectionBits(float(-100.0 * kRad)) == 4);
		}
		// ---- version 20: the pad (docs/movement-design.md, "M3", "The pad")
		{
			const float kPi = mv::kPi;
			// the stick as the engine cuts it, against the model of the engine's code
			True("stick axis: under 7849 is zero, on both sides", mv::StickAxis(7848) == 0.f && mv::StickAxis(-7848) == 0.f &&
				mv::StickAxis(0) == 0.f);
			Near("stick axis: 7849 is 0.23", mv::StickAxis(7849), 0.23, 1e-6);
			Near("stick axis: -7849 is -0.23", mv::StickAxis(-7849), -0.23, 1e-6);
			Near("stick axis: the full push is 1", mv::StickAxis(32767), 1.0, 1e-6);
			Near("stick axis: -32768 is -1", mv::StickAxis(-32768), -1.0, 1e-6);
			Near("stick axis: 16384 is 0.50", mv::StickAxis(16384), 0.5, 1e-6);
			{
				bool same = true;
				for (int raw = -32768; raw <= 32767; raw += 7) same = same && mv::StickAxis(raw) == model::PadAxis(raw);
				True("stick axis: equal to the engine's model over the whole range", same);
			}
			float sa = 0.f;
			True("stick angle: forward 0, right 90, back 180, left -90", mv::StickAngle(0.f, 1.f, sa) && fabs(deg(sa)) < 0.001 &&
				mv::StickAngle(1.f, 0.f, sa) && fabs(deg(sa) - 90.0) < 0.001 && mv::StickAngle(0.f, -1.f, sa) &&
				fabs(fabs(deg(sa)) - 180.0) < 0.001 && mv::StickAngle(-1.f, 0.f, sa) && fabs(deg(sa) + 90.0) < 0.001);
			True("stick angle: 0.5 and 0.5 is 45 degrees, 0.3 right and 0.9 back is 161.6", mv::StickAngle(0.5f, 0.5f, sa) &&
				fabs(deg(sa) - 45.0) < 0.001 && mv::StickAngle(0.3f, -0.9f, sa) && fabs(deg(sa) - 161.565) < 0.01);
			True("stick angle: none at rest", !mv::StickAngle(0.f, 0.f, sa));
			True("pad word: no 0x40 and a direction", mv::PadWord(0x0201) && mv::PadWord(0x0108) && mv::PadWord(0x0602));
			True("pad word: not the keys' word, and not a word without a direction", !mv::PadWord(0x0241) && !mv::PadWord(0x0240) &&
				!mv::PadWord(0x0200) && !mv::PadWord(0));
			True("the stick fits the word within a quarter turn of its bit", mv::StickFits(0x0201, float(59.0 * kRad)) &&
				mv::StickFits(0x0201, float(-89.0 * kRad)) && mv::StickFits(0x0208, float(61.0 * kRad)) &&
				mv::StickFits(0x0202, float(-150.0 * kRad)) && mv::StickFits(0x0204, float(-120.0 * kRad)));
			True("the stick does not fit a word on the other side", !mv::StickFits(0x0201, float(95.0 * kRad)) &&
				!mv::StickFits(0x0202, float(30.0 * kRad)) && !mv::StickFits(0x0208, float(-10.0 * kRad)) &&
				!mv::StickFits(0x0240, 0.f));
			True("one direction bit: 0 and 44 forward, 46 and 134 right, 136 and -136 backward, -100 left",
				mv::DirectionBit(0.f) == 1 && mv::DirectionBit(float(44.0 * kRad)) == 1 && mv::DirectionBit(float(46.0 * kRad)) == 8 &&
				mv::DirectionBit(float(134.0 * kRad)) == 8 && mv::DirectionBit(float(136.0 * kRad)) == 2 &&
				mv::DirectionBit(float(-136.0 * kRad)) == 2 && mv::DirectionBit(float(-100.0 * kRad)) == 4 &&
				mv::DirectionBit(float(350.0 * kRad)) == 1);
			// the engine's model: the pad's word and where the mover sends the character
			True("the engine's pad word: one bit by the nearer axis with the forward bias, no 0x40",
				model::PadWord(0.f, 1.f, 0x200) == 0x0201 && model::PadWord(1.f, 0.f, 0x200) == 0x0208 &&
				model::PadWord(0.f, -1.f, 0x200) == 0x0202 && model::PadWord(-1.f, 0.f, 0x100) == 0x0104 &&
				model::PadWord(0.6f, 0.4f, 0x200) == 0x0201 && model::PadWord(0.7f, 0.4f, 0x200) == 0x0208 &&
				model::PadWord(0.f, 0.f, 0x200) == 0);
			float yaw = 0.f;
			True("the engine's mover: a pad word travels along the stick as seen from the body",
				model::MoverTravel(0x0201, 0.f, -1.f, 1.f, yaw) && fabs(yaw - (1.f + kPi)) < 1e-5 &&
				model::MoverTravel(0x0202, 300.f, 300.f, 1.f, yaw) && fabs(yaw - (1.f + kPi / 4.0)) < 1e-5);
			True("the engine's mover: a word with 0x40 travels along its direction, whatever the vector",
				model::MoverTravel(0x0241, 0.f, -1.f, 1.f, yaw) && fabs(yaw - 1.f) < 1e-5 &&
				model::MoverTravel(0x0242, 266.f, 0.f, 1.f, yaw) && fabs(yaw - (1.f + kPi)) < 1e-5 &&
				!model::MoverTravel(0x0240, 266.f, 0.f, 1.f, yaw));

			// The control frame around StepTurn with the engine's model on both sides: the stick makes the word,
			// the step turns the body and writes its word, the mover travels. `rule` 20: the pad's rule is on and
			// the stick's angle is given; 19: version 19 (the word's bit, no 0x40); 2: the rule is on without the
			// stick's angle (the pad state could not be read).
			struct PadSim {
				float view = 1.f, heading = 1.f, travel = -100.f;
				unsigned out = 0;
				int rule = 20;
				bool aim = false;
				mv::Turn s;
				mv::TurnCfg c;
				// the stick as shares of the full push; both sides cut the raw values themselves
				void Frame(float pushX, float pushY) {
					int rawX = int(pushX * 32767.f), rawY = int(pushY * 32767.f);
					float x = model::PadAxis(rawX), y = model::PadAxis(rawY);
					unsigned word = model::PadWord(x, y, 0x200);
					if (!word) word = 0x0240;                      // at rest the keys' way builds the word
					mv::TurnIn in;
					in.view = view;
					in.heading = heading;
					in.word = word;
					in.dt = 1.f / 60.f;
					in.runSpeed = 266.f;
					in.v = (word & 0xF) ? 266.f : 0.f;
					in.toView = aim;
					in.pad = rule != 19 && mv::PadWord(word);
					float a = 0.f;
					if (in.pad && rule == 20 && mv::StickAngle(mv::StickAxis(rawX), mv::StickAxis(rawY), a) &&
						mv::StickFits(word, a)) {
						in.haveStick = true;
						in.stick = a;
					}
					mv::TurnOut o = mv::StepTurn(s, c, in);
					if (o.released) heading = view;
					else if (s.own) heading = s.body;
					out = o.word;
					if (!model::MoverTravel(out, x * 266.f * 4.25f, y * 266.f * 4.25f, heading, travel)) travel = -100.f;
				}
			};
			auto off = [&](float a, float b) { return fabs(deg(mv::WrapPi(a - b))); };
			{
				PadSim g;                                          // version 19, the fault of F6's step 1
				g.rule = 19;
				for (int i = 0; i < 180; i++) g.Frame(0.f, -1.f);
				True("version 19, stick back for 3 s: the body faces the camera and the word says forward",
					off(g.heading, g.view + kPi) < 0.5 && g.out == 0x0201);
				True("version 19, the same: the character travels the other way, along the view (the fault)",
					off(g.travel, g.view) < 0.5);
			}
			{
				PadSim g;
				double worst = 0.0;
				for (int i = 0; i < 180; i++) {
					g.Frame(0.f, -1.f);
					double apart = off(g.travel, g.heading);
					if (apart > worst) worst = apart;
				}
				True("version 20, stick back for 3 s: the body faces the camera", off(g.heading, g.view + kPi) < 0.5);
				True("version 20, the same: the word is forward with 0x40", g.out == 0x0241);
				True("version 20, the same: the character travels the way the stick points from the view",
					off(g.travel, g.view + kPi) < 0.5);
				True("version 20, the same: in every frame the travel is along the body", worst < 0.001);
			}
			{
				PadSim g;                                          // any angle, not four
				const float x = float(sin(35.0 * kRad)), y = float(cos(35.0 * kRad));
				for (int i = 0; i < 180; i++) g.Frame(x, y);
				True("version 20, the stick 35 degrees right of forward: the engine's word is forward",
					model::PadWord(x, y, 0x200) == 0x0201);
				// the engine cuts each axis to hundredths: 0.57 and 0.81 give 35.13 degrees
				Near("version 20, the same: degrees from the view to the body", deg(mv::WrapPi(g.heading - g.view)), 35.13, 0.05);
				Near("version 20, the same: degrees from the view to the travel", deg(mv::WrapPi(g.travel - g.view)), 35.13, 0.05);
				PadSim h;
				const float x2 = float(sin(120.0 * kRad)), y2 = float(cos(120.0 * kRad));
				for (int i = 0; i < 180; i++) h.Frame(x2, y2);
				True("version 20, the stick 120 degrees right: the engine's word is right, the plugin's forward with 0x40",
					model::PadWord(x2, y2, 0x200) == 0x0208 && h.out == 0x0241);
				// 0.86 and -0.49 give 119.67 degrees
				Near("version 20, the same: degrees from the view to the travel", deg(mv::WrapPi(h.travel - h.view)), 119.67, 0.05);
				// the engine's dead zone is per axis: within 13.9 degrees of an axis the other value is zero
				PadSim k;
				const float x3 = float(sin(100.0 * kRad)), y3 = float(cos(100.0 * kRad));
				for (int i = 0; i < 180; i++) k.Frame(x3, y3);
				Near("version 20, the stick 100 degrees right: the engine's dead zone makes it 90, degrees to the travel",
					deg(mv::WrapPi(k.travel - k.view)), 90.0, 0.05);
			}
			{
				PadSim g;                                          // the stick's angle is not given: the word's bit
				g.rule = 2;
				const float x = float(sin(35.0 * kRad)), y = float(cos(35.0 * kRad));
				for (int i = 0; i < 180; i++) g.Frame(x, y);
				True("the pad's rule without the stick's angle: the body goes to the word's direction and travels along it",
					off(g.heading, g.view) < 0.01 && off(g.travel, g.view) < 0.01 && g.out == 0x0241);
			}
			{
				PadSim g;                                          // at aim the engine's own way
				g.aim = true;
				for (int i = 0; i < 30; i++) g.Frame(0.f, -1.f);
				True("version 20 at aim, stick back: the word passes as the engine made it", g.out == 0x0202 && !g.s.own &&
					g.s.mode == mv::kT_View);
				True("version 20 at aim: the body stays with the view and the character backs away",
					off(g.heading, g.view) < 0.001 && off(g.travel, g.view + kPi) < 0.001);
				const float x = float(sin(-60.0 * kRad)), y = float(cos(-60.0 * kRad));
				g.Frame(x, y);
				Near("version 20 at aim, the stick 60 degrees left: the travel is the stick's, degrees from the view",
					deg(mv::WrapPi(g.travel - g.view)), -60.0, 0.6);
			}
			{
				PadSim g;                                          // the closing: aim taken with the body turned
				for (int i = 0; i < 180; i++) g.Frame(1.f, 0.f);
				True("version 20, stick right: the body is 90 degrees right of the view", off(g.heading, g.view + kHalfPi) < 0.5);
				g.aim = true;
				g.Frame(1.f, 0.f);
				True("version 20, closing, frame 1: one direction bit with 0x40 (right of the view is ahead of the body)",
					g.out == 0x0241 && g.s.mode == mv::kT_Closing);
				g.Frame(1.f, 0.f);
				g.Frame(1.f, 0.f);
				g.Frame(1.f, 0.f);
				True("version 20, closing, frame 4: the bit is right, with 0x40 and not two bits", g.out == 0x0248);
				g.Frame(1.f, 0.f);
				g.Frame(1.f, 0.f);
				True("version 20, closing over: the body is the view's", off(g.heading, g.view) < 0.001 && !g.s.own);
				g.Frame(1.f, 0.f);
				True("version 20, aiming on: the engine's word passes", g.out == 0x0208);
			}
			{
				// the reverse with the stick: the brake's word carries 0x40 too
				mv::Turn s;
				mv::TurnCfg c;
				mv::TurnIn in;
				in.view = in.heading = 1.f;
				in.word = 0x0201;
				in.v = 266.f;
				in.runSpeed = 266.f;
				in.dt = kFrame;
				in.canBrake = true;
				in.pad = true;
				in.haveStick = true;
				in.stick = 0.f;
				mv::TurnOut o = mv::StepTurn(s, c, in);
				True("version 20, stick forward at speed: forward with 0x40", o.word == 0x0241 && s.mode == mv::kT_Rule);
				in.word = 0x0202;
				in.stick = kPi;
				o = mv::StepTurn(s, c, in);
				True("version 20, the stick pulled back at speed: the brake passes no direction, with 0x40",
					o.word == 0x0240 && s.mode == mv::kT_Brake);
				in.pad = false;
				in.haveStick = false;
				in.word = 0x0242;
				mv::Turn k;
				mv::TurnIn kin = in;
				kin.word = 0x0241;
				mv::StepTurn(k, c, kin);
				kin.word = 0x0242;
				o = mv::StepTurn(k, c, kin);
				True("the keys' word is as in version 19: the brake's word has the engine's own 0x40 and nothing added",
					o.word == 0x0240 && k.mode == mv::kT_Brake);
			}
			{
				// a keys' word is never touched by the pad's rule
				mv::Turn s;
				mv::TurnCfg c;
				mv::TurnIn in;
				in.view = in.heading = 1.f;
				in.word = 0x0248;
				in.v = 266.f;
				in.runSpeed = 266.f;
				in.dt = kFrame;
				in.haveStick = true;        // a stick's angle left over while the word is the keys': not used
				in.stick = kPi;
				mv::StepTurn(s, c, in);
				Near("a keys' word with a stick's angle given and the pad off: the keys' angle is the direction",
					deg(mv::WrapPi(s.want - 1.f)), 90.0, 0.001);
			}
		}
		// rule 3: the time constant by speed
		{
			mv::TurnCfg c;
			Near("tau standing", mv::TurnTau(c, 0.f, 266.f), 0.14, 1e-6);
			Near("tau at the run speed", mv::TurnTau(c, 266.f, 266.f), 0.29, 1e-6);
			Near("tau at the sprint stays the run's", mv::TurnTau(c, 431.f, 266.f), 0.29, 1e-6);
			Near("tau at the walk speed 119", mv::TurnTau(c, 119.f, 266.f), 0.14 + 0.15 * 119.0 / 266.0, 1e-6);
		}
		// rule 3: D pressed while the view is ahead. Mafia: 45 degrees after 0.2 s, 75 after 0.45, 85 after 0.9.
		auto turned = [&](double fps, double seconds, float v) {
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			in.view = in.heading = 1.f;
			in.word = 0x0248;
			in.v = v;
			in.runSpeed = 266.f;
			in.dt = float(1.0 / fps);
			int frames = int(seconds * fps + 0.5);
			for (int i = 0; i < frames; i++) {
				mv::StepTurn(s, c, in);
				in.heading = s.body;
			}
			return deg(mv::WrapPi(s.body - 1.f));
		};
		Near("D at run speed: degrees turned after 0.2 s", turned(60.0, 0.2, 266.f), 44.8, 0.3);
		Near("D at run speed: after 0.45 s", turned(60.0, 0.45, 266.f), 70.9, 0.3);
		Near("D at run speed: after 0.9 s", turned(60.0, 0.9, 266.f), 86.0, 0.3);
		Near("the same at 120 fps: after 0.45 s", turned(120.0, 0.45, 266.f), 70.9, 0.3);
		Near("the same at 30 fps: after 0.9 s", turned(30.0, 0.9, 266.f), 86.0, 0.3);
		Near("D from standing: share of the turn after 0.4 s", turned(60.0, 0.4, 0.f) / 90.0, 0.943, 0.005);

		// rule 4: what the engine gets; rule 6: no key
		{
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			in.view = in.heading = 2.f;
			in.word = 0x0668;   // right, a turn bit, from the keyboard, running, sneaking
			in.v = 100.f;
			in.runSpeed = 266.f;
			in.dt = kFrame;
			mv::TurnOut o = mv::StepTurn(s, c, in);
			True("the rule: forward is the only direction, the turn bit is cleared, the other bits stay",
				o.word == 0x0641 && s.own && s.mode == mv::kT_Rule && !o.released);
			Near("the rule: the wanted direction is the view plus 90 degrees", deg(mv::WrapPi(s.want - 2.f)), 90.0, 0.001);
			True("the rule: the body has started to turn", mv::WrapPi(s.body - 2.f) > 0.01f);
			float body = s.body;
			in.word = 0x0260;   // no key, and the mouse turns the view
			in.view = 2.5f;
			o = mv::StepTurn(s, c, in);
			True("no key: the body keeps its yaw while the view turns, the word passes without the turn bit",
				s.body == body && o.word == 0x0240 && s.own && s.want < 0.f && s.mode == mv::kT_Rule);
		}
		// A state with the body 90 degrees to the right of the view, as the rule leaves it after D.
		auto turnedRight = [&](mv::Turn& s, mv::TurnIn& in) {
			mv::TurnCfg c;
			s = mv::Turn();
			in = mv::TurnIn();
			in.view = 1.f;
			in.heading = 1.f + kHalfPi;
			in.word = 0x0240;
			in.runSpeed = 266.f;
			in.dt = kFrame;
			mv::StepTurn(s, c, in);
		};
		// rule 8: aim. The body comes to the view in fAimTurnTime, and until then the engine gets the direction
		// nearest to the keys' as seen from the body.
		{
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			turnedRight(s, in);
			True("the body is taken as it stands", s.own && fabs(s.body - (1.f + kHalfPi)) < 1e-6);
			in.toView = true;
			in.word = 0x0141;   // W, walking: the engine's word while aiming
			mv::TurnOut o = mv::StepTurn(s, c, in);
			True("closing, frame 1: W is to the body's left", o.word == 0x0144 && s.mode == mv::kT_Closing && !o.released && s.own);
			Near("closing, frame 1: 75 degrees left to go", deg(mv::WrapPi(s.body - 1.f)), 75.0, 0.01);
			o = mv::StepTurn(s, c, in);
			o = mv::StepTurn(s, c, in);
			o = mv::StepTurn(s, c, in);
			True("closing, frame 4: forward and left", o.word == 0x0145);
			Near("closing, frame 4: 30 degrees left to go", deg(mv::WrapPi(s.body - 1.f)), 30.0, 0.01);
			o = mv::StepTurn(s, c, in);
			True("closing, frame 5: forward", o.word == 0x0141 && !o.released);
			o = mv::StepTurn(s, c, in);
			True("closing: after 0.1 s (frame 6 at 60 fps) the body is the view's and the word passes",
				o.released && !s.own && s.mode == mv::kT_View && o.word == 0x0141 && fabs(s.body - 1.f) < 1e-6);
			o = mv::StepTurn(s, c, in);
			True("aiming on: nothing is written, the word passes with its turn bits", !o.released && !s.own && o.word == 0x0141);
			in.toView = false;
			in.word = 0x0248;
			in.heading = 1.f;
			o = mv::StepTurn(s, c, in);
			True("aim released with D held: the rule again", s.own && s.mode == mv::kT_Rule && o.word == 0x0241);
			// fAimTurnTime 0: at once
			turnedRight(s, in);
			c.aimTurnTime = 0.f;
			in.toView = true;
			o = mv::StepTurn(s, c, in);
			True("fAimTurnTime 0: the body is the view at once", o.released && !s.own);
		}
		// rule 8: attack, and the hold after it
		{
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			turnedRight(s, in);
			in.attacking = true;
			in.word = 0x0248;
			// version 13: at once, so a script that reads the heading when the shot leaves reads the view
			mv::TurnOut o = mv::StepTurn(s, c, in);
			True("attack: the body is the view's in the first frame, the word passes", o.released && !s.own &&
				s.mode == mv::kT_View && o.word == 0x0248 && fabs(s.body - 1.f) < 1e-6 && s.hold == c.attackHold);
			int released = 0;
			for (int i = 0; i < 5; i++) {
				o = mv::StepTurn(s, c, in);
				released += o.released;
			}
			True("attack, the frames after: nothing more to write", released == 0 && !s.own);
			// an attack during an aim's closing ends the closing at once
			turnedRight(s, in);
			in.toView = true;
			in.word = 0x0141;
			o = mv::StepTurn(s, c, in);
			True("aim, frame 1: the closing runs", s.mode == mv::kT_Closing && s.own && !o.released);
			in.attacking = true;
			o = mv::StepTurn(s, c, in);
			True("attack during the closing: the body is the view's at once", o.released && !s.own && s.closeLeft == 0.f &&
				fabs(s.body - 1.f) < 1e-6);
			in.toView = false;
			in.word = 0x0248;
			in.attacking = false;
			in.heading = 1.f;
			bool held = true;
			for (int i = 0; i < 58; i++) {
				o = mv::StepTurn(s, c, in);
				held = held && s.mode == mv::kT_View && o.word == 0x0248 && !s.own;
			}
			True("attack hold: 58 frames after the last attack frame the body is still the view's and D passes", held);
			for (int i = 0; i < 4; i++) o = mv::StepTurn(s, c, in);
			True("attack hold: over after a second, the rule turns the body toward D", s.own && s.mode == mv::kT_Rule &&
				o.word == 0x0241 && s.hold == 0.f);
		}
		// at once: first person, seated, VATS, ...
		{
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			turnedRight(s, in);
			in.snap = true;
			in.word = 0x0248;
			mv::TurnOut o = mv::StepTurn(s, c, in);
			True("at once: released in one frame, the word passes", o.released && !s.own && s.mode == mv::kT_View &&
				o.word == 0x0248 && fabs(s.body - 1.f) < 1e-6);
			o = mv::StepTurn(s, c, in);
			True("at once, the frame after: nothing more to write", !o.released && !s.own);
		}
		// rule 7, the reverse, together with step M2. Returns the seconds after S at which the speed along the
		// old direction passes zero and at which it is 90 % of the run speed the other way.
		struct Reverse { double zero, ninety; int brakeFrames; bool turnedAround, forwardOnly; };
		auto reverse = [&](const mv::WeightCfg& w, bool canBrake) {
			const float run = 266.f, walk = 119.f;
			mv::Weight ws;
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			in.view = in.heading = 0.f;
			in.runSpeed = run;
			in.dt = kFrame;
			in.canBrake = canBrake;
			unsigned passed = 0;
			auto frame = [&](unsigned keys) {
				in.word = keys;
				in.v = ws.v;
				mv::TurnOut o = mv::StepTurn(s, c, in);
				in.heading = s.body;
				passed = mv::StepWeight(ws, w, o.word, mv::WantedSpeed(o.word, walk, run), run, kFrame);
			};
			for (int i = 0; i < 120; i++) frame(0x0241);
			Reverse r = { -1.0, -1.0, 0, fabs(s.body) < 1e-6 && ws.v == run, true };   // steady forward before S
			for (int i = 1; i <= 240; i++) {
				frame(0x0242);
				r.brakeFrames += s.mode == mv::kT_Brake;
				// the engine never sees another direction than forward: held through the brake, passed after it
				r.forwardOnly = r.forwardOnly && (passed & 0x0F) == 1;
				double along = ws.v * cos(double(s.body));
				if (r.zero < 0.0 && along <= 0.0) r.zero = i / 60.0;
				if (r.ninety < 0.0 && along <= -0.9 * run) r.ninety = i / 60.0;
			}
			r.turnedAround = r.turnedAround && fabs(fabs(deg(mv::WrapPi(s.body))) - 180.0) < 1.0;
			return r;
		};
		{
			mv::WeightCfg first;   // the first weights, which the design's times were worked out with
			first.accel = 473.f;
			first.accelSprintLow = 242.f;
			first.accelSprintHigh = 100.f;
			first.stopTime = 0.45f;
			Reverse r = reverse(first, true);
			True("reverse, first weights: the brake comes first, forward is the only direction, the body ends turned around",
				r.brakeFrames >= 24 && r.brakeFrames <= 27 && r.forwardOnly && r.turnedAround);
			Near("reverse, first weights: the speed along the old direction passes zero after", r.zero, 0.53, 0.03);
			Near("reverse, first weights: 90 % the other way after", r.ninety, 0.85, 0.04);
			mv::WeightCfg now;     // the weights of 2026-11-26 (half the first times)
			r = reverse(now, true);
			True("reverse, the weights of 2026-11-26: the brake is half as long", r.brakeFrames >= 12 && r.brakeFrames <= 14 &&
				r.forwardOnly && r.turnedAround);
			Near("reverse, the weights of 2026-11-26: through zero after", r.zero, 0.32, 0.03);
			Near("reverse, the weights of 2026-11-26: 90 % the other way after", r.ninety, 0.58, 0.05);
			// in the air, or without the weight layer: no brake, the plain rule turns the body
			r = reverse(now, false);
			True("reverse without the brake (the air): the rule turns at once", r.brakeFrames == 0 && r.forwardOnly && r.turnedAround);
		}
		// the keys come back during the brake
		{
			mv::Turn s;
			mv::TurnCfg c;
			mv::TurnIn in;
			in.view = in.heading = 0.f;
			in.runSpeed = 266.f;
			in.dt = kFrame;
			in.canBrake = true;
			in.v = 266.f;
			in.word = 0x0241;
			mv::StepTurn(s, c, in);
			in.word = 0x0242;
			mv::TurnOut o = mv::StepTurn(s, c, in);
			True("S at run speed: the brake, no direction is passed, the body keeps its yaw", s.mode == mv::kT_Brake &&
				o.word == 0x0240 && s.body == 0.f);
			in.word = 0x0241;
			o = mv::StepTurn(s, c, in);
			True("W again during the brake: the rule, forward", s.mode == mv::kT_Rule && s.phase == 0 && o.word == 0x0241);
			in.word = 0x0242;
			mv::StepTurn(s, c, in);
			in.word = 0x0240;
			o = mv::StepTurn(s, c, in);
			True("keys released during the brake: an ordinary stop", s.mode == mv::kT_Rule && s.phase == 0 && o.word == 0x0240);
			// 120 degrees is under fPivotAngle: no reverse
			in.word = 0x0241;
			mv::StepTurn(s, c, in);
			in.view = float(120.0 * kRad);
			o = mv::StepTurn(s, c, in);
			True("120 degrees at run speed: the rule turns, no brake", s.mode == mv::kT_Rule && o.word == 0x0241);
		}
		// version 13: the view from what a control frame finds, against the engine's look code as read
		// (engine_model.h, LookYaw) and a script that turns the player the way B42 Recoil does
		{
			True("view: no heading left by the plugin: the heading plus the seated rotation",
				fabsf(mv::ViewYaw(1.f, 0.5f, false, 0.f, false) - 1.5f) < 0.000001f);
			True("view: the heading as the plugin left it: the heading plus the seated rotation",
				fabsf(mv::ViewYaw(1.f, 0.5f, true, 1.f, false) - 1.5f) < 0.000001f);
			True("view: a heading turned since: still the heading plus the seated rotation",
				fabsf(mv::ViewYaw(1.2f, 0.5f, true, 1.f, false) - 1.7f) < 0.000001f);
			True("view: a heading that came with a new place: the heading alone",
				fabsf(mv::ViewYaw(1.2f, 0.5f, true, 1.f, true) - 1.2f) < 0.000001f);
			True("view: a new place with the heading left as it was (setpos): the heading plus the seated rotation",
				fabsf(mv::ViewYaw(1.f, 0.5f, true, 1.f, true) - 1.5f) < 0.000001f);
			True("view: the same heading on the other side of north is not a turned one",
				!mv::HeadingMoved(0.00002f, true, 6.28318f) && mv::HeadingMoved(0.0002f, true, 6.28318f) &&
				!mv::HeadingMoved(3.f, false, 1.f));
			// version 14: a seated rotation the plugin wrote and another plugin cut to its limit of 2 rad (Stewie's
			// Tweaks, at a switch to first person)
			True("cut: the plugin's value beyond 2 rad found at exactly 2 rad on its side is a cut one",
				mv::SeatCut(-2.f, -3.14152f) && mv::SeatCut(2.f, 3.14159f) && mv::SeatCut(2.f, 2.0001f));
			True("cut: a value the limit does not reach is not",
				!mv::SeatCut(2.f, 2.f) && !mv::SeatCut(2.f, 1.5708f) && !mv::SeatCut(-2.f, -1.9f) && !mv::SeatCut(0.f, 0.f));
			True("cut: the limit on the other side, or another value, is another writer's",
				!mv::SeatCut(2.f, -3.f) && !mv::SeatCut(-2.f, 3.f) && !mv::SeatCut(1.99999f, 3.f) && !mv::SeatCut(0.f, 3.f) &&
				!mv::SeatCut(-3.f, -3.f));
			// version 15: a seated rotation the plugin wrote and the engine cleared (a seat taken, a sit ended)
			True("cleared: exactly zero where the plugin wrote an angle is the engine's clearing",
				mv::SeatCleared(0.f, 3.08374f) && mv::SeatCleared(0.f, -0.7087f) && mv::SeatCleared(0.f, 0.0002f));
			True("cleared: another value, or zero where the plugin wrote zero, is not",
				!mv::SeatCleared(0.00001f, 3.f) && !mv::SeatCleared(2.f, 3.f) && !mv::SeatCleared(0.f, 0.f) &&
				!mv::SeatCleared(0.f, 0.00005f));
			True("cleared: the body stays with the view for two seconds afterwards", mv::kSeatHold == 2.f);
			const float here[3] = { -69890.f, 2070.f, 4000.f }, stride[3] = { -69890.f, 2114.f, 4000.f },
				door[3] = { -69890.f, 2070.f + 257.f, 4000.f }, inside[3] = { 512.f, -300.f, 64.f };
			True("place: a frame of sprinting is not a new place, 257 units and another cell are",
				!mv::FarApart(here, here) && !mv::FarApart(here, stride) && mv::FarApart(here, door) && mv::FarApart(here, inside));
			{
				mv::Turn s;
				s.own = true;
				s.body = 1.f;
				s.phase = 2;
				s.closeLeft = 0.05f;
				s.hold = 0.4f;
				mv::PlaceTurn(s, 7.f);
				True("place: the body takes the heading, a reverse and a closing end, the attack hold stays",
					fabsf(s.body - (7.f - 6.2831853f)) < 0.00001f && s.phase == 0 && s.closeLeft == 0.f && s.hold == 0.4f && s.own);
			}
			// The plugin's control frame around StepTurn, with the game's two fields as floats. `rule` 13: the
			// engine's turn is patched (it reads the heading without the seated rotation while the plugin holds the
			// view) and the view is the heading plus the seated rotation. 12: the engine as it is, and a heading
			// the plugin did not leave is the view. 11: the engine as it is, the heading plus the seated rotation.
			struct Sim {
				float heading = 1.f, seat = 0.f, left = 0.f, view = 1.f;
				bool have = false;
				int rule = 13;
				mv::Turn s;
				mv::TurnCfg c;
				// a script between two control frames, as B42 Recoil's: read the heading, write it back with an angle added
				void Script(float angle) { heading = model::Angle2Pi(heading + angle); }
				void Control(unsigned word, float mouse, bool attacking = false) {
					model::LookYaw(heading, seat, mouse, 0, 0, rule == 13 && have);
					mv::TurnIn in;
					in.heading = heading;
					in.view = rule == 12 && mv::HeadingMoved(heading, have, left) ? mv::Wrap2Pi(heading)
						: mv::ViewYaw(heading, seat, have, left, false);
					in.word = word;
					in.dt = 1.f / 60.f;
					in.runSpeed = 266.f;
					in.v = (word & 0xF) ? 266.f : 0.f;
					in.attacking = attacking;
					mv::TurnOut o = mv::StepTurn(s, c, in);
					if (o.released) {
						heading = in.view;
						seat = 0.f;
						have = false;
					}
					else if (s.own) {
						heading = s.body;
						seat = mv::WrapPi(in.view - s.body);
						have = true;
						left = heading;
					}
					view = mv::Wrap2Pi(heading + seat);
				}
			};
			for (int rule = 13; rule >= 11; rule--) {
				Sim g;
				g.rule = rule;
				for (int i = 0; i < 150; i++) g.Control(0x0248, 0.f);                    // D: the body goes 90 degrees right
				bool bodyRight = fabsf(g.seat + float(90.0 * kRad)) < 0.001f && fabsf(mv::WrapPi(g.view - 1.f)) < 0.0001f;
				float last = g.view, worst = 0.f, first = 0.f;
				for (int i = 0; i < 60; i++) {
					g.Control(0x0240, 0.003f);                                           // standing, the mouse turns the view
					float step = fabsf(mv::WrapPi(g.view - last));
					if (i == 0) first = step;
					if (step > worst) worst = step;
					last = g.view;
				}
				if (rule == 11) {
					// the fault of version 11's first run: the first mouse frame moves the view by the seated rotation
					Near("version 11's rule: the first mouse frame moves the view by 90 degrees less the mouse, rad",
						first, 90.0 * kRad - 0.003, 0.001);
					continue;
				}
				char name[160];
				_snprintf_s(name, sizeof(name), _TRUNCATE, "version %d's rule, mouse with the body turned: 90 degrees right before it",
					rule);
				True(name, bodyRight);
				Near("  60 mouse frames of 0.003 rad, standing, body 90 degrees from the view: the view has moved, rad",
					mv::WrapPi(g.view - 1.f), 0.18, 0.0002);
				Near("  the largest step of the view in one frame, rad", worst, 0.003, 0.00005);
				for (int i = 0; i < 60; i++) {
					g.Control(0x0248, -0.003f);                                          // running D, the mouse turns it back
					float step = fabsf(mv::WrapPi(g.view - last));
					if (step > worst) worst = step;
					last = g.view;
				}
				Near("  60 mouse frames back while running D: the view is where it was, rad", mv::WrapPi(g.view - 1.f), 0.0, 0.0002);
				Near("  the largest step of the view in one frame, rad", worst, 0.003, 0.00005);
				// a script turns the player while the body is 90 degrees from the view (no mouse)
				float before = g.view;
				g.Script(0.003f);
				g.Control(0x0248, 0.f);
				float jump = mv::WrapPi(g.view - before);
				if (rule == 12) {
					// the fault of version 12's run: the script's heading is taken as the view
					Near("  version 12's rule: a script's turn of 0.003 rad moves the view to the body, rad", jump,
						90.0 * kRad + 0.003, 0.08);   // the body lags the view by what the mouse just turned
					continue;
				}
				Near("  a script's turn of 0.003 rad with the body turned moves the view by it, rad", jump, 0.003, 0.00002);
				worst = 0.f;
				last = g.view;
				for (int i = 0; i < 30; i++) {
					g.Script(i < 15 ? 0.004f : -0.004f);                                 // a recoil and its return
					g.Control(0x0248, 0.f);
					float step = fabsf(mv::WrapPi(g.view - last));
					if (step > worst) worst = step;
					last = g.view;
				}
				Near("  a recoil of 15 frames and its return while running D: the view is where it was, rad",
					mv::WrapPi(g.view - before), 0.003, 0.0002);
				Near("  the largest step of the view in one frame, rad", worst, 0.004, 0.00005);
				True("  the body is still about 90 degrees right of the view", fabsf(g.seat + float(90.0 * kRad)) < 0.1f);
				// the mouse and a script in one frame, the script first and the script last
				before = g.view;
				g.Script(0.004f);
				g.Control(0x0248, 0.003f);
				Near("  a script's 0.004 and then the mouse's 0.003 in one frame: the view moves by both, rad",
					mv::WrapPi(g.view - before), 0.007, 0.00002);
				before = g.view;
				model::LookYaw(g.heading, g.seat, 0.003f, 0, 0, true);
				g.Script(0.004f);
				g.Control(0x0248, 0.f);
				Near("  the mouse's 0.003 and then a script's 0.004: the same, rad", mv::WrapPi(g.view - before), 0.007, 0.00002);
				// aim with the body turned: the closing takes the mouse and a script the same way
				before = g.view;
				g.s.hold = 1.f;
				for (int i = 0; i < 3; i++) {
					g.Script(0.002f);
					g.Control(0x0248, 0.003f);
				}
				True("  three frames into the closing the body is not yet the view's", g.s.mode == mv::kT_Closing && g.have);
				Near("  3 frames of mouse and script while the body closes to the view: the view has moved, rad",
					mv::WrapPi(g.view - before), 0.015, 0.0002);
			}
			// The shot of version 12's run (reference/wildcard/p2/v12/de/e-P, frames 71853 to 71856): S held, the
			// body 180 degrees from the view, an attack starts, and control frames later B42 Recoil reads the
			// heading (the shot leaves) and writes it back 0.00314 rad further.
			{
				Sim g;
				g.heading = g.view = 1.57532f;
				for (int i = 0; i < 300; i++) g.Control(0x0242, 0.f);                    // S: the body turns around
				True("the shot: before it the body is 180 degrees from the view",
					fabsf(fabsf(mv::WrapPi(g.heading - g.view)) - 3.14159f) < 0.02f && fabsf(g.view - 1.57532f) < 0.0001f);
				g.Control(0x0242, 0.f, true);                                            // the attack's first control frame
				True("the shot: in the attack's first control frame the heading is the view and the seated rotation zero",
					fabsf(g.heading - 1.57532f) < 0.0001f && g.seat == 0.f && !g.have);
				g.Control(0x0242, 0.f, true);
				float read = g.heading;                                                  // what the script takes as its origin
				g.Script(0.00314f);
				g.Control(0x0242, 0.f, true);
				Near("the shot: the script read the view as the heading, rad", read, 1.57532, 0.0001);
				Near("the shot: its recoil moves the view by 0.00314 rad", mv::WrapPi(g.view - 1.57532f), 0.00314, 0.00002);
			}
		}
		// the settings
		{
			const char* text = "[Turn]\nbEnable = 1\nfTurnTauRun = 0.2\nfPivotAngle = 200\niStates = 0\n";
			static cfg::Ini ini;
			True("INI with [Turn] parses", ini.Parse(text, strlen(text)));
			cfg::Settings s = cfg::Load(ini), d;
			True("[Turn] read: on, tau 0.2, the reverse angle cut to 180, weapon out only", s.turnEnable && s.turn.tauRun == 0.2f &&
				s.turn.pivotAngle == 180.f && s.turnStates == 0);
			True("[Turn] missing keys keep the start values", s.turn.tauStand == 0.14f && s.turn.aimTurnTime == 0.1f &&
				s.turn.attackHold == 1.f);
			True("[Turn] built in: off, every third-person state, 0.29 s, 135 degrees", !d.turnEnable && d.turnStates == 1 &&
				d.turn.tauRun == 0.29f && d.turn.pivotAngle == 135.f);
			True("the speed layer does not see [Turn]", !cfg::MoveDiffers(s, d));
			char notes[512];
			True("a reverse angle outside the design range is reported", cfg::DesignNotes(ini, notes, sizeof(notes)) == 1 &&
				strstr(notes, "[Turn] fPivotAngle"));
		}
	}

	// Version 17: the aim side for every body and the dynamic camera (docs/camera-design.md, "Dynamic camera")
	{
		cfg::Settings d;
		const cam::DynCfg& c = d.dyn;
		True("built-in values: aim side 38, [Dynamic] off, strength 1", d.aimSide == 38.f && !d.dynEnable && c.strength == 1.f);
		True("built-in rows: drawn +6 -3 -15 0 in 0.6 s, sneak +4 0 -15 0 in 0.6 s, sprint 0 -2 +12 +4 in 0.8 s",
			c.drawn.side == 6.f && c.drawn.height == -3.f && c.drawn.distance == -15.f && c.drawn.fov == 0.f && c.drawn.time == 0.6f &&
			c.sneak.side == 4.f && c.sneak.height == 0.f && c.sneak.distance == -15.f && c.sneak.fov == 0.f && c.sneak.time == 0.6f &&
			c.sprint.side == 0.f && c.sprint.height == -2.f && c.sprint.distance == 12.f && c.sprint.fov == 4.f &&
			c.sprint.time == 0.8f);
		True("built-in motion layer: forward 10, backward 6, side 6, FOV 2 in 0.25 s; limits 10, 10, 20, 6",
			c.trailForward == 10.f && c.trailBackward == 6.f && c.trailSide == 6.f && c.trailFov == 2.f && c.trailTime == 0.25f &&
			c.maxSide == 10.f && c.maxIn == 10.f && c.maxOut == 20.f && c.maxFov == 6.f);
		// item 1: the side goes from the rest side to the aim side with the aim weight (pose B: 50 to 38)
		Near("pose B at rest: side 50", cam::AimSide(50.f, d.aimSide, 0.f), 50.0, 0.0);
		Near("pose B at half the aim weight: side 44", cam::AimSide(50.f, d.aimSide, 0.5f), 44.0, 1e-5);
		Near("pose B at full aim: side 38, the aim picture of now", cam::AimSide(50.f, d.aimSide, 1.f), 38.0, 0.0);
		Near("the rest side of now with the aim side 38: nothing moves", cam::AimSide(d.restSide, d.aimSide, 0.7f), 38.0, 0.0);

		// item 5: the spring. 95 % of a step after its time, at every frame rate, with no overshoot.
		auto run = [](float time, double seconds, double fps, float target = 1.f, cam::Spring s = cam::Spring()) {
			int frames = int(seconds * fps + 0.5);
			for (int i = 0; i < frames; i++) cam::StepSpring(s, target, time, float(1.0 / fps));
			return s;
		};
		Near("spring, time 0.6 s: 95 % of the way after 0.6 s at 60 fps", run(0.6f, 0.6, 60.0).x, 0.95, 0.0005);
		Near("the same at 30 fps", run(0.6f, 0.6, 30.0).x, 0.95, 0.0005);
		Near("the same at 150 fps", run(0.6f, 0.6, 150.0).x, 0.95, 0.0005);
		Near("spring, time 0.25 s: 95 % after 0.25 s", run(0.25f, 0.25, 60.0).x, 0.95, 0.0005);
		Near("spring, time 0.6 s: half the way after 0.212 s (w t = 1.678)", run(0.6f, 1.678 / (4.7439 / 0.6), 1000.0).x, 0.5, 0.003);
		Near("spring: at the target after three times its time", run(0.6f, 1.8, 60.0).x, 1.0, 0.0001);
		{
			cam::Spring s;
			float top = 0.f, firstStep = 0.f, worstJump = 0.f, lastStep = 0.f;
			for (int i = 0; i < 300; i++) {
				float before = s.x;
				cam::StepSpring(s, 1.f, 0.6f, 1.f / 60.f);
				float step = s.x - before;
				if (i == 0) firstStep = step;
				if (i > 0 && fabsf(step - lastStep) > worstJump) worstJump = fabsf(step - lastStep);
				lastStep = step;
				if (s.x > top) top = s.x;
			}
			True("spring from rest: never past the target", top <= 1.f);
			True("spring from rest: the first frame moves under 1 % of the way (no jump at the start)", firstStep > 0.f &&
				firstStep < 0.01f);
			True("spring: the step changes by under 2 % of the way from frame to frame (no kink)", worstJump < 0.02f);
			// the target turns back halfway: the value goes on for a moment and turns without a kink
			cam::Spring t = run(0.6f, 0.2, 60.0);
			float rising = t.v, peak = t.x, low = t.x;
			worstJump = 0.f;
			lastStep = t.v / 60.f;
			for (int i = 0; i < 300; i++) {
				float before = t.x;
				cam::StepSpring(t, 0.f, 0.6f, 1.f / 60.f);
				float step = t.x - before;
				if (fabsf(step - lastStep) > worstJump) worstJump = fabsf(step - lastStep);
				lastStep = step;
				if (t.x > peak) peak = t.x;
				if (t.x < low) low = t.x;
			}
			// a ramp that turned back at this rate would change its step by 8 % of the way in one frame
			True("spring, the target turned back while the value rose: it was rising", rising > 0.5f);
			True("spring, turned back: the step changes by under 2 % of the way from frame to frame", worstJump < 0.02f);
			True("spring, turned back: back at zero, never under it", fabsf(t.x) < 0.0001f && low >= 0.f && peak < 0.6f);
		}
		{
			cam::Spring s;
			s.x = 0.3f;
			cam::StepSpring(s, 1.f, 0.6f, 0.f);
			Near("spring: no time passed (a menu), the value stays", s.x, 0.3, 1e-6);
			cam::StepSpring(s, 1.f, 0.f, 1.f / 60.f);
			True("spring: a time of 0 is a jump", s.x == 1.f && s.v == 0.f);
		}

		// item 2: the sprint's weight from the speed over the run speed
		Near("sprint weight at the run speed", cam::SprintWeight(1.f, c.sprintFrom, c.sprintFull), 0.0, 0.0);
		Near("sprint weight at 1.05 times", cam::SprintWeight(1.05f, c.sprintFrom, c.sprintFull), 0.0, 1e-6);
		Near("sprint weight at 1.175 times: half", cam::SprintWeight(1.175f, c.sprintFrom, c.sprintFull), 0.5, 1e-5);
		Near("sprint weight at 1.30 times", cam::SprintWeight(1.3f, c.sprintFrom, c.sprintFull), 1.0, 1e-6);
		Near("sprint weight at the list's sprint, 1.62 times", cam::SprintWeight(1.62f, c.sprintFrom, c.sprintFull), 1.0, 0.0);
		Near("sprint weight with both ends equal: a switch", cam::SprintWeight(1.2f, 1.1f, 1.1f), 1.0, 0.0);

		// items 2 and 3 after the springs have come to rest (3 s at 60 fps)
		auto settle = [](const cam::DynCfg& cfg_, bool drawn, bool sneaking, float forward, float right, double seconds = 3.0) {
			cam::DynState s;
			cam::DynIn in;
			in.drawn = drawn;
			in.sneaking = sneaking;
			in.forward = forward;
			in.right = right;
			in.dt = 1.f / 60.f;
			for (int i = 0; i < int(seconds * 60.0 + 0.5); i++) cam::StepDynamic(s, cfg_, in);
			return cam::DynamicOut(s, cfg_);
		};
		cam::DynOut o = settle(c, false, false, 0.f, 0.f);
		True("standing, holstered: the rest pose", o.side == 0.f && o.height == 0.f && o.distance == 0.f && o.fov == 0.f &&
			o.trailSide == 0.f);
		o = settle(c, true, false, 0.f, 0.f);
		Near("weapon drawn: side +6", o.side, 6.0, 0.001);
		Near("weapon drawn: height -3", o.height, -3.0, 0.001);
		Near("weapon drawn: distance -15", o.distance, -15.0, 0.001);
		Near("weapon drawn: FOV +0", o.fov, 0.0, 0.001);
		o = settle(c, true, true, 0.f, 0.f);
		Near("drawn and sneaking: side +10", o.side, 10.0, 0.001);
		Near("drawn and sneaking: distance -30", o.distance, -30.0, 0.001);
		o = settle(c, false, false, 1.f, 0.f);
		Near("running forward: the camera trails 10 units", o.distance, 10.0, 0.001);
		Near("running forward: FOV +2", o.fov, 2.0, 0.001);
		True("running forward: no side, no height", o.side == 0.f && o.trailSide == 0.f && o.height == 0.f);
		o = settle(c, false, false, -1.f, 0.f);
		Near("running backward: 6 units closer", o.distance, -6.0, 0.001);
		o = settle(c, false, false, 0.f, 1.f);
		Near("a side step to the right at the run speed: the camera 6 units to the left", o.trailSide, -6.0, 0.001);
		Near("a side step: the distance stays", o.distance, 0.0, 0.001);
		o = settle(c, false, false, 0.f, -1.f);
		Near("a side step to the left: 6 units to the right", o.trailSide, 6.0, 0.001);
		o = settle(c, false, false, 1.62f, 0.f);
		Near("the sprint forward: distance +12 and the trail's 16.2", o.distance, 28.2, 0.001);
		Near("the sprint forward: FOV +4 and the trail's 3.24", o.fov, 7.24, 0.001);
		Near("the sprint forward: height -2", o.height, -2.0, 0.001);
		o = settle(c, false, false, 0.f, 3.f);
		Near("a side speed of three times the run speed: the limit, 10 units", o.trailSide, -10.0, 0.001);
		o = settle(c, false, false, 3.f, 0.f);
		Near("three times the run speed forward: the trail's limit 20 and the sprint's 12", o.distance, 32.0, 0.001);
		Near("the same: the trail's FOV limit 6 and the sprint's 4", o.fov, 10.0, 0.001);
		o = settle(c, false, false, -3.f, 0.f);
		Near("three times the run speed backward: the limit, 10 closer, and the sprint's 12", o.distance, 2.0, 0.001);
		{
			cam::DynCfg strong = c, none = c;
			strong.strength = 2.f;
			none.strength = 0.f;
			o = settle(strong, true, false, 1.f, 0.f);
			Near("strength 2, drawn and running: side +12", o.side, 12.0, 0.001);
			Near("strength 2, drawn and running: distance -30 and the trail's 20", o.distance, -10.0, 0.001);
			Near("strength 2: FOV +4 from the trail", o.fov, 4.0, 0.001);
			o = settle(strong, false, false, 1.62f, 0.f);
			Near("strength 2, the sprint: the trail stops at its limit, 24 + 20", o.distance, 44.0, 0.001);
			o = settle(none, true, true, 1.62f, 1.f);
			True("strength 0: the rest pose in every state", o.side == 0.f && o.height == 0.f && o.distance == 0.f && o.fov == 0.f &&
				o.trailSide == 0.f);
		}
		// the rows' times: 95 % of the way after the row's time
		o = settle(c, true, false, 0.f, 0.f, 0.6);
		Near("weapon drawn for 0.6 s: 95 % of the side", o.side, 5.7, 0.005);
		o = settle(c, false, false, 1.f, 0.f, 0.25);
		Near("running forward for 0.25 s: 95 % of the trail", o.distance, 9.5, 0.01);
		o = settle(c, false, false, 1.62f, 0.f, 0.8);
		Near("sprinting for 0.8 s: 95 % of the row's height", o.height, -1.9, 0.005);
		// the same at 163 frames a second
		{
			cam::DynState s;
			cam::DynIn in;
			in.drawn = true;
			in.forward = 1.f;
			in.dt = 1.f / 163.f;
			for (int i = 0; i < 98; i++) cam::StepDynamic(s, c, in);     // 0.601 s
			Near("at 163 fps, weapon drawn for 0.6 s: 95 % of the side", cam::DynamicOut(s, c).side, 5.7, 0.01);
		}
		// a number that is none changes nothing
		{
			cam::DynState s;
			cam::DynIn in;
			in.forward = float(nan(""));
			in.right = float(nan(""));
			in.dt = 1.f / 60.f;
			for (int i = 0; i < 60; i++) cam::StepDynamic(s, c, in);
			cam::DynOut n = cam::DynamicOut(s, c);
			True("a travel that is not a number moves nothing", n.distance == 0.f && n.trailSide == 0.f && n.fov == 0.f);
		}
		// item 4: the aim takes its share away
		Near("the layers' share at rest", cam::DynGate(0.f), 1.0, 0.0);
		Near("the layers' share at half the aim weight", cam::DynGate(0.5f), 0.5, 0.0);
		Near("the layers' share at full aim: nothing", cam::DynGate(1.f), 0.0, 0.0);
		Near("an aim weight above 1: nothing", cam::DynGate(1.5f), 0.0, 0.0);
		// the FOV at aim with the layers on: the rest FOV carries the layers' share, the aim FOV is the one of now
		Near("aim FOV at full aim with the sprint's FOV on the rest: the rifle's 40.43",
			cam::AimFov(d.restFov + 7.24f * cam::DynGate(1.f), d.zoomRifle, 1.f), 40.43, 0.01);
		Near("rest FOV while sprinting forward: 97.24", cam::RestScaled(75.f, d.restFov + 7.24f * cam::DynGate(0.f), 75.f), 97.24,
			0.001);

		// the settings
		const char* text = "[Aim]\nfSide = 42\n[Dynamic]\nbEnable = 1\nfStrength = 2\nfDrawnSide = 8\nfSneakDistance = -20\n"
			"fSprintFOV = -3\nfSprintTime = 1.2\nfSprintFrom = 1.1\nfTrailSide = 4\nfTrailTime = 0.3\nfTrailMaxOut = 25\n";
		static cfg::Ini ini;
		True("INI with [Aim] fSide and [Dynamic] parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("[Aim] fSide and [Dynamic] read", s.aimSide == 42.f && s.dynEnable && s.dyn.strength == 2.f && s.dyn.drawn.side == 8.f &&
			s.dyn.sneak.distance == -20.f && s.dyn.sprint.fov == -3.f && s.dyn.sprint.time == 1.2f && s.dyn.sprintFrom == 1.1f &&
			s.dyn.trailSide == 4.f && s.dyn.trailTime == 0.3f && s.dyn.maxOut == 25.f);
		True("[Dynamic] missing keys keep the start values", s.dyn.drawn.height == -3.f && s.dyn.sneak.side == 4.f &&
			s.dyn.sprint.distance == 12.f && s.dyn.sprintFull == 1.3f && s.dyn.trailForward == 10.f && s.dyn.maxFov == 6.f);
		char notes[512];
		True("values inside the design ranges write no note", cfg::DesignNotes(ini, notes, sizeof(notes)) == 0);
		const char* wide = "[Camera]\nfRestDistance = 110\n[Aim]\nfSide = 60\n[Dynamic]\nfStrength = 3\nfDrawnTime = 0.05\n";
		static cfg::Ini w;
		True("INI with values outside the ranges parses", w.Parse(wide, strlen(wide)));
		True("rest distance 110 is inside the range now; aim side 60, strength 3 and a row time of 0.05 s are reported",
			cfg::DesignNotes(w, notes, sizeof(notes)) == 3 && strstr(notes, "[Aim] fSide") && strstr(notes, "[Dynamic] fStrength") &&
			strstr(notes, "[Dynamic] fDrawnTime") && !strstr(notes, "fRestDistance"));
		True("they still apply", cfg::Load(w).aimSide == 60.f && cfg::Load(w).dyn.strength == 3.f);
		const char* v16ini = "[Camera]\nbEnable = 1\nfRestSide = 50\n[Aim]\nbEnable = 1\n[Turn]\nbEnable = 1\n";
		static cfg::Ini old;
		True("an INI of version 16 parses", old.Parse(v16ini, strlen(v16ini)));
		cfg::Settings v16 = cfg::Load(old);
		True("an INI of version 16: aim side 38 whatever the rest side, [Dynamic] off", v16.aimSide == 38.f && !v16.dynEnable);
		True("an INI of version 16: the view stays at a getting up", v16.turnGetUp);
		True("the move layer does not see [Dynamic]", !cfg::MoveDiffers(s, d));
		// the project's own settings file: every key is read (the reader kept 96 until version 16)
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			True("plugin\\NVCombat.ini opens (the test runs in plugin\\)", file != nullptr);
			if (file) {
				static char buf[65536];
				size_t len = fread(buf, 1, sizeof(buf), file);
				fclose(file);
				static cfg::Ini shipped;
				float v = -1.f;
				True("the settings file is shorter than the plugin's buffer", len < sizeof(buf));
				True("the settings file parses", shipped.Parse(buf, len));
				True("its first key and its last key are read", shipped.Find("Camera", "bEnable", v) &&
					shipped.Find("Debug", "iProbeSwap", v));
				cfg::Settings f = cfg::Load(shipped);
				True("the settings file holds the design's start values for version 17", f.aimSide == 38.f && !f.dynEnable &&
					f.dyn.strength == 1.f && f.dyn.drawn.side == 6.f && f.dyn.sneak.distance == -15.f && f.dyn.sprint.fov == 4.f &&
					f.dyn.sprintFull == 1.3f && f.dyn.trailBackward == 6.f && f.dyn.maxOut == 20.f && f.turnGetUp);
				True("the settings file writes no note", cfg::DesignNotes(shipped, notes, sizeof(notes)) == 0);
			}
		}
	}

	// Version 17: the getting up after a knockdown (docs/movement-design.md, "M3", "The getting up")
	{
		const float kPos[3] = { 100.f, 200.f, 30.f }, kFar[3] = { 100.f, 500.f, 30.f }, kNear[3] = { 103.f, 200.f, 30.f };
		Near("the heading moved by 1.5387 rad at the same place: the engine's turn", mv::GetUpTurn(2.5387f, 1.f, kPos, kPos), 1.5387,
			1e-5);
		Near("a heading that did not move: no turn", mv::GetUpTurn(1.f, 1.f, kPos, kPos), 0.0, 0.0);
		Near("a heading 0.00005 rad off: no turn", mv::GetUpTurn(1.00005f, 1.f, kPos, kPos), 0.0, 0.0);
		Near("the body slid 3 units in the frame: still the engine's turn", mv::GetUpTurn(0.9227f, 1.f, kNear, kPos), -0.0773, 1e-5);
		Near("a heading that came with another place (300 units): no turn", mv::GetUpTurn(2.5f, 1.f, kFar, kPos), 0.0, 0.0);
		Near("a turn across north: the short way", mv::GetUpTurn(0.1f, 6.2f, kPos, kPos), 0.1 + 6.2831853 - 6.2, 1e-5);
		Near("the seated rotation that gives a turn of 1.5387 back, body and view together before", mv::GetUpSeat(0.f, 1.5387f),
			-1.5387, 1e-6);
		Near("the same with the body 90 degrees right of the view before", mv::GetUpSeat(-1.5708f, -0.0773f), -1.4935, 1e-5);
		Near("the result is kept within a half turn", mv::GetUpSeat(3.f, -0.5f), 3.5 - 6.2831853, 1e-5);
		// The three takes of version 15's run through the engine's model: the state goes 1, 5, 5, 6, 0; the engine
		// writes the heading at 5 to 6; the plugin's camera frame gives the angle back.
		struct Take { const char* name; float heading, seat, lie; };
		const Take takes[] = {
			{ "push90 (+88.16 degrees), the body 90 degrees right of the view", 3.5708f, -1.5708f, 1.5387f },
			{ "push180 (-4.43 degrees), the body 180 degrees from the view", 5.1416f, -3.1416f, -0.0773f },
			{ "a knockdown with body and view together (-14.9 degrees)", 2.f, 0.f, -0.26f },
			{ "a body that came to lie the other way round, heading near north", 6.2f, 0.4f, 3.1f },
		};
		for (const Take& t : takes) {
			float heading = t.heading, seat = t.seat, view = mv::Wrap2Pi(heading + seat), worst = 0.f, before = heading;
			const int states[] = { 0, 1, 1, 5, 5, 6, 6, 0 };
			float turns = 0.f;
			for (int i = 1; i < 8; i++) {
				model::GetUpWrite(heading, states[i - 1], states[i], t.lie);
				// (the control frames pass the view to the heading's setter in every knocked state, and it takes
				// none of them: checked below)
				// the camera frame of version 17
				if (states[i] != 0) {
					float turn = mv::GetUpTurn(heading, before, kPos, kPos);
					if (turn != 0.f) {
						seat = mv::GetUpSeat(seat, turn);
						turns += turn;
					}
				}
				before = heading;
				float off = fabsf(mv::WrapPi(mv::Wrap2Pi(heading + seat) - view));
				if (off > worst) worst = off;
			}
			printf("     %s:\n", t.name);
			Near("  the view never moved, rad", worst, 0.0, 0.00002);
			Near("  the angle given back is the engine's, rad", turns, mv::WrapPi(t.lie), 0.00002);
			Near("  the body took the turn, rad", mv::WrapPi(heading - t.heading), mv::WrapPi(t.lie), 0.00002);
		}
		True("the setter takes a heading only from a standing, living player", model::SetterTakes(0, 0) && model::SetterTakes(0, 4) &&
			!model::SetterTakes(1, 0) && !model::SetterTakes(5, 0) && !model::SetterTakes(6, 0) && !model::SetterTakes(0, 1));
		// the switch
		const char* text = "[Turn]\nbEnable = 1\nbGetUpKeepsView = 0\n";
		static cfg::Ini ini;
		True("INI with bGetUpKeepsView parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini), d;
		True("bGetUpKeepsView read as 0; built in: 1", !s.turnGetUp && d.turnGetUp);
		True("the speed layer does not see it", !cfg::MoveDiffers(s, d));
	}

	// Version 18: the aim height of every body and the view key (docs/camera-design.md, "Aim height" and "The
	// view key and the chase distance")
	{
		cfg::Settings d;
		True("built-in value: aim height -15, the rest height of now", d.aimHeight == -15.f && d.aimHeight == d.restHeight);
		// pose C (rest height -22): the height goes to the aim height with the aim weight
		Near("pose C at rest: height -22", cam::AimHeight(-22.f, d.aimHeight, 14.f, 0.f, 0.f), -22.0, 0.0);
		Near("pose C at half the aim weight: -18.5", cam::AimHeight(-22.f, d.aimHeight, 14.f, 0.5f, 0.f), -18.5, 1e-5);
		Near("pose C at full aim: -15, the aim height of now", cam::AimHeight(-22.f, d.aimHeight, 14.f, 1.f, 0.f), -15.0, 1e-5);
		Near("pose C at full aim with the take's start value: -10", cam::AimHeight(-22.f, -10.f, 14.f, 1.f, 0.f), -10.0, 1e-5);
		Near("the same in the sneak walk: the raise of 14 on top", cam::AimHeight(-22.f, -10.f, 14.f, 1.f, 1.f), 4.0, 1e-5);
		Near("at half the aim weight in the sneak walk: half of both", cam::AimHeight(-22.f, -10.f, 14.f, 0.5f, 1.f), -9.0, 1e-5);
		Near("at rest in the sneak walk: the rest height", cam::AimHeight(-22.f, -10.f, 14.f, 0.f, 1.f), -22.0, 0.0);
		Near("an aim weight above 1 gives the aim height", cam::AimHeight(-22.f, -10.f, 0.f, 1.5f, 0.f), -10.0, 1e-5);
		Near("an aim height under the rest height is followed too", cam::AimHeight(-15.f, -20.f, 0.f, 0.5f, 0.f), -17.5, 1e-5);
		Near("the rest height of now with the built-in aim height: nothing moves",
			cam::AimHeight(d.restHeight, d.aimHeight, 0.f, 0.7f, 0.f), -15.0, 0.0);
		// the side and the height share one weight: pose C's side 55 to 38 and height -22 to -10 at a = 0.25
		Near("pose C a quarter into the aim: the same share of the side's way and of the height's",
			(55.0 - cam::AimSide(55.f, 38.f, 0.25f)) / 17.0, (cam::AimHeight(-22.f, -10.f, 0.f, 0.25f, 0.f) + 22.0) / 12.0, 1e-5);

		// the distance of a frame while the view key is down
		Near("key up: the dynamic camera's distance", cam::HeldDistance(false, 140.f, 141.f), 141.0, 0.0);
		Near("key down: the distance the engine has", cam::HeldDistance(true, 140.f, 141.f), 140.0, 0.0);
		Near("key down, an engine value of 0: not taken", cam::HeldDistance(true, 0.f, 141.f), 141.0, 0.0);
		Near("key down, an engine value that is not a number: not taken",
			cam::HeldDistance(true, std::numeric_limits<float>::quiet_NaN(), 141.f), 141.0, 0.0);
		Near("key down, an engine value of 50000: not taken", cam::HeldDistance(true, 50000.f, 141.f), 141.0, 0.0);

		// The engine's view key (engine_model.h, ViewKeyFrame) against the distance the plugin writes, in a run
		// like the one of version 17's take: the measured travel changes by about 0.01 of the run speed from frame
		// to frame, so the trail's distance changes in every frame. Each frame is the player's update with the
		// key, then the camera frame, which writes the chase distance. Rule 17 writes the dynamic camera's
		// distance in every frame; rule 18 keeps the engine's while the vanity flag is set.
		struct Tap { bool switched; int moved; };
		auto tap = [](int rule, int framesDown, bool running) {
			cam::DynCfg c;
			cam::DynState s;
			model::ViewKey key;
			float chase = 130.f;
			Tap r = { false, 0 };
			for (int i = 0; i < 260; i++) {
				bool down = i >= 200 && i < 200 + framesDown;
				if (model::ViewKeyFrame(key, down, chase, 1.f / 60.f)) r.switched = true;
				cam::DynIn in;
				in.dt = 1.f / 60.f;
				in.forward = running ? 1.f + 0.005f * float((i * 7) % 5 - 2) : 0.f;      // 0.99 to 1.01
				cam::StepDynamic(s, c, in);
				float wanted = 130.f + cam::DynamicOut(s, c).distance;
				float dist = rule >= 18 ? cam::HeldDistance(key.flag, chase, wanted) : wanted;
				if (key.flag && dist != chase) r.moved++;                               // written while the key is down
				chase = dist;
			}
			return r;
		};
		Tap t = tap(17, 4, true);
		True("version 17, a tap of 4 frames in a run: the distance was written in each of them and the view did not switch",
			!t.switched && t.moved == 4);
		t = tap(18, 4, true);
		True("version 18, the same tap: no write while the key is down, and the view switches", t.switched && t.moved == 0);
		t = tap(18, 12, true);
		True("version 18, a press of 0.2 s in a run: the view switches", t.switched && t.moved == 0);
		t = tap(18, 18, true);
		True("version 18, a press of 0.3 s: the engine's hold, no switch", !t.switched && t.moved == 0);
		True("standing, where the distance is one number: both versions switch", tap(17, 4, false).switched &&
			tap(18, 4, false).switched);
		{
			// after the release the plugin writes its own distance again: the frame after a hold that did not switch
			cam::DynCfg c;
			cam::DynState s;
			cam::DynIn in;
			in.dt = 1.f / 60.f;
			in.forward = 1.f;
			for (int i = 0; i < 120; i++) cam::StepDynamic(s, c, in);
			float wanted = 130.f + cam::DynamicOut(s, c).distance;
			Near("in a run the dynamic camera's distance is 140", wanted, 140.0, 0.01);
			Near("key down with the wheel moved by the engine: the engine's 139.5 stays", cam::HeldDistance(true, 139.5f, wanted), 139.5,
				0.0);
			Near("key up again: 140", cam::HeldDistance(false, 139.5f, wanted), wanted, 0.0);
		}

		// the settings
		const char* text = "[Camera]\nfRestHeight = -22\n[Aim]\nfHeight = -10\n";
		static cfg::Ini ini;
		True("INI with [Aim] fHeight parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("[Aim] fHeight read", s.aimHeight == -10.f && s.restHeight == -22.f);
		char notes[512];
		True("-10 is inside the design range", cfg::DesignNotes(ini, notes, sizeof(notes)) == 0);
		const char* high = "[Aim]\nfHeight = 5\n";
		static cfg::Ini h;
		True("INI with an aim height of 5 parses", h.Parse(high, strlen(high)));
		True("an aim height of 5 is outside the design range and still applies", cfg::DesignNotes(h, notes, sizeof(notes)) == 1 &&
			strstr(notes, "[Aim] fHeight") && cfg::Load(h).aimHeight == 5.f);
		const char* v17ini = "[Camera]\nbEnable = 1\nfRestHeight = -22\n[Aim]\nbEnable = 1\nfSide = 38\n[Dynamic]\nbEnable = 1\n";
		static cfg::Ini old;
		True("an INI of version 17 parses", old.Parse(v17ini, strlen(v17ini)));
		True("an INI of version 17: aim height -15 whatever the rest height, and no note", cfg::Load(old).aimHeight == -15.f &&
			cfg::DesignNotes(old, notes, sizeof(notes)) == 0);
		True("the move layer does not see [Aim] fHeight", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf[65536];
				size_t len = fread(buf, 1, sizeof(buf), file);
				fclose(file);
				static cfg::Ini shipped;
				float v = 0.f;
				True("the settings file parses (version 18)", shipped.Parse(buf, len));
				True("the settings file has [Aim] fHeight, at the built-in -15", shipped.Find("Aim", "fHeight", v) && v == -15.f &&
					cfg::Load(shipped).aimHeight == -15.f);
				True("the settings file still writes no note", cfg::DesignNotes(shipped, notes, sizeof(notes)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 18)", false);
		}
	}

	// Version 19: the aim height by weapon class and state (docs/camera-design.md, "Aim height by weapon class
	// and state"). The rows are the user's verdict on version 18: camera heights -15 / -15 / 4 (pistol) and
	// -10 / -15 / 9 (rifle), standing / in the still sneak / in the sneak walk; pose C's rest height is -22.
	{
		const cam::AimRow pistol = { -15.f, -15.f, 19.f }, rifle = { -10.f, -15.f, 24.f };
		True("the rifle's row for a rifle, the pistol's for a pistol and for no class",
			&cam::RowOf(pistol, rifle, cam::kClass_Rifle) == &rifle && &cam::RowOf(pistol, rifle, cam::kClass_Pistol) == &pistol &&
			&cam::RowOf(pistol, rifle, cam::kClass_None) == &pistol);
		True("an automatic weapon (type 6) and a launcher (type 9) take the rifle's row, an energy pistol (type 4) the pistol's",
			&cam::RowOf(pistol, rifle, cam::ClassOf(6)) == &rifle && &cam::RowOf(pistol, rifle, cam::ClassOf(9)) == &rifle &&
			&cam::RowOf(pistol, rifle, cam::ClassOf(4)) == &pistol);
		// the six cells at full aim
		Near("pistol, standing: -15", cam::RowHeight(-22.f, pistol, 1.f, 0.f, 0.f), -15.0, 1e-5);
		Near("pistol, still sneak: -15", cam::RowHeight(-22.f, pistol, 1.f, 1.f, 0.f), -15.0, 1e-5);
		Near("pistol, sneak walk: 4", cam::RowHeight(-22.f, pistol, 1.f, 1.f, 1.f), 4.0, 1e-5);
		Near("rifle, standing: -10", cam::RowHeight(-22.f, rifle, 1.f, 0.f, 0.f), -10.0, 1e-5);
		Near("rifle, still sneak: -15", cam::RowHeight(-22.f, rifle, 1.f, 1.f, 0.f), -15.0, 1e-5);
		Near("rifle, sneak walk: 9", cam::RowHeight(-22.f, rifle, 1.f, 1.f, 1.f), 9.0, 1e-5);
		// at rest nothing of a row shows
		Near("rifle at rest, standing: the rest height", cam::RowHeight(-22.f, rifle, 0.f, 0.f, 0.f), -22.0, 0.0);
		Near("rifle at rest, sneak walk: the rest height", cam::RowHeight(-22.f, rifle, 0.f, 1.f, 1.f), -22.0, 0.0);
		// the aim weight takes the same share of every part
		Near("rifle, standing, half the aim weight: -16", cam::RowHeight(-22.f, rifle, 0.5f, 0.f, 0.f), -16.0, 1e-5);
		Near("rifle, sneak walk, half the aim weight: -6.5", cam::RowHeight(-22.f, rifle, 0.5f, 1.f, 1.f), -6.5, 1e-5);
		// between standing and sneaking the stance height follows the sneak's weight by smoothstep
		Near("rifle, the sneak's weight halfway: -12.5", cam::StanceHeight(rifle, 0.5f), -12.5, 1e-5);
		Near("rifle, the sneak's weight at a quarter (smoothstep 0.15625): -10.78", cam::StanceHeight(rifle, 0.25f), -10.78125,
			1e-5);
		Near("pistol, the sneak's weight halfway: both stances are -15, nothing moves", cam::StanceHeight(pistol, 0.5f), -15.0, 0.0);
		Near("a sneak's weight above 1 gives the sneaking height", cam::StanceHeight(rifle, 1.5f), -15.0, 1e-5);
		Near("a sneak's weight under 0 gives the standing height", cam::StanceHeight(rifle, -0.5f), -10.0, 1e-5);
		// the player stands up out of a sneak walk: the raise leaves with the walk's weight, the stance with the sneak's
		Near("rifle, standing up out of the sneak walk, both weights halfway: between 9 and -10",
			cam::RowHeight(-22.f, rifle, 1.f, 0.5f, 0.5f), -12.5 + 12.0, 1e-5);
		// the sneak's weight in time: fSneakHeightTime 0.25 s is 15 frames at 60 fps, both ways
		{
			cfg::Settings d;
			float q = 0.f;
			for (int i = 0; i < 6; i++) q = cam::StepRaise(q, true, 1.f / 60.f, d.sneakHeightTime, d.sneakHeightTime);
			Near("6 frames into the sneak: weight 0.4", q, 0.4, 1e-4);
			for (int i = 0; i < 10; i++) q = cam::StepRaise(q, true, 1.f / 60.f, d.sneakHeightTime, d.sneakHeightTime);
			Near("16 frames into the sneak: weight 1", q, 1.0, 0.0);
			for (int i = 0; i < 6; i++) q = cam::StepRaise(q, false, 1.f / 60.f, d.sneakHeightTime, d.sneakHeightTime);
			Near("6 frames after standing up: weight 0.6", q, 0.6, 1e-4);
			// the largest step of the rifle's stance height in one frame at 60 fps: 5 units x 1.5 / 15 frames
			float worst = 0.f, last = cam::StanceHeight(rifle, 0.f);
			q = 0.f;
			for (int i = 0; i < 20; i++) {
				q = cam::StepRaise(q, true, 1.f / 60.f, d.sneakHeightTime, d.sneakHeightTime);
				float h = cam::StanceHeight(rifle, q);
				if (fabsf(h - last) > worst) worst = fabsf(h - last);
				last = h;
			}
			True("the rifle's glide from -10 to -15 moves at most 0.5 units in a frame at 60 fps", worst > 0.3f && worst <= 0.5f);
		}

		// the settings: built in, every row is version 18's built-in values
		cfg::Settings d;
		True("built-in rows: -15 standing, -15 sneaking, raise 15, for both classes; 0.25 s between the stances",
			d.aimPistol.stand == -15.f && d.aimPistol.sneak == -15.f && d.aimPistol.walkRaise == 15.f &&
			d.aimRifle.stand == -15.f && d.aimRifle.sneak == -15.f && d.aimRifle.walkRaise == 15.f && d.sneakHeightTime == 0.25f);
		char notes[1024];
		// the copy's INI of version 18: one aim height, one raise
		const char* v18ini = "[Camera]\nfRestHeight = -22\n[Aim]\nfHeight = -10\nfSneakWalkRaise = 14\n";
		static cfg::Ini old;
		True("an INI of version 18 parses", old.Parse(v18ini, strlen(v18ini)));
		cfg::Settings o = cfg::Load(old);
		True("an INI of version 18: both rows are fHeight, fHeight and fSneakWalkRaise", o.aimPistol.stand == -10.f &&
			o.aimPistol.sneak == -10.f && o.aimPistol.walkRaise == 14.f && o.aimRifle.stand == -10.f &&
			o.aimRifle.sneak == -10.f && o.aimRifle.walkRaise == 14.f && cfg::DesignNotes(old, notes, sizeof(notes)) == 0);
		for (int cls = cam::kClass_None; cls <= cam::kClass_Rifle; cls++) {
			const cam::AimRow& row = cam::RowOf(o.aimPistol, o.aimRifle, cls);
			bool same = true;
			for (int ia = 0; ia <= 4; ia++) for (int iq = 0; iq <= 4; iq++) for (int ip = 0; ip <= 4; ip++) {
				float a = ia * 0.25f, q = iq * 0.25f, p = ip * 0.25f;
				same = same && cam::RowHeight(o.restHeight, row, a, q, p) ==
					cam::AimHeight(o.restHeight, o.aimHeight, o.sneakWalkRaise, a, p);
			}
			True(cls == cam::kClass_None ? "an INI of version 18, no class: version 18's height at every weight"
				: cls == cam::kClass_Pistol ? "an INI of version 18, pistol: version 18's height at every weight"
				: "an INI of version 18, rifle: version 18's height at every weight", same);
		}
		// the six keys of the verdict, beside the copy's old keys
		const char* text = "[Camera]\nfRestHeight = -22\n[Aim]\nfHeight = -10\nfSneakWalkRaise = 14\nfHeightPistol = -15\n"
			"fHeightRifle = -10\nfSneakHeightPistol = -15\nfSneakHeightRifle = -15\nfSneakWalkRaisePistol = 19\n"
			"fSneakWalkRaiseRifle = 24\nfSneakHeightTime = 0.2\n";
		static cfg::Ini ini;
		True("INI with the seven keys of version 19 parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("the pistol's row read: -15, -15, 19", s.aimPistol.stand == -15.f && s.aimPistol.sneak == -15.f &&
			s.aimPistol.walkRaise == 19.f);
		True("the rifle's row read: -10, -15, 24", s.aimRifle.stand == -10.f && s.aimRifle.sneak == -15.f &&
			s.aimRifle.walkRaise == 24.f);
		True("fSneakHeightTime read; fHeight and fSneakWalkRaise keep their own values", s.sneakHeightTime == 0.2f &&
			s.aimHeight == -10.f && s.sneakWalkRaise == 14.f);
		True("the verdict's values are inside the design ranges", cfg::DesignNotes(ini, notes, sizeof(notes)) == 0);
		Near("the verdict from the INI, rifle in the sneak walk at full aim: 9",
			cam::RowHeight(s.restHeight, cam::RowOf(s.aimPistol, s.aimRifle, cam::kClass_Rifle), 1.f, 1.f, 1.f), 9.0, 1e-5);
		Near("the verdict from the INI, pistol in the sneak walk at full aim: 4",
			cam::RowHeight(s.restHeight, cam::RowOf(s.aimPistol, s.aimRifle, cam::kClass_Pistol), 1.f, 1.f, 1.f), 4.0, 1e-5);
		// one key alone: the others keep version 18's values, and a sneaking height follows its own class's standing key
		const char* one = "[Aim]\nfHeight = -12\nfHeightRifle = -8\nfSneakWalkRaiseRifle = 20\n";
		static cfg::Ini oneIni;
		True("INI with the rifle's standing height and raise alone parses", oneIni.Parse(one, strlen(one)));
		cfg::Settings r = cfg::Load(oneIni);
		True("the rifle's sneaking height without its key is the rifle's standing height, -8", r.aimRifle.stand == -8.f &&
			r.aimRifle.sneak == -8.f && r.aimRifle.walkRaise == 20.f);
		True("the pistol's row without a key is fHeight -12 twice and the built-in raise 15", r.aimPistol.stand == -12.f &&
			r.aimPistol.sneak == -12.f && r.aimPistol.walkRaise == 15.f);
		const char* sneakOnly = "[Aim]\nfSneakHeightRifle = -14\n";
		static cfg::Ini sneakIni;
		True("INI with the rifle's sneaking height alone parses", sneakIni.Parse(sneakOnly, strlen(sneakOnly)));
		cfg::Settings k = cfg::Load(sneakIni);
		True("the rifle's sneaking height alone: -14 sneaking, the built-in -15 standing", k.aimRifle.sneak == -14.f &&
			k.aimRifle.stand == -15.f && k.aimPistol.sneak == -15.f);
		// the design ranges
		const char* wide = "[Aim]\nfHeightRifle = 3\nfSneakHeightPistol = -18\nfSneakWalkRaiseRifle = 30\nfSneakWalkRaisePistol = 28\n"
			"fSneakHeightTime = 0.05\n";
		static cfg::Ini w;
		True("INI with values outside the design ranges parses", w.Parse(wide, strlen(wide)));
		cfg::Settings ws = cfg::Load(w);
		True("four values outside their design ranges are reported and still apply; a raise of 28 is inside",
			cfg::DesignNotes(w, notes, sizeof(notes)) == 4 && strstr(notes, "[Aim] fHeightRifle") &&
			strstr(notes, "[Aim] fSneakHeightPistol") && strstr(notes, "[Aim] fSneakWalkRaiseRifle") &&
			strstr(notes, "[Aim] fSneakHeightTime") && !strstr(notes, "fSneakWalkRaisePistol") && ws.aimRifle.stand == 3.f &&
			ws.aimPistol.sneak == -18.f && ws.aimRifle.walkRaise == 30.f && ws.sneakHeightTime == 0.05f);
		const char* neg = "[Aim]\nfSneakWalkRaisePistol = -5\nfSneakHeightTime = 0\n";
		static cfg::Ini n;
		True("INI with a raise under 0 parses", n.Parse(neg, strlen(neg)));
		True("a raise under 0 is taken as 0; a time of 0 is kept (a jump)", cfg::Load(n).aimPistol.walkRaise == 0.f &&
			cfg::Load(n).sneakHeightTime == 0.f);
		True("the move layer does not see the keys of version 19", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf[65536];
				size_t len = fread(buf, 1, sizeof(buf), file);
				fclose(file);
				static cfg::Ini shipped;
				float v = 0.f;
				True("the settings file parses (version 19)", shipped.Parse(buf, len));
				True("the settings file has fSneakHeightTime at the built-in 0.25 and none of the six class keys",
					shipped.Find("Aim", "fSneakHeightTime", v) && v == 0.25f && !shipped.Find("Aim", "fHeightPistol", v) &&
					!shipped.Find("Aim", "fHeightRifle", v) && !shipped.Find("Aim", "fSneakHeightPistol", v) &&
					!shipped.Find("Aim", "fSneakHeightRifle", v) && !shipped.Find("Aim", "fSneakWalkRaisePistol", v) &&
					!shipped.Find("Aim", "fSneakWalkRaiseRifle", v));
				cfg::Settings sh = cfg::Load(shipped);
				True("the settings file gives both rows its fHeight and its fSneakWalkRaise", sh.aimPistol.stand == sh.aimHeight &&
					sh.aimRifle.stand == sh.aimHeight && sh.aimPistol.sneak == sh.aimHeight && sh.aimRifle.sneak == sh.aimHeight &&
					sh.aimPistol.walkRaise == sh.sneakWalkRaise && sh.aimRifle.walkRaise == sh.sneakWalkRaise);
				True("the settings file still writes no note (version 19)", cfg::DesignNotes(shipped, notes, sizeof(notes)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 19)", false);
		}
	}

	// Version 21: [Squad], the engine's own group strategies (docs/feature-plan.md, F3)
	{
		cfg::Settings d;
		True("built-in values: [Squad] off (enable, flank, ambush, log), a row every 0.5 s", !d.squadEnable && !d.squadFlank &&
			!d.squadAmbush && !d.squadLog && d.squadLogInterval == 0.5f);
		const char* text = "[Squad]\nbEnable = 1\nbFlank = 1\nbAmbush = 0\nbLog = 1\nfLogInterval = 0.25\n";
		// static: an Ini is 27 KB and main's frame holds the locals of every block; with four more of them on
		// the stack the test ended in a stack overflow before its first line (0xC00000FD, 2026-12-01)
		static cfg::Ini ini;
		True("INI with the squad keys parses", ini.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini);
		True("squad keys read", s.squadEnable && s.squadFlank && !s.squadAmbush && s.squadLog && s.squadLogInterval == 0.25f);
		const char* fast = "[Squad]\nfLogInterval = 0\n";
		static cfg::Ini f;
		True("a row time of 0 is cut to 0.05 s", f.Parse(fast, strlen(fast)) && cfg::Load(f).squadLogInterval == 0.05f);
		const char* v20ini = "[Camera]\nbEnable = 1\n[Turn]\nbEnable = 1\nbStick = 1\n";
		static cfg::Ini old;
		True("an INI of version 20 leaves [Squad] off", old.Parse(v20ini, strlen(v20ini)) && !cfg::Load(old).squadEnable &&
			!cfg::Load(old).squadFlank && !cfg::Load(old).squadAmbush && !cfg::Load(old).squadLog);
		True("the move layer does not see [Squad]", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf[65536];
				size_t len = fread(buf, 1, sizeof(buf), file);
				fclose(file);
				static cfg::Ini shipped;
				float v = -1.f;
				True("the settings file parses and is shorter than the plugin's buffer (version 21)", len < sizeof(buf) &&
					shipped.Parse(buf, len));
				True("the settings file's last key is read", shipped.Find("Squad", "fLogInterval", v) && v == 0.5f);
				cfg::Settings sh = cfg::Load(shipped);
				bool keys = shipped.Find("Squad", "bEnable", v) && v == 0.f;
				keys = keys && shipped.Find("Squad", "bFlank", v) && v == 0.f;
				keys = keys && shipped.Find("Squad", "bAmbush", v) && v == 0.f;
				keys = keys && shipped.Find("Squad", "bLog", v) && v == 0.f;
				True("the settings file has the four squad keys, all 0", keys && !sh.squadEnable && !sh.squadFlank &&
					!sh.squadAmbush && !sh.squadLog);
				char notes21[512];
				True("the settings file still writes no note (version 21)",
					cfg::DesignNotes(shipped, notes21, sizeof(notes21)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 21)", false);
		}
		// the engine's rules the two start tests rest on (engine_model.h)
		const int seen[] = { 50, 80, -20 };
		model::GroupExtremes e = model::GroupDetection(seen, 3);
		True("the engine's lowest detection level of 50, 80, -20 is -20", e.lowest == -20);
		True("the engine's highest stays where it started, below every level", e.highest == int(0x80000000));
		True("so Flank's start test fails for three gunmen who see the enemy",
			!model::FlankCanStart(3, 0, true, e.highest, false));
		True("the real highest is 80, and with it the test passes", model::HighestDetection(seen, 3) == 80 &&
			model::FlankCanStart(3, 0, true, model::HighestDetection(seen, 3), false));
		const int hidden[] = { -30, 0, -100 };
		True("nobody detects the enemy (0 at most): no flank with the real value either",
			!model::FlankCanStart(3, 0, true, model::HighestDetection(hidden, 3), false));
		True("no member: the real highest is the start value", model::HighestDetection(seen, 0) == int(0x80000000));
		True("two members, no gun, a flank within 30 s, mixed sides: no flank each",
			!model::FlankCanStart(2, 0, true, 80, false) && !model::FlankCanStart(0, 3, true, 80, false) &&
			!model::FlankCanStart(3, 0, false, 80, false) && !model::FlankCanStart(3, 0, true, 80, true));
		True("flank roles: 1 of three gunmen, 2 of four, 2 of five, 3 of six", model::FlankRoles(3, 0) == 1 &&
			model::FlankRoles(4, 0) == 2 && model::FlankRoles(5, 0) == 2 && model::FlankRoles(6, 0) == 3);
		True("flank roles: the knife man of two gunmen and one; both knife men of one gunman and two",
			model::FlankRoles(2, 1) == 1 && model::FlankRoles(1, 2) == 2);
	}

	// Version 22: [Squad] bFlankFirst, the order of the engine's pick (docs/feature-plan.md, F3, "After step 3")
	{
		cfg::Settings d;
		True("built-in value: [Squad] bFlankFirst off", !d.squadFlankFirst);
		const char* text = "[Squad]\nbEnable = 1\nbFlank = 1\nbFlankFirst = 1\n";
		static cfg::Ini ini22;
		True("INI with bFlankFirst parses and the key is read", ini22.Parse(text, strlen(text)) && cfg::Load(ini22).squadFlankFirst &&
			cfg::Load(ini22).squadEnable && cfg::Load(ini22).squadFlank);
		const char* v21ini = "[Squad]\nbEnable = 1\nbFlank = 1\nbAmbush = 0\nbLog = 0\nfLogInterval = 0.5\n";
		static cfg::Ini old21;
		True("an INI of version 21 leaves bFlankFirst off", old21.Parse(v21ini, strlen(v21ini)) && !cfg::Load(old21).squadFlankFirst &&
			cfg::Load(old21).squadEnable && cfg::Load(old21).squadFlank);
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf22[65536];
				size_t len = fread(buf22, 1, sizeof(buf22), file);
				fclose(file);
				static cfg::Ini shipped22;
				float v = -1.f;
				True("the settings file parses (version 22) and has bFlankFirst at 0", len < sizeof(buf22) &&
					shipped22.Parse(buf22, len) && shipped22.Find("Squad", "bFlankFirst", v) && v == 0.f &&
					!cfg::Load(shipped22).squadFlankFirst);
				True("the settings file's last key is still read (version 22)", shipped22.Find("Squad", "fLogInterval", v) && v == 0.5f);
			}
			else True("plugin\\NVCombat.ini opens (version 22)", false);
		}
		// the engine's pick and the plugin's answer at Advance's start test (engine_model.h)
		const bool open[4] = { false, true, true, false };          // every member sees the enemy from afar: both pass
		True("the engine's pick: a group that could flank advances (step 3, fight B)", model::Pick(open, -1) == 1);
		True("the engine's pick: an advance replaces a running flank", model::Pick(open, 2) == 1);
		True("the engine's pick: a running advance stays, Flank is not reached", model::Pick(open, 1) == 1);
		True("bFlankFirst: the same group flanks", model::PickFlankFirst(open, -1) == 2);
		True("bFlankFirst: a running flank stays", model::PickFlankFirst(open, 2) == 2);
		True("bFlankFirst: a running advance stays (its own test is not asked)", model::PickFlankFirst(open, 1) == 1);
		const bool after[4] = { false, true, false, false };        // a flank within the last 30 s, or two members
		True("bFlankFirst: a group that cannot flank advances, as the engine has it", model::PickFlankFirst(after, -1) == 1 &&
			model::Pick(after, -1) == 1);
		const bool afterRunning[4] = { false, true, false, false };
		True("bFlankFirst: while a flank runs its own test does not pass (30 s), and still no advance",
			model::PickFlankFirst(afterRunning, 2) == 2 && model::Pick(afterRunning, 2) == 1);
		const bool hurt[4] = { true, true, true, false };
		True("fall back comes before both, with and without bFlankFirst", model::Pick(hurt, -1) == 0 && model::PickFlankFirst(hurt, -1) == 0 &&
			model::PickFlankFirst(hurt, 2) == 0 && model::PickFlankFirst(hurt, 1) == 0);
		const bool onlyFlank[4] = { false, false, true, false };    // someone sees the enemy, not everyone
		True("Advance's own no stays no (step 3, fight C): Flank", model::Pick(onlyFlank, -1) == 2 && model::PickFlankFirst(onlyFlank, -1) == 2);
		const bool nothing[4] = { false, false, false, false };
		True("nothing passes: no strategy, and a running one stays", model::PickFlankFirst(nothing, -1) == -1 &&
			model::PickFlankFirst(nothing, 2) == 2 && model::PickFlankFirst(nothing, 1) == 1);
		True("the answer at Advance's test: the engine's yes only with no flank running and none able to start",
			model::AdvanceAnswer(true, -1, false) && !model::AdvanceAnswer(true, 2, false) && !model::AdvanceAnswer(true, -1, true) &&
			!model::AdvanceAnswer(false, -1, false) && model::AdvanceAnswer(true, 1, false) && model::AdvanceAnswer(true, 0, false));
	}

	// ---- version 23: the guard and the advance that started as a pair (engine_model.h; step 4, fights E and D)
	{
		const bool npcs[4] = { true, true, true, true };
		const bool withPlayer[3] = { false, true, true };          // the player has no combat controller
		True("the pick's info block reads a group of NPCs, and not a group with the player in it (step 4, fight E)",
			model::InfoBlockReads(npcs, 4) && !model::InfoBlockReads(withPlayer, 3));
		True("the guard: a group of NPCs is updated", model::UpdateRuns(true, npcs, 4));
		True("the guard: the player's group with two teammates is left out", !model::UpdateRuns(true, withPlayer, 3));
		True("the guard: the player alone is the engine's own case (a group of one)", model::UpdateRuns(true, withPlayer, 1));
		True("the guard: while the engine picks nothing the update runs for every group", model::UpdateRuns(false, withPlayer, 3));
		const bool lastLacks[2] = { true, false };
		True("the guard: any member without a state counts, not only the first", !model::UpdateRuns(true, lastLacks, 2));

		True("Advance's go-on: the engine's no stays no", !model::AdvanceGoesOn(false, true, true, false, true, 4, 4, 50, false));
		True("Advance's go-on: a pair's advance ends once three count, one has a gun and someone detects",
			!model::AdvanceGoesOn(true, true, true, false, true, 3, 1, 1, false));
		True("Advance's go-on: it goes on while the group is a pair, has no gun or detects nobody",
			model::AdvanceGoesOn(true, true, true, false, true, 2, 2, 50, false) && model::AdvanceGoesOn(true, true, true, false, true, 3, 0, 50, false) &&
			model::AdvanceGoesOn(true, true, true, false, true, 3, 3, 0, false));
		True("Advance's go-on: it goes on while the two sides stand among each other (no flank could start)",
			model::AdvanceGoesOn(true, true, true, false, true, 4, 4, 50, true) && !model::AdvanceGoesOn(true, true, true, false, true, 4, 4, 50, false));
		True("Advance's go-on: an advance that started with three or more goes on",
			model::AdvanceGoesOn(true, true, true, false, false, 4, 4, 50, false));
		True("Advance's go-on: a forced advance goes on; so does any with bFlankFirst or bFlank off",
			model::AdvanceGoesOn(true, true, true, true, true, 4, 4, 50, false) && model::AdvanceGoesOn(true, false, true, false, true, 4, 4, 50, false) &&
			model::AdvanceGoesOn(true, true, false, false, true, 4, 4, 50, false));

		// fight D: the members join at 2, 3 and 5 s (the fourth in game time; the cue box stood in between)
		const int d[4] = { 0, 2, 3, 5 };
		True("fight D as the engine has it: the pair advances at 2 s and the advance still runs at 60 s",
			model::GatheringGroup(d, 4, 2, false, false) == 1 && model::GatheringGroup(d, 4, 60, false, false) == 1);
		True("fight D with version 22: bFlankFirst does not act, the advance still runs at 60 s",
			model::GatheringGroup(d, 4, 2, true, false) == 1 && model::GatheringGroup(d, 4, 60, true, false) == 1);
		True("fight D with version 23: the pair's advance ends at 3 s, no strategy until the pick at 7 s, then a flank",
			model::GatheringGroup(d, 4, 2, true, true) == 1 && model::GatheringGroup(d, 4, 3, true, true) == -1 &&
			model::GatheringGroup(d, 4, 6, true, true) == -1 && model::GatheringGroup(d, 4, 7, true, true) == 2 &&
			model::GatheringGroup(d, 4, 30, true, true) == 2);
		const int pair[2] = { 0, 2 };
		True("a pair that stays a pair advances at once and keeps advancing, with and without version 23's rule",
			model::GatheringGroup(pair, 2, 2, true, true) == 1 && model::GatheringGroup(pair, 2, 40, true, true) == 1 &&
			model::GatheringGroup(pair, 2, 40, true, false) == 1);
		const int late[3] = { 0, 2, 20 };
		True("a pair that gets a third member at 20 s: the advance ends there and the flank starts at the next pick (22 s)",
			model::GatheringGroup(late, 3, 19, true, true) == 1 && model::GatheringGroup(late, 3, 20, true, true) == -1 &&
			model::GatheringGroup(late, 3, 22, true, true) == 2 && model::GatheringGroup(late, 3, 40, true, false) == 1);
		const int together[4] = { 0, 2, 2, 2 };
		True("four who are there at the first pick flank at once (version 22's rule), and no advance is ended",
			model::GatheringGroup(together, 4, 2, true, true) == 2 && model::GatheringGroup(together, 4, 2, false, false) == 1);
	}

	// ---- version 24: the flank notice's keys, the text reader, and the squad log's rules (squad_math.h;
	// docs/feature-plan.md, F3, "After step 5b", items 6 and 7)
	{
		cfg::Settings d;
		True("built-in values: the flank notice off, Perception 7, Survival 50, Intelligence 8, 20 s, the text",
			!d.noticeEnable && d.noticePerception == 7 && d.noticeSurvival == 50 && d.noticeIntelligence == 8 &&
			d.noticeCooldown == 20.f && strcmp(d.noticeText, "They are moving to flank you.") == 0);
		const char* text = "[Squad]\nbFlankNotice = 1\niNoticePerception = 6\niNoticeSurvival = 40\niNoticeIntelligence = 9\n"
			"fNoticeCooldown = 10\nsNoticeText = Flankers on the ridge!\n";
		static cfg::Ini ini24;
		True("INI with the notice keys parses", ini24.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini24);
		True("the notice keys are read", s.noticeEnable && s.noticePerception == 6 && s.noticeSurvival == 40 &&
			s.noticeIntelligence == 9 && s.noticeCooldown == 10.f && strcmp(s.noticeText, "Flankers on the ridge!") == 0);
		const char* quoted = "[Squad]\nsNoticeText = \"  Watch the left  \"\niNoticePerception = 20\niNoticeSurvival = -4\n"
			"fNoticeCooldown = -5\n";
		static cfg::Ini q24;
		cfg::Settings sq24 = q24.Parse(quoted, strlen(quoted)) ? cfg::Load(q24) : cfg::Settings();
		True("a quoted text loses its quotes and keeps its spaces inside", strcmp(sq24.noticeText, "  Watch the left  ") == 0);
		True("the notice values are cut: Perception 20 to 11 (never), Survival -4 to 0, a cooldown of -5 to 0",
			sq24.noticePerception == 11 && sq24.noticeSurvival == 0 && sq24.noticeCooldown == 0.f);
		const char* longText = "[Squad]\nsNoticeText = 123456789012345678901234567890123456789012345678901234567890\n";
		static cfg::Ini l24;
		cfg::Settings sl = l24.Parse(longText, strlen(longText)) ? cfg::Load(l24) : cfg::Settings();
		True("a text of 60 characters is cut to 47", strlen(sl.noticeText) == 47 &&
			strncmp(sl.noticeText, "12345678901234567890123456789012345678901234567", 47) == 0);
		const char* empty = "[Squad]\nsNoticeText =\nsNoticeText2 = x\n";
		static cfg::Ini e24;
		True("an empty text keeps the built-in one", e24.Parse(empty, strlen(empty)) &&
			strcmp(cfg::Load(e24).noticeText, "They are moving to flank you.") == 0);
		char out[8] = "keep";
		True("the text reader leaves its target alone for a missing key", !e24.Text("Squad", "sMissing", out, sizeof(out)) &&
			strcmp(out, "keep") == 0);
		const char* v23ini = "[Squad]\nbEnable = 1\nbFlank = 1\nbFlankFirst = 1\nbAmbush = 0\nbLog = 1\nfLogInterval = 0.5\n";
		static cfg::Ini old23;
		True("an INI of version 23 leaves the notice off, with the built-in values", old23.Parse(v23ini, strlen(v23ini)) &&
			!cfg::Load(old23).noticeEnable && cfg::Load(old23).noticePerception == 7 && cfg::Load(old23).squadLog);
		True("the move layer does not see the notice keys", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf24[65536];
				size_t len = fread(buf24, 1, sizeof(buf24), file);
				fclose(file);
				static cfg::Ini shipped24;
				float v = -1.f;
				bool parsed = len < sizeof(buf24) && shipped24.Parse(buf24, len);
				cfg::Settings sh = cfg::Load(shipped24);
				True("the settings file parses (version 24) and has the notice keys at their built-in values",
					parsed && shipped24.Find("Squad", "bFlankNotice", v) && v == 0.f && !sh.noticeEnable &&
					sh.noticePerception == 7 && sh.noticeSurvival == 50 && sh.noticeIntelligence == 8 &&
					sh.noticeCooldown == 20.f && strcmp(sh.noticeText, "They are moving to flank you.") == 0);
				True("the settings file's squad keys before them are still read (version 24)",
					shipped24.Find("Squad", "fLogInterval", v) && v == 0.5f && shipped24.Find("Squad", "bFlankFirst", v) && v == 0.f);
				char notes24[512];
				True("the settings file still writes no note (version 24)", cfg::DesignNotes(shipped24, notes24, sizeof(notes24)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 24)", false);
		}
		// the ratio test (0x9A1380) with the table found in the dump of `lab`: 1000, 2, 1, 0.5, 0
		const float table[5] = { 1000.f, 2.f, 1.f, 0.5f, 0.f };
		True("thresholds without a modifier: cowardly 1000, cautious 2, average 1, brave 0.5, foolhardy 0",
			sq::Threshold(table, 5, 0, 0.f) == 1000.f && sq::Threshold(table, 5, 1, 0.f) == 2.f &&
			sq::Threshold(table, 5, 2, 0.f) == 1.f && sq::Threshold(table, 5, 3, 0.f) == 0.5f && sq::Threshold(table, 5, 4, 0.f) == 0.f);
		True("a level of 5 or more has the threshold 0 (0x47EEB0)", sq::Threshold(table, 5, 5, 0.f) == 0.f &&
			sq::Threshold(table, 5, 255, 0.3f) == 0.f);
		True("the modifier is taken off a threshold above 0, and not off 0", fabs(sq::Threshold(table, 5, 2, 0.3f) - 0.7f) < 1e-6f &&
			sq::Threshold(table, 5, 4, 0.3f) == 0.f && sq::Threshold(table, 5, 4, -0.3f) == 0.f);
		True("the ratio's start value, 100: only a cowardly man is outmatched", sq::Outmatched(sq::Threshold(table, 5, 0, 0.f), 100.f) &&
			!sq::Outmatched(sq::Threshold(table, 5, 1, 0.f), 100.f) && !sq::Outmatched(sq::Threshold(table, 5, 3, 0.f), 100.f));
		True("a brave man at ratio 0.41 is outmatched, at 0.5 and 0.6 not", sq::Outmatched(0.5f, 0.41f) &&
			!sq::Outmatched(0.5f, 0.5f) && !sq::Outmatched(0.5f, 0.6f));
		True("a foolhardy man is never outmatched at a ratio of 0 or more", !sq::Outmatched(sq::Threshold(table, 5, 4, 0.f), 0.f));
		True("a modifier above the threshold: never outmatched", !sq::Outmatched(sq::Threshold(table, 5, 2, 1.5f), 0.f));
		// the goal's type
		unsigned goals[16];
		for (int i = 0; i < 16; i++) goals[i] = 0x2000u + 0x10u * unsigned(i);
		True("a goal's type is its index in the table: KillTarget 14, Flee 2, StayInCombatArea 0",
			sq::GoalType(goals, 16, 0x20E0u) == 14 && sq::GoalType(goals, 16, 0x2020u) == 2 && sq::GoalType(goals, 16, 0x2000u) == 0);
		True("a goal not in the table is -2", sq::GoalType(goals, 16, 0x2008u) == -2 && sq::GoalType(goals, 16, 0u) == -2);
		// the notice's rules
		True("a flank starts: from none, from a group not seen, from advance; not when it runs on or ends",
			sq::FlankStarted(-1, 2) && sq::FlankStarted(1, 2) && sq::FlankStarted(0, 2) && !sq::FlankStarted(2, 2) &&
			!sq::FlankStarted(2, -1) && !sq::FlankStarted(-1, 1));
		const sq::NoticeNeeds needs = { 7, 50, 8 };
		True("the notice: Perception 7, or Survival 50, or Intelligence 8 is enough",
			sq::NoticeQualifies(7.f, 30.f, 5.f, needs) && sq::NoticeQualifies(5.f, 50.f, 5.f, needs) &&
			sq::NoticeQualifies(5.f, 30.f, 8.f, needs));
		True("the notice: Perception 6, Survival 49, Intelligence 7 is not; Perception 5, Survival 30, Intelligence 5 is not",
			!sq::NoticeQualifies(6.f, 49.f, 7.f, needs) && !sq::NoticeQualifies(5.f, 30.f, 5.f, needs));
		const sq::NoticeNeeds never = { 11, 101, 11 };
		True("11, 101 and 11 close every route", !sq::NoticeQualifies(10.f, 100.f, 10.f, never));
		True("the cooldown: the first notice is due; 10 s after one not, 20 s after one again",
			sq::NoticeDue(5.0, -1.0, 20.f) && !sq::NoticeDue(15.0, 5.0, 20.f) && sq::NoticeDue(25.0, 5.0, 20.f) &&
			sq::NoticeDue(5.0, 5.0, 0.f));
	}

	// ---- version 25: the ratio gate's keys, the gate, `hurt`, and the memory of men who fled (squad_math.h;
	// docs/feature-plan.md, F3, "Version 25, the design")
	{
		cfg::Settings d;
		True("built-in values: weigh on sight off, men who fled not remembered, 300 s",
			!d.squadWeighOnSight && !d.squadFledRemember && d.squadFledMemory == 300.f);
		const char* text = "[Squad]\nbWeighOnSight = 1\nbFledRemember = 1\nfFledMemory = 120\n";
		static cfg::Ini ini25;
		True("INI with the gate's keys parses", ini25.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini25);
		True("the gate's keys are read", s.squadWeighOnSight && s.squadFledRemember && s.squadFledMemory == 120.f);
		const char* cut = "[Squad]\nfFledMemory = 0\n";
		const char* cut2 = "[Squad]\nfFledMemory = 5000\n";
		static cfg::Ini c25, c25b;
		True("fFledMemory is cut to 0.1 to 3600 s", c25.Parse(cut, strlen(cut)) && cfg::Load(c25).squadFledMemory == 0.1f &&
			c25b.Parse(cut2, strlen(cut2)) && cfg::Load(c25b).squadFledMemory == 3600.f);
		const char* v24ini = "[Squad]\nbEnable = 1\nbFlank = 1\nbFlankFirst = 1\nbLog = 1\nbFlankNotice = 1\n";
		static cfg::Ini old24;
		True("an INI of version 24 leaves both keys off, with 300 s", old24.Parse(v24ini, strlen(v24ini)) &&
			!cfg::Load(old24).squadWeighOnSight && !cfg::Load(old24).squadFledRemember &&
			cfg::Load(old24).squadFledMemory == 300.f && cfg::Load(old24).noticeEnable);
		True("the move layer does not see the gate's keys", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf25[65536];
				size_t len = fread(buf25, 1, sizeof(buf25), file);
				fclose(file);
				static cfg::Ini shipped25;
				float v = -1.f, w = -1.f, m = -1.f;
				bool parsed = len < sizeof(buf25) && shipped25.Parse(buf25, len);
				True("the settings file parses (version 25) and has the gate's keys at their built-in values", parsed &&
					shipped25.Find("Squad", "bWeighOnSight", v) && v == 0.f && shipped25.Find("Squad", "bFledRemember", w) &&
					w == 0.f && shipped25.Find("Squad", "fFledMemory", m) && m == 300.f);
				cfg::Settings sh = cfg::Load(shipped25);
				True("the settings file's notice keys are still read (version 25)", !sh.noticeEnable &&
					strcmp(sh.noticeText, "They are moving to flank you.") == 0 && sh.noticeIntelligence == 8);
				char notes25[512];
				True("the settings file still writes no note (version 25)", cfg::DesignNotes(shipped25, notes25, sizeof(notes25)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 25)", false);
		}
		// the gate (0x9A10A7): weighed under 120 s since the stamp; the constructor's -FLT_MAX gives FLT_MAX
		const float never = 1000.f - (-FLT_MAX);
		True("the gate: open at 0 and 119.9 s, shut at 120 s, after no hit (FLT_MAX), and for a value that is not a number",
			!sq::GateShut(0.f) && !sq::GateShut(119.9f) && sq::GateShut(120.f) && sq::GateShut(never) &&
			sq::GateShut(std::numeric_limits<float>::quiet_NaN()));
		True("hurt: -1 for the constructor's stamp, 50 s for a stamp at 950 with the clock at 1000",
			sq::HurtSeconds(1000.f, -FLT_MAX) == -1.f && sq::HurtSeconds(1000.f, 950.f) == 50.f &&
			sq::HurtSeconds(1000.f, 1000.f) == 0.f);
		// the memory
		static sq::Fled list[4];
		int s1 = 1, s2 = 2;
		True("a man never seen fleeing has no entry and is not remembered", !sq::FledEntry(list, 4, 0xFF0023C1u) &&
			!sq::FledRemembered(sq::FledEntry(list, 4, 0xFF0023C1u), 10.0, 300.0));
		sq::Fled* a = sq::FledNote(list, 4, 0xFF0023C1u, 595.0, &s1);
		True("seen fleeing: noted with his state", a && a->ref == 0xFF0023C1u && a->last == 595.0 && a->state == &s1 &&
			sq::FledEntry(list, 4, 0xFF0023C1u) == a);
		True("remembered 65 s later (the return of M2 at 660 s) and at 300 s, not at 300.1 s",
			sq::FledRemembered(a, 660.0, 300.0) && sq::FledRemembered(a, 895.0, 300.0) && !sq::FledRemembered(a, 895.1, 300.0));
		True("a later fight is another state; the same state is the same fight; no state is none",
			sq::FledNewFight(a, &s2) && !sq::FledNewFight(a, &s1) && !sq::FledNewFight(a, nullptr) && !sq::FledNewFight(nullptr, &s2));
		sq::Fled* again = sq::FledNote(list, 4, 0xFF0023C1u, 640.0, &s1);
		True("seen fleeing again: the same entry, renewed", again == a && a->last == 640.0);
		True("ref id 0 is never noted", !sq::FledNote(list, 4, 0u, 1.0, &s1) && !sq::FledEntry(list, 4, 0u));
		sq::FledNote(list, 4, 0xFF000002u, 600.0, &s1);
		sq::FledNote(list, 4, 0xFF000003u, 500.0, &s1);
		sq::FledNote(list, 4, 0xFF000004u, 700.0, &s1);
		sq::Fled* fifth = sq::FledNote(list, 4, 0xFF000005u, 800.0, &s2);
		True("a full list: a new man takes the place of the man seen fleeing longest ago (500 s)",
			fifth && !sq::FledEntry(list, 4, 0xFF000003u) && sq::FledEntry(list, 4, 0xFF000005u) == fifth &&
			sq::FledEntry(list, 4, 0xFF0023C1u) == a && sq::FledEntry(list, 4, 0xFF000002u));
		// M2's return as the engine weighs it once the gate is open (step 6, FF0023C1 at 660.8 s): his strength 1736
		// against the player's 28229, his threshold 0.598; with three healthy gangers in his group (about 10000 each,
		// "After step 6", item 1) the ratio is about 1.1
		True("M2's return weighed: alone and hurt, outmatched (0.06 under 0.598); with three healthy allies, not (1.12)",
			sq::Outmatched(0.598145f, 1736.29f / 28229.f) && !sq::Outmatched(0.598145f, (1736.29f + 30000.f) / 28229.f));
	}

	// ---- version 26: the flight place, the home, fHelpless and the rally (squad_math.h; docs/feature-plan.md, F3,
	// "After step 7b", item 4, and "Version 26, built")
	{
		cfg::Settings d;
		True("built-in values: home off (1000, 8000), fHelpless 0, rally off (300 units, 4 s, 25 s, 2)",
			!d.squadFleeHome && d.homeMinFromTarget == 1000.f && d.homeMaxDistance == 8000.f && d.squadHelpless == 0.f &&
			!d.squadRally && d.rallyArrive == 300.f && d.rallyQuiet == 4.f && d.rallyTime == 25.f && d.rallyMax == 2);
		const char* text = "[Squad]\nbFleeHome = 1\nfHomeMinFromTarget = 800\nfHomeMaxDistance = 6000\nfHelpless = 0.5\n"
			"bRally = 1\nfRallyArrive = 250\nfRallyQuiet = 3\nfRallyTime = 20\niRallyMax = 3\n";
		static cfg::Ini ini26;
		True("INI with the flight keys parses", ini26.Parse(text, strlen(text)));
		cfg::Settings s = cfg::Load(ini26);
		True("the flight keys are read", s.squadFleeHome && s.homeMinFromTarget == 800.f && s.homeMaxDistance == 6000.f &&
			s.squadHelpless == 0.5f && s.squadRally && s.rallyArrive == 250.f && s.rallyQuiet == 3.f && s.rallyTime == 20.f &&
			s.rallyMax == 3);
		const char* cut = "[Squad]\nfHelpless = 2\niRallyMax = 9\nfRallyArrive = 1\nfRallyTime = 0\n";
		static cfg::Ini c26;
		True("cut: fHelpless to 1, iRallyMax to 4 (the starts an entry keeps), fRallyArrive to 10, fRallyTime to 0.5",
			c26.Parse(cut, strlen(cut)) && cfg::Load(c26).squadHelpless == 1.f && cfg::Load(c26).rallyMax == sq::kRallyKeep &&
			cfg::Load(c26).rallyArrive == 10.f && cfg::Load(c26).rallyTime == 0.5f);
		const char* v25ini = "[Squad]\nbEnable = 1\nbLog = 1\nbWeighOnSight = 1\nbFledRemember = 1\n";
		static cfg::Ini old25;
		True("an INI of version 25 leaves the new keys at their built-in values", old25.Parse(v25ini, strlen(v25ini)) &&
			!cfg::Load(old25).squadFleeHome && cfg::Load(old25).squadHelpless == 0.f && !cfg::Load(old25).squadRally &&
			cfg::Load(old25).squadWeighOnSight);
		True("the move layer does not see the flight keys", !cfg::MoveDiffers(s, d));
		{
			FILE* file = nullptr;
			fopen_s(&file, "NVCombat.ini", "rb");
			if (file) {
				static char buf26[65536];
				size_t len = fread(buf26, 1, sizeof(buf26), file);
				fclose(file);
				static cfg::Ini shipped26;
				float h = -1.f, p = -1.f, r = -1.f, mn = -1.f, mx = -1.f, ar = -1.f, q = -1.f, tm = -1.f, rm = -1.f;
				bool parsed = len < sizeof(buf26) && shipped26.Parse(buf26, len);
				True("the settings file parses (version 26) and has the flight keys at their built-in values", parsed &&
					shipped26.Find("Squad", "bFleeHome", h) && h == 0.f && shipped26.Find("Squad", "fHelpless", p) && p == 0.f &&
					shipped26.Find("Squad", "bRally", r) && r == 0.f && shipped26.Find("Squad", "fHomeMinFromTarget", mn) &&
					mn == 1000.f && shipped26.Find("Squad", "fHomeMaxDistance", mx) && mx == 8000.f &&
					shipped26.Find("Squad", "fRallyArrive", ar) && ar == 300.f && shipped26.Find("Squad", "fRallyQuiet", q) &&
					q == 4.f && shipped26.Find("Squad", "fRallyTime", tm) && tm == 25.f &&
					shipped26.Find("Squad", "iRallyMax", rm) && rm == 2.f);
				char notes26[512];
				True("the settings file still writes no note (version 26)", cfg::DesignNotes(shipped26, notes26, sizeof(notes26)) == 0);
			}
			else True("plugin\\NVCombat.ini opens (version 26)", false);
		}

		// the engine's answer, read from the place before and after (0x99EBE0)
		int cellA = 1, cellB = 2, ally = 3, destRef = 4;
		sq::PlaceView fresh = { 0.f, 0.f, 0.f, nullptr, nullptr, 0u };
		sq::PlaceView none = fresh; none.flags = 1u;
		sq::PlaceView toAlly = { 100.f, 200.f, 0.f, &cellA, &ally, 0u };
		sq::PlaceView door = { 50.f, 60.f, 0.f, &cellB, nullptr, 0u };
		sq::PlaceView cover = { 70.f, 80.f, 0.f, &cellA, nullptr, 0u };
		sq::PlaceView toDest = { 5.f, 6.f, 0.f, &cellA, &destRef, 0u };
		float destPoint[3] = { 70.f, 80.f, 0.f };
		True("nothing: the empty flag set by the call", sq::FleeBranchOf(fresh, none, false, nullptr, nullptr, true, true, &cellA) ==
			sq::kFleeNothing);
		True("an ally: a reference that is not the destination's", sq::FleeBranchOf(fresh, toAlly, true, &destRef, nullptr, true,
			true, &cellA) == sq::kFleeAlly && sq::FleeBranchOf(fresh, toAlly, false, nullptr, nullptr, false, false, &cellA) ==
			sq::kFleeAlly);
		True("the destination: its reference, or its point", sq::FleeBranchOf(fresh, toDest, true, &destRef, nullptr, true, true,
			&cellA) == sq::kFleeDestination && sq::FleeBranchOf(fresh, cover, true, nullptr, destPoint, true, true, &cellA) ==
			sq::kFleeDestination);
		True("a door's far side lies in another space; cover in his", sq::FleeBranchOf(fresh, door, false, nullptr, nullptr,
			true, true, &cellA) == sq::kFleeDoor && sq::FleeBranchOf(fresh, cover, false, nullptr, nullptr, true, true, &cellA) ==
			sq::kFleeCover);
		True("without a path object no cover (a door); type 10 no door (cover)", sq::FleeBranchOf(fresh, cover, false, nullptr,
			nullptr, false, true, &cellA) == sq::kFleeDoor && sq::FleeBranchOf(fresh, door, false, nullptr, nullptr, true, false,
			&cellA) == sq::kFleeCover);
		True("unread: no change, or no way left that writes a point", sq::FleeBranchOf(fresh, fresh, false, nullptr, nullptr,
			true, true, &cellA) == sq::kFleeUnread && sq::FleeBranchOf(fresh, cover, false, nullptr, nullptr, false, false,
			&cellA) == sq::kFleeUnread);
		True("branch names", strcmp(sq::FleeBranchName(sq::kFleeNothing), "nothing") == 0 &&
			strcmp(sq::FleeBranchName(sq::kFleeHomeFirst), "home first") == 0 && strcmp(sq::FleeBranchName(-1), "none") == 0);

		// the home: a ganger 1500 units from the player, his start 3000 from the player and 2000 from him
		True("home usable", sq::HomeCheck(true, true, true, 3000.f, 1500.f, 2000.f, 1000.f, 8000.f) == sq::kHomeOk);
		True("home refused: no start, another space, near the target, not farther, too far",
			sq::HomeCheck(false, true, true, 3000.f, 1500.f, 2000.f, 1000.f, 8000.f) == sq::kHomeNoStart &&
			sq::HomeCheck(true, false, true, 3000.f, 1500.f, 2000.f, 1000.f, 8000.f) == sq::kHomeOtherSpace &&
			sq::HomeCheck(true, true, true, 900.f, 500.f, 600.f, 1000.f, 8000.f) == sq::kHomeNearTarget &&
			sq::HomeCheck(true, true, true, 1500.f, 1500.f, 10.f, 1000.f, 8000.f) == sq::kHomeNotFarther &&
			sq::HomeCheck(true, true, true, 9000.f, 1500.f, 8500.f, 1000.f, 8000.f) == sq::kHomeTooFar);
		True("home without a target: only the space and the distance from him count",
			sq::HomeCheck(true, true, false, -1.f, -1.f, 2000.f, 1000.f, 8000.f) == sq::kHomeOk &&
			sq::HomeCheck(true, true, false, -1.f, -1.f, 9000.f, 1000.f, 8000.f) == sq::kHomeTooFar);

		// fHelpless with R3's gangers (ratio 0.173 to 0.209; thresholds 0.74, 0.04, 0.02)
		True("helpless at 0.5: 0.173 against 0.74 yes; 0.209 against 0.04 no; off at 0; a threshold at or under 0 never",
			sq::Helpless(0.173f, 0.74f, 0.5f) && !sq::Helpless(0.209f, 0.04f, 0.5f) && !sq::Helpless(0.173f, 0.74f, 0.f) &&
			!sq::Helpless(0.f, -0.3f, 0.5f) && !sq::Helpless(-1.f, 0.74f, 0.5f));
		True("the plugin's answer: home first in place of the ally, door, cover and nothing, not of a destination",
			sq::FleeAnswer(sq::kFleeAlly, true, true, false) == sq::kFleeHomeFirst &&
			sq::FleeAnswer(sq::kFleeDoor, true, true, false) == sq::kFleeHomeFirst &&
			sq::FleeAnswer(sq::kFleeCover, true, true, true) == sq::kFleeHomeFirst &&
			sq::FleeAnswer(sq::kFleeNothing, true, true, false) == sq::kFleeHomeFirst &&
			sq::FleeAnswer(sq::kFleeDestination, true, true, true) == sq::kFleeDestination);
		True("the plugin's answer: home after nothing with bFleeHome only; the engine's without a usable home",
			sq::FleeAnswer(sq::kFleeNothing, true, false, true) == sq::kFleeHome &&
			sq::FleeAnswer(sq::kFleeAlly, true, false, true) == sq::kFleeAlly &&
			sq::FleeAnswer(sq::kFleeNothing, true, false, false) == sq::kFleeNothing &&
			sq::FleeAnswer(sq::kFleeNothing, false, true, true) == sq::kFleeNothing);

		// the flight table and the rally
		static sq::Flight flights[3];
		True("no entry for a man never answered", !sq::FlightEntry(flights, 3, 0xFF0023B7u));
		sq::Flight* f = sq::FlightNote(flights, 3, 0xFF0023B7u);
		True("a new entry: his ref, no branch, no rally", f && f->ref == 0xFF0023B7u && f->branch == sq::kFleeNone &&
			!f->rallying && sq::RalliesWithin(*f, 100.0, 300.0) == 0 && sq::FlightEntry(flights, 3, 0xFF0023B7u) == f);
		f->at = 10.0; f->branch = sq::kFleeHome;
		sq::Flight* g = sq::FlightNote(flights, 3, 0xFF0023B6u); g->at = 5.0; g->branch = sq::kFleeNothing;
		sq::Flight* h = sq::FlightNote(flights, 3, 0xFF0023B9u); h->at = 20.0;
		sq::Flight* k = sq::FlightNote(flights, 3, 0xFF001765u);
		True("a full table: a new man takes the entry with the oldest answer (5 s), cleared", k == g && k->ref == 0xFF001765u &&
			k->branch == sq::kFleeNone && !sq::FlightEntry(flights, 3, 0xFF0023B6u) && sq::FlightEntry(flights, 3, 0xFF0023B7u) == f);
		True("a place to measure against: home, an ally, a door, cover, a destination; not nothing or none",
			sq::FlightHasPlace(*f) && !sq::FlightHasPlace(*k) && !sq::FlightHasPlace(sq::Flight()));
		True("a rally starts: fleeing, the same fight, a place, his space, 250 of 300 units, 5 s quiet, 0 of 2",
			sq::RallyStarts(true, true, true, true, 250.f, 300.f, 5.f, 4.f, 0, 2));
		True("no rally: not fleeing, another fight, no place, another space, 301 units, hit 3 s ago, 2 of 2",
			!sq::RallyStarts(false, true, true, true, 250.f, 300.f, 5.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, false, true, true, 250.f, 300.f, 5.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, true, false, true, 250.f, 300.f, 5.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, true, true, false, 250.f, 300.f, 5.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, true, true, true, 301.f, 300.f, 5.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, true, true, true, 250.f, 300.f, 3.f, 4.f, 0, 2) &&
			!sq::RallyStarts(true, true, true, true, 250.f, 300.f, 5.f, 4.f, 2, 2));
		True("a rally for a man nobody hit in this fight (hurt -1)", sq::RallyStarts(true, true, true, true, 0.f, 300.f, -1.f, 4.f,
			0, 2));
		sq::RallyNote(*f, 100.0);
		sq::RallyNote(*f, 150.0);
		True("two rallies within 300 s; the first one out of the memory at 400.1 s", sq::RalliesWithin(*f, 200.0, 300.0) == 2 &&
			sq::RalliesWithin(*f, 400.1, 300.0) == 1);
		for (int i = 0; i < 5; i++) sq::RallyNote(*f, 200.0 + i);
		// starts at 100, 150, then 200 to 204: the entry keeps 201 to 204
		True("the entry keeps the last four starts", sq::RalliesWithin(*f, 210.0, 1000.0) == sq::kRallyKeep &&
			sq::RalliesWithin(*f, 210.0, 9.5) == 4 && sq::RalliesWithin(*f, 210.0, 8.5) == 3 &&
			sq::RalliesWithin(*f, 210.0, 6.5) == 1);
		True("a rally goes on, ends by time (25 s), by a hit (another stamp), by another fight",
			sq::RallyEnds(100.0, 110.0, 25.f, 950.f, 950.f, true) == sq::kRallyGoesOn &&
			sq::RallyEnds(100.0, 125.0, 25.f, 950.f, 950.f, true) == sq::kRallyTimeOver &&
			sq::RallyEnds(100.0, 110.0, 25.f, 950.f, 1012.f, true) == sq::kRallyHit &&
			sq::RallyEnds(100.0, 110.0, 25.f, 950.f, 950.f, false) == sq::kRallyOtherFight);
		True("the rally's gate answer shuts the gate (1000 s)", sq::GateShut(sq::kRallyGateSeconds));
	}

	// ---- version 27 (docs/feature-plan.md, F3, "After step 8", item 9): the rally's weigh kept due, bNoPlaceFight
	{
		True("the rally's weigh: due while the gate has not answered and he does not run (fst 0 or 2)",
			sq::RallyWeighDue(false, 0) && sq::RallyWeighDue(false, 2));
		True("the rally's weigh: not while he runs (fst 1), not after the gate answered",
			!sq::RallyWeighDue(false, 1) && !sq::RallyWeighDue(true, 0) && !sq::RallyWeighDue(true, 2) &&
			!sq::RallyWeighDue(true, 1));
		True("a new flight entry has no rally weighed and no write", !sq::Flight().rallyWeighed && sq::Flight().rallyDueWrites == 0);
		True("no place, he fights on: the key, FindCombatLocation, type 12, an answer, still nothing",
			sq::NoPlaceFights(true, true, 12, true, sq::kFleeNothing));
		True("no place: not without the key, not in the direct flee, not for type 10, not without an answer",
			!sq::NoPlaceFights(false, true, 12, true, sq::kFleeNothing) &&
			!sq::NoPlaceFights(true, false, 12, true, sq::kFleeNothing) &&
			!sq::NoPlaceFights(true, true, 10, true, sq::kFleeNothing) &&
			!sq::NoPlaceFights(true, true, 12, false, sq::kFleeNothing));
		True("no place: not when he has one (an ally, cover, a door, a destination, his home), not for an unread answer",
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeAlly) && !sq::NoPlaceFights(true, true, 12, true, sq::kFleeCover) &&
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeDoor) &&
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeDestination) &&
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeHome) &&
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeHomeFirst) &&
			!sq::NoPlaceFights(true, true, 12, true, sq::kFleeUnread));
		True("with bFleeHome and a usable home the answer is home, so no refusal",
			!sq::NoPlaceFights(true, true, 12, true, sq::FleeAnswer(sq::kFleeNothing, true, false, true)) &&
			sq::NoPlaceFights(true, true, 12, true, sq::FleeAnswer(sq::kFleeNothing, false, false, true)));
		// version 40: 9, the away point of a rival's escape (it was "nothing past 8" until version 39); version 41, third
		// build: 10, where he stands
		// version 44: 11, hidden ground
		True("the branch names of 8 to 11, and nothing past them", strcmp(sq::FleeBranchName(sq::kFleeFightsOn),
			"no place, he fights on") == 0 && strcmp(sq::FleeBranchName(sq::kFleeAway), "the away point") == 0 &&
			sq::kFleeStands == 10 && strcmp(sq::FleeBranchName(sq::kFleeStands), "where he stands") == 0 &&
			sq::kFleeGround == 11 && strcmp(sq::FleeBranchName(sq::kFleeGround), "hidden ground") == 0 &&
			strcmp(sq::FleeBranchName(12), "none") == 0);
		sq::Flight r = sq::Flight();
		True("a place to measure a rally against: not 8", (r.branch = sq::kFleeFightsOn, !sq::FlightHasPlace(r)));
	}

	// ---- version 28 (docs/feature-plan.md, F8, "The design" and "Version 28, built"): NPC sight by light (sight_math.h),
	// against the formula's model (engine_model.h, SightV)
	{
		True("the formula's 25 arguments take 0x64 bytes, in the stack's order",
			sizeof(sight::Args) == 0x64 && offsetof(sight::Args, seen) == 0x0C && offsetof(sight::Args, distance) == 0x10 &&
			offsetof(sight::Args, light) == 0x14 && offsetof(sight::Args, invisible) == 0x1C &&
			offsetof(sight::Args, sneaking) == 0x28 && offsetof(sight::Args, outdoors) == 0x40 &&
			offsetof(sight::Args, soundOut) == 0x4C && offsetof(sight::Args, sightOut) == 0x50 &&
			offsetof(sight::Args, perceptionOut) == 0x54 && offsetof(sight::Args, armorPenalty) == 0x60);
		sight::Cfg none;
		True("built in: off, no log, a sneaking target scaled, interiors not, no distance limit, one NPC row in 20",
			!none.on && !none.log && none.sneaking && !none.interiors && none.maxRange == 0.f && none.logEvery == 20);
		sight::Cfg c;
		c.on = true;
		c.dayMult = 4.f;
		c.nightMult = 2.f;
		c.lightDay = 60;
		c.lightNight = 20;
		Near("k at iLightDay: fDayMult", sight::K(c, 60), 4.0, 1e-6);
		Near("k above iLightDay", sight::K(c, 150), 4.0, 1e-6);
		Near("k at iLightNight: fNightMult", sight::K(c, 20), 2.0, 1e-6);
		Near("k below iLightNight", sight::K(c, -3), 2.0, 1e-6);
		Near("k halfway between: a straight line", sight::K(c, 40), 3.0, 1e-6);
		Near("k a quarter of the way", sight::K(c, 30), 2.5, 1e-6);
		sight::Cfg same = c;
		same.lightNight = 60;
		True("iLightDay at iLightNight: fDayMult at it and above, fNightMult below",
			sight::K(same, 60) == 4.f && sight::K(same, 59) == 2.f);
		sight::Cfg upside = c;
		upside.lightDay = 10;
		upside.lightNight = 50;
		True("iLightDay below iLightNight: fDayMult at iLightDay and above, no division",
			sight::K(upside, 10) == 4.f && sight::K(upside, 30) == 4.f && sight::K(upside, 9) == 2.f);

		sight::Args a = model::SightPair(4000.f, 80);
		True("applied: on, seen, outdoors, standing", sight::Applies(c, a, 4.f, sight::kWhoPlayerSeen) == sight::kApplied);
		Near("the distance handed on: 4000 / 4", sight::Scaled(4000.f, 4.f), 1000.0, 1e-4);
		sight::Cfg off = c;
		off.on = false;
		True("bOn 0: not applied", sight::Applies(off, a, 4.f, sight::kWhoPlayerSeen) == sight::kOff);
		sight::Args b = a;
		b.seen = 0;
		True("not seen (no line of sight inside the cone): not applied", sight::Applies(c, b, 4.f, sight::kWhoPlayerSeen) == sight::kNotSeen);
		b = a;
		b.invisible = 1;
		True("under a Stealth Boy: not applied", sight::Applies(c, b, 4.f, sight::kWhoPlayerSeen) == sight::kInvisible);
		b = a;
		b.outdoors = 0;
		sight::Cfg in = c;
		in.interiors = true;
		True("the looker indoors: not applied; with bInteriors applied",
			sight::Applies(c, b, 4.f, sight::kWhoPlayerSeen) == sight::kIndoors && sight::Applies(in, b, 4.f, sight::kWhoPlayerSeen) == sight::kApplied);
		b = a;
		b.sneaking = 1;
		sight::Cfg noSneak = c;
		noSneak.sneaking = false;
		True("a sneaking target: applied as built; with bSneaking 0 not",
			sight::Applies(c, b, 4.f, sight::kWhoPlayerSeen) == sight::kApplied && sight::Applies(noSneak, b, 4.f, sight::kWhoPlayerSeen) == sight::kSneaking);
		sight::Cfg limited = c;
		limited.maxRange = 5000.f;
		b = a;
		b.distance = 5000.f;
		sight::Args beyond = a;
		beyond.distance = 5000.5f;
		True("fMaxRange 5000: applied at 4000 and 5000, not at 5000.5",
			sight::Applies(limited, a, 4.f, sight::kWhoPlayerSeen) == sight::kApplied && sight::Applies(limited, b, 4.f, sight::kWhoPlayerSeen) == sight::kApplied &&
			sight::Applies(limited, beyond, 4.f, sight::kWhoPlayerSeen) == sight::kBeyondMax);
		b = a;
		b.distance = std::numeric_limits<float>::quiet_NaN();
		True("a distance that is not a number: not applied", sight::Applies(c, b, 4.f, sight::kWhoPlayerSeen) == sight::kBeyondMax);
		True("k 1: not applied", sight::Applies(c, a, 1.f, sight::kWhoPlayerSeen) == sight::kOne);
		// version 29: who looks
		True("an NPC looks at an NPC: applied", sight::Applies(c, a, 4.f, sight::kWhoNpcs) == sight::kApplied);
		True("the player looks at an NPC: not applied with bPlayerLooks 0",
			sight::Applies(c, a, 4.f, sight::kWhoPlayerLooks) == sight::kPlayerLooks);
		True("a looker who was not read: not applied with bPlayerLooks 0",
			sight::Applies(c, a, 4.f, sight::kWhoUnknown) == sight::kPlayerLooks);
		sight::Cfg looks = c;
		looks.playerLooks = true;
		True("bPlayerLooks 1: the player's look and an unread looker are applied",
			sight::Applies(looks, a, 4.f, sight::kWhoPlayerLooks) == sight::kApplied &&
			sight::Applies(looks, a, 4.f, sight::kWhoUnknown) == sight::kApplied);
		True("bOn 0 comes first: the player's look is 'off'", sight::Applies(off, a, 4.f, sight::kWhoPlayerLooks) == sight::kOff);
		b = a;
		b.seen = 0;
		True("bPlayerLooks 1 and not seen: not applied", sight::Applies(looks, b, 4.f, sight::kWhoPlayerLooks) == sight::kNotSeen);

		Near("radius: bOn 0: the game's value", sight::RadiusValue(off, 3066.f, true), 3066.0, 1e-3);
		Near("radius: on: the game's value times the larger k", sight::RadiusValue(c, 3066.f, true), 12264.0, 1e-2);
		sight::Cfg nightLarger = c;
		nightLarger.nightMult = 5.f;
		Near("radius: fNightMult when it is the larger", sight::RadiusValue(nightLarger, 3066.f, true), 15330.0, 1e-2);
		Near("radius: the part cannot act: the game's value", sight::RadiusValue(c, 3066.f, false), 3066.0, 1e-3);
		sight::Cfg capped = c;
		capped.maxRange = 8000.f;
		Near("radius: at most fMaxRange", sight::RadiusValue(capped, 3066.f, true), 8000.0, 1e-3);
		capped.maxRange = 1000.f;
		Near("radius: never under the game's value (fMaxRange 1000)", sight::RadiusValue(capped, 3066.f, true), 3066.0, 1e-3);
		sight::Cfg tiny = c;
		tiny.dayMult = 0.5f;
		tiny.nightMult = 0.5f;
		Near("radius: never under the game's value (k 0.5)", sight::RadiusValue(tiny, 3066.f, true), 3066.0, 1e-3);

		sight::Args s = a;
		s.lookerLevel = 5;
		s.targetLevel = 2;
		s.armorPenalty = 10;
		True("the sneak value: 50 + (2 - 5) x 5 + (50 - 2 x 10) - 10 = 55", sight::SneakValue(s, 5, 50, 10) == 55);
		s.targetLevel = 10;
		s.armorPenalty = 0;
		True("the sneak value: the start bonus not below 0: 50 + 25 + 0 = 75", sight::SneakValue(s, 5, 50, 10) == 75);
		True("NPC rows, one in 3: the 1st, 4th, 7th", sight::NpcRowDue(1, 3) && !sight::NpcRowDue(2, 3) &&
			!sight::NpcRowDue(3, 3) && sight::NpcRowDue(4, 3) && sight::NpcRowDue(7, 3));
		True("NPC rows, one in 1: every one", sight::NpcRowDue(1, 1) && sight::NpcRowDue(2, 1));

		// The formula's model with the hook's rule: the farthest distance at which the target is seen (v above 0), by
		// bisection; v grows as the distance falls.
		model::SightGs g;
		auto seenAt = [&g](float dist, int light, bool outdoors, const sight::Cfg& cfg) {
			sight::Args p = model::SightPair(dist, light);
			p.outdoors = outdoors ? 1u : 0u;
			float k = sight::K(cfg, light);
			if (sight::Applies(cfg, p, k, sight::kWhoPlayerSeen) == sight::kApplied) p.distance = sight::Scaled(p.distance, k);
			return model::SightV(p, g) > 0;
		};
		auto rangeOf = [&seenAt](int light, bool outdoors, const sight::Cfg& cfg) {
			float lo = 0.f, hi = 40000.f;
			if (!seenAt(lo, light, outdoors, cfg)) return 0.f;
			for (int i = 0; i < 60; i++) {
				float mid = 0.5f * (lo + hi);
				if (seenAt(mid, light, outdoors, cfg)) lo = mid;
				else hi = mid;
			}
			return lo;
		};
		Near("the game's range at light 100, Perception 5, outdoors: the design's 3,308 units", rangeOf(100, true, off),
			3307.8, 1.0);
		Near("the game's range at light 70: about 2,860", rangeOf(70, true, off), 2861.0, 1.0);
		Near("the game's range at light 15: about 780", rangeOf(15, true, off), 783.2, 1.0);
		Near("the game's range at light 7: never seen", rangeOf(7, true, off), 0.0, 0.0);
		Near("the game's range indoors at light 100: half", rangeOf(100, false, off), 3307.8 / 2.0, 1.0);
		Near("scaled at light 100 (k 4): 4 times", rangeOf(100, true, c) / rangeOf(100, true, off), 4.0, 0.001);
		Near("scaled at light 40 (k 3): 3 times", rangeOf(40, true, c) / rangeOf(40, true, off), 3.0, 0.001);
		Near("scaled at light 15 (k 2): 2 times", rangeOf(15, true, c) / rangeOf(15, true, off), 2.0, 0.001);
		Near("scaled at light 7: the dark stays dark", rangeOf(7, true, c), 0.0, 0.0);
		Near("indoors with bInteriors 0: the game's range", rangeOf(100, false, c), rangeOf(100, false, off), 0.0);
		Near("fMaxRange 5000 at light 100 (k 4): the range held at 5000", rangeOf(100, true, limited), 5000.0, 0.01);
		{
			// a running target that is not seen is heard: the scale leaves it as the game has it
			sight::Args heard = model::SightPair(1500.f, 100);
			heard.seen = 0;
			heard.moving = 1;
			heard.running = 1;
			heard.bootWeight = 10;
			float t1[3], t2[3];
			heard.soundOut = &t1[0];
			heard.sightOut = &t1[1];
			heard.perceptionOut = &t1[2];
			int game = model::SightV(heard, g);
			sight::Args sent = heard;
			float k = sight::K(c, sent.light);
			if (sight::Applies(c, sent, k, sight::kWhoPlayerSeen) == sight::kApplied) sent.distance = sight::Scaled(sent.distance, k);
			sent.soundOut = &t2[0];
			sent.sightOut = &t2[1];
			sent.perceptionOut = &t2[2];
			True("a target not seen keeps the game's value and terms with the scale on",
				model::SightV(sent, g) == game && memcmp(t1, t2, sizeof(t1)) == 0 && t1[0] > 0.f && t1[1] == 0.f);
		}

		static cfg::Ini sini;   // static: an Ini is 27 KB (see version 21's block)
		const char* stext = "[Sight]\nbOn = 1\nfDayMult = 6\nfNightMult = 1.5\niLightDay = 55\niLightNight = 12\n"
			"fMaxRange = 8000\nbSneaking = 0\nbInteriors = 1\nbPlayerLooks = 1\nbLog = 1\niLogEvery = 0\n";
		sini.Parse(stext, strlen(stext));
		sight::Cfg r = cfg::Load(sini).sight;
		True("[Sight] read: every key, iLogEvery cut to 1", r.on && r.dayMult == 6.f && r.nightMult == 1.5f &&
			r.lightDay == 55 && r.lightNight == 12 && r.maxRange == 8000.f && !r.sneaking && r.interiors && r.playerLooks &&
			r.log && r.logEvery == 1);
		static cfg::Ini nini;
		const char* ntext = "[Camera]\nbEnable = 0\n";
		nini.Parse(ntext, strlen(ntext));
		sight::Cfg n = cfg::Load(nini).sight;
		True("no [Sight] section: the built-in values (version 29: fDayMult 5, bPlayerLooks 0)", !n.on && n.dayMult == 5.f &&
			n.nightMult == 2.f && n.lightDay == 70 && n.lightNight == 15 && !n.playerLooks && !n.log && n.logEvery == 20);

		// Version 29: the model with the copy's exponent (5, set by Sweet Dynamic Detection System at each load) gives
		// session 1's rows to the digit (reference/wildcard/f8/NVCombat_sight_session1.csv), and the scale is k times
		// at that exponent too.
		{
			model::SightGs g5;
			g5.attenuation = 5.f;
			float t[3];
			sight::Args row = model::SightPair(148.6f, 100);   // t 48.703, NPC 1B02034C looks at NPC 1B02034D
			row.perception = 6;
			row.soundOut = &t[0];
			row.sightOut = &t[1];
			row.perceptionOut = &t[2];
			int v = model::SightV(row, g5);
			True("session 1, an NPC pair at 148.6 units, light 100, P 6: sight 123.84, Perception 25.65, v 114",
				fabs(t[1] - 123.842f) < 0.02f && fabs(t[2] - 25.653f) < 0.02f && v == 114);
			sight::Args pl = model::SightPair(1399.6f, 77);    // NPC FF001128 (P 5) looks at the sneaking player, run toggle on
			pl.sneaking = 1;
			pl.running = 1;
			pl.sneak = 32;                                      // the logged sneak value (sval), taken whole: no start bonus
			pl.lookerLevel = 5;
			pl.targetLevel = 5;
			pl.soundOut = &t[0];
			pl.sightOut = &t[1];
			pl.perceptionOut = &t[2];
			g5.startBonus = 0;                                  // the sneak value 32 is the whole value
			v = model::SightV(pl, g5);
			True("session 1, the player sneaking at 1399 units, light 77, run flag: sight 35.4 (x 1.2), Perception -9.16, v -8",
				fabs(t[1] - 35.415f) < 0.05f && fabs(t[2] - -9.156f) < 0.05f && v == -8);
			model::SightGs g5s;
			g5s.attenuation = 5.f;
			auto range5 = [&g5s](int light, const sight::Cfg& cfg) {
				auto seenAt = [&](float dist) {
					sight::Args p = model::SightPair(dist, light);
					p.perception = 6;
					float k = sight::K(cfg, light);
					if (sight::Applies(cfg, p, k, sight::kWhoPlayerSeen) == sight::kApplied) p.distance = sight::Scaled(p.distance, k);
					return model::SightV(p, g5s) > 0;
				};
				float lo = 0.f, hi = 40000.f;
				if (!seenAt(lo)) return 0.f;
				for (int i = 0; i < 60; i++) {
					float mid = 0.5f * (lo + hi);
					if (seenAt(mid)) lo = mid;
					else hi = mid;
				}
				return lo;
			};
			sight::Cfg v29;                                     // the built-in values with bOn
			v29.on = true;
			sight::Cfg v29off = v29;
			v29off.on = false;
			Near("exponent 5, P 6, light 78, standing still, no run flag: the game's range 1,473 units", range5(78, v29off),
				1473.0, 1.0);
			Near("exponent 5, light 78 (k 5): 5 times", range5(78, v29) / range5(78, v29off), 5.0, 0.001);
			Near("exponent 5, light 15 (k 2): 2 times", range5(15, v29) / range5(15, v29off), 2.0, 0.001);
			Near("exponent 5, light 0, P 6: never seen, scaled or not", range5(0, v29), 0.0, 0.0);
		}
	}

	TestF10();
	TestShooter();
	TestTactics();
	TestByKind();   // version 42
	TestRumble();   // version 31
	TestDeathRumble();   // version 32
	TestRival();   // version 34
	{
		// version 36: the [Probe] keys
		static cfg::Ini pini;
		const char* ptext = "[Probe]\nbLoadWatch = 1\nsForm = FF0023E5\nsAddr1 = 0x2627B000\nsAddr2 = 2627b138 ; a comment\n";
		pini.Parse(ptext, strlen(ptext));
		cfg::Settings ps = cfg::Load(pini);
		unsigned f = 0, a1 = 0, a2 = 0;
		True("[Probe] read: bLoadWatch 1, sForm FF0023E5, sAddr1 2627B000 with 0x, sAddr2 in small letters",
			ps.probe.loadWatch && cfg::ParseHex(ps.probe.form, f) && f == 0xFF0023E5u && cfg::ParseHex(ps.probe.addr1, a1) &&
			a1 == 0x2627B000u && cfg::ParseHex(ps.probe.addr2, a2) && a2 == 0x2627B138u);
		static cfg::Ini eini;
		const char* etext = "[Probe]\nsForm =\nsAddr1 = 2627B00G\n";
		eini.Parse(etext, strlen(etext));
		cfg::Settings es = cfg::Load(eini);
		unsigned x = 1;
		True("[Probe] built in: bLoadWatch 0; an empty value and a value with a non-hex digit give no address",
			!es.probe.loadWatch && !cfg::ParseHex(es.probe.form, x) && !cfg::ParseHex(es.probe.addr1, x) &&
			!cfg::ParseHex("0", x) && !cfg::ParseHex("123456789", x));
	}
	g_failed += TestProbe();   // version 36
	{
		// version 37: the [Fix] keys
		static cfg::Ini fini;
		const char* ftext = "[Fix]\nbSet3DGuard = 0\niSet3DGuardLog = 5\n";
		fini.Parse(ftext, strlen(ftext));
		cfg::Settings fs = cfg::Load(fini);
		True("[Fix] read: bSet3DGuard 0, iSet3DGuardLog 5", !fs.fix.set3dGuard && fs.fix.set3dGuardLog == 5);
		cfg::Settings d;
		True("[Fix] built in: bSet3DGuard 1, iSet3DGuardLog 32", d.fix.set3dGuard && d.fix.set3dGuardLog == 32);
	}
	g_failed += TestGuard();   // version 37
	{
		// version 51: the camera sliders of the pause menu's Tweaks page
		static cfg::Ini iniFile, scratch;
		const char* itext = "[Camera]\nbEnable = 1\nfRestFOV = 81\nfRestSide = 55\nfRestHeight = -22\nfRestDistance = 100\n[Aim]\n"
			"bEnable = 1\nfZoomPistol = 1.823\nfZoomRifle = 2.320\n[Dynamic]\nbEnable = 1\nfStrength = 2\nfDrawnDistance = 15\n";
		True("menu: the INI beside it parses", iniFile.Parse(itext, strlen(itext)));
		const cfg::Settings file = cfg::Load(iniFile);
		// a file as lStewieAl's Tweaks writes it: over 384 keys before the section, comments, CRLF, another section after it
		static char big[65536];
		size_t n = 0;
		n += _snprintf_s(big, sizeof(big), _TRUNCATE, "[Tweaks]\r\n");
		for (int i = 0; i < 1000; i++) n += _snprintf_s(big + n, sizeof(big) - n, _TRUNCATE, "; a note\r\nbKey%d = 1\r\n", i);
		_snprintf_s(big + n, sizeof(big) - n, _TRUNCATE, "[NVCombat Camera Old]\r\nfSide=33\r\n[nvcombat camera]\r\nbEnable= 1\r\n"
			"fDistance= 150.000000\r\nfDrawnDistance= -10.5\r\nfStrength= 1\r\nfFOV= 95\r\nfFirstFOV= 105\r\nfSide= 30\r\n"
			"fHeight= -5\r\n\r\n[Other]\r\nfSide = 77\r\n");
		cfg::Menu m = cfg::LoadMenu(big, strlen(big), scratch);
		True("menu: the section behind 1,000 other keys is read, not the sections beside it", m.on && m.haveOn &&
			m.v[cfg::kMenu_Distance] == 150.f && m.v[cfg::kMenu_DrawnDistance] == -10.5f && m.v[cfg::kMenu_Strength] == 1.f &&
			m.v[cfg::kMenu_Fov] == 95.f && m.v[cfg::kMenu_FirstFov] == 105.f && m.v[cfg::kMenu_Side] == 30.f &&
			m.v[cfg::kMenu_Height] == -5.f);
		cfg::Settings s = cfg::WithMenu(file, m);
		True("menu on: each value takes the place of its key", s.restDistance == 150.f && s.dyn.drawn.distance == -10.5f &&
			s.dyn.strength == 1.f && s.restFov == 95.f && s.firstFov == 105.f && s.restSide == 30.f && s.restHeight == -5.f);
		True("menu on: the other keys stay the file's", s.aimDistance == file.aimDistance && s.aimSide == file.aimSide &&
			s.dyn.sneak.distance == file.dyn.sneak.distance && s.camEnable && !cfg::MoveDiffers(s, file));
		for (float fov = 65.f; fov <= 100.f; fov += 5.f) {
			m.v[cfg::kMenu_Fov] = fov;
			cfg::Settings z = cfg::WithMenu(file, m);
			Near("menu: the pistol's aim FOV stays 50.2", cam::AimFov(z.restFov, z.zoomPistol, 1.f), 50.20, 0.03);
			Near("menu: the rifle's aim FOV stays 40.4", cam::AimFov(z.restFov, z.zoomRifle, 1.f), 40.43, 0.03);
		}
		m.on = false;
		s = cfg::WithMenu(file, m);
		True("menu off: nothing changes", s.restDistance == 100.f && s.dyn.drawn.distance == 15.f && s.dyn.strength == 2.f &&
			s.restFov == 81.f && s.zoomPistol == 1.823f && s.zoomRifle == 2.320f && s.firstFov == 0.f && s.restSide == 55.f &&
			s.restHeight == -22.f);
		const char* part = "[NVCombat Camera]\nbEnable = 1\nfDistance = 900\nfHeight = -90\n";
		s = cfg::WithMenu(file, cfg::LoadMenu(part, strlen(part), scratch));
		True("menu: a missing value leaves its key; one outside the slider's range is cut", s.restDistance == 215.f &&
			s.restHeight == -35.f && s.restSide == 55.f && s.restFov == 81.f && s.zoomPistol == 1.823f && s.firstFov == 0.f);
		const char* none = "[Tweaks]\nfDistance = 60\nbEnable = 1\n";
		cfg::Menu gone = cfg::LoadMenu(none, strlen(none), scratch);
		True("menu: without the section nothing is on and nothing is there", !gone.on && !gone.haveOn && !gone.have[0] &&
			!cfg::MenuDiffers(gone, cfg::Menu()));
		True("menu: the start values are the file's of now, the first-person one is the game's", cfg::MenuStart(file, 0, 90.f) == 100.f &&
			cfg::MenuStart(file, 1, 90.f) == 15.f && cfg::MenuStart(file, 2, 90.f) == 2.f && cfg::MenuStart(file, 3, 90.f) == 81.f &&
			cfg::MenuStart(file, 4, 90.f) == 90.f && cfg::MenuStart(file, 5, 90.f) == 55.f && cfg::MenuStart(file, 6, 90.f) == -22.f);

		// the page's file: the same section, keys and ranges as the code's
		FILE* page = nullptr;
		fopen_s(&page, "NVCombat.json", "rb");
		True("plugin\\NVCombat.json opens", page != nullptr);
		if (page) {
			static char json[16384];
			size_t len = fread(json, 1, sizeof(json) - 1, page);
			fclose(page);
			json[len] = 0;
			int sliders = 0, sections = 0;
			for (const char* at = json; (at = strstr(at, "\"slider\"")) != nullptr; at++) sliders++;
			for (const char* at = json; (at = strstr(at, "\"internalCategory\": \"NVCombat Camera\"")) != nullptr; at++) sections++;
			True("the page has seven sliders and its switch, all in the plugin's section", sliders == cfg::kMenuValues &&
				sections == cfg::kMenuValues + 1 && strstr(json, "\"internalName\": \"bEnable\""));
			for (const cfg::MenuKey& k : cfg::kMenuKeys) {
				char name[64];
				_snprintf_s(name, sizeof(name), _TRUNCATE, "\"internalName\": \"%s\"", k.key);
				const char* at = strstr(json, name);
				const char* lo = at ? strstr(at, "\"minValue\": ") : nullptr;
				const char* hi = at ? strstr(at, "\"maxValue\": ") : nullptr;
				True(k.key, lo && hi && float(atof(lo + 12)) == k.lo && float(atof(hi + 12)) == k.hi);
			}
		}

		// the first-person FOV: base 90, a weapon whose sight FOV is 55
		Near("first person at rest: the slider's", cam::FirstFov(90.f, 90.f, 100.f, 55.f), 100.0, 0.0);
		Near("first person, the slider at the game's FOV: nothing changes", cam::FirstFov(71.3f, 90.f, 90.f, 55.f), 71.3f, 0.0);
		Near("first person at the sight FOV: the engine's", cam::FirstFov(55.f, 90.f, 100.f, 55.f), 55.0, 0.0);
		Near("first person under the sight FOV (a weapon mod's zoom): the engine's", cam::FirstFov(30.f, 90.f, 100.f, 55.f), 30.0, 0.0);
		Near("first person halfway into the aim: halfway", cam::FirstFov(72.5f, 90.f, 100.f, 55.f), 77.5, 0.001);
		Near("first person, another mod widens by 6: so does this", cam::FirstFov(96.f, 90.f, 80.f, 55.f), 86.0, 0.001);
		Near("first person, no sight FOV known: the ratio", cam::FirstFov(45.f, 90.f, 100.f, 0.f), 50.0, 0.001);
		bool steady = true, never = true;
		for (float first = 60.f; first <= 110.f; first += 10.f) {
			float before = -1.f;
			for (float fov = 40.f; fov <= 90.f; fov += 0.25f) {
				float v = cam::FirstFov(fov, 90.f, first, 70.f);
				if (v < before) steady = false;
				if (v > first) never = false;
				before = v;
			}
		}
		True("first person: an aim goes one way and never widens the picture, also with the slider under the sight FOV", steady && never);
	}

	printf("\n%s\n", g_failed ? "TESTS FAILED" : "ALL TESTS PASSED");
	return g_failed ? 1 : 0;
}
