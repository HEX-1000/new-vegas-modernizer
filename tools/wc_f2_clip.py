r"""F2, leaning: one review clip for the user (docs/feature-plan.md, "F2. Leaning").

    python tools/wc_f2_clip.py --mo2 <instance dir> <out dir> [--seconds 60] [--part all|take]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile in first
person with the Varmint Rifle drawn, a save loaded. Records <out dir>/raw/f2_<part>.* and writes
<out dir>/f2_<part>.mp4 and f2_<part>-actions.txt (seconds from the recording's start, step). A console step
takes 9 to 15 s in a recording (the console's state is checked by pictures): --part all needs about 80 s.
--part take records only the two takes on the porch (the player standing at the post spot).

Steps: on the road at Save 2's spot, view level: E held 2 s (lean right); Q held 2 s (lean left; Q is also the
game's Auto Move, so the character walks on until S); aim, then E held 2 s. At the saloon porch post
(122 units in front, measured 2026-11-29): aim twice for 2 s without a key (B42's contextual lean). On the porch:
a Sniper Rifle placed at the feet and taken with a 250 ms E press, twice (the view looks down at it).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, wait

HERE = Path(__file__).resolve().parent
VK_E, VK_Q, VK_S = "0x45", "0x51", "0x53"
ROAD = ("-69316.6", "2218.8", "8380", "276.5")
POST = ("-67719.2", "3325.2", "8400", "120.6")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("out", type=Path)
    p.add_argument("--seconds", type=float, default=85.0)
    p.add_argument("--part", choices=["all", "take"], default="all")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    (a.out / "raw").mkdir(parents=True, exist_ok=True)
    name = "f2_review" if a.part == "all" else "f2_take"
    base = str(a.out / "raw" / name)
    g = Game()
    lines: list[str] = []
    t0 = [time.perf_counter()]

    def note(text: str):
        lines.append(f"{time.perf_counter() - t0[0]:7.2f}  {text}")
        print(lines[-1], flush=True)

    def hold(vk: str, s: float, name: str):
        g.c(f"key {vk} down")
        note(f"{name} down")
        wait(s)
        g.c(f"key {vk} up")
        note(f"{name} up")

    def con(cmds: list[str], label: str):
        note(f"console: {label}")
        g.console_checked(cmds, wait_s=0.6)
        note("console closed")

    def place(spot, pitch="0"):
        x, y, z, h = spot
        con([f"player.setpos x {x}", f"player.setpos y {y}", f"player.setpos z {z}", f"player.setangle z {h}",
             f"player.setangle x {pitch}"], f"to {x} {y}, heading {h}, pitch {pitch}")

    rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(a.seconds),
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    t0[0] = time.perf_counter()
    note("recording started")
    wait(1.5)
    if a.part == "all":
        road_and_post(g, note, hold, place)
    takes(g, note, con)
    note("script done")
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    clip = a.out / f"{name}.mp4"
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(clip)))
    head = [f"wc_f2_clip.py --part {a.part}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
            "seconds from 'recording started', step:"]
    (a.out / f"{name}-actions.txt").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
    g.close()


def road_and_post(g: Game, note, hold, place):
    hold(VK_E, 2.0, "E (lean right)")
    wait(1.5)
    hold(VK_Q, 2.0, "Q (lean left; Auto Move)")
    wait(1.5)
    g.c(f"key {VK_S} tap")
    note("S tap (Auto Move off)")
    wait(1.0)
    place(ROAD)
    wait(1.0)
    g.aim(True)
    note("aim on")
    wait(1.0)
    hold(VK_E, 2.0, "E while aiming")
    wait(0.5)
    g.aim(False)
    note("aim off")
    wait(1.0)
    place(POST)
    wait(1.0)
    for i in range(2):
        g.aim(True)
        note(f"aim on at the post ({i + 1})")
        wait(2.0)
        g.aim(False)
        note("aim off")
        wait(1.5)


def takes(g: Game, note, con):
    for i in range(2):
        con(["player.placeatme 00004353 1", "player.setangle x 84"], f"a Sniper Rifle at the feet ({i + 1})")
        wait(1.2)
        g.c(f"key {VK_E} down")
        note("E down (take)")
        wait(0.25)
        g.c(f"key {VK_E} up")
        note("E up")
        wait(2.0)


if __name__ == "__main__":
    sys.exit(main())
