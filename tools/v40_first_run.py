"""Version 40's first run (docs/feature-plan.md, F11, "Version 40, to build: the weak man's escape", step 9): each
escape read from NVCombat.log and the squad CSV, and the step's pass line.

    python tools/v40_first_run.py <NVCombat.log> <NVCombat_squad.csv> [--since T]

For each "f10 escape: <ref> (...) starts at frame" line at or after log time T: how it started (forced or the group's
weakest), his distance from the player at the start, the turns, his first Flee goal (seconds after the start), the
place lines, his distance after 15 s (the squad CSV's `dist` in the row of his reference nearest to 15 s after the
start, within 2 s; else none), his nearest distance and the end line. The log's time and the CSV's `t` are the
plugin's one clock (Now()).

The pass line (step 9): at least 4 of the 6 escapes have a Flee goal within fEscapeTry (6 s) and stand at least
1500 units farther from the player after 15 s than at the start; no runner comes nearer to the player than his start
distance less 200 units; at least one ends with "he got away". An escape that ended before 15 s is read at its end
line's distance, and the output says so.
"""
import argparse
import csv
import re
import sys

STAMP = r"\[\s*([\d.]+)\] "
START = re.compile(STAMP + r"f10 escape: ([0-9A-F]{8}) \((.+?); (forced by iDebugMake 3|the weakest man of his group); "
                   r"(.+?)\) starts at frame (\d+), (-?\d+) units from the player")
FLEE = re.compile(STAMP + r"f10 escape: ([0-9A-F]{8})'s first Flee goal at frame \d+, ([\d.]+) s after the start, "
                  r"(-?\d+) units from the player")
TURN = re.compile(STAMP + r"f10 escape: ([0-9A-F]{8})'s away point turns to turn (\d)")
PLACE = re.compile(STAMP + r"f10 escape place: ([0-9A-F]{8}) at frame \d+(?: \(he got away and stays in the world\))?: "
                   r"(.+); he is (-?\d+) units from the player")
END = re.compile(STAMP + r"f10 escape: ([0-9A-F]{8})'s escape ends at frame \d+ after ([\d.]+) s: (.+?); from the player "
                 r"(-?\d+) units at the start, (-?\d+) at the nearest, (-?\d+) at the end")
DECISION = re.compile(STAMP + r"f10 escape decision: group (\w+) \(peak (\d+), (\d+) men now\) at frame \d+: its weakest "
                      r"man ([0-9A-F]{8}) \((.+?), value (-?[\d.]+)(, a returned rival under iRankMax)?; (?:the others "
                      r"(-?[\d.]+) to (-?[\d.]+)|no other man ranked)\) -> (yes|no) \((.+?)\); the group's draw")
STAYS = re.compile(STAMP + r"f10 escape place: ([0-9A-F]{8}) at frame \d+ \(he got away and stays in the world\): .+; "
                   r"he is (-?\d+) units from the player")
TRY_S = 6.0
FARTHER = 1500.0
NEARER = 200.0


def read_escapes(log_path, since):
    escapes, open_by_ref = [], {}
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = START.search(line)
            if m and float(m.group(1)) >= since:
                e = {"t": float(m.group(1)), "ref": m.group(2), "kind": m.group(3), "how": m.group(4),
                     "slot": m.group(5), "start": float(m.group(7)), "turns": [], "flee": None, "places": [],
                     "end": None}
                escapes.append(e)
                open_by_ref[e["ref"]] = e
                continue
            for rx, key in ((FLEE, "flee"), (TURN, "turn"), (PLACE, "place"), (END, "end")):
                m = rx.search(line)
                if not m:
                    continue
                e = open_by_ref.get(m.group(2))
                if e is None or float(m.group(1)) < e["t"]:
                    break
                if key == "flee":
                    e["flee"] = float(m.group(3))
                elif key == "turn":
                    e["turns"].append((float(m.group(1)) - e["t"], int(m.group(3))))
                elif key == "place":
                    e["places"].append((float(m.group(1)) - e["t"], m.group(3), float(m.group(4))))
                else:
                    e["end"] = {"ran": float(m.group(3)), "how": m.group(4), "start": float(m.group(5)),
                                "nearest": float(m.group(6)), "last": float(m.group(7))}
                    del open_by_ref[e["ref"]]
                break
    return escapes


def read_rows(csv_path, refs):
    rows = {r: [] for r in refs}
    with open(csv_path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r.get("ref") in rows:
                try:
                    rows[r["ref"]].append((float(r["t"]), float(r["dist"])))
                except (KeyError, ValueError):
                    pass
    return rows


def at15(e, rows):
    """His distance 15 s after the start and where it was read."""
    want = e["t"] + 15.0
    end = e["end"]
    if end and end["ran"] < 15.0:
        return end["last"], "the end line (ended after %.1f s)" % end["ran"]
    best = min(rows.get(e["ref"], []), key=lambda r: abs(r[0] - want), default=None)
    if best and abs(best[0] - want) <= 2.0 and best[1] >= 0:
        return best[1], "the CSV at t %.1f" % best[0]
    return None, "no CSV row within 2 s"


def report(escapes, rows, out=sys.stdout):
    p = lambda *a: print(*a, file=out)
    good = 0
    near_fail = []
    got_away = 0
    for n, e in enumerate(escapes, 1):
        d15, where = at15(e, rows)
        end = e["end"]
        p("%d. %s (%s; %s; %s) at %.1f, %.0f units from the player" % (n, e["ref"], e["kind"], e["how"], e["slot"],
                                                                        e["t"], e["start"]))
        for s, k in e["turns"]:
            p("   turn %d at %.1f s" % (k, s))
        p("   first Flee goal: %s" % ("%.1f s after the start" % e["flee"] if e["flee"] is not None else "none"))
        for s, what, d in e["places"]:
            p("   place at %.1f s: %s; he is %.0f units from the player" % (s, what, d))
        p("   after 15 s: %s (%s)" % ("%.0f units" % d15 if d15 is not None else "-", where))
        if end:
            p("   end after %.1f s: %s; start %.0f, nearest %.0f, end %.0f" % (end["ran"], end["how"], end["start"],
                                                                            end["nearest"], end["last"]))
        else:
            p("   no end line")
        flee_ok = e["flee"] is not None and e["flee"] <= TRY_S
        far_ok = d15 is not None and d15 >= e["start"] + FARTHER
        if flee_ok and far_ok:
            good += 1
        nearest = end["nearest"] if end else min([d for _, _, d in e["places"] if d >= 0] + [e["start"]])
        if nearest >= 0 and nearest < e["start"] - NEARER:
            near_fail.append(e["ref"])
        if end and end["how"].startswith("he got away"):
            got_away += 1
        p("   Flee goal within %.0f s: %s; %.0f units farther after 15 s: %s; nearest %.0f (start less %.0f: %.0f)" % (
            TRY_S, "yes" if flee_ok else "no", FARTHER, "yes" if far_ok else "no", nearest, NEARER,
            e["start"] - NEARER))
    passed = len(escapes) >= 6 and good >= 4 and not near_fail and got_away >= 1
    p("the first run's line (step 9): escapes %d; with a Flee goal in time and 1500 units farther after 15 s: %d (4 needed); nearer than the start "
      "less 200: %s; got away: %d (1 needed) -> %s" % (len(escapes), good, ", ".join(near_fail) or "none", got_away,
                                                     "PASS" if passed else "not passed"))
    return {"escapes": len(escapes), "good": good, "near_fail": near_fail, "got_away": got_away, "passed": passed}


def take(log_path, since, escapes, out=sys.stdout):
    """Version 40's take (ordinary play): the decision lines' checks, the escapes by end, overlaps, men who stay."""
    p = lambda *a: print(*a, file=out)
    by, bad, n = {}, [], 0
    stays = {}
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = DECISION.search(line)
            if m and float(m.group(1)) >= since:
                n += 1
                answer, reason = m.group(11), m.group(12)
                by[(answer, reason)] = by.get((answer, reason), 0) + 1
                if answer == "yes":
                    peak, now, returned = int(m.group(3)), int(m.group(4)), m.group(8) is not None
                    low = float(m.group(9)) if m.group(9) is not None else None
                    why = []
                    if not returned and low is not None and float(m.group(7)) > low:
                        why.append("his value is not the lowest")
                    if peak < (2 if returned else 3):
                        why.append("peak %d" % peak)
                    if now < 2 and not returned:
                        why.append("%d man left" % now)
                    if why:
                        bad.append("%s: %s" % ("; ".join(why), line.strip()[:240]))
                continue
            m = STAYS.search(line)
            if m and float(m.group(1)) >= since:
                stays[m.group(2)] = float(m.group(3))
    p("decisions %d (%s)" % (n, "the take counts" if n >= 3 else "fewer than 3: the take does not count yet"))
    for (answer, reason), k in sorted(by.items(), key=lambda kv: -kv[1]):
        p("   %s (%s): %d" % (answer, reason, k))
    p("yes lines against the rules: %d" % len(bad))
    for b in bad[:5]:
        p("   " + b)
    ends = {}
    for e in escapes:
        how = e["end"]["how"] if e["end"] else "no end line"
        key = how[:80] if how.startswith("he got away") else how.split(";")[0]
        ends[key] = ends.get(key, 0) + 1
    p("escapes %d, by end:" % len(escapes))
    for k, v in sorted(ends.items(), key=lambda kv: -kv[1]):
        p("   %s: %d" % (k, v))
    overlaps = sum(1 for a, b in zip(escapes, escapes[1:])
                   if a["end"] is None or b["t"] < a["t"] + a["end"]["ran"] - 0.01)
    p("overlaps %d; escapes without an end line %d" % (overlaps, sum(1 for e in escapes if e["end"] is None)))
    p("men who got away and stayed in the world: %s" % (", ".join("%s (last %.0f units)" % kv for kv in stays.items())
                                                        or "none"))


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("log")
    a.add_argument("csv")
    a.add_argument("--since", type=float, default=0.0, help="log time to start from (a load's line)")
    a.add_argument("--take", action="store_true", help="version 40's take: the decisions' checks and the ends, "
                                                       "after each escape's lines")
    args = a.parse_args(argv)
    escapes = read_escapes(args.log, args.since)
    report(escapes, read_rows(args.csv, {e["ref"] for e in escapes}))
    if args.take:
        take(args.log, args.since, escapes)


if __name__ == "__main__":
    main()
