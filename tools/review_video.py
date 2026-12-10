"""Build the M1 review video (2026-11-25): segments with a title line carrying the measured speeds, side by side
where a vanilla or em clip exists. Output: reference/fnv/probe/move/m1/review/M1_review.mp4 (1920x1080, 60 fps)."""
import subprocess
from pathlib import Path

M = Path(__file__).resolve().parent.parent / "reference" / "fnv" / "probe" / "move"
OUT = M / "m1" / "review"
FONT = "C\:/Windows/Fonts/arial.ttf"

# (name, left clip, left ss, right clip, right ss, seconds, title, left label, right label); single: right None
SEGS = [
    ("s1", "vanilla/F03a.mp4", 1.0, "m1/F03a.mp4", 1.0, 13, "Holstered: walk, then run", "vanilla: walk 87.6, run 348.5 u/s", "m1: walk 124.1, run 274.3 u/s"),
    ("s2", "vanilla/F03c.mp4", 1.0, "m1/F03c.mp4", 1.0, 13, "Rifle drawn: walk, then run", "vanilla: walk 71.6, run 289.3 u/s", "m1: walk 124.1, run 272.8 u/s"),
    ("s3", "vanilla/F16_long.mp4", 24.0, "m1/F16.mp4", 12.0, 12, "People in Goodsprings: a settler walks", "vanilla: settler walks at about 77 to 85 u/s", "m1: settler walks at 119 u/s (npc_spd_walk 119)"),
    ("s4", "em/F03s1.mp4", 1.0, "m1/F03s1.mp4", 1.0, 8, "Sprint", "em, bonus 80: sprint 623.4 u/s", "m1, bonus 62: sprint 441.2 u/s"),
    ("s5", "m1/F17.mp4", 0.0, None, 0, 21, "A fight: hostile settler, player stands, pistol drawn", "", "m1: his npc_spd_run 266, measured run 262.6 u/s; walk 119"),
    ("s6", "m1/F18a.mp4", 1.0, None, 0, 13, "Minigun drawn: walk, run (weapon penalty, 0.9 x engine)", "", "m1: walk 104.6, run 244.2 u/s; sprint blocked by strength rule"),
    ("s7", "m1/F18t.mp4", 1.0, None, 0, 8, "Minigun drawn, Strength 10: sprint", "", "m1: sprint 399.5 u/s (engine 387.8 = 0.9 x 430.9)"),
    ("s8", "m1/F19a.mp4", 1.0, None, 0, 13, "Metal Armor worn (heavy): walk, run", "", "m1: walk 105.3, run 233.7 u/s (engine 101.2 and 226.1 = 0.85 x)"),
    ("s9", "m1/F19s.mp4", 1.0, None, 0, 8, "Metal Armor worn: sprint", "", "m1: sprint 373.9 u/s (engine 366.3 = 0.85 x 430.9)"),
]

def dt(text, x, y, size=34):
    t = text.replace(":", "\:").replace("'", "")
    return f"drawtext=fontfile='{FONT}':text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8"

parts = []
for name, lc, ls, rc, rs, sec, title, ll, rl in SEGS:
    out = OUT / f"{name}.mp4"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(ls), "-t", str(sec), "-i", str(M / lc)]
    if rc:
        cmd += ["-ss", str(rs), "-t", str(sec), "-i", str(M / rc)]
        fc = ("[0:v]scale=960:540,fps=60[a];[1:v]scale=960:540,fps=60[b];[a][b]hstack,pad=1920:1080:0:270:black,"
              + dt(title, 20, 20, 42) + "," + dt(ll, 20, 830) + "," + dt(rl, 980, 830) + "[v]")
    else:
        fc = ("[0:v]scale=1440:810,fps=60,pad=1920:1080:240:135:black," + dt(title, 20, 20, 42) + ","
              + dt(rl, 20, 990, 38) + "[v]")
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", "-shortest", str(out)]
    subprocess.run(cmd, check=True)
    parts.append(out)
lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "M1_review.mp4")], check=True)
print(OUT / "M1_review.mp4")
