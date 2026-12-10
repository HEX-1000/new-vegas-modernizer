r"""P3, the aim camera while sneaking: the user's review video, cut from the clip of tools/wc_p3.py clip.

    python tools/review_video_p3.py <clip dir> <out.mp4>

<clip dir> holds p3_clip.mp4. The cut points come from p3_clip-actions.txt of 2026-11-29 (aim down at 3.44,
10.14 and 16.84 s; aim up at 7.44, 14.14 and 20.85 s), checked on frames. Captions are in Turkish, for the user.
PYTHONPATH must contain D:\Projects\universal-modder (for ffmpeg).
"""
import subprocess
import sys
from pathlib import Path

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
SEGMENTS = [
    ("p3_clip.mp4", 3.0, 8.0, "Sinsi, tabanca, nişan, duruyor: baş görüntüde"),
    ("p3_clip.mp4", 10.0, 14.6, "Sinsi, nişan, A basılı (sola yürüyüş): baş görüntünün üstünde kalıyor"),
    ("p3_clip.mp4", 16.7, 21.3, "Sinsi, nişan, D basılı (sağa yürüyüş): aynı"),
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
