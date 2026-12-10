r"""F3 step 5b, item 2: loads for the frame pass pair (docs/feature-plan.md, F3, step 4's item 9).

    python tools/wc_f3_frame.py --mo2 <instance dir> cload      `load S0Frame` by console, wait for "state reset"
    python tools/wc_f3_frame.py --mo2 <instance dir> esc <out>  Esc (the pause menu) and a picture, no more

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The wait reads NVCombat.log's "state reset"
count, as `wc_f3.py place --load` does; the seconds from the console line to it are printed.
"""
import argparse
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game


def resets() -> int:
    try:
        return fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace").count("state reset")
    except OSError:
        return -1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mo2", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("cload")
    e = sub.add_parser("esc")
    e.add_argument("out", type=Path)
    a = p.parse_args()
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"
    g = Game()
    if a.cmd == "cload":
        n0 = resets()
        t0 = time.perf_counter()
        g.console(["load S0Frame"])
        print("load S0Frame typed", flush=True)
        while time.perf_counter() - t0 < 150.0:
            time.sleep(1.0)
            if n0 >= 0 and resets() > n0:
                print(f"state reset {time.perf_counter() - t0:.1f} s after the console line", flush=True)
                break
        else:
            print("no new 'state reset' within 150 s", flush=True)
        time.sleep(3.0)
        g.key("0xA3", 0.1)   # the console stays open after a load
        time.sleep(1.5)
    else:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        g.key(fd.VK_ESC, 0.1)
        time.sleep(2.0)
        fd.shot(str(a.out), exe="FalloutNV.exe", scale=0.5)
    return 0


if __name__ == "__main__":
    sys.exit(main())
