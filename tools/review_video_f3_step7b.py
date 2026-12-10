r"""F3 step 7b, item 9: review video of R1 (nobody fled), R2 (weighing on sight, then hurt men give way) and R3 (one man).

    python tools/review_video_f3_step7b.py <step7b dir> <out.mp4>

<step7b dir> has r1/fight8.mp4, r2/fight10.mp4, r3-1/fight11.mp4. Video times come from each fight's squad.csv
through the clock lines (video t = log t - t0; t0 0 within 0.1 s, see the plan's step 7 item 6). Captions are
Turkish, for the user, in UTF-8 text files. ffmpeg must be on PATH.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

FONT = "C\\:/Windows/Fonts/arial.ttf"
W, H, FPS = 1920, 1080, 60

SEG = [
    ("r1/fight8.mp4", 0.0, 22.0, "R1: dört çeteci; oyuncu ölümsüz (tgm)", [
        (0, 22, "Hiçbir adamın oranı 100'ün altına inmedi; kimse kaçmadı. Dördü de yaklaşık 20 sn'de öldü.")]),
    ("r2/fight10.mp4", 30.0, 72.0, "R2: dört çeteci; 31. sn'den itibaren canları konsolla düşürülüyor", [
        (0, 0.7, "Gördüğü anda tartma: dört adamda da oran 1,12 (güç eşit). Kimse geri çekilmiyor."),
        (0.7, 8.5, "30,7 sn: konsolla can düşürme başlıyor (dört adam, ekranda konsol); oyun adamları 7 sn aralıkla tartıyor."),
        (8.5, 12.3, "Oran düşüyor: soldaki adamda 0,28 (eşiği 0,62). Eşiğin altı."),
        (12.3, 17.8, "10,3 sn sonra (40,3 sn): ilk adam 'kaç' hedefinde."),
        (17.8, 25.0, "17,8 ve 18,8 sn sonra (47,8 ve 48,8 sn): diğer iki adam da 'kaç' hedefinde."),
        (25.0, 42.0, "Adamlar uzaktan kaçıyor; dördüncünün eşiği 'hiç kaçmaz' (oran 0,06'ya indi, kaçmadı).")]),
    ("r3-1/fight11.mp4", 0.0, 22.0, "R3: tek çeteci", [
        (0, 1.0, "Oyunun tartması: oran 0,17, eşiği 0,74. Oran eşiğin çok altında."),
        (1.0, 17.5, "1. sn'den 17. sn'ye kadar 'kaç' hedefinde: adam ilk vuruşu beklemeden kaçıyor."),
        (17.5, 22, "17,5. sn'den sonra hedefi 'kaç' olmaktan çıktı.")]),
]
END = [
    "R1: kimse kaçmadı, o yüzden 'kaçan adam hatırlanır' ayarı bu kayıtta denenmedi.",
    "R2: gördüğü anda tartma, can düşmeden kimseyi kaçırmadı; can düşünce üç adam kaçtı.",
    "R3: tek adam, henüz vurulmadan oran 0,17 ile kaçtı (beklenen 0,3 ile 0,4).",
    "Sorular sohbette: kaçan adam, ilk atıştan önce geri çekilme, saçma bir şey.",
]
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def tf(work, name, text):
    p = work / name
    p.write_text(text, encoding="utf-8")
    return p.as_posix().replace(":", "\\:")


def main():
    base, out = Path(sys.argv[1]), Path(sys.argv[2])
    work = Path(tempfile.mkdtemp(prefix="f3review7b_"))
    parts = []
    for k, (f, t0, t1, cap1, timed) in enumerate(SEG):
        vf = (f"drawbox=x=0:y=0:w=iw:h=110:color=black@0.6:t=fill,"
              f"drawtext=fontfile='{FONT}':textfile='{tf(work, f'a{k}.txt', cap1)}':"
              f"fontcolor=white:fontsize=34:x=(w-tw)/2:y=14")
        for j, (a, b, text) in enumerate(timed):
            vf += (f",drawtext=fontfile='{FONT}':textfile='{tf(work, f'b{k}_{j}.txt', text)}':"
                   f"fontcolor=white:fontsize=26:x=(w-tw)/2:y=66:enable='between(t,{a:.3f},{b:.3f})'")
        o = work / f"p{k}.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0),
                        "-i", str(base / f), "-vf", vf, *ENC, str(o)], check=True)
        parts.append(o)
    vf = ""
    for j, line in enumerate(END):
        vf += (("," if j else "") + f"drawtext=fontfile='{FONT}':textfile='{tf(work, f'end{j}.txt', line)}':"
               f"fontcolor=white:fontsize=30:x=(w-tw)/2:y={380 + 80 * j}")
    o = work / f"p{len(parts)}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"color=black:s={W}x{H}:r={FPS}:d=8", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-t", "8", "-vf", vf, *ENC, str(o)], check=True)
    parts.append(o)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                    str(lst), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
