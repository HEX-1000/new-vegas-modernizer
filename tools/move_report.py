"""Markdown tables of one configuration's movement takes, for reference/fnv-movement.md.

    python tools/move_report.py <configuration> [take ...]

Reads what `fnv_drive.py move` wrote into reference/fnv/probe/move/<configuration>/ (<take>-frames.csv,
<take>-actions.txt, <take>-NVCombat.log) and prints one section per take:

- single moves (walk, run, sprint): steady speed, rise (10 to 90 %), fall (90 to 10 %), distance travelled
  after the fall begins, the angle between the direction of travel and the body's heading, the heading's turn;
- moves made of legs without a pause (W then S, sprint into run, the aiming legs): each leg's steady speed and
  direction, and for each change how long the new direction and the new speed take and the lowest speed;
- view turns: how far the camera and the body's heading turned and how far apart they were;
- frames with the vanity camera, frames in which NVCombat did not own the camera, the plugin log's lines.

Times in the actions file are the driver's clock. They are tied to the frame log by the take's first
movement: the first frame at 20 units/s or more is taken as the first movement key. The delay between a key
and the first movement is therefore not measured (the frame log holds no keys). Up to 2026-11-24 a key change
was two driver commands a few ms apart, so a change could hold up to two frames without input; since then
`fnv_drive.py` sends each change as one SendInput call.

All numbers are the game's own values from the plugin's frame log (positions in game units, 1 unit =
1.4288 cm), not readings of a picture.
"""
import csv
import math
import re
import statistics
import sys
from pathlib import Path

UNIT_M = 0.9144 / 64.0
MOVE_OUT = Path(__file__).resolve().parent.parent / "reference" / "fnv" / "probe" / "move"
ORDER = ["F03a", "F03s1", "F03s2", "F03s3", "F03b", "F03c", "F03-1st", "F13", "F13d", "F13dp", "F14", "F15a", "F15b",
         "F05", "F16"]
TITLES = {
    "F03a": "third person, holstered: walk 5 s, run 5 s",
    "F03s1": "third person, holstered: sprint 5 s",
    "F03s2": "third person, holstered: run 2 s and sprint 3 s without stopping",
    "F03s3": "third person, holstered: sprint 3 s, sprint key released, run 2 s",
    "F03b": "third person, pistol drawn: walk 5 s, run 5 s",
    "F03c": "third person, rifle drawn: walk 5 s, run 5 s",
    "F03-1st": "first person, holstered: walk 5 s, run 5 s",
    "F13": "third person, holstered: direction changes without a pause",
    "F13d": "third person, holstered: four diagonal legs, each after a view turn",
    "F13dp": "third person, pistol drawn: the four diagonal legs, then the four diagonals while aiming",
    "F14": "third person: view turned 180 degrees while standing, then W",
    "F15a": "third person, pistol: moving while aiming, aiming while running",
    "F15b": "third person, rifle: moving while aiming, aiming while running",
    "F05": "third person: sneak, holstered and with the pistol drawn",
    "F16": "people in Goodsprings, no input",
}
DIRS = {"W": 0.0, "D": 90.0, "S": 180.0, "A": 270.0}


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def circ_mean(degs):
    if not degs:
        return float("nan")
    s = sum(math.sin(math.radians(d)) for d in degs)
    c = sum(math.cos(math.radians(d)) for d in degs)
    return math.degrees(math.atan2(s, c)) % 360.0


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            try:
                rows.append({
                    "t": float(r["t"]), "x": float(r["pos_x"]), "y": float(r["pos_y"]), "z": float(r["pos_z"]),
                    "head": math.degrees(float(r["heading"])) % 360.0, "frame": int(float(r["frame"])),
                    "third": r["third"], "wpn": r["weapon_out"], "aim": r["aim_on"], "vanity": r["vanity"],
                    "owned": r["owned"], "not_owned": r["not_owned"], "dt_raw": float(r["dt_raw"]),
                    "yaw": math.degrees(math.atan2(float(r["r1"]), float(r["r0"]))) % 360.0,
                })
            except (ValueError, KeyError, TypeError):
                continue
    # speed and direction of travel from the step since the row before
    for i, r in enumerate(rows):
        r["v"], r["dir"] = 0.0, None
        if i:
            p = rows[i - 1]
            dt = r["t"] - p["t"]
            if 0 < dt <= 0.25:
                dx, dy = r["x"] - p["x"], r["y"] - p["y"]
                r["v"] = math.hypot(dx, dy) / dt
                if r["v"] > 1.0:
                    r["dir"] = math.degrees(math.atan2(dx, dy)) % 360.0
    return rows


def parse_actions(path):
    """Steps of the take: ('legs', name, t0, t1, [(keys, seconds), ...]), ('turn', name, t0, t1),
    ('aim', 'down'|'up', t), ('event', text, t)."""
    steps, open_legs, open_turn = [], {}, {}
    body = False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("seconds from the start"):
            body = True
            continue
        m = re.match(r"\s*([\d.]+)  (.*)$", line)
        if not body or not m:
            continue
        t, text = float(m.group(1)), m.group(2)
        if text.endswith(": keys released"):
            name = text[: -len(": keys released")]
            if name in open_legs:
                t0, legs = open_legs.pop(name)
                steps.append(("legs", name, t0, t, legs))
            continue
        if text.endswith(": done"):
            name = text[: -len(": done")]
            if name in open_turn:
                steps.append(("turn", name, open_turn.pop(name), t))
            continue
        m2 = re.match(r"(.*): mouse ([+-]\d+) counts over ([\d.]+) s$", text)
        if m2:
            open_turn[m2.group(1)] = t
            continue
        if text in ("aim down", "aim up"):
            steps.append(("aim", text[4:], t))
            continue
        m2 = re.match(r"(.*): ((?:\S+ [\d.]+ s)(?:, then \S+ [\d.]+ s)*)$", text)
        if m2:
            legs = [(k, float(s)) for k, s in re.findall(r"(\S+) ([\d.]+) s", m2.group(2))]
            open_legs[m2.group(1)] = (t, legs)
            continue
        m2 = re.match(r"(run, aim while running): W ([\d.]+) s, aim from ([\d.]+) s to ([\d.]+) s$", text)
        if m2:
            a, b, c = float(m2.group(2)), float(m2.group(3)), float(m2.group(4))
            open_legs[m2.group(1)] = (t, [("W", b), ("W+aim", c - b), ("W", a - c)])
            continue
        steps.append(("event", text, t))
    return steps


def first_move(rows):
    for i in range(len(rows) - 3):
        if all(rows[i + k]["v"] >= 20.0 for k in range(3)):
            return rows[i - 1]["t"] if i else rows[i]["t"]
    return None


def window(rows, t0, t1):
    return [r for r in rows if t0 <= r["t"] <= t1]


def leg_stats(rows, t0, t1):
    d = t1 - t0
    mid = [r for r in window(rows, t0 + 0.25 * d, t1 - 0.25 * d) if r["v"] > 1.0]   # the middle half, as `move_measure.py runs`
    if not mid:
        return None
    return {"v": statistics.median(r["v"] for r in mid), "dir": circ_mean([r["dir"] for r in mid if r["dir"] is not None]),
            "head": circ_mean([r["head"] for r in mid]), "view": "3rd" if mid[len(mid) // 2]["third"] == "1" else "1st",
            "wpn": mid[len(mid) // 2]["wpn"], "aim": mid[len(mid) // 2]["aim"]}


def crossing(rs, level, rising):
    for a, b in zip(rs, rs[1:]):
        if (rising and a["v"] < level <= b["v"]) or (not rising and a["v"] > level >= b["v"]):
            if b["v"] == a["v"]:
                return b["t"]
            return a["t"] + (b["t"] - a["t"]) * (level - a["v"]) / (b["v"] - a["v"])
    return None


def single_stats(rows, t0, t1, steady):
    """Rise, fall and stop distance of one move between the anchored key times t0 and t1."""
    rs = window(rows, t0 - 0.5, t1 + 1.5)
    r10 = crossing(rs, 0.1 * steady, True)
    r90 = crossing(rs, 0.9 * steady, True)
    f90 = f10 = stop = None
    # the fall: the last time the speed leaves 90 % (the speed swings within a step, so search from the end)
    for j in range(len(rs) - 1, 0, -1):
        a, b = rs[j - 1], rs[j]
        if a["t"] < t1 - 0.5:
            break
        if a["v"] >= 0.9 * steady > b["v"]:
            f90 = a["t"] + (b["t"] - a["t"]) * (a["v"] - 0.9 * steady) / (a["v"] - b["v"])
            after = rs[j - 1:]
            f10 = crossing(after, 0.1 * steady, False)
            stop = math.hypot(after[-1]["x"] - a["x"], after[-1]["y"] - a["y"])
            break
    moving = [r for r in window(rows, t0, t1) if r["dir"] is not None]
    offs = [abs(wrap(r["dir"] - r["head"])) for r in moving]
    seg = window(rows, t0, t1)
    turn = sum(wrap(b["head"] - a["head"]) for a, b in zip(seg, seg[1:]))
    return {"rise": (r90 - r10) if r10 is not None and r90 is not None else None,
            "fall": (f10 - f90) if f10 is not None and f90 is not None else None, "stop": stop,
            "off_med": statistics.median(offs) if offs else float("nan"), "off_max": max(offs) if offs else float("nan"),
            "turn": turn}


def change_stats(rows, tc, prev, nxt, leg_len):
    """After the key change at tc: when the direction of travel is the next leg's (within 15 degrees, for
    3 frames), when 90 % of the change in speed is done, and the lowest speed on the way."""
    rs = window(rows, tc - 0.06, tc + min(leg_len, 2.0))
    t_dir = t_speed = None
    for i in range(len(rs) - 2):
        if all(rs[i + k]["dir"] is not None and abs(wrap(rs[i + k]["dir"] - nxt["dir"])) <= 15.0 for k in range(3)):
            t_dir = rs[i]["t"] - tc
            break
    dv = nxt["v"] - prev["v"]
    if abs(dv) > 0.15 * max(nxt["v"], prev["v"]):
        level = prev["v"] + 0.9 * dv
        for i in range(len(rs) - 2):
            ok = all((rs[i + k]["v"] >= level) if dv > 0 else (rs[i + k]["v"] <= level) for k in range(3))
            if ok and (t_dir is None or rs[i]["t"] - tc >= t_dir - 1e-6):
                t_speed = rs[i]["t"] - tc
                break
    else:
        for i in range(len(rs) - 2):
            if all(rs[i + k]["v"] >= 0.9 * nxt["v"] for k in range(3)) and (t_dir is None or rs[i]["t"] - tc >= t_dir - 1e-6):
                t_speed = rs[i]["t"] - tc
                break
    low = min((r["v"] for r in window(rows, tc - 0.02, tc + 1.0)), default=float("nan"))
    stopped = sum(1 for r in window(rows, tc - 0.02, tc + 1.0) if r["v"] < 20.0)
    return t_dir, t_speed, low, stopped


def turn_stats(rows, t0, t1):
    rs = window(rows, t0 - 0.3, t1 + 0.6)
    if len(rs) < 3:
        return None
    cam = sum(wrap(b["yaw"] - a["yaw"]) for a, b in zip(rs, rs[1:]))
    body = sum(wrap(b["head"] - a["head"]) for a, b in zip(rs, rs[1:]))
    diffs = [abs(wrap(r["yaw"] - r["head"])) for r in rs]
    return cam, body, max(diffs), diffs[-1]


def f(v, p="%.3f"):
    return "-" if v is None or (isinstance(v, float) and math.isnan(v)) else p % v


def report(config, take):
    base = MOVE_OUT / config
    csv_path = base / f"{take}-frames.csv"
    if not csv_path.exists():
        return False
    rows = load(csv_path)
    steps = parse_actions(base / f"{take}-actions.txt")
    head = (base / f"{take}-actions.txt").read_text(encoding="utf-8").splitlines()[0]
    dts = [r["dt_raw"] for r in rows if 0 < r["dt_raw"] < 0.25]
    ms = statistics.median(dts) * 1000 if dts else float("nan")
    print(f"### {take}: {TITLES.get(take, '')}\n")
    vanity = sum(1 for r in rows if r["vanity"] not in ("0", ""))
    not_owned = sum(1 for r in rows if r["owned"] == "0")
    kinds = sorted({r["not_owned"] for r in rows if r["owned"] == "0"})
    print(f"{head.split(', ', 2)[-1]}; frames {rows[0]['frame']} to {rows[-1]['frame']}; median frame time {ms:.2f} ms "
          f"({1000 / ms:.1f} fps). Frames with `vanity` 1: {vanity}. Frames with `owned` 0: {not_owned}"
          + (f" (`not_owned` {', '.join(kinds)})" if kinds else "") + ".")
    log = base / f"{take}-NVCombat.log"
    lines = []
    if log.exists():
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\[\s*([\d.]+)\] (.*)$", line)
            if m and rows[0]["t"] <= float(m.group(1)) <= rows[-1]["t"] + 0.5 and \
                    re.search(r"handed back|camera owned|aim signal|fault", m.group(2)):
                lines.append(m.group(2))
    print("Plugin log during the take: " + ("; ".join(lines) if lines else "no line") + ".")
    gaps = [(b["t"], b["t"] - a["t"]) for a, b in zip(rows, rows[1:]) if b["t"] - a["t"] > 0.05]
    print("Gaps in the frame log (the game stood still; a move across one is not measured): "
          + (", ".join(f"{g:.2f} s at t {t:.2f}" for t, g in gaps) if gaps else "none") + ".")
    print()

    movers = [s for s in steps if s[0] == "legs"]
    t_first = first_move(rows)
    if not movers or t_first is None:
        print("No movement by the player in this take.\n")
        return True
    off = t_first - movers[0][2]
    singles, multi, turns = [], [], []
    for s in steps:
        if s[0] == "turn":
            ts = turn_stats(rows, s[2] + off, s[3] + off)
            if ts:
                turns.append((s[1], ts))
        if s[0] != "legs":
            continue
        name, t0, legs = s[1], s[2], s[4]
        a = t0 + off
        if len(legs) == 1:
            b = a + legs[0][1]
            st = leg_stats(rows, a, b)
            if st:
                singles.append((name, legs[0][0], st, single_stats(rows, a, b, st["v"])))
        else:
            stats, bounds, t = [], [], a
            for keys, secs in legs:
                stats.append(leg_stats(rows, t, t + secs))
                bounds.append((t, t + secs))
                t += secs
            multi.append((name, legs, stats, bounds))

    if singles:
        print("| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | "
              "rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for name, keys, st, ss in singles:
            print(f"| {name} | {keys} | {st['view']} | {st['wpn']} | {st['aim']} | {st['v']:.1f} | {st['v'] * UNIT_M:.2f} | "
                  f"{f(st['dir'], '%.1f')} | {f(st['head'], '%.1f')} | "
                  f"{f(ss['rise'])} | {f(ss['fall'])} | {f(ss['stop'], '%.1f')} | {f(ss['off_med'], '%.1f')}, "
                  f"{f(ss['off_max'], '%.1f')} | {ss['turn']:.1f} |")
        print()
    for name, legs, stats, bounds in multi:
        print(f"{name}:\n")
        print("| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |")
        print("|---|---|---|---|---|---|---|---|---|")
        for (keys, secs), st in zip(legs, stats):
            if st is None:
                print(f"| {keys} {secs:g} s | - | - | - | no movement | - | - | - | - |")
                continue
            print(f"| {keys} {secs:g} s | {st['view']} | {st['wpn']} | {st['aim']} | {st['v']:.1f} | {st['v'] * UNIT_M:.2f} | "
                  f"{st['dir']:.1f} | {st['head']:.1f} | {wrap(st['dir'] - st['head']):.1f} |")
        print()
        first = single_stats(rows, bounds[0][0], bounds[-1][1], stats[0]["v"]) if stats[0] else None
        last = single_stats(rows, bounds[0][0], bounds[-1][1], stats[-1]["v"]) if stats[-1] else None
        print("| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |")
        print("|---|---|---|---|---|")
        if first:
            print(f"| start into {legs[0][0]} | - | rise {f(first['rise'])} | - | - |")
        for i in range(len(legs) - 1):
            if stats[i] is None or stats[i + 1] is None:
                continue
            td, tsp, low, stopped = change_stats(rows, bounds[i][1], stats[i], stats[i + 1], legs[i + 1][1])
            if abs(wrap(stats[i]["dir"] - stats[i + 1]["dir"])) < 15.0:
                td = None   # same direction: only the speed changes
            print(f"| {legs[i][0]} to {legs[i + 1][0]} | {f(td)} | {f(tsp)} | {f(low, '%.1f')} | {stopped} |")
        if last:
            print(f"| stop from {legs[-1][0]} | - | fall {f(last['fall'])}, {f(last['stop'], '%.1f')} units travelled | - | - |")
        print()
    if turns:
        print("| view turn | camera turned, deg | body heading turned, deg | largest camera - heading, deg | at the end, deg |")
        print("|---|---|---|---|---|")
        for name, (cam, body, mx, end) in turns:
            print(f"| {name} | {cam:.1f} | {body:.1f} | {mx:.1f} | {end:.1f} |")
        print()
    return True


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    config = sys.argv[1]
    takes = sys.argv[2:] or ORDER
    for t in takes:
        report(config, t)


if __name__ == "__main__":
    main()
