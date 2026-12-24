"""Test of tools/f13_play.py: made-up rows and log lines in the plugin's form (versions 43 to 50), the first runs of
versions 42 and 43, and the plays of versions 40 and 41, whose CSVs lack the new columns (skipped when they are not on this disk).

    python tools/test_f13_play.py
"""
import io
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f13_play as fp  # noqa: E402

FAILS, SKIPPED = [], []
MAIN = (HERE.parent / "plugin" / "src" / "main.cpp").read_text(encoding="ascii")
HEAD = MAIN[MAIN.index('"t,frame,'):]
HEAD = "".join(re.findall(r'"([^"]*)"', HEAD[:HEAD.index(", file);")])).replace("\\n", "")
COLS = HEAD.split(",")


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def row(t, ref, **kw):
    r = dict.fromkeys(COLS, "0")
    r.update(t=f"{t:.3f}", ref=ref, fkind="fiend", gun="0", fh="1", fled="-1.00", tref="00000014", tdist="3000.0", dist="3000.0",
             wtype="1", wmax="128", act="-1", proc1="00000000", proc2="00000000", goal="15", tlook="-1.00", tsee="-1.00", pat="-1", gdist="-1.0", ghid="-1",
             fpdist="-1.0")
    r.update({k: str(v) for k, v in kw.items()})
    return ",".join(r[c] for c in COLS) + "\n"


CALLS = ("the calls: the melee attack's cost installed, the hand to hand attack's cost installed, the range at firing "
         "installed, the range at closing in installed")
SETTINGS = ("[    1.000] settings: tactics (version 43): bMeleeHold 1 (fMeleeRush 1200 units, a hold from 1800; fMeleeView 50 "
            "degrees, fMeleeLookAway 2.0 s, fMeleeHoldTime 40 s times 0.5 + J, fMeleeJoin 3000, fMeleeFireCover 2000, "
            "fMeleeCoverMax 1500), bRange 1 (fRangeClose 2.00, fRangeFire 4.00 times the weapon's range), bLog 1; " + CALLS)
CLOSED = ("[    1.000] settings: tactics, the hold closed (version 43): bHoldSight 1 (fHoldSightTime 3.0 s), bHoldThrown 1; the "
          "calls: the grenade attack's cost installed, the grenade attack that flushes a target's cost installed, the move with "
          "a grenade attack's cost installed")
LOG = [SETTINGS, CLOSED,
       "[   10.000] tactics melee: FF000A01 (fiend) at frame 5: none -> held: the gun points at him; his target 00000014, 3000 "
       "units; held 0.0 s of 28.0",
       "[   10.100] tactics hide place: FF000A01 at frame 6: the engine's answer cover; he gets the engine's cover, 900 units "
       "from him; his target is 3000 units from him",
       "[   11.000] tactics hide place: FF000A01 at frame 9: the engine's answer cover; he gets where he stands (the cover is "
       "1712 units from him, fMeleeCoverMax 1500); his target is 3000 units from him",
       "[   14.000] tactics melee: FF000A01 (fiend) at frame 9: held -> rush: he rushes: the target is near; his target "
       "00000014, 1100 units; held 4.0 s of 28.0",
       "[   90.000] tactics: 3 blows refused, 2 hide places given, 5 ranges cut; 0 squad faults"]
ROWS = [row(10, "FF000A01", mh=1, mhw=8), row(12, "FF000A01", mh=1, mhw=8), row(14, "FF000A01", mh=3, mhw=2, tdist=1100, dist=1100),
        row(15, "FF000A01", mh=3, mhw=5, tdist=200, dist=200),
        row(10, "FF000A02", gun=1, wtype=3, wmax=768, tdist=5000, dist=5000, rcap=3072),
        row(12, "FF000A02", gun=1, wtype=3, wmax=768, tdist=3300, dist=3300, act=2, rcap=3072),
        row(13, "FF000A02", gun=1, wtype=3, wmax=768, tdist=1500, dist=1500, act=3, rcap=3072, fh=0.5),
        row(10, "FF000A03", tref="00F00001", dist=100)]


def run(rows, log):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "NVCombat_squad.csv").write_text(HEAD + "\n" + "".join(rows), encoding="utf-8")
        (Path(tmp) / "NVCombat.log").write_text("\n".join(log) + "\n", encoding="utf-8")
        r = fp.report([tmp], least=1, out=out)
    r["text"] = out.getvalue()
    return r


def half(t0, n, **kw):
    """n rows of a held man, 0.5 s apart."""
    return [row(t0 + 0.5 * k, "FF000A01", **{"mh": 1, "mhw": 8, **kw}) for k in range(n)]


def main():
    check("the plugin's header has 73 columns, the last seventeen version 42's to 45's", len(COLS) == 73 and
          COLS[56:] == ["tref", "tdist", "wtype", "wmax", "act", "mh", "mhw", "rcap", "tlook", "tsee", "pat", "gsrc", "gdist", "ghid",
                       "prole", "fpsrc", "fpdist"])
    r = run(ROWS, LOG)
    melee, gun = r["run"]["fiend", 0], r["run"]["fiend", 1]
    check("the run: the target's column decides (a man after somebody else is left out)", melee["men"] == 1 and
          melee["under 300"] == 1 and melee["both"] == 1 and gun["men"] == 1 and gun["last row at full health"] == 0)
    m = r["men"][0][2]
    check("the hold: 4 s held in one hold, 1 s in a rush", len(r["men"]) == 1 and m["sec"][1] == 4.0 and m["sec"][3] == 1.0 and
          m["holds"] == 1 and "the target is near x1" in r["text"])
    check("the far shot: two attack rows of a pistol, one beyond the limit but within 1.1 times it", len(r["shots"][3]) == 2 and
          "beyond 1" in r["text"])
    check("the hide places: one cover, one where he stands", "hide places 2: cover 1, where he stands 1" in r["text"])
    check("all pass lines hold", not r["bad"] and r["text"].rstrip().endswith("PASS"))
    for name, rows, log, what in (
            ("an attack beyond 1.1 times the limit", ROWS + [row(20, "FF000A02", gun=1, wtype=3, wmax=768, tdist=3400, act=2, rcap=3072)],
             LOG, "attacks at 3400"),
            ("a held row within fMeleeRush", ROWS + [row(20, "FF000A01", mh=1, tdist=1200)], LOG, "within 1200 units"),
            ("two held rows one after the other, the verdict to fight and the goal Flee", ROWS + half(20, 2, goal=2, fled="0.00"), LOG,
             "1 rows with mh 1, the verdict to fight and the goal Flee, two in a row"),
            ("the hold: KillTarget with Move at 1,300 units", ROWS + [row(12.5, "FF000A01", mh=1, goal=14, proc1=fp.MOVE, tdist=1300)],
             LOG, "KillTarget with Move at t 12.500"),
            ("the hold: the same without a distance", ROWS + [row(12.5, "FF000A01", mh=1, goal=14, proc1=fp.MOVE, tdist=-1)],
             LOG, "KillTarget with Move at t 12.500"),
            ("cover too far away", ROWS, LOG + [LOG[3].replace("900", "1700")], "a hide place farther"),
            ("a call not installed", ROWS, [SETTINGS.replace("closing in installed", "closing in FAILED (left alone)")] + LOG[1:],
             "four calls installed"),
            ("a grenade call not installed", ROWS, [SETTINGS, CLOSED.replace("a grenade attack's cost installed", "a grenade attack's "
             "cost FAILED (left alone)")] + LOG[2:], "three grenade calls"),
            ("the hold: KillTarget with Move 2.5 s after the held line", ROWS + [row(12.5, "FF000A01", mh=1, goal=14,
             proc1=fp.MOVE)], LOG, "KillTarget with Move at t 12.500"),
            ("the hold: KillTarget with the grenade attack as the second procedure", ROWS + [row(13.9, "FF000A01", mh=1, goal=14,
             proc2=fp.ATTACK_GRENADE)], LOG, "KillTarget with AttackGrenade at t 13.900"),
            ("the sight: five unseen rows over 2 s", half(20, 5, tlook=0.2), LOG, "from t 20.000 to 22.000 (5 rows)"),
            ("the sight: a hold of 5 s without a sight row, the player 3,000 units away", half(20, 11), LOG,
             "by the direction alone from t 20.000 to 25.000"),
            ("a squad fault", ROWS, LOG + ["[   50.000] SQUAD FAULT 1 in the weapon's range: exception 0xC0000005"], "SQUAD FAULT")):
        r = run(rows, log)
        check("not passed: " + name, len(r["bad"]) == 1 and what in r["bad"][0])
    r = run(ROWS + [row(20, "FF000A02", gun=1, wtype=3, wmax=768, tdist=9000, act=2, rcap=0)], LOG)
    check("an attack of a man the range rule did not take is no failure", not r["bad"])
    # after the second long play: the hold's line within fMeleeRush, and held men who flee
    none = "held rows whose verdict is not to fight (f10 not 0): none"
    r = run([row(12, "FF000A01", mh=1), row(12.5, "FF000A01", mh=1, goal=14, proc1=fp.MOVE, tdist=1100)], LOG)
    check("the hold: KillTarget with Move at 1,100 units, within fMeleeRush, is no failure", not r["bad"] and not r["holds"])
    r = run(ROWS + half(20, 1, goal=2, fled="0.00"), LOG)
    check("one held row with the verdict to fight and the goal Flee is one verdict old", not r["bad"] and none in r["text"])
    for verdict, name in ((1, "give way"), (3, "an escape")):
        r = run(ROWS + half(20, 5, goal=2, fled="0.00", f10=verdict), LOG)
        check(f"five held rows with the goal Flee and f10 {verdict} are printed and not judged", not r["bad"] and
              f"(f10 not 0): {name} 5 (FF000A01 5)" in r["text"])
    r = run(ROWS + half(20, 5, fled="500.00"), LOG)
    check("held rows of a man who fled 500 s ago and hides now are no failure", not r["bad"] and none in r["text"])
    # version 50: an attack that can still be the old target's, and a held row one verdict old
    gun = lambda t, target, d, act=2: row(t, "FF000A02", gun=1, wtype=3, wmax=768, tref=target, tdist=d, act=act, rcap=3072)   # noqa: E731
    r = run(ROWS + [gun(20, "00F00001", 2500), gun(20.5, "00000014", 3700), gun(22.5, "00000014", 3450)], LOG)
    check("version 50: attacks beyond the limit 0 and 2.0 s after the first row with a new target are not held against the line", not r["bad"])
    r = run(ROWS + [gun(20, "00F00001", 2500), gun(20.5, "00000014", 3700), gun(23, "00000014", 3450)], LOG)
    check("version 50: one 2.5 s after it is", len(r["bad"]) == 1 and "attacks at 3450 units at t 23.000" in r["bad"][0])
    r = run([gun(20, "00000014", 3700)], LOG)
    check("version 50: so is one in his first row, with no target before", len(r["bad"]) == 1 and "attacks at 3700" in r["bad"][0])
    r = run([gun(20, "00F00001", 2500), gun(20.5, "00000000", -1, -1), gun(30, "00F00001", 3700)], LOG)
    check("version 50: the same target again after rows without one is no new target", len(r["bad"]) == 1 and "attacks at 3700" in r["bad"][0])
    r = run(half(20, 3) + [row(21.5, "FF000A01", mh=1, mhw=8, tdist=1117), row(22, "FF000A01", mh=3, mhw=2, tdist=1050)], LOG)
    check("version 50: one held row within fMeleeRush after rows outside it is one verdict old", not r["bad"])
    r = run(half(20, 3) + [row(21.5, "FF000A01", mh=1, mhw=8, tdist=1117), row(22, "FF000A01", mh=1, mhw=8, tdist=1050)], LOG)
    check("version 50: two one after the other are not", len(r["bad"]) == 1 and "1 rows with mh 1" in r["bad"][0])
    fine = [row(11.9, "FF000A01", mh=1, goal=14, proc1=fp.MOVE),                    # within 2 s of the line
            row(12.5, "FF000A01", mh=1, goal=14, proc1="01091514"),                 # EngageTarget is not named
            row(12.6, "FF000A01", mh=1, goal=15, proc1=fp.MOVE),                    # he goes to hide
            row(13.1, "FF000A01", mh=1, mhw=8, tlook=3.2, tsee=9.0),                # no row in the window
            row(14.0, "FF000A01", mh=3, mhw=2, goal=14, proc1=fp.MOVE)]             # after his next line
    r = run(fine, LOG)
    check("rows that break neither the hold's nor the sight's line", not r["bad"] and not r["holds"] and not r["unseen"])

    def sight(name, rows, runs, longs=()):
        """runs: (rows, class) of each run and wait; longs: (in sight, judged by ii) of each long hold; nothing fails."""
        r = run(rows, LOG)
        check("the sight, passed: " + name, not r["bad"] and [u[3:] for u in r["unseen"]] == list(runs) and
              [h[3:] for h in r["long"]] == list(longs))
        return r["text"]
    sight("two unseen rows, never seen", half(20, 2, tlook=0.2), [(2, "one verdict")])
    sight("two unseen rows after a stop of the game", half(20, 2, tlook=0.2, tsee=9), [(2, "one verdict")])
    sight("four unseen rows over 1.5 s", half(20.1, 4, tlook=0.2), [(4, "one verdict")])
    sight("unseen rows on both sides of a gap of 5 s", half(20, 3, tlook=0.2) + half(26, 3, tlook=0.2), [(3, "one verdict")] * 2)
    sight("a seen row between two runs", half(20, 3, tlook=0.2) + half(21.5, 1, tlook=0.2, tsee=1) + half(22, 3, tlook=0.2),
          [(3, "one verdict")] * 2)
    sight("one row with the last line of sight 3.4 s ago", half(20, 1, tlook=0.2, tsee=3.4), [(1, "one verdict")])
    text = sight("wait rows over 3 s", half(20, 7, mhw=9, tlook=0.2, tsee=5), [(7, "waits")])
    check("the output's line counts the wait rows", "0 rows in runs of one verdict, 7 wait rows, 0 rows in longer runs; holds "
          "longer than 4.5 s: 0 in sight, 0 by the direction alone" in text)
    sight("a hold of 5 s without a sight row, another man as the target", half(20, 11, tref="00F00001"), [], [(False, False)])
    text = sight("a hold of 5 s without a sight row, the player 8,100 units away", half(20, 11, tdist=8100), [], [(False, False)])
    check("the output names the hold that is not judged", "0 in sight, 1 by the direction alone" in text and
          "held t 20.000 to 25.000, by the direction alone, not judged" in text)
    sight("a hold of 5 s with one row in sight", half(20, 5) + half(22.5, 1, tlook=0.2, tsee=1) + half(23, 5), [], [(True, True)])
    sight("a hold of 4 s is not long", half(20, 9), [])
    # version 48: he is hidden at his place (mhw 14) or in ambush (mhw 12)
    text = sight("version 48: rows with mhw 14 over 5 s", half(20, 11, mhw=14, tlook=0.2, tsee=5), [(11, "hidden")])
    check("the output counts the hidden rows and the hidden long hold", "0 in sight, 0 by the direction alone, 1 hidden" in text and
          "rows out of sight at their places (mhw 14) without a line of sight: 11 of 1 men, longest 5.0 s" in text and
          "held t 20.000 to 25.000, hidden" in text)
    text = sight("version 48: rows with mhw 12 over 5 s", half(20, 11, mhw=12, tlook=0.2, tdist=2400), [(11, "ambush")])
    check("the output counts the ambush rows", "rows in ambush (mhw 12) without a line of sight: 11 of 1 men, longest 5.0 s" in text)
    sight("version 48: a hidden man's hold after a stop of the game", half(20, 3, tlook=0.2, tsee=1) + half(26, 11, mhw=14, tlook=0.2),
          [(11, "hidden")])
    for name, rows, what in (("rows with mhw 8 at a place of the ground over 2 s", half(20, 5, gsrc=3, tlook=0.2), "without a line of sight"),
                             ("a hold of 5 s with mhw 8 and no sight row", half(20, 11, gsrc=3), "by the direction alone")):
        r = run(rows, LOG)
        check("version 48, not passed: " + name, len(r["bad"]) == 1 and what in r["bad"][0] and not r["hidden"])
    # version 50: reason 15 is a row in sight
    sight("version 50: rows with mhw 15 and a line of sight over 5 s", half(20, 11, mhw=15, tlook=0.2, tsee=1), [], [(True, True)])
    sight("version 50: rows with mhw 15 whose last line of sight is one verdict too old", half(20, 1, mhw=15, tlook=0.2, tsee=3.4),
          [(1, "one verdict")])
    for name, kw in (("a line of sight 9 s ago", {"tlook": 0.2, "tsee": 9}), ("no sight row at all", {})):
        r = run(half(20, 5, mhw=15, **kw), LOG)
        check(f"version 50, not passed: rows with mhw 15 over 2 s, {name}", len(r["bad"]) == 1 and "without a line of sight from t 20.000 to "
              "22.000 (5 rows)" in r["bad"][0])
    r = run([row(13, "FF000A01", mh=1, mhw=8, tlook=0.2, tsee=9)], [SETTINGS, CLOSED.replace("bHoldSight 1", "bHoldSight 0")] + LOG[2:])
    check("the sight's line is not judged with bHoldSight 0", not r["bad"] and "not judged" in r["text"])
    items = [row(20 + k, "FF000A01", mh=s, goal=4, tdist=d, x=1000 - 25 * k) for k, (s, d) in enumerate(
        [(1, 4000), (1, 4300), (1, 3900), (1, 4100), (2, 2000), (1, 1900), (1, 1850)])]
    r = run(items, LOG)
    check("ActivateCombatItem: rows by state, and the largest fall in one held stretch (4300 to 3900), 25 of it his own way", r["items"][0][0] ==
          {1: 6, 2: 1} and r["items"][0][1] == {"FF000A01": (400.0, 25.0)})

    r = run(ROWS, LOG)
    check("bGround 0: the ground's block says so", "bGround is 0" in r["text"] and r["ground"]["read"] and not r["bad"])
    who = "[   20.000] tactics ground: FF000A01 at frame 7: "
    tried = "a search for a {}: tried 1 of his unseen places, 0 of his comrades', 9 ring points; {} view tests: "
    ground = [LOG[0].replace("version 43", "version 44"), CLOSED,
              "[    1.000] settings: tactics, the ground (version 44): bGround 1 (fGroundMax 1500, iGroundSources 7, iGroundRays 24, "
              "fGroundHead 75), bPatterns 1 (fHopRest 4.0 s, fHopMax 900, fHopGain 250, fSideGain 15 degrees, fWaitNear 2500, "
              "iDebugPattern -1); the engine's functions: the view test as read, the terrain's height as read, the cover search as "
              "read; a ring point's height: the terrain function, for a loaded cell with its land"] + LOG[2:] + [
        "[   20.000] tactics pattern: group 0A0B0C0D, first man FF000A01 (fiend) at frame 7, target 00000014: Creep (drawn; the draw "
        "0.500 against Run 0.80, Creep 0.60, Round 0.45, Wait 0.50, from the formula at J 0.20)",
        who + tried.format("first place", 10) + "he gets a ring point, 750 units from him, 3750 from his target",
        who + "a ring point: taken, his plan hides him; 0.6 s after it was given, he is 500 units from it",
        who + "a ring point: arrived; 3.0 s after it was given, he is 100 units from it",
        who + tried.format("Creep hop", 4) + "he gets his unseen place, 450 units from him, 3300 from his target",
        "[   20.000] tactics hop: FF000A01 at frame 7 (Creep): from (0, 3750, 10) to (0, 3300, 10), gain 450 units nearer to his target",
        who + tried.format("Creep hop", 9) + "no such place, he stays",
        who + tried.format("first place", 24).replace("tests", "tests (the budget is used up)") + "nothing hidden within fGroundMax "
        "1500, he stays where he stands",
        who + "his unseen place: seen by his target, it ends; 9.0 s after it was given, he is 0 units from it",
        "[   20.100] tactics hide place: FF000A01 at frame 8: the engine's answer ally; he gets a ring point, 750 units from him; his "
        "target is 3000 units from him"]
    held = half(20, 9, pat=1, gsrc=3, tlook=0.2, tsee=1) + [row(24.5, "FF000A01", mh=3, mhw=2, act=3, tdist=100, dist=100, pat=1)]
    r = run(held, ground)
    g = r["ground"]
    check("the ground: four searches, what they found, the changes, the sight's share", not r["bad"] and g["sources"] == {
        "a ring point": 1, "his unseen place": 1, "nothing": 2} and g["changes"] == {"taken": 1, "arrived": 1, "seen": 1} and
        "view tests a search: median 9.5, most 24" in r["text"] and "had a line of sight in 9 (100 %)" in r["text"] and
        "HideFromTarget 9" in r["text"] and "hidden ground 1" in r["text"])
    c = g["patterns"]["Creep"]
    check("the patterns: one Creep gang, its man, 4.5 s held, the hop, the first blow", list(g["patterns"]) == ["Creep"] and
          (c["gangs"], c["men"], c["held"], c["blows"], c["near"]["under 300"]) == (1, 1, 4.5, [4.5], 1) and
          "1 hops (median gain 450 units)" in r["text"])
    ambush = lambda n, d: half(30, n, pat=3, mhw=12, tdist=d)   # noqa: E731
    check("the ambush in its band, and one verdict outside it, are no failure", not run(ambush(9, 2400), ground)["bad"] and
          not run(ambush(4, 2600), ground)["bad"])
    for name, rows, log, what in (
            ("a first place beyond fGroundMax", held, ground + [ground[-9].replace("750 units", "1600 units")], "the limit is 1500"),
            ("a hop beyond fHopMax", held, ground + [ground[-6].replace("450 units", "950 units")], "the limit is 900"),
            ("a hop that ends inside fMeleeRush", held, ground + [ground[-6].replace("3300 from", "1100 from")], "within fMeleeRush 1200"),
            ("an ambush beyond fWaitNear", ambush(5, 2600), ground, "outside the band"),
            ("an ambush at 1,700", ambush(5, 1700), ground, "outside the band"),
            ("a function not as read", held, [x.replace("the terrain's height as read", "the terrain's height NOT as read (not called)")
                                              for x in ground], "three functions as read"),
            ("a ground fault", held, ground + ["[   50.000] GROUND FAULT 1 in the view test: exception 0xC0000005 at frame 9"],
             "GROUND FAULT")):
        r = run(rows, log)
        check("not passed: " + name, len(r["bad"]) == 1 and what in r["bad"][0])

    check("bFlankPlace and bHighGround 0: the shooter's block says so", "bFlankPlace and bHighGround are 0" in run(ROWS, LOG)["text"])
    role = "[   30.000] tactics role: FF000A02 "
    asks = "[   30.000] tactics flank place: FF000A02 at frame 7 ({}): the engine's answer {}; {} points tested, {} view tests"
    flank, high = fp.ROLES[1], fp.ROLES[2]
    shooter = [x.replace("version 44", "version 45") if "bMeleeHold" in x else x for x in ground] + [
        "[    1.000] settings: tactics, the shooter's place (version 45): bFlankPlace 1, bFlankShort 1 (fShortGun 1024), bHighGround 1 "
        "(fLongGun 1500, fHighMin 150, fHighWalk 1500), fRoleTime 25 s, bDebugRoles 0; the calls: the cover search in "
        "FindCombatLocation installed, the role in the planner's world state installed; the world state's setter as read",
        role + f"(fiend) at frame 7: gets {flank}: weapon 0000434F (type 3, record maximum 768), 3000 units from his target 00000014; "
        "the draw 0.120 against 0.80, from the formula at J 1.00",
        role + f"(raider) at frame 7: not drawn in this fight, {high}: weapon 00121148 (type 5, record maximum 3548), 3000 units from "
        "his target 00000014; the draw 0.920 against 0.80, from the formula at J 1.00",
        asks.format(flank, "none; he gets a side point, turned 70 degrees, 1229 units from his target, 2826 from him", 1, 1),
        asks.format("the engine's flank role", "none; he gets nothing", 6, 6),
        asks.format(flank, "a cover; he keeps it, 1204 units from his target, 2377 from him", 0, 0),
        role + f"at frame 7: {flank}: the place is taken, his plan is Flank, 0.6 s after it was given; he is 3384 units from it",
        role + f"at frame 7: {flank} ends after 9.0 s: he is at his place; turned 68 degrees round his target, now 1300 units from it; "
        "10 units higher than at the start",
        role + f"at frame 7: {high} ends after 12.0 s: the rule does not take him now (his verdict, or no target in his space); 160 units "
        "higher than at the start",
        role + f"at frame 7: {high} ends after 0.0 s: no high ground with a view"]
    armed = lambda t0, n, **kw: [row(t0 + 0.5 * k, "FF000A02", **{"gun": 1, "wtype": 3, "wmax": 768, "prole": 1, "goal": 11, **kw})   # noqa: E731
                                 for k in range(n)]
    r = run(held + armed(30, 19), shooter)
    g = r["shooter"]
    check("the shooter's place: the roles, what the asks got, the ends, the turn and the height", not r["bad"] and g["read"] and
          g["given"] == {(flank, "fiend"): 1} and g["shots"] == {(flank, "a side point"): 1, (flank, "the engine's cover"): 1,
                                                                ("the engine's flank role", "nothing"): 1} and
          sum(g["ends"].values()) == 3 and g["ends"][flank, "he is at his place"] == 1 and "not drawn 1" in r["text"] and
          "then: taken 1" in r["text"] and "turn round the target: median 68 degrees" in r["text"] and
          "height gained: median 160 units" in r["text"] and "rows with a role 19, of these with the goal Flank 19" in r["text"])
    check("a role of 27 s, a stop of the game within one, and one verdict without a gun, are no failure", not run(armed(30, 55), shooter)[
        "bad"] and not run(armed(30, 40) + armed(100, 10), shooter)["bad"] and not run(armed(30, 4) + armed(32, 4, wtype=1), shooter)["bad"])
    for name, rows, log, what in (
            ("a role of 27.5 s", armed(30, 56), shooter, "longer than 25 s + 2"),
            ("a role of 2 s on a man with a knife", armed(30, 5, wtype=1), shooter, "without a gun in hand"),
            ("a call of the shooter's place not installed", held, [x.replace("FindCombatLocation installed", "FindCombatLocation FAILED "
             "(left alone)") for x in shooter], "two calls installed"),
            ("the setter not as read", held, [x.replace("setter as read", "setter NOT as read (not called)") for x in shooter],
             "the setter as read"),
            ("a shooter fault", held, shooter + ["[   50.000] SHOOTER FAULT 1 in the view test: exception 0xC0000005 at frame 9"],
             "SHOOTER FAULT")):
        r = run(rows, log)
        check("not passed: " + name, len(r["bad"]) == 1 and what in r["bad"][0])

    pattern = ("[   20.000] tactics pattern: group 0A0B0C0D, first man FF000A01 ({}) at frame 7, target 00000014: {} ({}; the draw 0.500 "
               "against Run {}, Creep {}, Round {}, Wait {}, from {})")
    table = ("25.00", "20.00", "20.00", "35.00", "the table, J 0.20")
    new = [x.replace("version 45", "version 46") if "bMeleeHold" in x else x for x in shooter] + [
        "[    1.000] settings: tactics, by kind (version 46): bByKind 1 (the patterns' weights, the roles' chances and the patience from "
        "NVCombat_F10.txt); the table has them for 29 of 94 kinds",
        pattern.format("viper", "Wait", "drawn", *table), pattern.format("viper", "Run", "drawn", *table),
        pattern.format("viper", "Creep", "iDebugPattern", *table),
        role + f"(viper) at frame 7: gets {flank}: weapon 0000434F (type 3, record maximum 768), 3000 units from his target 00000014; "
        "the draw 0.120 against 0.50, from the table, J 0.20"]
    r = run(held + armed(30, 19), new)
    g = r["bykind"]
    check("by kind: version 46's log passes; two Vipers' gangs by the table, the Fiends' by the formula, none under iDebugPattern", not r["bad"] and
          set(g) == {("viper", "table"), ("fiend", "formula")} and g["viper", "table"][0] == {"Wait": 1, "Run": 1} and
          [round(x, 2) for x in g["viper", "table"][1]] == [0.25, 0.2, 0.2, 0.35] and "bByKind 1 in 1 of 1 logs" in r["text"] and
          "viper, table: 2 gangs; Run 1 (50 %, expected 25 %)" in r["text"] and r["shooter"]["given"][flank, "viper"] == 1)
    check("version 47's log passes", not run(held + armed(30, 19), [x.replace("tactics (version 46)", "tactics (version 47)") for x in
          new])["bad"])
    hops = [x.replace("tactics (version 46)", "tactics (version 48)") for x in new] + [
        "[    1.000] settings: tactics, the hops (version 48): bHops 1 (the Hide of a man who hops lasts fHopRest 4.0 s and gives its "
        "place up; a Round man hops as Creep beyond 2710 units); the slot of the Hide action's execute function installed, the function "
        "as read",
        "[   40.000] tactics melee: FF000B01 (fiend) at frame 5: none -> held: the gun points at him; his target 00000014, 3000 "
        "units; held 0.0 s of 28.0",
        "[   40.500] tactics melee: FF000B01 (fiend) at frame 9: held -> free: the target cannot see him, he moves on; his target "
        "00000014, 3000 units; held 0.5 s of 28.0; no line of sight noted",
        "[   41.000] tactics rest: FF000B02 at frame 7 (Round), 3000 units from his target: his Hide lasts 4.0 s (the engine's 60) and "
        "gives its place up at the end",
        "[   42.000] tactics ground: FF000B02 at frame 7: a ring point: arrived; 3.0 s after it was given, he is 100 units from it",
        "[   45.900] tactics ground: FF000B02 at frame 7: " + tried.format("Creep hop", 4) + "he gets a ring point, 450 units from "
        "him, 2850 from his target",
        "[   45.900] tactics hop: FF000B02 at frame 7 (Round, beyond its reach): from (0, 3300, 10) to (0, 2850, 10), gain 450 units "
        "nearer to his target"]
    laid = held + armed(30, 19) + [row(41 + 0.5 * k, "FF000B02", mh=1, mhw=14, pat=2, gsrc=3, tlook=0.2, tsee=5) for k in range(4)]
    r = run(laid, hops)
    round48 = r["ground"]["patterns"]["Round"]
    check("version 48's log passes: a rest of 3.9 s, a Round man's hop as Creep, a man freed at his second verdict", not r["bad"] and
          [round(x, 1) for x in round48["rests"]] == [3.9] and round48["hops"] == 1 and r["ground"]["round_creep"] == {(0, "FF000B02")} and
          r["second"] == ["FF000B01"] and "hops as Creep beyond the Round's reach: 1 of 1 men" in r["text"] and
          "Hides set to fHopRest in the log: 1; hops a man: 1.0" in r["text"])
    for name, log, what in (
            ("the slot not written", [x.replace("function installed", "function NOT written (left alone)") for x in hops], "the slot installed"),
            ("a hop fault", hops + ["[   50.000] HOP FAULT 1 in the Hide's rest: exception 0xC0000005 at frame 9"], "HOP FAULT")):
        r = run(laid, log)
        check("version 48, not passed: " + name, len(r["bad"]) == 1 and what in r["bad"][0])
    fifty = [x.replace("tactics (version 48)", "tactics (version 50)") for x in hops] + [
        "[    1.000] settings: tactics, the hold by sight (version 50): bHoldSeen 1 (a man whose gang creeps, goes round or waits is held "
        "once his target, gun drawn, has had a line of sight on him in fHoldSightTime 3.0 s), fFlankFar 3500 units"] + [
        asks.format(high, "none; he gets nothing", n, n) + f"; high ground, of 24 points: {a} too low over his target, 3 too low over him, 1 "
        f"nearer to the target than 1500, 0 beyond his closing distance 7096, {n} without a view; 2 without a height, 0 near a failed place, 0 "
        "not tested" for n, a in ((0, 18), (4, 14))]
    rows = laid + half(60, 4, mhw=15, pat=1, tlook=0.2, tsee=1) + [row(62, "FF000A01", mh=2, mhw=10, pat=1), row(62.5, "FF000A01", mh=1,
        mhw=8, tref="00F00001"), row(63, "FF000A01", mh=3, mhw=2, tdist=1700)]
    r = run(rows, fifty)
    far = r["far"]
    check("version 50's log passes; the far rows by reason, without another target's and those within 1,800 units, beside version 48's",
          not r["bad"] and (far[15], far[10], far[2]) == (4, 1, 0) and "bHoldSeen 1 in 1 of 1 logs" in r["text"] and
          f"   rows {sum(far.values())} (1042); held " in r["text"] and " (23.3 %)" in r["text"] and
          "held: seen, his gang keeps to hidden ground: 4, " in r["text"] and "free: the gun does not point at him: 1, " in r["text"])
    check("version 50: the points of the searches for high ground by test", r["shooter"]["high"] == [48, 32, 6, 2, 0, 4, 4, 0, 0] and
          "high ground: 2 searches of 48 points; too low over the target 32, too low over him 6, too near the target 2, beyond his closing "
          "distance 0, no view 4; no height 4, near a failed place 0, not tested 0" in r["text"])
    check("by kind: a log of version 45 says so", "no settings line" in run(held, shooter)["text"])

    play = [HERE.parent / "reference" / "wildcard" / "f13" / "long-play" / s for s in ("start1", "start2")]
    if all((p / "NVCombat_squad.csv").is_file() for p in play):
        out = io.StringIO()
        r = fp.report([str(p) for p in play], out=out)
        far = r["far"]
        check("version 48's long play passes with version 50's two lines, and gives the counts of far_rows.txt", not r["bad"] and
              far == fp.FAR_48 and sum(far.values()) == 1042 and "held 243, 23.3 % (23.3 %)" in out.getvalue())
    else:
        SKIPPED.append("version 48's long play")

    v43 = HERE.parent / "reference" / "wildcard" / "f13" / "v43-first-run" / "fight1"
    if (v43 / "NVCombat_squad.csv").is_file():
        out = io.StringIO()
        r = fp.report([str(v43)], out=out)
        check("version 43's first run, without version 44's columns: passed as before, the three new blocks not read", not r["bad"] and
              not r["shooter"]["read"] and "not read (a CSV without version 45's columns)" in out.getvalue() and
              not r["ground"]["read"] and out.getvalue().count("not read (a CSV without version 44's columns)") == 2)
    else:
        SKIPPED.append("version 43's first run")

    v47 = HERE.parent / "reference" / "wildcard" / "f13" / "v47-short-start" / "live"
    if (v47 / "NVCombat_squad.csv").is_file():
        out = io.StringIO()
        r = fp.report([str(v47)], out=out)
        check("version 47's short start, which has no reason 14: the same six lines not passed", len(r["bad"]) == 6 and
              sum("without a line of sight" in b for b in r["bad"]) == 4 and sum("by the direction alone" in b for b in r["bad"]) == 2)
    else:
        SKIPPED.append("version 47's short start")

    first = HERE.parent / "reference" / "wildcard" / "f13" / "v42-first-run" / "fight3"
    if (first / "NVCombat_squad.csv").is_file():
        out = io.StringIO()
        r = fp.report([str(first)], out=out)
        check("version 42's first run, without version 43's columns: the hold's line names the row at 617.638 and nothing else",
              [(h[0], h[1]) for h in r["holds"]] == [("000F1050", "617.638")] and len(r["bad"]) == 1 and not r["unseen"] and
              "not judged" in out.getvalue())
    else:
        SKIPPED.append("version 42's first run")

    logs = HERE.parent.parent / "showcase" / "play-20261217" / "logs"
    plays = [logs / "sitv41-start1", logs / "sitv40-start1"]
    if all((p / "NVCombat_squad.csv").is_file() for p in plays):
        out = io.StringIO()
        r = fp.report([str(p) for p in plays], out=out)
        c = r["run"]["fiend", 0]
        check("the plays of versions 40 and 41, without the new columns: 41 melee Fiends after the player, 9 within 300 units, "
              "33 with their last row at full health", (c["men"], c["under 300"], c["last row at full health"]) == (41, 9, 33) and
              not r["new"] and not r["bad"])
    else:
        SKIPPED.append("the plays of versions 40 and 41")
    print(f"{'PASSED' if not FAILS else 'FAILED'}: {len(FAILS)} failed, {len(SKIPPED)} skipped" + "".join(f" ({s})" for s in SKIPPED))
    return bool(FAILS)


if __name__ == "__main__":
    sys.exit(main())
