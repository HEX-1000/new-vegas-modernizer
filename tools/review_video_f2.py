r"""F2, leaning: the user's review video, cut from the two clips of tools/wc_f2_clip.py.

    python tools/review_video_f2.py <clip dir> <out.mp4>

<clip dir> holds f2_review.mp4 and f2_take.mp4. The cut points come from their -actions.txt files of
2026-11-29 (the console steps are left out). Captions are in Turkish, for the user.
PYTHONPATH must contain D:\Projects\universal-modder (for ffmpeg).
"""
import subprocess
import sys
from pathlib import Path

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
SEGMENTS = [
    ("f2_review.mp4", 0.0, 9.6, "E: sağa eğilme. Q: sola eğilme; Q oyunun Auto Move tuşu da, karakter yürüyor, S durduruyor"),
    ("f2_review.mp4", 22.1, 27.7, "Nişan alırken E: sağa eğilme"),
    ("f2_review.mp4", 40.1, 48.2, "Direğe yakın nişan, tuş yok: B42 kendiliğinden sağa eğiliyor (iki kez)"),
    ("f2_take.mp4", 10.4, 13.8, "Yerdeki tüfeği E ile almak (250 ms): görüntü bir an sağa kayıyor"),
    ("f2_take.mp4", 22.6, 26.1, "Aynısı, ikinci kez"),
]


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    inputs, parts = [], []
    files = sorted({s[0] for s in SEGMENTS})
    for f in files:
        inputs += ["-i", str(src / f)]
    for k, (f, t0, t1, cap) in enumerate(SEGMENTS):
        i = files.index(f)
        parts.append(
            f"[{i}:v]trim={t0}:{t1},setpts=PTS-STARTPTS,"
            f"drawbox=x=0:y=0:w=iw:h=70:color=black@0.6:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=34:x=(w-tw)/2:y=18[v{k}];"
            f"[{i}:a]atrim={t0}:{t1},asetpts=PTS-STARTPTS[a{k}];")
    chain = "".join(f"[v{k}][a{k}]" for k in range(len(SEGMENTS)))
    graph = "".join(parts) + f"{chain}concat=n={len(SEGMENTS)}:v=1:a=1[v][a]"
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)],
                   check=True)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
