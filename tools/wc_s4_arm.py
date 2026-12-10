"""S4, the leather arm (docs/wildcard-port.md S4, MODLOG 2026-11-27): the first-person left arm with the
Pip-Boy closed and open, in several armors.

    python tools/wc_s4_arm.py --mo2 <instance dir> <out dir> <tag> [armor ...]

The game must stand in the world in first person (FNV Wild Card: `Save 2`). For each armor (a name below or a
form ID): add and equip it by console (checked), a picture with the device closed, Tab, a picture while it
rises and one when it is up, Tab. Pictures: <out dir>/<tag>_<armor>_{closed,rising,open}.png (+ _small).

PYTHONPATH must contain D:\\Projects\\universal-modder. The console is on Right Ctrl in this list.
"""
import argparse
import sys
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, shot, wait

VK_TAB = "0x09"
ARMORS = {"leather": "00020423", "metal": "0003307F", "vault21": "00104184"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("out", type=Path)
    p.add_argument("tag")
    p.add_argument("armors", nargs="*", default=list(ARMORS))
    p.add_argument("--open-wait", type=float, default=3.0, help="seconds from Tab to the 'open' picture")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()

    def pic(name: str):
        path = a.out / f"{a.tag}_{name}.png"
        shot(str(path), exe="FalloutNV.exe", scale=0.5)
        print(path, flush=True)

    for armor in a.armors:
        fid = ARMORS.get(armor, armor)
        g.console_checked([f"player.additem {fid} 1 1", f"player.equipitem {fid} 0 1"], wait_s=1.0)
        wait(2.0)
        pic(f"{armor}_closed")
        g.key(VK_TAB, pause=0.1)
        wait(0.5)
        pic(f"{armor}_rising")
        wait(max(0.0, a.open_wait - 0.5))
        pic(f"{armor}_open")
        g.key(VK_TAB, pause=0.1)
        wait(2.0)
    g.close()


if __name__ == "__main__":
    sys.exit(main())
