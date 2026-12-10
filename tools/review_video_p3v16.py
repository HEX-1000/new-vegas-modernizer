r"""P3, plugin version 16: the user's review video, cut from the six clips of tools/wc_p3_v16.py walk.

    python tools/review_video_p3v16.py <clip dir> <out.mp4>

<clip dir> holds rv_A0, rv_A14, rv_A28 (sneak, 9mm Pistol, aim, A held 2 s, still before and after) and rv_W0,
rv_W14, rv_W28 (the same with W, the crosshair on a pole about 30 m away), each .mp4 with its -actions.txt. The
cut points come from the actions files. The W parts show the middle of the picture three times enlarged, so the
crosshair's step is visible. Captions are in Turkish, for the user. PYTHONPATH must contain
D:\Projects\universal-modder (for ffmpeg).
"""
import json
import subprocess
import sys
from pathlib import Path

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
PARTS = [
    ("rv_A0", False, "Yükseltme 0 (sürüm 15 gibi): sinsi yürüyüşte baş görüntünün üstüne çıkıyor"),
    ("rv_A14", False, "Yarım yükseltme (14): baş üst kenarda"),
    ("rv_A28", False, "Tam yükseltme (28): baş görüntüde; duruşta baş bir an aşağı iniyor"),
    ("rv_W0", True, "Nişangah 30 m uzaktaki direkte, 0: yürüyüşte nişangah yerinde (3x büyütülmüş)"),
    ("rv_W14", True, "Yarım yükseltme: yürüyüş başlarken nişangah 20 cm yukarı, dururken geri"),
    ("rv_W28", True, "Tam yükseltme: nişangah 40 cm yukarı, dururken geri"),
]


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def marks(src: Path, name: str) -> dict:
    return json.loads((src / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])["marks"]


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    inputs, parts = [], []
    for k, (name, zoom, cap) in enumerate(PARTS):
        m = marks(src, name)
        if zoom:
            t0, t1 = m["keys"] - 0.8, m["keys_up"] + 1.0
            crop = "crop=640:360:640:360,scale=1920:1080:flags=lanczos,"
        else:
            t0, t1 = m["aim"] - 0.3, m["aim_up"] + 0.2
            crop = ""
        inputs += ["-i", str(src / f"{name}.mp4")]
        parts.append(
            f"[{k}:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,{crop}"
            f"drawbox=x=0:y=0:w=iw:h=70:color=black@0.6:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=34:x=(w-tw)/2:y=18[v{k}];"
            f"[{k}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS[a{k}];")
    chain = "".join(f"[v{k}][a{k}]" for k in range(len(PARTS)))
    graph = "".join(parts) + f"{chain}concat=n={len(PARTS)}:v=1:a=1[v][a]"
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)],
                   check=True)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
