r"""Checks of the two S6 fixes (docs/wildcard-port.md, S6 findings, 2026-11-27) in the FNV Wild Card copy.

    python tools/wc_s6_fixes.py --mo2 <instance dir> con <out.txt> <command> [<command> ...]
    python tools/wc_s6_fixes.py --mo2 <instance dir> shot <out.png>
    python tools/wc_s6_fixes.py --mo2 <instance dir> keys <out dir>

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile.
con: console commands; the lines ConsoleOut.txt gained are appended to <out.txt> (works in the main menu too).
shot: the game window at full size.
keys: M (Stewie's iOpenMapKey) pressed, a picture of the map, Tab to close; then End (ReShade's screenshot key
after the fix). The files in ReShade's Screenshots folder are counted before and after each key; a file End
made is moved into <out dir>. Into <out dir>: keys.txt, map.png.
"""
import argparse
import shutil
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, shot, wait

VK_M, VK_END, VK_TAB = "0x4D", "0x23", "0x09"


def shots_dir() -> Path:
    return fd.GAME_DIR / "Screenshots"


def listing() -> set[str]:
    d = shots_dir()
    return {p.name for p in d.iterdir()} if d.is_dir() else set()


def cmd_keys(a):
    a.out.mkdir(parents=True, exist_ok=True)
    log = []
    g = Game()
    s0 = listing()
    g.key(VK_M, pause=0.1)
    wait(3.0)
    g.close()
    shot(str(a.out / "map.png"), exe="FalloutNV.exe", scale=1.0)
    s1 = listing()
    log.append(f"M: map opened; files in Screenshots {len(s0)} -> {len(s1)}, new {sorted(s1 - s0)}")
    g = Game()
    g.key(VK_TAB, pause=0.1)
    wait(2.5)
    s2 = listing()
    g.key(VK_END, pause=0.1)
    wait(3.0)
    g.close()
    s3 = listing()
    new = sorted(s3 - s2)
    log.append(f"End: files in Screenshots {len(s2)} -> {len(s3)}, new {new}")
    for name in new:
        shutil.move(str(shots_dir() / name), str(a.out / name))
        log.append(f"moved {name} to {a.out}")
    (a.out / "keys.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("con")
    c.add_argument("out", type=Path)
    c.add_argument("commands", nargs="+")
    s = sub.add_parser("shot")
    s.add_argument("out")
    k = sub.add_parser("keys")
    k.add_argument("out", type=Path)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd == "con":
        lines = wc_s3.console_lines(a.commands, Game(), wait_s=0.8)
        with open(a.out, "a", encoding="utf-8") as fh:
            fh.write(f"== {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(lines) + "\n")
        print("\n".join(lines))
    elif a.cmd == "shot":
        g = Game()
        g.close()
        shot(a.out, exe="FalloutNV.exe", scale=1.0)
        print(a.out)
    else:
        cmd_keys(a)


if __name__ == "__main__":
    main()
