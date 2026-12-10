r"""Version 20's take, M3 on the pad (docs/feature-plan.md, F6, "M3 on the pad", "The take", steps 4 to 6).

    python tools/wc_f6_m3.py --mo2 <instance dir> case <out dir> <name> "<cue text>" [--drawn] [--first]
                             [--sneak] [--no-reset] [--idle 4] [--timeout 300]
    python tools/wc_f6_m3.py an <frames.csv> [--from FRAME] [--to FRAME] [--held 1.0]
    python tools/wc_f6_m3.py rows <frames.csv> FROM TO

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1` and `bLogMove = 1`, and a save is loaded.

case: puts the player on S3's street spot (tools/wc_p2.py's reset: third person, holstered or drawn, the view
      at heading 90, the body with it), then first person (--first) or sneaking (--sneak, Left Ctrl) if asked,
      shows the cue box in the game (closed by the user's A), waits for the user's stick, logs every pad change
      to <name>_pad.csv until the pad has been idle --idle s, and slices the frame log to <name>-frames.csv
      (with <name>-NVCombat.log). Then prints `an` of the slice into <name>-an.txt.
an:   the numbers of the take's step 5. Travel: the direction of `pos` from row to row (clockwise from north,
      as `heading`), in rows with a ground speed above 100 units/s. Want: `view_yaw` plus atan2(stick_x,
      stick_y). Checks:
        A  pad 1 and turn_mode not 1: travel within 15 degrees of heading
        B  the same rows from --held s after a held push on (stick radius 0.3 or more, its angle and the view
           within 3 degrees of where the push began): travel within 5 degrees of want
        C  pad 1 and turn_mode not 1: mv_out has 0x40
        D  pad not 0 and turn_mode 1 (aim, first person): mv_out is mv_in, travel within 10 degrees of want
        E  the heading's largest step in one frame (all rows, and pad rows)
        F  pad is never 2
      and for the comparison with `[Turn] bStick = 0`: pad 3 and turn_mode not 1, travel against heading.
rows: prints the main columns of rows FROM..TO with the travel.
"""
import argparse
import csv
import math
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLS = ("frame", "t", "third", "weapon_out", "aim_flag", "pos_x", "pos_y", "heading", "view_yaw", "mv_in",
        "mv_out", "turn_mode", "pad", "stick_x", "stick_y")


def wrap(a: float) -> float:
    """An angle in degrees to -180..180."""
    return (a + 180.0) % 360.0 - 180.0


def load(path: Path, lo=None, hi=None) -> list[dict]:
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                fr = int(r["frame"])
            except (TypeError, ValueError):
                continue
            if (lo is None or fr >= lo) and (hi is None or fr <= hi):
                rows.append(r)
    return rows


def enrich(rows: list[dict]) -> list[dict]:
    """Numbers per row: travel and speed against the row before, heading, view, stick angle and want."""
    out = []
    prev = None
    for r in rows:
        try:
            e = {"frame": int(r["frame"]), "t": float(r["t"]), "x": float(r["pos_x"]), "y": float(r["pos_y"]),
                 "heading": math.degrees(float(r["heading"])) % 360, "view": math.degrees(float(r["view_yaw"])) % 360,
                 "mv_in": int(r["mv_in"], 0) if r["mv_in"].startswith("0x") else int(r["mv_in"]),
                 "mv_out": int(r["mv_out"], 0) if r["mv_out"].startswith("0x") else int(r["mv_out"]),
                 "mode": int(r["turn_mode"]), "pad": int(r.get("pad", 0) or 0),
                 "sx": float(r.get("stick_x", 0) or 0), "sy": float(r.get("stick_y", 0) or 0),
                 "third": r.get("third"), "weapon_out": r.get("weapon_out"), "aim": r.get("aim_flag")}
        except (KeyError, ValueError):
            continue
        e["radius"] = math.hypot(e["sx"], e["sy"])
        e["stick"] = math.degrees(math.atan2(e["sx"], e["sy"])) if e["radius"] > 0 else None
        e["want"] = (e["view"] + e["stick"]) % 360 if e["stick"] is not None else None
        e["speed"] = 0.0
        e["travel"] = None
        if prev is not None:
            dt = e["t"] - prev["t"]
            dx, dy = e["x"] - prev["x"], e["y"] - prev["y"]
            d = math.hypot(dx, dy)
            if dt > 0 and d > 0:
                e["speed"] = d / dt
                e["travel"] = math.degrees(math.atan2(dx, dy)) % 360
            e["hstep"] = wrap(e["heading"] - prev["heading"])
        else:
            e["hstep"] = 0.0
        out.append(e)
        prev = e
    return out


def held_since(rows: list[dict]) -> None:
    """For each row, the seconds since a held push began (None outside one): stick radius 0.3 or more, its angle
    and the view within 3 degrees of the push's first row."""
    start = None
    for e in rows:
        if e["stick"] is None or e["radius"] < 0.3:
            start = None
        elif start is None or abs(wrap(e["stick"] - start["stick"])) > 3 or abs(wrap(e["view"] - start["view"])) > 3:
            start = e
        e["held"] = e["t"] - start["t"] if start is not None else None


def stats(vals: list[float]) -> str:
    if not vals:
        return "no rows"
    a = sorted(abs(v) for v in vals)
    p95 = a[min(len(a) - 1, int(0.95 * len(a)))]
    mean = sum(vals) / len(vals)
    return f"{len(vals)} rows, mean {mean:+.2f}, |p95| {p95:.2f}, |max| {a[-1]:.2f}"


def worst(rows: list[dict], key, n=3) -> str:
    rs = sorted(rows, key=lambda e: -abs(key(e)))[:n]
    return "; ".join(f"frame {e['frame']} ({key(e):+.1f})" for e in rs)


def analyse(rows: list[dict], held_s: float = 1.0) -> list[str]:
    held_since(rows)
    L = []
    if not rows:
        return ["no rows"]
    L.append(f"rows {len(rows)}, frames {rows[0]['frame']}..{rows[-1]['frame']}, t {rows[0]['t']:.2f}..{rows[-1]['t']:.2f}")
    counts = {}
    for e in rows:
        counts[e["pad"]] = counts.get(e["pad"], 0) + 1
    L.append("pad values: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    modes = {}
    for e in rows:
        modes[e["mode"]] = modes.get(e["mode"], 0) + 1
    L.append("turn_mode values: " + ", ".join(f"{k}: {v}" for k, v in sorted(modes.items())))
    moving = [e for e in rows if e["travel"] is not None and e["speed"] > 100]
    L.append(f"rows moving above 100 units/s: {len(moving)}")
    ok = True

    a_rows = [e for e in moving if e["pad"] == 1 and e["mode"] != 1]
    a_d = [wrap(e["travel"] - e["heading"]) for e in a_rows]
    a_bad = [e for e in a_rows if abs(wrap(e["travel"] - e["heading"])) > 15]
    L.append(f"A travel - heading, pad 1, turn_mode not 1: {stats(a_d)}; over 15: {len(a_bad)}"
             + (f" ({worst(a_bad, lambda e: wrap(e['travel'] - e['heading']))})" if a_bad else ""))
    ok &= not a_bad

    b_rows = [e for e in a_rows if e["held"] is not None and e["held"] >= held_s and e["want"] is not None]
    b_d = [wrap(e["travel"] - e["want"]) for e in b_rows]
    b_bad = [e for e in b_rows if abs(wrap(e["travel"] - e["want"])) > 5]
    L.append(f"B travel - want, held push from {held_s:.1f} s: {stats(b_d)}; over 5: {len(b_bad)}"
             + (f" ({worst(b_bad, lambda e: wrap(e['travel'] - e['want']))})" if b_bad else ""))
    ok &= not b_bad
    bh = [wrap(e["heading"] - e["want"]) for e in b_rows]
    L.append(f"  heading - want in the same rows: {stats(bh)}")

    c_rows = [e for e in rows if e["pad"] == 1 and e["mode"] != 1]
    c_bad = [e for e in c_rows if not e["mv_out"] & 0x40]
    L.append(f"C mv_out with 0x40, pad 1, turn_mode not 1: {len(c_rows) - len(c_bad)} of {len(c_rows)}"
             + (f"; without: frames {', '.join(str(e['frame']) for e in c_bad[:8])}" if c_bad else ""))
    ok &= not c_bad

    d_rows = [e for e in rows if e["pad"] != 0 and e["mode"] == 1]
    d_word = [e for e in d_rows if e["mv_out"] != e["mv_in"]]
    d_mov = [e for e in d_rows if e["travel"] is not None and e["speed"] > 100 and e["want"] is not None]
    d_d = [wrap(e["travel"] - e["want"]) for e in d_mov]
    d_bad = [e for e in d_mov if abs(wrap(e["travel"] - e["want"])) > 10]
    L.append(f"D pad rows with turn_mode 1: {len(d_rows)}; mv_out != mv_in: {len(d_word)}"
             + (f" (frames {', '.join(str(e['frame']) for e in d_word[:8])})" if d_word else ""))
    L.append(f"  travel - want there: {stats(d_d)}; over 10: {len(d_bad)}"
             + (f" ({worst(d_bad, lambda e: wrap(e['travel'] - e['want']))})" if d_bad else ""))
    ok &= not d_word and not d_bad

    steps = [e for e in rows[1:]]
    if steps:
        m = max(steps, key=lambda e: abs(e["hstep"]))
        L.append(f"E heading's largest step a frame, all rows: {m['hstep']:+.2f} at frame {m['frame']} "
                 f"(turn_mode {m['mode']}, pad {m['pad']})")
        ps = [e for e in steps if e["pad"] == 1]
        if ps:
            m = max(ps, key=lambda e: abs(e["hstep"]))
            L.append(f"  in pad 1 rows: {m['hstep']:+.2f} at frame {m['frame']} (turn_mode {m['mode']})")

    f2 = counts.get(2, 0)
    L.append(f"F pad 2 rows: {f2}")
    ok &= f2 == 0

    g_rows = [e for e in moving if e["pad"] == 3 and e["mode"] != 1]
    if g_rows:
        g_d = [wrap(e["travel"] - e["heading"]) for e in g_rows]
        L.append(f"pad 3, turn_mode not 1 (bStick 0 or [Turn] off): travel - heading {stats(g_d)}")
        gw = [wrap(e["travel"] - e["want"]) for e in g_rows if e["want"] is not None]
        L.append(f"  travel - want there: {stats(gw)}")

    segs = []
    cur = None
    for e in rows:
        if e["held"] is not None and e["held"] == 0.0:
            cur = {"start": e, "rows": []}
            segs.append(cur)
        if e["held"] is None:
            cur = None
        if cur is not None:
            cur["rows"].append(e)
    L.append("held pushes of 1 s or more (start frame, length, stick angle and radius, view; from 1 s on: travel - "
             "want, travel - heading, speed):")
    for s in segs:
        rs = s["rows"]
        if rs[-1]["t"] - rs[0]["t"] < 1.0:
            continue
        late = [e for e in rs if e["held"] >= held_s and e["travel"] is not None and e["speed"] > 100]
        tw = [wrap(e["travel"] - e["want"]) for e in late]
        th = [wrap(e["travel"] - e["heading"]) for e in late]
        sp = [e["speed"] for e in late]
        st = s["start"]
        L.append(f"  {st['frame']}: {rs[-1]['t'] - rs[0]['t']:.2f} s, stick {st['stick']:+.1f} r {st['radius']:.2f}, "
                 f"view {st['view']:.1f}, pad {st['pad']}, mode {st['mode']}: "
                 + (f"{sum(tw) / len(tw):+.1f} (max {max(abs(v) for v in tw):.1f}), "
                    f"{sum(th) / len(th):+.1f} (max {max(abs(v) for v in th):.1f}), "
                    f"{sum(sp) / len(sp):.0f} u/s" if late else "not moving above 100 u/s"))
    L.append("RESULT: " + ("pass" if ok else "FAIL") + " (A, B, C, D, F)")
    return L


def cmd_an(a):
    rows = enrich(load(a.csv, a.lo, a.hi))
    print("\n".join(analyse(rows, a.held)), flush=True)


def cmd_rows(a):
    rows = enrich(load(a.csv, a.lo, a.hi))
    print("frame      t  third wpn aim heading   view  mv_in  mv_out mode pad  stick_x stick_y  want  travel  speed")
    for e in rows:
        tv = f"{e['travel']:6.1f}" if e["travel"] is not None else "     -"
        wn = f"{e['want']:6.1f}" if e["want"] is not None else "     -"
        print(f"{e['frame']:6d} {e['t']:8.3f} {e['third']:>3} {e['weapon_out']:>3} {e['aim']:>3} {e['heading']:7.2f} "
              f"{e['view']:6.2f} {e['mv_in']:#06x} {e['mv_out']:#06x} {e['mode']:4d} {e['pad']:3d} {e['sx']:7.2f} "
              f"{e['sy']:7.2f} {wn} {tv} {e['speed']:6.0f}")


def log(out: Path, text: str):
    line = f"{time.strftime('%H:%M:%S')}  {text}"
    print(line, flush=True)
    with open(out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def stick_on(v, at=20.0) -> bool:
    return v is not None and (math.hypot(v[3], v[4]) / 327.67 >= at or math.hypot(v[5], v[6]) / 327.67 >= at)


def busy(v) -> bool:
    """The pad is in use: a button, a trigger or a stick beyond 15 %."""
    return v is not None and (v[0] != 0 or v[1] > 30 or v[2] > 30 or stick_on(v, 15.0))


def cmd_case(a):
    import fnv_drive as fd
    import pad_watch as pw
    import wc_p2

    from fnv_drive import Game, VK_F, VK_LCTRL, PISTOL, frame_now, slice_log, last_row, wait
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"
    out = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    if not a.no_reset:
        if a.drawn:
            g.console_checked([f"player.additem {PISTOL} 1", f"player.equipitem {PISTOL}"], wait_s=0.8)
            wait(1.0)
        wc_p2.reset(g, a.drawn)
        if a.first:
            g.key(VK_F, pause=2.5)
        if a.sneak:
            g.key(VK_LCTRL, pause=1.0)
        r = last_row()
        log(out, f"{a.name}: placed: third {r['third']}, weapon_out {r['weapon_out']}, mv_in {r['mv_in']}, "
                 f"view {math.degrees(float(r['view_yaw'])) % 360:.2f}, body {math.degrees(float(r['heading'])) % 360:.2f}")
    for attempt in range(3):
        g.console([f'MessageBoxEx "{a.text}"'])
        log(out, f"{a.name}: cue: {a.text}")
        # the box stops the camera frames; frames that go on mean it did not open (the game out of front)
        fa = frame_now()
        time.sleep(0.6)
        fb = frame_now()
        if fb - fa < 40:
            break
        log(out, f"{a.name}: the box did not open ({fb - fa} frames in 1.3 s); again")
        g.d.focus()
        time.sleep(1.0)
    f0 = frame_now()
    t0 = time.time()
    rows, last = [], None
    # the box stops the camera frames: wait until the frame log moves again (the box closed), then for the stick
    while frame_now() <= f0 + 5:
        if time.time() - t0 > a.timeout:
            log(out, f"{a.name}: the box stayed open {a.timeout:.0f} s")
            break
    log(out, f"{a.name}: the box closed after about {time.time() - t0:.1f} s")
    while not stick_on(pw.get()):
        if time.time() - t0 > a.timeout:
            log(out, f"{a.name}: no stick in {a.timeout:.0f} s")
            break
        time.sleep(0.01)
    ts = time.time()
    log(out, f"{a.name}: the stick after {ts - t0:.1f} s")
    last_busy = ts
    while time.time() - ts < a.timeout:
        now = time.time()
        v = pw.get() or pw.IDLE
        if v != last:
            rows.append((round(now - ts, 3),) + v)
            last = v
        if busy(v):
            last_busy = now
        if now - last_busy > a.idle:
            break
        time.sleep(0.01)
    with open(out / f"{a.name}_pad.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "buttons", "LT", "RT", "LX", "LY", "RX", "RY"])
        w.writerows(rows)
    f1 = frame_now()
    n = slice_log(f0 - 30, f1, out / f"{a.name}-frames.csv")
    shutil.copy2(fd.PLUGIN_LOG, out / f"{a.name}-NVCombat.log")
    if a.sneak and not a.no_reset:
        g.key(VK_LCTRL, pause=1.0)
    if a.first and not a.no_reset:
        g.key(VK_F, pause=2.5)
    g.close()
    log(out, f"{a.name}: pad input {last_busy - ts:.1f} s, {len(rows)} changes; frames {f0}..{f1}, {n} rows")
    lines = analyse(enrich(load(out / f"{a.name}-frames.csv")))
    (out / f"{a.name}-an.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("case")
    c.add_argument("out", type=Path)
    c.add_argument("name")
    c.add_argument("text")
    c.add_argument("--drawn", action="store_true")
    c.add_argument("--first", action="store_true")
    c.add_argument("--sneak", action="store_true")
    c.add_argument("--no-reset", action="store_true")
    c.add_argument("--idle", type=float, default=4.0)
    c.add_argument("--timeout", type=float, default=300.0)
    n = sub.add_parser("an")
    n.add_argument("csv", type=Path)
    n.add_argument("--from", dest="lo", type=int)
    n.add_argument("--to", dest="hi", type=int)
    n.add_argument("--held", type=float, default=1.0)
    r = sub.add_parser("rows")
    r.add_argument("csv", type=Path)
    r.add_argument("lo", type=int)
    r.add_argument("hi", type=int)
    a = p.parse_args()
    if a.cmd == "an":
        cmd_an(a)
    elif a.cmd == "rows":
        cmd_rows(a)
    else:
        if not a.mo2:
            sys.exit("--mo2 is needed")
        cmd_case(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
