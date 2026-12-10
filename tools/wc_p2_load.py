r"""P2's version 15 run, item 4 (docs/feature-plan.md, "P2", "Version 15's run"): a load by console, with the
frame log and the plugin's lines around it.

    python tools/wc_p2_load.py --mo2 <instance dir> load <out dir> <name> <save> [--wait 12]
    python tools/wc_p2_load.py --mo2 <instance dir> mark <out dir> <name>
    python tools/wc_p2_load.py --mo2 <instance dir> finish <out dir> <name>
    python tools/wc_p2_load.py --mo2 <instance dir> save <save>

PYTHONPATH must contain D:\Projects\universal-modder and this folder; the game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1`.

load:   mark, then `load "<save>"` by console (the console's state checked by the picture after the load,
        as fnv_drive's Game.load_save does), 3 s more, then finish.
mark:   <name>.mark (frame, size of NVCombat.log) and <name>_before.png.
finish: <name>_after.png, <name>-frames.csv (from 60 frames before the mark to now), <name>-NVCombat.log (the
        lines since the mark); prints the plugin's "turn:", "load" and FAULT lines and the last row's state.
        Use it after a load made another way (the load menu, a death).
save:   `save "<save>"` by console.
"""
import argparse
import json
import time
from pathlib import Path

import fnv_drive as fd
import wc_p2_talk
from fnv_drive import Game, frame_now, slice_log, wait


def mark(g: Game, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    g.d.focus()
    fd.shot(str(out / f"{name}_before.png"), exe="FalloutNV.exe", scale=0.5)
    m = {"frame": frame_now(), "log": fd.PLUGIN_LOG.stat().st_size, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / f"{name}.mark").write_text(json.dumps(m) + "\n", encoding="utf-8")
    print(f"mark {m}; {wc_p2_talk.state()}", flush=True)


def finish(g: Game, out: Path, name: str):
    m = json.loads((out / f"{name}.mark").read_text(encoding="utf-8"))
    g.d.focus()
    fd.shot(str(out / f"{name}_after.png"), exe="FalloutNV.exe", scale=0.5)
    f1 = frame_now()
    n = slice_log(m["frame"] - 60, f1, out / f"{name}-frames.csv")
    with open(fd.PLUGIN_LOG, "rb") as fh:
        fh.seek(m["log"])
        new = fh.read().decode("utf-8", "replace")
    (out / f"{name}-NVCombat.log").write_text(new, encoding="utf-8")
    print(f"{name}: frames {m['frame']}..{f1}, {n} rows", flush=True)
    for ln in new.splitlines():
        if "turn:" in ln or "load" in ln or "FAULT" in ln:
            print("log:", ln, flush=True)
    print(wc_p2_talk.state(), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("load")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s.add_argument("save")
    s.add_argument("--wait", type=float, default=3.0, help="seconds after the console check")
    for c in ("mark", "finish"):
        s = sub.add_parser(c)
        s.add_argument("out", type=Path)
        s.add_argument("name")
    s = sub.add_parser("save")
    s.add_argument("save")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    g = Game()
    if a.cmd == "load":
        mark(g, a.out, a.name)
        g.load_save(a.save)
        wait(a.wait)
        finish(g, a.out, a.name)
    elif a.cmd == "mark":
        mark(g, a.out, a.name)
    elif a.cmd == "finish":
        finish(g, a.out, a.name)
    else:
        g.console_checked([f'save "{a.save}"'], wait_s=2.0)
        print(f"saved {a.save}; {wc_p2_talk.state()}", flush=True)
    g.close()


if __name__ == "__main__":
    main()
