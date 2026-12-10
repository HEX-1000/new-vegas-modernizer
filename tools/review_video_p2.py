"""Build the review video of P2 (M3, the turn toward travel; plugin version 14, the frame limit on): segments of
the takes in reference/wildcard/p2/v14 with a title and a line carrying the measured numbers (MODLOG.md,
2026-11-28 evening, and the light session after it). Output: reference/wildcard/p2/v14/review/P2_review.mp4
(1920x1080, 60 fps, no sound). Pattern: tools/review_video_s3.py. Clip time is the take's script time plus the
recorder's start delay (well under 0.5 s), so the segments start 0.5 s before a step."""
import subprocess
from pathlib import Path

V14 = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "p2" / "v14"
OUT = V14 / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"

# (name, clip, start s, seconds, speed, title, line)
SEGS = [
    ("p01", "clips/b-H.mp4", 0.5, 34.5, 1.0, "Eight key directions, 2 s each, then W into D (holstered, M3 on)",
     "the body turns to the keys and runs there at 273.9 to 277.0 u/s in all eight, W into D: 48 deg at 0.2 s, 72 at 0.45 s"),
    ("p02", "clips/b-P.mp4", 0.5, 34.5, 1.0, "The same with the 9mm Pistol drawn",
     "before M3 a drawn weapon stepped sideways and backward. Now the body runs to the keys as holstered, the view holds"),
    ("p03", "clips/c-H.mp4", 0.5, 20.0, 1.0, "Reverse: W into S at a run, a walk and a sprint (holstered)",
     "run: brake 0.20 s, pivot 0.20 s, run speed again at 0.40 s. Walk: brake 0.05 s. Sprint: brake 0.23 s, 438 u/s at 1.40 s"),
    ("p04", "clips/c-P.mp4", 2.5, 2.5, 0.25, "Reverse at a run with the pistol drawn, quarter speed",
     "brake from 272.6 to 80 u/s in 0.20 s, then the body pivots 137 deg in 0.20 s and the travel follows it"),
    ("p05", "clips/d-P.mp4", 0.5, 7.5, 1.0, "Aim while running D, then release (pistol)",
     "the body is at the view 6 frames (0.094 s) after the aim, aiming the engine strafes at 119 u/s, then the body turns back to D"),
    ("p06", "clips/e-P.mp4", 0.5, 17.0, 1.0, "Three hip shots while running S, then a holster and a draw (pistol)",
     "at each shot the body is at the view in one frame, the view moves by the recoil only (largest step 0.25 deg)"),
    ("p07", "clips/g-H.mp4", 0.5, 29.5, 1.0, "Sneaking, the eight directions (holstered)",
     "the body turns to the keys, 156 to 158 u/s in all eight"),
    ("p08", "clips/g-H.mp4", 30.5, 15.5, 1.0, "Sprint with D, then with S, then a jump while running D (holstered)",
     "the sprint starts in both directions and reaches 441.7 u/s"),
    ("p09", "clips/g-P.mp4", 0.5, 14.5, 1.0, "Sneaking with the pistol drawn: W, S, D, A",
     "as holstered: the body turns to the keys, 156 to 158 u/s"),
    ("p10", "clips/g-P.mp4", 30.5, 15.5, 1.0, "Sprint with D, then with S, then a jump while running D (pistol)",
     "the sprint starts in both directions: 446.1 u/s with D, 425.3 with S"),
    ("p11", "l/i-H.mp4", 0.5, 17.0, 1.0, "T-45d: the Pip-Boy opened while running D, then standing with the body turned",
     "the body comes to the view in the frame the view goes to first person, after the close it turns back to D"),
    ("p12", "l/b-H.mp4", 0.5, 34.5, 1.0, "T-45d, eight key directions, holstered (Titans of the New West)",
     "255.2 to 256.8 u/s in all eight, the body to the keys as in the jumpsuit"),
    ("p13", "l/b-R.mp4", 0.5, 34.5, 1.0, "T-45d, eight key directions with the Varmint Rifle drawn",
     "258.4 to 260.3 u/s in all eight, the rifle at the belly (Titans hold)"),
]


def dt(text, x, y, size=34):
    t = text.replace(":", r"\:").replace("'", "").replace(",", r"\,")
    return (f"drawtext=fontfile='{FONT}':expansion=none:text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:"
            "box=1:boxcolor=black@0.6:boxborderw=8")


OUT.mkdir(parents=True, exist_ok=True)
parts = []
for name, clip, ss, sec, sp, title, line in SEGS:
    out = OUT / f"{name}.mp4"
    slow = f",setpts={1 / sp}*PTS" if sp != 1.0 else ""
    fc = f"[0:v]scale=1920:1080,fps=60{slow}," + dt(title, 20, 20, 40) + "," + dt(line, 20, 1020, 28) + "[v]"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(ss), "-t", str(sec),
                    "-i", str(V14 / clip), "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)
    parts.append(out)
lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "P2_review.mp4")], check=True)
print(OUT / "P2_review.mp4")
