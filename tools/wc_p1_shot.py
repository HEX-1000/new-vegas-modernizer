r"""P1 (plugin version 9): one shot at full aim, a picture before and after it, to see whether the hit lands
where the crosshair is (docs/feature-plan.md, P1, test item 3).

    python tools/wc_p1_shot.py --mo2 <instance dir> <out dir> <name> [--up N] [--right N] [--shots N]
                               [--gap 1.2] [--hold 1.2]

--up and --right move the view by mouse counts first (negative: down, left). The weapon must be drawn.
--shots fires that many shots, --gap seconds apart, with the aim held throughout. Pictures
<name>_before.png and <name>_after.png, each with a frame log row in <out dir>/rows.csv (wc_pa_aim.pic).
"""
import argparse
from pathlib import Path

import fnv_drive as fd
import wc_pa_aim as pa
from fnv_drive import CENTER, Game, wait


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("out", type=Path)
    p.add_argument("name")
    p.add_argument("--up", type=int, default=0)
    p.add_argument("--right", type=int, default=0)
    p.add_argument("--shots", type=int, default=1)
    p.add_argument("--gap", type=float, default=1.2)
    p.add_argument("--hold", type=float, default=1.2)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    if a.up or a.right:
        g.turn(a.right, -a.up, 0.4)
        wait(0.5)
    g.aim(True)
    wait(a.hold)
    pa.pic(a, g, f"{a.name}_before")
    for i in range(a.shots):
        if i:
            wait(a.gap)
        g.c(f"mdown {CENTER[0]} {CENTER[1]} left")
        wait(0.08)
        g.c("mup left")
        pa.log(a, f"shot {i + 1}")
    wait(0.6)
    pa.pic(a, g, f"{a.name}_after")
    g.aim(False)
    wait(1.0)
    g.close()


if __name__ == "__main__":
    main()
