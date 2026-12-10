r"""F3 step 5b, item 1 (docs/feature-plan.md, F3, "After step 5"): shoot the lamp 000A6763 with the layer off.

    python tools/wc_f3_lamp.py --mo2 <instance dir> load <out dir>     load F3Lab, tgm, weight, read the lamp and player
    python tools/wc_f3_lamp.py --mo2 <instance dir> read <out dir>     read the lamp and player positions, one picture
    python tools/wc_f3_lamp.py --mo2 <instance dir> stand <out dir> <dist>   put the player <dist> units south of the lamp, facing it
    python tools/wc_f3_lamp.py --mo2 <instance dir> shoot <out dir> <seconds> <pitch counts>   fire at the lamp, reload as needed

PYTHONPATH must contain D:\Projects\universal-modder and this folder. No NPC is placed. The console key is Right Ctrl.
"""
import argparse
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_f3
from fnv_drive import Game
from wc_p3_v16 import Rec

LAMP = "000A6763"
# the lamp ref's place from step 5 (docs/feature-plan.md, F3): a bare form id is not a console reference here
LX, LY, LZ = -32837.0, -24869.0, 5903.0
NAME = "lamp"


def cmd_load(a):
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()

    def resets() -> int:
        try:
            return fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace").count("state reset")
        except OSError:
            return -1
    n0 = resets()
    t_load = time.perf_counter()
    g.console(["load F3Lab"])
    wc_f3.note(out, NAME, "load F3Lab")
    while time.perf_counter() - t_load < 150.0:
        time.sleep(1.0)
        if n0 >= 0 and resets() > n0:
            wc_f3.note(out, NAME, f"state reset {time.perf_counter() - t_load:.1f} s after the load")
            break
    else:
        wc_f3.note(out, NAME, "no new 'state reset' within 150 s; going on")
    time.sleep(3.0)
    g.key("0xA3", 0.1)  # the console stays open after a load
    time.sleep(1.5)
    fd.shot(str(out / f"{NAME}_loaded.png"), exe="FalloutNV.exe", scale=0.5)
    god = wc_f3.god_on(out, NAME, g)
    wc = ["player.GetAV CarryWeight", "player.GetAV InventoryWeight"]
    w = wc_f3.values(wc_f3.con(out, NAME, g, wc + ["player.GetEquippedObject 2"], "weight and armour"), wc)
    c, i = w.get(wc[0]), w.get(wc[1])
    if c is not None and i is not None and i > c - 10:
        wc_f3.con(out, NAME, g, [f"player.ModAV CarryWeight {int(i - c) + 50}"] + wc, "weight raised")
    print(f"tgm: {god}", flush=True)
    if getattr(a, "disable", False):
        # prid selects the ref by form id; the bare `000A6763.cmd` form is not read as a reference here
        lines = wc_f3.con(out, NAME, g, [f"prid {LAMP}", "disable", "GetDisabled", "prid player"], "lamp disabled")
        txt = " ".join(lines)
        wc_f3.note(out, NAME, "lamp disable read: " + ("GetDisabled >> 1" if "GetDisabled >> 1" in txt else "NOT confirmed"))
    cmd_read(a, g)


def cmd_read(a, g=None):
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = g or Game()
    cmds = ["player.GetPos X", "player.GetPos Y", "player.GetPos Z", "player.GetAngle Z", "player.GetAngle X"]
    v = wc_f3.values(wc_f3.con(out, NAME, g, cmds, "lamp and player"), cmds)
    for c in cmds:
        print(f"  {c}: {v.get(c)}", flush=True)
    fd.shot(str(out / f"{NAME}_read.png"), exe="FalloutNV.exe", scale=0.5)
    return v


def cmd_stand(a):
    out: Path = a.out
    g = Game()
    v = cmd_read(a, g)
    lx, ly, lz = LX, LY, LZ
    pz = v.get("player.GetPos Z")
    if pz is None:
        sys.exit("a position was not read")
    wc_f3.con(out, NAME, g, [f"player.SetPos X {lx:.1f}", f"player.SetPos Y {ly - a.dist:.1f}",
                              f"player.SetPos Z {lz + 20:.1f}", "player.SetAngle Z 0"], "stand")
    time.sleep(4.0)
    cmd_read(a, g)


def cmd_look(a):
    """Turn the view by dx, dy counts (third person: 0.063 degrees per count) and keep a picture."""
    g = Game()
    g.turn(a.dx, a.dy, 0.5)
    time.sleep(1.0)
    fd.shot(str(a.out / f"{NAME}_look.png"), exe="FalloutNV.exe", scale=0.5)


def cmd_shoot(a):
    """Bursts of 3 s then a reload; each burst aims at the next (dx, dy) offset of the list and turns back."""
    out: Path = a.out
    offs = [tuple(int(n) for n in o.split(":")) for o in a.aims.split(",")]
    g = Game()
    rec = Rec(out, NAME, a.seconds + 4.0)
    time.sleep(0.5)
    g.key("0x52", 0.1)   # R: the HUD showed an empty magazine (0/300) before the first take
    rec.note("reload before firing", "reload0")
    time.sleep(3.5)
    rec.note("firing starts", "fire")
    t_end = time.perf_counter() + a.seconds
    i = 0
    while time.perf_counter() < t_end:
        dx, dy = offs[i % len(offs)]
        i += 1
        if dx or dy:
            g.turn(dx, dy, 0.3)
        rec.note(f"burst {i} aim {dx}:{dy}", "burst")
        g.c("mdown 800 450 left")
        time.sleep(3.0)
        g.c("mup left")
        if dx or dy:
            g.turn(-dx, -dy, 0.3)
        time.sleep(0.3)
        g.key("0x52", 0.1)   # R, reload
        time.sleep(3.0)
    g.c("mup left")
    rec.note("firing over", "end")
    time.sleep(1.0)
    fd.shot(str(out / f"{NAME}_after.png"), exe="FalloutNV.exe", scale=0.5)
    rec.finish({"seconds": a.seconds, "aims": a.aims})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mo2", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    for n in ("load", "read"):
        sp = sub.add_parser(n)
        sp.add_argument("out", type=Path)
        if n == "load":
            sp.add_argument("--disable", action="store_true", help="disable the lamp 000A6763 after the load")
    st = sub.add_parser("stand")
    st.add_argument("out", type=Path)
    st.add_argument("dist", type=float)
    sh = sub.add_parser("shoot")
    sh.add_argument("out", type=Path)
    sh.add_argument("seconds", type=float)
    sh.add_argument("aims", help="dx:dy,dx:dy,... counts, one per burst, cycled")
    lk = sub.add_parser("look")
    lk.add_argument("out", type=Path)
    lk.add_argument("dx", type=int)
    lk.add_argument("dy", type=int)
    a = p.parse_args()
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"
    {"load": cmd_load, "read": cmd_read, "stand": cmd_stand, "shoot": cmd_shoot, "look": cmd_look}[a.cmd](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
