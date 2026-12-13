r"""Watch the user's play on the gamepad (F6): read the virtual Xbox pad by XInput while the game runs.

    python -I tools/pad_watch.py rest                      # two seconds of the pad at rest
    python -I tools/pad_watch.py watch <out dir> [--mo2 <instance dir>] [--shot-every 5] [--wait 300] [--idle 15]
                                       [--max 360]

rest:  prints min and max of every axis over 2 s and the largest stick radius, in % of full.
watch: waits up to --wait s for any change on the pad, then logs every change to <out dir>/f6_pad.csv until the
       pad has been idle (all zero) for --idle s (at most --max s; start A3 of docs/modern-into-needs-on.md runs
       with longer limits than the defaults). With --mo2 it takes a game picture every --shot-every
       seconds through fnv_drive.py (PYTHONPATH must then hold D:\Projects\universal-modder and this folder).
       Prints the time played, the buttons used, the largest stick radii and trigger values.
"""
import argparse
import csv
import ctypes
import math
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {0x1: "DUp", 0x2: "DDown", 0x4: "DLeft", 0x8: "DRight", 0x10: "Start", 0x20: "Back", 0x40: "LS", 0x80: "RS",
         0x100: "LB", 0x200: "RB", 0x1000: "A", 0x2000: "B", 0x4000: "X", 0x8000: "Y"}
IDLE = (0, 0, 0, 0, 0, 0, 0)


class GP(ctypes.Structure):
    _fields_ = [("wButtons", ctypes.c_ushort), ("bLeftTrigger", ctypes.c_ubyte), ("bRightTrigger", ctypes.c_ubyte),
                ("sThumbLX", ctypes.c_short), ("sThumbLY", ctypes.c_short), ("sThumbRX", ctypes.c_short),
                ("sThumbRY", ctypes.c_short)]


class ST(ctypes.Structure):
    _fields_ = [("dwPacketNumber", ctypes.c_uint), ("Gamepad", GP)]


XI = ctypes.windll.xinput1_3


def get(slot=0):
    """(buttons, LT, RT, LX, LY, RX, RY) or None when no pad is in the slot."""
    s = ST()
    if XI.XInputGetState(slot, ctypes.byref(s)) != 0:
        return None
    g = s.Gamepad
    return (g.wButtons, g.bLeftTrigger, g.bRightTrigger, g.sThumbLX, g.sThumbLY, g.sThumbRX, g.sThumbRY)


def cmd_rest():
    if get() is None:
        sys.exit("no XInput pad in slot 0 (is DS4Windows running with the x-box profile?)")
    rows = []
    for _ in range(20):
        rows.append(get())
        time.sleep(0.1)
    for i, n in enumerate(["buttons", "LT", "RT", "LX", "LY", "RX", "RY"]):
        v = [r[i] for r in rows]
        print(n, "min", min(v), "max", max(v))
    for nm, a, b in (("left", 3, 4), ("right", 5, 6)):
        print(f"{nm} stick largest radius {max(math.hypot(r[a], r[b]) for r in rows) / 327.67:.1f} %")


def cmd_watch(out: Path, mo2, every: float, wait: float = 300, idle: float = 15, cap: float = 360):
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([r"D:\Projects\universal-modder", str(HERE)]))

    def shot(n):
        subprocess.run([sys.executable, str(HERE / "fnv_drive.py"), "--mo2", str(mo2), "--console-vk", "0xA3", "shot",
                        str(out / f"f6_play_{n:02d}.png")], env=env, capture_output=True)

    t0 = time.time()
    start = get()
    if start is None:
        sys.exit("no XInput pad in slot 0")
    print("start state", start, flush=True)
    while get() == start:
        if time.time() - t0 > wait:
            sys.exit(f"no input in {wait:.0f} s")
        time.sleep(0.02)
    ts = time.time()
    print(f"input after {ts - t0:.1f} s", flush=True)
    rows, last, last_change, seen = [], None, ts, set()
    maxr, maxt = [0.0, 0.0], [0, 0]
    nshot, next_shot, th = 0, ts + 2, None
    while True:
        now = time.time()
        v = get() or IDLE
        if v != last:
            rows.append((round(now - ts, 3),) + v)
            last = v
            if v != IDLE:
                last_change = now
            seen.update(n for b, n in NAMES.items() if v[0] & b)
            maxt = [max(maxt[0], v[1]), max(maxt[1], v[2])]
            maxr = [max(maxr[0], math.hypot(v[3], v[4]) / 327.67), max(maxr[1], math.hypot(v[5], v[6]) / 327.67)]
        if v == IDLE and now - last_change > idle:
            break
        if now - ts > cap:
            print(f"cut at {cap:.0f} s")
            break
        if mo2 and now >= next_shot and (th is None or not th.is_alive()):
            nshot += 1
            th = threading.Thread(target=shot, args=(nshot,))
            th.start()
            next_shot = now + every
        time.sleep(0.01)
    if th:
        th.join()
    with open(out / "f6_pad.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "buttons", "LT", "RT", "LX", "LY", "RX", "RY"])
        w.writerows(rows)
    print(f"played {last_change - ts:.1f} s (to the last input), {len(rows)} changes, {nshot} pictures")
    print("buttons used:", ", ".join(sorted(seen)) or "none")
    print(f"max left stick {maxr[0]:.0f}%, right stick {maxr[1]:.0f}%, LT {maxt[0]}, RT {maxt[1]}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("rest")
    w = sub.add_parser("watch")
    w.add_argument("out", type=Path)
    w.add_argument("--mo2", type=Path)
    w.add_argument("--shot-every", type=float, default=5.0)
    w.add_argument("--wait", type=float, default=300.0)
    w.add_argument("--idle", type=float, default=15.0)
    w.add_argument("--max", type=float, default=360.0)
    a = p.parse_args()
    if a.cmd == "rest":
        cmd_rest()
    else:
        cmd_watch(a.out, a.mo2, a.shot_every, a.wait, a.idle, a.max)
    return 0


if __name__ == "__main__":
    sys.exit(main())
