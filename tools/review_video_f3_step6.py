r"""F3 step 6, item 10: review video of fight M1.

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
    ("fight10.mp4", 0.0, 12.0, "M1: dort haydut birakildi, oyuncu tgm ile duruyor",
     "5. sn: ekranin sol ustunde 'They are moving to flank you.' (gunluk: 574.0 s, 'shown')"),
    ("fight10.mp4", 76.0, 92.0, "M1: ikinci kanat uyarisi",
     "Gunluk: 652.8 s, ayni grup yeniden kanat basladi (ilkten 78 sn sonra)"),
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
