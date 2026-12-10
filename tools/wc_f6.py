r"""F6 step 1's second half (docs/feature-plan.md, F6): checks at the game start with the DualShock 4 through
DS4Windows (the Xbox pad is plugged while FalloutNV.exe is in front).

    python tools/wc_f6.py --mo2 <instance dir> con <out dir> <command> [<command> ...]
    python tools/wc_f6.py --mo2 <instance dir> still <out dir> <tag> [--secs 8]
    python tools/wc_f6.py --mo2 <instance dir> mouse <out dir> <tag> [--counts 600]
    python tools/wc_f6.py --mo2 <instance dir> key <out dir> <tag> [--vk 0x57] [--hold 1.0]
    python tools/wc_f6.py --mo2 <instance dir> cue <out dir> <text>
    python tools/wc_f6.py pad <out dir> <tag> [--idle 3] [--timeout 300]
    python tools/wc_f6.py cmp <a.png> <b.png>
    python tools/wc_f6.py play <out dir> <tag> [--every 10] [--away 60] [--most 1500] [--idle 0]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. Each command appends to
<out dir>/actions.txt.

con:   console commands (checked open and close); the lines ConsoleOut.txt gained go to <out dir>/console.txt.
still: the pad's state, a picture, --secs seconds with no input, a second picture; prints the view's shift between
       them (phase correlation on the middle of the picture) and the pad's state again. Shows whether the view
       or the character drifts while nobody touches anything.
mouse: a picture, a turn of --counts mouse counts to the right over 0.5 s, a picture; prints the shift. Shows
       whether the mouse still turns the view.
key:   a picture, the key held for --hold s, a picture; prints the shift (W walks forward: the picture grows).
cue:   a message box in the game for the user (MessageBoxEx), closed by the user's A or Enter.
pad:   waits up to --timeout s for any change on the pad, then logs every change to <out dir>/<tag>_pad.csv
       until the pad has been idle (all zero, or the same state) for --idle s; prints what was used.
cmp:   the shift between two pictures (no game needed).
play:  the user's play: logs every pad change with whether the game is in front (<tag>_pad.csv) and takes a
       half-size picture every --every s while the game is in front. Ends when the game has been out of front
       for --away s after some pad input (the user went to write to Claude), when the game exits, or at --most s.
"""
import argparse
import csv
import math
import sys
import time
from pathlib import Path

import fnv_drive as fd
import pad_watch as pw
import wc_s3
from fnv_drive import Game

HERE = Path(__file__).resolve().parent


def log(out: Path, text: str):
    line = f"{time.strftime('%H:%M:%S')}  {text}"
    print(line, flush=True)
    with open(out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def pad_text() -> str:
    v = pw.get()
    if v is None:
        return "no pad in slot 0"
    b, lt, rt, lx, ly, rx, ry = v
    return (f"buttons {b:#06x} LT {lt} RT {rt} L ({lx}, {ly}) {math.hypot(lx, ly) / 327.67:.1f}% "
            f"R ({rx}, {ry}) {math.hypot(rx, ry) / 327.67:.1f}%")


def gray(p: Path, box=(480, 200, 960, 640)):
    """The middle of a picture in gray (x0, y0, w, h of a 1920x1080 frame), as float32."""
    import numpy as np
    from PIL import Image
    im = Image.open(p).convert("L")
    x0, y0, w, h = box
    sx, sy = im.width / 1920, im.height / 1080
    im = im.crop((int(x0 * sx), int(y0 * sy), int((x0 + w) * sx), int((y0 + h) * sy)))
    return np.asarray(im, dtype=np.float32)


def shift(a: Path, b: Path) -> str:
    import numpy as np
    from wc_p4_shake import phase_shift
    fa, fb = gray(a), gray(b)
    win = np.outer(np.hanning(fa.shape[0]), np.hanning(fa.shape[1])).astype(np.float32)
    dx, dy, pk = phase_shift(fa, fb, win)
    mad = float(np.abs(fa - fb).mean())
    return f"shift x {dx:+.2f} px, y {dy:+.2f} px (peak {pk:.3f}); mean abs difference {mad:.2f} levels"


def pic(out: Path, name: str) -> Path:
    p = out / f"{name}.png"
    fd.shot(str(p), exe="FalloutNV.exe")
    return p


def cmd_still(out: Path, tag: str, secs: float):
    log(out, f"{tag}: pad before: {pad_text()}")
    a = pic(out, f"{tag}_a")
    t0 = time.time()
    time.sleep(secs)
    b = pic(out, f"{tag}_b")
    log(out, f"{tag}: pictures {time.time() - t0:.1f} s apart, no input; {shift(a, b)}")
    log(out, f"{tag}: pad after: {pad_text()}")


def cmd_mouse(out: Path, g: Game, tag: str, counts: int):
    log(out, f"{tag}: pad: {pad_text()}")
    a = pic(out, f"{tag}_a")
    g.turn(counts, 0, 0.5)
    time.sleep(0.5)
    b = pic(out, f"{tag}_b")
    log(out, f"{tag}: mouse {counts} counts right; {shift(a, b)}")


def cmd_key(out: Path, g: Game, tag: str, vk: str, hold: float):
    log(out, f"{tag}: pad: {pad_text()}")
    a = pic(out, f"{tag}_a")
    g.change_keys([], [vk])
    time.sleep(hold)
    g.change_keys([vk], [])
    time.sleep(0.5)
    b = pic(out, f"{tag}_b")
    log(out, f"{tag}: key {vk} held {hold} s; {shift(a, b)}")


def cmd_pad(out: Path, tag: str, idle: float, timeout: float):
    t0 = time.time()
    start = pw.get()
    log(out, f"{tag}: waiting for the pad; start state {start}")
    while pw.get() == start:
        if time.time() - t0 > timeout:
            log(out, f"{tag}: no pad input in {timeout:.0f} s")
            return
        time.sleep(0.02)
    ts = time.time()
    log(out, f"{tag}: input after {ts - t0:.1f} s")
    rows, last, last_change, seen = [], None, ts, set()
    maxr = [0.0, 0.0]
    while True:
        now = time.time()
        v = pw.get() or pw.IDLE
        if v != last:
            rows.append((round(now - ts, 3),) + v)
            last, last_change = v, now
            seen.update(n for bit, n in pw.NAMES.items() if v[0] & bit)
            maxr = [max(maxr[0], math.hypot(v[3], v[4]) / 327.67), max(maxr[1], math.hypot(v[5], v[6]) / 327.67)]
        if now - last_change > idle:
            break
        time.sleep(0.01)
    with open(out / f"{tag}_pad.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "buttons", "LT", "RT", "LX", "LY", "RX", "RY"])
        w.writerows(rows)
    log(out, f"{tag}: {last_change - ts:.1f} s of input, {len(rows)} changes; buttons "
             f"{', '.join(sorted(seen)) or 'none'}; max left {maxr[0]:.0f}%, right {maxr[1]:.0f}%; "
             f"at rest now: {pad_text()}")


def game_pid() -> int | None:
    import subprocess
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Process FalloutNV -ErrorAction SilentlyContinue).Id"],
                       capture_output=True, text=True, creationflags=fd.NO_WINDOW)
    s = r.stdout.strip()
    return int(s.split()[0]) if s else None


def fg_pid() -> int:
    import ctypes
    u = ctypes.windll.user32
    pid = ctypes.c_ulong()
    u.GetWindowThreadProcessId(u.GetForegroundWindow(), ctypes.byref(pid))
    return pid.value


def cmd_play(out: Path, tag: str, every: float, away: float, most: float, idle: float = 0.0):
    """The user's play: every pad change with the time and whether the game is in front, and a picture every
    `every` s while the game is in front. Ends when the game has been out of front for `away` s after some pad
    input, when the game exits, after `most` s, or (with `idle` > 0) when the pad has not changed for `idle` s
    after some input."""
    import threading
    gp = game_pid()
    if gp is None:
        sys.exit("no FalloutNV process")
    t0 = time.time()
    rows, last, seen = [], None, set()
    maxr, maxt = [0.0, 0.0], [0, 0]
    played = False
    away_since = None
    nshot, next_shot, th, fails = 0, t0 + 2, None, 0
    first_input = last_input = None

    def take(n):
        nonlocal fails
        try:
            fd.shot(str(out / f"{tag}_{n:03d}.png"), exe="FalloutNV.exe", scale=0.5)
            (out / f"{tag}_{n:03d}.png").unlink()   # keep the half-size picture only
        except BaseException:
            fails += 1

    log(out, f"{tag}: watching (pictures every {every:.0f} s while the game is in front)")
    while time.time() - t0 < most:
        now = time.time()
        front = fg_pid() == gp
        v = pw.get()
        state = (front, v)
        if state != last:
            rows.append((round(now - t0, 3), int(front)) + (v if v else ("none",) * 7))
            if v and last is not None and last[1] is not None and v != last[1]:
                first_input = first_input or now
                last_input = now
                played = True
            if v:
                seen.update(n for bit, n in pw.NAMES.items() if v[0] & bit)
                maxt = [max(maxt[0], v[1]), max(maxt[1], v[2])]
                maxr = [max(maxr[0], math.hypot(v[3], v[4]) / 327.67),
                        max(maxr[1], math.hypot(v[5], v[6]) / 327.67)]
            last = state
        away_since = None if front else (away_since or now)
        if played and away_since and now - away_since > away:
            break
        if idle > 0 and played and last_input and now - last_input > idle:
            log(out, f"{tag}: the pad idle for {idle:.0f} s")
            break
        if front and now >= next_shot and (th is None or not th.is_alive()):
            nshot += 1
            th = threading.Thread(target=take, args=(nshot,), daemon=True)
            th.start()
            next_shot = now + every
        if not game_pid_cached(gp):
            log(out, f"{tag}: the game exited")
            break
        time.sleep(0.01)
    if th:
        th.join(timeout=25)
    with open(out / f"{tag}_pad.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "game_in_front", "buttons", "LT", "RT", "LX", "LY", "RX", "RY"])
        w.writerows(rows)
    span = (last_input - first_input) if first_input and last_input else 0.0
    log(out, f"{tag}: {len(rows)} changes; pad input from first to last {span:.0f} s; pictures {nshot} "
             f"({fails} failed); buttons {', '.join(sorted(seen)) or 'none'}; max left {maxr[0]:.0f}%, "
             f"right {maxr[1]:.0f}%, LT {maxt[0]}, RT {maxt[1]}")


_alive_checked = [0.0, True]


def game_pid_cached(gp: int) -> bool:
    """Whether the game process still runs, checked at most every 5 s."""
    import ctypes
    now = time.time()
    if now - _alive_checked[0] >= 5:
        _alive_checked[0] = now
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, gp)   # PROCESS_QUERY_LIMITED_INFORMATION
        code = ctypes.c_ulong()
        ok = h and ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        if h:
            ctypes.windll.kernel32.CloseHandle(h)
        _alive_checked[1] = bool(ok) and code.value == 259   # STILL_ACTIVE
    return _alive_checked[1]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("con")
    c.add_argument("out", type=Path)
    c.add_argument("cmds", nargs="+")
    s = sub.add_parser("still")
    s.add_argument("out", type=Path)
    s.add_argument("tag")
    s.add_argument("--secs", type=float, default=8.0)
    m = sub.add_parser("mouse")
    m.add_argument("out", type=Path)
    m.add_argument("tag")
    m.add_argument("--counts", type=int, default=600)
    k = sub.add_parser("key")
    k.add_argument("out", type=Path)
    k.add_argument("tag")
    k.add_argument("--vk", default="0x57")
    k.add_argument("--hold", type=float, default=1.0)
    q = sub.add_parser("cue")
    q.add_argument("out", type=Path)
    q.add_argument("text")
    w = sub.add_parser("pad")
    w.add_argument("out", type=Path)
    w.add_argument("tag")
    w.add_argument("--idle", type=float, default=3.0)
    w.add_argument("--timeout", type=float, default=300.0)
    x = sub.add_parser("cmp")
    x.add_argument("a", type=Path)
    x.add_argument("b", type=Path)
    y = sub.add_parser("play")
    y.add_argument("out", type=Path)
    y.add_argument("tag")
    y.add_argument("--every", type=float, default=10.0)
    y.add_argument("--away", type=float, default=60.0)
    y.add_argument("--most", type=float, default=1500.0)
    y.add_argument("--idle", type=float, default=0.0, help="end when the pad has not changed for this many s")
    a = p.parse_args()
    if a.cmd == "cmp":
        print(shift(a.a, a.b))
        return 0
    a.out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "pad":
        cmd_pad(a.out, a.tag, a.idle, a.timeout)
        return 0
    if a.cmd == "play":
        cmd_play(a.out, a.tag, a.every, a.away, a.most, a.idle)
        return 0
    if not a.mo2:
        sys.exit("--mo2 is needed")
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"   # the list's console key (Right Ctrl)
    g = Game()
    if a.cmd == "con":
        lines = wc_s3.console_lines(a.cmds, g, wait_s=0.8)
        with open(a.out / "console.txt", "a", encoding="utf-8") as fh:
            fh.write(f"== {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(lines) + "\n")
        log(a.out, "console: " + "; ".join(a.cmds))
        print("\n".join(lines), flush=True)
    elif a.cmd == "still":
        cmd_still(a.out, a.tag, a.secs)
    elif a.cmd == "mouse":
        cmd_mouse(a.out, g, a.tag, a.counts)
    elif a.cmd == "key":
        cmd_key(a.out, g, a.tag, a.vk, a.hold)
    elif a.cmd == "cue":
        g.console([f'MessageBoxEx "{a.text}"'])
        log(a.out, f"cue: {a.text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
