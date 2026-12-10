"""G1's sweep (docs/feature-plan.md, G1, "Test" item 7): the first-person left hand in the Pip-Boy pose, armor
after armor, with the device's state checked by the picture before each step.

    python tools/wc_g1_sweep.py --mo2 <instance dir> <out dir> <tag> <armor form id> ...

The same pictures as tools/wc_s4_arm.py (<out dir>/<tag>_<id>_{closed,rising,open}.png, + _small), with two
guards that wc_s4_arm.py lacks. In FNV Wild Card a faction outfit put on opens a box "Faction Outfit: Do you want
to disguise yourself as a member of this faction?" (seen 2026-11-29 with the NCR Ranger Patrol Armor); Tab closes
it. In the first sweep that box took the first Tab and every later armor's pictures came out with the device's
state reversed. Here the state is read from the picture: the device's lower half darkens the lower middle of the
picture (mean grey under 40), the box darkens only the middle (under 40 there, the lower middle over 45).

PYTHONPATH must contain D:\\Projects\\universal-modder. The console is on Right Ctrl in this list.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageStat

import fnv_drive as fd
from fnv_drive import Game, shot, wait

VK_TAB = "0x09"
MID = (500, 420, 1400, 640)
LOW = (800, 720, 1400, 860)


def grey(path: Path, box) -> float:
    return ImageStat.Stat(Image.open(path).convert("L").crop(box)).mean[0]


def state(out: Path) -> str:
    probe = out / "_probe.png"
    shot(str(probe), exe="FalloutNV.exe", scale=0.5)
    mid, low = grey(probe, MID), grey(probe, LOW)
    if low < 40:
        return "open"
    if mid < 40:
        return "box"
    return "closed"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("out", type=Path)
    p.add_argument("tag")
    p.add_argument("armors", nargs="+")
    p.add_argument("--open-wait", type=float, default=3.0, help="seconds from Tab to the 'open' picture")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()

    def pic(name: str):
        path = a.out / f"{a.tag}_{name}.png"
        shot(str(path), exe="FalloutNV.exe", scale=0.5)
        return path

    def to_closed(where: str) -> bool:
        for _ in range(3):
            s = state(a.out)
            if s == "closed":
                return True
            print(f"  {where}: {s}, Tab", flush=True)
            g.key(VK_TAB, pause=0.1)
            wait(2.5 if s == "open" else 1.5)
        return state(a.out) == "closed"

    for fid in a.armors:
        if not to_closed("before"):
            sys.exit(f"{fid}: the device does not close; stopped")
        g.console_checked([f"player.additem {fid} 1 1", f"player.equipitem {fid} 0 1"], wait_s=1.0)
        wait(2.0)
        box = state(a.out) == "box"
        if box and not to_closed("after equip"):
            sys.exit(f"{fid}: the box does not close; stopped")
        pic(f"{fid}_closed")
        g.key(VK_TAB, pause=0.1)
        wait(0.5)
        pic(f"{fid}_rising")
        wait(max(0.0, a.open_wait - 0.5))
        path = pic(f"{fid}_open")
        ok = grey(path, LOW) < 40
        print(f"{fid}: box {'yes' if box else 'no'}; open picture {'ok' if ok else 'NOT OPEN'}", flush=True)
        g.key(VK_TAB, pause=0.1)
        wait(2.0)
    to_closed("end")
    (a.out / "_probe.png").unlink(missing_ok=True)
    (a.out / "_probe_small.png").unlink(missing_ok=True)
    g.close()


if __name__ == "__main__":
    sys.exit(main())
