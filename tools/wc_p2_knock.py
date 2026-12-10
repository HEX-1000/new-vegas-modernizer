r"""P2's version 15 run, item 5 (docs/feature-plan.md, "P2", "Version 15's run"): a knockdown with the body
turned away from the view, by console.

    python tools/wc_p2_knock.py --mo2 <instance dir> try <out dir> <name> --how fatigue|push
                                [--keys S] [--hold 1.0] [--down 6] [--rec SECONDS] [--x X --y Y --z Z --view DEG]

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`, third person, `tgm` on.

try: `setpos` to the spot (default S3's street spot, view 90), the body brought to the view, then --keys held
     --hold seconds and released (S 1.0 s: the body 180 degrees from the view; D 0.5 s: about 90), `setpos`
     back; the mark; the recorder if --rec; then the knockdown:
       fatigue: `player.damageav fatigue 300`, --down seconds, `player.restoreav fatigue 300`;
       push:    `prid EasyPeteRef`, `pushactoraway player 5` (Easy Pete must be loaded);
     then waits until the frame log's `knocked` is 0 again (at most 25 s) and 3 s more, D held 1 s (the rule
     after getting up), 2 s standing; <name>-frames.csv, <name>-NVCombat.log, pictures, and the plugin's lines.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_p2_talk
import wc_s3
from fnv_drive import Game, frame_now, last_row, slice_log, wait

HERE = Path(__file__).resolve().parent
SPOT = (-71850.0, 2230.0, 8354.0)


def cmd_try(g: Game, a):
    a.out.mkdir(parents=True, exist_ok=True)
    ns = argparse.Namespace(x=a.x, y=a.y, z=a.z, view=a.view, keys=a.keys, hold=a.hold)
    wc_p2_talk.place(g, ns)
    if a.keys:
        wc_p2_talk.turn(g, ns)
    g.d.focus()
    fd.shot(str(a.out / f"{a.name}_before.png"), exe="FalloutNV.exe", scale=0.5)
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
        wait(1.0)
    t0 = time.time()
    if a.how == "fatigue":
        out = wc_s3.console_lines(["player.damageav fatigue 300"], g, wait_s=0.3)
        print("console:", " | ".join(out), flush=True)
        wait(1.0)
        fd.shot(str(a.out / f"{a.name}_down.png"), exe="FalloutNV.exe", scale=0.5)
        print(f"down? {wc_p2_talk.state()}, knocked {last_row().get('knocked')}", flush=True)
        wait(max(0.0, a.down - 1.0))
        out = wc_s3.console_lines(["player.restoreav fatigue 300"], g, wait_s=0.3)
        print("console:", " | ".join(out), flush=True)
    else:
        out = wc_s3.console_lines(["prid EasyPeteRef", "pushactoraway player 5"], g, wait_s=0.3)
        print("console:", " | ".join(out), flush=True)
        wait(1.0)
        fd.shot(str(a.out / f"{a.name}_down.png"), exe="FalloutNV.exe", scale=0.5)
        print(f"down? {wc_p2_talk.state()}, knocked {last_row().get('knocked')}", flush=True)
    for _ in range(50):
        if last_row().get("knocked") == "0":
            break
        wait(0.5)
    print(f"knocked {last_row().get('knocked')} at {time.time() - t0:.1f} s; {wc_p2_talk.state()}", flush=True)
    wait(3.0)
    fd.shot(str(a.out / f"{a.name}_up.png"), exe="FalloutNV.exe", scale=0.5)
    print(f"up: {wc_p2_talk.state()}", flush=True)
    g.d.focus()
    g.change_keys([], [fd.VK_D])
    wait(1.0)
    g.change_keys([fd.VK_D], [])
    wait(2.0)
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
        if "turn:" in ln or "FAULT" in ln or "knock" in ln or "handed" in ln:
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
    t.add_argument("--how", choices=["fatigue", "push"], required=True)
    t.add_argument("--keys", default="S", help="keys that turn the body first ('' for none)")
    t.add_argument("--hold", type=float, default=1.0)
    t.add_argument("--down", type=float, default=6.0, help="seconds between the fatigue damage and its restore")
    t.add_argument("--rec", type=float)
    t.add_argument("--x", type=float, default=SPOT[0])
    t.add_argument("--y", type=float, default=SPOT[1])
    t.add_argument("--z", type=float, default=SPOT[2])
    t.add_argument("--view", type=float, default=90.0)
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    g = Game()
    cmd_try(g, a)
    g.close()


if __name__ == "__main__":
    main()
