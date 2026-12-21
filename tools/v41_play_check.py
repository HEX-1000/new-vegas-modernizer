"""Version 41's play check (docs/feature-plan.md, F11, "Version 41's play check"): the new pass lines for the man who
got away and stays in the world, read from NVCombat.log and the squad CSV.

    python tools/v41_play_check.py <NVCombat.log> <NVCombat_squad.csv> [--since T] [--away-far 6000]

A staying original is a man named by an "f10 escape keeps away:" or "f10 escape judged as his gang:" line (both are
written only while his record is away). He counts as away from that line until his record ends ("found dead before
his return", "returns (", "is forgotten") or the game is loaded ("state reset (game loaded)"); after a load he counts
again from his next such line.

His fights. The plugin writes no line at every new combat state. A state starts with the keeps-away line (his first
verdict in a state that keeps him away), with a verdict line "none -> ...", or with a "judged as his gang" line after his
cornered line (the plugin writes no such line for a cornered man in the same fight); another "judged as his gang" line
can come in the middle of a fight and is no boundary. The CSV's rows are no guide: a group's rows can pause for tens of
seconds within one fight.

The lines (item 3 of "Version 41's play check"):
- verdicts: every verdict line of a staying original while he is away says "give way (a rival's escape)", except a
  line with "0 of 0 targets known", a line after a "judged as his gang" line that names an actor as his target (until
  his next keeps-away line), and "fight (a rival's escape: cornered)" after his cornered line of that fight;
- (a) and (b) of item 4 of "After the second stopped run, decided", from each keeps-away line on, read in his rows
  with f10 3 until the state ends: (a) 15 s after the first such row he is not nearer to the player than at that row
  less 200 units, and in the rows with targets 0 not more than 200 nearer; when the plain distance fails, his own
  move is read (the distance from the player's place at the later row to his place at the first row, less his
  distance at the later row): the line fails only when his own move brought him more than 200 units nearer, so that
  the player's walk toward him does not count against him; (b) no row has the goal 12, 13 or 14 later than 2 s after
  the first row when he stood at least fAwayFar out at that row, else later than 5 s;
- (c1) to (c3) of item 5 of "After the stopped sitting, decided".
The log's time and the CSV's `t` are the plugin's one clock.
"""
import argparse
import csv
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f10_flee_count import GOALS  # noqa: E402

STAMP = r"\[\s*([\d.]+)\] "
KEPT = re.compile(STAMP + r"f10 escape keeps away: ([0-9A-F]{8}) \((.+?)\) at frame (\d+): he is (.+?)'s original, whose "
                  r"record is away; (-?\d+) units from the player; his target (\w+);")
JUDGED = re.compile(STAMP + r"f10 escape judged as his gang: ([0-9A-F]{8}) \((.+?)\) at frame (\d+): he is (.+?)'s "
                    r"original, whose record is away; his target (\w+);")
CORNERED = re.compile(STAMP + r"f10 escape cornered: ([0-9A-F]{8}) at frame (\d+): where he would stand the player is "
                      r"(-?\d+) units from him \(fCornerNear (-?\d+)\)")
PLACE = re.compile(STAMP + r"f10 escape place: ([0-9A-F]{8}) at frame (\d+)(?: \(he got away and stays in the world\))?: "
                   r"(?!the away point at turn \d gave no Flee goal)(.+); he is (-?\d+) units from the player")
VERDICT = re.compile(STAMP + r"f10: ([0-9A-F]{8}) \(.*\) at frame (\d+): (.+?) -> (.+?) \((.*?)\): R .*?; (\d+) of (\d+) "
                     r"targets known")
GOT_AWAY = re.compile(STAMP + r"rival: (.+?)'s original ([0-9A-F]{8}) has the enable parent [0-9A-F]{8}; it is not put "
                      r"away and stays in the world")
DEAD = re.compile(STAMP + r"rival: (.+?)'s original ([0-9A-F]{8}), which stayed in the world, was found dead before his "
                  r"return")
RETURNS = re.compile(STAMP + r"rival: (.+?) returns \(slot")
FORGOTTEN = re.compile(STAMP + r"rival: (.+?) is forgotten \(")
LOADED = re.compile(STAMP + r"state reset \(game loaded\)")
MESSAGE = re.compile(STAMP + r"rival message: \"(.*)\"")
ANY_VERDICT = re.compile(STAMP + r"f10: [0-9A-F]{8} \(")
ANY_ESCAPE = re.compile(STAMP + r"f10 escape")

KEEP = "give way (a rival's escape)"
CORNER = "fight (a rival's escape: cornered)"
NEARER = 200.0
SEEK_GOALS = {12, 13, 14}    # FindTarget, FlushTarget, KillTarget
FLEE = GOALS.index("Flee")
HIDE = GOALS.index("HideFromTarget")
F10_LINES, ESC_LINES = 600, 400


def place_kind(what):
    """A place line's place in a few words: "his home", "where he stands (far)", "the away point at turn 1"..."""
    m = re.match(r"where he stands(?: \(([^)]*)\))?", what)
    if m:
        why = m.group(1) or ""
        return "where he stands (%s)" % ("far" if re.match(r"-?\d", why) else why) if why else "where he stands"
    m = re.match(r"(the away point at turn \d|refused, cornered|refused|his home|the door)", what)
    return m.group(1) if m else what.split(",")[0][:40]


def read_log(path, since):
    ev = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.match(STAMP, line)
            if not m or float(m.group(1)) < since:
                continue
            ev.append(line.rstrip("\n"))
    return ev


def read_rows(path, refs, since):
    rows = {r: [] for r in refs}
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r.get("ref") not in rows:
                continue
            try:
                t = float(r["t"])
                if t < since:
                    continue
                rows[r["ref"]].append({
                    "t": t, "dist": float(r["dist"]), "f10": int(r["f10"]), "goal": int(r["goal"]),
                    "targets": int(r["targets"]), "h": (float(r["x"]), float(r["y"]), float(r["z"])),
                    "p": (float(r["px"]), float(r["py"]), float(r["pz"])), "fplace": int(r["fplace"])})
            except (KeyError, ValueError):
                pass
    return rows


def fight_rates(path, since):
    """Rows with the verdict fight, and of these with the goal HideFromTarget, over all actors."""
    fight = hide = 0
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            try:
                if float(r["t"]) < since or int(r["f10"]) != 0:
                    continue
                fight += 1
                hide += int(r["goal"]) == HIDE
            except (KeyError, ValueError):
                pass
    return fight, hide


def check(log_path, csv_path, since=0.0, away_far=6000.0, out=sys.stdout):
    p = lambda *a: print(*a, file=out)
    ev = read_log(log_path, since)

    # pass 1: who is a staying original, and the line counts
    names, kinds = {}, {}
    n_verdict = n_esc = 0
    last_verdict_t = last_esc_t = None
    for line in ev:
        t = float(re.match(STAMP, line).group(1))
        if ANY_VERDICT.match(line):
            n_verdict += 1
            last_verdict_t = t
        if ANY_ESCAPE.match(line):
            n_esc += 1
            last_esc_t = t
        m = KEPT.match(line) or JUDGED.match(line)
        if m:
            names[m.group(2)] = m.group(5)
            kinds[m.group(2)] = m.group(3)
    by_name = {v: k for k, v in names.items()}
    p("lines: f10 verdict lines %d%s; escape lines %d%s" % (
        n_verdict, " (the limit %d: verdicts are read only to t %.1f)" % (F10_LINES, last_verdict_t)
        if n_verdict >= F10_LINES else "", n_esc, " (the limit %d: escape lines are read only to t %.1f)" % (
            ESC_LINES, last_esc_t) if n_esc >= ESC_LINES else ""))
    if not names:
        p("staying originals: none (no keeps-away or judged-as-his-gang line)")
    rows = read_rows(csv_path, set(names), since)

    # pass 2: the man's state through the log
    away = {}          # ref -> bool
    judged_other = {}  # ref -> True after a judged line naming an actor, until his next keeps-away line
    cornered = {}      # ref -> the open cornered fight, or None
    last_stand = {}    # ref -> (t, dist) of the last "where he stands" place line in this fight
    anchors = []       # (ref, t) of each keeps-away line
    bounds = {r: [] for r in names}   # times where a state starts or his record ends
    corners = []       # dicts per cornered line
    bad_verdict, excepted, checked = [], {"0 of 0": 0, "judged, another target": 0, "cornered": 0}, 0
    c1_fail, places, ends, messages, got_away = [], {r: {} for r in names}, [], [], []
    next_kept = []     # (ref, t, verdict seen) for (c3)

    def new_state(ref, t):
        bounds[ref].append(t)
        last_stand.pop(ref, None)
        c = cornered.get(ref)
        if c is not None:
            c["end"] = t
            cornered[ref] = None

    for line in ev:
        t = float(re.match(STAMP, line).group(1))
        if LOADED.match(line):
            for r in list(away):
                if away[r]:
                    new_state(r, t)
                away[r] = False
            continue
        m = GOT_AWAY.match(line)
        if m:
            got_away.append((t, m.group(2), m.group(3)))
            continue
        m = DEAD.match(line) or RETURNS.match(line) or FORGOTTEN.match(line)
        if m:
            ref = by_name.get(m.group(2))
            if ref and away.get(ref):
                new_state(ref, t)
                away[ref] = False
            if ref:
                ends.append((t, ref, m.group(2), line.split("rival: ", 1)[1][:160]))
            continue
        m = MESSAGE.match(line)
        if m:
            messages.append((t, m.group(2)))
            continue
        m = KEPT.match(line)
        if m:
            ref = m.group(2)
            new_state(ref, t)
            away[ref] = True
            judged_other[ref] = False
            anchors.append((ref, t))
            next_kept.append({"ref": ref, "t": t, "verdict": None})
            continue
        m = JUDGED.match(line)
        if m:
            ref = m.group(2)
            if cornered.get(ref) is not None:
                new_state(ref, t)
            away[ref] = True
            judged_other[ref] = m.group(6) != "none"
            continue
        m = CORNERED.match(line)
        if m:
            ref = m.group(2)
            c = {"ref": ref, "t": t, "dist": float(m.group(4)), "near": float(m.group(5)), "stands_after": [],
                 "verdicts": [], "end": None}
            corners.append(c)
            cornered[ref] = c
            continue
        m = PLACE.match(line)
        if m and m.group(2) in names:
            ref, what, d = m.group(2), m.group(4), float(m.group(5))
            key = place_kind(what)
            if what.startswith("where he stands"):
                c = cornered.get(ref)
                if c is not None:
                    c["stands_after"].append((t, d))
                prev = last_stand.get(ref)
                if prev and t - prev[0] < 3.0:
                    c1_fail.append((ref, prev[0], t, d))
                last_stand[ref] = (t, d)
            places[ref][key] = places[ref].get(key, 0) + 1
            continue
        m = VERDICT.match(line)
        if m and m.group(2) in names:
            ref, before, after, why = m.group(2), m.group(4), m.group(5), m.group(6)
            known, total = int(m.group(7)), int(m.group(8))
            if before == "none":
                new_state(ref, t)
            for k in next_kept:
                if k["ref"] == ref and k["verdict"] is None and t >= k["t"]:
                    k["verdict"] = "%s (%s)" % (after, why)
            if not away.get(ref):
                continue
            text = "%s (%s)" % (after, why)
            c = cornered.get(ref)
            if c is not None:
                c["verdicts"].append((t, text))
            checked += 1
            if text == KEEP:
                continue
            if known == 0 and total == 0:
                excepted["0 of 0"] += 1
            elif judged_other.get(ref):
                excepted["judged, another target"] += 1
            elif c is not None and text == CORNER:
                excepted["cornered"] += 1
            else:
                bad_verdict.append("t %.1f %s: %s" % (t, ref, line.split("] ", 1)[1][:220]))

    p("staying originals: %s" % (", ".join("%s (%s, %s)" % (r, kinds[r], names[r]) for r in sorted(names)) or "none"))
    p("got away and stayed in the world: %s" % (", ".join("%s's original %s at %.1f" % (n, r, t) for t, n, r in got_away) or "none"))
    p("their records' ends: %s" % ("; ".join("%.1f %s" % (t, s) for t, _, _, s in ends) or "none"))
    p("rival messages: %s" % ("; ".join("%.1f \"%s\"" % m for m in messages) or "none"))

    # the verdicts
    p("verdicts: %d lines of staying originals while away; excepted: 0 of 0 targets %d, after a judged line naming "
      "another target %d, cornered %d; against the rule: %d" % (checked, excepted["0 of 0"],
                                                                excepted["judged, another target"],
                                                                excepted["cornered"], len(bad_verdict)))
    for b in bad_verdict[:5]:
        p("   " + b)

    # (a) and (b)
    a_fail, b_fail, a_read = [], [], 0
    for ref, t0 in anchors:
        stop = min([b for b in bounds[ref] if b > t0] + [1e12])
        held = [r for r in rows.get(ref, []) if t0 - 0.6 <= r["t"] < stop and r["f10"] == 3 and r["dist"] >= 0]
        if not held:
            p("   fight from %.1f, %s: no row with f10 3" % (t0, ref))
            continue
        first = held[0]
        d0, far = first["dist"], first["dist"] >= away_far
        limit = 2.0 if far else 5.0

        def nearer(r):
            if r["dist"] >= d0 - NEARER:
                return None
            own = math.dist(r["p"], first["h"]) - r["dist"]
            return own if own > NEARER else None

        later = [r for r in held if abs(r["t"] - (first["t"] + 15.0)) <= 2.0]
        if later:
            r15 = min(later, key=lambda r: abs(r["t"] - (first["t"] + 15.0)))
            a_read += 1
            own = nearer(r15)
            text15 = "%.0f at %.1f" % (r15["dist"], r15["t"])
            if own is not None:
                a_fail.append("fight from %.1f, %s: %.0f at the first row, %s; his own move %.0f nearer" % (
                    t0, ref, d0, text15, own))
        else:
            text15 = "not read (no row with f10 3 within 2 s of 15 s; %s)" % (
                "his last such row of this fight at %.1f" % held[-1]["t"])
        for r in held:
            if r["targets"] == 0:
                own = nearer(r)
                if own is not None:
                    a_fail.append("fight from %.1f, %s: targets 0 at %.1f, %.0f against %.0f; his own move %.0f nearer"
                                  % (t0, ref, r["t"], r["dist"], d0, own))
                    break
        seek = [r for r in held if r["goal"] in SEEK_GOALS and r["t"] > first["t"] + limit]
        if seek:
            b_fail.append("fight from %.1f, %s: goal %d at %.1f (%.1f s after the first row, %.0f out at it; limit %.0f s)"
                          % (t0, ref, seek[0]["goal"], seek[0]["t"], seek[0]["t"] - first["t"], d0, limit))
        p("   fight from %.1f, %s: first f10 3 row %.1f at %.0f units; after 15 s %s; rows with f10 3: %d; goal 12 to 14 "
          "later than %.0f s: %d" % (t0, ref, first["t"], d0, text15, len(held), limit, len(seek)))
    p("(a) the distance part: %d fights, %d read at 15 s; failed %d" % (len(anchors), a_read, len(a_fail)))
    for x in a_fail[:5]:
        p("   " + x)
    p("(b) the goal part: failed %d" % len(b_fail))
    for x in b_fail[:5]:
        p("   " + x)

    # (c1) to (c3)
    p("(c1) no loop: failed %d" % len(c1_fail))
    for ref, a, b, d in c1_fail[:5]:
        p("   %s: \"where he stands\" at %.1f and %.1f, %.0f units from the player" % (ref, a, b, d))
    c2_fail = []
    for c in corners:
        why = []
        if not c["dist"] < c["near"]:
            why.append("distance %.0f not under fCornerNear %.0f" % (c["dist"], c["near"]))
        if c["stands_after"]:
            why.append("\"where he stands\" after it at %.1f" % c["stands_after"][0][0])
        wrong = [v for v in c["verdicts"] if v[1] != CORNER]
        if wrong:
            why.append("verdict \"%s\" at %.1f" % (wrong[0][1], wrong[0][0]))
        end = c["end"] if c["end"] is not None else 1e12
        after = [r for r in rows.get(c["ref"], []) if c["t"] + 2.0 < r["t"] < end]
        badrow = [r for r in after if r["f10"] != 0 or r["goal"] == FLEE]
        if badrow:
            why.append("row at %.1f with f10 %d, goal %d" % (badrow[0]["t"], badrow[0]["f10"], badrow[0]["goal"]))
        goals = sorted({r["goal"] for r in after})
        p("   cornered %s at %.1f, %.0f units (fCornerNear %.0f); his verdict lines after it: %d; rows after 2 s: %d, "
          "goals %s; %s" % (c["ref"], c["t"], c["dist"], c["near"], len(c["verdicts"]), len(after),
                            ",".join(str(g) for g in goals) or "-", "; ".join(why) or "holds"))
        if why:
            c2_fail.append(c)
    p("(c2) the cornered man: %d cornered lines; failed %d" % (len(corners), len(c2_fail)))
    c3_read = c3_fail = 0
    for c in corners:
        later = [k for k in next_kept if k["ref"] == c["ref"] and k["t"] > c["t"]]
        if not later:
            continue
        k = later[0]
        c3_read += 1
        if k["verdict"] != KEEP:
            c3_fail += 1
            p("   %s: the next fight with the player from %.1f starts with \"%s\"" % (c["ref"], k["t"], k["verdict"]))
    p("(c3) a later fight with the player: %d read; failed %d" % (c3_read, c3_fail))

    # reported without a pass line
    for ref in sorted(names):
        held = [r for r in rows.get(ref, []) if r["f10"] == 3]
        secs = sum(min(b["t"] - a["t"], 1.0) for a, b in zip(held, held[1:]))
        dists = [r["dist"] for r in held if r["dist"] >= 0]
        p("%s (%s): rows with f10 3 %d, about %.0f s; distance nearest %s, last %s; place lines: %s" % (
            ref, names[ref], len(held), secs, "%.0f" % min(dists) if dists else "-",
            "%.0f" % dists[-1] if dists else "-",
            ", ".join("%s %d" % kv for kv in sorted(places[ref].items(), key=lambda kv: -kv[1])) or "none"))
    fight, hide = fight_rates(csv_path, since)
    p("HideFromTarget under the verdict \"fight\": %d of %d fight rows (%.1f %%)" % (
        hide, fight, 100.0 * hide / fight if fight else 0.0))
    passed = not bad_verdict and not a_fail and not b_fail and not c1_fail and not c2_fail and not c3_fail
    p("version 41's new lines: %s" % ("PASS" if passed else "not passed"))
    return {"bad_verdict": bad_verdict, "a_fail": a_fail, "b_fail": b_fail, "c1_fail": c1_fail, "c2_fail": c2_fail,
            "c3_fail": c3_fail, "c3_read": c3_read, "corners": len(corners), "names": names, "checked": checked,
            "excepted": excepted, "passed": passed}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("log")
    a.add_argument("csv")
    a.add_argument("--since", type=float, default=0.0, help="log time to start from (a load's line)")
    a.add_argument("--away-far", type=float, default=6000.0, help="[Rival] fAwayFar (6000 as built)")
    args = a.parse_args(argv)
    check(args.log, args.csv, args.since, args.away_far)


if __name__ == "__main__":
    main()
