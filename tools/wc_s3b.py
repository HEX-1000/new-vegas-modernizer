"""The shoulder swap of port step S3b (docs/wildcard-port.md, S3b items 6 and 7) in the FNV Wild Card copy.

    python tools/wc_s3b.py --mo2 <instance dir> [--deg-per-count D] stills <out dir>
    python tools/wc_s3b.py --mo2 <instance dir> [--deg-per-count D] cases <out dir>
    python tools/wc_s3b.py --mo2 <instance dir> [--deg-per-count D] wall <out dir>
    python tools/wc_s3b.py --mo2 <instance dir> [--deg-per-count D] clip <out dir>

PYTHONPATH must contain D:\\Projects\\universal-modder and this folder. The game runs the copy profile with
NVCombat version 8 and a save is loaded. X is the swap key (`[Camera] iSwapKey = 45`, virtual key 0x58); a
press is sent as a 120 ms hold so that a read once per camera frame sees it.

stills: on the street spot of wc_s3.py (third person, holstered, facing east): rest on the right shoulder,
X, rest on the left, X, rest on the right; X again, pistol drawn, full aim on the left; the rifle added,
drawn, full aim on the left, X, full aim on the right; X back to the right, rifle holstered.
cases: X during a view switch (F and X 0.05 s apart, both ways); X in first person; X with the Pip-Boy up in
third person; the console opened, x typed and removed, closed. The shoulder is put back on the right
between cases.
wall: seated on the porch chair 00106348 (back to the wall), a short W to stand, the view turned 90 degrees
left so that the wall is on the left; rest on the right, X, rest on the left, pistol aim on the left, X.
clip: one recording at the street spot: X at rest both ways, the pistol drawn, aim, X while aiming, aim out
and in again on the left, X back.

Every step writes the frame log's newest row (cam_side, swap_key, console, third, aim_on, u) and the new
"shoulder swap" lines of NVCombat.log into <out dir>/<command>-actions.txt; pictures at full size (and
half size); <command>-frames.csv holds the frame log's rows of the command.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, last_row, frame_now, slice_log, shot, wait, PISTOL, RIFLE, VK_R, VK_F, VK_W

HERE = Path(__file__).resolve().parent
VK_X = "0x58"
VK_TAB = "0x09"
VK_BACK = "0x08"
CHAIR = "00106348"   # a porch chair against a wall (S2: player.moveto seats the player)
ROW_KEYS = ["frame", "t", "third", "weapon_out", "aim_on", "u", "cam_side", "swap_key", "console", "fov_out",
            "gs_pos_x"]


class Run:
    def __init__(self, a, name: str):
        self.a, self.name = a, name
        self.g = Game()
        self.lines: list[str] = []
        self.t0 = time.perf_counter()
        a.out.mkdir(parents=True, exist_ok=True)
        self.log_pos = fd.PLUGIN_LOG.stat().st_size
        self.f0 = frame_now()

    def note(self, text: str):
        self.lines.append(f"{time.perf_counter() - self.t0:7.2f}  {text}")
        print(self.lines[-1], flush=True)

    def row(self, label: str):
        r = last_row()
        self.note(f"row {label}: " + ", ".join(f"{k} {r.get(k, '')}" for k in ROW_KEYS))
        with open(fd.PLUGIN_LOG, "rb") as fh:
            fh.seek(self.log_pos)
            new = fh.read().decode("utf-8", "replace").splitlines()
            self.log_pos = fh.tell()
        for ln in new:
            if "swap" in ln or "FAULT" in ln:
                self.note("log: " + ln.strip())

    def pic(self, name: str):
        self.g.d.focus()
        shot(str(self.a.out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
        self.note(f"picture {name}")

    def x(self, label: str, settle: float = 0.6):
        self.g.c(f"hold {VK_X} 120")
        self.note(f"X ({label})")
        wait(settle)

    def aim(self, down: bool, settle: float = 0.8):
        self.g.aim(down)
        self.note("aim " + ("down" if down else "up"))
        wait(settle)

    def right_shoulder(self):
        """Back on the right shoulder if the newest row says left."""
        if float(last_row().get("cam_side", "38")) < 0:
            self.x("back to the right")
            wait(0.4)

    def finish(self):
        f1 = frame_now()
        n = slice_log(self.f0 - 60, f1, self.a.out / f"{self.name}-frames.csv")
        head = [f"wc_s3b.py {self.name}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
                f"frames {self.f0}..{f1} ({n} rows in {self.name}-frames.csv, from 60 frames before)",
                "seconds from the start, step:"]
        (self.a.out / f"{self.name}-actions.txt").write_text("\n".join(head + self.lines) + "\n", encoding="utf-8")
        self.g.close()


def cmd_stills(a):
    r = Run(a, "stills")
    g = r.g
    wc_s3.reset(g, wc_s3.START)
    r.right_shoulder()
    wait(1.0)
    r.row("rest, right")
    r.pic("rest_right")
    r.x("to the left", settle=1.0)
    r.row("rest, left")
    r.pic("rest_left")
    r.x("to the right", settle=1.0)
    r.row("rest, right again")
    r.pic("rest_right2")
    r.x("to the left", settle=0.8)
    g.console_checked([f"player.equipitem {PISTOL}"], wait_s=0.8)
    wait(1.0)
    wc_s3.set_drawn(g, True)
    r.row("pistol drawn, left")
    r.pic("pistol_rest_left")
    r.aim(True, settle=1.0)
    r.row("pistol full aim, left")
    r.pic("pistol_aim_left")
    r.aim(False, settle=1.0)
    g.console_checked([f"player.additem {RIFLE} 1", f"player.equipitem {RIFLE}"], wait_s=0.8)
    wait(1.5)
    wc_s3.set_drawn(g, True)
    r.row("rifle drawn")
    r.aim(True, settle=1.0)
    r.row("rifle full aim, left")
    r.pic("rifle_aim_left")
    r.x("to the right while aiming", settle=1.0)
    r.row("rifle full aim, right")
    r.pic("rifle_aim_right")
    r.aim(False, settle=1.0)
    g.console_checked([f"player.equipitem {PISTOL}"], wait_s=0.8)
    wait(1.0)
    wc_s3.set_drawn(g, True)
    r.aim(True, settle=1.0)
    r.row("pistol full aim, right")
    r.pic("pistol_aim_right")
    r.aim(False, settle=1.0)
    wc_s3.set_drawn(g, False)
    r.right_shoulder()
    r.row("end")
    r.finish()


def cmd_cases(a):
    r = Run(a, "cases")
    g = r.g
    wc_s3.reset(g, wc_s3.START)
    r.right_shoulder()
    wait(1.0)
    r.row("start, third person, right")
    # 1. view switch to first person with X 0.05 s after the view key
    g.key(VK_F, pause=0.05)
    r.x("0.05 s after the view key (third to first)", settle=2.5)
    r.row("after the switch to first person")
    r.pic("case_switch_to_first")
    # 2. X in first person
    r.x("in first person", settle=1.0)
    r.row("first person after X")
    # 3. view switch back with X 0.05 s after the view key
    g.key(VK_F, pause=0.05)
    r.x("0.05 s after the view key (first to third)", settle=2.5)
    r.row("after the switch to third person")
    r.pic("case_switch_to_third")
    r.right_shoulder()
    wait(0.5)
    r.row("third person, right")
    # 4. Pip-Boy up in third person
    g.key(VK_TAB, pause=2.5)
    r.note("Tab (Pip-Boy up)")
    r.pic("case_pipboy_before_x")
    r.x("with the Pip-Boy up", settle=1.0)
    r.pic("case_pipboy_after_x")
    g.key(VK_TAB, pause=2.5)
    r.note("Tab (Pip-Boy closed)")
    r.row("after the Pip-Boy closed")
    r.pic("case_pipboy_closed")
    r.right_shoulder()
    # 5. console: open, x typed, removed, closed
    if not g.set_console(True):
        sys.exit("could not open the console")
    r.note("console open")
    g.c(f"hold {VK_X} 120")
    r.note("x typed into the console")
    wait(0.5)
    r.pic("case_console_x")
    g.key(VK_BACK, pause=0.3)
    r.note("Backspace")
    if not g.set_console(False):
        sys.exit("could not close the console")
    r.note("console closed")
    wait(1.0)
    r.row("after the console")
    r.pic("case_console_closed")
    r.finish()


def cmd_wall(a):
    r = Run(a, "wall")
    g = r.g
    wc_s3.set_drawn(g, False)
    g.console_checked([f"player.moveto {CHAIR}"], wait_s=1.0)
    wait(3.0)
    r.pic("wall_seated")
    g.c(f"hold {VK_W} 250")
    r.note("W 0.25 s (stand up)")
    wait(2.5)
    r.right_shoulder()
    r.pic("wall_standing")
    deg = 90.0
    g.turn(-round(deg / wc_s3.DEG_PER_COUNT), 0, 1.0)
    r.note("view 90 degrees left")
    wait(1.5)
    r.row("rest, right, wall on the left")
    r.pic("wall_rest_right")
    r.x("to the left, toward the wall", settle=1.0)
    r.row("rest, left, wall on the left")
    r.pic("wall_rest_left")
    g.console_checked([f"player.equipitem {PISTOL}"], wait_s=0.8)
    wait(1.0)
    wc_s3.set_drawn(g, True)
    r.aim(True, settle=1.0)
    r.row("pistol full aim, left, wall on the left")
    r.pic("wall_aim_left")
    r.aim(False, settle=1.0)
    r.x("back to the right", settle=1.0)
    r.row("rest, right again")
    r.pic("wall_rest_right2")
    wc_s3.set_drawn(g, False)
    r.finish()


def cmd_clip(a):
    r = Run(a, "clip")
    g = r.g
    wc_s3.reset(g, wc_s3.START)
    g.console_checked([f"player.equipitem {PISTOL}"], wait_s=0.8)
    wait(1.0)
    wc_s3.set_drawn(g, False)
    r.right_shoulder()
    wait(1.0)
    base = str(a.out / "raw" / "swap")
    (a.out / "raw").mkdir(parents=True, exist_ok=True)
    rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(a.seconds),
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    r.note("recording started")
    wait(1.5)
    r.x("rest, to the left", settle=2.0)
    r.x("rest, to the right", settle=2.0)
    g.key(VK_R)
    r.note("R (draw pistol)")
    wait(2.5)
    r.aim(True, settle=1.5)
    r.x("aiming, to the left", settle=2.0)
    r.aim(False, settle=1.5)
    r.aim(True, settle=2.0)
    r.aim(False, settle=1.0)
    r.x("pistol out, to the right", settle=2.0)
    r.note("script done")
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(a.out / "swap.mp4")))
    wc_s3.set_drawn(g, False)
    r.row("end")
    r.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("--deg-per-count", type=float, default=0.06303, help="third-person degrees per mouse count")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("stills", "cases", "wall", "clip"):
        s = sub.add_parser(name)
        s.add_argument("out", type=Path)
        if name == "clip":
            s.add_argument("--seconds", type=float, default=24.0)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    wc_s3.DEG_PER_COUNT = a.deg_per_count
    {"stills": cmd_stills, "cases": cmd_cases, "wall": cmd_wall, "clip": cmd_clip}[a.cmd](a)


if __name__ == "__main__":
    main()
