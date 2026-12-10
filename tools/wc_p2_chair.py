r"""P2's version 15 run, item 3 (docs/feature-plan.md, "P2", "Version 15's run"): the porch chair of 4j
(00106348, rotation 159.28) taken with the body turned, then standing up.

    python tools/wc_p2_chair.py --mo2 <instance dir> try <out dir> <name> [--drawn] [--rec SECONDS]
                                [--view 339.28] [--keys S] [--hold 1.0] [--pitch 29.51] [--x X --y Y --z Z]

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`, third person.

try: holsters or draws the 9mm Pistol, `setpos` to version 14's chair spot (-67939.1, 3463.8; 90 units in
     front of the chair and 38 left of its middle line), the view to --view by the mouse and the pitch to
     --pitch degrees down, a W tap that brings the body to the view, `setpos` back; then --keys held --hold
     seconds and released (the body turns, the view stays), `setpos` back. Then a picture with the prompt
     (<name>_turned.png), the mark, the recorder if --rec, E, 5 s (<name>_sat.png), W 0.2 s (standing up), 4 s,
     <name>_after.png, <name>-frames.csv from 60 frames before the mark, <name>-NVCombat.log (the lines since
     the mark), <name>.mp4 when recorded; prints the plugin's "turn:" lines.
"""
import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_p2
import wc_p2_talk
import wc_s3
from fnv_drive import Game, frame_now, last_row, slice_log, wait

HERE = Path(__file__).resolve().parent
SPOT = (-67939.1, 3463.8, 8391.3)
VK_E = "0x45"


def pitch_deg() -> float:
    return math.degrees(float(last_row()["view_pitch"]))


def set_pitch(g: Game, want: float):
    for _ in range(6):
        d = want - pitch_deg()
        if abs(d) < 0.4:
            break
        g.turn(0, round(d / wc_p2.DEG_PER_COUNT), 0.4)
        time.sleep(0.4)
    print(f"pitch {pitch_deg():.2f}", flush=True)


def cmd_try(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    if last_row().get("third") != "1":
        g.key(fd.VK_F, pause=2.5)
    wc_s3.set_drawn(g, a.drawn)
    ns = argparse.Namespace(x=a.x, y=a.y, z=a.z, view=a.view, keys=a.keys, hold=a.hold)
    wc_p2_talk.place(g, ns)
    set_pitch(g, a.pitch)
    if a.keys:
        wc_p2_talk.turn(g, ns)
    g.d.focus()
    wait(0.5)
    fd.shot(str(a.out / f"{a.name}_turned.png"), exe="FalloutNV.exe", scale=0.5)
    m = {"frame": frame_now(), "log": fd.PLUGIN_LOG.stat().st_size, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (a.out / f"{a.name}.mark").write_text(json.dumps(m) + "\n", encoding="utf-8")
    print(f"mark {m}; {wc_p2_talk.state()}", flush=True)
    rec = None
    base = str(a.out / "raw" / a.name)
    if a.rec:
        (a.out / "raw").mkdir(parents=True, exist_ok=True)
        rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(a.rec),
                                "--exe", "FalloutNV.exe", "--wait", "10"],
                               stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
        wait(1.5)
    g.d.focus()
    print(f"E at frame {frame_now()}", flush=True)
    g.key(VK_E, pause=0.1)
    wait(5.0)
    fd.shot(str(a.out / f"{a.name}_sat.png"), exe="FalloutNV.exe", scale=0.5)
    print(f"seated: {wc_p2_talk.state()}", flush=True)
    g.change_keys([], [fd.VK_W])
    wait(0.2)
    g.change_keys([fd.VK_W], [])
    wait(4.0)
    if rec:
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
        rec.wait()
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
    print(f"after: {wc_p2_talk.state()}", flush=True)
    if rec:
        fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(a.out / f"{a.name}.mp4")))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("try")
    t.add_argument("out", type=Path)
    t.add_argument("name")
    t.add_argument("--drawn", action="store_true", help="the 9mm Pistol drawn (added if missing)")
    t.add_argument("--rec", type=float, help="record this many seconds from just before E")
    t.add_argument("--view", type=float, default=339.28)
    t.add_argument("--x", type=float, default=SPOT[0])
    t.add_argument("--y", type=float, default=SPOT[1])
    t.add_argument("--z", type=float, default=SPOT[2])
    t.add_argument("--keys", default="S", help="keys that turn the body before E ('' for none)")
    t.add_argument("--hold", type=float, default=1.0)
    t.add_argument("--pitch", type=float, default=29.51, help="degrees down")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    g = Game()
    if a.drawn:
        g.console_checked([f"player.additem {fd.PISTOL} 1"], wait_s=0.5)
        wait(0.5)
    cmd_try(g, a)
    g.close()


if __name__ == "__main__":
    main()
