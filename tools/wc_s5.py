"""Reads and the sprint of port step S5, needs off (docs/wildcard-port.md S5 items 2 and 3), FNV Wild Card copy.

    python tools/wc_s5.py --mo2 <instance dir> read <out.txt> <label>
    python tools/wc_s5.py --mo2 <instance dir> sprint <out dir> [--seconds 20] [--deg-per-count D]

PYTHONPATH must contain D:\\Projects\\universal-modder and this folder. The game runs the copy profile, a save is
loaded and the player stands in the world.

read: the three needs rates (`GetGameSetting`), the three needs (`player.getav`), GameHour and GameDaysPassed;
the lines ConsoleOut.txt gained are appended to <out.txt> under "== <label>, <time>".
sprint: the player put on wc_s3.py's street spot (third person, holstered, facing east), the needs read, then
Left Shift (Enhanced Movement's sprint) and W held for --seconds, the view turned 180 degrees at half time so
that the player comes back along the street; the needs read again. Into <out dir>: sprint-reads.txt (both
reads), sprint-frames.csv (the frame log's rows of the hold), sprint-actions.txt.
"""
import argparse
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, frame_now, slice_log, wait, VK_W, VK_LSHIFT

READS = ["GetGameSetting fHCStarvationRate", "GetGameSetting fHCDehydrationRate",
         "GetGameSetting fHCSleepDeprivationRate", "player.getav Hunger", "player.getav Dehydration",
         "player.getav SleepDeprevation", "show GameHour", "show GameDaysPassed", "player.IsHardcore"]


def read(g: Game, out: Path, label: str, cmds=READS) -> list[str]:
    lines = wc_s3.console_lines(cmds, g, wait_s=0.8)
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(f"== {label}, {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        fh.write("\n".join(lines) + "\n")
    print(f"== {label}", flush=True)
    print("\n".join(lines), flush=True)
    return lines


def cmd_read(a):
    read(Game(), a.out, a.label)


def cmd_sprint(a):
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    t0 = time.perf_counter()
    notes: list[str] = []

    def note(text: str):
        notes.append(f"{time.perf_counter() - t0:7.2f}  {text}")
        print(notes[-1], flush=True)

    wc_s3.reset(g)
    note("on the street spot, facing east")
    reads = a.out / "sprint-reads.txt"
    read(g, reads, "before the sprint")
    wait(1.5)
    f0 = frame_now()
    note(f"sprint keys down (frame {f0})")
    g.change_keys([], [VK_LSHIFT, VK_W])
    half = a.seconds / 2
    wait(half - 0.5)
    note("turn 180 degrees, keys held")
    g.turn(round(180 / wc_s3.DEG_PER_COUNT), 0, 1.0)
    wait(a.seconds - half - 0.5)
    g.change_keys([VK_W, VK_LSHIFT], [])
    f1 = frame_now()
    note(f"keys released (frame {f1})")
    wait(2.0)
    read(g, reads, "after the sprint")
    n = slice_log(f0, f1, a.out / "sprint-frames.csv")
    note(f"{n} frame rows written")
    (a.out / "sprint-actions.txt").write_text(
        f"wc_s5.py sprint, {time.strftime('%Y-%m-%d %H:%M:%S')}, {a.seconds:g} s, degrees per count "
        f"{wc_s3.DEG_PER_COUNT:.5f}\n" + "\n".join(notes) + "\n", encoding="utf-8")
    g.close()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("out", type=Path)
    r.add_argument("label")
    s = sub.add_parser("sprint")
    s.add_argument("out", type=Path)
    s.add_argument("--seconds", type=float, default=20.0)
    s.add_argument("--deg-per-count", type=float, default=0.06303,
                   help="third person at FOV 90 in the copy (S3's calib)")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd == "sprint":
        wc_s3.DEG_PER_COUNT = a.deg_per_count
        cmd_sprint(a)
    else:
        cmd_read(a)


if __name__ == "__main__":
    main()
