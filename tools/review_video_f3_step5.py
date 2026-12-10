r"""F3 step 5b, item 3: review video of fights E, F, G and H, cut from the step 5 recordings.

    python tools/review_video_f3_step5.py <step5 dir> <out.mp4>

<step5 dir> is reference/wildcard/f3/step5 (fight6.mp4 = E, fight7.mp4 = F, fight8.mp4 = G, H/fight9_H.mp4 = H).
Cut points were read from contact sheets of the recordings (2026-12-02); the facts in the captions come from
each fight's squad-summary.txt. Captions are in Turkish, for the user. ffmpeg must be on PATH.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

FONT = "C\\:/Windows/Fonts/arial.ttf"
# (file, start, end, caption line 1, caption line 2)
SEGMENTS = [
    ("fight6.mp4", 0.0, 26.0, "E: haydut grubu yaklaşıyor, iki NCR askeri oyuncunun yanında",
     "Günlük: bayrak rolü 2,5 sn verildi, bayrak adamı 1500 birimin içine girmedi"),
    ("fight7.mp4", 0.0, 16.0, "F: kertenkeleler oyuncuya saldırıyor",
     "30. sn'de hepsinin canı düşürüldü (konsol)"),
    ("fight7.mp4", 38.0, 64.0, "F: canı düşük kertenkeleler yine de yaklaşıyor",
     "Günlük: 'geri çekil' rolü 5 adama da verildi (yaklaşık 43. ve 82. sn)"),
    ("fight7.mp4", 74.0, 90.0, "F: sonunda kertenkeleler çekiliyor",
     "Günlük: 5 adam 2000 ile 5000 birim yürüdü"),
    ("fight8.mp4", 58.0, 84.0, "G: 60. sn'de dört haydudun canı düşürüldü, NCR askerleri oturuyor",
     "Günlük: 16,6 sn'lik çatışma, iki grup bayrak rolü aldı, yürüyen bayrak yok. Ekranda neredeyse görünmüyor"),
    ("H/fight9_H.mp4", 0.0, 13.0, "H: iki adam ilerliyor, sonra konsol (iki geç adam geliyor)", ""),
    ("H/fight9_H.mp4", 13.0, 36.0, "H: dört adam, 14,6. sn'den bayrak rolü; toz ve duman",
     "Günlük: yürüyen bayrak yok. 36. sn'de oyun çöktü (lamba 000A6763, kayıt defterinde)"),
]


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    work = Path(tempfile.mkdtemp(prefix="f3review_"))
    inputs, parts = [], []
    files = sorted({s[0] for s in SEGMENTS})
    for f in files:
        inputs += ["-i", str(src / f)]
    for k, (f, t0, t1, cap1, cap2) in enumerate(SEGMENTS):
        i = files.index(f)
        boxh = 110 if cap2 else 70
        # Captions go through UTF-8 text files: no quoting problems, no code page problems.
        (work / f"c{k}a.txt").write_text(cap1, encoding="utf-8")
        draw = (f"drawbox=x=0:y=0:w=iw:h={boxh}:color=black@0.6:t=fill,"
                f"drawtext=fontfile='{FONT}':textfile='{(work / f'c{k}a.txt').as_posix().replace(':', chr(92) + ':')}':"
                f"fontcolor=white:fontsize=34:x=(w-tw)/2:y=14")
        if cap2:
            (work / f"c{k}b.txt").write_text(cap2, encoding="utf-8")
            draw += (f",drawtext=fontfile='{FONT}':textfile='{(work / f'c{k}b.txt').as_posix().replace(':', chr(92) + ':')}':"
                     f"fontcolor=white:fontsize=26:x=(w-tw)/2:y=66")
        parts.append(
            f"[{i}:v]trim={t0}:{t1},setpts=PTS-STARTPTS,{draw}[v{k}];"
            f"[{i}:a]atrim={t0}:{t1},asetpts=PTS-STARTPTS[a{k}];")
    chain = "".join(f"[v{k}][a{k}]" for k in range(len(SEGMENTS)))
    graph = "".join(parts) + f"{chain}concat=n={len(SEGMENTS)}:v=1:a=1[v][a]"
    script = work / "graph.txt"
    script.write_text(graph, encoding="utf-8")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-/filter_complex", str(script),
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)],
                   check=True)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
