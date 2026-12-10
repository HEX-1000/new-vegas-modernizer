"""Review video for step A1 (docs/feature-plan.md, "A1. Movement animations"): the holstered clip before and
after the three 360 Movement mods were unticked, side by side, once at full speed and once at half speed, with
Turkish captions for each leg.

    python tools/review_video_a1.py <before.mp4> <after.mp4> <out.mp4> [--offset 0.8]

--offset: the script's 0 in the clip (the take starts its steps about 0.7 to 1 s after the recording starts).
The legs' times are those of tools/wc_a1.py's take a1-H.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

FONT = "C\\:/Windows/Fonts/arial.ttf"
LEGS = [(1.0, "Koşu: GERİ"), (5.0, "Koşu: ileri"), (9.0, "Koşu: SOLA"), (13.0, "Koşu: SAĞA"),
        (17.5, "Yürüyüş: GERİ"), (22.0, "Yürüyüş: ileri"), (26.5, "Yürüyüş: SOLA"), (31.0, "Yürüyüş: SAĞA")]
LEFT = "ÖNCE: 360 Movement'ın klipleri (eski hal)"
RIGHT = "SONRA: üç mod kapalı, listenin kendi klipleri"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")


def build(before: Path, after: Path, out: Path, speed: float, offset: float, note: str):
    f = 1.0 / speed
    caps = []
    for i, (t, text) in enumerate(LEGS):
        a = (t + offset) * f
        b = ((LEGS[i + 1][0] if i + 1 < len(LEGS) else 37.0) + offset) * f
        caps.append(f"drawtext=fontfile='{FONT}':text='{esc(text)}':fontsize=44:fontcolor=white:box=1:"
                    f"boxcolor=black@0.6:boxborderw=10:x=(w-text_w)/2:y=h-90:enable='between(t,{a:.2f},{b:.2f})'")
    fc = (f"[0:v]setpts={f}*PTS,scale=960:540,pad=960:600:0:60:black,"
          f"drawtext=fontfile='{FONT}':text='{esc(LEFT)}':fontsize=26:fontcolor=white:x=(w-text_w)/2:y=18[l];"
          f"[1:v]setpts={f}*PTS,scale=960:540,pad=960:600:0:60:black,"
          f"drawtext=fontfile='{FONT}':text='{esc(RIGHT)}':fontsize=26:fontcolor=white:x=(w-text_w)/2:y=18[r];"
          f"[l][r]hstack=inputs=2,"
          f"drawtext=fontfile='{FONT}':text='{esc(note)}':fontsize=24:fontcolor=yellow:x=(w-text_w)/2:y=h-30,"
          + ",".join(caps) + "[v]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(before), "-i", str(after), "-filter_complex", fc,
                    "-map", "[v]", "-an", "-r", "60", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                    str(out)], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--offset", type=float, default=0.8)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        build(a.before, a.after, t / "full.mp4", 1.0, a.offset, "Silah kılıfta, [Turn] yalnızca bu klip için kapalı. Normal hız")
        build(a.before, a.after, t / "half.mp4", 0.5, a.offset, "Aynısı yarım hızda")
        (t / "list.txt").write_text(f"file '{(t / 'full.mp4').as_posix()}'\nfile '{(t / 'half.mp4').as_posix()}'\n",
                                    encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(t / "list.txt"),
                        "-c", "copy", "-movflags", "+faststart", str(a.out)], check=True)
    print(a.out)


if __name__ == "__main__":
    main()
