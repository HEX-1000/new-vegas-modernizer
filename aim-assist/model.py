"""MU Aim Assist: the arithmetic of mod/NVSE/user_defined_functions/MUAimAssist/frame.txt, checked outside the game.

    python aim-assist/model.py

The script cannot be compiled outside the game, so this file repeats its formulas line by line against a
pinhole camera that projects as JohnnyGuitar's WorldToScreen does (x and y in 0 to 1, y from the top) and is
one to three frames old when the script reads it. It checks the signs, the view axis solve, the damping of
the delayed loop, the follow of a moving target, the stick and the choice of the target. It does not check
the script's syntax or any engine function.

Angles are the game's, in degrees: Z clockwise from north (+y), X positive when looking down.
"""
import math

D = math.pi / 180.0


def direction(z, x):
    return (math.sin(z * D) * math.cos(x * D), math.cos(z * D) * math.cos(x * D), -math.sin(x * D))


def angles_to(cam, p):
    """frame.txt: fYaw = fAtan2 fDX fDY; fPitch = 0 - (fAtan2 fDZ fDXY)"""
    dx, dy, dz = p[0] - cam[0], p[1] - cam[1], p[2] - cam[2]
    return math.atan2(dx, dy) / D, -math.atan2(dz, math.hypot(dx, dy)) / D


def wrap(a):
    if a > 180:
        a -= 360
    elif a < -180:
        a += 360
    return a


class Camera:
    """A pinhole camera at `pos` looking along (z, x), rolled by `roll` degrees, horizontal FOV `fov`."""

    def __init__(self, pos, z, x, fov=90.0, aspect=16 / 9, roll=0.0):
        self.pos, self.z, self.x, self.fov, self.aspect, self.roll = pos, z, x, fov, aspect, roll

    def to_screen(self, p):
        f = direction(self.z, self.x)
        r = (math.cos(self.z * D), -math.sin(self.z * D), 0.0)          # to the right of the view
        u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])   # up
        if self.roll:
            c, s = math.cos(self.roll * D), math.sin(self.roll * D)
            r, u = tuple(c * r[i] + s * u[i] for i in range(3)), tuple(c * u[i] - s * r[i] for i in range(3))
        d = tuple(p[i] - self.pos[i] for i in range(3))
        w = sum(d[i] * f[i] for i in range(3))
        if w <= 1e-4:
            return 0, 0.0, 0.0
        tx = math.tan(self.fov * D / 2)
        ty = tx / self.aspect
        sx = 0.5 + 0.5 * sum(d[i] * r[i] for i in range(3)) / (w * tx)
        sy = 0.5 - 0.5 * sum(d[i] * u[i] for i in range(3)) / (w * ty)
        return (1 if 0 <= sx <= 1 and 0 <= sy <= 1 else 0), sx, sy


def view_axis(cam, az, ax):
    """frame.txt, "the view axis": the angles whose point lands on the screen's centre, or None."""
    cx = math.cos(ax * D)
    a = (cam.pos[0] + 1000 * math.sin(az * D) * cx, cam.pos[1] + 1000 * math.cos(az * D) * cx,
         cam.pos[2] - 1000 * math.sin(ax * D))
    b = (cam.pos[0] + 1000 * math.sin((az + 1) * D) * cx, cam.pos[1] + 1000 * math.cos((az + 1) * D) * cx, a[2])
    cx = math.cos((ax + 1) * D)
    c = (cam.pos[0] + 1000 * math.sin(az * D) * cx, cam.pos[1] + 1000 * math.cos(az * D) * cx,
         cam.pos[2] - 1000 * math.sin((ax + 1) * D))
    oka, sax, say = cam.to_screen(a)
    okb, sbx, sby = cam.to_screen(b)
    okc, scx, scy = cam.to_screen(c)
    if not (oka and okb and okc):
        return None
    kxz, kyz, kxx, kyx = sbx - sax, sby - say, scx - sax, scy - say
    det = kxz * kyx - kxx * kyz
    if abs(det) < 1e-8:
        return None
    rx, ry = 0.5 - sax, 0.5 - say
    return az + (rx * kyx - kxx * ry) / det, ax + (kxz * ry - kyz * rx) / det


def offset(view, yaw, pitch):
    """frame.txt: fOZ, fOX and fOff"""
    oz = wrap(yaw - view[0])
    ox = pitch - view[1]
    c = math.cos(view[1] * D)
    return oz, ox, math.hypot(oz * c, ox)


SET = dict(acq_deg=12.0, acq_rad=100.0, dist_w=1.5, rel_deg=20.0, snap_time=0.25, snap_half=0.05,
           hold_half=0.2, track=1.0, stick_free=0.5)


def window(dist, s=SET):
    cone = max(s["acq_deg"], math.atan2(s["acq_rad"], dist) / D)
    return min(cone, 25.0)


def choose(cam, view, targets, s=SET):
    """frame.txt, "the search". targets: (name, point, distance from the player)."""
    best, pick = 9999.0, None
    for name, p, dist in targets:
        yaw, pitch = angles_to(cam.pos, p)
        off = offset(view, yaw, pitch)[2]
        if off > window(dist, s):
            continue
        score = off + s["dist_w"] * dist * 0.001
        if score < best:
            best, pick = score, name
    return pick


def step(ax, az, view, yaw, pitch, prev, prev2, hold, dt, stick, s=SET):
    """frame.txt, the pull, the follow and the write. Returns the new angles. `prev` is the target's direction
    of the frame before, `prev2` of two frames before: the pull compares that one with the view axis, which is
    about that old too."""
    oz, ox, _ = offset(view, prev2[0], prev2[1])
    half = s["snap_half"] if hold < s["snap_time"] else s["hold_half"]
    g = 1 - 2 ** (-dt / half) if half > 0 else 0.0
    g = min(g, 0.2) * (1 - stick)
    fz, fx = wrap(yaw - prev[0]), pitch - prev[1]
    if abs(fz) >= 10 or abs(fx) >= 10:
        fz = fx = 0.0
    k = s["track"] * (1 - s["stick_free"] * stick)
    nx = max(-89.0, min(89.0, ax + g * ox + k * fx))
    nz = (az + g * oz + k * fz) % 360.0
    return nx, nz


def run(fps, age, target_at, seconds, stick_rate=(0.0, 0.0), stick=0.0, body_off=0.0, fov=50.2, back=45.0,
        side=38.0, z0=30.0, x0=5.0, s=SET):
    """One aim. The player stands at the origin, eye 118 up. The camera is `back` behind and `side` right of
    the eye along the view; the script reads the camera built `age` frames ago (2 by the reading of
    JohnnyGuitar's hook; 1 and 3 are checked too). `body_off` is M3's angle from the body (the heading the
    script reads) to the view. Returns per frame (t, off, view z, view x)."""
    dt = 1.0 / fps
    az, ax = (z0 - body_off) % 360, x0             # the player's angles as the script reads them
    eye = (0.0, 0.0, 118.0)

    def camera():
        vz = az + body_off
        f = direction(vz, ax)
        r = (math.cos(vz * D), -math.sin(vz * D), 0.0)
        return Camera(tuple(eye[i] - back * f[i] + side * r[i] for i in range(3)), vz, ax, fov)

    cams = [camera()] * age
    out, prev, prev2, hold = [], None, None, 0.0
    for n in range(int(seconds * fps)):
        t = n * dt
        az = (az + stick_rate[0] * dt) % 360        # the engine's look code: the stick turns the heading
        ax += stick_rate[1] * dt
        p = target_at(t)
        cam = cams[0]                                # the camera the script can read
        view = view_axis(cam, az, ax)
        if view is not None:
            yaw, pitch = angles_to(cam.pos, p)
            if prev is None or prev2 is None:
                prev = prev2 = (yaw, pitch)
            hold += dt
            ax, az = step(ax, az, view, yaw, pitch, prev, prev2, hold, dt, stick, s)
            prev2, prev = prev, (yaw, pitch)
        now = camera()                               # this frame's camera, built after the script's write
        cams = cams[1:] + [now]
        yaw, pitch = angles_to(now.pos, p)
        out.append((t, offset((now.z, now.x), yaw, pitch)[2], now.z, now.x))
    return out


def off_at(rows, sec):
    return min(rows, key=lambda r: abs(r[0] - sec))[1]


def still(t):
    return tuple(900 * c for c in direction(38.0, 2.0))[:2] + (118.0 - 900 * math.sin(2.0 * D),)


def runner(t):
    return (-200.0 + 300.0 * t, 800.0, 110.0)


def place(deg, dist, up=0.0):
    d = direction(deg, -up)
    return tuple(dist * c for c in d[:2]) + (118.0 + dist * d[2],)


checks = 0


def check(cond, text):
    global checks
    checks += 1
    if not cond:
        raise SystemExit("FAIL: " + text)


def main():
    # 1. The view axis solve: the body up to 8 degrees off the view on both axes, three FOVs, a rolled camera.
    for fov in (40.4, 50.2, 90.0):
        for vz in (0.0, 77.0, 181.0, 359.5):
            for vx in (-40.0, 0.0, 35.0):
                for dz in (-8.0, -1.0, 0.0, 3.0, 8.0):
                    for dx in (-5.0, 0.0, 5.0):
                        for roll in (0.0, 4.0):
                            cam = Camera((100.0, -50.0, 120.0), vz, vx, fov, roll=roll)
                            v = view_axis(cam, vz + dz, vx + dx)
                            if v is None:
                                raise SystemExit("FAIL: axis not solved")
                            err = math.hypot(wrap(v[0] - vz) * math.cos(vx * D), v[1] - vx)
                            # exact with the body at the view; the solve is one linear step, so it is off by a
                            # share of the body's angle, and the share shrinks as the pull closes
                            lim = 0.02 if dz == 0 and dx == 0 else 0.6
                            check(err < lim, f"axis off by {err:.3f} at fov {fov} view {vz},{vx} body {dz},{dx}")
    # a body far from the view puts a point off the screen: no axis, the frame is skipped
    check(view_axis(Camera((0, 0, 0), 0.0, 0.0, 50.2), 90.0, 0.0) is None, "axis solved with the body 90 away")

    # 2. Signs. A target to the right and above: the heading goes up (clockwise), X goes down (looks up).
    cam = Camera((0.0, 0.0, 118.0), 0.0, 0.0, 50.2)
    yaw, pitch = angles_to(cam.pos, (100.0, 1000.0, 218.0))
    view = view_axis(cam, 0.0, 0.0)
    if view is None:
        raise SystemExit("FAIL: axis not solved")
    nx, nz = step(0.0, 0.0, view, yaw, pitch, (yaw, pitch), (yaw, pitch), 0.0, 1 / 60, 0.0)
    check(0 < nz < 5 and -5 < nx < 0, f"signs: new z {nz:.3f}, new x {nx:.3f}")

    # 3. The snap on a standing target, the camera one to three frames old, 30 to 144 fps.
    for fps in (30, 60, 144):
        for age in (1, 2, 3):
            rows = run(fps, age, still, 1.5)
            check(rows[0][1] > 3, "the test target is not off the crosshair at the start")
            slow = 1.2 if fps >= 60 else 2.0
            check(off_at(rows, 0.25) < slow, f"snap slow at {fps} fps, age {age}: {off_at(rows, 0.25):.2f} deg")
            check(off_at(rows, 1.0) < 0.1, f"not on the aim point at {fps} fps, age {age}: {off_at(rows, 1.0):.3f}")
            # no swing past the aim point worth seeing: after its first minimum the offset stays under 0.5 degree
            low = min(range(len(rows)), key=lambda i: rows[i][1])
            check(max(r[1] for r in rows[low:]) < 0.5, f"the view swings at {fps} fps, age {age}")

    # 4. The follow: a target running across at 300 units a second, 800 units away (about 21 degrees a second).
    for fps in (30, 60):
        for age in (1, 2, 3):
            rows = run(fps, age, runner, 1.5, z0=-10.0, x0=0.0)
            late = max(r[1] for r in rows if r[0] > 0.6)
            lim = 0.1 if age == 2 else 21.5 / fps + 0.1       # one frame of the runner when the age is not 2
            check(late < lim, f"a runner gets {late:.2f} deg away at {fps} fps, age {age}")
            # the list mod's rule for comparison: no follow and no pull after 0.3 s
            off = dict(SET, track=0.0, hold_half=0.0)
            rows0 = run(fps, age, runner, 1.5, z0=-10.0, x0=0.0, s=off)
            check(max(r[1] for r in rows0 if r[0] > 1.0) > 8, "without the follow the runner should get away")

    # 5. The player strafing at 200 units a second past a standing target (the camera moves, the target does not).
    #    Modelled as the target moving the other way.
    rows = run(60, 2, lambda t: (0.0 - 200.0 * t, 600.0, 110.0), 1.5, z0=4.0, x0=0.0)
    check(max(r[1] for r in rows if r[0] > 0.6) < 0.1, "a strafe loses the target")

    # 6. The stick. A small push holds an offset on the target (the head, say); a full push leaves it.
    rows = run(60, 2, still, 2.0, stick_rate=(0.0, -6.0), stick=0.2, z0=38.0, x0=2.0)
    check(1.0 < rows[-1][1] < 6.0, f"a small push gives {rows[-1][1]:.2f} deg, not a held offset")
    check(abs(rows[-1][1] - rows[-30][1]) < 0.05, "the offset under a small push does not settle")
    rows = run(60, 2, still, 1.0, stick_rate=(120.0, 0.0), stick=1.0, z0=38.0, x0=2.0)
    first = next((r[0] for r in rows if r[1] > SET["rel_deg"]), None)
    check(first is not None and first < 0.25, f"a full push does not leave the target: {first}")

    # 7. With M3: the body 6 degrees off the view while the aim closes (the script reads the body's heading).
    rows = run(60, 2, still, 1.0, body_off=6.0)
    check(off_at(rows, 0.3) < 1.0 and rows[-1][1] < 0.1, "the snap fails with the body off")

    # 8. A near target: 150 units away the follow's own echo (the camera swings round the player) stays damped.
    rows = run(60, 3, lambda t: (-60.0 + 120.0 * t, 150.0, 110.0), 1.0, z0=-15.0, x0=0.0, back=179.0)
    check(max(r[1] for r in rows if r[0] > 0.5) < 2.0, "a near runner is lost")

    # 9. The choice. Nearest the crosshair wins; at about the same angle the nearer actor wins; outside the
    #    window nothing; a near actor has a wider window.
    cam = Camera((0.0, 0.0, 118.0), 0.0, 0.0, 90.0)
    view = view_axis(cam, 0.0, 0.0)
    if view is None:
        raise SystemExit("FAIL: axis not solved")
    check(choose(cam, view, [("a", place(2, 600), 600), ("b", place(9, 300), 300)]) == "a", "nearer the crosshair")
    check(choose(cam, view, [("a", place(3, 2000), 2000), ("b", place(4, 500), 500)]) == "b", "the nearer actor")
    check(choose(cam, view, [("a", place(13, 1500), 1500)]) is None, "outside the window")
    check(choose(cam, view, [("a", place(20, 200), 200)]) == "a", "a near actor's wider window")
    check(choose(cam, view, [("a", place(30, 100), 100)]) is None, "the window's cap of 25 degrees")
    # the list mod's rule took the nearer actor whatever the angle: here that would be "b"
    check(choose(cam, view, [("a", place(1, 900), 900), ("b", place(11, 700), 700)]) == "a", "the list mod's choice")

    if "-v" in __import__("sys").argv:
        for fps, age in ((60, 1), (60, 2), (60, 3), (30, 2), (30, 3), (144, 2)):
            rows = run(fps, age, still, 1.0)
            print("still ", fps, age, " ".join(f"{off_at(rows, s):.3f}" for s in (0, 0.05, 0.1, 0.15, 0.25, 0.5, 1.0)))
            rows = run(fps, age, runner, 1.5, z0=-10.0, x0=0.0)
            print("runner", fps, age, " ".join(f"{off_at(rows, s):.3f}" for s in (0, 0.1, 0.25, 0.4, 0.8, 1.4)))
    print(f"{checks} checks pass")


if __name__ == "__main__":
    main()
