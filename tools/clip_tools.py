"""Cut a raw take into a clip and make a contact sheet (MODLOG "Reference capture list").

Usage (PYTHONPATH must contain D:\\Projects\\universal-modder):
    python tools/clip_tools.py cut <raw_base> <out.mp4> <start_s> <end_s>
        raw take of `capture_clip.py rec` (<raw_base>.mkv, .audio.raw, .json) -> constant 60 fps mp4 of
        start_s to end_s, with the game-only audio (offset from the .json). A frame the capture missed
        becomes a repeat of the one before, as in `fnv_drive.py finish`.
    python tools/clip_tools.py sheet <video> <out.png> [--every 1.0] [--cols 6] [--width 320]
        one frame every <every> seconds, each labelled with its time in the video, in a grid.
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from um.win import ffmpeg_win


def cmd_cut(a):
    base = a.raw_base
    meta = json.loads(Path(base + ".json").read_text(encoding="utf-8"))
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", "-i", base + ".mkv",
                    "-f", meta.get("format", "f32le"), "-ar", str(meta.get("rate", 48000)),
                    "-ac", str(meta.get("channels", 2)), "-ss", f"{meta.get('audio_offset_s', 0.0):.3f}",
                    "-i", base + ".audio.raw", "-map", "0:v", "-map", "1:a", "-vf", "fps=60",
                    "-ss", f"{a.start:.3f}", "-to", f"{a.end:.3f}",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    print(a.out)


def cmd_sheet(a):
    with tempfile.TemporaryDirectory() as td:
        n = max(1, round(60 * a.every))   # the clips are constant 60 fps: frames 0, n, 2n, ...
        subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-i", a.video, "-vf",
                        f"select=not(mod(n\\,{n})),scale={a.width}:-2", "-fps_mode", "vfr",
                        str(Path(td) / "f%05d.png")], check=True)
        files = sorted(Path(td).glob("f*.png"))
        ims = [Image.open(p).convert("RGB") for p in files]
    if not ims:
        raise SystemExit("no frames")
    w, h = ims[0].size
    rows = (len(ims) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (a.cols * w, rows * (h + 16)), "white")
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % a.cols) * w, (i // a.cols) * (h + 16)
        sheet.paste(im, (x, y + 16))
        d.text((x + 4, y + 2), f"{i * a.every:.1f} s", fill="black")
    sheet.save(a.out)
    print(a.out, f"{len(ims)} frames")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut")
    c.add_argument("raw_base")
    c.add_argument("out")
    c.add_argument("start", type=float)
    c.add_argument("end", type=float)
    s = sub.add_parser("sheet")
    s.add_argument("video")
    s.add_argument("out")
    s.add_argument("--every", type=float, default=1.0)
    s.add_argument("--cols", type=int, default=6)
    s.add_argument("--width", type=int, default=320)
    a = p.parse_args()
    (cmd_cut if a.cmd == "cut" else cmd_sheet)(a)


if __name__ == "__main__":
    main()
