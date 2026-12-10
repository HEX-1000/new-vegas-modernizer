r"""P4, plugin version 17: the user's review video (docs/feature-plan.md, P4, "Version 17's take", item 6).

    python tools/review_video_p4v17.py <v17 dir> <out.mp4>

<v17 dir> is reference/wildcard/p4/v17: poses/h_<pose>_rest.png and poses/sheet_poses.png (tools/wc_p4_v17.py poses,
tools/p4_sheet.py), path/path_s0, path_s1, path_s2 (.mp4 and -actions.txt; tools/wc_p4_v17.py path). The video:
the four rest poses two by two, the sheet with the aim pictures, then the path at strength 0, 1 and 2 with the
step under way written at the bottom. Captions are in Turkish, for the user. PYTHONPATH must contain
D:\Projects\universal-modder (for ffmpeg).
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from um.win import ffmpeg_win

FONT = "C\\:/Windows/Fonts/arial.ttf"
POSES = [("now", "Şimdiki (38 / -15 / 179)"), ("A", "A (45 / -18 / 150)"), ("B", "B (50 / -20 / 130)"),
         ("C", "C (55 / -22 / 110)")]
CLIPS = [("path_s0", "Poz B, güç 0: dinamik kamera kapalı, yalnız poz"),
         ("path_s1", "Poz B, güç 1 (hafif)"),
         ("path_s2", "Poz B, güç 2 (güçlü)")]
# step label from the actions file: (key in legs or marks, Turkish text)
STEPS = [("walk", "yürüyüş"), ("run", "koşu"), ("sprint", "sprint"), ("stop", "duruş"), ("A", "sola (A)"),
         ("stop A", "duruş"), ("D", "sağa (D)"), ("stop D", "duruş"), ("sneak", "eğilme"), ("draw", "silah çekme"),
         ("aim", "nişan"), ("shot", "atış"), ("aim_up", "nişan bırakıldı"), ("holster", "silah kılıfa"),
         ("stand", "ayağa kalkma")]
CLIP_OFFSET = 0.72   # the recording starts about 0.7 s before the script's t0 (tools/wc_p4_v17.py, Script)
STILL_S = (9.0, 8.0)


def esc(text: str) -> str:
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def font(size: int):
    for name in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def grid(src: Path, out: Path):
    im = Image.new("RGB", (1920, 1080), (16, 16, 16))
    d = ImageDraw.Draw(im)
    f = font(30)
    for i, (k, label) in enumerate(POSES):
        x, y = (i % 2) * 960, 60 + (i // 2) * 510
        p = Image.open(src / "poses" / f"h_{k}_rest.png").convert("RGB").resize((906, 510), Image.LANCZOS)
        im.paste(p, (x + 27, y))
        d.rectangle([x + 27, y, x + 27 + 420, y + 44], fill=(0, 0, 0))
        d.text((x + 37, y + 6), label, fill=(255, 255, 255), font=f)
    im.save(out)


def fit(src: Path, out: Path):
    s = Image.open(src).convert("RGB")
    k = min(1920 / s.width, 1020 / s.height)
    s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
    im = Image.new("RGB", (1920, 1080), (16, 16, 16))
    im.paste(s, ((1920 - s.width) // 2, 60))
    im.save(out)


def steps_of(src: Path, name: str):
    meta = json.loads((src / "path" / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])
    times = {lab: s0 for lab, s0, _ in meta["legs"]}
    times.update(meta["marks"])
    seq = [(times[k] + CLIP_OFFSET, text) for k, text in STEPS if k in times]
    seq.sort()
    return seq


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    tmp = out.parent / "_review_tmp"
    tmp.mkdir(exist_ok=True)
    grid(src, tmp / "grid.png")
    fit(src / "poses" / "sheet_poses.png", tmp / "sheet.png")
    inputs, parts = [], []
    caps = ["Dört dinlenme pozu (yan / yükseklik / mesafe): hangisi?",
            "Nişanda dört pozun resmi hemen hemen aynı (sol: dinlenme, orta: tabanca, sağ: tüfek)"]
    n = 0
    for img, cap, dur in ((tmp / "grid.png", caps[0], STILL_S[0]), (tmp / "sheet.png", caps[1], STILL_S[1])):
        inputs += ["-framerate", "60", "-loop", "1", "-t", f"{dur}", "-i", str(img),
                   "-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=48000:cl=stereo"]
        parts.append(f"[{n}:v]fps=60,format=yuv420p,setsar=1,"
                     f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=12[v{len(parts)}];"
                     f"[{n + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{len(parts)}];")
        n += 2
    for name, cap in CLIPS:
        seq = steps_of(src, name)
        t0, t1 = 1.2, seq[-1][0] + 1.8
        inputs += ["-i", str(src / "path" / f"{name}.mp4")]
        labels = ""
        for i, (ts, text) in enumerate(seq):
            te = seq[i + 1][0] if i + 1 < len(seq) else t1
            a, b = ts - t0, te - t0
            labels += (f",drawtext=fontfile='{FONT}':text='{esc(text)}':fontcolor=white:fontsize=44:"
                       f"box=1:boxcolor=black@0.6:boxborderw=12:x=(w-tw)/2:y=h-150:enable='between(t\\,{a:.2f}\\,{b:.2f})'")
        k = len(parts)
        parts.append(f"[{n}:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1,"
                     f"drawbox=x=0:y=0:w=iw:h=70:color=black@0.6:t=fill,"
                     f"drawtext=fontfile='{FONT}':text='{esc(cap)}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=16"
                     f"{labels}[v{k}];"
                     f"[{n}:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:"
                     f"channel_layouts=stereo[a{k}];")
        n += 1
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
