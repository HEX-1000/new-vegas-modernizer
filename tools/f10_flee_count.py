"""Count flight in an NVCombat squad CSV (docs/feature-plan.md, F11, "Version 39, to build", step 10; "Version 40, to
build", step 7).

Usage: python tools/f10_flee_count.py <NVCombat_squad.csv> [start time in s] [--actors]

Reads the rows with t at or after the start time and prints:
- rows and actors (distinct `ref`);
- rows by F10 verdict (`f10`: -1 none, 0 fight, 1 give way, 2 reposition, 3 a rival's escape) and by goal
  (`goal`, the planner's goal index; names from docs/feature-plan.md, the planner's order at 0x011F17A0);
- the Flee rows' share of all rows and the Flee rows by verdict;
- actors with a give-way row: their kind (`fkind`), whether they had been hit in that fight at their first
  give-way row (`hurt` -1 means no hit in this fight) and the seconds since the actor's first row;
- the rows with goal HideFromTarget under the verdict "fight", by the `gun` column;
- escapes (version 39): the actors with an `f10` 3 row, their kind, first and last such row; version 40: his `dist`
  at the first and the last such row.
"""
import csv
import statistics
import sys
from collections import Counter, OrderedDict

GOALS = ["StayInCombatArea", "UseCombatItem", "Flee", "AvoidThreats", "ActivateCombatItem", "ReachDestination",
         "Guard", "Cluster", "Advance", "Ambush", "FallBack", "Flank", "FindTarget", "FlushTarget", "KillTarget",
         "HideFromTarget"]
VERDICTS = {-1: "none", 0: "fight", 1: "give way", 2: "reposition", 3: "a rival's escape"}
HIDE = GOALS.index("HideFromTarget")
FLEE = GOALS.index("Flee")


def goal_name(g):
    return GOALS[g] if 0 <= g < len(GOALS) else ("none" if g == -1 else "goal %d" % g)


def to_int(text, default=-1):
    try:
        return int(text)
    except ValueError:
        try:
            return int(float(text))
        except ValueError:
            return default


def to_float(text, default: "float | None" = -1.0):
    try:
        return float(text)
    except ValueError:
        return default


def count(path, start, show_actors=False, out=sys.stdout):
    rows = 0
    first_t = OrderedDict()            # ref -> t of its first row
    verdicts, goals, flee_by = Counter(), Counter(), Counter()
    give_way = OrderedDict()           # ref -> (kind, hurt, seconds since first row)
    give_goal = Counter()
    hide_rows, hide_actors, hide_gun = 0, set(), Counter()
    escapes = OrderedDict()            # ref -> [kind, first t, last t, rows, first dist, last dist]
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        need = ("t", "ref", "f10", "goal", "hurt", "gun", "fkind", "dist")
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit("not a squad CSV with F10's columns: missing " + ", ".join(missing))
        for r in reader:
            t = to_float(r["t"], None)
            if t is None or t < start:
                continue
            rows += 1
            ref = r["ref"]
            first_t.setdefault(ref, t)
            v, g = to_int(r["f10"]), to_int(r["goal"])
            verdicts[v] += 1
            goals[g] += 1
            if g == FLEE:
                flee_by[v] += 1
            if v == 1:
                give_goal[g] += 1
                if ref not in give_way:
                    give_way[ref] = (r["fkind"], to_float(r["hurt"]), t - first_t[ref])
            if v == 0 and g == HIDE:
                hide_rows += 1
                hide_actors.add(ref)
                hide_gun[r["gun"]] += 1
            if v == 3:
                d = to_float(r["dist"])
                e = escapes.setdefault(ref, [r["fkind"], t, t, 0, d, d])
                e[2] = t
                e[3] += 1
                e[5] = d

    p = lambda *a: print(*a, file=out)
    p("%s from t %.1f: %d rows, %d actors" % (path, start, rows, len(first_t)))
    p("rows by verdict: " + ", ".join("%s %d" % (VERDICTS.get(v, str(v)), n) for v, n in sorted(verdicts.items())))
    p("rows by goal: " + ", ".join("%s %d" % (goal_name(g), n) for g, n in goals.most_common()))
    p("Flee rows (%.1f %% of the rows) by verdict: " % (100.0 * goals[FLEE] / rows if rows else 0.0) +
      ", ".join("%s %d" % (VERDICTS.get(v, str(v)), n) for v, n in sorted(flee_by.items())))
    not_hit = sum(1 for k, h, s in give_way.values() if h < 0)
    p("actors with a give-way row: %d; not hit in that fight at their first such row: %d" % (len(give_way), not_hit))
    if give_way:
        secs = [s for k, h, s in give_way.values()]
        p("  seconds from the actor's first row to his first give-way row: median %.1f, within 3 s %d, within 10 s %d"
          % (statistics.median(secs), sum(1 for s in secs if s <= 3), sum(1 for s in secs if s <= 10)))
        p("  by kind: " + ", ".join("%s %d" % kv for kv in Counter(k for k, h, s in give_way.values()).most_common()))
        p("  give-way rows by goal: " + ", ".join("%s %d" % (goal_name(g), n) for g, n in give_goal.most_common()))
        if show_actors:
            for ref, (k, h, s) in give_way.items():
                p("  %s %s hurt %s, %.1f s after his first row" % (ref, k, "-1 (not hit)" if h < 0 else "%.1f" % h, s))
    p("HideFromTarget under the verdict \"fight\": %d rows of %d actors; by gun: %s" % (
        hide_rows, len(hide_actors), ", ".join("gun %s %d" % kv for kv in sorted(hide_gun.items()))))
    p("escapes (f10 3): %d actors, %d rows" % (len(escapes), sum(e[3] for e in escapes.values())))
    for ref, (k, a, b, n, d0, d1) in escapes.items():
        p("  %s %s: %d rows from t %.1f to %.1f (%.1f s); dist %.0f at the first, %.0f at the last" % (
            ref, k, n, a, b, b - a, d0, d1))
    return {"rows": rows, "actors": len(first_t), "give_way": len(give_way), "not_hit": not_hit,
            "flee": goals[FLEE], "flee_fight": flee_by[0], "hide_rows": hide_rows, "hide_actors": len(hide_actors),
            "hide_no_gun": hide_gun.get("0", 0), "escapes": len(escapes)}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    count(args[0], float(args[1]) if len(args) > 1 else float("-inf"), "--actors" in argv)


if __name__ == "__main__":
    main(sys.argv)
