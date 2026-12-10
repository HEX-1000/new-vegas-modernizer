"""Build the M2 review video (2026-11-25): segments with a title line carrying the measured speeds, side by side
where a vanilla or em clip exists. Output: reference/fnv/probe/move/m2/review/M2_review.mp4 (1920x1080, 60 fps)."""
import subprocess
from pathlib import Path

M = Path(__file__).resolve().parent.parent / "reference" / "fnv" / "probe" / "move"
OUT = M / "m2" / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"

# (name, left clip, left ss, right clip, right ss, source seconds, speed, title, left label, right label)
SEGS = [
    ("s1", "m1/F03a.mp4", 0.5, "m2/F03a.mp4", 0.5, 14, 1.0, "Walk, then run: start and stop", "m1: instant start and stop", "m2: walk 0.20 s, run 0.43 s to full speed; stop 0.45 s, 61 units"),
    ("s2", "m1/F03s1.mp4", 0.5, "m2/F03s1.mp4", 0.5, 8, 1.0, "Sprint from standing", "m1: sprint at once", "m2: run speed after 1.07 s, full sprint after 2.68 s; stop 0.43 s, 94 units"),
    ("s3", "m2/F03-1st.mp4", 7.5, None, 0, 8, 1.0, "First person: run and stop", "", "m2: run 0.43 s to full speed, stop 0.43 s and 57 units"),
    ("s4", "m2-nostep/F03a.mp4", 11.5, "m2/F03a.mp4", 11.5, 4, 0.5, "Stop from a run, half speed: without and with walking steps", "no steps (fGaitSwitchStop 0)", "steps under 150 u/s (as built)"),
    ("s5", "m2/F03a.mp4", 7.8, "m2-startstep/F03a.mp4", 7.8, 4, 0.5, "Start of a run, half speed: leaning in and walking steps", "run clip at once (fGaitSwitchStart 0, as built)", "walking steps under 150 u/s (fGaitSwitchStart 150)"),
    ("s6", "m2/F03s1.mp4", 0.5, "m2-startstep/F03s1.mp4", 0.5, 6, 0.5, "Sprint start, half speed", "as built: 266 u/s after 1.07 s", "fGaitSwitchStart 150: 266 u/s after 0.78 s"),
    ("s7", "m2/F15b.mp4", 16.0, "m2-decel/F15b.mp4", 16.0, 7, 1.0, "Aim during a run (rifle)", "fDecel 473: aim speed after 0.35 s", "fDecel 1400: aim speed after 0.12 s"),
    ("s8", "m2/M0y.mp4", 0.5, None, 0, 14, 1.0, "Jumps: the air stays the engine's", "", "m2: a jump skips the start; W and Space travel at full speed in the air; the stop is the engine's"),
]

def dt(text, x, y, size=34):
    t = text.replace(":", r"\:").replace("'", "").replace("%", r"\%")
    return f"drawtext=fontfile='{FONT}':text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8"

OUT.mkdir(parents=True, exist_ok=True)
parts = []
for name, lc, ls, rc, rs, sec, sp, title, ll, rl in SEGS:
    out = OUT / f"{name}.mp4"
    slow = f",setpts={1/sp}*PTS" if sp != 1.0 else ""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(ls), "-t", str(sec), "-i", str(M / lc)]
    if rc:
        cmd += ["-ss", str(rs), "-t", str(sec), "-i", str(M / rc)]
        fc = (f"[0:v]scale=960:540,fps=60{slow}[a];[1:v]scale=960:540,fps=60{slow}[b];[a][b]hstack,pad=1920:1080:0:270:black,"
              + dt(title, 20, 20, 42) + "," + dt(ll, 20, 830, 22) + "," + dt(rl, 980, 830, 22) + "[v]")
    else:
        fc = (f"[0:v]scale=1440:810,fps=60{slow},pad=1920:1080:240:135:black," + dt(title, 20, 20, 42) + ","
              + dt(rl, 20, 990, 30) + "[v]")
    cmd += ["-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", str(out)]
    subprocess.run(cmd, check=True)
    parts.append(out)
lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'" + chr(10) for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "M2_review.mp4")], check=True)
print(OUT / "M2_review.mp4")
