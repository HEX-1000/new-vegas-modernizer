"""One scripted run for steps S0 and S1 of docs/wildcard-port.md (FNV Wild Card, profile copy).

    python tools/wc_run.py --mo2 <instance dir> <out dir> [--rifle] [--seconds 150]

The game must be loaded and standing in the world (Goodsprings, the user's save). The same input every
run, so that the frame times of runs can be compared: the view key, rest, a slow turn, a walk and a run,
the pistol drawn and aimed three times, optionally the Varmint Rifle added, drawn and aimed three times,
the weapon holstered, the view key again, the same moves in the other view, the Pip-Boy opened and
closed, the view key back. RTSS's frame times are recorded the whole time (tools/rtss_frames.py) into
<out dir>/rtss.csv; the steps with their times go to <out dir>/actions.txt; pictures at half size.

PYTHONPATH must contain D:\\Projects\\universal-modder. Bindings are the game's defaults: F view, R ready
or holster (held), Tab Pip-Boy, W forward, Left Shift run/walk, right mouse aim; the console is on Right
Ctrl in this list (--console-vk).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, shot, wait, PISTOL, RIFLE, VK_F, VK_R, VK_W, VK_LSHIFT

HERE = Path(__file__).resolve().parent
VK_TAB = "0x09"
TURN_FULL = 3000   # mouse counts for a slow turn; not calibrated for this list's camera, only kept equal


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("out", type=Path)
    p.add_argument("--rifle", action="store_true", help="add the Varmint Rifle and aim with it too")
    p.add_argument("--seconds", type=float, default=150.0, help="length of the RTSS recording")
    p.add_argument("--console-vk", default="0xA3", help="the list's console key: Right Ctrl (Stewie's Tweaks "
                   "iConsoleKey = 157 in FNV Wild Card Hardcore INI Tweaks)")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    lines: list[str] = []
    t0 = time.perf_counter()

    def note(text: str):
        lines.append(f"{time.perf_counter() - t0:7.2f}  {text}")
        print(lines[-1], flush=True)

    def pic(name: str):
        shot(str(a.out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
        note(f"picture {name}")

    def hold(vk: str, s: float, name: str):
        g.c(f"key {vk} down")
        note(f"{name} down")
        wait(s)
        g.c(f"key {vk} up")
        note(f"{name} up")

    def run_and_walk(prefix: str):
        hold(VK_W, 4.0, f"{prefix}W")
        wait(1.5)
        g.c(f"key {VK_LSHIFT} down")
        note(f"{prefix}Shift down")
        hold(VK_W, 4.0, f"{prefix}W with Shift")
        g.c(f"key {VK_LSHIFT} up")
        note(f"{prefix}Shift up")
        wait(1.5)
        g.turn(TURN_FULL // 2, 0, 2.0)
        note(f"{prefix}half turn")
        hold(VK_W, 4.0, f"{prefix}W back")
        wait(2.0)

    def aim_three(name: str):
        for i in range(3):
            g.aim(True)
            note(f"aim {name} {i + 1} on")
            wait(0.8)
            if i == 1:
                pic(f"aim_{name}")
            wait(0.7)
            g.aim(False)
            note(f"aim {name} {i + 1} off")
            wait(1.5)

    rec = subprocess.Popen([sys.executable, str(HERE / "rtss_frames.py"), "rec", str(a.out / "rtss.csv"),
                            str(a.seconds)], stdout=subprocess.PIPE, text=True, encoding="utf-8",
                           creationflags=fd.NO_WINDOW)
    assert rec.stdout is not None
    first = rec.stdout.readline().strip()
    note(f"rtss: {first}")
    if not first.startswith("RTSS shared memory"):
        sys.exit("RTSS recording did not start")
    g.d.focus()
    pic("a_start")
    g.key(VK_F, pause=2.0)
    note("view key")
    pic("b_view1")
    wait(5.0)
    note("rest 5 s done")
    g.turn(TURN_FULL, 0, 8.0)
    note("slow turn")
    wait(2.0)
    run_and_walk("view 1: ")
    g.key(VK_R)
    note("R (draw)")
    wait(2.5)
    pic("c_drawn")
    aim_three("pistol")
    if a.rifle:
        g.console_checked([f"player.additem {RIFLE} 1", f"player.equipitem {RIFLE}"], wait_s=1.0)
        note("rifle added and equipped")
        wait(1.5)
        g.key(VK_R)
        note("R (draw)")
        wait(2.5)
        aim_three("rifle")
    g.c(f"hold {VK_R} 1200")
    note("R held (holster)")
    wait(2.0)
    g.key(VK_F, pause=2.0)
    note("view key")
    pic("d_view2")
    wait(5.0)
    note("rest 5 s done")
    g.turn(TURN_FULL, 0, 8.0)
    note("slow turn")
    wait(2.0)
    run_and_walk("view 2: ")
    g.key(VK_TAB, pause=0.2)
    note("Tab (Pip-Boy)")
    wait(3.5)
    pic("e_pipboy")
    g.key(VK_TAB, pause=0.2)
    note("Tab (close)")
    wait(3.0)
    g.key(VK_F, pause=2.0)
    note("view key")
    pic("f_end")
    wait(3.0)
    note("script done; waiting for the RTSS recording to end")
    rest = rec.stdout.read()
    rec.wait()
    for line in rest.splitlines():
        note(f"rtss: {line.strip()}")
    g.close()
    (a.out / "actions.txt").write_text(
        f"wc_run.py, {time.strftime('%Y-%m-%d %H:%M:%S')}, rifle {a.rifle}, PISTOL {PISTOL} as the save has it\n"
        "seconds from the start of the script, step:\n" + "\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
