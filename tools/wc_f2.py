r"""F2, leaning (docs/feature-plan.md, "F2. Leaning"): in-game checks in the FNV Wild Card copy.

    python tools/wc_f2.py --mo2 <instance dir> hold <out dir> <name> --keys Q [E ...] [--hold 2.0] [--after 1.5]
                          [--aim] [--fire] [--tap] [--key-up-late 1.0]
    python tools/wc_f2.py --mo2 <instance dir> scan <out dir> <name> --counts 20 --steps 12 [--start -120]
    python tools/wc_f2.py --mo2 <instance dir> pic <out dir> <name>
    python tools/wc_f2.py --mo2 <instance dir> state
    python tools/wc_f2.py summary <frames.csv>

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
NVCombat's `[Debug] bLog = 1` and `bLogMove = 1`, a save loaded. The console is on Right Ctrl.

hold:  a picture (<name>_before), then right mouse down with --aim (0.8 s before the keys), left mouse down
       with --fire, the keys down for --hold seconds (a picture <name>_held 0.3 s before they go up), keys up,
       mouse up, --after seconds, a picture (<name>_after). --tap: the keys are tapped (80 ms) instead and the
       held picture comes 0.15 s after the tap. --key-up-late s (with --aim): the aim goes up while the keys are
       still down and the keys s seconds later (F2's second test, item 5). Writes <name>-frames.csv and prints
       the summary.
scan:  for the contextual lean (B42 leans by itself when aim starts close to a corner): the view is turned
       --start counts, then for each of --steps steps: right mouse down, 0.9 s, the last frame log row read,
       a picture <name>_<k>, right mouse up, 0.6 s, the view turned --counts counts. Prints roll and side per step.
state: the newest frame log row's roll, side, position, heading, view, third, weapon_out, dialog.
summary: per frame-log slice: roll (degrees, from the camera's right axis: asin(r6)), side (camera minus player
       position along the camera's right axis, units), the player's travel from the first row.

The camera's rotation in the frame log: column 0 (r0, r3, r6) is the right axis, column 1 (r1, r4, r7) the view
direction, column 2 the up axis (checked 2026-11-29 on a first-person row of p2/v13: column 1 matches the
heading and the pitch). Roll is positive when the right side of the picture is up, i.e. a lean to the left.
"""
import argparse
import csv
import math
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, frame_now, last_row, slice_log, wait

VKS = {"Q": "0x51", "E": "0x45", "W": "0x57", "A": "0x41", "S": "0x53", "D": "0x44", "R": "0x52", "F": "0x46"}


def roll_side(r: dict) -> tuple[float, float]:
    r6 = float(r["r6"])
    roll = math.degrees(math.asin(max(-1.0, min(1.0, r6))))
    rx, ry = float(r["r0"]), float(r["r3"])
    n = math.hypot(rx, ry) or 1.0
    side = ((float(r["cam_x"]) - float(r["pos_x"])) * rx + (float(r["cam_y"]) - float(r["pos_y"])) * ry) / n
    return roll, side


def describe(r: dict) -> str:
    roll, side = roll_side(r)
    return (f"frame {r['frame']}: roll {roll:+.2f}, side {side:+.1f}, pos {float(r['pos_x']):.1f} "
            f"{float(r['pos_y']):.1f} {float(r['pos_z']):.1f}, heading {math.degrees(float(r['heading'])) % 360:.2f}, "
            f"view {math.degrees(float(r['view_yaw'])) % 360:.2f}, third {r['third']}, weapon_out {r['weapon_out']}, "
            f"dialog {r['dialog']}")


def summary(path: Path) -> str:
    with open(path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("have_cam") == "1"]
    if not rows:
        return f"{path.name}: no camera rows"
    vals = [roll_side(r) for r in rows]
    rolls = [v[0] for v in vals]
    sides = [v[1] for v in vals]
    x0, y0 = float(rows[0]["pos_x"]), float(rows[0]["pos_y"])
    travel = [math.hypot(float(r["pos_x"]) - x0, float(r["pos_y"]) - y0) for r in rows]
    i_max = max(range(len(rows)), key=lambda i: abs(rolls[i] - rolls[0]))
    j_max = max(range(len(rows)), key=lambda i: abs(sides[i] - sides[0]))
    lines = [
        f"{path.name}: {len(rows)} rows, frames {rows[0]['frame']} to {rows[-1]['frame']}",
        f"  roll first {rolls[0]:+.2f}, last {rolls[-1]:+.2f}, largest change {rolls[i_max] - rolls[0]:+.2f} "
        f"at frame {rows[i_max]['frame']} (min {min(rolls):+.2f}, max {max(rolls):+.2f})",
        f"  side first {sides[0]:+.1f}, last {sides[-1]:+.1f}, largest change {sides[j_max] - sides[0]:+.1f} "
        f"at frame {rows[j_max]['frame']}",
        f"  travel from the first row: last {travel[-1]:.1f}, largest {max(travel):.1f}; "
        f"third {sorted(set(r['third'] for r in rows))}, dialog {sorted(set(r['dialog'] for r in rows))}, "
        f"weapon_out {sorted(set(r['weapon_out'] for r in rows))}",
    ]
    return "\n".join(lines)


def pic(g: Game, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    g.d.focus()
    path = out / f"{name}.png"
    fd.shot(str(path), exe="FalloutNV.exe", scale=0.5)
    print(path, flush=True)


def cmd_hold(g: Game, a):
    vks = [VKS[k.upper()] for k in a.keys if k.upper() != "NONE"]   # NONE: aim or fire only, no key
    if a.key_up_late is not None and (not a.aim or a.tap or a.hold < 1.0):
        sys.exit("--key-up-late needs --aim and a hold of 1 s or more, without --tap")
    a.out.mkdir(parents=True, exist_ok=True)
    f0 = frame_now()
    pic(g, a.out, f"{a.name}_before")
    notes = [f"{time.strftime('%H:%M:%S')} start, frame {f0}"]
    if a.aim:
        g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} right")
        notes.append(f"{time.strftime('%H:%M:%S')} aim down")
        wait(0.8)
    if a.fire:
        g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]}")
        notes.append(f"{time.strftime('%H:%M:%S')} fire down")
    if a.tap:
        for vk in vks:
            g.c(f"key {vk} down")
        wait(0.08)
        for vk in vks:
            g.c(f"key {vk} up")
        notes.append(f"{time.strftime('%H:%M:%S')} tap {'+'.join(a.keys)}")
        wait(0.15)
        pic(g, a.out, f"{a.name}_held")
    elif a.hold < 1.0:
        # A picture takes about a second, so a short press gets its picture after the release.
        for vk in vks:
            g.c(f"key {vk} down")
        wait(a.hold)
        for vk in vks:
            g.c(f"key {vk} up")
        notes.append(f"{time.strftime('%H:%M:%S')} pressed {'+'.join(a.keys)} for {a.hold:g} s")
        pic(g, a.out, f"{a.name}_held")
    elif a.key_up_late is not None:
        # F2 item 5: the aim goes up while the keys are still down, the keys --key-up-late seconds later.
        for vk in vks:
            g.c(f"key {vk} down")
        notes.append(f"{time.strftime('%H:%M:%S')} down {'+'.join(a.keys)}")
        wait(max(0.0, a.hold - 0.3))
        pic(g, a.out, f"{a.name}_held")
        wait(0.3)
        g.c("mup right")
        notes.append(f"{time.strftime('%H:%M:%S')} aim up, keys still down")
        wait(a.key_up_late)
        for vk in vks:
            g.c(f"key {vk} up")
        notes.append(f"{time.strftime('%H:%M:%S')} up {'+'.join(a.keys)}")
    else:
        for vk in vks:
            g.c(f"key {vk} down")
        notes.append(f"{time.strftime('%H:%M:%S')} down {'+'.join(a.keys)}")
        wait(max(0.0, a.hold - 0.3))
        pic(g, a.out, f"{a.name}_held")
        wait(0.3)
        for vk in vks:
            g.c(f"key {vk} up")
        notes.append(f"{time.strftime('%H:%M:%S')} up {'+'.join(a.keys)}")
    if a.fire:
        g.c("mup")
        notes.append(f"{time.strftime('%H:%M:%S')} fire up")
    if a.aim and a.key_up_late is None:
        g.c("mup right")
        notes.append(f"{time.strftime('%H:%M:%S')} aim up")
    wait(a.after)
    pic(g, a.out, f"{a.name}_after")
    f1 = frame_now()
    n = slice_log(f0, f1, a.out / f"{a.name}-frames.csv")
    notes.append(f"{time.strftime('%H:%M:%S')} end, frame {f1}, {n} rows")
    (a.out / f"{a.name}-actions.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")
    print(summary(a.out / f"{a.name}-frames.csv"), flush=True)
    print(describe(last_row()), flush=True)


def cmd_scan(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    f0 = frame_now()
    if a.start:
        g.turn(a.start, 0, 0.4)
        wait(0.5)
    res = []
    for k in range(a.steps):
        g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} right")
        wait(0.9)
        r = last_row()
        pic(g, a.out, f"{a.name}_{k:02d}")
        g.c("mup right")
        line = f"step {k}: {describe(r)}"
        print(line, flush=True)
        res.append(line)
        wait(0.6)
        g.turn(a.counts, 0, 0.25)
        wait(0.4)
    f1 = frame_now()
    slice_log(f0, f1, a.out / f"{a.name}-frames.csv")
    (a.out / f"{a.name}-steps.txt").write_text("\n".join(res) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hold")
    h.add_argument("out", type=Path)
    h.add_argument("name")
    h.add_argument("--keys", nargs="+", required=True)
    h.add_argument("--hold", type=float, default=2.0)
    h.add_argument("--after", type=float, default=1.5)
    h.add_argument("--aim", action="store_true")
    h.add_argument("--fire", action="store_true")
    h.add_argument("--tap", action="store_true")
    h.add_argument("--key-up-late", type=float, default=None,
                   help="with --aim: the aim goes up first, the keys this many seconds later (F2 item 5)")
    s = sub.add_parser("scan")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s.add_argument("--counts", type=int, default=20)
    s.add_argument("--steps", type=int, default=12)
    s.add_argument("--start", type=int, default=0)
    pc = sub.add_parser("pic")
    pc.add_argument("out", type=Path)
    pc.add_argument("name")
    sub.add_parser("state")
    sm = sub.add_parser("summary")
    sm.add_argument("frames", type=Path)
    a = p.parse_args()
    if a.cmd == "summary":
        print(summary(a.frames))
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd == "state":
        print(describe(last_row()))
        return 0
    g = Game()
    try:
        {"hold": cmd_hold, "scan": cmd_scan, "pic": lambda g, a: pic(g, a.out, a.name)}[a.cmd](g, a)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
