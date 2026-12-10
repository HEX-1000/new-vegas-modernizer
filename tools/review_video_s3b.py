"""Build the review video of port step S3b (2026-11-27): the same takes at Agility 1, 5 and 10 side by side (run
start and stop, sprint from standing), then the shoulder swap on X at rest and while aiming. The takes of a row
start their motion within one to three frames of each other (tools/clip_onset.py; the run start within one),
so all three use the same start time.
Output: reference/wildcard/s3b/review/S3b_review.mp4 (1920x1080, 60 fps, no sound)."""
import subprocess
from pathlib import Path

S3B = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "s3b"
OUT = S3B / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"
AGI = ["agi1", "agi5", "agi10"]
LABEL = {"agi1": "Agility 1", "agi5": "Agility 5", "agi10": "Agility 10"}
NUM = {   # measured in this step (MODLOG, S3b entry)
    "run": {"agi1": "run 239 u/s: start 0.27 s; stop 0.28 s, 34 units",
            "agi5": "run 266 u/s: start 0.22 s; stop 0.23 s, 30 units",
            "agi10": "run 299 u/s: start 0.18 s; stop 0.17 s, 28 units"},
    "sprint": {"agi1": "sprint 388 u/s: run speed after 0.62 s, full after 1.58 s",
               "agi5": "sprint 431 u/s: run speed after 0.52 s, full after 1.33 s",
               "agi10": "sprint 485 u/s: run speed after 0.45 s, full after 1.15 s"},
}
# (name, take, start s, seconds, speed, title, numbers)
ROWS = [
    ("a1", "F03a", 8.9, 7.0, 1.0, "Run from standing, then stop (holstered), walk the same at every Agility", "run"),
    ("a2", "F03a", 9.2, 1.4, 0.5, "Run start, half speed", "run"),
    ("a3", "F03a", 14.1, 1.4, 0.5, "Run stop, half speed", "run"),
    ("a4", "F03s1", 1.3, 8.0, 1.0, "Sprint from standing (Shift+W), then stop", "sprint"),
]
# the swap clip: times from the start of the recording (tools/wc_s3b.py clip, swap-actions.txt)
SWAP_NOTES = [(1.6, 3.6, "X: to the left shoulder (0.25 s)"), (3.7, 5.8, "X: back to the right"),
              (5.9, 8.4, "pistol drawn"), (8.5, 10.1, "aim"), (10.1, 12.1, "X while aiming: left shoulder"),
              (12.1, 13.6, "aim out"), (13.6, 15.6, "aim in on the left"), (15.6, 16.8, "aim out"),
              (16.8, 19.0, "X: back to the right")]


def dt(text, x, y, size=34, enable=None):
    t = text.replace(":", r"\:").replace("'", "").replace(",", r"\,")
    en = f":enable='between(t,{enable[0]},{enable[1]})'" if enable else ""
    return (f"drawtext=fontfile='{FONT}':expansion=none:text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:"
            f"box=1:boxcolor=black@0.6:boxborderw=8{en}")


def encode(args, out):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)


OUT.mkdir(parents=True, exist_ok=True)
parts = []
for name, take, ss, sec, sp, title, key in ROWS:
    out = OUT / f"{name}.mp4"
    slow = f",setpts={1 / sp}*PTS" if sp != 1.0 else ""
    inputs, fc = [], ""
    for i, ag in enumerate(AGI):
        inputs += ["-ss", str(ss), "-t", str(sec), "-i", str(S3B / ag / f"{take}.mp4")]
        fc += f"[{i}:v]scale=640:360,fps=60{slow}[p{i}];"
    fc += "[p0][p1][p2]hstack=inputs=3,pad=1920:1080:0:330:black," + dt(title, 20, 30, 40)
    for i, ag in enumerate(AGI):
        fc += "," + dt(LABEL[ag], 640 * i + 20, 260, 36) + "," + dt(NUM[key][ag], 640 * i + 12, 720, 19)
    fc += "[v]"
    encode([*inputs, "-filter_complex", fc, "-map", "[v]"], out)
    parts.append(out)

swap = S3B / "swap" / "swap.mp4"
out = OUT / "b1.mp4"
fc = "[0:v]scale=1920:1080,fps=60," + dt("Shoulder swap on X: at rest, then while aiming", 20, 30, 40)
for a, b, text in SWAP_NOTES:
    fc += "," + dt(text, 20, 980, 34, (a, b))
encode(["-ss", "0", "-t", "19.5", "-i", str(swap), "-vf", fc], out)
parts.append(out)
out = OUT / "b2.mp4"
fc = ("[0:v]scale=1920:1080,fps=60,setpts=2.0*PTS," + dt("One swap at rest, half speed", 20, 30, 40))
encode(["-ss", "1.3", "-t", "1.2", "-i", str(swap), "-vf", fc], out)
parts.append(out)

lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "S3b_review.mp4")], check=True)
print(OUT / "S3b_review.mp4")
