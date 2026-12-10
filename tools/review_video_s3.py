"""Build the review video of port step S3 (movement in the FNV Wild Card copy): segments of the takes with a title
and a line carrying the measured numbers. Output: reference/wildcard/s3/review/S3_review.mp4 (1920x1080, 60 fps,
no sound)."""
import subprocess
from pathlib import Path

S3 = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "s3"
OUT = S3 / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"

# (name, clip, start s, seconds, speed, title, line)
SEGS = [
    ("s1", "move/F03a.mp4", 0.5, 15.0, 1.0, "Walk, then run: start and stop (holstered)",
     "walk 120, run 269 u/s; run start 0.43 s, stop 0.43 s and 59 units: as in lab"),
    ("s2", "move/F03s1.mp4", 0.5, 8.5, 1.0, "Sprint from standing",
     "run speed after 1.07 s, full sprint 440 u/s after 2.8 s; stop 0.43 s, 98 units"),
    ("s3", "move/F13.mp4", 0.5, 16.5, 1.0, "Run forward, then backward; forward, then left (360 Movement on)",
     "backward 66 %, sideways 90 % of the run (the list's penalties); the body keeps its turn through the stop"),
    ("s4", "move/F13d.mp4", 4.3, 2.4, 0.5, "Stop from a diagonal run, half speed (holstered, 360 Movement)",
     "forward diagonal 91 %; the body faces the travel until the stop ends, then turns back"),
    ("s5", "move/F13d.mp4", 17.3, 2.4, 0.5, "Stop from a backward diagonal run, half speed",
     "backward diagonal 61 %; no twist during the stop"),
    ("s6", "move/F15b.mp4", 17.0, 7.0, 1.0, "Rifle: aim during a run",
     "aim speed (82 u/s) 0.13 s after the aim; the list's 70 % aim slowdown no longer acts"),
    ("s7", "move-day/SLOPE.mp4", 0.5, 14.0, 1.0, "Slope: run up, turn, run down (True Movement on)",
     "uphill 266 u/s; downhill True Movement raises it to 293 and the weight follows without a jump"),
    ("s8", "fight/fight.mp4", 0.0, 35.0, 1.0, "Fight with three geckos (played by the user)",
     "start, stop, aim during a run, sprint, backing off"),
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
                    "-i", str(S3 / clip), "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)
    parts.append(out)
lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "S3_review.mp4")], check=True)
print(OUT / "S3_review.mp4")
