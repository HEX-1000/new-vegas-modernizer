"""Test of tools/v41_play_check.py with made-up logs and squad CSVs in the plugin's line forms, and with the logs of
version 41's third and fourth builds (reference/wildcard/f11/), whose verdicts are known: the third build's loop
fails (c1), the fourth build passes.

    python tools/test_v41_play_check.py
"""
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v41_play_check as vc  # noqa: E402

REF = "0010A72F"
HEADER = "t,frame,group,targets,ref,x,y,z,px,py,pz,dist,goal,fplace,f10\n"
FAILS = []


def stamp(t):
    return "[%9.3f] " % t


def kept(t, d=3000, tgt="00000014"):
    return stamp(t) + ("f10 escape keeps away: %s (powder_ganger) at frame 1: he is Dobbs's original, whose record is "
                       "away; %d units from the player; his target %s; 1 targets of his group, the player's side among "
                       "them: yes" % (REF, d, tgt))


def judged(t, tgt):
    return stamp(t) + ("f10 escape judged as his gang: %s (powder_ganger) at frame 1: he is Dobbs's original, whose "
                       "record is away; his target %s; 1 targets of his group, the player's side among them: no"
                       % (REF, tgt))


def verdict(t, before, after, why, known=1, total=1):
    return stamp(t) + ("f10: %s (powder_ganger, full via picked entry; confidence 3, his value 3, his form's 3) at frame "
                       "1: %s -> %s (%s): R 0.0862 = own 2772 / estimate 32165 (true 26825; %d of %d targets known, 0 "
                       "remembered; his level 0, the group's value 110; 0 reach him), threshold 0.228, J 0.28, health "
                       "1.00, high process, repositions 0 within fFledMemory, no fire hold" % (REF, before, after, why,
                                                                                            known, total))


def place(t, what, d):
    return stamp(t) + ("f10 escape place: %s at frame 1 (he got away and stays in the world): %s; he is %d units from "
                       "the player" % (REF, what, d))


def cornered(t, d=381):
    return stamp(t) + ("f10 escape cornered: %s at frame 1: where he would stand the player is %d units from him "
                       "(fCornerNear 1000); he fights for the rest of this fight" % (REF, d))


def dead(t):
    return stamp(t) + ("rival: Dobbs's original %s, which stayed in the world, was found dead before his return (life "
                       "state 1); the record ends" % REF)


def loaded(t):
    return stamp(t) + "state reset (game loaded)"


def row(t, hx, px=0.0, goal=2, f10=3, targets=1, fplace=10):
    """His place (hx, 0, 0), the player's (px, 0, 0)."""
    return "%.3f,1,9BC013B4,%d,%s,%.1f,0,0,%.1f,0,0,%.1f,%d,%d,%d\n" % (t, targets, REF, hx, px, abs(hx - px), goal,
                                                                       fplace, f10)


def run(name, log_lines, rows, **kw):
    d = Path(tempfile.mkdtemp())
    (d / "NVCombat.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    (d / "squad.csv").write_text(HEADER + "".join(rows), encoding="utf-8")
    out = io.StringIO()
    r = vc.check(str(d / "NVCombat.log"), str(d / "squad.csv"), out=out, **kw)
    r["text"] = out.getvalue()
    r["name"] = name
    return r


def expect(r, cond, what):
    if not cond:
        FAILS.append("%s: %s\n%s" % (r["name"], what, r["text"]))


def steady(t0, t1, hx, px=0.0, **kw):
    out, t = [], t0
    while t <= t1 + 1e-9:
        out.append(row(t, hx, px, **kw))
        t += 0.5
    return out


def main():
    # 1. a man who keeps away and stands far: everything passes
    r = run("pass", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"),
                     place(11.0, "where he stands (7000 units from the player, fAwayFar 6000)", 7000)],
            steady(10.0, 30.0, 7000))
    expect(r, r["passed"] and r["checked"] == 1, "a plain keeps-away passes")

    # 2. a verdict against the rule, and the three exceptions
    r = run("verdicts", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"),
                         verdict(12.0, "give way", "fight", "no enemy known", 0, 0),
                         verdict(13.0, "fight", "fight", "the odds"),
                         judged(14.0, "000F1050"), verdict(14.0, "fight", "fight", "the odds"),
                         kept(20.0), verdict(20.0, "none", "give way", "a rival's escape"),
                         judged(22.0, "none"), verdict(22.0, "give way", "fight", "the odds")],
            steady(10.0, 30.0, 7000))
    expect(r, len(r["bad_verdict"]) == 2, "fight at 13.0 and after the judged line naming none fail")
    expect(r, r["excepted"]["0 of 0"] == 1 and r["excepted"]["judged, another target"] == 1, "two exceptions")

    # 3. after his record ends, and after a load until his next line, he is not checked
    r = run("ends", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), dead(15.0),
                     verdict(16.0, "give way", "fight", "the odds"), kept(20.0),
                     verdict(20.0, "none", "give way", "a rival's escape"), loaded(25.0),
                     verdict(26.0, "none", "fight", "the odds")],
            steady(10.0, 14.0, 7000) + steady(20.0, 24.0, 7000))
    expect(r, not r["bad_verdict"] and r["checked"] == 2, "dead and loaded end the check")

    # 4. (a): the man walks toward a player who stands: fails; the player walks to a man who stands: passes
    walk = [row(10.0 + k * 0.5, 3000 - 30 * k) for k in range(41)]
    r = run("a-man", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], walk)
    expect(r, len(r["a_fail"]) == 1, "his own walk of 900 units fails (a)")
    walk = [row(10.0 + k * 0.5, 3000, 30 * k) for k in range(41)]
    r = run("a-player", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], walk)
    expect(r, not r["a_fail"], "the player's walk passes (a)")
    rows = steady(10.0, 20.0, 3000) + [row(20.5, 2700, targets=0)] + steady(21.0, 30.0, 3000)
    r = run("a-targets0", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], rows)
    expect(r, len(r["a_fail"]) == 1, "300 nearer in a row with targets 0 fails (a)")

    # 5. (b): far 2 s, near 5 s
    rows = steady(10.0, 12.5, 7000) + [row(13.0, 7000, goal=14)] + steady(13.5, 30.0, 7000)
    r = run("b-far", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], rows)
    expect(r, len(r["b_fail"]) == 1, "KillTarget 3 s after a far start fails (b)")
    rows = steady(10.0, 12.5, 3000) + [row(13.0, 3000, goal=14)] + steady(13.5, 30.0, 3000)
    r = run("b-near", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], rows)
    expect(r, not r["b_fail"], "KillTarget 3 s after a near start passes (b)")
    rows = steady(10.0, 15.5, 3000) + [row(16.0, 3000, goal=12)] + steady(16.5, 30.0, 3000)
    r = run("b-near-late", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape")], rows)
    expect(r, len(r["b_fail"]) == 1, "FindTarget 6 s after a near start fails (b)")

    # 6. (c1): a loop of stands 1.05 s apart fails; 6 s apart passes; a new fight between passes
    stand = "where he stands (three away points gave no Flee goal)"
    r = run("c1-loop", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), place(12.0, stand, 1500),
                        place(13.05, stand, 1450)], steady(10.0, 30.0, 1500))
    expect(r, len(r["c1_fail"]) == 1, "two stands 1.05 s apart fail (c1)")
    r = run("c1-slow", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), place(12.0, stand, 1500),
                        place(18.0, stand, 1450)], steady(10.0, 30.0, 1500))
    expect(r, not r["c1_fail"], "two stands 6 s apart pass (c1)")
    r = run("c1-new", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), place(12.0, stand, 1500),
                       kept(13.0), verdict(13.0, "none", "give way", "a rival's escape"), place(14.0, stand, 1450)],
            steady(10.0, 30.0, 1500))
    expect(r, not r["c1_fail"], "a stand in a new fight passes (c1)")
    r = run("c1-try", [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), place(12.0, stand, 1500),
                       stamp(12.5) + "f10 escape place: %s at frame 1: the away point at turn 2 gave no Flee goal; the "
                       "next is where he stands" % REF], steady(10.0, 30.0, 1500))
    expect(r, not r["c1_fail"], "a try's line is no place line (c1)")

    # 7. (c2) and (c3)
    head = [kept(10.0), verdict(10.0, "none", "give way", "a rival's escape"), place(12.0, stand, 2000),
            cornered(20.0), place(20.0, "refused, cornered: no place in this pass, he fights on", 381),
            verdict(20.5, "give way", "fight", "a rival's escape: cornered")]
    fought = steady(10.0, 19.5, 2000) + steady(20.0, 40.0, 300, f10=0, goal=14, fplace=8)
    r = run("c2", head, fought)
    expect(r, r["passed"] and r["corners"] == 1 and r["excepted"]["cornered"] == 1, "the cornered man passes")
    r = run("c2-flee", head, steady(10.0, 19.5, 2000) + steady(20.0, 22.5, 300, f10=0, goal=14) +
            [row(23.0, 300, f10=0, goal=2)] + steady(23.5, 40.0, 300, f10=0, goal=14))
    expect(r, len(r["c2_fail"]) == 1, "a Flee row 3 s after the cornered line fails (c2)")
    r = run("c2-stand", head + [place(30.0, stand, 300)], fought)
    expect(r, len(r["c2_fail"]) == 1, "a stand after the cornered line fails (c2)")
    r = run("c2-verdict", head + [verdict(25.0, "fight", "give way", "a rival's escape")], fought)
    expect(r, len(r["c2_fail"]) == 1, "a keeps-away verdict after the cornered line fails (c2)")
    r = run("c2-far", head[:3] + [cornered(20.0, 1200)] + head[4:], fought)
    expect(r, len(r["c2_fail"]) == 1, "a cornered line at 1200 fails (c2)")
    r = run("c2-judged", head + [judged(41.0, "000F1050"), verdict(41.0, "none", "fight", "the odds")],
            fought + steady(41.0, 45.0, 300, f10=0, goal=2))
    expect(r, r["passed"], "a judged line after the cornered one starts a new fight (c2)")
    r = run("c3", head + [kept(50.0), verdict(50.0, "none", "give way", "a rival's escape")],
            fought + steady(50.0, 70.0, 7000))
    expect(r, r["passed"] and r["c3_read"] == 1, "the next fight keeps away again (c3)")
    r = run("c3-fail", head + [kept(50.0), verdict(50.0, "none", "fight", "a rival's escape: cornered")],
            fought + steady(50.0, 70.0, 7000))
    expect(r, r["c3_fail"] == 1, "the next fight still cornered fails (c3)")

    # 8. the logs of the third and the fourth build
    base = HERE.parent / "reference" / "wildcard" / "f11"
    for d, since, want in (("v41-third-build", 515.402, "c1"), ("v41-fourth-build", 131.333, None)):
        log, csvp = base / d / "NVCombat.log", base / d / "NVCombat_squad.csv"
        if not log.exists():
            print("skipped: %s (not on this disk)" % d)
            continue
        out = io.StringIO()
        r = vc.check(str(log), str(csvp), since, out=out)
        r["name"], r["text"] = d, out.getvalue()
        if want == "c1":
            expect(r, r["c1_fail"] and not r["bad_verdict"] and not r["c2_fail"], "the third build fails (c1) only")
        else:
            expect(r, r["passed"] and r["corners"] == 1, "the fourth build passes with one cornered line")

    for f in FAILS:
        print("FAIL " + f)
    print("%s: %d failed" % ("PASSED" if not FAILS else "FAILED", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
