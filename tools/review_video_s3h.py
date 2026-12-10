"""Build the review video of the halved weight in the FNV Wild Card copy (2026-11-26): S3's takes (left) and the
same takes with the halved values (right), side by side, with a title and the measured numbers. The clips of a
pair start their motion within one frame of each other (frame-difference onset), so both use the same start.
Output: reference/wildcard/s3/halved/review/S3_halved_review.mp4 (1920x1080, 60 fps, no sound)."""
import subprocess
from pathlib import Path

S3 = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "s3"
OUT = S3 / "halved" / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"

# (name, take, start s, seconds, speed, title, left line, right line)
SEGS = [
    ("h1", "F03a", 1.5, 14.5, 1.0, "Walk, then run: start and stop (holstered)",
     "before (S3): walk start 0.20 s, run start 0.43 s; stop 0.43 s, 59 units",
     "now: walk start 0.09 s, run start 0.22 s; stop 0.22 s, 30 units"),
    ("h2", "F03a", 8.9, 1.6, 0.5, "Run start, half speed",
     "before: 0.43 s to the run speed", "now: 0.22 s to the run speed"),
    ("h3", "F03a", 14.0, 1.6, 0.5, "Run stop, half speed",
     "before: 0.43 s, 59 units", "now: 0.22 s, 30 units"),
    ("h4", "F03s1", 1.3, 8.0, 1.0, "Sprint from standing",
     "before: run speed after 1.07 s, full sprint after 2.77 s; stop 0.43 s, 98 units",
     "now: run speed after 0.52 s, full sprint after 1.37 s; stop 0.22 s, 48 units"),
    ("h5", "F13", 0.5, 16.5, 1.0, "Run forward, then backward; forward, then left (360 Movement)",
     "before: starts 0.43 s, stops 0.43 s and 38 to 53 units",
     "now: starts 0.22 s, stops 0.22 s and 20 to 27 units"),
]


def dt(text, x, y, size=34):
    t = text.replace(":", r"\:").replace("'", "").replace(",", r"\,")
    return (f"drawtext=fontfile='{FONT}':expansion=none:text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:"
            "box=1:boxcolor=black@0.6:boxborderw=8")


OUT.mkdir(parents=True, exist_ok=True)
parts = []
for name, take, ss, sec, sp, title, left, right in SEGS:
    out = OUT / f"{name}.mp4"
    slow = f",setpts={1 / sp}*PTS" if sp != 1.0 else ""
    fc = (f"[0:v]scale=960:540,fps=60{slow}[a];[1:v]scale=960:540,fps=60{slow}[b];[a][b]hstack,"
          "pad=1920:1080:0:270:black," + dt(title, 20, 20, 42) + "," + dt(left, 20, 830, 22) + ","
          + dt(right, 980, 830, 22) + "[v]")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", str(ss), "-t", str(sec), "-i", str(S3 / "move" / f"{take}.mp4"),
                    "-ss", str(ss), "-t", str(sec), "-i", str(S3 / "halved" / f"{take}.mp4"),
                    "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)
    parts.append(out)
lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "S3_halved_review.mp4")], check=True)
print(OUT / "S3_halved_review.mp4")
