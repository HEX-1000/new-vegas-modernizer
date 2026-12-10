r"""F3 step 6b: where FF0023C1 (M2's fleeing ganger) stands in fight6.mp4, frame by frame.

    python tools/f3_m2_ring.py <step6 dir> <out.csv> [--check <video seconds,...> <sheet.png>]

Writes one row per video frame (60 per second) for the two M2 segments of the review video:
video_t, log_t, x, y, r, shown. x and y are the man's middle in fight6.mp4's 1920x1080 pixels; draw an
upright ellipse 2r wide and 4r tall around it when shown is 1.

How the numbers were found (2026-12-02, heavy lane):
- Clock: video t = log t - 584.7 s. Anchor: the player was pushed 13 units between log 671.33 and 672.35 s
  (squad.csv px, py); in the video the ground shifts 17 px between 86.55 and 87.5 s, and the half-way points
  agree to 0.02 s. The release time (console "recording over, 123.4 s after the release", video 120.13 s long,
  first squad row 582.3 s) bounds the offset to 584.6 to 585.6 s, which agrees.
- Picture: the player faces -y (the placement offsets), so screen right is -x. Camera 110 units behind and
  55 to the right of the player (NVCombat's camera settings), heading turned 1.5 degrees, focal length 720 px
  (FOV 90 at 4:3, 106.3 degrees across 1920 px). Checked on 30 frames: the ellipse sits on the man within
  about 40 px from 12.5 to 21.8 s and from 79.5 to 94.2 s. Before about 11.3 s he stands behind the player's
  body, and at 11.5 s a trooper passes in front of him; from 21.8 to about 79 s he is behind the building on
  the right. The log's last row for him is 678.9 s (video 94.19 s).
"""
import csv
import math
import sys
from pathlib import Path

OFFSET = 584.7
F = 720.0
HEAD = math.radians(1.5)
SIDE, BACK, CAMH, ZMID, CY = 55.0, 110.0, 100.0, 60.0, 540.0
REF = "FF0023C1"
FPS = 60
# (video start, video end, ring from, ring to): the review video's two M2 segments
SEGMENTS = [(2.0, 24.0, 12.5, 21.8), (76.0, 96.0, 79.5, 94.19)]


def load(step6):
    rows = []
    with open(Path(step6) / "m2" / "squad.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["ref"] == REF:
                rows.append(tuple(float(r[k]) for k in ("t", "x", "y", "z", "px", "py", "pz")))
    rows.sort()
    return rows


def at(rows, t):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= t <= b[0]:
            if b[0] - a[0] > 3.0:
                return None
            k = (t - a[0]) / (b[0] - a[0])
            return tuple(a[i] + k * (b[i] - a[i]) for i in range(7))
    return None


def project(s):
    _, x, y, z, px, py, pz = s
    rx, ry = x - (px - SIDE), y - (py + BACK)
    fwd, right = -ry, -rx
    c, sn = math.cos(HEAD), math.sin(HEAD)
    fwd, right = fwd * c - right * sn, fwd * sn + right * c
    if fwd <= 1:
        return None
    return 960 + F * right / fwd, CY + F * ((pz + CAMH) - (z + ZMID)) / fwd, max(14.0, 9000.0 / fwd)


def track(rows):
    out = []
    for v0, v1, r0, r1 in SEGMENTS:
        n = int(round((v1 - v0) * FPS))
        for i in range(n):
            vt = v0 + i / FPS
            s = at(rows, vt + OFFSET) if r0 <= vt <= r1 else None
            p = project(s) if s else None
            if p:
                out.append((vt, vt + OFFSET, p[0], p[1], p[2], 1))
            else:
                out.append((vt, vt + OFFSET, 0.0, 0.0, 0.0, 0))
    return out


def check(step6, rows, times, sheet):
    import subprocess
    from io import BytesIO
    from PIL import Image, ImageDraw
    tiles = []
    for vt in times:
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{vt:.3f}", "-i", str(Path(step6) / "fight6.mp4"),
                              "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        im = Image.open(BytesIO(png)).convert("RGB")
        s = at(rows, vt + OFFSET)
        p = project(s) if s else None
        x0, y0 = 660, 370
        if p:
            x, y, r = p
            ImageDraw.Draw(im).ellipse([x - r, y - 2 * r, x + r, y + 2 * r], outline=(255, 0, 255), width=3)
            x0 = int(min(max(x - 300, 0), 1320)); y0 = int(min(max(y - 170, 0), 740))
        crop = im.crop((x0, y0, x0 + 600, y0 + 340))
        d = ImageDraw.Draw(crop)
        d.rectangle([0, 0, 600, 16], fill=(0, 0, 0))
        d.text((4, 2), f"video {vt:.1f} log {vt + OFFSET:.1f}" + ("" if p else " (no ring)"), fill=(255, 255, 0))
        tiles.append(crop)
    sh = Image.new("RGB", (1800, 340 * ((len(tiles) + 2) // 3)))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % 3) * 600, (i // 3) * 340))
    sh.save(sheet)


def main():
    step6, out = sys.argv[1], sys.argv[2]
    rows = load(step6)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video_t", "log_t", "x", "y", "r", "shown"])
        for vt, lt, x, y, r, shown in track(rows):
            w.writerow([f"{vt:.4f}", f"{lt:.3f}", f"{x:.1f}", f"{y:.1f}", f"{r:.1f}", shown])
    print(out)
    if len(sys.argv) > 3 and sys.argv[3] == "--check":
        check(step6, rows, [float(a) for a in sys.argv[4].split(",")], sys.argv[5])
        print(sys.argv[5])


if __name__ == "__main__":
    sys.exit(main())
