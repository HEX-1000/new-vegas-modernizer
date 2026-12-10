"""MU Flashlight: the reach light's rule as frame.txt has it, with checks.

    python flashlight/model.py          the checks for both value sets, then a table of h for the start values
    python flashlight/model.py -v       also the follow of a step frame by frame
    python flashlight/model.py --h 1350 the place, radius, fade and weight the rule gives for one h (the take's
                                        case b compares the game's debug line with this)

The rule: docs/feature-plan.md, F9, "The reach, decided". `h` is the distance along the chain's line from the
master node to the first surface, 2600 when the ray meets nothing. Change frame.txt and this file together: the
checks mean nothing for a formula this file does not hold.
"""
import argparse
import sys

LINE = 2600.0

START = dict(fStart=700, fFull=1000, fSMin=650, fSMax=1300, fRadiusNear=300, fRadiusFar=650, fBack=0.5,
             fFadeNear=1.0, fFadeFar=0.7, fHalfOut=0.10, fHalfIn=0.03)
LONGER = dict(START, fSMax=1700, fRadiusFar=850)


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def safe(v):
    """gr_MUFlashlight.txt's ranges, in its order."""
    o = dict(v)
    o["fStart"] = clamp(v["fStart"], 0, 2500)
    o["fFull"] = clamp(v["fFull"], o["fStart"] + 1, 2600)
    o["fRadiusNear"] = clamp(v["fRadiusNear"], 16, 1000)
    o["fRadiusFar"] = clamp(v["fRadiusFar"], 16, 1000)
    o["fBack"] = clamp(v["fBack"], 0, 1)
    o["fSMin"] = clamp(v["fSMin"], 0, 1500)
    o["fSMax"] = clamp(v["fSMax"], o["fSMin"] + 1, LINE - o["fBack"] * o["fRadiusFar"])
    for k in ("fFadeNear", "fFadeFar"):
        o[k] = clamp(v[k], 0, 4)
    for k in ("fHalfOut", "fHalfIn"):
        o[k] = clamp(v[k], 0, 2)
    return o


def h_from_ray(line_len, ray_rest):
    """frame.txt: h in the node's units from the measured line length and GetP2PRayCastRange's answer."""
    return LINE * (line_len - ray_rest) / line_len


def targets(v, h):
    """The rule's items 1 and 2: the weight and the place to follow."""
    w = clamp((h - v["fStart"]) / (v["fFull"] - v["fStart"]), 0, 1)
    g = (v["fRadiusFar"] - v["fRadiusNear"]) / (v["fSMax"] - v["fSMin"])
    s = (h - v["fBack"] * (v["fRadiusNear"] - g * v["fSMin"])) / (1 + v["fBack"] * g)
    return clamp(s, v["fSMin"], v["fSMax"]), w


def radius(v, s):
    g = (v["fRadiusFar"] - v["fRadiusNear"]) / (v["fSMax"] - v["fSMin"])
    return v["fRadiusNear"] + g * (s - v["fSMin"])


def fade(v, s, w):
    return w * (v["fFadeNear"] + (v["fFadeFar"] - v["fFadeNear"]) * (s - v["fSMin"]) / (v["fSMax"] - v["fSMin"]))


def follow(v, cur, target, dt):
    """Item 4: one frame's step toward the target, fHalfOut when it is farther, fHalfIn when nearer."""
    half = v["fHalfOut"] if target > cur else v["fHalfIn"]
    if half > 0:
        return cur + (target - cur) * (1 - 2 ** (-dt / half))
    return target


def frame(v, state, h, dt):
    """One frame of frame.txt after the gates: returns the written (radius, fade, place) and the new state."""
    dt = 0.0167 if dt <= 0 else min(dt, 0.1)
    st, wt = targets(v, h)
    s = follow(v, state["s"], st, dt)
    w = follow(v, state["w"], wt, dt)
    if w < 0.001:
        w = 0.0
    if w > 0:
        r, f = radius(v, s), fade(v, s, w)
    else:
        r, f = 16.0, 0.0
    return (r, f, s), {"s": s, "w": w}


def steady(v, h):
    """Place, radius, fade and weight once the follow has settled."""
    s, w = targets(v, h)
    if w < 0.001:
        return s, 16.0, 0.0, 0.0
    return s, radius(v, s), fade(v, s, w), w


def checks(name, v):
    bad = []

    def ok(cond, text):
        if not cond:
            bad.append(text)

    ok(safe(v) == v, "the safe ranges change a value: %s" % {k: (v[k], safe(v)[k]) for k in v if v[k] != safe(v)[k]})
    for h in (0, 100, 400, v["fStart"] - 1, v["fStart"]):
        ok(targets(v, h)[1] == 0, "w is not 0 at h %g" % h)
    ok(abs(targets(v, v["fFull"])[1] - 1) < 1e-9, "w is not 1 at fFull")
    h0 = v["fSMin"] + v["fBack"] * v["fRadiusNear"]
    s0 = targets(v, h0)[0]
    ok(abs(s0 - v["fSMin"]) < 1e-6 and abs(radius(v, s0) - v["fRadiusNear"]) < 1e-6,
       "at h = fSMin + fBack fRadiusNear the place is %g, the radius %g" % (s0, radius(v, s0)))
    prev = -1
    for i in range(0, 26001):
        h = i * 0.1
        s, _ = targets(v, h)
        ok(s >= prev - 1e-9, "s falls at h %g" % h)
        prev = s
        if v["fSMin"] < s < v["fSMax"]:
            ok(s + v["fBack"] * radius(v, s) <= h + 1e-6, "the light stands behind the surface at h %g" % h)
        if v["fSMin"] < s:
            ok(s + v["fBack"] * radius(v, s) <= h + 1e-6, "s + fBack R above h at h %g" % h)
    ok(targets(v, 0)[0] == v["fSMin"], "s is not fSMin at h 0")
    ok(targets(v, LINE)[0] == v["fSMax"], "s is not fSMax with no hit (h 2600)")
    ok(abs(targets(v, v["fSMax"] + v["fBack"] * v["fRadiusFar"])[0] - v["fSMax"]) < 1e-6,
       "s does not reach fSMax at h = fSMax + fBack fRadiusFar")
    ok(abs(h_from_ray(2600, 0) - LINE) < 1e-9 and abs(h_from_ray(2600, 1400) - 1200) < 1e-9
       and abs(h_from_ray(2600 * 1.1, 1400 * 1.1) - 1200) < 1e-6, "h from the ray")
    # a step is 99 % followed within 7 half times, both ways, at 60 and 30 frames a second
    for fps in (60, 30):
        dt = 1.0 / fps
        for a, b, half in ((v["fSMin"], v["fSMax"], v["fHalfOut"]), (v["fSMax"], v["fSMin"], v["fHalfIn"])):
            x = a
            n = int(7 * half / dt + 1e-9)
            for _ in range(n):
                x = follow(v, x, b, dt)
            ok(abs(b - x) <= 0.01 * abs(b - a) + 1e-9,
               "%d fps: a step %g -> %g is %.1f %% followed after %d frames" % (fps, a, b, 100 * (x - a) / (b - a), n))
    # dark until the surface is farther than fStart, then no jump: the weight starts from 0
    state = {"s": v["fSMin"], "w": 0.0}
    r = f = None
    for _ in range(120):
        (r, f, s), state = frame(v, state, 600, 1 / 60)
    ok(r == 16 and f == 0, "lit at h 600")
    (r, f, s), state = frame(v, state, v["fStart"] + 100, 1 / 60)
    ok(f < 0.2 * fade(v, s, 1), "the first lit frame at fStart + 100 has fade %g" % f)
    print("%s: %s" % (name, "all checks passed" if not bad else "%d failed" % len(bad)))
    for b in bad[:20]:
        print("   ", b)
    return not bad


def table(v):
    print("\n   h      s      R   fade     w   the surface inside the light's radius")
    for h in (400, 700, 800, 900, 1000, 1200, 1350, 1500, 1625, 1800, 1950, 2600):
        s, r, f, w = steady(v, h)
        inside = "dark" if w == 0 else "no hit" if h >= LINE else "yes" if h <= s + r + 1e-6 else "no"
        print("%5d %6.0f %6.0f %6.2f %5.2f   %s" % (h, s, r, f, w, inside))
    print("a wall is lit up to fSMax + fRadiusFar = %g, less from fSMax + fBack fRadiusFar = %g"
          % (v["fSMax"] + v["fRadiusFar"], v["fSMax"] + v["fBack"] * v["fRadiusFar"]))


def trace(v):
    print("\nfollow at 60 fps: the surface jumps from 600 to 1800 at frame 0 and back to 900 at frame 40")
    state = {"s": v["fSMin"], "w": 0.0}
    for i in range(70):
        h = 600 if i < 0 else 1800 if i < 40 else 900
        (r, f, s), state = frame(v, state, h, 1 / 60)
        if i % 4 == 0 or i in (40, 41, 42):
            print("  frame %2d h %4d  s %6.0f  R %4.0f  fade %.2f  w %.2f" % (i, h, s, r, f, state["w"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-v", action="store_true")
    ap.add_argument("--h", type=float)
    ap.add_argument("--longer", action="store_true", help="with --h: the longer value set")
    a = ap.parse_args()
    if a.h is not None:
        v = LONGER if a.longer else START
        s, r, f, w = steady(v, a.h)
        print("h %.0f: s %.0f R %.0f fade %.2f w %.2f" % (a.h, s, r, f, w))
        return
    good = checks("start values", START) & checks("longer set (fSMax 1700, fRadiusFar 850)", LONGER)
    table(START)
    if a.v:
        trace(START)
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
