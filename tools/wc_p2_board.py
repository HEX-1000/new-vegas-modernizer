r"""P2's item 4f (docs/feature-plan.md, "P2", "Test"): one shot from the hip with the body turned away from the
view, at the billboard north-east of Primm (tools/wc_p1b_place.py), to see that the hole lands on the crosshair.

    python tools/wc_p2_board.py --mo2 <instance dir> go [--t 0] [--D 80] [--z 6250] [--hour 11] [--near]
    python tools/wc_p2_board.py --mo2 <instance dir> shot <out dir> <name> [--run 0.5] [--pause 0.5]

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`, `[Turn] bEnable = 1`, third person, a weapon drawn, god mode on.

go:   sets GameHour, puts the player at --D units in front of the board's face (t along it, as in
      wc_p1b_place.py, the camera's side 38 of the jumpsuit taken off), on the ground, turns the view square to
      the board with the mouse and pitches it so that the crosshair at rest falls near --z on the board after
      the run of `shot` (the camera 179 units behind the player, 113 over the feet, the player about 110 units
      further back after the run). Prints the frame log's crosshair point.
shot: S held --run seconds (the body turns toward the camera), released, --pause seconds standing, picture
      <name>_before.png, one shot from the hip, 1.5 s, picture <name>_after.png. Writes <name>-frames.csv (the
      frame log from the S press), <name>-actions.txt and a row per picture in rows.csv. Then run
      tools/wc_p1_holes.py on the two pictures with --fov from rows.csv.
"""
import argparse
import csv
import math
import re
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_p1b_place as pb
import wc_p2
import wc_s3
from fnv_drive import Game, Steps, frame_now, last_row, slice_log, wait, VK_S

KEEP = ["frame", "t", "third", "weapon_out", "aim_flag", "fov_out", "heading", "view_yaw", "view_pitch", "body_yaw",
        "seat_rot", "turn_mode", "turn_act", "pos_x", "pos_y", "pos_z", "out_x", "out_y", "out_z", "d30_x", "d30_y",
        "d30_z", "cam_side", "side_seen"]


def crosshair(r):
    d30 = [float(r[k]) for k in ("d30_x", "d30_y", "d30_z")]
    out = [float(r[k]) for k in ("out_x", "out_y", "out_z")]
    t_seen = (d30[0] - pb.P0[0]) * pb.U[0] + (d30[1] - pb.P0[1]) * pb.U[1]
    n_seen = (d30[0] - pb.P0[0]) * pb.N[0] + (d30[1] - pb.P0[1]) * pb.N[1]
    print(f"crosshair point: t {t_seen:.1f} along the board, {n_seen:.1f} off its face, z {d30[2]:.1f}; "
          f"camera {math.dist(out, d30):.1f} units from it; view {math.degrees(float(r['view_yaw'])) % 360:.2f}, "
          f"body {math.degrees(float(r['heading'])) % 360:.2f}, side_seen {r.get('side_seen')}", flush=True)


def go(g: Game, a):
    x, y = pb.place(a.t, a.D, 38.0)
    if not a.near:
        # From far away: the cells have to load before the ground can be read. The first time (2026-11-28,
        # from Goodsprings) the game's "revise your character" box came up during this drop, and the player
        # stayed in the air state (cc_state 2) for minutes, drifting; use --near once the board's cells are in.
        wc_s3.console_lines([f"set GameHour to {a.hour}", f"player.setpos x {x:.1f}", f"player.setpos y {y:.1f}",
                             "player.setpos z 6400"], g, wait_s=1.0)
        wait(6.0)
    ground = None
    for ln in wc_s3.console_lines([f"GetTerrainHeight {x:.1f} {y:.1f}"], g, wait_s=0.8):
        m = re.search(r"\(Float\) >> (-?[\d.]+)", ln)
        if m:
            ground = float(m.group(1))
    if ground is None:
        sys.exit("no ground height")
    d_cam = a.D + 110.0 + 179.0
    pitch = -math.degrees(math.atan2(a.z - (ground + 113.0), d_cam))      # positive X looks down
    # ground + 30: GetTerrainHeight read 8 units under the floor the player stood on (6016.5 for 6008.0), and
    # at ground + 8 the player stayed in the air state.
    wc_s3.console_lines([f"player.setpos x {x:.1f}", f"player.setpos y {y:.1f}", f"player.setpos z {ground + 30:.1f}",
                         f"player.setangle z {pb.HEADING:.2f}", f"player.setangle x {pitch:.2f}"], g, wait_s=0.8)
    wait(1.5)
    wc_p2.face_view(g, pb.HEADING)
    wait(0.8)
    print(f"ground {ground:.1f}, pitch {pitch:.2f}, heading {pb.HEADING:.2f}", flush=True)
    crosshair(last_row())


def pic(g: Game, out: Path, name: str, lines: list):
    g.d.focus()
    fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
    r = last_row()
    new = not (out / "rows.csv").exists()
    with open(out / "rows.csv", "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["picture"] + KEEP)
        if new:
            w.writeheader()
        w.writerow({"picture": name, **{k: r.get(k, "") for k in KEEP}})
    lines.append(f"picture {name}: frame {r.get('frame')} fov_out {r.get('fov_out')}")
    crosshair(r)


def shot(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    g.d.focus()
    f0 = frame_now()
    st = Steps(g, a)
    st.note(f"4f {a.name}: S {a.run} s, release, {a.pause} s, picture, one hip shot, 1.5 s, picture")
    st.note("S down")
    st.down([VK_S])
    wait(a.run)
    st.up([VK_S])
    st.note("S up")
    wait(a.pause)
    pic(g, a.out, f"{a.name}_before", st.lines)
    st.note("shot")
    wc_p2.fire(g)
    wait(1.5)
    pic(g, a.out, f"{a.name}_after", st.lines)
    f1 = frame_now()
    n = slice_log(f0 - 30, f1, a.out / f"{a.name}-frames.csv")
    (a.out / f"{a.name}-actions.txt").write_text(
        f"4f {a.name}, P2 copy, {time.strftime('%Y-%m-%d %H:%M:%S')}, frames {f0}..{f1} ({n} rows)\n"
        + "\n".join(st.lines) + "\n", encoding="utf-8")
    print(f"{a.name}: frames {f0}..{f1}, {n} rows", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    gp = sub.add_parser("go")
    gp.add_argument("--t", type=float, default=0.0)
    gp.add_argument("--D", type=float, default=80.0)
    gp.add_argument("--z", type=float, default=6250.0)
    gp.add_argument("--hour", type=float, default=11.0)
    gp.add_argument("--near", action="store_true", help="the board's cells are loaded: no drop from z 6400")
    sp = sub.add_parser("shot")
    sp.add_argument("out", type=Path)
    sp.add_argument("name")
    sp.add_argument("--run", type=float, default=0.5)
    sp.add_argument("--pause", type=float, default=0.5)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    g = Game()
    if a.cmd == "go":
        go(g, a)
    else:
        shot(g, a)
    g.close()


if __name__ == "__main__":
    main()
