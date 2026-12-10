"""Movement takes for port step S3 (docs/wildcard-port.md, S3 item 4) in the FNV Wild Card copy.

    python tools/wc_s3.py --mo2 <instance dir> calib
    python tools/wc_s3.py --mo2 <instance dir> [--deg-per-count D] take <name> [<name> ...] --out <dir>
    python tools/wc_s3.py --mo2 <instance dir> con <out.txt> "<command>" [...]

PYTHONPATH must contain D:\\Projects\\universal-modder. The game runs the copy profile and a save is loaded.

The takes are fnv_drive.py's movement takes of `lab` (MOVE_TAKES), played the same way, with one difference:
`lab` loaded Save 4 before each take; this list loads saves only through the menu (console paste splits a
quoted name), so each take starts by putting the player back on Save 4's spot instead: third person, weapon
holstered, `player.setpos` to the street at x -71850, y 2230 and the view turned to heading 90 (east). The
rifle is added once by `take` (`player.additem`). Bindings of the list: W runs ("always run" on in the save,
checked by `calib`), Caps Lock switches it off for the walk (`--walk caps`), Left Shift is Enhanced Movement's
sprint (iSprintKey 42), Right Ctrl the console.

Extra takes, not in `lab`: SLOPE (a run up the slope west of the street and back down, True Movement),
F03s1ap (F03s1 with `player.getav ActionPoints` before and after the sprint). The mouse turns faster at FOV 90
than at lab's 65: `calib` measures the degrees per mouse count in third person, `--deg-per-count` passes it
on, and the counts of F13, F13d and F13dp are scaled from it.

Output per take, into <dir>: <take>-frames.csv (the frame log's rows), <take>-NVCombat.log, <take>-actions.txt,
<take>_pre.png, and for recorded takes raw/<take>.*, <take>.mp4 and <take>_sheet.png.
con: console commands, then the new lines of the game folder's ConsoleOut.txt into <out.txt> and stdout.
"""
import argparse
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, Steps, MOVE_TAKES, last_row, frame_now, slice_log, shot, wait, RIFLE, VK_R, VK_F

HERE = Path(__file__).resolve().parent
START = (-71850.0, 2230.0, 8374.0, 90.0)        # Save 4's spot of `lab`: Goodsprings main street, facing east
SLOPE_START = (-72058.0, 2534.0, 8370.0, 270.0)  # terrain grid: rises 196 units over 1000 west of here
DEG_PER_COUNT = 0.1375                            # lab's 0.09931 at FOV 65 times 90 / 65; replaced by calib


def console_lines(cmds: list[str], g: Game, wait_s: float = 0.8) -> list[str]:
    """Run console commands; return the lines ConsoleOut.txt gained meanwhile."""
    path = fd.GAME_DIR / "ConsoleOut.txt"
    n0 = path.stat().st_size if path.exists() else 0
    g.console_checked(cmds, wait_s=wait_s)
    time.sleep(0.5)
    if not path.exists():
        return ["(no ConsoleOut.txt in the game folder)"]
    with open(path, "rb") as fh:
        fh.seek(n0)
        return fh.read().decode("utf-8", "replace").splitlines()


def heading_deg() -> float:
    return math.degrees(float(last_row()["heading"])) % 360


def face(g: Game, degrees: float):
    """Turn the view until the heading is `degrees`, with the measured degrees per count (third person)."""
    for _ in range(8):
        r = last_row()
        d = (degrees - math.degrees(float(r["heading"])) + 180) % 360 - 180
        if abs(d) < 0.3:
            break
        per = DEG_PER_COUNT if r["third"] == "1" else DEG_PER_COUNT * 0.84
        g.turn(round(d / per), 0, max(0.3, abs(d) / 120.0))
        time.sleep(0.3)
    print(f"heading {heading_deg():.2f}", flush=True)


def set_drawn(g: Game, want: bool):
    for _ in range(3):
        if (last_row().get("weapon_out") == "1") == want:
            return
        if want:
            g.key(VK_R)
        else:
            g.c(f"hold {VK_R} 1200")
        wait(2.5)
    sys.exit(f"weapon_out did not become {int(want)}")


def reset(g: Game, spot=START):
    """Third person, holstered, on the spot, facing its heading, standing still."""
    if last_row().get("third") != "1":
        g.key(VK_F, pause=2.5)
    set_drawn(g, False)
    x, y, z, h = spot
    g.console_checked([f"player.setpos x {x}", f"player.setpos y {y}", f"player.setpos z {z}"], wait_s=1.5)
    wait(1.5)
    face(g, h)
    wait(1.0)


def mv_slope(st: Steps):
    """SLOPE: from SLOPE_START facing west: run up 4 s, stand 2 s, view turned 180 degrees, run down 4 s; then
    walk up 4 s (Caps Lock) and down 4 s."""
    st.stand(1.0)
    st.run("run uphill (west)", 4.0)
    st.stand(2.0)
    st.turn("view 180 degrees", round(180 / DEG_PER_COUNT), 2.0)
    st.stand(1.0)
    st.run("run downhill (east)", 4.0)
    st.stand(2.0)
    st.turn("view 180 degrees", round(180 / DEG_PER_COUNT), 2.0)
    st.stand(1.0)
    st.walk("walk uphill (west)", 4.0)
    st.stand(2.0)
    st.turn("view 180 degrees", round(180 / DEG_PER_COUNT), 2.0)
    st.stand(1.0)
    st.walk("walk downhill (east)", 4.0)
    st.stand(2.0)


TAKES = dict(MOVE_TAKES)
TAKES["SLOPE"] = (32.0, fd.prep_none, mv_slope)
TAKES["F03s1ap"] = (None, fd.prep_none, MOVE_TAKES["F03s1"][2])


def run_take(g: Game, a, name: str, out: Path):
    seconds, prep, fn = TAKES[name]
    if a.rec is not None:
        seconds = a.rec or None
    if name in ("F16", "F17"):
        seconds = a.f16_seconds + 2.0
    (out / "raw").mkdir(parents=True, exist_ok=True)
    base = str(out / "raw" / name)
    reset(g, SLOPE_START if name == "SLOPE" else START)
    prep(g, a)
    extra: list[str] = []
    if name == "F03s1ap":
        extra += ["before: " + ln for ln in console_lines(["player.getav ActionPoints"], g)]
        wait(1.0)
    g.d.focus()
    shot(str(out / f"{name}_pre.png"), exe="FalloutNV.exe", scale=0.5)
    f0 = frame_now()
    rec = None
    if seconds:
        rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(seconds),
                                "--exe", "FalloutNV.exe", "--wait", "10"],
                               stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
    fr = frame_now()
    st = Steps(g, a)
    st.note(f"take {name}, S3 copy; the frame log was at frame {fr} about 0.7 s ago")
    fn(st)
    st.note("script done")
    if name == "F03s1ap":
        extra += ["after: " + ln for ln in console_lines(["player.getav ActionPoints"], g, wait_s=0.3)]
        st.note("ActionPoints read after the sprint")
    if rec:
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
        rec.wait()
    f1 = frame_now()
    n = slice_log(f0 - 60, f1, out / f"{name}-frames.csv")
    shutil.copy2(fd.PLUGIN_LOG, out / f"{name}-NVCombat.log")
    head = [f"take {name}, S3 copy, {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"script: {(fn.__doc__ or '').strip()}",
            f"frames {f0}..{f1} ({n} rows in {name}-frames.csv, from 60 frames before the first)",
            f"walk by {a.walk}, sprint key {a.sprint_key or 'none'}, degrees per count {DEG_PER_COUNT:.5f}",
            *extra,
            "seconds from the start of the script, step:"]
    (out / f"{name}-actions.txt").write_text("\n".join(head + st.lines) + "\n", encoding="utf-8")
    print(f"{name}: frames {f0}..{f1}, {n} rows", flush=True)
    if rec:
        clip = str(out / f"{name}.mp4")
        fa = argparse.Namespace(out_base=base, clip=clip)
        fd.cmd_finish(fa)
        subprocess.run([sys.executable, str(HERE / "clip_tools.py"), "sheet", clip, str(out / f"{name}_sheet.png"),
                        "--every", "0.5", "--cols", "8"], check=True, creationflags=fd.NO_WINDOW)


def cmd_calib(a):
    """Heading change for 1000 counts to the right and back, third person, standing."""
    global DEG_PER_COUNT
    g = Game()
    if last_row().get("third") != "1":
        g.key(VK_F, pause=2.5)
    h0 = heading_deg()
    g.turn(1000, 0, 2.0)
    h1 = heading_deg()
    g.turn(-1000, 0, 2.0)
    h2 = heading_deg()
    d = (h1 - h0 + 180) % 360 - 180
    print(f"heading {h0:.2f} -> {h1:.2f} -> {h2:.2f}: {d:.2f} degrees per 1000 counts, "
          f"{d / 1000:.5f} per count", flush=True)
    g.close()


def cmd_take(a):
    global DEG_PER_COUNT
    if a.deg_per_count:
        DEG_PER_COUNT = a.deg_per_count
    fd.COUNTS_90_REST = round(90 / DEG_PER_COUNT)
    fd.COUNTS_180_REST = round(180 / DEG_PER_COUNT)
    fd.face = face                       # prep_f16 turns with fnv_drive's face; give it the measured scale
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    if not a.no_rifle:
        g.console_checked([f"player.additem {RIFLE} 1"], wait_s=0.5)
        wait(0.5)
    for name in a.names:
        run_take(g, a, name, a.out)
    g.close()


GECKO = "0010CD73"   # NVCrGecko (FalloutNV.esm), as in S2's user fight


def cmd_prep_fight(a):
    """The user's fight: on the street spot, third person, pistol equipped and drawn, god mode on."""
    global DEG_PER_COUNT
    if a.deg_per_count:
        DEG_PER_COUNT = a.deg_per_count
    g = Game()
    reset(g, START)
    g.console_checked([f"player.equipitem {fd.PISTOL}", "tgm"], wait_s=0.8)
    wait(1.0)
    set_drawn(g, True)
    shot(str(a.out / "fight_pre.png"), exe="FalloutNV.exe", scale=0.5)
    g.close()


def cmd_fight(a):
    """Geckos placed ahead (console), then the screen recorded for --seconds while the user plays; the frame
    log's rows of that time go to fight-frames.csv."""
    g = Game()
    g.console_checked([f"player.placeatme {GECKO} {a.geckos} 900 0"], wait_s=0.5)
    g.close()
    f0 = frame_now()
    base = str(a.out / "raw" / "fight")
    (a.out / "raw").mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(a.seconds),
                    "--exe", "FalloutNV.exe", "--wait", "10"], check=True, creationflags=fd.NO_WINDOW)
    f1 = frame_now()
    n = slice_log(f0 - 60, f1, a.out / "fight-frames.csv")
    print(f"fight: frames {f0}..{f1}, {n} rows", flush=True)
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(a.out / "fight.mp4")))


def cmd_con(a):
    g = Game()
    lines = console_lines(a.commands, g)
    g.close()
    a.out_txt.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out_txt, "a", encoding="utf-8") as fh:
        fh.write(f"# {time.strftime('%Y-%m-%d %H:%M:%S')}: " + "; ".join(a.commands) + "\n")
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("--deg-per-count", type=float, help="third-person degrees per mouse count (from calib)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calib")
    t = sub.add_parser("take")
    t.add_argument("names", nargs="+", choices=sorted(TAKES))
    t.add_argument("--out", type=Path, required=True)
    t.add_argument("--sprint-key", default="0xA0")
    t.add_argument("--walk", choices=["shift", "caps"], default="caps")
    t.add_argument("--rec", type=float, metavar="SECONDS", help="record this long (0: do not record)")
    t.add_argument("--no-rifle", action="store_true", help="do not add the rifle first")
    t.add_argument("--f16-pos", nargs=4, default=["-70850", "3850", "8375", "270"], metavar=("X", "Y", "Z", "DEG"))
    t.add_argument("--f16-seconds", type=float, default=40.0)
    c = sub.add_parser("con")
    c.add_argument("out_txt", type=Path)
    c.add_argument("commands", nargs="+")
    pf = sub.add_parser("prep-fight")
    pf.add_argument("--out", type=Path, required=True)
    fi = sub.add_parser("fight")
    fi.add_argument("--out", type=Path, required=True)
    fi.add_argument("--seconds", type=float, default=35.0)
    fi.add_argument("--geckos", type=int, default=3)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    {"calib": cmd_calib, "take": cmd_take, "con": cmd_con, "prep-fight": cmd_prep_fight,
     "fight": cmd_fight}[a.cmd](a)


if __name__ == "__main__":
    main()
