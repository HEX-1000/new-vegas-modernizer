"""Test of tools/f12_looks.py with made-up logs and CSVs in the plugin's line forms, and with real logs for the settings
line and a return's lines (skipped when they are not on this disk).

    python tools/test_f12_looks.py
"""
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f12_looks as fl  # noqa: E402

SIGHT = ("t,frame,from,looker,target,who,dist,k,why,light,seen,los,out,inv,per,sneak,sval,sneaking,moving,running,alert,"
         "combat,sound,sight,pterm,v\n")
SQUAD = "t,ref,gun,seen_x,seen_y,px,py,fkind\n"
A, B, C = "0010A72F", "1B022F94", "000F1050"
FAILS = []


def settings(looks="too", on=1):
    return ("[    0.001] settings: sight %d (a seen target, the looker outdoors: the formula's distance divided by k; k 2.00 "
            "at light 15 or less, 5.00 at light 70 or more, a straight line between; no distance limit; a sneaking target "
            "too; the player's own look %s), sight log 1 (every row with the player; between NPCs one row in 20)" % (on, looks))


def row(t, target, dist, v, who=1, why=0, light=75):
    look, seen = ("00000014", target) if who == 1 else (target, "00000014")
    return "%.3f,1,0096C5BB,%s,%s,%d,%.1f,5.000,%d,%d,1,1,1,0,5,50,50,0,0,0,0,0,0.000,39.292,8.771,%d\n" % (
        t, look, seen, who, dist, why, light, v)


def fight(t, ref, gun, seen_x, kind="fiend"):
    """The player stands at (0, 0)."""
    return "%.3f,%s,%d,%.1f,0.0,0.0,0.0,%s\n" % (t, ref, gun, seen_x, kind)


def run(name, log, rows, squad=None, **kw):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "log").write_text("\n".join(log) + "\n", encoding="utf-8")
        (d / "sight").write_text(SIGHT + "".join(rows), encoding="utf-8")
        if squad is not None:
            (d / "squad").write_text(SQUAD + "".join(squad), encoding="utf-8")
        r = fl.check(str(d / "log"), str(d / "sight"), str(d / "squad") if squad is not None else None, out=out, **kw)
    r["name"], r["text"] = name, out.getvalue()
    return r


def expect(r, cond, what):
    if not cond:
        FAILS.append("%s: %s\n%s" % (r["name"], what, r["text"]))


def main():
    # 1. the highest v, its distance, the edges of 3000 and -30, and rows that are not the player's scaled look
    r = run("rows", [settings()], [
        row(10, A, 3000, -31), row(11, A, 4200, -5), row(12, A, 5000, -12), row(13, A, 2999, 40),
        row(14, B, 3500, -30), row(15, C, 2999.9, 20),
        row(16, C, 6000, 90, who=2), row(17, C, 6000, 90, who=0), row(18, C, 6000, 90, why=2)])
    a = r["targets"].get(A, {})
    expect(r, r["passed"], "a play with scaled looks passes")
    expect(r, r["who1"] == 7 and r["scaled"] == 6, "only who 1 is counted, why 0 apart")
    expect(r, set(r["targets"]) == {A, B}, "a target only nearer than 3000, or not the player's scaled look, is no far target")
    expect(r, (a.get("v"), a.get("dist"), a.get("n"), a.get("above")) == (-5, 4200, 3, 2), "highest v and the distance there")
    expect(r, r["above"] == {A}, "-30 itself is not above -30")

    # 2. the pass lines, each broken alone
    good = [row(10, A, 4000, 5)]
    r = run("not", [settings("not")], good)
    expect(r, not r["passed"] and not r["ok_look"], "the player's own look not: fails")
    r = run("off", [settings(on=0)], good)
    expect(r, not r["passed"], "[Sight] off: fails")
    r = run("changed", [settings(), settings("not")], good)
    expect(r, not r["passed"], "a later settings line with not: fails")
    r = run("no-settings", ["[    0.001] settings: rival 1"], good)
    expect(r, not r["passed"], "no sight settings line: fails")
    r = run("fault", [settings(), "[   50.000] SIGHT FAULT 1 in the formula: exception 0xC0000005 at frame 9"], good)
    expect(r, not r["passed"] and r["faults"] == 1, "a sight fault fails")
    r = run("unscaled", [settings()], [row(10, A, 4000, 5, why=8), row(11, A, 4000, 5, who=2)])
    expect(r, not r["passed"] and r["scaled"] == 0, "no scaled row of the player's look: fails")
    r = run("empty", [settings()], [])
    expect(r, not r["passed"], "an empty log fails and does not crash")

    # 3. --since cuts the rows, not the settings line; a row cut off by the exit is counted, not fatal
    r = run("since", [settings()], [row(10, A, 4000, 5), row(200, B, 4000, 5), "201.0,1,0096C5BB,00000014,0010A72F,1,40"],
            since=100.0)
    expect(r, r["passed"] and set(r["targets"]) == {B} and r["bad"] == 1, "since and the cut row")

    # 4. the squad log's marks: a gun man at the player, a melee man, a gun man at somebody else
    r = run("squad", [settings()], [row(10, A, 4000, 5), row(10, B, 4000, -40), row(10, C, 4000, 5)],
            [fight(9, A, 1, 100), fight(10, A, 1, 599), fight(11, A, 1, 0), fight(9, B, 0, 100, "ghoul"),
             fight(9, C, 1, 5000), fight(10, C, 1, 100), fight(11, C, 1, 5000)])
    expect(r, r["guns"] == {A}, "only A is a gun man who fought the player")
    expect(r, r["fought"][B] == {"kind": "ghoul", "gun": False, "at": True}, "B's marks")
    r = run("squad-none", [settings()], good, [])
    expect(r, r["passed"] and not r["guns"], "a man without a squad row has no mark")

    # 5. a return's lines (made up in the forms of plugin/src/main.cpp), before it and FAILED
    r = run("return", [settings(),
        "[  100.000] rival: 1B022F94 got away (farther than fAwayFar): slot 0, Rot (band fiend, male, guns), due on day 28.06 "
        "(now 27.33); his worldspace 000DA726",
        "[  200.000] rival: Rot is due (day 28.06, now 28.10) and waits for the fight not quiet",
        "[  300.000] rival: Rot returns (slot 0, rank 1) at the trail point 11 (6299, -73017, 9228), 3622 units from the "
        "player: FF002465; escorts 1 of 1: FF00246A; weapon 00004333; the player's health 1.00, his fight quiet",
        "[  301.000] rival: Rot's combat target at his first tick with a combat controller (3000 units from the player): x",
        "[  330.000] rival: Rot (slot 0) is dead; the record ends, his escorts are left over",
        "[  330.000] rival: Rot's killer as the engine recorded it: x",
        "[  340.000] rival FAILED: a line"], good)
    expect(r, r["returns"] == 1 and r["return_lines"] == 4 and r["before"] == 2 and r["failed"] == 1, "the return's lines")
    expect(r, r["passed"], "a FAILED line is reported here; the play check's T5 stops on it")

    # 6. real logs: a return of version 38, and version 41's play check with bPlayerLooks 0
    root = HERE.parent
    for path, key, want in (
            (root / "reference/wildcard/modern-into-needs-on/sitting1/logs/NVCombat.log", "returns", 1),
            (root.parent / "showcase/play-20261217/logs/sitv41-start1/NVCombat.log", "before", 3)):
        if not path.exists():
            print("skipped: %s (not on this disk)" % path)
            continue
        log = fl.read_log(str(path), 0.0)
        got = {"returns": log["n_returns"], "before": len(log["before"])}[key]
        r = {"name": path.parent.name, "text": repr(log)[:1500]}
        expect(r, got == want, "%s: %d, not %d" % (key, got, want))
        expect(r, log["looks"] and not any(x[2] for x in log["looks"]), "a real settings line is read, with \"not\"")

    for f in FAILS:
        print("FAIL " + f)
    print("%s: %d failed" % ("PASSED" if not FAILS else "FAILED", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
