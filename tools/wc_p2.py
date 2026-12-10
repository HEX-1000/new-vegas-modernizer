"""Takes for P2 (plugin version 11, M3, the turn toward travel; docs/feature-plan.md, "P2", "Test") in the FNV
Wild Card copy.

    python tools/wc_p2.py --mo2 <instance dir> take <name> [<name> ...] --out <dir> [--rec 0]
    python tools/wc_p2.py --mo2 <instance dir> con <out.txt> "<command>" [...]

PYTHONPATH must contain D:\\Projects\\universal-modder and this folder. The game runs the copy profile with
`[Turn] bEnable = 1`, `[Debug] bLog = 1` and `bLogMove = 1`, and a save is loaded.

Each take starts on S3's street spot (tools/wc_s3.py: Goodsprings main street, x -71850, y 2230), third
person, the view turned to heading 90 (east) by `view_yaw` (with M3 the mouse turns the view, not the body),
then a 0.6 s W tap brings the body to the view and `setpos` puts the player back. Names ending in -H are
holstered, -P with the 9mm Pistol drawn (added and equipped once by `take`). Keys of the list: W runs ("always
run" on), Caps Lock walks, Left Shift is Enhanced Movement's sprint, Left Ctrl sneaks (toggle), Space jumps,
F the view, R ready/holster, Tab the Pip-Boy, Right Ctrl the console.

Takes (item of P2's test):
  first-H  item 2: stand, then W, D, S, A for 2 s each, 2 s standing between.
  x-H      evidence: a 20 degree mouse turn standing, then one while running W.
  a-H a-P  4a: standing, the mouse one full circle to the right over 6 s.
  b-H b-P  4b (b-R, version 14: 4l with the Varmint Rifle, in T-45d): eight key directions 2 s each, in opposite pairs so the player stays near the spot (W, S, D, A,
           W+D, S+A, W+A, S+D; 1.5 s standing between); then W 2.5 s straight into D 2 s (the turn at run
           speed).
  c-H c-P  4c: reverse W 2 s into S 2 s at run speed; the same walking (Caps Lock) and sprinting (Shift).
  d-P      4d: D 2 s, aim held 1.5 s while D stays held, aim released, D 1.5 s more.
  e-P      4e: S held, three shots from the hip; a reload; a holster and a draw.
  e-M      4e: the Machete: one swing while running S, one standing.
  e-S      4e, version 13: the 9mm Submachine Gun (added with 200 rounds): a burst of about ten shots while
           running S, then one while running D.
  e-R      4e, version 13: e-P's script with `tgm` off (toggled and checked before the take, on again after), so
           that R reloads.
  g-H g-P  4g: sneak, the eight directions of b; sprint with D, then with S (3 s each); a jump while running D.
  h-H h-P  4h: F tapped while running S (to first person and back); F held with the mouse moving, standing
           with the body turned, then while running D.
  i-H i-P  4i: the Pip-Boy opened while running D, and while standing with the body turned.

Output per take, into <dir>: <take>-frames.csv (the frame log's rows), <take>-NVCombat.log, <take>-actions.txt,
<take>_pre.png, and for recorded takes raw/<take>.*, <take>.mp4 and <take>_sheet.png.
"""
import argparse
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import (Game, Steps, last_row, frame_now, slice_log, shot, wait, PISTOL, VK_R, VK_F, VK_W, VK_A,
                       VK_S, VK_D, VK_LSHIFT, VK_LCTRL, VK_CAPS, VK_SPACE, VK_TAB, KEY_NAMES)
import wc_s3

HERE = Path(__file__).resolve().parent
START = wc_s3.START
DEG_PER_COUNT = 0.0630          # third person, `wc_s3.py calib` (NOTES.md, S3)
MACHETE = None                   # set by `take` from --machete
KEY_NAMES.update({VK_LSHIFT: "sprint", VK_LCTRL: "sneak", VK_SPACE: "jump", VK_F: "F", VK_TAB: "Tab"})


def view_deg() -> float:
    return math.degrees(float(last_row()["view_yaw"])) % 360


def face_view(g: Game, degrees: float):
    """Turn the view with the mouse until view_yaw is `degrees` (third person)."""
    for _ in range(8):
        d = (degrees - view_deg() + 180) % 360 - 180
        if abs(d) < 0.3:
            break
        g.turn(round(d / DEG_PER_COUNT), 0, max(0.3, abs(d) / 120.0))
        time.sleep(0.3)
    r = last_row()
    print(f"view {math.degrees(float(r['view_yaw'])) % 360:.2f}, body {math.degrees(float(r['heading'])) % 360:.2f}",
          flush=True)


def place(g: Game, spot=START):
    x, y, z, _ = spot
    g.console_checked([f"player.setpos x {x}", f"player.setpos y {y}", f"player.setpos z {z}"], wait_s=1.5)
    wait(1.5)


NO_FACE = False   # --no-face: leave the view where it is (no mouse before the take)


def reset(g: Game, drawn: bool, spot=START):
    """Third person, holstered or drawn, on the spot, view to its heading, body with the view, standing."""
    if last_row().get("third") != "1":
        g.key(VK_F, pause=2.5)
    wc_s3.set_drawn(g, drawn)
    place(g, spot)
    if not NO_FACE:
        face_view(g, spot[3])
    g.change_keys([], [VK_W])
    wait(0.6)
    g.change_keys([VK_W], [])
    wait(1.0)
    place(g, spot)
    wait(0.5)


def fire(g: Game, hold: float = 0.1):
    g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} left")
    wait(hold)
    g.c("mup left")


PAIRS = [([VK_W], 2.0), ([VK_S], 2.0), ([VK_D], 2.0), ([VK_A], 2.0),
         ([VK_W, VK_D], 2.0), ([VK_S, VK_A], 2.0), ([VK_W, VK_A], 2.0), ([VK_S, VK_D], 2.0)]


def eight(st: Steps, prefix: str = ""):
    for keys, s in PAIRS:
        st.legs(prefix + "+".join(KEY_NAMES[k] for k in keys), [(keys, s)])
        st.stand(1.5)


def s_first(st: Steps):
    """Item 2: stand 2 s, then W, D, S, A for 2 s each with 2 s standing between."""
    st.stand(2.0)
    for k in (VK_W, VK_D, VK_S, VK_A):
        st.legs(KEY_NAMES[k], [([k], 2.0)])
        st.stand(2.0)


def s_a(st: Steps):
    """4a: standing, the mouse one full circle to the right over 6 s."""
    st.stand(1.5)
    st.turn("full circle right", round(360 / DEG_PER_COUNT), 6.0)
    st.stand(1.5)


def s_x(st: Steps):
    """Evidence for the heavy lane: a mouse turn of 20 degrees right over 2 s standing; then W held 5 s with a
    mouse turn of 20 degrees right over 2 s in its middle."""
    st.stand(1.0)
    st.turn("20 degrees right, standing", round(20 / DEG_PER_COUNT), 2.0)
    st.stand(2.0)
    st.note("W down")
    st.down([VK_W])
    wait(1.5)
    st.turn("20 degrees right, running W", round(20 / DEG_PER_COUNT), 2.0)
    wait(1.5)
    st.up([VK_W])
    st.note("W up")
    st.stand(2.0)


def s_b(st: Steps):
    """4b: the eight key directions in opposite pairs, 2 s each, 1.5 s standing between; then W 2.5 s into D 2 s."""
    st.stand(1.0)
    eight(st)
    st.legs("W into D", [([VK_W], 2.5), ([VK_D], 2.0)])
    st.stand(2.0)


def s_c(st: Steps):
    """4c: reverse W 2 s into S 2 s, at a run, at a walk (Caps Lock), at a sprint (Shift held)."""
    st.stand(1.0)
    st.legs("run W into S", [([VK_W], 2.0), ([VK_S], 2.0)])
    st.stand(2.0)
    st.tap("Caps Lock (walk)", VK_CAPS, 0.3)
    st.legs("walk W into S", [([VK_W], 2.0), ([VK_S], 2.0)])
    st.tap("Caps Lock (run)", VK_CAPS, 0.3)
    st.stand(2.0)
    st.legs("sprint W into S", [([VK_LSHIFT, VK_W], 2.5), ([VK_LSHIFT, VK_S], 2.5)])
    st.stand(2.0)


def s_d(st: Steps):
    """4d: D 2 s, aim held 1.5 s while D stays held, aim released, D 1.5 s more."""
    st.stand(1.0)
    st.note("D down")
    st.down([VK_D])
    wait(2.0)
    st.aim(True)
    wait(1.5)
    st.aim(False)
    wait(1.5)
    st.up([VK_D])
    st.note("D up")
    st.stand(2.0)


def s_e(st: Steps):
    """4e: S held, three shots from the hip 0.6 s apart; a reload; a holster and a draw."""
    st.stand(1.0)
    st.note("S down")
    st.down([VK_S])
    wait(1.5)
    for i in range(3):
        st.note(f"shot {i + 1}")
        fire(st.g)
        wait(0.6)
    wait(1.0)
    st.up([VK_S])
    st.note("S up")
    st.stand(2.0)
    st.tap("R tap (reload)", VK_R, 3.0)
    st.note("R held (holster)")
    st.g.c(f"hold {VK_R} 1200")
    wait(2.5)
    st.tap("R tap (draw)", VK_R, 3.0)


def s_em(st: Steps):
    """4e, the Machete drawn: one swing while running S, one standing."""
    st.stand(1.0)
    st.note("S down")
    st.down([VK_S])
    wait(1.5)
    st.note("swing")
    fire(st.g, 0.15)
    wait(1.5)
    st.up([VK_S])
    st.note("S up")
    st.stand(2.0)
    st.note("swing standing")
    fire(st.g, 0.15)
    st.stand(2.5)


def s_es(st: Steps):
    """4e, version 13, the 9mm Submachine Gun: S held, a burst (the button held 1.1 s, about ten shots), S held
    2.5 s more; then the same with D held."""
    st.stand(1.0)
    for name, k in (("S", VK_S), ("D", VK_D)):
        st.note(f"{name} down")
        st.down([k])
        wait(1.5)
        st.note("burst (button held 1.1 s)")
        fire(st.g, 1.1)
        st.note("burst released")
        wait(2.5)
        st.up([k])
        st.note(f"{name} up")
        st.stand(2.0)


def s_g(st: Steps):
    """4g: sneak (toggle), the eight directions of b; sprint with D, then with S, 3 s each; a jump while running D."""
    st.stand(1.0)
    st.tap("sneak on", VK_LCTRL, 1.0)
    eight(st, "sneak ")
    st.tap("sneak off", VK_LCTRL, 1.0)
    st.legs("sprint D", [([VK_LSHIFT, VK_D], 3.0)])
    st.stand(2.0)
    st.legs("sprint S", [([VK_LSHIFT, VK_S], 3.0)])
    st.stand(2.0)
    st.note("D down")
    st.down([VK_D])
    wait(1.5)
    st.tap("jump", VK_SPACE, 1.5)
    st.up([VK_D])
    st.note("D up")
    st.stand(2.0)


def s_h(st: Steps):
    """4h: F tapped while running S (first person and back); F held with the mouse moving while standing with the
    body turned (after a D leg), then while running D."""
    st.stand(1.0)
    st.note("S down")
    st.down([VK_S])
    wait(1.5)
    st.tap("F (to first person)", VK_F, 2.0)
    st.tap("F (back)", VK_F, 2.0)
    st.up([VK_S])
    st.note("S up")
    st.stand(2.0)
    st.legs("D (turn the body)", [([VK_D], 1.5)])
    st.stand(1.5)
    st.note("F down, standing")
    st.g.c(f"key {VK_F} down")
    wait(1.0)
    st.turn("mouse with F held", round(90 / DEG_PER_COUNT), 2.0)
    wait(0.5)
    st.g.c(f"key {VK_F} up")
    st.note("F up")
    st.stand(2.0)
    st.note("D down")
    st.down([VK_D])
    wait(1.5)
    st.note("F down, running D")
    st.g.c(f"key {VK_F} down")
    wait(0.5)
    st.turn("mouse with F held", round(-90 / DEG_PER_COUNT), 1.5)
    wait(0.5)
    st.g.c(f"key {VK_F} up")
    st.note("F up")
    wait(1.0)
    st.up([VK_D])
    st.note("D up")
    st.stand(2.0)


def s_i(st: Steps):
    """4i: the Pip-Boy opened while running D (2.5 s open), and while standing with the body turned."""
    st.stand(1.0)
    st.note("D down")
    st.down([VK_D])
    wait(1.5)
    st.tap("Tab (open)", VK_TAB, 2.5)
    st.tap("Tab (close)", VK_TAB, 1.5)
    st.up([VK_D])
    st.note("D up")
    st.stand(2.0)
    st.legs("D (turn the body)", [([VK_D], 1.5)])
    st.stand(1.5)
    st.tap("Tab (open), standing", VK_TAB, 2.5)
    st.tap("Tab (close)", VK_TAB, 2.0)
    st.stand(1.0)


# name: (seconds recorded, drawn weapon: None holstered / "pistol" / "machete", script)
TAKES = {
    "first-H": (22.0, None, s_first),
    "x-H": (16.0, None, s_x),
    "a-H": (12.0, None, s_a), "a-P": (12.0, "pistol", s_a),
    "b-H": (35.0, None, s_b), "b-P": (35.0, "pistol", s_b),
    "b-R": (35.0, "rifle", s_b),      # 4l, version 14: in T-45d with the Varmint Rifle drawn
    "c-H": (23.0, None, s_c), "c-P": (23.0, "pistol", s_c),
    "d-P": (12.0, "pistol", s_d),
    "e-P": (25.0, "pistol", s_e),
    "e-M": (12.0, "machete", s_em),
    "e-S": (20.0, "smg", s_es),
    "e-R": (25.0, "pistol", s_e),     # e-P with `tgm` off (TGM_OFF), so that R reloads
    "g-H": (50.0, None, s_g), "g-P": (50.0, "pistol", s_g),
    "h-H": (24.0, None, s_h), "h-P": (24.0, "pistol", s_h),
    "i-H": (17.0, None, s_i), "i-P": (17.0, "pistol", s_i),
}


VARMINT = "0007EA24"     # Varmint Rifle (FalloutNV.esm; MODLOG 2026-11-23)
SMG = "0008F217"        # 9mm Submachine Gun, WeapNV9mmSubmachineGun (FalloutNV.esm, read 2026-11-28)
AMMO_9MM = "0008ED03"   # 9mm Round, Ammo9mm
TGM_OFF = {"e-R"}       # takes run with god mode off (it keeps the magazine full)


def set_tgm(g: Game, on: bool):
    """Toggle `tgm` and check the console's answer; toggle again if it went the wrong way."""
    want = "God Mode enabled" if on else "God Mode disabled"
    for _ in range(2):
        out = wc_s3.console_lines(["tgm"], g)
        print("tgm:", " | ".join(out), flush=True)
        if any(want in line for line in out):
            return
    sys.exit(f"tgm: no '{want}' in the console's answer")


def arm(g: Game, what):
    if what == "pistol":
        g.console_checked([f"player.equipitem {PISTOL}"], wait_s=0.8)
    elif what == "rifle":
        g.console_checked([f"player.additem {VARMINT} 1", f"player.equipitem {VARMINT}"], wait_s=0.8)
    elif what == "smg":
        g.console_checked([f"player.additem {SMG} 1", f"player.additem {AMMO_9MM} 200",
                           f"player.equipitem {SMG}"], wait_s=0.8)
    elif what == "machete":
        if not MACHETE:
            sys.exit("e-M needs --machete <form id>")
        g.console_checked([f"player.additem {MACHETE} 1", f"player.equipitem {MACHETE}"], wait_s=0.8)
    wait(1.0)


def run_take(g: Game, a, name: str, out: Path):
    seconds, weapon, fn = TAKES[name]
    if a.rec is not None:
        seconds = a.rec or None
    (out / "raw").mkdir(parents=True, exist_ok=True)
    base = str(out / "raw" / name)
    if weapon:
        arm(g, weapon)
    if name in TGM_OFF:
        g.console_checked([f"player.additem {AMMO_9MM} 100"], wait_s=0.5)
        set_tgm(g, False)
    reset(g, weapon is not None)
    g.d.focus()
    shot(str(out / f"{name}_pre.png"), exe="FalloutNV.exe", scale=0.5)
    f0 = frame_now()
    rec = None
    if seconds:
        rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(seconds),
                                "--exe", "FalloutNV.exe", "--wait", "10"],
                               stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
    fr = frame_now()
    st = Steps(g, a)
    st.note(f"take {name}, P2 copy; the frame log was at frame {fr} about 0.7 s ago")
    fn(st)
    st.note("script done")
    if rec:
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
        rec.wait()
    f1 = frame_now()
    if name in TGM_OFF:
        set_tgm(g, True)
    n = slice_log(f0 - 60, f1, out / f"{name}-frames.csv")
    shutil.copy2(fd.PLUGIN_LOG, out / f"{name}-NVCombat.log")
    head = [f"take {name}, P2 copy, {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"script: {(fn.__doc__ or '').strip()}",
            f"weapon: {weapon or 'holstered'}",
            f"frames {f0}..{f1} ({n} rows in {name}-frames.csv, from 60 frames before the first)",
            f"walk by Caps Lock, sprint key Left Shift, degrees per count {DEG_PER_COUNT:.5f}",
            "seconds from the start of the script, step:"]
    (out / f"{name}-actions.txt").write_text("\n".join(head + st.lines) + "\n", encoding="utf-8")
    print(f"{name}: frames {f0}..{f1}, {n} rows", flush=True)
    if rec:
        clip = str(out / f"{name}.mp4")
        fd.cmd_finish(argparse.Namespace(out_base=base, clip=clip))
        subprocess.run([sys.executable, str(HERE / "clip_tools.py"), "sheet", clip, str(out / f"{name}_sheet.png"),
                        "--every", "0.5", "--cols", "8"], check=True, creationflags=fd.NO_WINDOW)


def cmd_take(a):
    global MACHETE, NO_FACE
    MACHETE = a.machete
    NO_FACE = a.no_face
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    if any(TAKES[n][1] == "pistol" for n in a.names) and not a.no_pistol:
        g.console_checked([f"player.additem {PISTOL} 1"], wait_s=0.5)
        wait(0.5)
    for name in a.names:
        run_take(g, a, name, a.out)
    g.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("names", nargs="+", choices=sorted(TAKES))
    t.add_argument("--out", type=Path, required=True)
    t.add_argument("--rec", type=float, metavar="SECONDS", help="record this long (0: do not record)")
    t.add_argument("--no-pistol", action="store_true", help="do not add the pistol first")
    t.add_argument("--machete", help="the Machete's form id (for e-M)")
    t.add_argument("--no-face", action="store_true", help="no mouse turn before the take")
    c = sub.add_parser("con")
    c.add_argument("out_txt", type=Path)
    c.add_argument("commands", nargs="+")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd == "take":
        cmd_take(a)
    else:
        wc_s3.cmd_con(a)


if __name__ == "__main__":
    main()
