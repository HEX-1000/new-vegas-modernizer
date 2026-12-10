r"""P1's second test (2026-11-27): put the player square to the billboard on the road north-east of Primm so that
the crosshair at full aim falls on a chosen spot, and read the wall's distance from the frame log.

    python tools/wc_p1b_place.py probe [--rest]
    python tools/wc_p1b_place.py case <t> <D> <side> <aim_dist> <z> [--cam-up 124.5]

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1` and NVCombat version 10 or later (the d30 and out columns).

probe: full aim for 1.2 s (or no aim with --rest), then prints the frame log row's camera place (out), the
       point under the crosshair (d30) and the distance between them minus aim_dist: the wall's distance from
       the eye.
case:  t is the spot along the board in units (+ is the player's right, 0 the middle of the board's face),
       D the eye's distance from the board, side and aim_dist the camera's (70 and 110 in T-45d, 38 and 45 in
       the jumpsuit), z the height wanted for the crosshair's point. Reads the ground there (JIP
       GetTerrainHeight), sets position, heading (211.03 degrees, square to the board) and a pitch, then
       probes and saves the middle of the full-aim picture as aimcrop.png in the scratch folder given by
       --scratch. The camera drops as the view pitches up, so the point lands 10 to 25 units under z; the
       printed t and z are the real ones.

The board's face was measured from three d30 points (P1, P0, P2 below); they lie on one line. Its lower edge
is at about z 6123. A rock in front of the board's right part pulls the camera in (side_seen 30 to 55 instead
of 70) when the camera's t is above about 75: check side_seen in the output. Set god mode first: geckos
attack the player there.
"""
import argparse
import math
import re
import sys
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, last_row, wait

P1 = (-57988.352, -26534.488)
P0 = (-58053.098, -26495.539)
P2 = (-58119.523, -26455.574)
_dx, _dy = P2[0] - P1[0], P2[1] - P1[1]
_L = math.hypot(_dx, _dy)
U = (_dx / _L, _dy / _L)          # along the board, the player's right when facing it
N = (-U[1], U[0])                 # out of the board's face
if N[0] * (-57265 - P0[0]) + N[1] * (-25664 - P0[1]) < 0:
    N = (-N[0], -N[1])
HEADING = math.degrees(math.atan2(-N[0], -N[1])) % 360


def place(t, d, side):
    sx, sy = P0[0] + U[0] * t, P0[1] + U[1] * t
    return sx + N[0] * d - U[0] * side, sy + N[1] * d - U[1] * side


def f(r, k):
    try:
        return float(r.get(k, "nan"))
    except ValueError:
        return float("nan")


def show(r):
    out = [f(r, k) for k in ("out_x", "out_y", "out_z")]
    d30 = [f(r, k) for k in ("d30_x", "d30_y", "d30_z")]
    dist = math.dist(out, d30)
    ad = f(r, "aim_dist")
    print(f"t {r.get('t')} third {r.get('third')} weapon_out {r.get('weapon_out')} aim_on {r.get('aim_on')} "
          f"u {r.get('u')} fov_out {r.get('fov_out')}")
    print(f"pos {r.get('pos_x')} {r.get('pos_y')} {r.get('pos_z')} heading {r.get('heading')}")
    print(f"cam_side {r.get('cam_side')} side_seen {r.get('side_seen')} pa_scale {r.get('pa_scale')} "
          f"pa_on {r.get('pa_on')} aim_dist {ad} gs_shot_max {r.get('gs_shot_max')}")
    print(f"out {out}  d30 {d30}  view ({r.get('r1')}, {r.get('r4')}, {r.get('r7')})")
    print(f"camera to point {dist:.1f} units; from the eye {dist - ad:.1f} units ({(dist - ad) * 0.01428:.2f} m)")
    return out, d30


def probe(g: Game, rest: bool):
    if not rest:
        g.aim(True)
        wait(1.2)
    r = last_row()
    if not rest:
        g.aim(False)
        wait(0.8)
    show(r)


def case(g: Game, a):
    x, y = place(a.t, a.D, a.side)
    ground = None
    for ln in wc_s3.console_lines([f"GetTerrainHeight {x:.1f} {y:.1f}"], g, wait_s=0.8):
        m = re.search(r"\(Float\) >> (-?[\d.]+)", ln)
        if m:
            ground = float(m.group(1))
    if ground is None:
        sys.exit("no ground height")
    pitch = -math.degrees(math.atan2(a.z - (ground + a.cam_up), a.D + a.aim_dist))   # positive X looks down
    cmds = [f"player.setpos x {x:.1f}", f"player.setpos y {y:.1f}", f"player.setpos z {ground + 8:.1f}",
            f"player.setangle z {HEADING:.2f}", f"player.setangle x {pitch:.2f}"]
    wc_s3.console_lines(cmds, g, wait_s=0.8)
    print(f"ground {ground:.1f}, pitch {pitch:.2f}; " + "; ".join(cmds))
    wait(1.0)
    g.aim(True)
    wait(1.2)
    r = last_row()
    if a.scratch:
        from PIL import Image
        tmp = a.scratch / "aimview.png"
        fd.shot(str(tmp), exe="FalloutNV.exe", scale=1.0)
        Image.open(tmp).crop((660, 340, 1260, 740)).save(a.scratch / "aimcrop.png")
    g.aim(False)
    wait(0.8)
    _, d30 = show(r)
    t_seen = (d30[0] - P0[0]) * U[0] + (d30[1] - P0[1]) * U[1]
    print(f"crosshair point on the board: t {t_seen:.1f} (wanted {a.t}), z {d30[2]:.1f} (wanted {a.z})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, default=Path(r"C:\Modlists\FNV Wild Card"))
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("--scratch", type=Path, help="folder for aimview.png and aimcrop.png")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("probe")
    pr.add_argument("--rest", action="store_true")
    c = sub.add_parser("case")
    for k in ("t", "D", "side", "aim_dist", "z"):
        c.add_argument(k, type=float)
    c.add_argument("--cam-up", type=float, default=124.5, help="camera height above the feet (113 in the jumpsuit)")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    g = Game()
    if a.cmd == "probe":
        probe(g, a.rest)
    else:
        case(g, a)
    g.close()


if __name__ == "__main__":
    main()
