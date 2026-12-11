"""G1's swap, item 4's trial (docs/feature-plan.md, G1, "To build"): the left hand in first person with a weapon
out, with the Pip-Boy up and after it went down, armor after armor, with the swap's flags read by console.

    python tools/wc_g1_swap.py --mo2 <instance dir> <out dir> <tag> <armor form id> ...
    python tools/wc_g1_swap.py --mo2 <instance dir> <out dir> <tag> --in-menu <first id> <second id>

The game must stand in the world in first person with a weapon out. For each armor: add and equip it by
console, then pictures <tag>_<id>_weapon, _open (3 s after Tab), _down (2.5 s after the second Tab), each with
a console read of the bits (`printc`, into the console file `scof` opened at the start: mu_g1_swap.txt in the
game folder, moved by MO2 to overwrite\\Root at the exit).
--in-menu: equip the first armor, open the Pip-Boy, equip the second by console while it is open (apparel
changed inside the menu), pictures _menu_before and _menu_after, close, _menu_down.

The faction outfit box (wc_g1_sweep.py) is closed with Tab when the picture shows it.
PYTHONPATH must contain D:\\Projects\\universal-modder. The console is on Right Ctrl in this list.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import fnv_drive as fd
from fnv_drive import Game, shot, wait
from wc_g1_sweep import VK_TAB


def state(out: Path) -> str:
    """"box", "closed" or "open", read from a half-size picture. wc_g1_sweep.state reads the lower middle's grey,
    which a dark sleeve with the rifle pushes under its threshold ("open" with the device down; Brotherhood Armor,
    2026-12-11, t4e). Here: the HUD's amber health bar (small 30..230 x 450..500), which only the world view
    shows, and for the faction box both its amber left border (small 219..229 x 210..330: 18 amber pixels in the
    five box pictures of t3s and t4) and its dark inside (small 235..365 x 255..330: all dark in the box
    pictures, about half with the device up, where the device's lit grill falls)."""
    probe = out / "_probe.png"
    shot(str(probe), exe="FalloutNV.exe", scale=0.5)
    a = np.asarray(Image.open(probe.with_name("_probe_small.png")).convert("RGB")).astype(int)
    if amber(a[450:500, 30:230]) > 800:
        return "closed"
    dark = float((a[255:330, 235:365].max(axis=2) < 35).mean())
    return "box" if amber(a[210:330, 219:229]) > 14 and dark > 0.9 else "open"


def amber(a) -> int:
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return int(((r > 150) & (g > 70) & (b < 110) & (r > b + 80)).sum())

HAND = "LeftHand:MUG1"   # combine.HAND_NAME (the second build, G1, "To build, the second time")
READ = [f'printc "{HAND} bit0 %.0f" (Player.GetNifBlockFlag "{HAND}" 0 2)',
        f'printc "{HAND} found %.0f" (Player.GetNifBlockScale "{HAND}" 2)']
DUMP = ['printc "Scene Root children:"', 'ar_dump (player.GetChildBlocks "Scene Root" 2 1)',
        f'printc "{HAND} parents:"', f'ar_dump (player.GetNifBlockParentNodes "{HAND}" 2)']


def reads(shapes):
    return READ + [f'printc "{s} bit0 %.0f found %.0f" (Player.GetNifBlockFlag "{s}" 0 2) '
                   f'(Player.GetNifBlockScale "{s}" 2)' for s in shapes]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("--in-menu", action="store_true")
    p.add_argument("--no-scof", action="store_true")
    p.add_argument("--shape", action="append", default=[], help="a glove shape's name (e.g. LeftGlove:MUG1G0) "
                   "whose bit 0 is read with the hand's; may be given more than once")
    p.add_argument("--dump", action="store_true", help="with the weapon out, dump Scene Root's children and "
                   "the hand's parents into the console file")
    p.add_argument("--slot", action="append", default=[], help="a slot node's name (e.g. 'LeftHand 00053367') "
                   "whose children are dumped with every read; may be given more than once")
    p.add_argument("--settle", type=float, default=0.0, help="seconds to wait after each equip before the "
                   "first picture (G1, \"The sweep's three questions, decided\", item 3 a: no crash in 60 s)")
    p.add_argument("out", type=Path)
    p.add_argument("tag")
    p.add_argument("armors", nargs="+")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    READ_ALL = reads(a.shape) + [line for s in a.slot for line in
                                 (f'printc "{s} children:"', f'ar_dump (player.GetChildBlocks "{s}" 2 1)')]

    def pic(name):
        path = a.out / f"{a.tag}_{name}.png"
        shot(str(path), exe="FalloutNV.exe", scale=0.5)
        print(path, flush=True)

    def con(lines, wait_s=0.5):
        g.console_checked(lines, wait_s=wait_s)

    def equip(fid):
        con([f'printc "== {a.tag} {fid}"', f"player.additem {fid} 1 1", f"player.equipitem {fid} 0 1"], wait_s=1.0)
        wait(2.0)
        if a.settle:
            # the faction outfit box can come later than 2 s (2026-12-11, t4e): the box is looked for after this
            wait(a.settle)
            print(f"{fid}: {a.settle:.0f} s after the equip", flush=True)
        for _ in range(3):              # a Tab on the box was lost once in t4e2 (2026-12-11)
            if state(a.out) != "box":
                break
            g.key(VK_TAB, pause=0.1)
            wait(2.5)
        if state(a.out) != "closed":
            raise SystemExit(f"{fid}: the picture is not the world with the device down after the equip; stopped")

    if not a.no_scof:
        con(['scof "mu_g1_swap.txt"', "tgm"])
    if a.in_menu:
        first, second = a.armors[:2]
        equip(first)
        g.key(VK_TAB, pause=0.1)
        wait(3.0)
        pic(f"{first}_{second}_menu_before")
        con([f'printc "== {a.tag} in menu, {second} put on"', f"player.additem {second} 1 1",
             f"player.equipitem {second} 0 1"] + READ_ALL, wait_s=1.0)
        wait(1.0)
        if state(a.out) == "box":
            print("box after the equip in the menu", flush=True)
        pic(f"{first}_{second}_menu_after")
        g.key(VK_TAB, pause=0.1)
        wait(2.5)
        if state(a.out) == "box":
            g.key(VK_TAB, pause=0.1)
            wait(2.5)
        pic(f"{first}_{second}_menu_down")
        con(READ_ALL)
        g.close()
        return
    for fid in a.armors:
        equip(fid)
        pic(f"{fid}_weapon")
        con([f'printc "-- {fid} weapon"'] + READ_ALL + (DUMP if a.dump else []))
        g.key(VK_TAB, pause=0.1)
        wait(3.0)
        if state(a.out) != "open":
            raise SystemExit(f"{fid}: the device is not up after Tab; stopped")
        pic(f"{fid}_open")
        con([f'printc "-- {fid} open"'] + READ_ALL)
        g.key(VK_TAB, pause=0.1)
        wait(2.5)
        if state(a.out) != "closed":
            raise SystemExit(f"{fid}: the device is not down after the second Tab; stopped")
        pic(f"{fid}_down")
        con([f'printc "-- {fid} down"'] + READ_ALL)
    g.close()


if __name__ == "__main__":
    sys.exit(main())
