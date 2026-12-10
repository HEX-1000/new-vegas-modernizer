r"""P2's item 4k, version 13 (docs/feature-plan.md, "P2", "Test"): a door to another cell used with the body
turned, and the view behind it.

    python tools/wc_p2_door.py --mo2 <instance dir> place <door ref> <x> <y> <z> <rotz> [--dist 110] [--side 38]
    python tools/wc_p2_door.py --mo2 <instance dir> use <out dir> <name> --keys D [--hold 0.3] [--release-first]

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`, `[Turn] bEnable = 1`, third person.

place: `player.moveto <door ref>` (any cell), then the player --dist units in front of the door (the door's
       rotation z is taken as the way its front faces) and --side units left of its middle line, so that the
       camera's ray (38 units right of the player) meets the door; heading and view toward the door.
use:   holds --keys for --hold seconds, presses E (with the keys still held, or after releasing them and 0.5 s
       standing with --release-first), waits 8 s, then writes <name>-frames.csv, <name>-NVCombat.log (the
       lines the plugin wrote meanwhile), <name>-actions.txt, pictures <name>_before.png and <name>_after.png,
       and prints the rows around the cell change and the plugin's "turn:" lines.

Load doors near Goodsprings' street spot (FalloutNV.esm, read 2026-11-28; ref, position, rotation z, the
destination's heading): 0013005E NVRanchHouseExtDoor -71782 4074 8439 181.1 -> 270.6; 00106373
NVCraftsmanHomeDoor -69255 3594 8379 270.6 -> 270.0; 00103E69 NVCraftsmanHomeDoor -73350 1297 8741 163.4 ->
270.0; 00105228 NVGoodSpringsHomeExtDoor -71524 -1056 8231 0.3 -> 0.0.
"""
import argparse
import math
import time
from pathlib import Path

import fnv_drive as fd
import wc_p2
import wc_s3
from fnv_drive import Game, Steps, frame_now, last_row, slice_log, wait, KEY_NAMES

VK_E = "0x45"
KEYS = {"W": fd.VK_W, "A": fd.VK_A, "S": fd.VK_S, "D": fd.VK_D}


def deg(v) -> float:
    return math.degrees(float(v)) % 360


def place(g: Game, a):
    face = (a.rotz + 180.0) % 360          # the heading that looks at the door's front
    fx, fy = math.sin(math.radians(a.rotz)), math.cos(math.radians(a.rotz))     # out of the door's front
    rx, ry = math.sin(math.radians(face + 90)), math.cos(math.radians(face + 90))  # the player's right
    x = a.x + fx * a.dist - rx * a.side
    y = a.y + fy * a.dist - ry * a.side
    wc_s3.console_lines([f"player.moveto {a.ref}"], g, wait_s=1.0)
    wait(6.0)
    wc_s3.console_lines([f"player.setpos x {x:.1f}", f"player.setpos y {y:.1f}", f"player.setpos z {a.z + 30:.1f}",
                         f"player.setangle z {face:.2f}", "player.setangle x 0"], g, wait_s=0.8)
    wait(1.5)
    wc_p2.face_view(g, face)
    wait(0.8)
    r = last_row()
    print(f"placed at {x:.1f} {y:.1f}, facing {face:.2f}; frame log: pos {r['pos_x']} {r['pos_y']} {r['pos_z']}, "
          f"view {deg(r['view_yaw']):.2f}, body {deg(r['heading']):.2f}, cc_state {r.get('cc_state')}", flush=True)


def use(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    keys = [KEYS[k] for k in a.keys.split("+")]
    log0 = fd.PLUGIN_LOG.stat().st_size
    g.d.focus()
    fd.shot(str(a.out / f"{a.name}_before.png"), exe="FalloutNV.exe", scale=0.5)
    f0 = frame_now()
    st = Steps(g, a)
    st.note(f"4k {a.name}: {a.keys} held {a.hold} s, E {'after release and 0.5 s' if a.release_first else 'with the keys held'}")
    st.note(f"{a.keys} down")
    st.down(keys)
    wait(a.hold)
    if a.release_first:
        st.up(keys)
        st.note(f"{a.keys} up")
        wait(0.5)
    # (no frame log read here: reading the last row of the large log took about 0.7 s and moved the player
    # off the door; the rows before E are in <name>-frames.csv)
    st.tap("E", VK_E, 0.3)
    if not a.release_first:
        st.up(keys)
        st.note(f"{a.keys} up")
    wait(8.0)
    g.d.focus()
    fd.shot(str(a.out / f"{a.name}_after.png"), exe="FalloutNV.exe", scale=0.5)
    f1 = frame_now()
    n = slice_log(f0 - 30, f1, a.out / f"{a.name}-frames.csv")
    with open(fd.PLUGIN_LOG, "rb") as fh:
        fh.seek(log0)
        new = fh.read().decode("utf-8", "replace")
    (a.out / f"{a.name}-NVCombat.log").write_text(new, encoding="utf-8")
    (a.out / f"{a.name}-actions.txt").write_text(
        f"4k {a.name}, P2 copy, {time.strftime('%Y-%m-%d %H:%M:%S')}, frames {f0}..{f1} ({n} rows)\n"
        + "\n".join(st.lines) + "\n", encoding="utf-8")
    print(f"{a.name}: frames {f0}..{f1}, {n} rows", flush=True)
    for ln in new.splitlines():
        if "turn:" in ln or "load" in ln.lower():
            print("log:", ln, flush=True)
    r = last_row()
    print(f"after: pos {r['pos_x']} {r['pos_y']} {r['pos_z']}, view {deg(r['view_yaw']):.2f}, body {deg(r['heading']):.2f}, "
          f"seat {r['seat_rot']}, turn_mode {r['turn_mode']}, third {r['third']}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("place")
    pl.add_argument("ref")
    for k in ("x", "y", "z", "rotz"):
        pl.add_argument(k, type=float)
    pl.add_argument("--dist", type=float, default=110.0)
    pl.add_argument("--side", type=float, default=38.0)
    u = sub.add_parser("use")
    u.add_argument("out", type=Path)
    u.add_argument("name")
    u.add_argument("--keys", required=True, help="W, A, S, D or a sum like W+D")
    u.add_argument("--hold", type=float, default=0.3)
    u.add_argument("--release-first", action="store_true")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    KEY_NAMES[VK_E] = "E"
    g = Game()
    if a.cmd == "place":
        place(g, a)
    else:
        use(g, a)
    g.close()


if __name__ == "__main__":
    main()
