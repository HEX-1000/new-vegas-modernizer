"""Probe T of docs/movement-design.md, "M3": can the body turn away from the view? Needs NVCombat version 7
([Debug] iProbeTurn) and bLog, bLogMove on. The game runs in `lab`, windowed; Save 4 is loaded first.

    python tools/probe_turn.py t1
        standing: the orbit yaw held at 90, 180 and -90 degrees, a mouse turn while it is held, then the
        seated rotation at 90. Pictures and the frame log.
    python tools/probe_turn.py t2 --body DEG [--pos X Y Z]
        shots with the pistol, from the hip and aimed: first with the probe off and the body facing
        DEG + 90 (the control), then with the body at DEG and each channel at 90 degrees, so the camera
        looks at DEG + 90, + 96 and + 102. Put a wall there. Pictures before and after each shot.
    python tools/probe_turn.py t3
        W held with the heading turning at 90 degrees/s: mode 3 (the view turns with the body), then mode 4
        (the orbit yaw takes the turn back), a mouse turn, mode 4 again, then mode 5 (the seated
        rotation takes it back). A clip, a contact sheet and the frame log.

Output: reference/fnv/probe/move/probe-t/. PYTHONPATH must contain D:\\Projects\\universal-modder.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import nvc_ini
from fnv_drive import Game, shot, wait

OUT = fd.MOVE_OUT / "probe-t"
T0 = time.perf_counter()
NOTES: list[str] = []


def note(text: str):
    line = f"{time.perf_counter() - T0:7.2f}  {text}"
    NOTES.append(line)
    print(line, flush=True)


def ini(**values):
    """[Debug] values; the plugin reads the file again within half a second."""
    nvc_ini.set_values({("Debug", k): str(v) for k, v in values.items()})
    note("INI: " + ", ".join(f"{k} = {v}" for k, v in values.items()))
    time.sleep(1.2)


def pic(name: str, scale: float = 0.5):
    shot(str(OUT / f"{name}.png"), exe="FalloutNV.exe", scale=scale)
    note(f"picture {name}.png")


def finish(name: str, f0: int):
    f1 = fd.frame_now()
    n = fd.slice_log(f0 - 60, f1, OUT / f"{name}-frames.csv")
    shutil.copy2(fd.PLUGIN_LOG, OUT / f"{name}-NVCombat.log")
    head = [f"probe T, {name}, {time.strftime('%Y-%m-%d %H:%M:%S')}", f"frames {f0}..{f1} ({n} rows)",
            "seconds from the start of the script, step:"]
    (OUT / f"{name}-actions.txt").write_text("\n".join(head + NOTES) + "\n", encoding="utf-8")
    print(f"frames {f0}..{f1}, {n} rows", flush=True)


def t1(g: Game, a):
    f0 = fd.frame_now()
    pic("t1_a_off")
    ini(iProbeTurn=1, fProbeTurnDeg=90)
    wait(1.0)
    pic("t1_b_orbit90")
    g.d.focus()
    note("mouse +453 counts (45 degrees) over 1 s")
    g.turn(453, 0, 1.0)
    wait(1.0)
    pic("t1_c_orbit90_mouse45")
    ini(fProbeTurnDeg=180)
    wait(1.0)
    pic("t1_d_orbit180")
    ini(fProbeTurnDeg=-90)
    wait(1.0)
    pic("t1_e_orbit-90")
    ini(iProbeTurn=2, fProbeTurnDeg=90)
    wait(1.0)
    pic("t1_f_seat90")
    ini(iProbeTurn=0)
    wait(1.0)
    pic("t1_g_off")
    finish("t1", f0)


def fire(g: Game):
    g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} left")
    time.sleep(0.06)
    g.c("mup left")
    note("shot fired")


def t2(g: Game, a):
    cmds = [f"player.additem {fd.PISTOL} 1", f"player.equipitem {fd.PISTOL}", "tgm"]
    g.console_checked(cmds)
    if a.pos:
        g.console_checked([f"player.setpos x {a.pos[0]}", f"player.setpos y {a.pos[1]}",
                           f"player.setpos z {a.pos[2]}"], wait_s=1.5)
    wait(1.0)
    g.key(fd.VK_R)
    wait(3.0)
    f0 = fd.frame_now()
    # each case looks at its own piece of wall, 6 degrees further right, so a mark from the case before
    # is not under the reticle
    for mode, name, body in ((0, "ctrl", a.body + 90.0), (1, "orbit", a.body + 6.0), (2, "seat", a.body + 12.0)):
        ini(iProbeTurn=0)
        fd.face(g, body % 360.0)
        note(f"{name}: body heading {body % 360.0:.1f}")
        if mode:
            ini(iProbeTurn=mode, fProbeTurnDeg=90)
        wait(1.0)
        g.d.focus()
        pic(f"t2_{name}_1_before", 1.0)
        fire(g)
        wait(0.35)
        pic(f"t2_{name}_2_hip", 1.0)
        wait(1.2)
        g.aim(True)
        wait(0.8)
        pic(f"t2_{name}_3_aim", 1.0)
        fire(g)
        wait(0.35)
        pic(f"t2_{name}_4_aimshot", 1.0)
        g.aim(False)
        wait(1.2)
    ini(iProbeTurn=0)
    finish("t2", f0)


def t3(g: Game, a):
    ini(iProbeTurn=3, fProbeTurnRate=90)
    f0 = fd.frame_now()
    base = str(OUT / "raw" / "t3")
    rec = subprocess.Popen([sys.executable, str(fd.HERE / "capture_clip.py"), "rec", base, "32",
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    global T0
    T0 = time.perf_counter()
    note(f"recording started; the frame log was at frame {fd.frame_now()} about 0.7 s ago")
    wait(1.0)
    note("mode 3: W 4 s")
    g.change_keys([], [fd.VK_W])
    wait(4.0)
    g.change_keys([fd.VK_W], [])
    note("W up")
    wait(2.0)
    ini(iProbeTurn=4)
    note("mode 4: W 4 s")
    g.change_keys([], [fd.VK_W])
    wait(4.0)
    g.change_keys([fd.VK_W], [])
    note("W up")
    wait(1.5)
    note("mouse +906 counts (90 degrees) over 1 s, standing")
    g.turn(906, 0, 1.0)
    wait(1.0)
    note("mode 4: W 2 s")
    g.change_keys([], [fd.VK_W])
    wait(2.0)
    g.change_keys([fd.VK_W], [])
    note("W up")
    wait(1.5)
    ini(iProbeTurn=5)
    note("mode 5 (the seated rotation takes the turn back): W 4 s")
    g.change_keys([], [fd.VK_W])
    wait(4.0)
    g.change_keys([fd.VK_W], [])
    note("W up")
    wait(1.5)
    ini(iProbeTurn=0)
    wait(1.0)
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    finish("t3", f0)
    clip = str(OUT / "t3.mp4")
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=clip))
    subprocess.run([sys.executable, str(fd.HERE / "clip_tools.py"), "sheet", clip, str(OUT / "t3_sheet.png"),
                    "--every", "0.5", "--cols", "8"], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("take", choices=["t1", "t2", "t3"])
    p.add_argument("--body", type=float, default=0.0, help="t2: the body's heading; the wall is at this + 90")
    p.add_argument("--pos", nargs=3, metavar=("X", "Y", "Z"), help="t2: where to stand")
    p.add_argument("--no-load", action="store_true", help="do not load Save 4 first")
    a = p.parse_args()
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    g = Game()
    try:
        if not a.no_load:
            g.load_save(fd.SAVE4)
            wait(1.5)
        {"t1": t1, "t2": t2, "t3": t3}[a.take](g, a)
    finally:
        nvc_ini.set_values({("Debug", "iProbeTurn"): "0"})
        g.close()


if __name__ == "__main__":
    main()
