# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
r"""F3 (docs/feature-plan.md, F3, "The engine's squad layer"): read NVCombat_squad.csv, the squad log of plugin
version 21, and say what each combat group did.

    uv run tools/wc_f3_squad.py <NVCombat_squad.csv> [--out <dir>] [--from <t>] [--to <t>] [--no-picture]
                                [--log <NVCombat.log>]

The log has one row per member of a combat group every [Squad] fLogInterval seconds, and at every change of
the group's strategy: t (the plugin's clock, as in NVCombat.log), the group, its strategy (-1 none, 0 fall
back, 1 advance, 2 flank, 3 ambush), forced (1: started by the console's ForceGroupStrategy), the member's
form ID, role (1 flank, 2 fall back, 3 ambush, 4 advance), place, detection level of its target (-100 to
100; above 0 it detects), gun (1: its longest reach is a gun's or a thrown weapon's), the place where it last
saw its target, the classes of its two combat procedures, and the player's place.

Durations are game time (since step 4, 2026-12-01): the log's `frame` column counts the plugin's camera frames,
and a stretch between two writes with fewer than 10 camera frames a second is left out (the game stood still:
the console open, a message box, a load). Fight A of step 3 had "nobody detects the target for 97.2 s" by the
clock, 56 s of it with the console open. Times printed as "at" are the plugin's clock, as in NVCombat.log; where
the clock and game time differ by more than 0.5 s both are given.

What is written (to the console and to <out>/squad-summary.txt):
  - each group: when it was seen, its members;
  - each strategy the group ran: start, end, who had which role;
  - for a flank, each member with the flank role: the largest angle, seen from the player, between that member
    and the middle of the members without the role, with the time and both distances. A walked flank is taken
    as 60 degrees or more at 1,500 units or less from the player (Claude's rule; the user's eyes decide);
  - each stretch of 2 s or more in which no member detects its target (the player is hidden): how long, which
    procedures each member ran, and how near each one came to the place where the player stood when the
    stretch began;
  - with the columns of plugin version 24 (docs/feature-plan.md, F3, "Version 24"), for each member: his
    confidence and the threshold of the engine's ratio test, his ratio (median and lowest over the rows where it
    has left its start value of 100, and how many rows it stood at 100; the engine weighs a man only within 120 s
    after an attacker hurt him and leaves 100 otherwise, F3, "After step 6"), the share of rows in which the engine
    counted him outmatched, the share of rows in each planner goal, and his distance to the player (median,
    nearest); for each group, its two strengths (median);
  - with --log, the flank notices in NVCombat.log: when, the player's values, shown or why not.
Shares are shares of rows, and the plugin writes a group's rows every fLogInterval seconds of the clock, so a
share is a share of time as long as the game did not stand still.
<out>/squad-track.png is a map seen from above (north up): the player's path in black, each member's path in
its own colour, thick while the member has a role, with a mark where each strategy started.
"""
import argparse
import csv
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

STRATEGY = {-1: "none", 0: "fall back", 1: "advance", 2: "flank", 3: "ambush"}
ROLE = {0: "none", 1: "flank", 2: "fall back", 3: "ambush", 4: "advance"}
# vtables of the CombatProcedure classes, from the type information in the exe's image (2026-12-01)
PROC = {
    "0109082C": "ActivateObject", "01090874": "(base)", "010909BC": "AttackGrenade", "01090AEC": "AttackLow",
    "01090C04": "AttackMelee", "01090ED4": "AttackRanged", "010910F4": "BeInCover", "01091514": "EngageTarget",
    "01091984": "Evade", "01091A64": "HideFromTarget", "01091BB4": "Move", "01091DB4": "Search",
    "010920CC": "SwitchWeapon", "0109214C": "UseCombatItem", "00000000": "",
}
FLANK_ANGLE, FLANK_DISTANCE, HIDDEN_MIN = 60.0, 1500.0, 2.0
MIN_FPS = 10.0   # a stretch between two writes with fewer camera frames a second than this is not game time
# version 24: the planner's goal types (the engine's goal table at 0x011F17A0), the confidence levels
GOAL = {
    -2: "(not in the table)", -1: "(no plan)", 0: "StayInCombatArea", 1: "UseCombatItem", 2: "Flee", 3: "AvoidThreats",
    4: "ActivateCombatItem", 5: "ReachDestination", 6: "Guard", 7: "Cluster", 8: "Advance", 9: "Ambush", 10: "FallBack",
    11: "Flank", 12: "FindTarget", 13: "FlushTarget", 14: "KillTarget", 15: "HideFromTarget",
}
CONF = {0: "cowardly", 1: "cautious", 2: "average", 3: "brave", 4: "foolhardy"}
RATIO_START = 100.0
V24 = ("dist", "ratio", "thr", "weak", "conf", "cmod", "str", "sbase", "fst", "goal", "gown", "genemy", "rall", "rgun",
       "hurt", "fled")   # the last two since version 25


def num(text):
    """A number of the log, or None (a column that is missing or a value the plugin wrote as not finite)."""
    try:
        v = float(text)
    except (TypeError, ValueError):
        return None
    return None if v <= -1e8 or math.isnan(v) or math.isinf(v) else v


def median(values):
    s = sorted(values)
    n = len(s)
    return None if not n else s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def game_clock(rows):
    """Give each row `g`, its game time: the clock with the stretches left out in which the game stood still.
    Returns the list of left-out stretches (clock start, clock end, camera frames in it)."""
    marks = sorted({(r["t"], r["frame"]) for r in rows})
    g_at, still = {}, []
    g = 0.0
    for i, (t, f) in enumerate(marks):
        if i:
            t_prev, f_prev = marks[i - 1]
            dt, df = t - t_prev, f - f_prev
            # two writes can come within a few ms of each other (a strategy change next to a timed write) with no
            # camera frame between them; only a stretch longer than two log intervals can be a standstill
            if dt > 1.0 and df / dt < MIN_FPS:
                still.append((t_prev, t, df))
            else:
                g += dt
        g_at.setdefault(t, g)
    for r in rows:
        r["g"] = g_at[r["t"]]
    return still


def span(t_a, t_b, g_a, g_b):
    """'N s' of game time, with the clock's length when the two differ."""
    game, clock = g_b - g_a, t_b - t_a
    return f"{game:.1f} s" if clock - game <= 0.5 else f"{game:.1f} s of game time ({clock:.1f} s by the clock)"


def read(path, t0, t1):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                row = {
                    "t": float(r["t"]), "frame": int(r["frame"]), "group": r["group"], "strategy": int(r["strategy"]),
                    "forced": int(r["forced"]),
                    "i": int(r["i"]), "ref": r["ref"], "role": int(r["role"]), "x": float(r["x"]), "y": float(r["y"]),
                    "z": float(r["z"]),
                    "det": int(r["det"]), "gun": int(r["gun"]), "proc1": r["proc1"], "proc2": r["proc2"],
                    "px": float(r["px"]), "py": float(r["py"]),
                }
            except (KeyError, ValueError, TypeError):
                continue     # a row cut short while the game wrote it
            for k in V24:    # version 24's and 25's columns; None in a log of an older version
                row[k] = num(r.get(k))
            if (t0 is None or row["t"] >= t0) and (t1 is None or row["t"] <= t1):
                rows.append(row)
    return rows


def bearing(px, py, x, y):
    """Compass angle from the player to a place, degrees, clockwise from north (+y)."""
    return math.degrees(math.atan2(x - px, y - py))


def angle_between(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def dist(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def procs(row):
    names = [PROC.get(row[k], row[k]) for k in ("proc1", "proc2")]
    return [n for n in names if n]


def episodes(samples):
    """Runs of one strategy: (strategy, forced, first sample index, last sample index)."""
    out, start = [], 0
    for i in range(1, len(samples) + 1):
        if i == len(samples) or (samples[i][0]["strategy"], samples[i][0]["forced"]) != (
                samples[start][0]["strategy"], samples[start][0]["forced"]):
            out.append((samples[start][0]["strategy"], samples[start][0]["forced"], start, i - 1))
            start = i
    return out


def summarize(rows, say):
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)
    verdicts = []
    for g, grows in groups.items():
        # one list of member rows per write: the plugin writes a group's members in the order of their index, so
        # a row whose index does not go up starts the next write (two writes can carry the same time)
        samples = []
        for r in grows:
            if not samples or r["i"] <= samples[-1][-1]["i"]:
                samples.append([])
            samples[-1].append(r)
        refs = sorted({r["ref"] for r in grows})
        guns = {ref: max(r["gun"] for r in grows if r["ref"] == ref) for ref in refs}
        say(f"group {g}: seen {samples[0][0]['t']:.1f} to {samples[-1][0]['t']:.1f} s, {len(refs)} members: "
            + ", ".join(f"{ref}{'' if guns[ref] == 1 else ' (no gun)'}" for ref in refs))
        for strategy, forced, a, b in episodes(samples):
            if strategy == -1:
                continue
            t_a, t_b = samples[a][0]["t"], samples[b][0]["t"]
            g_a, g_b = samples[a][0]["g"], samples[b][0]["g"]
            roles = {r["ref"]: r["role"] for r in samples[a]}
            say(f"  {t_a:8.1f} s  {STRATEGY.get(strategy, strategy)}{' (forced)' if forced else ''}, "
                f"{span(t_a, t_b, g_a, g_b)}; roles at its start: "
                + ", ".join(f"{ref} {ROLE.get(role, role)}" for ref, role in sorted(roles.items())))
            if strategy != 2:
                continue
            flankers = [ref for ref, role in roles.items() if role == 1]
            # the flank's samples and 10 s of game time after its end: a member walks on after its role is cleared
            later = [s for s in samples[a:] if s[0]["g"] <= g_b + 10.0]
            for ref in flankers:
                best = None
                for s in later:
                    me = next((r for r in s if r["ref"] == ref), None)
                    rest = [r for r in s if r["ref"] not in flankers]
                    if not me or not rest:
                        continue
                    px, py = me["px"], me["py"]
                    mx, my = sum(r["x"] for r in rest) / len(rest), sum(r["y"] for r in rest) / len(rest)
                    ang = angle_between(bearing(px, py, me["x"], me["y"]), bearing(px, py, mx, my))
                    d = dist(px, py, me["x"], me["y"])
                    if d <= FLANK_DISTANCE and (best is None or ang > best[0]):
                        best = (ang, s[0]["t"], d, dist(px, py, mx, my))
                if best is None:
                    say(f"             {ref}: never within {FLANK_DISTANCE:.0f} units of the player while the others were there")
                    verdicts.append(False)
                    continue
                walked = best[0] >= FLANK_ANGLE
                verdicts.append(walked)
                say(f"             {ref}: at most {best[0]:.0f} degrees off the others, at {best[1]:.1f} s, {best[2]:.0f} units from "
                    f"the player (the others' middle {best[3]:.0f}): {'a walked flank' if walked else 'no flank by the rule'}")
        # stretches in which nobody detects the target
        start = None
        for i in range(len(samples) + 1):
            hidden = i < len(samples) and all(r["det"] <= 0 for r in samples[i])
            if hidden and start is None:
                start = i
            if not hidden and start is not None:
                t_a, t_b = samples[start][0]["t"], samples[i - 1][0]["t"]
                g_a, g_b = samples[start][0]["g"], samples[i - 1][0]["g"]
                if g_b - g_a >= HIDDEN_MIN:
                    px, py = samples[start][0]["px"], samples[start][0]["py"]
                    say(f"  {t_a:8.1f} s  nobody detects the target for {span(t_a, t_b, g_a, g_b)}")
                    for ref in refs:
                        mine = [r for s in samples[start:i] for r in s if r["ref"] == ref]
                        if not mine:
                            continue
                        seen = sorted({p for r in mine for p in procs(r)})
                        near = min(dist(px, py, r["x"], r["y"]) for r in mine)
                        moved = sum(dist(a["x"], a["y"], b["x"], b["y"]) for a, b in zip(mine, mine[1:]))
                        say(f"             {ref}: procedures {', '.join(seen) or 'none read'}; walked {moved:.0f} units; came "
                            f"within {near:.0f} units of where the player stood at the start")
                start = None
        weighing(grows, refs, say)
    return verdicts


def weighing(grows, refs, say):
    """Version 24's columns for one group: what the engine weighs for each member."""
    if not any(r["ratio"] is not None for r in grows):
        return
    gown = median([r["gown"] for r in grows if r["gown"] is not None])
    genemy = median([r["genemy"] for r in grows if r["genemy"] is not None])
    say(f"  what the engine weighs (version 24): the group's own strength {gown if gown is None else round(gown, 1)}, "
        f"the side it fights {genemy if genemy is None else round(genemy, 1)} (medians)")
    for ref in refs:
        # a row of a member with no combat state has -1 for conf (and for ratio): not counted
        mine = [r for r in grows if r["ref"] == ref and r["ratio"] is not None and r["conf"] is not None and r["conf"] >= 0]
        if not mine:
            continue
        n = len(mine)
        confs = sorted({int(r["conf"]) for r in mine if r["conf"] is not None})
        thrs = sorted({round(r["thr"], 4) for r in mine if r["thr"] is not None})
        moved = [r["ratio"] for r in mine if r["ratio"] != RATIO_START]
        at_start = n - len(moved)
        weak = sum(1 for r in mine if r["weak"] == 1)
        # version 25: `hurt` tells a man nobody hit (-1) from one hit long ago; `fled` whether the plugin saw him flee
        hit = [r for r in mine if r["hurt"] is not None and r["hurt"] >= 0]
        if moved:
            ratio_text = f"ratio median {median(moved):.3g}, lowest {min(moved):.3g} over {len(moved)} rows"
        elif any(r["hurt"] is not None for r in mine):
            ratio_text = ("not weighed: the ratio stayed 100; " + (f"hit in {len(hit)} of {n} rows" if hit else
                          "nobody hit him in this fight"))
        else:
            ratio_text = "not weighed: the ratio stayed 100 (no attacker hurt him within 120 s, or he is frenzied)"
        fled = [r["fled"] for r in mine if r["fled"] is not None and r["fled"] >= 0]
        if fled:
            ratio_text += f"; seen fleeing (fled under 1 s in {sum(1 for f in fled if f < 1.0)} rows)"
        say(f"    {ref}: {'/'.join(CONF.get(c, str(c)) for c in confs) or '?'}, threshold "
            f"{'/'.join(f'{t:g}' for t in thrs) or '?'}; {ratio_text}; at 100 in {at_start} of {n} rows; "
            f"outmatched in {100.0 * weak / n:.0f} % of rows")
        goals = defaultdict(int)
        for r in mine:
            goals[int(r["goal"]) if r["goal"] is not None else -1] += 1
        say("             goals: " + ", ".join(f"{GOAL.get(g, g)} {100.0 * c / n:.0f} %"
                                           for g, c in sorted(goals.items(), key=lambda kv: -kv[1])))
        dists = [r["dist"] for r in mine if r["dist"] is not None and r["dist"] >= 0]
        if dists:
            say(f"             distance to the player: median {median(dists):.0f}, nearest {min(dists):.0f} units")


def notices(log_path, say):
    """The flank notice's lines in NVCombat.log (plugin version 24)."""
    pat = re.compile(r"^\[\s*([\d.]+)\] squad: flank notice at frame (\d+): group (0x[0-9A-F]+) started a flank against "
                     r"the player \((\d+) members, (\d+) with the flank role\); Perception (-?\d+), Survival (-?\d+), "
                     r"Intelligence (-?\d+) \(needed (\d+), (\d+) or (\d+)\); (.*)$")
    found = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = pat.match(line)
        if m:
            found.append(m)
    if not found:
        say("flank notices: none in the log (a flank against the player with [Squad] bFlankNotice = 1 writes one line)")
        return
    shown = sum(1 for m in found if m.group(12).startswith("shown"))
    say(f"flank notices: {len(found)} flanks against the player, {shown} shown")
    for m in found:
        say(f"  {float(m.group(1)):8.1f} s  group {m.group(3)}, {m.group(4)} members, {m.group(5)} flanking; Perception "
            f"{m.group(6)}, Survival {m.group(7)}, Intelligence {m.group(8)}: {m.group(12)}")


def picture(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 9), dpi=110)
    seen_t, px, py = set(), [], []
    for r in sorted(rows, key=lambda r: r["t"]):
        if r["t"] not in seen_t:
            seen_t.add(r["t"])
            px.append(r["px"])
            py.append(r["py"])
    ax.plot(px, py, color="black", linewidth=2, label="player")
    if px:
        ax.plot(px[0], py[0], "o", color="black")
    colours = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    refs = sorted({r["ref"] for r in rows})
    for n, ref in enumerate(refs):
        mine = sorted((r for r in rows if r["ref"] == ref), key=lambda r: r["t"])
        c = colours[n % len(colours)]
        ax.plot([r["x"] for r in mine], [r["y"] for r in mine], color=c, linewidth=0.8, label=ref)
        for a, b in zip(mine, mine[1:]):
            if a["role"]:
                ax.plot([a["x"], b["x"]], [a["y"], b["y"]], color=c, linewidth=3.5, solid_capstyle="round")
        ax.plot(mine[0]["x"], mine[0]["y"], "o", color=c)
        last = None
        for r in mine:
            key = (r["strategy"], r["forced"])
            if last is not None and key != last and r["strategy"] != -1:
                ax.annotate(f"{STRATEGY.get(r['strategy'], r['strategy'])} {r['t']:.0f} s", (r["x"], r["y"]), fontsize=7,
                            color=c, xytext=(4, 4), textcoords="offset points")
                ax.plot(r["x"], r["y"], "x", color=c)
            last = key
    ax.set_aspect("equal")
    ax.set_xlabel("x (east), game units")
    ax.set_ylabel("y (north), game units")
    ax.set_title("Combat groups from above: thick = the member has a role; dots = first place")
    ax.legend(fontsize=7, loc="best")
    ax.grid(True, linewidth=0.3)
    fig.savefig(path)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--from", dest="t0", type=float)
    p.add_argument("--to", dest="t1", type=float)
    p.add_argument("--no-picture", action="store_true")
    p.add_argument("--log", type=Path, help="NVCombat.log of the same session, for the flank notices")
    a = p.parse_args()
    rows = read(a.csv, a.t0, a.t1)
    out = a.out or a.csv.parent
    out.mkdir(parents=True, exist_ok=True)
    lines = []

    def say(text):
        print(text)
        lines.append(text)

    if not rows:
        say("no rows: no combat group's strategy update ran with [Squad] bLog = 1 in that time")
    else:
        still = game_clock(rows)
        say(f"{len(rows)} rows, {rows[0]['t']:.1f} to {rows[-1]['t']:.1f} s by the clock, "
            f"{rows[-1]['g'] - rows[0]['g']:.1f} s of game time")
        for t_a, t_b, df in still:
            say(f"  left out (the game stood still): {t_a:.1f} to {t_b:.1f} s, {df} camera frames in {t_b - t_a:.1f} s")
        verdicts = summarize(rows, say)
        if verdicts:
            say(f"flank roles given: {len(verdicts)}; walked flanks by the rule ({FLANK_ANGLE:.0f} degrees at "
                f"{FLANK_DISTANCE:.0f} units or less): {sum(verdicts)}")
        else:
            say("no member had the flank role in these rows")
        if not a.no_picture:
            picture(rows, out / "squad-track.png")
            say(f"picture: {out / 'squad-track.png'}")
    if a.log:
        notices(a.log, say)
    (out / "squad-summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
