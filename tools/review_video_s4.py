"""Build the review video of port step S4 (docs/wildcard-port.md S4 item 7, 2026-11-27) from the clips of
tools/wc_s4_clips.py in reference/wildcard/s4/video/ (Holo Panel on) and video/nopanel/ (Holo Panel off, same
save, for the two comparisons). Cut points were checked on frames (no console in any part).
Output: reference/wildcard/s4/video/review/S4_review.mp4 (1920x1080, 60 fps, no sound)."""
import subprocess
from pathlib import Path

VID = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "s4" / "video"
NOP = VID / "nopanel"
OUT = VID / "review"
FONT = r"C\:/Windows/Fonts/arial.ttf"


def dt(text, x, y, size=34, enable=None):
    t = text.replace(":", r"\:").replace("'", "").replace(",", r"\,")
    en = f":enable='between(t,{enable[0]},{enable[1]})'" if enable else ""
    return (f"drawtext=fontfile='{FONT}':expansion=none:text='{t}':x={x}:y={y}:fontsize={size}:fontcolor=white:"
            f"box=1:boxcolor=black@0.6:boxborderw=8{en}")


def encode(args, out):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args, "-an", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "60", str(out)], check=True)


def single(name, src, ss, sec, title, notes=(), speed=1.0):
    """One clip, full frame, a title on top and timed notes at the bottom (times in output seconds)."""
    out = OUT / f"{name}.mp4"
    fc = "[0:v]scale=1920:1080,fps=60"
    if speed != 1.0:
        fc += f",setpts={1 / speed}*PTS"
    fc += "," + dt(title, 20, 30, 40)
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

# A. the device opened and closed twice (Tab at 0.7, 5.3, 8.0 and 12.7 s of this part)
parts.append(single("a_open", VID / "open.mp4", 1.0, 14.5, "Pip-Boy 2500 in the left hand: Tab opens and closes it, twice"))

# B. the size of the opened device with and without the Holo Panel
parts.append(pair("b_fov", VID / "open.mp4", NOP / "open.mp4", 1.0, 7.0,
                  "Opened device with and without the Holo Panel (same save, same spot)",
                  "Holo Panel on: Pip-Boy FOV 47 (SetFOV=1)", "Holo Panel off",
                  [(0.0, 7.0, "With the panel on, device and world behind it are drawn about 20 % larger. Keep or change?")]))

# C. the clock strip: set on opening, then one minute roll; the game clock stops while the menu is open
out = OUT / "c1_clock.mp4"
# times in output seconds (source frame n after 1.9 s is at n / 60 * 4): the strip shows at frame 19, rest
# until 22, the date from 23, the minute drum moves from 43 to 58
fc = ("[0:v]fps=60,crop=300:60:390:320,scale=1500:300:flags=lanczos,pad=1920:1080:210:390:black,setpts=4.0*PTS,"
      + dt("Clock strip at opening, zoomed 5x, quarter speed", 20, 30, 40)
      + "," + dt("drums at rest: 00 JAN 0000 0000 (4 frames)", 20, 860, 32, (0.0, 1.53))
      + "," + dt("set to the game time: 20 OCT 2281 0933", 20, 860, 32, (1.53, 2.87))
      + "," + dt("minute drum rolls 3 -> 4 (0934)", 20, 860, 32, (2.87, 4.6)))
encode(["-ss", "1.9", "-t", "1.15", "-i", str(VID / "clock.mp4"), "-vf", fc], out)
parts.append(out)
parts.append(single("c2_clock", VID / "clock.mp4", 1.0, 6.0,
                    "Clock strip at normal speed (top left of the device)",
                    [(0.0, 6.0, "The game clock stops while the Pip-Boy is open, so it rolls once and then stands")]))

# D. the leather glove fault (known; waits for the heavy lane)
parts.append(single("d_leather", VID / "leather.mp4", 1.0, 8.0,
                    "Leather Armor: the left glove is blown up while the device is open",
                    [(0.0, 8.0, "Known fault (MODLOG 2026-11-27): 27 armors use this glove; the fix waits for a heavy-lane choice")]))

# E. third person, the three forearms (character faces the camera: the left forearm is on screen right)
out = OUT / "e_forearms.mp4"
crop = "crop=426:640:601:360,scale=640:960,fps=60,tpad=stop_mode=clone:stop_duration=2.4"
fc = (f"[0:v]{crop}[a];[1:v]{crop}[b];[2:v]{crop}[c];[a][b][c]hstack=inputs=3,pad=1920:1080:0:120:black,"
      + dt("Third person: no wrist device on the left forearm (screen right)", 20, 30, 40)
      + "," + dt("Leather Armor", 20, 1030, 30) + "," + dt("Vault 21 Jumpsuit", 660, 1030, 30)
      + "," + dt("Metal Armor", 1300, 1030, 30) + "[v]")
encode(["-ss", "0.3", "-t", "2.6", "-i", str(VID / "forearms.mp4"), "-ss", "11.0", "-t", "2.6", "-i",
        str(VID / "forearms.mp4"), "-ss", "24.0", "-t", "2.6", "-i", str(VID / "forearms.mp4"),
        "-filter_complex", fc, "-map", "[v]"], out)
parts.append(out)

# F. power armor: the holo panel, then back to the device
parts.append(single("f1_pa", VID / "pa2.mp4", 11.0, 8.5, "T-45d power armor on: Tab opens the Holo Panel instead of the device"))
parts.append(single("f2_pa", VID / "pa2.mp4", 30.5, 8.5, "Vault 21 Jumpsuit put on (console): Tab opens the device again"))
parts.append(single("f3_pa", VID / "pa.mp4", 30.5, 6.5, "First take of the same swap: the panel again with the jumpsuit on",
                    [(0.0, 6.5, "The T-45d stayed worn under the jumpsuit. 1 of 4 console swaps; not seen again")]))

# G. the light, the same hold with and without the Holo Panel
parts.append(pair("g_light", VID / "light.mp4", NOP / "light.mp4", 0.0, 11.5,
                  "Pip-Boy light at night: Tab held 1 s at 3 s (on) and at 8 s (off)",
                  "Holo Panel on: nothing happens", "Holo Panel off: the light turns on, then off",
                  [(0.0, 11.5, "With the panel on, no Tab hold turned the light on (8 tries); the console can turn it on")]))

lst = OUT / "list.txt"
lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(OUT / "S4_review.mp4")], check=True)
print(OUT / "S4_review.mp4")
