r"""F2, leaning, variant B: one review clip for the user (docs/feature-plan.md, F2, "The stop, decided").

    python tools/wc_f2_clip_b.py --mo2 <instance dir> <out dir> [--seconds 110] [--part all|door]

--part door records only the door step into f2b_door.*, with the player already placed at the door spot in
third person (`DOOR3` below, first person, then F) and the crosshair checked (`GetCrosshairRef` 00106373).
In the first recording (2026-11-29) a Tab 2.5 s after the talk opened came during Easy Pete's greeting and
did not close the talk, so the door step was recorded again with --part door; the wait is 4.5 s now.

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`wc_f2_switch.py on --variant-b`, first person, the Varmint Rifle drawn, Point That Somewhere Else stopped
(`StopQuest PointThatSomewhereElseQuest`, else aiming at Easy Pete turns him hostile within 3 s), a save
loaded. Records <out dir>/raw/f2b_review.* and writes <out dir>/f2b_review.mp4 and f2b_review-actions.txt
(seconds from the recording's start, step). A console step takes 9 to 15 s in a recording; the review video
leaves those steps out.

Steps:
  road, no aim:   E held 2 s (no lean); Q held 2 s (no lean, Auto Move as in the plain game), S tap.
  road, aim:      aim, E held 2 s (lean right), Q held 2 s (lean left, no walk), aim off.
  porch post:     aim 2.5 s without a key (B42's lean by itself, 122 units from the post).
  Easy Pete:      aim, E down, the aim let go while E is still down, E up 1 s later (variant B: no talk);
                  then E alone for 250 ms (the talk opens), Tab.
  door, third:    the General Store door in third person: aim, E held 2 s (nothing), aim off; E alone for
                  250 ms (the door opens).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, wait

HERE = Path(__file__).resolve().parent
VK_E, VK_Q, VK_S, VK_F, VK_TAB = "0x45", "0x51", "0x53", "0x46", "0x09"
ROAD = ("-69316.6", "2218.8", "8380", "276.5")
POST = ("-67719.2", "3325.2", "8400", "120.6")
PETE = ("-67860.7", "3407.1", "8411", "290.5")
DOOR3 = ("-69329", "3484", "8420", "0.6")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("out", type=Path)
    p.add_argument("--seconds", type=float, default=110.0)
    p.add_argument("--part", choices=["all", "door"], default="all")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    (a.out / "raw").mkdir(parents=True, exist_ok=True)
    name = "f2b_review" if a.part == "all" else "f2b_door"
    base = str(a.out / "raw" / name)
    g = Game()
    lines: list[str] = []
    t0 = [time.perf_counter()]

    def note(text: str):
        lines.append(f"{time.perf_counter() - t0[0]:7.2f}  {text}")
        print(lines[-1], flush=True)

    def down(vk: str, label: str):
        g.c(f"key {vk} down")
        note(f"{label} down")

    def up(vk: str, label: str):
        g.c(f"key {vk} up")
        note(f"{label} up")

    def hold(vk: str, s: float, label: str):
        down(vk, label)
        wait(s)
        up(vk, label)

    def aim(on: bool):
        g.aim(on)
        note("aim on" if on else "aim off")

    def place(spot, pitch="0"):
        x, y, z, h = spot
        note(f"console: to {x} {y}, heading {h}, pitch {pitch}")
        g.console_checked([f"player.setpos x {x}", f"player.setpos y {y}", f"player.setpos z {z}",
                           f"player.setangle z {h}", f"player.setangle x {pitch}"], wait_s=0.6)
        note("console closed")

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
        before_door(g, note, hold, down, up, aim, place)
        # the door in third person
        place(DOOR3)
        wait(0.8)
        g.c(f"key {VK_F} tap")
        note("F (third person)")
        wait(1.5)
    door(hold, aim)
    note("script done")

    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    clip = a.out / f"{name}.mp4"
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(clip)))
    head = [f"wc_f2_clip_b.py --part {a.part}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
            "seconds from 'recording started', step:"]
    (a.out / f"{name}-actions.txt").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
    g.close()


def before_door(g: Game, note, hold, down, up, aim, place):
    # road, no aim
    hold(VK_E, 2.0, "E, no aim")
    wait(1.0)
    hold(VK_Q, 2.0, "Q, no aim (Auto Move)")
    wait(1.5)
    g.c(f"key {VK_S} tap")
    note("S tap (Auto Move off)")
    wait(0.8)

    # road, aim
    place(ROAD)
    wait(1.0)
    aim(True)
    wait(1.0)
    hold(VK_E, 2.0, "E while aiming")
    wait(0.6)
    hold(VK_Q, 2.0, "Q while aiming")
    wait(0.6)
    aim(False)
    wait(1.0)

    # porch post
    place(POST)
    wait(1.0)
    aim(True)
    wait(2.5)
    aim(False)
    wait(1.0)

    # Easy Pete: the aim let go before E
    place(PETE, "22")
    wait(1.0)
    aim(True)
    wait(0.8)
    down(VK_E, "E while aiming")
    wait(2.0)
    aim(False)
    note("(E still down)")
    wait(1.0)
    up(VK_E, "E")
    wait(1.5)
    hold(VK_E, 0.25, "E alone 250 ms")
    wait(4.5)
    g.c(f"key {VK_TAB} tap")
    note("Tab (talk off)")
    wait(6.0)


def door(hold, aim):
    aim(True)
    wait(0.8)
    hold(VK_E, 2.0, "E while aiming (third person)")
    wait(0.5)
    aim(False)
    wait(1.0)
    hold(VK_E, 0.25, "E alone 250 ms (third person)")
    wait(3.0)


if __name__ == "__main__":
    sys.exit(main())
