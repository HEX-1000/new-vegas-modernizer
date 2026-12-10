# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "matplotlib"]
# ///
"""Measure movement from a recorded clip: how the camera travels over the ground, and where the character is
on screen (MODLOG "Feature 3: movement weight", the Mafia reference clips).

Every number is a measurement of the picture. Lengths come out in camera heights (the camera's height above
the ground is 1); `reference/mafia-de-movement.md` says how a camera height becomes metres.

Run with uv:
    uv run tools/move_clip.py plane <video> <out.csv> --fov DEG --pitch DEG [--region x0,y0,x1,y1]
              [--exclude x0,y0,x1,y1 ...] [--start F] [--end F] [--free]
        Per frame: the camera's move over the ground against the previous frame. Corner points on the ground
        are tracked; with the field of view and the camera's pitch (degrees below level) each point is a
        place on the ground plane, and the fit finds the sideways and forward move of the camera (tx, tz, in
        camera heights, in the camera's own ground axes: x right, z ahead) and its turn (yaw, degrees, positive
        to the right) that carry the points of the previous frame onto this one. Points off the ground (walls,
        cars, the character, his shadow) do not fit and lose their weight. `--free` also fits a change of
        pitch and of camera height per frame.
    uv run tools/move_clip.py pitch <video> --fov DEG --start F --end F [--step N] [--lo DEG] [--hi DEG]
              [--region ...] [--exclude ...]
        The pitch for which a stretch with a moving camera fits a flat ground best (see `cmd_pitch`). Use a
        stretch of forward travel: sideways travel does not fix the pitch (a turning camera and a shifted
        horizon look alike). Forward speed changes by about 7 % per degree of pitch; sideways speed does not
        depend on it.
    uv run tools/move_clip.py tmpl <video> <out.csv> --box x0,y0,x1,y1 --at F [--start F] [--end F]
              [--search N] [--blend A]
        Follows a patch (the head) from frame `--at` in both directions by matching; per frame its centre
        and the match score.
    uv run tools/move_clip.py runs <plane.csv> [--from F] [--to F] [--scale M] [--min-speed S] [--tmpl CSV
              --depth Z]
        Stretches of movement in a plane track: steady speed, rise 10 to 90 %, fall 90 to 10 %, distance
        after the fall begins (see `cmd_runs`). Also [--axis x|z] [--smooth N] [--settle N].
    uv run tools/move_clip.py profile <plane.csv> --from F --to F [--step N] [--scale M] [--smooth N]
        The smoothed velocity every N frames, for reading a change of direction.
    uv run tools/move_clip.py plot <plane.csv> <out.png> [--from F] [--to F] [--scale M]
    uv run tools/move_clip.py strip <video> <out.png> --from F --to F [--step N] [--crop x0,y0,x1,y1] [--zoom Z]
              [--cols N]
        Crops of every N-th frame in a row, labelled with the clip time, for reading poses by eye.

Frame numbers are 0-based frames of the given file (60 fps clips: frame = seconds * 60).
"""
import argparse
import csv
import math
import sys

import cv2
import numpy as np

LK = dict(winSize=(31, 31), maxLevel=5,
          criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
FPS = 60.0


def parse_rect(text):
    x0, y0, x1, y1 = (int(v) for v in text.split(","))
    return x0, y0, x1, y1


def frames(path, start=0, end=None, step=1):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        sys.exit(f"cannot open {path}")
    i = 0
    while True:
        ok, img = cap.read()
        if not ok or (end is not None and i > end):
            break
        if i >= start and (i - start) % step == 0:
            yield i, img
        i += 1
    cap.release()


def make_mask(shape, region, excludes):
    mask = np.zeros(shape[:2], np.uint8)
    if region:
        x0, y0, x1, y1 = region
        mask[y0:y1, x0:x1] = 255
    else:
        mask[:] = 255
    for x0, y0, x1, y1 in excludes:
        mask[y0:y1, x0:x1] = 0
    return mask


def lk_pairs(g0, g1, mask, max_points=1500):
    p0 = cv2.goodFeaturesToTrack(g0, max_points, 0.01, 8, mask=mask)
    if p0 is None or len(p0) < 8:
        return np.empty((0, 2)), np.empty((0, 2))
    p1, st1, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, **LK)
    back, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, p1, None, **LK)
    good = (st1.ravel() == 1) & (st2.ravel() == 1) & (np.abs(p0 - back).reshape(-1, 2).max(1) < 1.0)
    return p0.reshape(-1, 2)[good].astype(np.float64), p1.reshape(-1, 2)[good].astype(np.float64)


class Plane:
    """Pixel <-> ground for a camera with focal length f (px), centre c, pitched `pitch` radians below level,
    no roll, at height 1 above a flat ground. Ground axes: gx to the camera's right, gz ahead (horizontal)."""

    def __init__(self, f, c, pitch):
        self.f, self.c = f, c
        self.s, self.co = math.sin(pitch), math.cos(pitch)

    def to_ground(self, px):
        x = (px[:, 0] - self.c[0]) / self.f
        y = (px[:, 1] - self.c[1]) / self.f
        nr = self.co * y + self.s            # > 0 below the horizon
        nr_safe = np.where(nr > 1e-6, nr, np.nan)
        return np.stack([x / nr_safe, (self.co - self.s * y) / nr_safe], 1), nr

    def to_pixel(self, g, dpitch=0.0, dh=0.0):
        s, co = self.s, self.co
        if dpitch:
            a = math.asin(self.s) + dpitch
            s, co = math.sin(a), math.cos(a)
        hgt = 1.0 + dh
        X = g[:, 0]
        Y = -s * g[:, 1] + co * hgt
        Z = co * g[:, 1] + s * hgt
        return np.stack([self.c[0] + self.f * X / Z, self.c[1] + self.f * Y / Z], 1)


def fit_move(pl, p0, p1, free=False, max_dist=15.0, min_nr=0.03):
    """Camera move between two frames from ground points p0 -> p1 (pixels).
    Returns (params, n_used, n_inliers, rms_px). params = tx, tz, yaw [, dpitch, dh]."""
    g0, nr0 = pl.to_ground(p0)
    g1, nr1 = pl.to_ground(p1)
    ok = (nr0 > min_nr) & (nr1 > min_nr) & (np.hypot(g0[:, 0], g0[:, 1]) < max_dist)
    g0, g1, q1 = g0[ok], g1[ok], p1[ok]
    n = len(g0)
    npar = 5 if free else 3
    if n < 12:
        return np.zeros(npar), n, 0, float("nan")
    p = np.zeros(npar)
    p[:2] = np.median(g0 - g1, axis=0)

    def model(p):
        c, s = math.cos(-p[2]), math.sin(-p[2])
        d = g0 - p[:2]
        gb = np.stack([c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1]], 1)
        return pl.to_pixel(gb, p[3], p[4]) if free else pl.to_pixel(gb)

    eps = np.array([1e-4, 1e-4, 1e-5, 1e-5, 1e-4])[:npar]
    w = np.ones(n)
    for _ in range(8):
        r = (model(p) - q1)
        err = np.hypot(r[:, 0], r[:, 1])
        scale = max(0.5, 1.4826 * np.median(err[w > 0.01]) if (w > 0.01).any() else 0.5)
        u = err / (4.0 * scale)
        w = np.where(u < 1, (1 - u ** 2) ** 2, 0.0)
        if w.sum() < 6:
            break
        J = np.empty((n, 2, npar))
        base = model(p)
        for k in range(npar):
            dp = p.copy()
            dp[k] += eps[k]
            J[:, :, k] = (model(dp) - base) / eps[k]
        A = (J * w[:, None, None]).reshape(-1, npar)
        b = (-(base - q1) * w[:, None]).reshape(-1)
        step, *_ = np.linalg.lstsq(A, b, rcond=None)
        p = p + step
        if np.abs(step / eps).max() < 0.05:
            break
    r = model(p) - q1
    err = np.hypot(r[:, 0], r[:, 1])
    inl = err < max(1.5, 3 * 1.4826 * np.median(err))
    rms = float(np.sqrt((err[inl] ** 2).mean())) if inl.any() else float("nan")
    return p, n, int(inl.sum()), rms


def focal(fov_deg, width):
    return (width / 2) / math.tan(math.radians(fov_deg) / 2)


def cmd_plane(a):
    region = parse_rect(a.region) if a.region else None
    excludes = [parse_rect(r) for r in a.exclude or []]
    rows, prev, mask, pl = [], None, None, None
    for i, img in frames(a.video, a.start, a.end):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        if prev is None:
            h, w = gray.shape
            mask = make_mask(gray.shape, region, excludes)
            pl = Plane(focal(a.fov, w), (w / 2, h / 2), math.radians(a.pitch))
            prev = gray
            continue
        p0, p1 = lk_pairs(prev, gray, mask)
        p, n, inl, rms = fit_move(pl, p0, p1, free=a.free)
        row = dict(frame=i, points=n, inliers=inl, rms=round(rms, 3), tx=round(p[0], 6), tz=round(p[1], 6),
                   yaw=round(math.degrees(p[2]), 5))
        if a.free:
            row.update(dpitch=round(math.degrees(p[3]), 5), dh=round(p[4], 6))
        rows.append(row)
        prev = gray
        if i % 300 == 0:
            print(f"frame {i}", file=sys.stderr)
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"{a.out}: {len(rows)} frames, median inliers {int(np.median([r['inliers'] for r in rows]))}, "
          f"median rms {np.nanmedian([r['rms'] for r in rows]):.2f} px")


def cmd_pitch(a):
    """For each trial pitch: fit the camera's move in every sampled frame pair and take the median residual.
    A wrong pitch puts the horizon in the wrong place, so near and far ground cannot both fit; the residual
    has its minimum at the true pitch. Needs a stretch in which the camera travels."""
    region = parse_rect(a.region) if a.region else None
    excludes = [parse_rect(r) for r in a.exclude or []]
    pairs, prev, mask, size = [], None, None, None
    for i, img in frames(a.video, a.start, a.end):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        if prev is not None and (i - a.start) % a.step == 0:
            pairs.append(lk_pairs(prev, gray, mask))
        if mask is None:
            mask = make_mask(gray.shape, region, excludes)
            size = gray.shape
        prev = gray
    h, w = size
    f = focal(a.fov, w)
    best = None
    for th in np.arange(a.lo, a.hi + 1e-9, a.inc):
        pl = Plane(f, (w / 2, h / 2), math.radians(th))
        res = [fit_move(pl, p0, p1) for p0, p1 in pairs]
        rms = np.array([r[3] for r in res])
        inl = np.array([r[2] / max(1, r[1]) for r in res])
        tz = np.array([r[0][1] for r in res])
        tx = np.array([r[0][0] for r in res])
        m = float(np.nanmedian(rms))
        print(f"pitch {th:6.2f}  median rms {m:.3f} px  inlier share {np.median(inl):.2f}  "
              f"median move tx {np.median(tx):+.4f} tz {np.median(tz):+.4f}  pairs {len(pairs)}")
        score = m / max(0.05, float(np.median(inl)))
        if best is None or score < best[0]:
            best = (score, th)
    print(f"best pitch {best[1]:.2f} (lowest rms / inlier share)")


def cmd_tmpl(a):
    x0, y0, x1, y1 = parse_rect(a.box)
    imgs = {i: cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) for i, img in frames(a.video, a.start, a.end)}
    idx = sorted(imgs)
    if a.at not in imgs:
        sys.exit("--at is outside the stretch")
    rows = {}

    def walk(order):
        tm = imgs[a.at][y0:y1, x0:x1].astype(np.float32)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hw, hh = (x1 - x0) // 2, (y1 - y0) // 2
        for i in order:
            g = imgs[i]
            sx0 = int(max(0, cx - hw - a.search))
            sy0 = int(max(0, cy - hh - a.search))
            sx1 = int(min(g.shape[1], cx + hw + a.search))
            sy1 = int(min(g.shape[0], cy + hh + a.search))
            win = g[sy0:sy1, sx0:sx1].astype(np.float32)
            if win.shape[0] <= tm.shape[0] or win.shape[1] <= tm.shape[1]:
                rows[i] = dict(frame=i, x=round(cx, 2), y=round(cy, 2), score=0.0)
                continue
            res = cv2.matchTemplate(win, tm, cv2.TM_CCOEFF_NORMED)
            _, score, _, loc = cv2.minMaxLoc(res)
            px, py = loc
            # sub-pixel peak by a parabola through the neighbours
            fx = fy = 0.0
            if 0 < px < res.shape[1] - 1:
                l, c, r = res[py, px - 1], res[py, px], res[py, px + 1]
                d = l - 2 * c + r
                fx = 0.5 * (l - r) / d if d != 0 else 0.0
            if 0 < py < res.shape[0] - 1:
                u, c, dn = res[py - 1, px], res[py, px], res[py + 1, px]
                d = u - 2 * c + dn
                fy = 0.5 * (u - dn) / d if d != 0 else 0.0
            cx = sx0 + px + fx + tm.shape[1] / 2
            cy = sy0 + py + fy + tm.shape[0] / 2
            rows[i] = dict(frame=i, x=round(cx, 2), y=round(cy, 2), score=round(float(score), 4))
            if a.blend > 0 and score > 0.6:
                ix, iy = int(round(cx - tm.shape[1] / 2)), int(round(cy - tm.shape[0] / 2))
                if 0 <= ix and 0 <= iy and ix + tm.shape[1] <= g.shape[1] and iy + tm.shape[0] <= g.shape[0]:
                    new = g[iy:iy + tm.shape[0], ix:ix + tm.shape[1]].astype(np.float32)
                    tm = (1 - a.blend) * tm + a.blend * new

    walk([i for i in idx if i >= a.at])
    walk([i for i in reversed(idx) if i < a.at])
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["frame", "x", "y", "score"])
        wr.writeheader()
        wr.writerows(rows[i] for i in idx)
    sc = np.array([rows[i]["score"] for i in idx])
    print(f"{a.out}: {len(idx)} frames, score median {np.median(sc):.2f}, lowest {sc.min():.2f}")


def cmd_strip(a):
    """Crops of every --step-th frame side by side, each labelled with its time, for reading poses by eye."""
    x0, y0, x1, y1 = parse_rect(a.crop) if a.crop else (0, 0, 1600, 900)
    tiles = []
    for i, img in frames(a.video, a.lo, a.hi, a.step):
        t = cv2.resize(img[y0:y1, x0:x1], None, fx=a.zoom, fy=a.zoom, interpolation=cv2.INTER_AREA)
        cv2.rectangle(t, (0, 0), (62, 15), (255, 255, 255), -1)
        cv2.putText(t, f"{i / FPS:.2f}", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
        tiles.append(t)
    rows = [np.hstack(tiles[k:k + a.cols]) for k in range(0, len(tiles), a.cols)]
    w = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows]
    cv2.imwrite(a.out, np.vstack(rows))
    print(a.out, len(tiles), "frames")


def load(path, lo=None, hi=None):
    with open(path, newline="") as f:
        rows = [{k: float(v) if v not in ("", "nan") else float("nan") for k, v in r.items()}
                for r in csv.DictReader(f)]
    rows = [r for r in rows if (lo is None or r["frame"] >= lo) and (hi is None or r["frame"] <= hi)]
    cols = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    cols["frame"] = cols["frame"].astype(int)
    return cols


def smooth(v, n):
    if n <= 1:
        return v
    k = np.ones(n) / n
    pad = n // 2
    return np.convolve(np.pad(v, pad, mode="edge"), k, mode="valid")[:len(v)]


def cmd_runs(a):
    """Speed of the camera over the ground per frame (camera heights per second, times --scale for m/s),
    smoothed over --smooth frames; a run is a stretch above --min-speed. Steady speed: the median of the
    run's middle (from 0.5 s after its start to 0.3 s before its end). Rise: first time at 10 % to first time
    at 90 % of the steady speed; fall: last time at 90 % to last time at 10 %; stop distance: travelled after
    the last time at 90 %. A step in speed reads as a rise of 0.8 times the smoothing window. With --tmpl the
    head's sideways shift on screen is added (side views): --depth is the character's distance from the camera
    in camera heights."""
    t = load(a.track, a.lo, a.hi)
    fr = t["frame"]
    vx, vz = t["tx"] * FPS * a.scale, t["tz"] * FPS * a.scale
    if a.tmpl:
        tm = load(a.tmpl)
        m = {int(f): x for f, x in zip(tm["frame"], tm["x"])}
        hx = np.array([m.get(int(f), np.nan) for f in fr])
        # head's sideways place against the camera axis, in camera heights, at the given depth
        off = (hx - a.cx) / a.focal * a.depth * a.scale
        dv = np.gradient(off) * FPS
        dv = np.where(np.isfinite(dv), dv, 0.0)
        vx = vx + dv
    vx, vz = smooth(vx, a.smooth), smooth(vz, a.smooth)
    sp = np.hypot(vx, vz) if a.axis == "both" else np.abs(vx if a.axis == "x" else vz)
    moving = sp > a.min_speed
    runs, i = [], 0
    while i < len(sp):
        if moving[i]:
            j = i
            while j + 1 < len(sp) and moving[j + 1]:
                j += 1
            if j - i >= a.min_len:
                runs.append((i, j))
            i = j + 1
        else:
            i += 1
    unit = "m/s" if a.scale != 1.0 else "h/s"
    print(f"{a.track}: {len(fr)} frames; speed in {unit}; smoothing {a.smooth} frames")
    for i, j in runs:
        mid = sp[min(j, i + a.settle):max(i + a.settle + 1, j - 18)]
        steady = float(np.mean(mid))
        seg = slice(max(0, i - 20), min(len(sp), j + 40))
        s, f = sp[seg], fr[seg]

        def first(level):
            k = np.argmax(s >= level * steady)
            if k == 0:
                return float(f[0])
            return f[k - 1] + (level * steady - s[k - 1]) / (s[k] - s[k - 1])

        def last(level):
            idx = np.nonzero(s >= level * steady)[0]
            k = idx[-1]
            if k + 1 >= len(s):
                return float(f[-1])
            return f[k] + (s[k] - level * steady) / (s[k] - s[k + 1])

        r10, r50, r90, f90, f50, f10 = first(0.1), first(0.5), first(0.9), last(0.9), last(0.5), last(0.1)
        k90 = int(math.floor(f90)) - f[0]
        stop = float(np.sum(s[k90:]) / FPS)
        ang = math.degrees(math.atan2(np.median(vx[i:j + 1]), np.median(vz[i:j + 1])))
        dist = float(np.sum(sp[i:j + 1]) / FPS)
        print(f"  f {fr[i]:5d}-{fr[j]:5d} ({fr[i] / FPS:6.2f}-{fr[j] / FPS:6.2f} s) steady {steady:6.3f} {unit} dir {ang:+6.1f} | "
              f"rise 10-90 {(r90 - r10) / FPS:5.3f} s, 10-50 {(r50 - r10) / FPS:5.3f} s, 10 % at {r10 / FPS:6.3f} s | "
              f"fall 90-10 {(f10 - f90) / FPS:5.3f} s, 90-50 {(f50 - f90) / FPS:5.3f} s, 90 % at {f90 / FPS:6.3f} s, "
              f"after 90 %: {stop:5.3f} | run {dist:6.2f}")


def cmd_profile(a):
    """Smoothed velocity every --step frames: sideways (x), ahead (z), speed, direction of travel in the
    camera's ground axes (0 ahead, +90 right), and the camera's yaw rate. For reading a change of direction."""
    t = load(a.track)
    fr = t["frame"]
    vx = smooth(t["tx"] * FPS * a.scale, a.smooth)
    vz = smooth(t["tz"] * FPS * a.scale, a.smooth)
    yr = smooth(t["yaw"] * FPS, a.smooth)
    print("    s     vx     vz  speed    dir  yaw/s")
    for i in range(len(fr)):
        if a.lo <= fr[i] <= a.hi and (fr[i] - a.lo) % a.step == 0:
            sp = math.hypot(vx[i], vz[i])
            d = math.degrees(math.atan2(vx[i], vz[i])) if sp > 0.05 * a.scale else float("nan")
            print(f"{fr[i] / FPS:6.2f} {vx[i]:+6.2f} {vz[i]:+6.2f} {sp:6.2f} {d:+6.0f} {yr[i]:+6.1f}")


def cmd_plot(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = load(a.track, a.lo, a.hi)
    fr = t["frame"] / FPS
    vx, vz = t["tx"] * FPS * a.scale, t["tz"] * FPS * a.scale
    fig, ax = plt.subplots(4, 1, figsize=(18, 12), sharex=True)
    ax[0].plot(fr, np.hypot(vx, vz), lw=0.6, color="0.6", label="per frame")
    ax[0].plot(fr, smooth(np.hypot(vx, vz), a.smooth), lw=1.2, label=f"mean of {a.smooth}")
    ax[0].set_ylabel("speed")
    ax[0].legend()
    ax[1].plot(fr, smooth(vx, a.smooth), lw=1, label="right (x)")
    ax[1].plot(fr, smooth(vz, a.smooth), lw=1, label="ahead (z)")
    ax[1].set_ylabel("velocity")
    ax[1].legend()
    ax[2].plot(fr, t["yaw"] * FPS, lw=0.8)
    ax[2].set_ylabel("yaw deg/s")
    ax[3].plot(fr, t["inliers"], lw=0.8, label="inliers")
    ax[3].plot(fr, t["rms"] * 100, lw=0.8, label="rms px x100")
    ax[3].legend()
    ax[3].set_xlabel("s")
    for x in ax:
        x.grid(alpha=0.3)
        x.minorticks_on()
        x.grid(which="minor", alpha=0.12)
    fig.tight_layout()
    fig.savefig(a.out, dpi=70)
    print(a.out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(s):
        s.add_argument("--fov", type=float, required=True, help="horizontal field of view, degrees")
        s.add_argument("--region")
        s.add_argument("--exclude", action="append")
        s.add_argument("--start", type=int, default=0)
        s.add_argument("--end", type=int)

    s = sub.add_parser("plane")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--pitch", type=float, required=True)
    s.add_argument("--free", action="store_true")
    common(s)
    s = sub.add_parser("pitch")
    s.add_argument("video")
    s.add_argument("--step", type=int, default=5)
    s.add_argument("--lo", type=float, default=0.0)
    s.add_argument("--hi", type=float, default=50.0)
    s.add_argument("--inc", type=float, default=2.0)
    common(s)
    s = sub.add_parser("tmpl")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--box", required=True)
    s.add_argument("--at", type=int, required=True)
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--end", type=int)
    s.add_argument("--search", type=int, default=40)
    s.add_argument("--blend", type=float, default=0.05)
    for name in ("runs", "plot"):
        s = sub.add_parser(name)
        s.add_argument("track")
        if name == "plot":
            s.add_argument("out")
        s.add_argument("--from", dest="lo", type=int)
        s.add_argument("--to", dest="hi", type=int)
        s.add_argument("--scale", type=float, default=1.0, help="metres per camera height")
        s.add_argument("--smooth", type=int, default=9)
        if name == "runs":
            s.add_argument("--min-speed", type=float, default=0.15)
            s.add_argument("--min-len", type=int, default=20)
            s.add_argument("--axis", choices=["both", "x", "z"], default="both",
                           help="speed from both ground axes, or only sideways (x) or ahead (z)")
            s.add_argument("--settle", type=int, default=30, help="frames after a run's start left out of its steady speed")
            s.add_argument("--tmpl")
            s.add_argument("--depth", type=float, default=1.0)
            s.add_argument("--focal", type=float, default=942.0)
            s.add_argument("--cx", type=float, default=800.0)
    s = sub.add_parser("strip")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--from", dest="lo", type=int, required=True)
    s.add_argument("--to", dest="hi", type=int, required=True)
    s.add_argument("--step", type=int, default=6)
    s.add_argument("--crop")
    s.add_argument("--zoom", type=float, default=0.5)
    s.add_argument("--cols", type=int, default=12)
    s = sub.add_parser("profile")
    s.add_argument("track")
    s.add_argument("--from", dest="lo", type=int, required=True)
    s.add_argument("--to", dest="hi", type=int, required=True)
    s.add_argument("--step", type=int, default=6)
    s.add_argument("--scale", type=float, default=1.0)
    s.add_argument("--smooth", type=int, default=9)
    a = p.parse_args()
    dict(profile=cmd_profile, strip=cmd_strip, plane=cmd_plane, pitch=cmd_pitch, tmpl=cmd_tmpl, runs=cmd_runs, plot=cmd_plot)[a.cmd](a)


if __name__ == "__main__":
    main()
