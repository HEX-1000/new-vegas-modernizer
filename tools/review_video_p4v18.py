r"""P4, plugin version 18: the user's review video (docs/feature-plan.md, P4, "Version 18", "The take", item 8).

    python tools/review_video_p4v18.py <v18 dir> <out.mp4>

<v18 dir> is reference/wildcard/p4/v18: path/path_c2 (.mp4, -actions.txt; tools/wc_p4_v18.py path) and
height/h_<p|r>_<m15|m10|m5>_<stand|sneak> (.mp4, -actions.txt; tools/wc_p3_v16.py walk). The video: the path at
pose C, strength 2, with F tapped twice in the run and the step under way written at the bottom; three grids of
the aim heights (standing, the still sneak, the sneak walk; columns -15, -10, -5, rows pistol and rifle); then
every height clip with the weapon, the value and the state written at the bottom. Captions are in Turkish, for
the user. PYTHONPATH must contain D:\Projects\universal-modder (for ffmpeg).
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
STEPS = [("walk", "yürüyüş"), ("run", "koşu"), ("tap1_down", "F: birinci şahıs"), ("tap2_down", "F: üçüncü şahıs"),
         ("run on", "koşu"), ("sprint", "sprint"), ("stop", "duruş"), ("A", "sola (A)"), ("stop A", "duruş"),
         ("D", "sağa (D)"), ("stop D", "duruş"), ("sneak", "eğilme"), ("draw", "silah çekme"), ("aim", "nişan"),
         ("shot", "atış"), ("aim_up", "nişan bırakıldı"), ("holster", "silah kılıfa"), ("stand", "ayağa kalkma")]
CLIP_OFFSET = 0.72   # the recording starts about 0.7 s before the script's t0 (tools/wc_p4_v17.py, Script)
VALUES = [("m15", "-15 (şimdiki)"), ("m10", "-10"), ("m5", "-5")]
WEAPONS = [("p", "Tabanca"), ("r", "Tüfek")]
GRID_S = 8.0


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


def height_grid(src: Path, tmp: Path, state: str, out: Path):
    """state: stand (aim + 1.6 s of the stand clip), still (aim + 1.6 s of the sneak clip), walk (keys + 2.0 s)."""
    im = Image.new("RGB", (1920, 1080), (16, 16, 16))
    d = ImageDraw.Draw(im)
    f = font(30)
    for row, (w, wlabel) in enumerate(WEAPONS):
        for col, (v, vlabel) in enumerate(VALUES):
            name = f"h_{w}_{v}_{'stand' if state == 'stand' else 'sneak'}"
            m = meta_of(src / "height" / f"{name}-actions.txt")["marks"]
            t = m["keys"] + 2.0 if state == "walk" else m["aim"] + 1.6
            p = frame(src / "height" / f"{name}.mp4", t, tmp / f"g_{name}_{state}.png")
            pic = Image.open(p).convert("RGB").resize((624, 351), Image.LANCZOS)
            x, y = 12 + col * 636, 80 + row * 480
            im.paste(pic, (x, y))
            d.text((x, y + 358), f"{wlabel}, {vlabel}", fill=(255, 255, 255), font=f)
    im.save(out)


def path_steps(src: Path):
    meta = meta_of(src / "path" / "path_c2-actions.txt")
    times = {lab: s0 for lab, s0, _ in meta["legs"]}
    times.update(meta["marks"])
    seq = [(times[k] + CLIP_OFFSET, text) for k, text in STEPS if k in times]
    seq.sort()
    return seq


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    tmp = out.parent / "_review_tmp"
    tmp.mkdir(exist_ok=True)
    inputs, parts = [], []
    n = 0

    def add_clip(clip: Path, t0: float, t1: float, cap: str, seq: list[tuple[float, str]]):
        nonlocal n
        labels = ""
        for i, (ts, text) in enumerate(seq):
            te = seq[i + 1][0] if i + 1 < len(seq) else t1
            a, b = max(0.0, ts - t0), te - t0
            labels += (f",drawtext=fontfile='{FONT}':text='{esc(text)}':fontcolor=white:fontsize=44:"
                       f"box=1:boxcolor=black@0.6:boxborderw=12:x=(w-tw)/2:y=h-150:enable='between(t\\,{a:.2f}\\,{b:.2f})'")
        k = len(parts)
        inputs.extend(["-i", str(clip)])
        parts.append(f"[{n}:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1,"
                     f"drawbox=x=0:y=0:w=iw:h=70:color=black@0.6:t=fill,"
                     f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=16"
                     f"{labels}[v{k}];"
                     f"[{n}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:"
                     f"channel_layouts=stereo[a{k}];")
        n += 1

    def add_still(img: Path, cap: str, dur: float):
        nonlocal n
        inputs.extend(["-framerate", "60", "-loop", "1", "-t", f"{dur}", "-i", str(img),
                       "-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=48000:cl=stereo"])
        k = len(parts)
        parts.append(f"[{n}:v]fps=60,format=yuv420p,setsar=1,"
                     f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=16[v{k}];"
                     f"[{n + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{k}];")
        n += 2

    seq = path_steps(src)
    add_clip(src / "path" / "path_c2.mp4", 1.2, seq[-1][0] + 1.8, "Poz C, güç 2: inceleme yolu (koşarken F iki kez)", seq)
    for state, cap in (("stand", "Ayakta nişan: saçın üstü ne kadar görünsün? (sütunlar: nişan yüksekliği)"),
                       ("still", "Çömelik, duruyor, nişanda"),
                       ("walk", "Çömelik yürüyüş, nişanda (+14 üstüne eklenir)")):
        height_grid(src, tmp, state, tmp / f"grid_{state}.png")
        add_still(tmp / f"grid_{state}.png", cap, GRID_S)
    for w, wlabel in WEAPONS:
        for state in ("stand", "sneak"):
            for v, vlabel in VALUES:
                name = f"h_{w}_{v}_{state}"
                m = meta_of(src / "height" / f"{name}-actions.txt")["marks"]
                t0, t1 = max(0.0, m["aim"] - 0.4), m["aim_up"] + 0.4
                cap = f"{wlabel}, nişan yüksekliği {vlabel}"
                if state == "stand":
                    steps = [(m["aim"], "ayakta, nişan")]
                else:
                    steps = [(m["aim"], "çömelik, duruyor, nişan"), (m["keys"], "çömelik yürüyüş (A), nişan")]
                add_clip(src / "height" / f"{name}.mp4", t0, t1, cap, steps)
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
