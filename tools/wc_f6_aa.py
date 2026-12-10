r"""F6 step 2, Soft-Lock Aim-Assist (docs/feature-plan.md, F6, "Step 2"): the driven check of the snap.

    python tools/wc_f6_aa.py --mo2 <instance dir> point <out dir> --off DEG [--ref EasyPeteRef] [--rounds 2]
    python tools/wc_f6_aa.py --mo2 <instance dir> aim <out dir> <name> [--hold 1.6] [--ref EasyPeteRef]
    python tools/wc_f6_aa.py --mo2 <instance dir> padaim <out dir> <name> "<cue text>" [--ref EasyPeteRef]
    python tools/wc_f6_aa.py an <out dir> <name>

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1` and `bLogMove = 1`, a weapon drawn, and the mod ticked.

The mod's script (AimAssist.esp, read 2026-11-30): for TrackTime s (0.3 in its INI) after the aim control goes
down with a weapon out, it picks the nearest actor that is not a teammate, not dead, disabled or restrained,
in line of sight and under 2400 units away, whose neck is within about 55 units across and 66 up or down of the
view's line (or the actor under the crosshair), and turns the player's angles toward that neck from the camera
each rendered frame, faster as the 0.3 s run out. The pad's right stick weakens the pull; the mouse does not.

Use a ref that stands still (2026-11-30: a settler moved 450 units in front of the player by console, with
`tai`; that session crashed with `tai` on, cause not known, docs/feature-plan.md, F6, "Step 2's try"). In the
copy of 2026-11-30 the mod's `IsControlPressed 6` read 0 for a held right mouse button, so `aim` showed no snap.
Each command first waits up to 240 s for the game to be in front.

point: reads the ref's position by console; then --rounds times: a short aim to read the camera's place at aim
       from the frame log, and a turn of the view (by mouse, tools/wc_p3_v16.py face) to the bearing from that
       place to the ref plus --off degrees. The short aims can set the mod off.
aim:   the ref's position by console, a picture, the aim down (right mouse button) for --hold s with a picture
       0.5 s in, the aim up, 1.0 s, a picture; slices the frame log to <name>-frames.csv and writes
       <name>-actions.json; then prints `an`.
padaim: the user's aim on the pad: the mod's quest variables by console, a cue box (closed by A), then the pad's
       log from the first LT press until the pad is idle --idle s, the frame log's slice, the quest variables
       again, and `an`. Not run yet (the game had crashed before it).
an:    the view's yaw and pitch from the row before the aim through the first second, the largest step in one
       frame, the view's change in the 0.5 s after the aim ends (a jump back would show there), and how far the
       crosshair's point (d30) and the view's bearing end from the ref. Into <name>-an.txt too.
"""
import argparse
import csv
import json
import math
import re
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_p3_v16
import wc_s3
from fnv_drive import Game, frame_now, last_row, slice_log, wait

NECK = 103.0   # about the neck's height over a standing human's feet, minus the mod's VerticalAimOffset 7


def ref_pos(g: Game, ref: str) -> tuple[float, float, float]:
    lines = wc_s3.console_lines([f"{ref}.GetPos X", f"{ref}.GetPos Y", f"{ref}.GetPos Z"], g)
    vals = []
    for ln in lines:
        m = re.search(r"GetPos:\s*[XYZ]\s*>>\s*(-?[\d.]+)", ln)
        if m:
            vals.append(float(m.group(1)))
    if len(vals) < 3:
        print("\n".join(lines))
        sys.exit("could not read the ref's position")
    return vals[-3], vals[-2], vals[-1]


def bearing(dx: float, dy: float) -> float:
    return math.degrees(math.atan2(dx, dy)) % 360


def wrap(a: float) -> float:
    return (a + 180) % 360 - 180


def aim_camera(g: Game) -> tuple[float, float]:
    """The camera's place at aim: the aim down, a row read while it holds, the aim up. Waits 2 s after, past the
    mod's 0.3 s and the aim's end."""
    g.aim(True)
    wait(0.4)
    r = last_row()
    g.aim(False)
    wait(2.0)
    if r["aim_on"] != "1":
        sys.exit("the row read was not at aim")
    return float(r["out_x"]), float(r["out_y"])


def cmd_point(out: Path, g: Game, ref: str, off: float, rounds: int):
    tx, ty, tz = ref_pos(g, ref)
    b = dist = 0.0
    for _ in range(max(1, rounds)):
        cx, cy = aim_camera(g)
        b = bearing(tx - cx, ty - cy)
        dist = math.hypot(tx - cx, ty - cy)
        print(f"{ref} at {tx:.1f} {ty:.1f} {tz:.1f}; from the aim camera {dist:.0f} units at bearing {b:.2f}",
              flush=True)
        wc_p3_v16.cmd_face(g, (b + off) % 360, 0.063)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(f"{time.strftime('%H:%M:%S')}  point {ref} off {off}: target {tx:.1f} {ty:.1f} {tz:.1f}, "
                 f"bearing {b:.2f}, {dist:.0f} units\n")


def cmd_aim(out: Path, g: Game, name: str, ref: str, hold: float):
    out.mkdir(parents=True, exist_ok=True)
    tx, ty, tz = ref_pos(g, ref)
    wait(0.6)
    fd.shot(str(out / f"{name}_before.png"), exe="FalloutNV.exe", scale=1.0)
    f0 = frame_now()
    t0 = time.perf_counter()
    notes = []

    def note(text):
        notes.append(f"{time.perf_counter() - t0:.3f}  {text}")
        print(notes[-1], flush=True)

    g.aim(True)
    note("aim down")
    wait(0.5)
    fd.shot(str(out / f"{name}_aim.png"), exe="FalloutNV.exe", scale=1.0)
    note("picture at aim returned")
    rest = hold - (time.perf_counter() - t0)
    if rest > 0:
        wait(rest)
    g.aim(False)
    note("aim up")
    wait(1.0)
    fd.shot(str(out / f"{name}_after.png"), exe="FalloutNV.exe", scale=1.0)
    note("picture after returned")
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    note(f"frames {f0} to {f1}, {n} rows")
    meta = {"name": name, "ref": ref, "target": [tx, ty, tz], "hold": hold, "f0": f0, "f1": f1, "notes": notes,
            "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / f"{name}-actions.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    cmd_an(out, name)


def quest_vars(g: Game) -> list[str]:
    """The mod's quest variables that show whether its target search ran (fClosest is 9999 or a distance once it
    has run, 0 before) and whether it saw the aim control."""
    q = ['print "aa: aiming " + $AimAssistQ.iAiming + " holding " + $AimAssistQ.iHolding + " closest " + '
         '$AimAssistQ.fClosest + " hor " + $AimAssistQ.fHor + " ver " + $AimAssistQ.fVer + " track " + '
         '$AimAssistQ.fTimeBase']
    return [ln for ln in wc_s3.console_lines(q, g) if "aa:" in ln and "print" not in ln]


def cmd_padaim(out: Path, g: Game, name: str, ref: str, text: str, idle: float, timeout: float):
    """The user's pad aim, started by a cue box (as tools/wc_f6_m3.py case): the frame log and the pad's log."""
    import csv as csv_
    import pad_watch as pw
    from wc_f6_m3 import busy
    out.mkdir(parents=True, exist_ok=True)
    tx, ty, tz = ref_pos(g, ref)
    before = quest_vars(g)
    wait(0.6)
    fs = frame_now()
    for _ in range(3):
        g.console([f'MessageBoxEx "{text}"'])
        fa = frame_now()
        time.sleep(0.6)
        fb = frame_now()
        if fb - fa < 40:
            break
        g.d.focus()
        time.sleep(1.0)
    f0 = frame_now()
    t0 = time.time()
    while frame_now() <= f0 + 5:
        if time.time() - t0 > timeout:
            sys.exit("the box stayed open")
    print(f"the box closed after {time.time() - t0:.1f} s", flush=True)
    wait(0.3)
    while not ((pw.get() or pw.IDLE)[1] > 30):
        if time.time() - t0 > timeout:
            sys.exit("no left trigger")
        time.sleep(0.01)
    ts = time.time()
    rows, last, last_busy = [], None, ts
    while time.time() - ts < timeout:
        now = time.time()
        v = pw.get() or pw.IDLE
        if v != last:
            rows.append((round(now - ts, 3),) + tuple(v))
            last = v
        if busy(v):
            last_busy = now
        if now - last_busy > idle:
            break
        time.sleep(0.01)
    with open(out / f"{name}_pad.csv", "w", newline="") as fh:
        w = csv_.writer(fh)
        w.writerow(["t", "buttons", "LT", "RT", "LX", "LY", "RX", "RY"])
        w.writerows(rows)
    f1 = frame_now()
    n = slice_log(fs, f1, out / f"{name}-frames.csv")
    after = quest_vars(g)
    meta = {"name": name, "ref": ref, "target": [tx, ty, tz], "cue": text, "f0": fs, "f1": f1, "rows": n,
            "quest_before": before, "quest_after": after, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / f"{name}-actions.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print("quest before:", before, "\nquest after:", after, flush=True)
    cmd_an(out, name)


def cmd_an(out: Path, name: str):
    meta = json.loads((out / f"{name}-actions.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(out / f"{name}-frames.csv", encoding="utf-8")))
    tx, ty, tz = meta["target"]
    lines = [f"{name}: {len(rows)} rows, target {meta['ref']} at {tx:.1f} {ty:.1f} {tz:.1f}"]

    def f(r, k):
        return float(r[k])

    def yaw(r):
        return math.degrees(f(r, "view_yaw")) % 360

    def pitch(r):
        return math.degrees(f(r, "view_pitch"))

    on = [i for i, r in enumerate(rows) if r["aim_on"] == "1" or f(r, "a") > 0]
    if not on:
        lines.append("no aim row")
        print("\n".join(lines))
        return
    i0 = max(0, on[0] - 1)
    i1 = on[-1]
    t0 = f(rows[i0], "t")
    lines.append(f"aim rows {rows[on[0]]['frame']} to {rows[i1]['frame']} ({f(rows[i1], 't') - t0:.2f} s)")

    def want(r):
        cx, cy, cz = f(r, "out_x"), f(r, "out_y"), f(r, "out_z")
        b = bearing(tx - cx, ty - cy)
        p = -math.degrees(math.atan2(tz + NECK - cz, math.hypot(tx - cx, ty - cy)))
        return b, p, math.hypot(tx - cx, ty - cy)

    lines.append("   dt   frame  turn  third  aim_on      a   view_yaw  view_pitch  heading   to_target(yaw,pitch)")
    marks = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.7, 1.0]
    for m in marks:
        j = min(range(i0, len(rows)), key=lambda k: abs(f(rows[k], "t") - t0 - m))
        r = rows[j]
        b, p, _ = want(r)
        lines.append(f"{f(r, 't') - t0:5.2f}  {r['frame']:>6}  {r['turn_mode']:>4}  {r['third']:>5}  {r['aim_on']:>6}"
                     f"  {f(r, 'a'):5.2f}  {yaw(r):9.2f}  {pitch(r):10.2f}  {math.degrees(f(r, 'heading')) % 360:7.2f}"
                     f"   {wrap(b - yaw(r)):+7.2f} {p - pitch(r):+7.2f}")
    win = [k for k in range(i0 + 1, len(rows)) if f(rows[k], "t") - t0 <= 0.6]
    steps = [abs(wrap(yaw(rows[k]) - yaw(rows[k - 1]))) for k in win]
    psteps = [abs(pitch(rows[k]) - pitch(rows[k - 1])) for k in win]
    je = win[-1] if win else i0
    lines.append(f"first 0.6 s: yaw {wrap(yaw(rows[je]) - yaw(rows[i0])):+.2f}, pitch "
                 f"{pitch(rows[je]) - pitch(rows[i0]):+.2f}; largest step in a frame: yaw "
                 f"{max(steps, default=0):.2f}, pitch {max(psteps, default=0):.2f}")
    modes = []
    for k in range(i0, i1 + 1):
        tm = rows[k]["turn_mode"]
        if not modes or modes[-1][0] != tm:
            modes.append([tm, 0])
        modes[-1][1] += 1
    lines.append("turn_mode runs over the aim: " + ", ".join(f"{m} x{c}" for m, c in modes))
    re_ = rows[i1]
    b, p, d = want(re_)
    hx, hy = f(re_, "d30_x"), f(re_, "d30_y")
    lines.append(f"aim end: view {yaw(re_):.2f} / {pitch(re_):.2f}, heading {math.degrees(f(re_, 'heading')) % 360:.2f};"
                 f" to the target {wrap(b - yaw(re_)):+.2f} yaw, {p - pitch(re_):+.2f} pitch at {d:.0f} units;"
                 f" crosshair point {math.hypot(hx - tx, hy - ty):.0f} units across from the target,"
                 f" {math.hypot(hx - f(re_, 'out_x'), hy - f(re_, 'out_y')):.0f} from the camera")
    after = [k for k in range(i1 + 1, len(rows)) if f(rows[k], "t") - f(re_, "t") <= 0.5]
    if after:
        ys = [abs(wrap(yaw(rows[k]) - yaw(re_))) for k in after]
        ps = [abs(pitch(rows[k]) - pitch(re_)) for k in after]
        lines.append(f"0.5 s after the aim ends ({len(after)} rows): the view moved at most {max(ys):.2f} yaw, "
                     f"{max(ps):.2f} pitch; turn_mode {rows[after[-1]]['turn_mode']}")
    text = "\n".join(lines)
    print(text)
    (out / f"{name}-an.txt").write_text(text + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    po = sub.add_parser("point")
    po.add_argument("out", type=Path)
    po.add_argument("--off", type=float, required=True)
    po.add_argument("--ref", default="EasyPeteRef")
    po.add_argument("--rounds", type=int, default=2)
    a = sub.add_parser("aim")
    a.add_argument("out", type=Path)
    a.add_argument("name")
    a.add_argument("--hold", type=float, default=1.6)
    a.add_argument("--ref", default="EasyPeteRef")
    pa = sub.add_parser("padaim")
    pa.add_argument("out", type=Path)
    pa.add_argument("name")
    pa.add_argument("text")
    pa.add_argument("--ref", default="EasyPeteRef")
    pa.add_argument("--idle", type=float, default=3.0)
    pa.add_argument("--timeout", type=float, default=300.0)
    n = sub.add_parser("an")
    n.add_argument("out", type=Path)
    n.add_argument("name")
    args = p.parse_args()
    if args.cmd == "an":
        cmd_an(args.out, args.name)
        return
    fd.use_instance(args.mo2)
    fd.VK_CONSOLE = args.console_vk
    import wc_f6
    gp = wc_f6.game_pid()
    t = time.time()
    while gp and wc_f6.fg_pid() != gp and time.time() - t < 240:
        time.sleep(0.5)
    if time.time() - t > 1:
        print(f"waited {time.time() - t:.0f} s for the game to come to the front", flush=True)
        time.sleep(1.5)
    g = Game()
    try:
        if args.cmd == "point":
            cmd_point(args.out, g, args.ref, args.off, args.rounds)
        elif args.cmd == "padaim":
            cmd_padaim(args.out, g, args.name, args.ref, args.text, args.idle, args.timeout)
        else:
            cmd_aim(args.out, g, args.name, args.ref, args.hold)
    finally:
        g.close()


if __name__ == "__main__":
    main()
