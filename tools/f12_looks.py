"""F12's play (docs/feature-plan.md, F12, "The measurement, moved into Arca's play", item 4): what [Sight]
bPlayerLooks 1 did for the player's own look at far NPCs, and what the play says of a rival's return.

    python tools/f12_looks.py <NVCombat.log> <NVCombat_sight.csv> [--squad <NVCombat_squad.csv>] [--since T] [--far 3000]

Pass lines (the last line says PASS or not passed):
- every sight settings line of the log ends its sight part with "the player's own look too" (bPlayerLooks 1);
- no "SIGHT FAULT" line;
- NVCombat_sight.csv has rows with `who` 1 (the player looks) and `why` 0 (the distance was scaled).

Reported without a pass line: for each target with such a row at `dist` --far or more, his highest `v` among those rows
and the distance there; the targets whose highest `v` is above -30 (fPlayerDetectActorValue, the game's limit for the
player's own detection); the return's log lines and the count of "rival FAILED".

With --squad each far target is marked from the squad log: "gun" or "melee" when he was in a fight, and "at the player"
when the last seen point of his own target lay within 600 units of the player in at least half of his rows that have
one (the rule of reference/wildcard/f13/decided/melee_run.py; the squad log has no target column). Without a mark he has
no row there. Neither log says who fired a shot. The three files must be of one game start; both CSVs' `t` and the
log's stamps are the plugin's one clock.
"""
import argparse
import collections
import csv
import math
import re
import sys

STAMP = re.compile(r"\[\s*([\d.]+)\] (.*)")
LOOK = re.compile(r"settings: sight (\d) .*the player's own look (too|not)\), sight log (\d)")
LIMIT = -30
SEEN_NEAR = 600.0
# The lines of a return and what leads to it or ends it (plugin/src/main.cpp, versions 34 to 41).
RETURN = re.compile(r"rival: .+? (returns \(slot|got away again \()|rival: .+?'s (party a tick after the spawn|combat target at "
                    r"his first tick|death as read|killer as the engine recorded it|return failed|party is called off)|"
                    r"rival: .+? \(slot \d+\) is dead")
BEFORE = re.compile(r"rival: [0-9A-F]{8} got away \(|rival: .+? is due \(day|rival: .+? is forgotten \(|"
                    r"rival: .+? was found dead before")


def read_log(path, since):
    r = {"looks": [], "faults": [], "failed": [], "returns": [], "before": [], "n_returns": 0}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = STAMP.match(line)
            if not m:
                continue
            t, text = float(m.group(1)), m.group(2).rstrip()
            s = LOOK.match(text)
            if s:   # written at the start, before any load: not cut by --since
                r["looks"].append((t, s.group(1) == "1", s.group(2) == "too", s.group(3) == "1"))
            elif "SIGHT FAULT" in text:
                r["faults"].append((t, text))
            elif text.startswith("rival FAILED"):
                r["failed"].append((t, text))
            elif t >= since and RETURN.match(text):
                r["returns"].append((t, text))
                r["n_returns"] += bool(re.match(r"rival: .+? returns \(slot", text))
            elif t >= since and BEFORE.match(text):
                r["before"].append((t, text))
    return r


def read_sight(path, since, far):
    who1 = scaled = bad = 0
    why = collections.Counter()
    targets = {}   # ref -> his rows at `far` or more: n, above the limit, highest v (dist, t, light)
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r.get("who") != "1":
                continue
            try:
                t, dist, v, light, w = float(r["t"]), float(r["dist"]), int(r["v"]), int(r["light"]), int(r["why"])
            except (KeyError, TypeError, ValueError):   # a row cut off by the game's exit
                bad += 1
                continue
            if t < since:
                continue
            who1 += 1
            why[w] += 1
            if w != 0:
                continue
            scaled += 1
            if dist < far:
                continue
            a = targets.setdefault(r["target"], {"n": 0, "above": 0, "v": None})
            a["n"] += 1
            a["above"] += v > LIMIT
            if a["v"] is None or v > a["v"] or (v == a["v"] and dist > a["dist"]):
                a.update(v=v, dist=dist, t=t, light=light)
    return {"who1": who1, "scaled": scaled, "why": why, "targets": targets, "bad": bad}


def read_squad(path, refs, since):
    rows = collections.defaultdict(lambda: {"kind": collections.Counter(), "gun": collections.Counter(), "seen": 0, "at": 0})
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r.get("ref") not in refs:
                continue
            try:
                if float(r["t"]) < since:
                    continue
                x, y, px, py = (float(r[k]) for k in ("seen_x", "seen_y", "px", "py"))
                gun, kind = int(r["gun"]), r["fkind"]
            except (KeyError, TypeError, ValueError):
                continue
            m = rows[r["ref"]]
            m["kind"][kind] += 1
            m["gun"][gun] += 1
            if x or y:
                m["seen"] += 1
                m["at"] += math.hypot(x - px, y - py) < SEEN_NEAR
    return {ref: {"kind": m["kind"].most_common(1)[0][0], "gun": m["gun"].most_common(1)[0][0] == 1,
                  "at": m["seen"] > 0 and 2 * m["at"] >= m["seen"]} for ref, m in rows.items()}


def check(log_path, sight_path, squad_path=None, since=0.0, far=3000.0, out=sys.stdout):
    p = lambda *a: print(*a, file=out)
    log = read_log(log_path, since)
    s = read_sight(sight_path, since, far)
    tg = s["targets"]
    fought = read_squad(squad_path, set(tg), since) if squad_path else {}

    ok_look = bool(log["looks"]) and all(on and looks for _, on, looks, _ in log["looks"])
    p("settings: %d sight line(s); [Sight] on and \"the player's own look too\" in %s: %s" % (
        len(log["looks"]), "all" if ok_look else "NOT all", "yes" if ok_look else "NO"))
    p("SIGHT FAULT lines: %d" % len(log["faults"]))
    for t, x in log["faults"][:3]:
        p("   %.1f %s" % (t, x))
    p("rows with who 1: %d; of them with why 0 (scaled): %d; by why: %s%s" % (
        s["who1"], s["scaled"], ", ".join("%d: %d" % kv for kv in sorted(s["why"].items())) or "none",
        "; rows not read: %d" % s["bad"] if s["bad"] else ""))

    above = {r for r, a in tg.items() if a["v"] > LIMIT}
    p("targets with a scaled row at %.0f units or more: %d; highest v above %d: %d" % (far, len(tg), LIMIT, len(above)))
    for r, a in sorted(tg.items(), key=lambda kv: (-kv[1]["v"], -kv[1]["dist"])):
        m = fought.get(r)
        mark = "; %s, %s%s" % (m["kind"], "gun" if m["gun"] else "melee", ", at the player" if m["at"] else "") if m else ""
        p("   %s: v %d at %.0f units (t %.1f, light %d); rows %d, above %d: %d%s" % (
            r, a["v"], a["dist"], a["t"], a["light"], a["n"], LIMIT, a["above"], mark))
    guns = [r for r in tg if r in fought and fought[r]["gun"] and fought[r]["at"]]
    if squad_path:
        p("of them gun men who fought the player: %d; highest v above %d: %d" % (
            len(guns), LIMIT, sum(r in above for r in guns)))

    p("returns: %d" % log["n_returns"])
    for t, x in log["returns"]:
        p("   %.1f %s" % (t, x))
    p("before a return (got away, due, dead, forgotten): %d" % len(log["before"]))
    for t, x in log["before"]:
        p("   %.1f %s" % (t, x))
    p("rival FAILED lines: %d" % len(log["failed"]))
    for t, x in log["failed"][:5]:
        p("   %.1f %s" % (t, x))
    passed = ok_look and not log["faults"] and s["scaled"] > 0
    p("F12's lines: %s" % ("PASS" if passed else "not passed"))
    return {"passed": passed, "ok_look": ok_look, "faults": len(log["faults"]), "who1": s["who1"], "scaled": s["scaled"],
            "bad": s["bad"], "targets": tg, "above": above, "guns": set(guns), "fought": fought,
            "returns": log["n_returns"], "return_lines": len(log["returns"]), "before": len(log["before"]),
            "failed": len(log["failed"])}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("log")
    a.add_argument("sight")
    a.add_argument("--squad", help="the same start's NVCombat_squad.csv")
    a.add_argument("--since", type=float, default=0.0, help="log time to start from (the first load's line)")
    a.add_argument("--far", type=float, default=3000.0, help="units; a target at this distance or more is far")
    args = a.parse_args(argv)
    check(args.log, args.sight, args.squad, args.since, args.far)


if __name__ == "__main__":
    main()
