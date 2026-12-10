r"""F2's second test, item 9 (docs/feature-plan.md, F2, "The design"): Enhanced Movement's body tilt with its lean off.

    python tools/wc_f2_tilt.py --mo2 <instance dir> <out dir> <name> [--shots 8] [--no-aim]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. First person, the 9mm Pistol drawn, a save
loaded, `[Debug] bLog = 1`. Steps: right mouse down (aim; not with --no-aim), 0.8 s, E down, --shots shots (left
mouse 80 ms, 0.35 s apart), then with E and the aim still down the console reads `player.GetActorTiltAngle Y`,
then E up, aim up, 1 s, and the console reads it again. Writes <name>-frames.csv, <name>-actions.txt,
<name>-console.txt and a picture <name>_firing.png after the last shot.
"""
import argparse
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, frame_now, slice_log, wait
from wc_f2 import summary

VK_E = "0x45"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("out", type=Path)
    p.add_argument("name")
    p.add_argument("--shots", type=int, default=8)
    p.add_argument("--no-aim", action="store_true")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    notes, con = [], []

    def note(t):
        notes.append(f"{time.strftime('%H:%M:%S')} {t}")
        print(notes[-1], flush=True)

    f0 = frame_now()
    try:
        if not a.no_aim:
            g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} right")
            note("aim down")
            wait(0.8)
        g.c(f"key {VK_E} down")
        note("E down")
        wait(0.5)
        for _ in range(a.shots):
            g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]}")
            wait(0.08)
            g.c("mup")
            wait(0.35)
        note(f"{a.shots} shots")
        fd.shot(str(a.out / f"{a.name}_firing.png"), exe="FalloutNV.exe", scale=0.5)
        con += wc_s3.console_lines(["player.GetActorTiltAngle Y"], g)
        note("tilt read with E and the aim down")
    finally:
        g.c(f"key {VK_E} up")
        note("E up")
        if not a.no_aim:
            g.c("mup right")
            note("aim up")
    wait(1.0)
    con += wc_s3.console_lines(["player.GetActorTiltAngle Y"], g)
    note("tilt read after")
    f1 = frame_now()
    slice_log(f0, f1, a.out / f"{a.name}-frames.csv")
    (a.out / f"{a.name}-actions.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")
    (a.out / f"{a.name}-console.txt").write_text("\n".join(con) + "\n", encoding="utf-8")
    print("\n".join(line for line in con if ">>" in line))
    print(summary(a.out / f"{a.name}-frames.csv"))
    g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
