"""F13's play (docs/feature-plan.md, F13, "Version 42, to build", steps 10, 11 and 13; "Version 43, to build", step 8;
"Version 44, to build", step 7; "Version 45, to build", step 6; version 46; "Version 48, to build", step 6; "Version 50, to build", step 3): what the melee hold,
the far shot, the ground, the patterns, the shooter's place and the numbers by kind did in one or more plays, from the squad CSVs
and the logs.

    python tools/f13_play.py <folder with NVCombat_squad.csv and NVCombat.log> [more folders] [--min 10]

Each folder is one game start; the counts are of all of them together.
1. The run: for each people kind with --min or more men after the player, melee men and gun men apart: how near they came
   (under 300 units, 300 to 1000, 1000 or more) and how many were at their nearest point and at full health in their last
   row. A man is after the player when at least half of his rows with a target have the player as it. The target is the
   column `tref` (version 42); an older CSV lacks it, and there the row counts when the target's last seen point lies
   within 600 units of the player (reference/wildcard/f13/decided/melee_run.py, whose counts the plays of versions 40 and
   41 must give again).
2. The hold: per melee man of the rule the seconds held, free and in a rush, his holds and the reasons of his rushes.
3. The far shot: per weapon type the target's distance in the rows with an attack action, against the two limits.
4. The hide places and the state changes, from the log.
5. ActivateCombatItem (version 43): the rows with this goal by the hold's state, and for each man who was held with it the
   largest fall of his distance to the target in one such stretch, and how much of it his own way made (the target may have
   walked; known only with the player as the target).
6. The ground (version 44): the searches, the places by source and what became of them; the share of held rows with a sight
   row in which the target had a line of sight on the man; the held rows by goal.
7. The patterns (version 44): per pattern the gangs, the men, the held seconds, the hops and their gain, the gangs' goes, the
   seconds from a man's first held row to his first blow, and the classes of 1 for the melee men after the player.
   A man counts for the pattern his held rows name most often.
8. The shooter's place (version 45), from the log: the roles the plugin gave by kind of man and those not drawn; what the asks
   for a flank place got, and the places taken or without a Flank plan; how the roles ended; the turn round the target from a
   role's start to its end and the height gained; the rows with a role whose goal was Flank; and, since version 50, how many
   points of the searches for high ground each test dropped. The blocks 6 to 8 say "not read" for a CSV without the columns.
9. By kind (version 46), from the log, no pass line: per kind of the man at whose verdict it was drawn the gangs by pattern beside
   the share its weights give it, with "table" or "formula" as the weights' source. Draws under iDebugPattern are left out.
10. The far rows (version 50), no pass line: the rows of the hold's men with the player as target beyond 1.5 times fMeleeRush, by
   reason, beside the same count of version 48's long play (reference/wildcard/f13/after-long-play/far_rows.txt).
Pass lines (exit code 1 when one fails; they need version 42's columns and log):
- the hold: from 2 s after a "tactics melee" line that says held to the man's next line no row of his has the goal KillTarget
  with Move, AttackMelee or AttackGrenade as a procedure. The stretch also ends at the first row without `mh` 1, because a
  new fight starts the hold again without a line. Left out: a row whose target is within fMeleeRush, because the plugin refuses
  no blow there and the state follows at the next verdict (F13, "After the second long play, decided", item 3);
- the line of sight, with version 43's columns and bHoldSight 1 (F13, "The sight's pass line, decided", item 3; the window is
  fHoldSightTime). An unseen row has `mh` 1, `tlook` from 0 to the window and `tsee` not from 0 to the window; with `mhw` 9
  (the gun has turned away and he waits) it is a wait row, with `mhw` 14 a hidden row (version 48: he was seen in this hold and
  is out of sight at his place), with `mhw` 12 an ambush row (F13, "After the short start, decided", item 6). A run is one man's
  unseen rows that are none of these, one after the other; any other row of his ends it, and so does a gap of more than 1 s
  between two of his rows (a stop of the game). A row with `mhw` 15 (version 50: his target has had a line on him) is a row in
  sight: without a line of sight in the window it is an unseen row of a run, also when `tlook` names no row.
  A hold is one man's rows with `mh` 1, one after the other, ended by such a gap too; a long hold is longer than the window
  plus 1.5 s from its first row to its last, and it is in sight when one of its rows has `tsee` from 0 to the window, else
  hidden when one of its rows has `mhw` 12 or 14, else by the direction alone.
  i. No run is longer than 1.5 s from its first row to its last (one verdict with its margin).
  ii. No long hold is by the direction alone, among those whose rows all have the player as the target and a `tdist` under
  8,000 units (beyond 8,192 the game asks no line of sight).
  iii. At least one long hold is in sight. This one is read from the output and does not fail here, because a play can have a
  start without a hold.
  Reported, not judged: the shorter runs, the wait, hidden and ambush rows, the hidden long holds and those that ii leaves out;
- every hide place is cover within fMeleeCoverMax (with bGround fGroundMax), where he stands or a place of the ground;
- no row has `mh` 1, the verdict to fight (`f10` 0) and the goal Flee when the man's row before it had all three too (one such
  row alone is one verdict old; "After the second long play, decided", item 4). Reported, not judged: the held rows whose `f10`
  is not 0, by its value;
- no row with an attack action of a gun beyond 1.1 times fRangeFire times the weapon's record maximum, for a man the
  range rule took (`rcap` above 0). Left out: a row within 2 s after the man's first row with a new target, because the action
  can still be the old target's (F13, "After the long play, decided", items 2 and 6);
- no row has `mh` 1 with the target within fMeleeRush when the man's row before it was within it too (one such row alone is
  one verdict old);
- the settings line names version 42 to 50 and four calls installed, the second line of version 43 on three more with
  bHoldThrown 1; no "SQUAD FAULT";
- version 44: no first place farther than fGroundMax and no hop farther than fHopMax from him; no hop that ends within
  fMeleeRush of his target; no stretch longer than 1.5 s of a man's rows with `mhw` 12 (he waits in ambush) and the target
  outside the band from 1.5 times fMeleeRush to fWaitNear (one verdict with its margin); with bGround 1 the three engine
  functions as read; no "GROUND FAULT" and no "bGround is OFF" line;
- version 45: no role of the plugin's (`prole` above 0) longer than fRoleTime plus 2 s from its first row to its last (a stop
  of the game counts 3 s at most, as in the plugin), and none for longer than 1.5 s on a man without a gun in hand (one verdict
  with its margin: his weapon can change between two verdicts); with bFlankPlace or bHighGround 1 the two calls installed and the setter as
  read; no "SHOOTER FAULT" and no "are OFF" line;
- version 48: with bHops 1 and bPatterns 1 the slot installed and the function as read; no "HOP FAULT" and no "bHops is OFF" line.
"""
import argparse
import collections
import csv
import math
import re
import statistics
import sys
from pathlib import Path

PLAYER = "00000014"
SEEN_NEAR = 600.0
KILL, ACTIVATE, FLEE = 14, 4, 2   # goals (engine.h)
MOVE, ATTACK_MELEE, ATTACK_GRENADE = "01091BB4", "01090C04", "010909BC"   # the procedures' vtables
FORBIDDEN = {MOVE: "Move", ATTACK_MELEE: "AttackMelee", ATTACK_GRENADE: "AttackGrenade"}
WAITS, AMBUSH, HIDDEN, SEEN = 9, 12, 14, 15   # tac::kWhyWaits, tac::kWhyAmbush, tac::kWhyHidden, tac::kWhySeen
UNSEEN = "the target cannot see him, he moves on"   # the name of reason 11 (tac::kWhyUnseen)
ROUND_CREEP = "Round, beyond its reach"             # version 48: a Round man's hop as Creep
SETTLE = 2.0                  # seconds from a held line until the planner has followed
VERDICT = 1.5                 # seconds: one verdict with its margin
NEW_TARGET = 2.0              # seconds after a change of target in which an attack can be the old target's
STOP = 1.0                    # seconds between two rows of a man that mean a stop of the game (his rows are 0.5 apart)
FRESH = 3.0                   # seconds: fFresh as built in, the most a stop of the game adds to a role's time
ASKED = 8000.0                # units: the detection update asks no pair beyond 8,192
EPS = 1e-6                    # the times have three decimals
ATTACK = range(2, 7)          # animation actions 2 to 6
TYPES = {3: "pistol", 4: "automatic pistol", 5: "rifle", 6: "automatic rifle", 7: "rifle (energy)", 8: "handle", 9: "launcher"}
NOT_PEOPLE = {"robot", "creature_default", "brahmin", "critter", ""}
TACTICS = [str(v) for v in range(42, 51)]           # the versions whose settings line is known
# far_rows.txt: the rows by `mhw` of version 48's long play, the player as target beyond 1,800 units
FAR_NAMES = {1: "free: his patience is over", 4: "rush: he joins", 3: "rush: a hit", 5: "rush goes on", 6: "free: fire cover",
             7: "free: close, and not held", 8: "held: the gun points at him", 9: "held: the gun turned away under 2 s ago",
             10: "free: the gun does not point at him", 11: "free: unseen", 12: "held: ambush", 13: "rush: the gang's go",
             14: "held: hidden at his place", 15: "held: seen, his gang keeps to hidden ground"}
FAR_48 = {10: 365, 6: 163, 8: 161, 11: 167, 4: 75, 1: 20, 9: 46, 7: 1, 5: 6, 3: 2, 14: 20, 12: 16}
FAR_HELD = (8, 9, 12, 14, 15)
VERDICTS = {1: "give way", 2: "reposition", 3: "an escape"}   # `f10`, 0 is the verdict to fight
STATE = {0: "none", 1: "held", 2: "free", 3: "rush"}
GAP = 5.0                     # seconds between two rows of a man that still count as one stretch
STAMP = re.compile(r"\[\s*([\d.]+)\]")
CLOSED = re.compile(r"settings: tactics, the hold closed \(version (\d+)\): bHoldSight (\d) \(fHoldSightTime ([\d.]+) s\), "
                    r"bHoldThrown (\d); the calls: (.*)")
MELEE = re.compile(r"tactics melee: ([0-9A-F]{8}) \((.+?)\) at frame \d+: (\w+) -> (\w+): (.+); his target ([0-9A-F]{8}), "
                   r"(-?[\d.]+) units; held ([\d.]+) s of ([\d.]+)")
HIDE = re.compile(r"tactics hide place: ([0-9A-F]{8}) at frame \d+: the engine's answer .+?; he gets "
                  r"(the engine's cover, (-?[\d.]+) units from him|where he stands|(?:his|a comrade's) unseen place|a ring point)")
GROUND = re.compile(r"settings: tactics, the ground \(version \d+\): bGround (\d) \(fGroundMax ([\d.]+), .*bPatterns (\d) \("
                    r".*?fHopMax ([\d.]+), .*fWaitNear ([\d.]+), .*the engine's functions: (.*); a ring point's height")
SEARCH = re.compile(r"tactics ground: ([0-9A-F]{8}) at frame \d+: a search for a (first place|Creep hop|Round hop): tried (\d+) of .*?, "
                    r"(\d+) of .*?, (\d+) ring points; (\d+) view tests.*?: (?:he gets (.+?), (-?[\d.]+) units from him, "
                    r"(-?[\d.]+) from his target|no such place|nothing hidden)")
CHANGE = re.compile(r"tactics ground: ([0-9A-F]{8}) at frame \d+: (.+?): (taken|arrived|failed|seen)\b")
HOP = re.compile(r"tactics hop: ([0-9A-F]{8}) at frame \d+ \((\w+(?:, beyond its reach)?)\): .*gain (-?[\d.]+) (units|degrees)")
DRAWN = re.compile(r"tactics pattern: group ([0-9A-F]{8}), first man ([0-9A-F]{8}) \((.+?)\) at frame \d+, target ([0-9A-F]{8}): (\w+) \("
                   r"(?:(drawn|iDebugPattern); the draw [\d.]+ against Run ([\d.]+), Creep ([\d.]+), Round ([\d.]+), Wait ([\d.]+), "
                   r"from the (table|formula))?")
BYKIND = re.compile(r"settings: tactics, by kind \(version \d+\): bByKind (\d)")
HOPS = re.compile(r"settings: tactics, the hops \(version \d+\): bHops (\d) .*; the slot of the Hide action's execute function (.*), "
                  r"the function (.*)")
REST = re.compile(r"tactics rest: ([0-9A-F]{8}) at frame \d+ \((\w+)\)")
PATTERNS = ("Run", "Creep", "Round", "Wait")
GOALS = {4: "ActivateCombatItem", 9: "Ambush", 11: "Flank", 12: "FindTarget", 14: "KillTarget", 15: "HideFromTarget"}
SHOOTER = re.compile(r"settings: tactics, the shooter's place \(version \d+\): bFlankPlace (\d), bFlankShort (\d) .*bHighGround (\d) "
                     r".*fRoleTime ([\d.]+) s, .*the calls: (.*); the world state's setter (.*)")
GIVEN = re.compile(r"tactics role: ([0-9A-F]{8}) \((.+?)\) at frame \d+: (gets|not drawn in this fight,) (the flank for a short gun|high "
                   r"ground for a rifle): weapon")
PLACED = re.compile(r"tactics role: ([0-9A-F]{8}) at frame \d+: (.+?): the place is (taken|without a Flank plan)")
ENDED = re.compile(r"tactics role: ([0-9A-F]{8}) at frame \d+: (.+?) ends after ([\d.]+) s: (.+?)(?:; turned ([\d.]+) degrees round "
                   r"his target, now ([\d.]+) units from it)?(?:; (-?[\d.]+) units higher than at the start)?$")
SHOT = re.compile(r"tactics flank place: ([0-9A-F]{8}) at frame \d+ \((.+?)\): the engine's answer (?:a cover; he keeps (it)|none; he "
                  r"gets (a side point|high ground|nothing))")
HIGH = re.compile(r"; high ground, of (\d+) points: (\d+) too low over his target, (\d+) too low over him, (\d+) nearer to the target "
                  r"than \d+, (\d+) beyond his closing distance \d+, (\d+) without a view; (\d+) without a height, (\d+) near a "
                  r"failed place, (\d+) not tested")
SEEN_HOLD = re.compile(r"settings: tactics, the hold by sight \(version \d+\): bHoldSeen (\d) .*fFlankFar ([\d.]+) units")
GUNS = range(3, 10)           # weapon types 3 to 9 (tac::GunType)
ROLES = {1: "the flank for a short gun", 2: "high ground for a rifle"}
FLANK = 11                    # the goal
SETTINGS = re.compile(r"settings: tactics \(version (\d+)\): bMeleeHold (\d) \(fMeleeRush ([\d.]+) .*fMeleeCoverMax ([\d.]+)\), "
                      r"bRange (\d) \(fRangeClose ([\d.]+), fRangeFire ([\d.]+) .*the calls: (.*)")


def fl(r, k):
    try:
        return float(r[k])
    except (KeyError, TypeError, ValueError):
        return float("nan")


def it(r, k, none=-99):
    v = fl(r, k)
    return none if math.isnan(v) or math.isinf(v) else int(v)


def read_rows(path):
    """The rows by man; the plugin writes a man's record number anew at each start, so a man belongs to his file."""
    men = collections.defaultdict(list)
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r.get("ref"):
                men[r["ref"]].append(r)
    return men


def after_player(rows):
    if rows[0].get("tref") is not None:
        aimed = [r for r in rows if r["tref"] not in (None, "", "00000000")]
        his = [r for r in aimed if r["tref"] == PLAYER]
    else:
        aimed = [r for r in rows if fl(r, "seen_x") != 0.0 or fl(r, "seen_y") != 0.0]
        his = [r for r in aimed if math.hypot(fl(r, "seen_x") - fl(r, "px"), fl(r, "seen_y") - fl(r, "py")) < SEEN_NEAR]
    return bool(aimed) and len(his) * 2 >= len(aimed)


def run_counts(files):
    """{(kind, gun): counts} over all files. A man is counted under the kind his rows name (melee_run.py's rule)."""
    out = collections.defaultdict(collections.Counter)
    for men in files:
        for rows in men.values():
            by_kind = collections.defaultdict(list)
            for r in rows:
                by_kind[r.get("fkind") or ""].append(r)
            for kind, rs in by_kind.items():
                gun = collections.Counter(it(r, "gun") for r in rs).most_common(1)[0][0]
                if gun not in (0, 1) or not after_player(rs):
                    continue
                d = [fl(r, "dist") for r in rs]
                c = out[kind, gun]
                full = fl(rs[-1], "fh") >= 0.999
                nearest = d[-1] <= min(d) + 50
                c["men"] += 1
                c["under 300" if min(d) < 300 else "300 to 1000" if min(d) < 1000 else "1000 or more"] += 1
                c["last row at full health"] += full
                c["ended at the nearest point"] += nearest
                c["both"] += full and nearest
    return out


def melee_men(men):
    """Per man with a state in `mh`: seconds in each state and the number of holds."""
    out = {}
    for ref, rows in men.items():
        if rows[0].get("mh") is None or not any(it(r, "mh", 0) for r in rows):
            continue
        sec, holds, last = collections.Counter(), 0, None
        for r in rows:
            t, s = fl(r, "t"), it(r, "mh", 0)
            if last and 0 < t - last[0] <= GAP:
                sec[last[1]] += t - last[0]
            if s == 1 and (last is None or last[1] != 1):
                holds += 1
            last = (t, s)
        out[ref] = {"kind": rows[-1].get("fkind", ""), "sec": sec, "holds": holds}
    return out


def read_log(path):
    r = {"changes": [], "times": [], "hides": [], "places": [], "settings": [], "closed": [], "faults": 0, "exit": [],
         "ground": [], "searches": [], "placed": [], "hops": [], "drawn": [], "goes": 0, "ground_bad": [],
         "shooter": [], "given": [], "role_places": [], "ended": [], "shots": [], "shooter_bad": [], "bykind": [],
         "hop_keys": [], "rests": [], "high": [], "seen_keys": [], "asks": collections.defaultdict(list), "arrivals": collections.defaultdict(list)}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            at = STAMP.match(line)
            now = float(at.group(1)) if at else float("nan")
            for name, form in (("asks", HIDE), ("asks", SEARCH), ("arrivals", CHANGE)):
                m = form.search(line)
                if m and (name == "asks" or m.group(3) == "arrived"):
                    r[name][m.group(1)].append(now)
            m = MELEE.search(line)
            if m:
                r["changes"].append(m.groups())
                r["times"].append(now)
                continue
            m = HIDE.search(line)
            if m:
                r["hides"].append((m.group(1), float(m.group(3)) if m.group(3) else None))
                r["places"].append((m.group(1), r["hides"][-1][1], m.group(2)))
                continue
            m = SETTINGS.search(line)
            if m:
                r["settings"].append(m.groups())
            m = CLOSED.search(line)
            if m:
                r["closed"].append(m.groups())
            r["faults"] += "SQUAD FAULT" in line
            m = HIGH.search(line)
            if m:
                r["high"].append([int(x) for x in m.groups()])
            for name, form in (("ground", GROUND), ("searches", SEARCH), ("placed", CHANGE), ("hops", HOP), ("drawn", DRAWN),
                               ("shooter", SHOOTER), ("given", GIVEN), ("role_places", PLACED), ("ended", ENDED), ("shots", SHOT),
                               ("bykind", BYKIND), ("hop_keys", HOPS), ("rests", REST),
                               ("seen_keys", SEEN_HOLD)):
                m = form.search(line.rstrip())
                if m:
                    r[name].append(m.groups())
                    break
            r["goes"] += "tactics pattern: " in line and " goes in together " in line
            if any(x in line for x in ("GROUND FAULT", "bGround is OFF", "HOP FAULT", "bHops is OFF")):
                r["ground_bad"].append(line.strip())
            if "SHOOTER FAULT" in line or "bHighGround are OFF" in line:
                r["shooter_bad"].append(line.strip())
            if re.search(r"tactics: \d+ blows refused", line):
                r["exit"].append(line.split("] ", 1)[-1].strip())
    return r


def broken_holds(men, log, rush):
    """The hold's pass line: (ref, t, the procedures) of each row that breaks it, and the number of held lines."""
    lines = collections.defaultdict(list)
    for t, c in zip(log["times"], log["changes"]):
        lines[c[0]].append((t, c[3]))
    out, held = [], 0
    for ref, ls in lines.items():
        for i, (t0, to) in enumerate(ls):
            if to != "held":
                continue
            held += 1
            end = ls[i + 1][0] if i + 1 < len(ls) else math.inf
            for r in men.get(ref, []):
                t = fl(r, "t")
                if not t0 + SETTLE <= t < end:
                    continue
                if it(r, "mh", 0) != 1:
                    break
                procs = [FORBIDDEN[p] for p in (r.get("proc1"), r.get("proc2")) if p in FORBIDDEN]
                if it(r, "goal") == KILL and procs and not 0 <= fl(r, "tdist") <= rush:
                    out.append((ref, r["t"], " + ".join(procs)))
    return out, held


def stretches(rows, key):
    """[(key, his rows one after the other that have it)]; a stop of the game ends a stretch too."""
    out, last = [], None
    for r in rows:
        t, k = fl(r, "t"), key(r)
        if last is None or k != out[-1][0] or not 0 <= t - last <= STOP + EPS:
            out.append((k, []))
        out[-1][1].append(r)
        last = t
    return out


def length(rows):
    return fl(rows[-1], "t") - fl(rows[0], "t")


def unseen_holds(men, window):
    """The unseen rows (the sight's pass line, i): (ref, first t, last t, rows, class) of each run, wait, hidden and ambush stretch."""
    left_out = {WAITS: "waits", HIDDEN: "hidden", AMBUSH: "ambush"}

    def key(r):
        why = it(r, "mhw", 0)
        if it(r, "mh", 0) != 1 or 0 <= fl(r, "tsee") <= window or (why != SEEN and not 0 <= fl(r, "tlook") <= window):
            return None
        return left_out.get(why, "run")
    out = []
    for ref, rows in men.items():
        for k, rs in stretches(rows, key):
            if k:
                why = k if k != "run" else "held" if length(rs) > VERDICT + EPS else "one verdict"
                out.append((ref, rs[0]["t"], rs[-1]["t"], len(rs), why))
    return out


def long_holds(men, window):
    """The long holds (ii and iii): (ref, first t, last t, in sight, judged by ii), and the hidden ones: (ref, first t, last t)."""
    out, hidden = [], []
    for ref, rows in men.items():
        for held, rs in stretches(rows, lambda r: it(r, "mh", 0) == 1):
            if held and length(rs) > window + VERDICT + EPS:
                seen = any(0 <= fl(r, "tsee") <= window for r in rs)
                if not seen and any(it(r, "mhw", 0) in (AMBUSH, HIDDEN) for r in rs):
                    hidden.append((ref, rs[0]["t"], rs[-1]["t"]))
                    continue
                out.append((ref, rs[0]["t"], rs[-1]["t"], seen,
                            all(r.get("tref") == PLAYER and fl(r, "tdist") < ASKED for r in rs)))
    return out, hidden


def rests(log):
    """{ref: [seconds from each arrival at a place of the ground to the man's next ask in the log]}. An ask writes a line when it
    searches, or a second after his last line, so an arrival noted at an ask itself is followed by the next one."""
    out = collections.defaultdict(list)
    for ref, ts in log["arrivals"].items():
        for i, t in enumerate(ts):
            end = ts[i + 1] if i + 1 < len(ts) else math.inf
            ask = next((a for a in log["asks"].get(ref, []) if t + 0.1 < a <= end), None)
            if ask is not None:
                out[ref].append(ask - t)
    return out


def second_verdict(log):
    """The men whose hold ended by reason 11 at most a verdict after it began: held by the direction alone, never seen."""
    since, out = {}, set()
    for t, c in zip(log["times"], log["changes"]):
        ref, _, was, to, why = c[:5]
        if was == "held" and why == UNSEEN and t - since.get(ref, -math.inf) <= VERDICT + EPS:
            out.add(ref)
        if to == "held":
            since[ref] = t
    return out


def new_targets(rows):
    """For each of a man's rows the seconds since his first row with its target, when another target came before; else infinity."""
    out, target, since = [], None, -math.inf
    for r in rows:
        t, now = fl(r, "t"), r.get("tref")
        if now not in (None, "", "00000000") and now != target:
            since = t if target else -math.inf
            target = now
        out.append(t - since)
    return out


def far_block(files, logs, limits, say):
    """Block 10 (version 50); returns the rows by reason, of all files together."""
    got = collections.Counter()
    for men, log in zip(files, logs):
        far = 1.5 * limits(log)[0]
        got.update(it(r, "mhw", 0) for rows in men.values() for r in rows if it(r, "mh", 0) > 0 and r.get("tref") == PLAYER and
                   fl(r, "tdist") > far)
    on = [x[-1][0] for x in (log["seen_keys"] for log in logs if log) if x]
    say("10. The far rows: the hold's men, the player as target beyond 1.5 times fMeleeRush (version 48's long play beside it); " +
        (f"bHoldSeen 1 in {on.count('1')} of {len(on)} logs" if on else "no settings line of version 50"))
    n, n48 = sum(got.values()), sum(FAR_48.values())
    share = lambda k, of: f"{100 * k / of:.1f} %" if of else "none"   # noqa: E731
    say(f"   rows {n} ({n48}); held {sum(got[k] for k in FAR_HELD)}, {share(sum(got[k] for k in FAR_HELD), n)} "
        f"({share(sum(FAR_48.get(k, 0) for k in FAR_HELD), n48)})")
    for k in sorted(set(got) | set(FAR_48), key=lambda k: (-got[k], k)):
        say(f"   {FAR_NAMES.get(k, k)}: {got[k]}, {share(got[k], n)} ({share(FAR_48.get(k, 0), n48)})")
    return got


def item_goal(men):
    """ActivateCombatItem: rows by state, and per man (the largest fall of `tdist` in one held stretch with the goal, how much
    nearer he came to where the player stood at the stretch's farthest row; None for another target)."""
    at = lambda r, *k: [fl(r, c) for c in k]   # noqa: E731
    states, falls = collections.Counter(), {}
    for ref, rows in men.items():
        top = last = far = None
        for r in rows:
            t, d, s = fl(r, "t"), fl(r, "tdist"), it(r, "mh", 0)
            if it(r, "goal") != ACTIVATE:
                top = None
                continue
            states[s] += 1
            if s != 1 or d < 0:
                top = None
                continue
            if top is None or t - last > GAP:
                top, far = d, r
            if d > top:
                top, far = d, r
            last = t
            if ref not in falls or top - d > falls[ref][0]:
                own = None
                if r.get("tref") == far.get("tref") == PLAYER:
                    p = at(far, "px", "py", "pz")
                    own = math.dist(at(far, "x", "y", "z"), p) - math.dist(at(r, "x", "y", "z"), p)
                falls[ref] = (top - d, own)
    return states, falls


def outside_ambush(men, low, high):
    """(ref, first t, last t) of each stretch of rows held in ambush with the target outside the band, longer than a verdict."""
    out = []
    for ref, rows in men.items():
        for k, rs in stretches(rows, lambda r: it(r, "mh", 0) == 1 and it(r, "mhw", 0) == AMBUSH and
                               not low < fl(r, "tdist") <= high):
            if k and length(rs) > VERDICT + EPS:
                out.append((ref, rs[0]["t"], rs[-1]["t"]))
    return out


def pattern_men(men):
    """{pattern: [his rows]}: a man under the pattern his held rows name most often."""
    out = collections.defaultdict(list)
    for rows in men.values():
        c = collections.Counter(it(r, "pat", -1) for r in rows if it(r, "mh", 0) == 1 and it(r, "pat", -1) >= 0)
        if c:
            out[c.most_common(1)[0][0]].append(rows)
    return out


def ground_blocks(folders, files, logs, limits, say, bad):
    """Blocks 6 and 7 (version 44) and their pass lines; returns what they counted."""
    have = [any(rows[0].get("pat") is not None for rows in men.values()) for men in files]
    res = {"read": bool(have) and all(have), "sources": collections.Counter(), "changes": collections.Counter(), "patterns": {}}
    if not res["read"]:
        say("6. The ground: not read (a CSV without version 44's columns)")
        say("7. The patterns: not read (a CSV without version 44's columns)")
        return res
    say("6. The ground (version 44)")
    for folder, men, log in zip(folders, files, logs):
        on = [g for g in log["ground"] if g[0] == "1"] if log else []
        if not on:
            say(f"   {folder}: bGround is 0")
            continue
        ground_max, hop_max, wait_near = float(on[-1][1]), float(on[-1][3]), float(on[-1][4])
        rush = limits(log)[0]
        if on[-1][5].count(" as read") != 3 or "NOT" in on[-1][5]:
            bad.append(f"{folder}: the ground's settings line does not name three functions as read")
        bad += [f"{folder}: {line}" for line in log["ground_bad"]]
        hop = log["hop_keys"][-1] if log["hop_keys"] else None      # version 48
        if hop and hop[0] == "1" and on[-1][2] == "1" and (hop[1] != "installed" or hop[2].strip() != "as read"):
            bad.append(f"{folder}: the hops' settings line does not name the slot installed and the function as read")
        sources = collections.Counter(s[6] or "nothing" for s in log["searches"])
        changes = collections.Counter(c[2] for c in log["placed"])
        res["sources"] += sources
        res["changes"] += changes
        for ref, what, *_, got, way, left in log["searches"]:
            if not got:
                continue
            limit = ground_max if what == "first place" else hop_max
            if float(way) > limit + 1:
                bad.append(f"{folder}: {ref} got {got} {way} units from him for a {what}; the limit is {limit:.0f}")
            if what != "first place" and float(left) <= rush:
                bad.append(f"{folder}: {ref} got a {what} {left} units from his target, within fMeleeRush {rush:.0f}")
        bad += [f"{folder}: {ref} waits in ambush from t {a} to {b} with his target outside the band" for ref, a, b in
                outside_ambush(men, 1.5 * rush, wait_near)]
        tests = [int(s[5]) for s in log["searches"]]
        say(f"   {folder}: {len(log['searches'])} searches, view tests a search: " +
            (f"median {statistics.median(tests):g}, most {max(tests)}" if tests else "none") + "; found: " +
            (", ".join(f"{k} {n}" for k, n in sources.most_common()) or "none") + "; places: " +
            (", ".join(f"{k} {n}" for k, n in changes.most_common()) or "no change") +
            f"; given up: {sum(n >= 3 for n in collections.Counter(c[0] for c in log['placed'] if c[2] == 'failed').values())}")
        held = [r for rows in men.values() for r in rows if it(r, "mh", 0) == 1]
        window = float(log["closed"][-1][2]) if log["closed"] else 3.0
        looked = [r for r in held if 0 <= fl(r, "tlook") <= window]
        seen = sum(0 <= fl(r, "tsee") <= window for r in looked)
        goals = collections.Counter(GOALS.get(it(r, "goal"), it(r, "goal")) for r in held)
        say(f"   held rows {len(held)}; with a sight row in {window:g} s {len(looked)}, the target had a line of sight in {seen}" +
            (f" ({100 * seen / len(looked):.0f} %)" if looked else "") + "; by goal: " +
            (", ".join(f"{k} {n}" for k, n in goals.most_common()) or "none"))
    say("7. The patterns (version 44)")
    groups = collections.Counter(d[4] for log in logs if log for d in log["drawn"])
    hops = collections.defaultdict(list)
    as_creep = set()
    for i, log in enumerate(logs):
        for ref, name, gain, unit in log["hops"] if log else []:
            if name == ROUND_CREEP:
                as_creep.add((i, ref))
            hops[name].append((float(gain), unit))
    by, rested, set_for = collections.defaultdict(list), collections.defaultdict(list), collections.Counter()
    for men, log in zip(files, logs):
        waited = rests(log) if log else {}
        for k, v in pattern_men(men).items():
            by[k] += v
            for rows in v:
                rested[k] += waited.get(rows[0]["ref"], [])
        set_for.update(x[1] for x in (log["rests"] if log else []))
    res["round_creep"] = as_creep
    for i, name in enumerate(PATTERNS):
        men = by.get(i, [])
        if not men and not groups[name]:
            continue
        held = sum(melee_men({"": rows})[""]["sec"][1] for rows in men)
        waits = []
        for rows in men:
            t0 = next(fl(r, "t") for r in rows if it(r, "mh", 0) == 1)
            blow = next((fl(r, "t") for r in rows if fl(r, "t") >= t0 and it(r, "act") in ATTACK and it(r, "wtype") in (-1, 0, 1, 2)), None)
            if blow is not None:
                waits.append(blow - t0)
        near = [rows for rows in men if after_player(rows)]
        d = [min(fl(r, "dist") for r in rows) for rows in near]
        c = collections.Counter("under 300" if x < 300 else "300 to 1000" if x < 1000 else "1000 or more" for x in d)
        full = sum(fl(rows[-1], "fh") >= 0.999 for rows in near)
        res["patterns"][name] = {"gangs": groups[name], "men": len(men), "held": held, "blows": waits, "near": c}
        h, creep = hops[name], hops[ROUND_CREEP] if name == "Round" else []
        res["patterns"][name].update(rests=rested[i], hops=len(h) + len(creep))
        say(f"   {name}: {groups[name]} gangs drawn, {len(men)} men, held {held:.0f} s, {len(h)} hops" +
            (f" (median gain {statistics.median(x[0] for x in h):.0f} {h[0][1]})" if h else "") +
            f"; first blow after the first held row: {len(waits)} men" + (f", median {statistics.median(waits):.0f} s" if waits else "") +
            f"; after the player {len(near)}: under 300 {c['under 300']}, 300 to 1000 {c['300 to 1000']}, 1000 or more "
            f"{c['1000 or more']}, last row at full health {full}")
        say(f"      rests, from an arrival to the next ask: {len(rested[i])}" + (f", median {statistics.median(rested[i]):.1f} s, longest "
            f"{max(rested[i]):.1f}" if rested[i] else "") + f"; Hides set to fHopRest in the log: {set_for[name]}; hops a man: " +
            (f"{(len(h) + len(creep)) / len(men):.1f}" if men else "none") + (f"; hops as Creep beyond the Round's reach: {len(creep)} of "
            f"{len(as_creep)} men (median gain {statistics.median(x[0] for x in creep):.0f} units)" if creep else ""))
    if not by and not groups:
        say("   none drawn and none in the held rows")
    say(f"   goes: {sum(log['goes'] for log in logs if log)}")
    return res


def role_runs(men):
    """[(ref, role, his rows one after the other with it)]"""
    out = []
    for ref, rows in men.items():
        run = None
        for r in rows:
            k = it(r, "prole", 0)
            if k > 0 and run and run[1] == k:
                run[2].append(r)
            elif k > 0:
                run = (ref, k, [r])
                out.append(run)
            else:
                run = None
    return out


def ran(rows):
    """Seconds from the first row to the last, as the plugin counts a role's time: a stop of the game adds fFresh at most."""
    t = [fl(r, "t") for r in rows]
    return sum(min(b - a, FRESH) for a, b in zip(t, t[1:]) if b > a)


def kind_block(logs, say):
    """Block 9 (version 46); returns {(kind, source): (gangs by pattern, the shares its weights give)}."""
    on = [x[-1][0] for x in (log["bykind"] for log in logs if log) if x]
    say("9. By kind (version 46): " + (f"bByKind 1 in {on.count('1')} of {len(on)} logs" if on else "no settings line"))
    drawn = collections.defaultdict(list)
    for log in logs:
        for d in log["drawn"] if log else []:
            if d[5] == "drawn":
                w = [float(x) for x in d[6:10]]
                drawn[d[2], d[10]].append((d[4], [x / sum(w) for x in w]))
    res = {}
    for (kind, source), ds in sorted(drawn.items()):
        got = collections.Counter(p for p, _ in ds)
        want = [statistics.mean(w[i] for _, w in ds) for i in range(4)]
        res[kind, source] = (got, want)
        say(f"   {kind}, {source}: {len(ds)} gangs; " + ", ".join(
            f"{p} {got[p]} ({100 * got[p] / len(ds):.0f} %, expected {100 * x:.0f} %)" for p, x in zip(PATTERNS, want)))
    if not drawn:
        say("   no gang drawn")
    return res


def shooter_block(folders, files, logs, say, bad):
    """Block 8 (version 45) and its pass lines; returns what it counted."""
    have = [any(rows[0].get("prole") is not None for rows in men.values()) for men in files]
    res = {"read": bool(have) and all(have), "given": collections.Counter(), "ends": collections.Counter(), "shots": collections.Counter(),
           "high": []}
    if not res["read"]:
        say("8. The shooter's place: not read (a CSV without version 45's columns)")
        return res
    say("8. The shooter's place (version 45)")
    for folder, men, log in zip(folders, files, logs):
        on = [x for x in log["shooter"] if x[0] == "1" or x[2] == "1"] if log else []
        runs = role_runs(men)
        limit = float(on[-1][3]) if on else 25.0
        for ref, k, rs in runs:
            if ran(rs) > limit + 2 + EPS:
                bad.append(f"{folder}: {ref} has {ROLES.get(k, k)} from t {rs[0]['t']} to {rs[-1]['t']}, longer than {limit:g} s + 2")
            for empty, part in stretches(rs, lambda r: it(r, "wtype", -1) not in GUNS):
                if empty and length(part) > VERDICT + EPS:
                    bad.append(f"{folder}: {ref} has {ROLES.get(k, k)} from t {part[0]['t']} to {part[-1]['t']} without a gun in hand")
        if not on:
            say(f"   {folder}: bFlankPlace and bHighGround are 0")
            continue
        if on[-1][4].count("installed") != 2 or on[-1][5].strip() != "as read":
            bad.append(f"{folder}: the shooter's settings line does not name two calls installed and the setter as read")
        bad += [f"{folder}: {line}" for line in log["shooter_bad"]]
        given = collections.Counter((what, kind) for _, kind, how, what in log["given"] if how == "gets")
        not_drawn = sum(how != "gets" for _, _, how, _ in log["given"])
        shots = collections.Counter((whose, "the engine's cover" if own else got) for _, whose, own, got in log["shots"])
        places = collections.Counter(x[2] for x in log["role_places"])
        ends = collections.Counter((what, why) for _, what, _, why, *_ in log["ended"])
        res["given"] += given
        res["ends"] += ends
        res["shots"] += shots
        listed = lambda c: ", ".join(f"{': '.join(k) if isinstance(k, tuple) else k} {n}" for k, n in c.most_common()) or "none"   # noqa: E731
        say(f"   {folder}: roles given: {listed(given)}; not drawn {not_drawn}")
        say(f"   places: {listed(shots)}; then: {listed(places)}")
        say(f"   ends: {listed(ends)}")
        for name, i, unit in (("turn round the target", 4, "degrees"), ("height gained", 6, "units")):
            v = [float(x[i]) for x in log["ended"] if x[i] is not None and (i == 4 or x[1] == ROLES[2])]
            if v:
                say(f"   {name}: median {statistics.median(v):.0f} {unit}, most {max(v):.0f} ({len(v)} roles" +
                    (", high ground only)" if i == 6 else ")"))
        if log["high"]:
            c = [sum(x) for x in zip(*log["high"])]
            res["high"] = [a + b for a, b in zip(res["high"], c)] if res["high"] else c
            say(f"   high ground: {len(log['high'])} searches of {c[0]} points; too low over the target {c[1]}, too low over him {c[2]}, "
                f"too near the target {c[3]}, beyond his closing distance {c[4]}, no view {c[5]}; no height {c[6]}, near a failed "
                f"place {c[7]}, not tested {c[8]} (each point under the first test it did not pass)")
        rows = [r for _, _, rs in runs for r in rs]
        say(f"   rows with a role {len(rows)}, of these with the goal Flank {sum(it(r, 'goal') == FLANK for r in rows)}")
    return res


def report(folders, least=10, out=sys.stdout):
    say = lambda *a: print(*a, file=out)   # noqa: E731
    files, logs = [], []
    for folder in folders:
        files.append(read_rows(Path(folder) / "NVCombat_squad.csv"))
        log = Path(folder) / "NVCombat.log"
        logs.append(read_log(log) if log.is_file() else None)
    new = [any(rows[0].get("mh") is not None for rows in men.values()) for men in files]
    res = {"run": run_counts(files), "men": [], "shots": {}, "bad": [], "new": all(new) and bool(new),
           "holds": [], "unseen": [], "long": [], "hidden": [], "second": [], "items": [], "other": []}
    bad = res["bad"]

    say("1. The run (men after the player)")
    for (kind, gun), c in sorted(res["run"].items()):
        total = res["run"].get((kind, 0), {}).get("men", 0) + res["run"].get((kind, 1), {}).get("men", 0)
        if kind in NOT_PEOPLE or total < least:
            continue
        say(f"   {kind}, {'gun' if gun else 'melee'}: {c['men']} men; nearest under 300: {c['under 300']}, 300 to 1000: "
            f"{c['300 to 1000']}, 1000 or more: {c['1000 or more']}; last row at full health: {c['last row at full health']}, at "
            f"the nearest point: {c['ended at the nearest point']}, both: {c['both']}")
    if not res["new"]:
        say("A CSV without version 42's columns: the rest is not read, and no pass line is judged.")
        return res

    say("2. The hold (melee men of the rule)")
    for folder, men, log in zip(folders, files, logs):
        reasons = collections.defaultdict(collections.Counter)
        for ref, _, _, to, why, *_ in (log["changes"] if log else []):
            if to == "rush":
                reasons[ref][why.replace("he rushes: ", "")] += 1
        for ref, m in sorted(melee_men(men).items()):
            res["men"].append((folder, ref, m))
            why = ", ".join(f"{k} x{n}" for k, n in reasons[ref].most_common()) or "none in the log"
            say(f"   {ref} ({m['kind']}): held {m['sec'][1]:.1f} s in {m['holds']} holds, free {m['sec'][2]:.1f} s, rush "
                f"{m['sec'][3]:.1f} s; rushes: {why}")
    if not res["men"]:
        say("   no melee man of the rule in these rows")

    # the limits of each start's last settings line with a rule on, else the built-in values
    def limits(log):
        on = [s for s in log["settings"] if s[1] == "1" or s[4] == "1"] if log else []
        s = on[-1] if on else None
        return (float(s[2]), float(s[3]), float(s[5]), float(s[6])) if s else (1200.0, 1500.0, 2.0, 4.0)

    say("3. The far shot (rows with an attack action, by weapon type)")
    shots = collections.defaultdict(list)
    for folder, men, log in zip(folders, files, logs):
        rush, _, close, fire = limits(log)
        near_held = flee_held = 0
        other = collections.Counter()
        for ref, rows in men.items():
            was_near = was_flee = False
            for r, fresh in zip(rows, new_targets(rows)):
                d, wmax, wtype = fl(r, "tdist"), fl(r, "wmax"), it(r, "wtype")
                near = 0 <= d <= rush
                flee = it(r, "mh", 0) == 1 and it(r, "f10") == 0 and it(r, "goal") == FLEE
                flee_held += flee and was_flee
                if it(r, "mh", 0) == 1:
                    near_held += near and was_near
                    if it(r, "f10") != 0:
                        other[it(r, "f10"), ref] += 1
                was_near, was_flee = near, flee
                if it(r, "act") not in ATTACK or wtype not in TYPES or not wmax > 0 or d < 0:
                    continue
                shots[wtype].append((d, d / wmax, close, fire))
                if fl(r, "rcap") > 0 and d > 1.1 * fire * wmax and fresh > NEW_TARGET + EPS:
                    bad.append(f"{folder}: {ref} attacks at {d:.0f} units at t {r['t']}; his weapon's limit is {fire * wmax:.0f}")
        if near_held:
            bad.append(f"{folder}: {near_held} rows with mh 1 and the target within {rush:.0f} units")
        if flee_held:
            bad.append(f"{folder}: {flee_held} rows with mh 1, the verdict to fight and the goal Flee, two in a row")
        res["other"].append(other)
    res["shots"] = shots
    for wtype, v in sorted(shots.items()):
        d = [x[0] for x in v]
        say(f"   {TYPES[wtype]} ({wtype}): {len(v)} rows; distance median {statistics.median(d):.0f}, most {max(d):.0f}; within "
            f"fRangeClose {sum(x[1] <= x[2] for x in v)}, up to fRangeFire {sum(x[2] < x[1] <= x[3] for x in v)}, beyond "
            f"{sum(x[1] > x[3] for x in v)}")

    say("4. The log")
    for folder, log in zip(folders, logs):
        if log is None:
            bad.append(f"{folder}: no NVCombat.log")
            continue
        cover = [d for _, d in log["hides"] if d is not None]
        _, cover_max, _, _ = limits(log)
        on = [g for g in log["ground"] if g[0] == "1"]
        cover_max = float(on[-1][1]) if on else cover_max           # version 44: fGroundMax stands in its place
        changes = collections.Counter(f"{c[2]} -> {c[3]}" for c in log["changes"])
        stands = sum(w == "where he stands" for _, _, w in log["places"])
        hidden = len(log["hides"]) - len(cover) - stands
        say(f"   {folder}: hide places {len(log['hides'])}: cover {len(cover)}, where he stands {stands}" +
            (f", hidden ground {hidden}" if hidden else "") + "; "
            f"state changes: " + (", ".join(f"{k} {n}" for k, n in changes.most_common()) or "none"))
        for line in log["exit"]:
            say("   " + line)
        if any(d > cover_max + 1 for d in cover):
            bad.append(f"{folder}: a hide place farther than {cover_max:.0f} units")
        if not any(s[0] in TACTICS and s[7].count("installed") == 4 for s in log["settings"]):
            bad.append(f"{folder}: no settings line of version 42 to 50 with four calls installed")
        if any(s[0] in TACTICS[1:] for s in log["settings"]) and not any(
                c[4].count("installed") == 3 if c[3] == "1" else True for c in log["closed"][-1:]):
            bad.append(f"{folder}: version 43's last line of the hold closed is missing, or has not three grenade calls installed")
        if log["faults"]:
            bad.append(f"{folder}: {log['faults']} lines with SQUAD FAULT")
    say("5. The hold's rows (version 43's pass lines) and ActivateCombatItem")
    for folder, men, log in zip(folders, files, logs):
        if log:
            rows, held = broken_holds(men, log, limits(log)[0])
            res["holds"] += rows
            grenade = sum(it(r, "goal") == KILL and ATTACK_GRENADE in (r.get("proc1"), r.get("proc2"))
                          for ref in {c[0] for c in log["changes"]} for r in men.get(ref, []))
            other = res["other"][len(res["items"])]
            say(f"   {folder}: held rows whose verdict is not to fight (f10 not 0): " + (", ".join(
                f"{VERDICTS.get(k, k)} {sum(n for (v, _), n in other.items() if v == k)} ("
                + ", ".join(f"{ref} {n}" for (v, ref), n in sorted(other.items()) if v == k) + ")"
                for k in sorted({v for v, _ in other})) or "none"))
            say(f"   {folder}: {held} held lines, {len(rows)} rows that break the hold; KillTarget rows with a grenade procedure "
                f"of the men with a line: {grenade}")
            bad += [f"{folder}: {ref} has KillTarget with {procs} at t {t} while held" for ref, t, procs in rows]
            closed = log["closed"][-1] if log["closed"] else None
            if closed and closed[1] == "1" and any(rows[0].get("tlook") is not None for rows in men.values()):
                window = float(closed[2])
                runs, (longs, hidden) = unseen_holds(men, window), long_holds(men, window)
                res["unseen"] += runs
                res["long"] += longs
                res["hidden"] += hidden
                second = second_verdict(log)
                res["second"] += sorted(second)
                n = collections.Counter()
                for r in runs:
                    n[r[4]] += r[3]
                say(f"   held without a line of sight in {window:g} s: {n['one verdict']} rows in runs of one verdict, {n['waits']} "
                    f"wait rows, {n['held']} rows in longer runs; holds longer than {window + VERDICT:g} s: "
                    f"{sum(h[3] for h in longs)} in sight, {sum(not h[3] for h in longs)} by the direction alone, {len(hidden)} hidden")
                for k, what in (("hidden", "out of sight at their places (mhw 14)"), ("ambush", "in ambush (mhw 12)")):
                    part = [r for r in runs if r[4] == k]
                    longest = max((float(r[2]) - float(r[1]) for r in part), default=0.0)
                    say(f"   rows {what} without a line of sight: {n[k]} of {len({r[0] for r in part})} men, longest {longest:.1f} s")
                say(f"   freed by reason 11 at the verdict after the held line (held by the direction alone, never seen): {len(second)} men" +
                    (f" ({', '.join(sorted(second))})" if second else ""))
                for ref, a, b in hidden:
                    say(f"      {ref}: held t {a} to {b}, hidden")
                for ref, a, b, k, why in runs:
                    if why == "held":
                        bad.append(f"{folder}: {ref} is held without a line of sight from t {a} to {b} ({k} rows)")
                    else:
                        say(f"      {ref}: {why}, t {a} to {b} ({k} rows)")
                for ref, a, b, seen, judged in longs:
                    if judged and not seen:
                        bad.append(f"{folder}: {ref} is held by the direction alone from t {a} to {b}")
                    else:
                        say(f"      {ref}: held t {a} to {b}, " + ("in sight" if seen else "by the direction alone, not judged "
                            f"(another target, or {ASKED:.0f} units or more)"))
            else:
                say("   the line of sight is not judged: bHoldSight is 0 or version 43's columns are missing")
        states, falls = item_goal(men)
        res["items"].append((states, falls))
        say(f"   ActivateCombatItem rows: " + (", ".join(f"{STATE.get(s, s)} {n}" for s, n in states.most_common()) or "none")
            + "; nearer while held with it: " + (", ".join(
                f"{ref} {d:.0f} units" + ("" if own is None else f" ({own:.0f} by his own way)")
                for ref, (d, own) in sorted(falls.items())) or "nobody"))
    res["ground"] = ground_blocks(folders, files, logs, limits, say, bad)
    res["shooter"] = shooter_block(folders, files, logs, say, bad)
    res["bykind"] = kind_block(logs, say)
    res["far"] = far_block(files, logs, limits, say)
    for b in bad[:20]:
        say("NOT PASSED: " + b)
    if len(bad) > 20:
        say(f"... and {len(bad) - 20} more")
    say("PASS" if not bad else f"not passed ({len(bad)})")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--min", type=int, default=10)
    a = ap.parse_args()
    return 1 if report(a.folders, a.min)["bad"] else 0


if __name__ == "__main__":
    sys.exit(main())
