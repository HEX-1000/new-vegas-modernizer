r"""F3 step 6b, item 3: review video of M1's notice and M2's flee.

    python tools/review_video_f3_step6b.py <step6 dir> <step6b dir> <out.mp4>

<step6 dir> has fight10.mp4 (M1) and fight6.mp4 (M2); <step6b dir> has m2-ring.csv (tools/f3_m2_ring.py).
M2's segments are cropped x 720..1680, y 300..840, scaled 2x, with a magenta ring on the fleeing man.
Captions are Turkish, for the user, and go through UTF-8 text files. ffmpeg must be on PATH.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

FONT = "C\\:/Windows/Fonts/arial.ttf"
W, H, FPS = 1920, 1080, 60

M1 = [
    ("fight10.mp4", 0.0, 12.0, "M1: dört çeteci bırakıldı; oyuncu tgm (ölümsüzlük) ile duruyor",
     [(0, 12, "5. sn: sol üstte 'They are moving to flank you.' (günlük: 574,0 s, gösterildi)")]),
    ("fight10.mp4", 76.0, 92.0, "M1: ikinci kanat uyarısı",
     [(0, 16, "Günlük: 652,8 s; aynı grup yeniden yandan dolaşmaya başladı (ilkinden 78 sn sonra)")]),
]
M2 = [
    (2.0, 24.0, "M2: dört çeteci; karşılarında oyuncu (tgm, ateş etmiyor) ve iki NCR askeri", [
        (2.0, 4.1, "Pembe halka kaçan çeteciyi gösterecek. Az önce vuruldu; şimdi karakterin arkasında."),
        (4.1, 8.5, "Oyun onu tarttı: kendi tarafının gücü karşı tarafın 0,21'i; eşiği 0,29. Oran eşiğin altında."),
        (8.5, 10.5, "Grubu 'geri çekil' stratejisine geçti."),
        (10.5, 12.5, "Hedefi artık 'kaç'."),
        (12.5, 16.0, "Askerlerden uzağa, sağa koşuyor."),
        (16.0, 20.9, "Yanan varilin yanındaki masada çömeliyor (oyuncudan yaklaşık 20 m)."),
        (20.9, 24.0, "Sağdaki binanın arkasına koşuyor; orada 34 sn saklanıyor (görüntüde değil)."),
    ]),
    (76.0, 96.0, "M2, 52 sn sonra: aynı çeteci geri geliyor", [
        (76.0, 84.0, "Saklandığı yerden çıktı; grubu dağılmıştı, tek başına arıyor ve aynı masaya dönüyor."),
        (84.0, 88.3, "Bir asker dinamit atıyor."),
        (88.3, 90.8, "Patlama sağında."),
        (90.8, 93.7, "İkinci patlama tam yanında; yaralanıyor."),
        (93.7, 95.2, "Yeniden 'kaç' hedefi (oran 0,015; eşik 0,60). Bir asker üstüne koşuyor."),
        (95.2, 96.0, "Yakın dövüşte ölüyor."),
    ]),
]
END = [
    "M1'de oran neden hep 100 kaldı: oyun bir adamı yalnızca biri onu vurduktan sonraki 120 sn içinde tartıyor.",
    "M1'de canları konsolla düşürdük, kimse ateş etmedi.",
    "Kaçan çetecinin oranı: vurulunca 0,21, kaçarken 0,017 ile 0,064 arası; eşiği 0,29.",
    "Oranı eşiğinin altına inen adam geri çekilir.",
]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def tf(work, name, text):
    p = work / name
    p.write_text(text, encoding="utf-8")
    return p.as_posix().replace(":", "\\:")


def draw(work, tag, cap1, timed, rel0):
    """drawbox + a fixed first line + a second line per time window (times relative to the segment)."""
    s = (f"drawbox=x=0:y=0:w=iw:h=110:color=black@0.6:t=fill,"
         f"drawtext=fontfile='{FONT}':textfile='{tf(work, tag + 'a.txt', cap1)}':"
         f"fontcolor=white:fontsize=34:x=(w-tw)/2:y=14")
    for j, (a, b, text) in enumerate(timed):
        s += (f",drawtext=fontfile='{FONT}':textfile='{tf(work, f'{tag}b{j}.txt', text)}':"
              f"fontcolor=white:fontsize=26:x=(w-tw)/2:y=66:enable='between(t,{a - rel0:.3f},{b - rel0:.3f})'")
    return s


def run(cmd, stdin=None):
    subprocess.run(cmd, check=True, input=stdin)


def main():
    s6, s6b, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    work = Path(tempfile.mkdtemp(prefix="f3review6b_"))
    rows = [(float(r["video_t"]), int(r["shown"]), float(r["x"]), float(r["y"]), float(r["r"]))
            for r in csv.DictReader(open(s6b / "m2-ring.csv"))]
    parts = []
    for k, (f, t0, t1, cap1, timed) in enumerate(M1):
        o = work / f"p{k}.mp4"
        vf = draw(work, f"m1_{k}", cap1, timed, 0)
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0),
             "-i", str(s6 / f), "-vf", vf, *ENC, str(o)])
        parts.append(o)
    for k, (t0, t1, cap1, timed) in enumerate(M2):
        o = work / f"p{len(parts)}.mp4"
        vf = ("[0:v]crop=960:540:720:300,scale=1920:1080[b];[b][1:v]overlay=shortest=1[o];[o]"
              + draw(work, f"m2_{k}", cap1, timed, t0))
        seg = [r for r in rows if t0 - 1e-6 <= r[0] < t1 - 1e-6]
        n = round((t1 - t0) * FPS)
        proc = subprocess.Popen(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0),
             "-i", str(s6 / "fight6.mp4"), "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-filter_complex", vf, *ENC, str(o)], stdin=subprocess.PIPE)
        blank = bytes(W * H * 4)
        for i in range(n):
            r = seg[min(i, len(seg) - 1)] if seg else None
            if r and r[1] == 1:
                im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                x, y, rr = 2 * (r[2] - 720), 2 * (r[3] - 300), 2 * r[4]
                ImageDraw.Draw(im).ellipse([x - rr, y - 2 * rr, x + rr, y + 2 * rr],
                                           outline=(255, 0, 255, 255), width=5)
                proc.stdin.write(im.tobytes())
            else:
                proc.stdin.write(blank)
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("ffmpeg failed on M2 segment %d" % k)
        parts.append(o)
    # End card, 8 s, black, silent audio.
    o = work / f"p{len(parts)}.mp4"
    vf = ""
    for j, line in enumerate(END):
        vf += (("," if j else "") + f"drawtext=fontfile='{FONT}':textfile='{tf(work, f'end{j}.txt', line)}':"
               f"fontcolor=white:fontsize=30:x=(w-tw)/2:y={380 + 80 * j}")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d=8",
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "8", "-vf", vf, *ENC, str(o)])
    parts.append(o)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-c", "copy", "-movflags", "+faststart", str(out)])
    print(out)


if __name__ == "__main__":
    sys.exit(main())
