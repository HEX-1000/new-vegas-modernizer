r"""P2's item 4j, version 14 (docs/feature-plan.md, "P2", "Test"): a talk, the cut without a talk and the chair,
each with the body turned.

    python tools/wc_p2_talk.py --mo2 <instance dir> place [--x X --y Y --z Z --view DEG]
    python tools/wc_p2_talk.py --mo2 <instance dir> turn --keys S [--hold 1.0] [--x X --y Y --z Z]
    python tools/wc_p2_talk.py --mo2 <instance dir> mark <out dir> <name>
    python tools/wc_p2_talk.py --mo2 <instance dir> finish <out dir> <name>
    python tools/wc_p2_talk.py --mo2 <instance dir> state

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`, `[Turn] bEnable = 1`, third person.

place:  `setpos` to the spot (default: version 13's talk spot east of Easy Pete on the saloon porch, x -67860.7,
        y 3407.1, z 8391.3), the view to --view (default 272.79, where version 13 had the prompt "Talk Easy
        Pete") by the mouse, then a 0.6 s W tap brings the body to the view and `setpos` puts the player back.
turn:   holds --keys for --hold seconds, releases, waits 0.5 s, then `setpos` back to the spot; the body stays
        where the keys turned it and the view where it was.
mark:   notes the frame and the size of NVCombat.log in <out>/<name>.mark and takes <name>_before.png.
finish: writes <name>-frames.csv (from 60 frames before the mark to now), <name>-NVCombat.log (the lines the
        plugin wrote since the mark), <name>_after.png, and prints the plugin's "turn:" lines.
state:  prints view, body, seat_rot, third and turn_mode of the last row.
"""
import argparse
import json
import math
import time
from pathlib import Path

import fnv_drive as fd
import wc_p2
import wc_s3
from fnv_drive import Game, frame_now, last_row, slice_log, wait

SPOT = (-67860.7, 3407.1, 8391.3)
VIEW = 272.79


def deg(v) -> float:
    return math.degrees(float(v)) % 360


def state() -> str:
    r = last_row()
    return (f"frame {r['frame']}: pos {r['pos_x']} {r['pos_y']} {r['pos_z']}, view {deg(r['view_yaw']):.2f}, "
            f"body {deg(r['heading']):.2f}, seat_rot {r['seat_rot']}, third {r['third']}, dialog {r['dialog']}, "
            f"sit {r['sit_proc']}, turn_mode {r['turn_mode']}")


def setpos(g: Game, a):
    wc_s3.console_lines([f"player.setpos x {a.x:.1f}", f"player.setpos y {a.y:.1f}", f"player.setpos z {a.z + 20:.1f}"],
                        g, wait_s=0.8)
    wait(1.5)


def place(g: Game, a):
    if last_row().get("third") != "1":
        g.key(fd.VK_F, pause=2.5)
    setpos(g, a)
    wc_p2.face_view(g, a.view)
    g.change_keys([], [fd.VK_W])
    wait(0.6)
    g.change_keys([fd.VK_W], [])
    wait(1.0)
    setpos(g, a)
    print(state(), flush=True)


def turn(g: Game, a):
    keys = [{"W": fd.VK_W, "A": fd.VK_A, "S": fd.VK_S, "D": fd.VK_D}[k] for k in a.keys.split("+")]
    g.d.focus()
    g.change_keys([], keys)
    wait(a.hold)
    g.change_keys(keys, [])
    wait(0.5)
    setpos(g, a)
    print(state(), flush=True)


def mark(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    g.d.focus()
    fd.shot(str(a.out / f"{a.name}_before.png"), exe="FalloutNV.exe", scale=0.5)
    m = {"frame": frame_now(), "log": fd.PLUGIN_LOG.stat().st_size, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (a.out / f"{a.name}.mark").write_text(json.dumps(m) + "\n", encoding="utf-8")
    print(f"mark {m}; {state()}", flush=True)


def finish(g: Game, a):
    m = json.loads((a.out / f"{a.name}.mark").read_text(encoding="utf-8"))
    g.d.focus()
    fd.shot(str(a.out / f"{a.name}_after.png"), exe="FalloutNV.exe", scale=0.5)
    f1 = frame_now()
    n = slice_log(m["frame"] - 60, f1, a.out / f"{a.name}-frames.csv")
    with open(fd.PLUGIN_LOG, "rb") as fh:
        fh.seek(m["log"])
        new = fh.read().decode("utf-8", "replace")
    (a.out / f"{a.name}-NVCombat.log").write_text(new, encoding="utf-8")
    print(f"{a.name}: frames {m['frame']}..{f1}, {n} rows", flush=True)
    for ln in new.splitlines():
        if "turn:" in ln or "FAULT" in ln:
            print("log:", ln, flush=True)
    print(state(), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("place", "turn"):
        s = sub.add_parser(name)
        s.add_argument("--x", type=float, default=SPOT[0])
        s.add_argument("--y", type=float, default=SPOT[1])
        s.add_argument("--z", type=float, default=SPOT[2])
        if name == "place":
            s.add_argument("--view", type=float, default=VIEW)
        else:
            s.add_argument("--keys", required=True, help="W, A, S, D or a sum like W+D")
            s.add_argument("--hold", type=float, default=1.0)
    for name in ("mark", "finish"):
        s = sub.add_parser(name)
        s.add_argument("out", type=Path)
        s.add_argument("name")
    sub.add_parser("state")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd == "state":
        print(state(), flush=True)
        return
    g = Game()
    {"place": place, "turn": turn, "mark": mark, "finish": finish}[a.cmd](g, a)
    g.close()


if __name__ == "__main__":
    main()
