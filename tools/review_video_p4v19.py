r"""P4, plugin version 19: the user's review video (docs/feature-plan.md, P4, "Version 19", "The take", item 9).

    python tools/review_video_p4v19.py <v19 dir> <out.mp4>

<v19 dir> is reference/wildcard/p4/v19: review/rv_<p|r> (.mp4, -actions.txt; tools/wc_p4_v19.py review) and
cells/c_<p|r>_<stand|sneak> (tools/wc_p3_v16.py walk). The video: per weapon the clip without a cut (standing at
aim, sneak, the sneak walk with A, stop, stand up) with the state and the camera's height written at the bottom;
the rifle's sneak and stand-up again at a quarter of the speed; then the six stills in one grid. Captions are in
Turkish, for the user. PYTHONPATH must contain D:\Projects\universal-modder (for ffmpeg).
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
# the camera's height at full aim per state, as the frame log of the take has it
HEIGHTS = {"p": {"stand": -15, "sneak": -15, "walk": 4}, "r": {"stand": -10, "sneak": -15, "walk": 9}}
WEAPONS = [("p", "Tabanca"), ("r", "Tüfek")]
GRID_S = 9.0
SLOW = 4.0


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def font(size: int):
    for name in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def meta_of(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8").strip().splitlines()[-1])


def frame(clip: Path, t: float, out: Path) -> Path:
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(clip),
                    "-frames:v", "1", str(out)], check=True)
    return out


def hs(v: int) -> str:
    return f"+{v}" if v > 0 else str(v)


def six_grid(src: Path, tmp: Path, out: Path):
    im = Image.new("RGB", (1920, 1080), (16, 16, 16))
    d = ImageDraw.Draw(im)
    f = font(30)
    cols = [("stand", "Ayakta"), ("still", "Eğilmiş, duruyor"), ("walk", "Eğilmiş yürüyüş (A)")]
    for row, (w, wlabel) in enumerate(WEAPONS):
        for col, (state, slabel) in enumerate(cols):
            name = f"c_{w}_{'stand' if state == 'stand' else 'sneak'}"
            m = meta_of(src / "cells" / f"{name}-actions.txt")["marks"]
            t = m["keys"] + 2.0 if state == "walk" else m["aim"] + 1.6
            p = frame(src / "cells" / f"{name}.mp4", t, tmp / f"g_{name}_{state}.png")
            pic = Image.open(p).convert("RGB").resize((624, 351), Image.LANCZOS)
            x, y = 12 + col * 636, 80 + row * 480
            im.paste(pic, (x, y))
            h = HEIGHTS[w]["sneak" if state == "still" else state]
            d.text((x, y + 358), f"{wlabel}, {slabel}: kamera {hs(h)}", fill=(255, 255, 255), font=f)
    im.save(out)


def review_steps(w: str, m: dict) -> list[tuple[float, str]]:
    h = HEIGHTS[w]
    return [(m["aim"], f"ayakta, nişan: kamera {hs(h['stand'])}"),
            (m["sneak"], f"eğiliyor, nişan: kamera {hs(h['sneak'])}"),
            (m["keys"], f"eğilmiş yürüyüş (A), nişan: kamera {hs(h['walk'])}"),
            (m["keys_up"], f"durdu, eğilmiş, nişan: kamera {hs(h['sneak'])}"),
            (m["stand"], f"ayağa kalkıyor, nişan: kamera {hs(h['stand'])}"),
            (m["aim_up"], "nişan bırakıldı")]


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    tmp = out.parent / "_review_tmp"
    tmp.mkdir(exist_ok=True)
    inputs, parts = [], []
    n = 0

    def labels_of(seq, t0, t1, speed=1.0):
        labels = ""
        for i, (ts, text) in enumerate(seq):
            te = seq[i + 1][0] if i + 1 < len(seq) else t1
            a, b = max(0.0, ts - t0) * speed, (te - t0) * speed
            labels += (f",drawtext=fontfile='{FONT}':text='{esc(text)}':fontcolor=white:fontsize=44:"
                       f"box=1:boxcolor=black@0.6:boxborderw=12:x=(w-tw)/2:y=h-150:enable='between(t\\,{a:.2f}\\,{b:.2f})'")
        return labels

    def head(cap):
        return (f"drawbox=x=0:y=0:w=iw:h=70:color=black@0.6:t=fill,"
                f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=16")

    def add_clip(clip: Path, t0: float, t1: float, cap: str, seq):
        nonlocal n
        k = len(parts)
        inputs.extend(["-i", str(clip)])
        parts.append(f"[{n}:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1,"
                     f"{head(cap)}{labels_of(seq, t0, t1)}[v{k}];"
                     f"[{n}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:"
                     f"channel_layouts=stereo[a{k}];")
        n += 1

    def add_slow(clip: Path, t0: float, t1: float, cap: str, seq):
        nonlocal n
        k = len(parts)
        dur = (t1 - t0) * SLOW
        inputs.extend(["-i", str(clip), "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"])
        parts.append(f"[{n}:v]trim={t0:.3f}:{t1:.3f},setpts={SLOW}*(PTS-STARTPTS),fps=60,format=yuv420p,setsar=1,"
                     f"{head(cap)}{labels_of(seq, t0, t1, SLOW)}[v{k}];"
                     f"[{n + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{k}];")
        n += 2

    def add_still(img: Path, cap: str, dur: float):
        nonlocal n
        inputs.extend(["-framerate", "60", "-loop", "1", "-t", f"{dur}", "-i", str(img),
                       "-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=48000:cl=stereo"])
        k = len(parts)
        parts.append(f"[{n}:v]fps=60,format=yuv420p,setsar=1,"
                     f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=16[v{k}];"
                     f"[{n + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{k}];")
        n += 2

    for w, wlabel in WEAPONS:
        m = meta_of(src / "review" / f"rv_{w}-actions.txt")["marks"]
        add_clip(src / "review" / f"rv_{w}.mp4", max(0.0, m["aim"] - 0.4), m["aim_up"] + 0.6,
                 f"{wlabel}: altı resmin üçü tek klipte", review_steps(w, m))
    m = meta_of(src / "review" / "rv_r-actions.txt")["marks"]
    add_slow(src / "review" / "rv_r.mp4", m["sneak"] - 0.35, m["sneak"] + 0.65,
             "Tüfek, 4 kat yavaş: eğilirken kamera 5 birim iner (yeni)", [(m["sneak"] - 0.35, "eğiliyor")])
    add_slow(src / "review" / "rv_r.mp4", m["stand"] - 0.35, m["stand"] + 0.75,
             "Tüfek, 4 kat yavaş: kalkarken kamera 5 birim çıkar (yeni)", [(m["stand"] - 0.35, "ayağa kalkıyor")])
    six_grid(src, tmp, tmp / "grid_six.png")
    add_still(tmp / "grid_six.png", "Seçtiğin altı resim (sürüm 19, ayrı kliplerden)", GRID_S)
    chain = "".join(f"[v{k}][a{k}]" for k in range(len(parts)))
    graph = "".join(parts) + f"{chain}concat=n={len(parts)}:v=1:a=1[v][a]"
    (tmp / "graph.txt").write_text(graph, encoding="utf-8")
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-/filter_complex", str(tmp / "graph.txt"),
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)],
                   check=True)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
