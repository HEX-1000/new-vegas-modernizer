r"""Start A of Modern's mods into needs-on (docs/modern-into-needs-on.md, Part 2): small driven steps for the items
that wc_final.py's legs do not cover (the HUD, the needs icons, the compass, the menus, the crosshair sheet). It never
starts or closes the game and types no `load`.

    python tools/wc_ma.py --mo2 <instance dir> --out <folder> step <name> [--con <line> ...] [--key <vk>[:<s>] ...]
                          [--click <x> <y>] [--wait <s>] [--pic] [--drawn 0|1]
    python tools/wc_ma.py --mo2 <instance dir> --out <folder> turn8 <prefix>
    python tools/wc_ma.py --mo2 <instance dir> --out <folder> jdc <label> <min> <max> <width>

step: --drawn first (R tap to draw, R held to holster, read back by `player.IsWeaponOut`), then the console lines in
one console opening, then the keys in order (`0x52` taps, `0x52:1.2` holds 1.2 s), then the wait, then a picture
<name>.png when --pic. Console answers go to <out>\ma-console.txt.
turn8: the heading read, then `player.SetAngle Z` to it plus 0, 45, ... 315 with a picture each (<prefix>_000.png to
<prefix>_315.png), then the first heading back.
jdc: the weapon drawn; JDCLengthMin, JDCLengthMax, JDCWidth set and `set JDC.iSettingUpdate to 1` (the sizes reach
the HUD only with that flag, docs/wildcard-port.md S2b); pictures <label>_stand, <label>_aim (right button held
1.2 s), <label>_run (W held 1.2 s); the player put back on the spot of before the run.

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The console is on Right Ctrl.
"""
import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"D:\Projects\universal-modder"]

import fnv_drive as fd  # noqa: E402
import wc_f3  # noqa: E402
from wc_f3 import values  # noqa: E402

VK_CONSOLE = "0xA3"
LOG = "ma"
PX_PER_COUNT = (1.50, 1.14)   # wc_final.py: screen pixels per mouse count in the game's menus


class Run:
    def __init__(self, a):
        self.out: Path = a.out
        fd.VK_CONSOLE = VK_CONSOLE
        self.g = fd.Game()

    def note(self, text: str):
        wc_f3.note(self.out, LOG, text)

    def con(self, cmds: list[str], label: str) -> list[str]:
        return wc_f3.con(self.out, LOG, self.g, cmds, label)

    def read(self, cmds: list[str], label: str) -> dict:
        return values(self.con(cmds, label), cmds)

    def pic(self, name: str):
        fd.shot(str(self.out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
        self.note(f"picture {name}.png")

    def key(self, spec: str):
        vk, _, hold = spec.partition(":")
        if hold:
            self.g.c(f"hold {vk} {int(float(hold) * 1000)}")
            time.sleep(float(hold) + 0.2)
        else:
            self.g.key(vk)
        self.note(f"key {spec}")

    def click(self, x: int, y: int):
        """The game's cursor homed at the top left, moved by relative counts (wc_final.Ctx.cursor_to), clicked."""
        for _ in range(8):
            self.g.c("rel -600 -600")
            time.sleep(0.03)
        time.sleep(0.3)
        cx, cy = round(x / PX_PER_COUNT[0]), round(y / PX_PER_COUNT[1])
        n = max(1, -(-max(abs(cx), abs(cy)) // 150))
        for k in range(n):
            self.g.c(f"rel {round(cx * (k + 1) / n) - round(cx * k / n)} {round(cy * (k + 1) / n) - round(cy * k / n)}")
            time.sleep(0.03)
        time.sleep(0.3)
        self.g.c(f"mdown {x} {y} left")
        time.sleep(0.15)
        self.g.c("mup left")
        self.note(f"click {x} {y}")

    def drawn(self, want: bool):
        for _ in range(3):
            v = self.read(["player.IsWeaponOut"], "weapon out?").get("player.IsWeaponOut")
            if v == float(want):
                self.note(f"weapon out {int(want)}")
                return
            if want:
                self.g.key(fd.VK_R)
            else:
                self.g.c(f"hold {fd.VK_R} 1200")
            time.sleep(2.5)
        sys.exit(f"IsWeaponOut did not become {int(want)}")

    def spot(self) -> list:
        cmds = ["player.GetPos X", "player.GetPos Y", "player.GetPos Z", "player.GetAngle Z"]
        v = self.read(cmds, "spot")
        return [v.get(c) for c in cmds]

    def close(self):
        self.g.close()


def cmd_step(r: Run, a):
    if a.drawn is not None:
        r.drawn(bool(a.drawn))
    if a.con:
        r.con(a.con, a.name)
    for k in a.key or []:
        r.key(k)
    if a.click:
        r.click(*a.click)
    if a.wait:
        time.sleep(a.wait)
    if a.pic:
        r.pic(a.name)


def cmd_turn8(r: Run, a):
    h0 = r.spot()[3]
    if h0 is None:
        sys.exit("the heading was not read")
    for i in range(8):
        deg = i * 45
        r.con([f"player.SetAngle Z {(h0 + deg) % 360:.1f}"], f"heading +{deg}")
        time.sleep(1.2)
        r.pic(f"{a.prefix}_{deg:03d}")
    r.con([f"player.SetAngle Z {h0:.1f}"], "heading back")


def cmd_jdc(r: Run, a):
    r.drawn(True)
    r.con([f"set JDCLengthMin to {a.min}", f"set JDCLengthMax to {a.max}", f"set JDCWidth to {a.width}",
           "set JDC.iSettingUpdate to 1"], f"JDC {a.label}: {a.min} / {a.max} / {a.width}")
    time.sleep(1.5)
    pos = r.spot()
    r.pic(f"{a.label}_stand")
    r.g.aim(True)
    time.sleep(1.2)
    r.pic(f"{a.label}_aim")
    r.g.aim(False)
    time.sleep(1.5)
    r.g.change_keys([], [fd.VK_W])
    time.sleep(1.2)
    r.pic(f"{a.label}_run")
    r.g.change_keys([fd.VK_W], [])
    time.sleep(1.0)
    if None not in pos:
        r.con([f"player.SetPos X {pos[0]}", f"player.SetPos Y {pos[1]}", f"player.SetPos Z {pos[2]}",
               f"player.SetAngle Z {pos[3]}"], "back on the spot")
        time.sleep(1.5)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("step")
    s.add_argument("name")
    s.add_argument("--con", action="append")
    s.add_argument("--key", action="append")
    s.add_argument("--click", type=int, nargs=2, metavar=("X", "Y"), help="a left click at screen pixels, after the keys")
    s.add_argument("--wait", type=float, default=0.0)
    s.add_argument("--pic", action="store_true")
    s.add_argument("--drawn", type=int, choices=[0, 1])
    t = sub.add_parser("turn8")
    t.add_argument("prefix")
    j = sub.add_parser("jdc")
    j.add_argument("label")
    j.add_argument("min", type=int)
    j.add_argument("max", type=int)
    j.add_argument("width", type=int)
    a = p.parse_args(argv)
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    r = Run(a)
    try:
        {"step": cmd_step, "turn8": cmd_turn8, "jdc": cmd_jdc}[a.cmd](r, a)
    finally:
        r.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
