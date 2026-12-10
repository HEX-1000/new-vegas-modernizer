"""Build the short review video of S4 way A (docs/wildcard-port.md S4; MODLOG 2026-11-27 afternoon): the Holo
Panel off and fPipboy1stPersonFOV=47.0 in the copy's falloutcustom.ini. Clips by tools/wc_s4_clips.py in
reference/wildcard/s4/wayA/video/ (open, clock, light, paA, after_pa/open), compared with the panel-on clip of
item 7 (reference/wildcard/s4/video/open.mp4). Cut points were checked on frames (no console in any part).
Output: reference/wildcard/s4/wayA/video/review/S4_wayA.mp4 (1920x1080, 60 fps, no sound)."""
import subprocess
from pathlib import Path

S4 = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "s4"
WA = S4 / "wayA" / "video"
OUT = WA / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"


def dt(text, x, y, size=34, enable=None):
    t = text.replace(":", r"\:").replace("'", "").replace(",", r"\,")
    en = f":enable='between(t,{enable[0]},{enable[1]})'" if enable else ""
    return (f"drawtext=fontfile='{FONT}':expansion=none:text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:"
            f"box=1:boxcolor=black@0.6:boxborderw=8{en}")


def encode(args, out):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)


def single(name, src, ss, sec, title, notes=()):
    """One clip, full frame, a title on top and timed notes at the bottom (times in output seconds)."""
    out = OUT / f"{name}.mp4"
    fc = "[0:v]scale=1920:1080,fps=60," + dt(title, 20, 30, 40)
    for a, b, text in notes:
        fc += "," + dt(text, 20, 980, 34, (a, b))
    encode(["-ss", str(ss), "-t", str(sec), "-i", str(src), "-vf", fc], out)
    return out


def pair(name, left, right, ss, sec, title, lab_l, lab_r, notes=()):
    """Two clips side by side at half size, the same start time in both."""
    out = OUT / f"{name}.mp4"
    fc = ("[0:v]scale=960:540,fps=60[l];[1:v]scale=960:540,fps=60[r];[l][r]hstack=inputs=2,pad=1920:1080:0:270:black,"
          + dt(title, 20, 30, 40) + "," + dt(lab_l, 20, 200, 32) + "," + dt(lab_r, 980, 200, 32))
    for a, b, text in notes:
        fc += "," + dt(text, 20, 860, 32, (a, b))
    encode(["-ss", str(ss), "-t", str(sec), "-i", str(left), "-ss", str(ss), "-t", str(sec), "-i", str(right),
            "-filter_complex", fc + "[v]", "-map", "[v]"], out)
    return out


OUT.mkdir(parents=True, exist_ok=True)
parts = []

# A. the opened device: item 7's panel-on clip against way A (same save, same spot; Tab at 0.67 and 5.3 s)
parts.append(pair("a_size", S4 / "video" / "open.mp4", WA / "open.mp4", 1.0, 7.5,
                  "Opened device: Holo Panel on (earlier) and way A (same save, same spot)",
                  "Holo Panel on: FOV 47 set by its script", "Way A: panel off, FOV 47 in falloutcustom.ini",
                  [(0.0, 7.5, "Console: fPipboy1stPersonFOV reads 47. The device is drawn at the same size")]))

# B. the clock strip, zoomed, normal speed (strip at x 400 to 680, y 325 to 375 in the 1920x1080 clip)
out = OUT / "b_clock.mp4"
fc = ("[0:v]fps=60,crop=280:50:400:325,scale=1400:250:flags=lanczos,pad=1920:1080:260:415:black,"
      + dt("Clock strip at opening, zoomed 5x, normal speed", 20, 30, 40)
      + "," + dt("20 OCT 2281 0933, readable as before", 20, 860, 32))
encode(["-ss", "1.9", "-t", "4.0", "-i", str(WA / "clock.mp4"), "-vf", fc], out)
parts.append(out)

# C. the light at night in the jumpsuit (holds at 3.2 and 8.4 s)
parts.append(single("c_light", WA / "light.mp4", 0.0, 11.5,
                    "Pip-Boy light at night (way A): Tab held 1 s at 3 s (on) and at 8 s (off)",
                    [(0.0, 11.5, "Console read after each hold: 0 -> 1 -> 0")]))

# D. T-45d: the device in the gauntlet (console part before 10.5 s cut away)
parts.append(single("d_pa_open", WA / "paA.mp4", 10.5, 8.5,
                    "T-45d power armor on: Tab opens the device in the gauntlet",
                    [(0.0, 8.5, "Without the Holo Panel there is no panel in power armor; the screen stays readable")]))

# E. T-45d: the light on, then (after the cut console read) off
parts.append(single("e1_pa_light", WA / "paA.mp4", 19.0, 6.5, "T-45d at night: Tab held 1 s, the light turns on"))
parts.append(single("e2_pa_light", WA / "paA.mp4", 31.0, 7.0, "T-45d: Tab held 1 s again, the light turns off",
                    [(0.0, 7.0, "Console read after each hold: 1, then 0")]))

# F. back to the jumpsuit (recorded right after paA, which ended before its last opening)
parts.append(single("f_back", WA / "after_pa" / "open.mp4", 1.0, 7.5,
                    "Vault 21 Jumpsuit on again: the device in the hand",
                    [(0.0, 7.5, "T-45d GetEquipped 0 after the swap (console)")]))

lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "S4_wayA.mp4")], check=True)
print(OUT / "S4_wayA.mp4")
