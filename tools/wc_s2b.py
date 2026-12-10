"""Stills, a clip and crosshair pictures for port step S2b (docs/wildcard-port.md, S2b items 2, 3 and 7).

    python tools/wc_s2b.py --mo2 <instance dir> camera <out dir>
    python tools/wc_s2b.py --mo2 <instance dir> clip <out dir>
    python tools/wc_s2b.py --mo2 <instance dir> crosshair <out dir>

PYTHONPATH must contain D:\\Projects\\universal-modder. The game runs the copy profile, Save 2 is loaded and
the character stands where it loads, in third person.

camera: holstered at the start. Rest pictures for R1, R2, R3 (side / height / distance); the pistol drawn,
for each R a rest picture with the weapon out and a full aim; at R1 the pistol aim with the zooms Z2 and
Z1; the rifle added and drawn, the same aims. Values are set in the copy's NVCombat.ini (the plugin reads
it again within half a second). Ends at R1 with the start zoom, rifle drawn. Full-size PNGs, and
aims.csv: the frame log's newest row at each full aim (u, fov_out, b_dd4, advance and more).
clip: two recordings at R1 with the start zoom, joined into one mp4: pistol (rest, a turn, walk, run,
two aims), then rifle (two aims). The weapon change between them is not recorded.
crosshair: JAM's JDC globals set by console (decision 15). For X0 to X3 with the pistol: standing with the
weapon out, full aim, and a frame of a short run; the start position is set again after each run. Then
the holstered mode: holstered at 7 (the list's) and 0, fists raised at 0 and 2, a grenade in the hand at
0 and 2. The globals are set back to the list's values at the end.
"""
import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import nvc_ini
from fnv_drive import Game, last_row, shot, wait, PISTOL, RIFLE, VK_R, VK_W, VK_LSHIFT

HERE = Path(__file__).resolve().parent
GRENADE = "00004330"   # WeapGrenadeFrag, Frag Grenade (FalloutNV.esm, read 2026-11-26)
REST = {"R1": (38, -15, 179), "R2": (50, -20, 179), "R3": (63, -21, 179)}
ZOOM = {"Zs": (2.135, 2.716), "Z2": (1.73, 2.41), "Z1": (1.36, 1.73)}
ROW_KEYS = ["t", "third", "weapon_out", "aim_on", "u", "wpn_class", "fov_engine", "fov_out", "b_dd4",
            "advance", "gs_pos_x", "gs_pos_z", "chase", "pos_x", "pos_y", "pos_z", "heading"]
# JAM's JDC globals, the list's values (Config\JustMods.ini in FNV Wild Card Hardcore INI Tweaks)
LIST_JDC = {"JDCModeOut3rd": 3, "JDCModeSighting3rd": 3, "JDCModeHolstered": 7,
            "JDCLengthMin": 16, "JDCLengthMax": 72, "JDCWidth": 8}
THIN = {"JDCLengthMin": 8, "JDCLengthMax": 24, "JDCWidth": 3}
X_SETTINGS = {
    "X0": dict(LIST_JDC),
    "X1": {"JDCModeOut3rd": 3, "JDCModeSighting3rd": 3, **THIN},
    "X2": {"JDCModeOut3rd": 3, "JDCModeSighting3rd": 2, **THIN},
    "X3": {"JDCModeOut3rd": 2, "JDCModeSighting3rd": 2, **THIN},
}


class Run:
    def __init__(self, a):
        self.a = a
        self.g = Game()
        self.ini_file = nvc_ini.ini_path(a.mo2, "[NoDelete] MU NVCombat")
        self.lines: list[str] = []
        self.rows: list[dict] = []
        self.t0 = time.perf_counter()
        a.out.mkdir(parents=True, exist_ok=True)

    def note(self, text: str):
        self.lines.append(f"{time.perf_counter() - self.t0:7.2f}  {text}")
        print(self.lines[-1], flush=True)

    def pic(self, name: str, row: bool = False):
        self.g.d.focus()
        shot(str(self.a.out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
        self.note(f"picture {name}")
        if row:
            r = last_row()
            self.rows.append({"picture": name, **{k: r.get(k, "") for k in ROW_KEYS}})
            self.note("row " + ", ".join(f"{k} {r.get(k, '')}" for k in ("t", "u", "fov_out", "b_dd4", "advance",
                                                                           "gs_pos_x", "gs_pos_z", "chase")))

    def ini(self, **kv):
        pairs = {}
        for k, v in kv.items():
            sec = "Camera" if k.startswith("fRest") else "Aim"
            pairs[(sec, k)] = str(v)
        nvc_ini.set_values(pairs, self.ini_file)
        self.note("ini " + ", ".join(f"{k} {v}" for k, v in kv.items()))

    def rest(self, name: str):
        s, h, d = REST[name]
        self.ini(fRestSide=s, fRestHeight=h, fRestDistance=d)

    def zoom(self, name: str):
        p, r = ZOOM[name]
        self.ini(fZoomPistol=p, fZoomRifle=r)

    def weapon_out(self) -> bool:
        return last_row().get("weapon_out") == "1"

    def set_drawn(self, want: bool):
        """Draw with a tap of R, holster with R held; checked by the frame log's weapon_out."""
        for _ in range(3):
            if self.weapon_out() == want:
                self.note(f"weapon_out {int(want)}")
                return
            if want:
                self.g.key(VK_R)
            else:
                self.g.c(f"hold {VK_R} 1200")
            wait(2.5)
        sys.exit(f"weapon_out did not become {int(want)}")

    def con(self, cmds: list[str], wait_s: float = 0.5):
        self.g.console_checked(cmds, wait_s=wait_s)
        self.note("console: " + "; ".join(cmds))

    def aim_pic(self, name: str, hold: float = 1.2):
        self.g.aim(True)
        self.note("aim down")
        wait(hold)
        self.pic(name, row=True)
        self.g.aim(False)
        self.note("aim up")
        wait(1.5)

    def finish(self, title: str):
        self.g.close()
        (self.a.out / f"{title}-actions.txt").write_text(
            f"wc_s2b.py {title}, {time.strftime('%Y-%m-%d %H:%M:%S')}\nseconds from the start, step:\n"
            + "\n".join(self.lines) + "\n", encoding="utf-8")
        if self.rows:
            with open(self.a.out / f"{title}-rows.csv", "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=["picture"] + ROW_KEYS)
                w.writeheader()
                w.writerows(self.rows)


def cmd_camera(a):
    r = Run(a)
    r.zoom("Zs")
    r.set_drawn(False)
    for name in REST:
        r.rest(name)
        wait(1.5)
        r.pic(f"rest_{name}", row=True)
    r.rest("R1")
    wait(1.0)
    r.set_drawn(True)
    for name in REST:
        r.rest(name)
        wait(1.5)
        r.pic(f"drawn_pistol_{name}", row=True)
        r.aim_pic(f"aim_pistol_{name}_Zs")
    r.rest("R1")
    for z in ("Z2", "Z1"):
        r.zoom(z)
        wait(1.0)
        r.aim_pic(f"aim_pistol_R1_{z}")
    r.zoom("Zs")
    r.set_drawn(False)
    r.con([f"player.additem {RIFLE} 1", f"player.equipitem {RIFLE}"], wait_s=1.0)
    wait(1.5)
    r.set_drawn(True)
    for name in REST:
        r.rest(name)
        wait(1.5)
        r.aim_pic(f"aim_rifle_{name}_Zs")
    r.rest("R1")
    for z in ("Z2", "Z1"):
        r.zoom(z)
        wait(1.0)
        r.aim_pic(f"aim_rifle_R1_{z}")
    r.zoom("Zs")
    r.rest("R1")
    r.finish("camera")


def record(r: Run, base: Path, seconds: float, script):
    rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", str(base), str(seconds),
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
    assert rec.stdout is not None
    for line in rec.stdout:
        r.note("rec: " + line.rstrip())
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    script()
    r.note("script part done")
    for line in rec.stdout:
        r.note("rec: " + line.rstrip())
    rec.wait()


def cmd_clip(a):
    r = Run(a)
    g = r.g
    r.rest("R1")
    r.zoom("Zs")
    r.set_drawn(False)
    r.con([f"player.equipitem {PISTOL}"], wait_s=1.0)
    wait(1.0)
    r.set_drawn(True)

    def hold(keys: list[str], s: float, name: str):
        g.change_keys([], keys)
        r.note(f"{name} down")
        wait(s)
        g.change_keys(list(reversed(keys)), [])
        r.note(f"{name} up")

    def aims(n: int):
        for _ in range(n):
            g.aim(True)
            r.note("aim down")
            wait(1.5)
            g.aim(False)
            r.note("aim up")
            wait(1.2)

    def part_pistol():
        wait(1.0)
        g.turn(-900, 0, 2.5)
        r.note("turn at rest")
        wait(0.8)
        hold([VK_LSHIFT, VK_W], 3.0, "Shift+W")
        wait(0.6)
        hold([VK_W], 3.0, "W")
        wait(1.0)
        aims(2)

    def part_rifle():
        wait(0.8)
        aims(2)

    record(r, a.out / "clip_pistol", 17.0, part_pistol)
    r.set_drawn(False)
    r.con([f"player.equipitem {RIFLE}"], wait_s=1.0)
    wait(1.0)
    r.set_drawn(True)
    record(r, a.out / "clip_rifle", 7.0, part_rifle)
    r.finish("clip")
    parts = []
    for name in ("clip_pistol", "clip_rifle"):
        fa = argparse.Namespace(out_base=str(a.out / name), clip=str(a.out / f"{name}.mp4"))
        fd.cmd_finish(fa)
        parts.append(a.out / f"{name}.mp4")
    lst = a.out / "clip_parts.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    subprocess.run([fd.ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(a.out / "S2b-clip.mp4")], check=True, cwd=str(a.out))
    print(a.out / "S2b-clip.mp4")


def jdc(r: Run, values: dict, label: str):
    """Set JDC globals. The sizes reach the HUD only when the quest JDC runs its update block (on a load,
    or when its MCM sets JDC.iSettingUpdate; JDCScript, read 2026-11-26), so the flag is set too."""
    r.con([f"set {k} to {v}" for k, v in values.items()] + ["set JDC.iSettingUpdate to 1"], wait_s=0.8)
    r.note(f"JDC {label}")
    wait(1.0)


def cmd_crosshair(a):
    r = Run(a)
    g = r.g
    r.set_drawn(False)
    r.con([f"player.equipitem {PISTOL}"], wait_s=1.0)
    wait(1.0)
    start = last_row()
    pos = (start["pos_x"], start["pos_y"], start["pos_z"])
    r.note(f"start position {pos}, heading {start['heading']}")
    jdc(r, {"JDCModeHolstered": 7}, "holstered 7 (the list's)")
    r.pic("holstered_mode7")
    r.set_drawn(True)
    for name, values in X_SETTINGS.items():
        jdc(r, values, name)
        r.pic(f"{name}_stand", row=True)
        r.aim_pic(f"{name}_aim")
        g.change_keys([], [VK_W])
        r.note("W down (run)")
        wait(1.2)
        r.pic(f"{name}_run", row=True)
        g.change_keys([VK_W], [])
        r.note("W up")
        wait(1.0)
        r.con([f"player.setpos x {pos[0]}", f"player.setpos y {pos[1]}", f"player.setpos z {pos[2]}"],
              wait_s=1.5)
        wait(1.0)
    r.set_drawn(False)
    jdc(r, {"JDCModeHolstered": 0}, "holstered 0")
    r.pic("holstered_mode0")
    r.con([f"player.unequipitem {PISTOL}"], wait_s=1.0)
    wait(1.0)
    r.set_drawn(True)
    r.pic("fists_mode0", row=True)
    jdc(r, {"JDCModeHolstered": 2}, "holstered 2")
    r.pic("fists_mode2")
    r.set_drawn(False)
    r.con([f"player.additem {GRENADE} 3", f"player.equipitem {GRENADE}"], wait_s=1.0)
    wait(1.0)
    r.set_drawn(True)
    r.pic("grenade_mode2", row=True)
    jdc(r, {"JDCModeHolstered": 0}, "holstered 0")
    r.pic("grenade_mode0")
    r.set_drawn(False)
    jdc(r, LIST_JDC, "back to the list's values")
    r.con([f"player.equipitem {PISTOL}"], wait_s=1.0)
    r.finish("crosshair")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("cmd", choices=["camera", "clip", "crosshair"])
    p.add_argument("out", type=Path)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    {"camera": cmd_camera, "clip": cmd_clip, "crosshair": cmd_crosshair}[a.cmd](a)


if __name__ == "__main__":
    main()
