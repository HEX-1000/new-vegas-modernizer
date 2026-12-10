# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "matplotlib"]
# ///
"""Measure camera behaviour from a recorded clip (MODLOG "How we know it works").

The same commands are used on the reference clips (reference/mafia-de/M*.mp4) and on the FNV clips, so
numbers from both games come from one method. Every number is a measurement of the picture, not of a
value inside the game.

Run with uv (it installs the three packages into a throwaway environment):
    uv run tools/measure_clip.py track <video> <out.csv> [--exclude x0,y0,x1,y1 ...] [--region x0,y0,x1,y1]
              [--start F] [--end F]
        Per frame: motion of the background against the previous frame as a similarity transform
        (scale, rotation, shift of the image centre), from tracked corner points with outliers
        rejected (RANSAC). Moving cars, people and the player's own body are outliers as long as the
        static scene holds most points. `--exclude` removes HUD boxes from the point search.
        Use a track to find where the camera moves. Do not take sizes or curve shapes from it: summed
        over a fast transition it was 4 to 12 % off in M02, and a vehicle that fills the view takes
        over the fit. `curve` and `pair` give sizes and shapes.
    uv run tools/measure_clip.py plot <track.csv> <out.png> [--start F] [--end F]
        Curves of the tracked motion, per frame and summed.
    uv run tools/measure_clip.py transitions <track.csv> [--curves]
        Aim-in / aim-out timing: every stretch where the background changes size (see
        `find_transitions`).
    uv run tools/measure_clip.py pair <videoA> <frameA> <videoB> <frameB> [--region x0,y0,x1,y1]
        Size and place of the background in frame B against frame A (see `cmd_pair`).
    uv run tools/measure_clip.py curve <video> --ref F --start F --end F [--region x0,y0,x1,y1]
        Size of the background in every frame of a stretch against one settled frame (see `cmd_curve`).
    uv run tools/measure_clip.py grid <video> <frame> <out.png> [--crop x0,y0,x1,y1] [--zoom N]
              [--box x0,y0,x1,y1 ...] [--step N]
        One frame (or a crop of it) with a labelled pixel grid, for reading landmarks by eye, and
        optional boxes drawn on it to confirm a reading.
    uv run tools/measure_clip.py fov <video> --start F --end F [--step N] [--band y0,y1] [--fix-fov DEG]
        Field of view from a stretch where the camera only turns: finds the focal length for which
        the tracked points move like points on a rotating sphere (see `cmd_fov`).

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


def parse_rect(text):
    x0, y0, x1, y1 = (int(v) for v in text.split(","))
    return x0, y0, x1, y1


def frames(path, start=0, end=None):
    """Yield (index, BGR frame), decoding from the first frame (seeking in H.264 is not exact)."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        sys.exit(f"cannot open {path}")
    i = 0
    while True:
        ok, img = cap.read()
        if not ok or (end is not None and i > end):
            break
        if i >= start:
            yield i, img
        i += 1
    cap.release()


def point_mask(shape, excludes, band=None):
    mask = np.full(shape[:2], 255, np.uint8)
    for x0, y0, x1, y1 in excludes:
        mask[y0:y1, x0:x1] = 0
    if band:
        mask[:band[0]] = 0
        mask[band[1]:] = 0
    return mask


def lk_pairs(g0, g1, mask, max_points=1500):
    """Corner points of g0 and where they are in g1, kept only if tracking back lands within 1 px."""
    p0 = cv2.goodFeaturesToTrack(g0, max_points, 0.01, 8, mask=mask)
    if p0 is None or len(p0) < 8:
        return np.empty((0, 2)), np.empty((0, 2))
    p1, st1, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, **LK)
    back, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, p1, None, **LK)
    good = (st1.ravel() == 1) & (st2.ravel() == 1) & (np.abs(p0 - back).reshape(-1, 2).max(1) < 1.0)
    return p0.reshape(-1, 2)[good], p1.reshape(-1, 2)[good]


def cmd_track(a):
    excludes = [parse_rect(r) for r in a.exclude or []]
    rows, prev, mask = [], None, None
    for i, img in frames(a.video, a.start, a.end):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        if prev is None:
            mask = point_mask(gray.shape, excludes)
            if a.region:
                x0, y0, x1, y1 = parse_rect(a.region)
                keep = np.zeros_like(mask)
                keep[y0:y1, x0:x1] = 255
                mask = cv2.bitwise_and(mask, keep)
            h, w = gray.shape
            prev = gray
            continue
        diff = float(cv2.absdiff(gray, prev).mean())
        p0, p1 = lk_pairs(prev, gray, mask)
        row = dict(frame=i, diff=round(diff, 4), points=len(p0), inliers=0, scale=1.0, rot_deg=0.0,
                   cdx=0.0, cdy=0.0)
        if len(p0) >= 8:
            m, inl = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=1.0,
                                                 maxIters=4000, confidence=0.999, refineIters=20)
            if m is not None:
                c = np.array([w / 2, h / 2, 1.0])
                moved = m @ c
                row.update(inliers=int(inl.sum()), scale=round(float(math.hypot(m[0, 0], m[1, 0])), 6),
                           rot_deg=round(math.degrees(math.atan2(m[1, 0], m[0, 0])), 5),
                           cdx=round(float(moved[0] - c[0]), 3), cdy=round(float(moved[1] - c[1]), 3))
        rows.append(row)
        prev = gray
        if i % 300 == 0:
            print(f"frame {i}", file=sys.stderr)
    with open(a.out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print(f"{a.out}: {len(rows)} frames, median inliers {int(np.median([r['inliers'] for r in rows]))}")


def load_track(path, start=None, end=None):
    with open(path, newline="") as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    rows = [r for r in rows if (start is None or r["frame"] >= start) and (end is None or r["frame"] <= end)]
    cols = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    cols["frame"] = cols["frame"].astype(int)
    return cols


def cmd_plot(a):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = load_track(a.track, a.start, a.end)
    fr = t["frame"]
    fig, ax = plt.subplots(5, 1, figsize=(16, 13), sharex=True)
    ax[0].plot(fr, np.cumsum(np.log(t["scale"])), lw=1)
    ax[0].set_ylabel("sum log scale")
    ax[1].plot(fr, np.cumsum(t["cdx"]), lw=1, label="x")
    ax[1].plot(fr, np.cumsum(t["cdy"]), lw=1, label="y")
    ax[1].set_ylabel("sum centre shift px")
    ax[1].legend()
    ax[2].plot(fr, t["cdx"], lw=0.8, label="x")
    ax[2].plot(fr, t["cdy"], lw=0.8, label="y")
    ax[2].set_ylabel("centre shift px/frame")
    ax[2].legend()
    ax[3].plot(fr, (t["scale"] - 1) * 100, lw=0.8)
    ax[3].set_ylabel("scale % /frame")
    ax[4].plot(fr, t["inliers"], lw=0.8, label="inliers")
    ax[4].plot(fr, t["diff"] * 20, lw=0.8, label="frame diff x20")
    ax[4].set_ylabel("points")
    ax[4].legend()
    ax[4].set_xlabel("frame")
    for x in ax:
        x.grid(alpha=0.3)
        x.minorticks_on()
    fig.tight_layout()
    fig.savefig(a.out, dpi=80)
    print(a.out)


def cmd_grid(a):
    img = None
    for i, f in frames(a.video, a.frame, a.frame):
        img = f
    if img is None:
        sys.exit("frame not found")
    for b in a.box or []:
        x0, y0, x1, y1 = parse_rect(b)
        cv2.rectangle(img, (x0, y0), (x1, y1), (0, 255, 0), 1)
    x0, y0, x1, y1 = parse_rect(a.crop) if a.crop else (0, 0, img.shape[1], img.shape[0])
    z = a.zoom
    out = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST if z > 1 else cv2.INTER_AREA)
    step = a.step
    for x in range((x0 // step + 1) * step, x1, step):
        major = x % (step * 5) == 0
        cv2.line(out, ((x - x0) * z, 0), ((x - x0) * z, out.shape[0]), (0, 255, 255) if major else (90, 200, 200), 1)
        if major:
            cv2.putText(out, str(x), ((x - x0) * z + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for y in range((y0 // step + 1) * step, y1, step):
        major = y % (step * 5) == 0
        cv2.line(out, (0, (y - y0) * z), (out.shape[1], (y - y0) * z), (0, 255, 255) if major else (90, 200, 200), 1)
        if major:
            cv2.putText(out, str(y), (2, (y - y0) * z - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    cv2.imwrite(a.out, out)
    print(a.out, out.shape[1], out.shape[0])


def find_transitions(t, thr=0.0002, gap=2, min_len=4, dup_diff=0.1):
    """Stretches where the background changes size from frame to frame (the camera zooms or moves in).

    A frame is "moving" when |log scale| against the previous frame is above `thr` (0.02 %; a camera at
    rest measures 0.002 % in M02). Moving frames closer than `gap` frames form one transition. Row k of a
    track is the change from frame k-1 to k, so a transition "first..last" means: the picture is at rest
    in frame first-1 and again from frame last on. Repeated frames inside it (capture or game missed a
    refresh; the motion after one continues without a double step) are counted apart: `frames` is the
    span on the recording, `motion_frames` leaves the repeats out.
    """
    ls = np.log(t["scale"])
    idx = np.flatnonzero(np.abs(ls) > thr)
    runs, out = [], []
    for i in idx:
        if runs and i - runs[-1][1] <= gap:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for i0, i1 in runs:
        if i1 - i0 + 1 < min_len:
            continue
        seg = ls[i0:i1 + 1]
        total = float(seg.sum())
        cum = np.cumsum(seg) / total
        dups = int((t["diff"][i0:i1 + 1] < dup_diff).sum())
        at = lambda q: int(t["frame"][i0 + int(np.argmax(cum >= q))])
        out.append(dict(first=int(t["frame"][i0]), last=int(t["frame"][i1]), frames=i1 - i0 + 1,
                        motion_frames=i1 - i0 + 1 - dups, repeats=dups,
                        kind="in" if total > 0 else "out", scale=round(math.exp(total), 4),
                        f10=at(0.1), f50=at(0.5), f90=at(0.9),
                        peak_pct=round(float(np.abs(seg).max()) * 100, 2),
                        shift_x=round(float(t["cdx"][i0:i1 + 1].sum()), 1),
                        shift_y=round(float(t["cdy"][i0:i1 + 1].sum()), 1),
                        min_inliers=int(t["inliers"][i0:i1 + 1].min())))
    return out


def cmd_transitions(a):
    t = load_track(a.track, a.start, a.end)
    rows = find_transitions(t, thr=a.thr)
    if not rows:
        print("no transition found")
        return
    keys = list(rows[0])
    print("\t".join(keys))
    for r in rows:
        print("\t".join(str(r[k]) for k in keys))
    if a.curves:
        ls = np.log(t["scale"])
        for r in rows:
            i0 = int(np.flatnonzero(t["frame"] == r["first"])[0])
            seg = ls[i0:i0 + r["frames"]]
            print(r["kind"], r["first"], " ".join(f"{v * 100:+.2f}" for v in seg))


def frame_of(video, n):
    for _, img in frames(video, n, n):
        return img
    sys.exit(f"{video}: no frame {n}")


def cmd_pair(a):
    """Size and place of the background in frame B against frame A, by matching SIFT points directly (no
    summing over the frames between, so no drift). `--region` limits the points taken from A, e.g. to the
    far end of a street: far points change size with the field of view only, near points also with the
    camera moving forward."""
    ga = cv2.cvtColor(frame_of(a.video_a, a.frame_a), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(frame_of(a.video_b, a.frame_b), cv2.COLOR_BGR2GRAY)
    excludes = [parse_rect(r) for r in a.exclude or []]
    mask_a = point_mask(ga.shape, excludes)
    if a.region:
        x0, y0, x1, y1 = parse_rect(a.region)
        keep = np.zeros_like(mask_a)
        keep[y0:y1, x0:x1] = 255
        mask_a = cv2.bitwise_and(mask_a, keep)
    sift = cv2.SIFT_create(nfeatures=6000, contrastThreshold=0.02)
    ka, da = sift.detectAndCompute(ga, mask_a)
    kb, db = sift.detectAndCompute(gb, point_mask(gb.shape, excludes))
    if da is None or db is None:
        sys.exit("no points")
    good = [m for m, n in cv2.BFMatcher().knnMatch(da, db, k=2) if m.distance < 0.75 * n.distance]
    pa = np.float32([ka[m.queryIdx].pt for m in good])
    pb = np.float32([kb[m.trainIdx].pt for m in good])
    if len(good) < 8:
        sys.exit(f"only {len(good)} matches")
    m, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0,
                                         maxIters=5000, confidence=0.999, refineIters=20)
    inl = inl.ravel().astype(bool)
    h, w = ga.shape
    c = m @ np.array([w / 2, h / 2, 1.0])
    print(f"matches {len(good)} inliers {int(inl.sum())} scale {math.hypot(m[0, 0], m[1, 0]):.4f} "
          f"rot_deg {math.degrees(math.atan2(m[1, 0], m[0, 0])):.3f} "
          f"centre_of_A_lands_at {c[0]:.1f},{c[1]:.1f} "
          f"points_A_x {pa[inl][:, 0].min():.0f}-{pa[inl][:, 0].max():.0f} y {pa[inl][:, 1].min():.0f}-{pa[inl][:, 1].max():.0f}")
    if a.out:
        vis = cv2.drawMatches(cv2.cvtColor(ga, cv2.COLOR_GRAY2BGR), ka, cv2.cvtColor(gb, cv2.COLOR_GRAY2BGR), kb,
                              [g for g, k in zip(good, inl) if k][::4], None,
                              flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
        cv2.imwrite(a.out, cv2.resize(vis, None, fx=0.5, fy=0.5))


def cmd_curve(a):
    """Size of the background in each frame of a stretch against one settled reference frame, by direct
    SIFT matching (`cmd_pair` once per frame). Unlike summing a track, errors do not add up, so this gives
    the shape of a fast transition: the summed track was 4 to 12 % off over the rifle aim-out in M02."""
    excludes = [parse_rect(r) for r in a.exclude or []]
    sift = cv2.SIFT_create(nfeatures=6000, contrastThreshold=0.02)
    gref = cv2.cvtColor(frame_of(a.video, a.ref), cv2.COLOR_BGR2GRAY)
    mask = point_mask(gref.shape, excludes)
    if a.region:
        x0, y0, x1, y1 = parse_rect(a.region)
        keep = np.zeros_like(mask)
        keep[y0:y1, x0:x1] = 255
        mask = cv2.bitwise_and(mask, keep)
    kr, dr = sift.detectAndCompute(gref, mask)
    full = point_mask(gref.shape, excludes)
    bf = cv2.BFMatcher()
    prev = None
    fr, lgs = [], []
    print("frame	scale	log_pct	step_pct	inliers")
    for i, img in frames(a.video, a.start, a.end):
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        k, d = sift.detectAndCompute(g, full)
        good = [m for m, n in bf.knnMatch(dr, d, k=2) if m.distance < 0.75 * n.distance] if d is not None else []
        if len(good) < 12:
            print(f"{i}	-	-	-	{len(good)}")
            continue
        pa = np.float32([kr[m.queryIdx].pt for m in good])
        pb = np.float32([k[m.trainIdx].pt for m in good])
        m, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0,
                                             maxIters=5000, confidence=0.999, refineIters=20)
        sc = math.hypot(m[0, 0], m[1, 0])
        lg = math.log(sc) * 100
        print(f"{i}	{sc:.4f}	{lg:+.2f}	{(lg - prev if prev is not None else 0):+.2f}	{int(inl.sum())}")
        prev = lg
        fr.append(i)
        lgs.append(lg)
    summary = curve_summary(fr, lgs)
    if summary:
        print("# " + " ".join(f"{k}={v}" for k, v in summary.items()))


def curve_summary(fr, lgs):
    """Timing of one transition from a `curve` table whose first two and last two frames are at rest.

    Progress runs 0 to 1 on the log of the size. f10/f50/f90: frame positions (interpolated between
    frames) where progress passes 10, 50 and 90 %; these do not depend on a noise threshold, unlike a
    first/last moving frame. fit: the eased curve smoothstep(u^e), u = (frame - t0) / T, that is closest
    to the progress (grid search; e = 1 is a plain smoothstep, e > 1 starts slower and ends faster)."""
    fr, lg = np.array(fr, float), np.array(lgs, float)
    if len(fr) < 6:
        return None
    a0, a1 = np.median(lg[:2]), np.median(lg[-2:])
    if abs(a1 - a0) < 1.0:
        return None
    prog = (lg - a0) / (a1 - a0)

    def cross(q):
        i = int(np.argmax(prog >= q))
        return fr[0] if i == 0 else fr[i - 1] + (q - prog[i - 1]) / (prog[i] - prog[i - 1])
    f10, f50, f90 = cross(0.1), cross(0.5), cross(0.9)
    best = (9.0, 0, 0, 0)
    for e in (0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0):
        for dur in np.arange(4, 40.01, 0.25):
            for t0 in np.arange(fr[0] - 2, fr[-1], 0.25):
                v = np.clip((fr - t0) / dur, 0, 1) ** e
                err = float(np.sqrt(np.mean((v * v * (3 - 2 * v) - prog) ** 2)))
                if err < best[0]:
                    best = (err, t0, dur, e)
    return dict(scale=round(math.exp(abs(a1 - a0) / 100), 4), f10=round(f10, 2), f50=round(f50, 2), f90=round(f90, 2),
                t10_90=round(f90 - f10, 2), t10_50=round(f50 - f10, 2), t50_90=round(f90 - f50, 2),
                fit_t0=best[1], fit_T=best[2], fit_e=best[3], fit_rms=round(best[0], 4))


def fit_rotation(pa, pb, f, c, tukey=3.0, iters=6):
    """Rotation that best carries the viewing rays of pa onto those of pb for focal length f (pixels).
    Returns (R, pixel residuals). Weighted Kabsch, weights re-set from the residuals (Tukey)."""
    def rays(p):
        r = np.column_stack([p[:, 0] - c[0], p[:, 1] - c[1], np.full(len(p), f)])
        return r / np.linalg.norm(r, axis=1, keepdims=True)
    ra, rb = rays(pa), rays(pb)
    wgt = np.ones(len(pa))
    for _ in range(iters):
        u, _, vt = np.linalg.svd((ra * wgt[:, None]).T @ rb)
        d = np.sign(np.linalg.det(vt.T @ u.T))
        rot = vt.T @ np.diag([1, 1, d]) @ u.T
        q = ra @ rot.T
        proj = np.column_stack([f * q[:, 0] / q[:, 2] + c[0], f * q[:, 1] / q[:, 2] + c[1]])
        res = np.linalg.norm(proj - pb, axis=1)
        wgt = np.where(res < tukey, (1 - (res / tukey) ** 2) ** 2, 0.0)
        if wgt.sum() < 10:
            break
    return rot, res


def cmd_fov(a):
    """Field of view from a stretch where the camera turns in place.

    A point that moves across the picture while the camera turns follows x = f * tan(angle): it moves
    more pixels per degree near the edges than at the centre, and how much more depends only on the
    focal length f (in pixels). For frame pairs `--step` apart, points are tracked, and for each candidate
    f the best rotation is fitted to their viewing rays; the f with the lowest robust pixel error over all
    pairs wins. No knowledge of how far the camera turned is used. Limits: a third-person camera circles
    the character, so near objects also shift sideways (parallax); points come from `--band` (rows of far
    scenery) and the fit drops points that disagree. The spread printed comes from re-drawing the frame
    pairs at random (bootstrap); it does not cover a bias from parallax.
    """
    excludes = [parse_rect(r) for r in a.exclude or []]
    grays = [cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) for _, img in frames(a.video, a.start, a.end)]
    h, w = grays[0].shape
    band = tuple(int(v) for v in a.band.split(",")) if a.band else None
    mask = point_mask((h, w), excludes, band)
    c = (w / 2, h / 2)
    pairs = []
    for i0 in range(0, len(grays) - a.step, a.step):
        p0 = cv2.goodFeaturesToTrack(grays[i0], 1500, 0.01, 10, mask=mask)
        if p0 is None:
            continue
        cur, alive = p0, np.ones(len(p0), bool)
        for j in range(i0, i0 + a.step):
            nxt, s1, _ = cv2.calcOpticalFlowPyrLK(grays[j], grays[j + 1], cur, None, **LK)
            back, s2, _ = cv2.calcOpticalFlowPyrLK(grays[j + 1], grays[j], nxt, None, **LK)
            alive &= (s1.ravel() == 1) & (s2.ravel() == 1) & (np.abs(cur - back).reshape(-1, 2).max(1) < 1.0)
            cur = nxt
        pa, pb = p0.reshape(-1, 2)[alive], cur.reshape(-1, 2)[alive]
        if len(pa) >= 40:
            pairs.append((a.start + i0, pa.astype(float), pb.astype(float)))
    if len(pairs) < 3:
        sys.exit("too few usable frame pairs")
    tk = 3.0
    if a.fix_fov:
        hfov_best, spread, total, hfovs = a.fix_fov, "given", None, None
    else:
        hfovs = np.arange(a.min_fov, a.max_fov + 1e-6, 0.25)
        fs = (w / 2) / np.tan(np.radians(hfovs) / 2)
        cost = np.zeros((len(pairs), len(fs)))
        for pi, (_, pa, pb) in enumerate(pairs):
            for fi, fc in enumerate(fs):
                _, res = fit_rotation(pa, pb, fc, c, tukey=tk)
                rho = np.where(res < tk, (tk ** 2 / 6) * (1 - (1 - (res / tk) ** 2) ** 3), tk ** 2 / 6)
                cost[pi, fi] = rho.mean()
        total = cost.sum(0)
        hfov_best = float(hfovs[int(np.argmin(total))])
        rng = np.random.default_rng(1)
        boots = [hfovs[int(np.argmin(cost[rng.integers(0, len(pairs), len(pairs))].sum(0)))] for _ in range(1000)]
        spread = "bootstrap 95 %: {:.2f}..{:.2f}".format(*np.percentile(boots, [2.5, 97.5]))
    f = (w / 2) / math.tan(math.radians(hfov_best) / 2)
    vfov = math.degrees(2 * math.atan((h / 2) / f))
    yaw = pitch = 0.0
    inl = []
    for _, pa, pb in pairs:
        rot, res = fit_rotation(pa, pb, f, c, tukey=tk)
        yaw += math.degrees(math.atan2(rot[0, 2], rot[2, 2]))
        pitch += math.degrees(math.asin(max(-1.0, min(1.0, -rot[1, 2]))))
        inl.append(float((res < tk).mean()))
    print(f"pairs {len(pairs)} (frames {pairs[0][0]}..{pairs[-1][0] + a.step}, step {a.step}), "
          f"points/pair median {int(np.median([len(p[1]) for p in pairs]))}, "
          f"within {tk:.0f} px at best f: median {np.median(inl) * 100:.0f} %")
    print(f"focal length {f:.0f} px -> horizontal FOV {hfov_best:.2f} deg ({spread}), "
          f"vertical FOV {vfov:.2f} deg at {w}x{h}")
    print(f"turn over the stretch at that f: yaw {yaw:.1f} deg, pitch {pitch:.1f} deg (sum of the fitted rotations)")
    if a.curve and total is not None:
        step = max(1, len(hfovs) // 40)
        print("hfov:cost " + " ".join(f"{hf:.1f}:{t:.3f}" for hf, t in zip(hfovs[::step], total[::step] / len(pairs))))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("transitions")
    s.add_argument("track")
    s.add_argument("--start", type=int)
    s.add_argument("--end", type=int)
    s.add_argument("--thr", type=float, default=0.0002)
    s.add_argument("--curves", action="store_true", help="also print the per-frame size change in %")
    s.set_defaults(fn=cmd_transitions)
    s = sub.add_parser("pair")
    s.add_argument("video_a")
    s.add_argument("frame_a", type=int)
    s.add_argument("video_b")
    s.add_argument("frame_b", type=int)
    s.add_argument("--region")
    s.add_argument("--exclude", nargs="*")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_pair)
    s = sub.add_parser("curve")
    s.add_argument("video")
    s.add_argument("--ref", type=int, required=True)
    s.add_argument("--start", type=int, required=True)
    s.add_argument("--end", type=int, required=True)
    s.add_argument("--region")
    s.add_argument("--exclude", nargs="*")
    s.set_defaults(fn=cmd_curve)
    s = sub.add_parser("fov")
    s.add_argument("video")
    s.add_argument("--start", type=int, required=True)
    s.add_argument("--end", type=int, required=True)
    s.add_argument("--step", type=int, default=6)
    s.add_argument("--band")
    s.add_argument("--exclude", nargs="*")
    s.add_argument("--min-fov", type=float, default=30)
    s.add_argument("--max-fov", type=float, default=120)
    s.add_argument("--curve", action="store_true")
    s.add_argument("--fix-fov", type=float, help="skip the search: only sum the rotations at this horizontal FOV")
    s.set_defaults(fn=cmd_fov)
    s = sub.add_parser("track")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--exclude", nargs="*")
    s.add_argument("--region", help="take points only from this box of the picture")
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--end", type=int)
    s.set_defaults(fn=cmd_track)
    s = sub.add_parser("plot")
    s.add_argument("track")
    s.add_argument("out")
    s.add_argument("--start", type=int)
    s.add_argument("--end", type=int)
    s.set_defaults(fn=cmd_plot)
    s = sub.add_parser("grid")
    s.add_argument("video")
    s.add_argument("frame", type=int)
    s.add_argument("out")
    s.add_argument("--crop")
    s.add_argument("--zoom", type=int, default=1)
    s.add_argument("--step", type=int, default=20)
    s.add_argument("--box", nargs="*")
    s.set_defaults(fn=cmd_grid)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
