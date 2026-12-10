r"""P4, the shake's try: the user's review video (docs/feature-plan.md, P4, "The shake's try", item 9).

    python tools/review_video_p4shake.py <shake dir> <out.mp4>

<shake dir> is reference/wildcard/p4/shake with the folders A (the copy as it was: the list's Subtle Camera
Shake), B (Dynamic Camera Shake) and C (both off), each holding the clips of tools/wc_p4_shake.py. The video:
the hit, the run and the third-person rest as a 2x2 grid (A, B, C and a caption panel), B's largest kick again at
a quarter of the speed, and C's two console shakes side by side for the scale. The game's sound is B's in the grid
parts. Captions are in Turkish, for the user. ffmpeg must be on PATH.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
HW, HH = 960, 540


def font(size: int):
    for name in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def panel(path: Path, title: str, lines: list[str], size=(HW, HH)):
    """A caption picture: black, a title and lines of text."""
    im = Image.new("RGB", size, (16, 16, 16))
    d = ImageDraw.Draw(im)
    d.text((30, 24), title, font=font(40), fill=(255, 210, 90))
    y = 90
    for ln in lines:
        d.text((30, y), ln, font=font(28), fill=(235, 235, 235))
        y += 40
    im.save(path)


def label(path: Path, text: str, w: int, h: int = 50):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 160))
    ImageDraw.Draw(im).text((14, 8), text, font=font(30), fill=(255, 255, 255, 255))
    im.save(path)


def run(args: list[str]):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {' '.join(args)}")


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60",
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def grid(tmp: Path, out: Path, clip: str, start: float, dur: float, title: str, lines: list[str]):
    """A, B, C of one clip and a caption panel; B's sound."""
    cap = tmp / f"{out.stem}_cap.png"
    panel(cap, title, lines)
    labels = []
    for s in "ABC":
        lp = tmp / f"{out.stem}_{s}.png"
        label(lp, {"A": "A: Subtle Camera Shake (liste)", "B": "B: Dynamic Camera Shake",
                   "C": "C: ikisi de kapalı"}[s], HW)
        labels.append(lp)
    ins = []
    for s in "ABC":
        ins += ["-ss", f"{start}", "-t", f"{dur}", "-i", str(root / s / f"{clip}.mp4")]
    ins += ["-loop", "1", "-t", f"{dur}", "-i", str(cap)]
    for lp in labels:
        ins += ["-loop", "1", "-t", f"{dur}", "-i", str(lp)]
    fc = (f"[0:v]scale={HW}:{HH},setpts=PTS-STARTPTS[a0];[1:v]scale={HW}:{HH},setpts=PTS-STARTPTS[b0];"
          f"[2:v]scale={HW}:{HH},setpts=PTS-STARTPTS[c0];"
          "[a0][4:v]overlay=0:0[a];[b0][5:v]overlay=0:0[b];[c0][6:v]overlay=0:0[c];"
          "[3:v]format=yuv420p[p];"
          "[a][b][c][p]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[v];"
          "[1:a]asetpts=PTS-STARTPTS[aud]")
    run(ins + ["-filter_complex", fc, "-map", "[v]", "-map", "[aud]", "-t", f"{dur}"] + ENC + [str(out)])


def slow(tmp: Path, out: Path, src: Path, start: float, dur: float, factor: float, text: str):
    lp = tmp / f"{out.stem}_lab.png"
    label(lp, text, W, 56)
    run(["-ss", f"{start}", "-t", f"{dur}", "-i", str(src), "-loop", "1", "-i", str(lp),
         "-f", "lavfi", "-t", f"{dur * factor}", "-i", "anullsrc=r=48000:cl=stereo",
         "-filter_complex", f"[0:v]setpts={factor}*(PTS-STARTPTS)[s];[s][1:v]overlay=0:{H - 56}:shortest=1[v]",
         "-map", "[v]", "-map", "2:a", "-t", f"{dur * factor}"] + ENC + [str(out)])


def pair(tmp: Path, out: Path, left: Path, right: Path, dur: float, ltext: str, rtext: str, title: str,
         lines: list[str]):
    cap = tmp / f"{out.stem}_cap.png"
    panel(cap, title, lines, size=(W, HH))
    ll, rl = tmp / f"{out.stem}_l.png", tmp / f"{out.stem}_r.png"
    label(ll, ltext, HW)
    label(rl, rtext, HW)
    run(["-t", f"{dur}", "-i", str(left), "-t", f"{dur}", "-i", str(right), "-loop", "1", "-t", f"{dur}", "-i",
         str(cap), "-loop", "1", "-t", f"{dur}", "-i", str(ll), "-loop", "1", "-t", f"{dur}", "-i", str(rl),
         "-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=48000:cl=stereo",
         "-filter_complex",
         f"[0:v]scale={HW}:{HH}[l0];[1:v]scale={HW}:{HH}[r0];[l0][3:v]overlay=0:0[l];[r0][4:v]overlay=0:0[r];"
         "[l][r]hstack[top];[2:v]format=yuv420p[p];[top][p]vstack[v]",
         "-map", "[v]", "-map", "5:a", "-t", f"{dur}"] + ENC + [str(out)])


def title_card(tmp: Path, out: Path, dur: float, title: str, lines: list[str]):
    cap = tmp / "title.png"
    panel(cap, title, lines, size=(W, H))
    run(["-loop", "1", "-t", f"{dur}", "-i", str(cap), "-f", "lavfi", "-t", f"{dur}", "-i",
         "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-t", f"{dur}"] + ENC + [str(out)])


def main():
    global root
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    tmp = root / "_review_tmp"
    tmp.mkdir(exist_ok=True)
    parts = []

    p = tmp / "p0.mp4"
    title_card(tmp, p, 6.0, "Kamera sarsıntısı denemesi (P4), 2026-11-30", [
        "A: kopyanın bugünkü hali, listenin Subtle Camera Shake modu (krCamShake.esp) açık.",
        "B: krCamShake.esp kapalı, Dynamic Camera Shake açık.",
        "C: ikisi de kapalı (taban).",
        "Hepsi aynı yerde, öğlen, tanrı kipinde, 9mm tabancayla.",
        "Sıra: vurulma, B'nin en büyük sıçraması yavaş, koşu, duruş, ölçek denemesi."])
    parts.append(p)

    p = tmp / "p1.mp4"
    grid(tmp, p, "e_hit3", 0.0, 12.0, "1. Vurulma (12 s)", [
        "Bir Powder Ganger 600 birimden ateş ediyor.",
        "Ses B'nin klibinden.",
        "Ölçü (resmin dikey sıçraması, en çok):",
        "A 2,7 px, B 24 px, C 0 px.",
        "B'de 4,9. saniyede tek bir isabet var."])
    parts.append(p)

    p = tmp / "p2.mp4"
    slow(tmp, p, root / "B" / "e_hit3.mp4", 4.4, 1.2, 4.0,
         "B, 4,4-5,6 s, 1/4 hız: resim 16 px yukarı sıçrıyor, 0,3 s içinde yerine dönüyor")
    parts.append(p)

    p = tmp / "p3.mp4"
    grid(tmp, p, "d_run3", 0.3, 4.2, "2. Koşu (4 s)", [
        "W basılı, oyunun koşusu.",
        "Ölçüde A, B ve C arasında fark yok:",
        "koşunun kendi hareketi sarsıntıdan büyük.",
        "B'nin koşudaki gücü (0,019) duran resimde",
        "en çok 1,4 px oynatıyor (bkz. 4)."])
    parts.append(p)

    p = tmp / "p4.mp4"
    grid(tmp, p, "a_rest3", 0.0, 5.0, "3. Duruş, üçüncü şahıs (5 s)", [
        "Silah kılıfında, girdi yok.",
        "Resmin ortalama konumdan en büyük kayması:",
        "A 0,36 px, B 0,22 px, C 0,004 px.",
        "Nişanda ve birinci şahısta da 0,5 px altı.",
        "Yani durunca sarsıntı gözle görülmüyor."])
    parts.append(p)

    p = tmp / "p5.mp4"
    pair(tmp, p, root / "C" / "f_cs002.mp4", root / "C" / "f_cs05.mp4", 5.0,
         "CamShakeNHUD 0,02 (konsoldan)", "CamShakeNHUD 0,5 (konsoldan)",
         "4. Ölçek: aynı sarsıntı komutu, iki güç (C'de, mod yokken)", [
             "Sol: B'nin koşudaki gücü kadar. Resim en çok 1,4 px oynuyor.",
             "Sağ: B'nin vurulma eki kadar (500 x 0,001). Resim 79 px'e kadar sallanıyor.",
             "Sarsıntı NVCombat'ın kamerasıyla birlikte çalışıyor."])
    parts.append(p)

    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{q.resolve().as_posix()}'\n" for q in parts), encoding="utf-8")
    run(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    print(out)


if __name__ == "__main__":
    main()
