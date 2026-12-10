r"""P4, plugin version 18's take (docs/feature-plan.md, P4, "Version 18", "The take", items 3, 5, 6 and 8).

    python tools/wc_p4_v18.py --mo2 <instance dir> viewkey <out dir> <name> --case runW|runS|sprint|draw|stand|hold
                              [--press 0.12] [--rec]
    python tools/wc_p4_v18.py --mo2 <instance dir> aimin <out dir> <name>
    python tools/wc_p4_v18.py --mo2 <instance dir> path <out dir> <name>
    python tools/wc_p4_v18.py viewkey-an <out dir> <name> [<name> ...]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1`, third person, `tgm` on; the player is put on the spot before (tools/wc_p4_v17.py spot).
Bindings as in tools/wc_p4_v17.py (W runs, Left Shift sprints, R draws on a tap, F the view).

viewkey:    item 3. Each case starts in third person and taps F twice (a press of --press s each): the first
            tap should go to first person, the second back to third. runW: W 2 s, tap, 1.5 s, tap, 1.5 s, W up.
            runS: the same with S. sprint: W 1.5 s, Left Shift down, 0.3 s, tap, 1.5 s, tap, 1.0 s, all up.
            draw: holstered and standing, R tap (draw), 0.3 s, tap, 1.5 s, tap, 1.5 s, holster. stand: tap, 1.5 s,
            tap, 1.5 s. hold: W 2 s, F held 1.0 s (the vanity camera), up, 2.5 s with a picture at 1.0 s, W up.
            Writes <name>-frames.csv, <name>-actions.txt, <name>-NVCombat.log (the plugin log's new lines),
            <name>.mp4 with --rec, and prints viewkey-an.
viewkey-an: per F press (a run of rows with `vanity` 1): its rows, those with `dist_held` 1 and the distinct
            `chase` values in them, `dyn_on`, and `third` in the row before the run and 60 rows after it; the
            "view key down" lines of the plugin log.
aimin:      item 5. Holstered and standing at the start: a 60 fps clip of R tap (draw), 1.6 s, aim down, 1.0 s,
            aim up, 1.2 s.
path:       item 8: tools/wc_p4_v17.py's path (walk 2 s, run 2 s with F tapped twice inside it, sprint 2 s, stop,
            A, D, sneak, draw, aim, a shot, aim up, holster, stand), recorded, at the INI's strength.
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

import wc_p4_v17 as v17
from wc_p4_v17 import VK

HERE = Path(__file__).resolve().parent


def press(g, s: "v17.Script", seconds: float, label: str):
    g.c(f"key {VK['F']} down")
    s.note(f"{label}: F down", f"{label}_down")
    time.sleep(seconds)
    g.c(f"key {VK['F']} up")
    s.note(f"{label}: F up", f"{label}_up")


def log_size() -> int:
    return v17.fd.PLUGIN_LOG.stat().st_size


def new_log(start: int) -> str:
    with open(v17.fd.PLUGIN_LOG, "rb") as fh:
        fh.seek(start)
        return fh.read().decode("utf-8", "replace")


def cmd_viewkey(out: Path, g, name: str, case: str, seconds: float, rec: bool):
    v17.wc_p3.third_check(out, g)
    if case == "draw":
        v17.wc_p3.set_drawn(out, g, False)
    v17.wc_p3.cmd_sneak(out, g, False)
    v17.wait(1.0)
    length = {"runW": 9.0, "runS": 9.0, "sprint": 9.0, "draw": 9.0, "stand": 7.0, "hold": 9.0}[case]
    r = v17.Rec(out, name, length) if rec else None
    log0 = log_size()
    s = v17.Script(out, name)
    v17.wait(0.8)
    if case in ("runW", "runS"):
        key = "W" if case == "runW" else "S"
        s.leg(f"run {key}", [key], [], 2.0, g)
        press(g, s, seconds, "tap1")
        v17.wait(1.5)
        press(g, s, seconds, "tap2")
        v17.wait(1.5)
        s.leg("stop", [], [key], 1.0, g)
    elif case == "sprint":
        s.leg("run", ["W"], [], 1.5, g)
        s.leg("sprint start", ["LSHIFT"], [], 0.3, g)
        press(g, s, seconds, "tap1")
        v17.wait(1.5)
        press(g, s, seconds, "tap2")
        v17.wait(1.0)
        s.leg("stop", [], ["W", "LSHIFT"], 1.0, g)
    elif case == "draw":
        s.tap(g, "R", "draw", 0.3)
        press(g, s, seconds, "tap1")
        v17.wait(1.5)
        press(g, s, seconds, "tap2")
        v17.wait(1.5)
    elif case == "stand":
        press(g, s, seconds, "tap1")
        v17.wait(1.5)
        press(g, s, seconds, "tap2")
        v17.wait(1.5)
    else:   # hold
        s.leg("run", ["W"], [], 2.0, g)
        press(g, s, 1.0, "hold")
        v17.wait(1.0)
        g.d.focus()
        v17.shot(out, f"{name}_after")
        s.note("picture after the hold")
        v17.wait(1.0)
        s.leg("stop", [], ["W"], 1.0, g)
    s.done({"case": case, "press": seconds})
    if r:
        r.finish()
    (out / f"{name}-NVCombat.log").write_text(new_log(log0), encoding="utf-8")
    if case == "draw":
        v17.wc_p3.set_drawn(out, g, False)
    cmd_viewkey_an(out, [name])


def cmd_viewkey_an(out: Path, names: list[str]):
    for name in names:
        meta = json.loads((out / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])
        with open(out / f"{name}-frames.csv", newline="") as fh:
            rows = list(csv.DictReader(fh))
        rows = [r for r in rows if r.get("have_cam") == "1"]
        print(f"-- {name} ({meta.get('case')}, press {meta.get('press')} s): {len(rows)} rows, "
              f"F presses noted: {sorted(k[:-5] for k in meta['marks'] if k.endswith('_down'))}")
        # Each press is a run of rows with vanity 1. The script's notes are not used for the rows: reading the last
        # row of a large frame log takes up to 0.7 s, so the script's t0 is not known to the frame (2026-11-29).
        i = 0
        while i < len(rows):
            if rows[i].get("vanity") != "1":
                i += 1
                continue
            j = i
            while j + 1 < len(rows) and rows[j + 1].get("vanity") == "1":
                j += 1
            van = rows[i:j + 1]
            held = [r for r in van if r.get("dist_held") == "1"]
            chases = sorted({r.get("chase") or "" for r in held})
            dyn = sorted({r.get("dyn_on") or "" for r in van})
            third_b = rows[i - 1]["third"] if i else "?"
            third_a = rows[min(len(rows) - 1, j + 60)]["third"]
            print(f"  frames {van[0]['frame']} to {van[-1]['frame']}: {len(van)} rows with vanity 1, dist_held 1 in "
                  f"{len(held)}, chase in those {chases[:4]}{' ...' if len(chases) > 4 else ''}, dyn_on {dyn}; "
                  f"third {third_b} before, {third_a} 60 rows after")
            i = j + 1
        logp = out / f"{name}-NVCombat.log"
        if logp.exists():
            for ln in logp.read_text(encoding="utf-8").splitlines():
                if "view key" in ln or "FAULT" in ln:
                    print("  log:", ln.strip())


def cmd_aimin(out: Path, g, name: str):
    v17.wc_p3.third_check(out, g)
    v17.wc_p3.set_drawn(out, g, False)
    v17.wc_p3.cmd_sneak(out, g, False)
    v17.wait(1.0)
    r = v17.Rec(out, name, 7.5)
    s = v17.Script(out, name)
    v17.wait(0.8)
    s.tap(g, "R", "draw", 1.6)
    g.aim(True)
    s.note("aim down", "aim")
    v17.wait(1.0)
    g.aim(False)
    s.note("aim up", "aim_up")
    v17.wait(1.2)
    s.done()
    r.finish()


def cmd_path(out: Path, g, name: str):
    v17.wc_p3.third_check(out, g)
    v17.wc_p3.set_drawn(out, g, False)
    v17.wc_p3.cmd_sneak(out, g, False)
    v17.wait(1.5)
    r = v17.Rec(out, name, 33.0)
    s = v17.Script(out, name)
    v17.wait(1.0)
    s.tap(g, "CAPS", "Caps Lock (walk)", 0.3, pause=0.15)
    s.leg("walk", ["W"], [], 2.0, g)
    s.tap(g, "CAPS", "Caps Lock (run)", pause=0.15)
    s.leg("run", [], [], 1.0, g)
    press(g, s, 0.12, "tap1")
    v17.wait(1.2)
    press(g, s, 0.12, "tap2")
    s.leg("run on", [], [], 1.0, g)
    s.leg("sprint", ["LSHIFT"], [], 2.0, g)
    s.leg("stop", [], ["W", "LSHIFT"], 1.5, g)
    s.leg("A", ["A"], [], 1.5, g)
    s.leg("stop A", [], ["A"], 1.0, g)
    s.leg("D", ["D"], [], 1.5, g)
    s.leg("stop D", [], ["D"], 1.0, g)
    s.tap(g, "LCTRL", "sneak", 1.5)
    s.tap(g, "R", "draw", 2.0)
    g.aim(True)
    s.note("aim down", "aim")
    v17.wait(1.5)
    g.c("mdown 800 450 left")
    v17.wait(0.06)
    g.c("mup left")
    s.note("shot", "shot")
    v17.wait(1.0)
    g.aim(False)
    s.note("aim up", "aim_up")
    v17.wait(1.0)
    g.c(f"hold {VK['R']} 1200")
    s.note("holster (R held 1.2 s)", "holster")
    v17.wait(2.5)
    s.tap(g, "LCTRL", "stand", 1.5)
    s.done()
    r.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    vk = sub.add_parser("viewkey")
    vk.add_argument("out", type=Path)
    vk.add_argument("name")
    vk.add_argument("--case", required=True, choices=["runW", "runS", "sprint", "draw", "stand", "hold"])
    vk.add_argument("--press", type=float, default=0.12)
    vk.add_argument("--rec", action="store_true")
    va = sub.add_parser("viewkey-an")
    va.add_argument("out", type=Path)
    va.add_argument("names", nargs="+")
    ai = sub.add_parser("aimin")
    ai.add_argument("out", type=Path)
    ai.add_argument("name")
    pa = sub.add_parser("path")
    pa.add_argument("out", type=Path)
    pa.add_argument("name")
    a = p.parse_args()
    if a.cmd == "viewkey-an":
        cmd_viewkey_an(a.out, a.names)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    v17.game_imports()
    v17.fd.VK_CONSOLE = a.console_vk
    v17.fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = v17.Game()
    try:
        if a.cmd == "viewkey":
            cmd_viewkey(a.out, g, a.name, a.case, a.press, a.rec)
        elif a.cmd == "aimin":
            cmd_aimin(a.out, g, a.name)
        elif a.cmd == "path":
            cmd_path(a.out, g, a.name)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
