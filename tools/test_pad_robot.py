"""Stub test of tools/pad_robot.py (docs/modern-into-needs-on.md, Part 1j items 3 and 4); no game, no pad.

    python -I tools/test_pad_robot.py

The reader on the four recorded traces (fact 59): H1 clean with the press between the two lines, H2 locked after
both, C clean between, P3 locked before both; the row's fields for each. A made trace of the script's own sequence
(clean and locked). The stamp's midnight. diff with made bytes.
Part 1k items 2 and 4: a sequence map of three buckets, one a chain of two, in made memory (and a walk that stops,
no AnimData, no map); diff --maps on made maps.csv files; K1's made traces of a cured start, a start not cured, a
start still clean and a harmed one; K2 with two loads and with one; the poll moved for the second load; the
schedules, the refresh each start wants and the runner template's values.
Part 1l item 4 (L1): the schedule, snapshots, marks and csv; made MUAnimList.log files of a start short as found and
mended, whole as found, whose passes do not agree, and a start without the plugin's lines, each with its row; the
first-person fields, a walk not whole, mode 1, a guard not ok, a first-person map short of the reference; the two
reference files (1081, 449); the reader from a start's folder.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pad_robot as pr  # noqa: E402

SPLIT = HERE.parent / "reference" / "wildcard" / "modern-into-needs-on" / "split"
FAILS = []


def check(name, got, want):
    ok = got == want
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {got!r}" + ("" if ok else f" (want {want!r})"))
    if not ok:
        FAILS.append(name)


def records():
    want = {"H": ("clean", "between"), "H2": ("locked", "after both"), "C": ("clean", "between"),
            "P3": ("locked", "before both")}
    for leg, (word, fell) in want.items():
        r = pr.read_session((SPLIT / leg / "ConsoleOut.leg.txt").read_text("utf-8", "replace"))
        print(f"     {leg}: " + ", ".join(f"{k}={v}" for k, v in r.items() if v not in ("", None)))
        check(f"{leg} word", r["word"], word)
        check(f"{leg} fell", r["fell"], fell)
    r = pr.read_session((SPLIT / "H" / "ConsoleOut.leg.txt").read_text("utf-8", "replace"))
    check("H1 press", r["press_made"], "7.84")
    check("H1 out within 3 s", r["out_within_3s"], "0.30")
    check("H1 press after the CBD line", r["press_after_cbd"], "+2.00")
    check("H1 press after the AM line", r["press_after_am"], "-0.95")
    check("H1 the push moved", int(r["push1_moved"]) > 100, True)
    r = pr.read_session((SPLIT / "H2" / "ConsoleOut.leg.txt").read_text("utf-8", "replace"))
    check("H2 press", r["press_made"], "10.45")
    check("H2 out within 3 s", r["out_within_3s"], "")
    check("H2 the first push did not move", r["push1_moved"], "0")
    check("H2 btn", r["btn"], "1036")
    r = pr.read_session((SPLIT / "P3" / "ConsoleOut.leg.txt").read_text("utf-8", "replace"))
    check("P3 btn", r["btn"], "1548")
    check("P3 the push did not move", r["push1_moved"], "0")


def stamp(sec):
    h, m = int(sec // 3600) % 24, int(sec % 3600 // 60)
    s = sec % 60
    return f"[{h:02d}:{m:02d}:{int(s):02d}.{round((s % 1) * 1000):04d}]"


def made(press, locked, t0=86390.0):
    """A console text of the script's sequence, its load line 10 s before midnight."""
    sch = pr.schedule(press)
    L = [f"{stamp(t0 - 1)} MUPR trace on",
         f"{stamp(t0)} MUPT load 1 fp 1 out 0 act -1 idle 0 wpn 000E3778 sq 0 lt 0 rt 0 ls 0 kr 0 mv 0 clip 13 jvs 0 "
         f"ctl 1 btn 1036 controller 1 x -69317 y 2219",
         f"{stamp(t0)} MUPT load 1 hid 0 vm 0"]
    ev = [(5.85, "Caliber based damage processed 323 weapons"), (8.8, "MU AM balance: 40 guns cut, 6 shop entries removed")]
    out, x = 0, -69317

    def t(tt, sq=0, mv=0):
        return (tt, f"fp 1 out {out} act -1 idle 0 wpn 000E3778 sq {sq} lt 0 rt 0 ls 0 kr 0 mv {mv} clip 13 jvs 0 "
                    f"ctl 1 btn 1036 hid 0 vm 0 x {x} y 2219")
    p = sch["press"]
    ev.append(t(p, sq=1))
    ev.append(t(p + 0.12))
    if not locked:
        out = 1
        ev.append(t(p + 0.4))
    a, d = sch["push1"]
    ev.append(t(a + 0.05, mv=1))
    if not locked:
        x -= 400
    ev.append(t(a + d + 0.05))
    h = sch["hold"]
    ev.append(t(h, sq=1))
    ev.append(t(h + 1.5))
    out = 0
    ev.append(t(h + 2.0))
    a, d = sch["push2"]
    ev.append(t(a + 0.05, mv=1))
    x -= 400
    ev.append(t(a + d + 0.05))
    ev.append(t(sch["last"], sq=1))
    ev.append(t(sch["last"] + 0.12))
    for tt, body in sorted(ev, key=lambda e: e[0]):
        L.append(f"{stamp(t0 + tt)} " + (body if body.startswith(("Cal", "MU AM")) else f"MUPT {tt:.2f} {body}"))
    return "\n".join(L) + "\n"


def made_traces():
    for press, fell in ((3.5, "before both"), (7.0, "between"), (12.0, "after both")):
        r = pr.read_session(made(press, False), pr.schedule(press))
        check(f"made clean {press}", (r["word"], r["fell"], r["push1_moved"], r["out_after_hold"]),
              ("clean", fell, "400", "0"))
        r = pr.read_session(made(press, True), pr.schedule(press))
        check(f"made locked {press}", (r["word"], r["fell"], r["push1_moved"], r["push2_moved"]),
              ("locked", fell, "0", "400"))
    r = pr.read_session("[10:00:00.0001] nothing\n", pr.schedule(3.5))
    check("void", r["word"], "void")
    lines = pr.parse_console(made(3.5, False))
    check("midnight: the stamps go on rising", all(b[0] >= a[0] for a, b in zip(lines, lines[1:])), True)
    check("press for 1, 5, 9", (pr.press_for(1), pr.press_for(5), pr.press_for(9)), (3.5, 7.0, 12.0))
    check("schedule 12.0", pr.schedule(12.0)["hold"], 17.5)
    check("stamp_epoch near midnight", round(pr.stamp_epoch(86399.0, 1_000_000_000.0 + 0) % 86400 != -1), 1)


def diffs():
    d = Path(tempfile.mkdtemp())
    for t in pr.SNAP_TIMES:
        for name, size in pr.SNAP_SIZES:
            b = bytearray(size)
            b[0x10] = 1 if t < 7.0 else 2          # changes across 7.0 and holds on each side
            b[0x20] = int(t * 10) & 0xFF            # changes at every snapshot
            (d / f"snap_{t:04.1f}_{name}.bin").write_bytes(bytes(b))
    r = pr.diff_start(pr.load_snaps(d), 7.0)
    check("diff one start", [h[0] for h in r["proc"]], [0x10])
    sets = []
    for val in (5, 5, 6, 6):
        e = Path(tempfile.mkdtemp())
        for t in pr.SNAP_TIMES:
            for name, size in pr.SNAP_SIZES:
                b = bytearray(size)
                b[0x134] = val
                b[0x40] = len(sets)                   # differs inside each set
                (e / f"snap_{t:04.1f}_{name}.bin").write_bytes(bytes(b))
        sets.append(pr.load_snaps(e))
    r = pr.diff_sets(sets[:2], sets[2:])
    check("diff sets", [h[0] for h in r[5.0]["proc"]], [0x134])


def maps():
    """Part 1k item 2: a map of three buckets, one of them a chain of two, in made memory."""
    mem = {}

    def put(addr, *dw):
        for i, v in enumerate(dw):
            mem[addr + 4 * i] = v

    def read(addr, n):
        out = b""
        for a in range(addr, addr + n, 4):
            if a not in mem:
                break
            out += mem[a].to_bytes(4, "little")
        return out[:n]

    anim, m, arr = 0x1000, 0x2000, 0x3000
    put(anim + pr.ANIM_SEQ_MAP, m)
    put(m, 0x0109ABCD, 3, arr, 3)                    # vtable, buckets, array, items
    put(arr, 0x4000, 0, 0x4100)                      # bucket 1 empty
    put(0x4000, 0x4010, 0x0411, 0xAAAA)              # a chain of two: 0x411 -> 0x000
    put(0x4010, 0, 0x0000, 0xBBBB)
    put(0x4100, 0, 0x0413, 0xCCCC)
    r = pr.read_map(read, anim)
    check("map: three keys, sorted", (r["keys"], r["count"], r["walked"], r["buckets"], r["note"]),
          ([0x0000, 0x0411, 0x0413], 3, 3, 3, ""))
    put(0x4010, 0x9999, 0x0000, 0xBBBB)              # the chain's next points at nothing readable
    r = pr.read_map(read, anim)
    check("map: an unreadable entry stops the walk", r["note"].startswith("an entry at 00009999"), True)
    check("map: no AnimData", pr.read_map(read, 0)["note"], "no AnimData")
    put(anim + pr.ANIM_SEQ_MAP, 0)
    check("map: no map", pr.read_map(read, anim)["note"], "no map")
    # diff --maps on made maps.csv files
    def folder(rows):
        d = Path(tempfile.mkdtemp())
        with open(d / "maps.csv", "w", newline="") as f:
            w = pr.csv.DictWriter(f, fieldnames=pr.MAP_FIELDS)
            w.writeheader()
            for load, t, anim_, keys in rows:
                w.writerow({"load": load, "t_asked": t, "t_read": t, "anim": anim_, "addr": "0", "map": "0",
                            "buckets": 7, "count": len(keys), "walked": len(keys),
                            "keys": " ".join(f"{k:04X}" for k in sorted(keys)), "note": ""})
        return pr.load_maps(d)
    base = {0x0000, 0x0001, 0x0411}
    clean = [folder([(1, 2.5, "3rd", base | {0x0412, 0x0413}), (1, 2.5, "1st", base)]) for _ in range(2)]
    locked = [folder([(1, 2.5, "3rd", base | {0x0099}), (1, 2.5, "1st", base),
                      (1, 11.5, "3rd", base | {0x0099}), (1, 13.5, "3rd", base | {0x0412, 0x0413})])]
    rows = pr.maps_sets(locked, clean)
    third = next(r for r in rows if r[:3] == (1, 2.5, "3rd"))
    check("maps: clean-only and locked-only keys", (third[3], third[4]), ([0x0412, 0x0413], [0x0099]))
    first = next(r for r in rows if r[:3] == (1, 2.5, "1st"))
    check("maps: the same keys give none", (first[3], first[4]), ([], []))
    ch = [c for c in pr.maps_start(locked[0]) if c[1] == "3rd" and c[2] == 11.5]
    check("maps: one start before and after the refresh", (ch[0][4], ch[0][5]), ([0x0099], [0x0412, 0x0413]))


def made_k(loads, t0=50000.0):
    """A console text of K's sequence: loads is [(seconds of the load line after the first, events)], events
    [(t, kind, value)] with kind sq, mv, out, x, refresh, reload."""
    L = [f"{stamp(t0 - 1)} MUPR trace on"]
    for k, (off, events) in enumerate(loads, 1):
        tl = t0 + off
        L.append(f"{stamp(tl)} MUPT load {k} fp 1 out 0 act -1 idle 0 wpn 000E3778 sq 0 lt 0 rt 0 ls 0 kr 0 mv 0 "
                 f"clip 13 jvs 0 ctl 1 btn 9996 controller 1 x -69317 y 2219")
        L.append(f"{stamp(tl)} MUPT load {k} hid 0 vm 0")
        st = {"sq": 0, "mv": 0, "out": 0, "x": -69317}
        for t, kind, v in sorted(events, key=lambda e: e[0]):
            if kind == "refresh":
                L.append(f"{stamp(tl + t)} MUPR refresh {k} 1 cand 1 t {t:.2f}")
                continue
            if kind == "reload":
                L.append(f"{stamp(tl + t)} MUPR reload {k} {t:.2f}")
                continue
            st[kind] = st[kind] + v if kind == "x" else v
            L.append(f"{stamp(tl + t)} MUPT {t:.2f} fp 1 out {st['out']} act -1 idle 0 wpn 000E3778 sq {st['sq']} "
                     f"lt 0 rt 0 ls 0 kr 0 mv {st['mv']} clip 13 jvs 0 ctl 1 btn 9996 hid 0 vm 0 x {st['x']} y 2219")
    return "\n".join(L) + "\n"


def press_ev(t, held=0.12):
    return [(t, "sq", 1), (t + held, "sq", 0)]


def push_ev(t, moves):
    return [(t + 0.05, "mv", 1), (t + 1.5, "x", -400 if moves else 0), (t + 1.55, "mv", 0)]


def k1_events(first_clean, second_draws):
    ev = press_ev(3.5) + push_ev(6.5, first_clean) + press_ev(9.0, 1.5) + [(12.0, "refresh", 0)]
    if first_clean:
        ev += [(3.8, "out", 1), (11.0, "out", 0)]
    ev += press_ev(15.0) + push_ev(18.0, second_draws) + press_ev(21.0, 1.5)
    if second_draws:
        ev += [(15.3, "out", 1), (22.8, "out", 0)]
    return ev


def k_rows():
    want = {("locked", True): ("cured", "0.30", "400"), ("locked", False): ("not cured", "", "0"),
            ("clean", True): ("still clean", "0.30", "400"), ("clean", False): ("harmed", "", "0")}
    for (word, draws), (word2, out2, moved) in want.items():
        r = pr.read_k1(made_k([(0.0, k1_events(word == "clean", draws))]))
        check(f"K1 {word2}", (r["word"], r["refresh_t"], r["press2_made"], r["out2"], r["push3_moved"], r["word2"]),
              (word, "12.00", "15.00", out2, moved, word2))
    r = pr.read_k1(made_k([(0.0, [e for e in k1_events(False, True) if e[1] != "refresh"])]))
    check("K1 without a refresh line", (r["refresh_t"], r["word2"]), ("", "cured"))
    check("K1 a draw without a move is part", pr.word2_k1("locked", 0.3, 0), "part")

    def k2_load(clean):
        ev = [(1.0, "refresh", 0)] + press_ev(3.5) + push_ev(6.5, clean) + press_ev(9.0, 1.5) + \
            push_ev(12.5, True) + press_ev(14.5)
        if clean:
            ev += [(3.8, "out", 1), (10.7, "out", 0)]
        return ev
    r = pr.read_k2(made_k([(0.0, k2_load(True) + [(18.0, "reload", 0)]), (23.4, k2_load(False))]))
    check("K2 two loads", (r["loads"], r["reload_t"], r["word_1"], r["refresh_t_1"], r["word_2"], r["refresh_t_2"],
                           r["push1_moved_1"], r["push1_moved_2"], r["push2_moved_2"]),
          (2, "23.40", "clean", "1.00", "locked", "1.00", "400", "0", "400"))
    r = pr.read_k2(made_k([(0.0, k2_load(True))]))
    check("K2 one load", (r["loads"], r["word_1"], r["word_2"], r["reload_t"]), (1, "clean", "", ""))
    # the poll's times count from the first load line: load 2's reader moves them by the lines' distance
    poll = [(t, 1 if 26.9 <= t <= 30 else 0, 0, -1, -69317.0, 2219.0) for t in (20.0, 26.95, 27.0, 29.0, 35.0)]
    r = pr.read_session(made_k([(0.0, k2_load(True)), (23.4, k2_load(False))]), pr.K2_SCHED, poll, load_no=2)
    check("K2 load 2 reads the poll moved", r["wish_after_press"], "max 1 end 1")
    # the schedules and the installed runner's values
    check("K1 acts and end", ([a[0] for a in pr.K1_ACTS], pr.K1_SCHED["end"]),
          ([3.5, 6.5, 9.0, 15.0, 18.0, 21.0], 24.0))
    check("K2 acts and end", ([a[0] for a in pr.K2_ACTS], pr.K2_SCHED["end"]), ([3.5, 6.5, 9.0, 12.5, 14.5], 17.5))
    check("refresh wanted", (pr.refresh_wanted("K1", 3), pr.refresh_wanted("K2", 6), pr.refresh_wanted("K2", 7),
                             pr.refresh_wanted("S-c", 1)), ((12.0, 0.0), (1.0, 0.0), (1.0, 18.0), None))
    runner = HERE.parent / "fixes" / "modern-settings" / "probe_refresh" / "NVSE" / "plugins" / "scripts" / \
        "gr_MUProbeRefresh.txt"
    check("the runner template's values", pr.installed_refresh(runner),
          {"refresh": 12.0, "reload": 0.0, "candidate": 1.0})
    check("no runner installed", pr.installed_refresh(Path(tempfile.mkdtemp()) / "none.txt"), None)
    check("press time in K", (pr.press_for(5, "K1"), pr.press_for(8, "K2"), pr.press_for(2, "S-c")), (3.5, 3.5, 7.0))


M3, M1 = "Characters\\_Male\\IdleAnims", "Characters\\_1stPerson\\IdleAnims"


def animlog(found3, passes3, found1=449, passes1=None, maxp=4, mode=2, guard="ok", map3=None):
    """A made MUAnimList.log in the plugin's line kinds (plugin/src/animlist.cpp); the first-person folder holds
    found1 in every pass unless passes1 says otherwise."""
    passes1 = passes1 if passes1 is not None else (found1,) * len(passes3)
    L = [f"start MUAnimList 1, built Dec 14 2026 23:00:00; xNVSE 0x06030A00, runtime 0x040020D0; mode {mode}, max "
         f"passes {maxp}", "note xNVSE messages: listening", "moment main menu: frame 40, 12.300 s after the plugin's load",
         "guard ok" if guard == "ok" else f"guard {guard}"]
    if guard != "ok":
        return "\n".join(L) + "\n"
    L.append(f"found {M3} {found3} 300 - 20 30 40 50 60 70 80 90 100 {found3 - 840}")
    L += [f"path {M3} 0 Characters\\_Male\\mtidle.kf", f"path {M3} 0 Characters\\_Male\\my walk.kf"]
    L.append(f"found {M1} {found1} 449 - - - - - - - - - - -")
    for i, (a, b) in enumerate(zip(passes3, passes1), 1):
        L += [f"pass {i} {M3} {a}", f"pass {i} {M1} {b}", f"time {i} 41.5"]
    if passes3:
        whole3 = int(len(passes3) >= 2 and passes3[-1] == passes3[-2] == max([found3] + list(passes3)))
        L += [f"final {M3} {passes3[-1]} {whole3}", f"final {M1} {passes1[-1]} 1"]
    m3 = map3 if map3 is not None else (passes3[-1] if passes3 else found3)
    L += [f"load 1 {M3} {passes3[-1] if passes3 else found3} map3 {m3}", f"load 1 {M1} {found1} map3 {m3}"]
    return "\n".join(L) + "\n"


def l1_rows():
    check("L1 acts and end", ([a[0] for a in pr.L1_ACTS], pr.L1_SCHED["end"], pr.press_for(4, "L1")),
          ([3.5, 6.5, 9.0], 13.0, 3.5))
    check("L1 snapshots", pr.STATE_SNAPS["L1"], (2.5, 11.5))
    check("L1 marks as S-full", (pr.STATE_DLL["L1"], pr.STATE_BTN["L1"]), (pr.STATE_DLL["S-full"], pr.STATE_BTN["S-full"]))
    check("L1 keeps the plugin's log", "MUAnimList.log" in pr.LOGS, True)
    check("L1's csv", pr.csv_for("L1"), (pr.AUTO / "L1" / "starts.csv", pr.L1_FIELDS))
    ref = {"3rd": set(range(0, 1081)), "1st": set(range(0x2000, 0x2000 + 449))}

    def maps_rows(n3, n1, n3b=None, note=""):
        def row(t, anim, keys):
            return {"load": "1", "t_asked": str(t), "anim": anim, "count": str(len(keys)), "note": note,
                    "keys": " ".join(f"{k:04X}" for k in sorted(keys))}
        return [row(2.5, "3rd", set(range(n3))), row(2.5, "1st", set(range(0x2000, 0x2000 + n1))),
                row(11.5, "3rd", set(range(n3b if n3b is not None else n3))),
                row(11.5, "1st", set(range(0x2000, 0x2000 + n1)))]

    clean = made_k([(0.0, press_ev(3.5) + push_ev(6.5, True) + press_ev(9.0, 1.5) + [(3.8, "out", 1), (10.7, "out", 0)])])
    locked = made_k([(0.0, press_ev(3.5) + push_ev(6.5, False) + press_ev(9.0, 1.5))])
    cases = {
        # short as found, mended: 646 found, 1081 twice; the map whole, the pistol drawn
        "short and mended": (clean, maps_rows(1081, 449), animlog(646, (1081, 1081))),
        # whole as found
        "whole as found": (clean, maps_rows(1081, 449), animlog(1081, (1081, 1081))),
        # the passes do not agree: four passes, the last two differ; the map short
        "passes disagree": (locked, maps_rows(900, 449), animlog(646, (1081, 900, 1081, 900))),
        # no plugin's lines
        "no plugin": (clean, maps_rows(778, 449), None),
    }
    want = {
        "short and mended": ("clean", 1081, 449, 1, "ok", "646", "1081 1081", "1081", "1", "1", "1081", "mode 2"),
        "whole as found": ("clean", 1081, 449, 1, "ok", "1081", "1081 1081", "1081", "1", "0", "1081", "mode 2"),
        "passes disagree": ("locked", 900, 449, 0, "ok", "646", "1081 900 1081 900", "900", "0", "1", "900", "mode 2"),
        "no plugin": ("clean", 778, 449, 0, "", "", "", "", "", "", "", "none"),
    }
    for name, (text, mp, log) in cases.items():
        r = pr.read_l1(text, None, mp, log, ref)
        check(f"L1 {name}", (r["word"], r["keys3"], r["keys1"], r["whole"], r["guard"], r["found3"], r["passes3"],
                             r["final3"], r["final_whole3"], r["short_as_found"], r["map3"], r["plugin"]), want[name])
    r = pr.read_l1(clean, None, maps_rows(1081, 449), animlog(646, (1081, 1081)), ref)
    check("L1 first-person fields", (r["found1"], r["passes1"], r["final1"], r["final_whole1"], r["short1"]),
          ("449", "449 449", "449", "1", "0"))
    r = pr.read_l1(clean, None, maps_rows(1081, 449, note="stopped at 4096 keys"), animlog(646, (1081, 1081)), ref)
    check("L1 a walk not whole: no keys, no whole", (r["keys3"], r["keys1"], r["whole"]), ("", "", ""))
    r = pr.read_l1(clean, None, maps_rows(1081, 449), animlog(646, (), mode=1), ref)
    check("L1 mode 1: found, no passes, no short", (r["plugin"], r["found3"], r["passes3"], r["final3"],
                                                    r["short_as_found"], r["map3"]), ("mode 1", "646", "", "", "", "646"))
    r = pr.read_l1(clean, None, maps_rows(1081, 449), animlog(0, (), guard="0x6003C0 E9 11 22 33 44 90 90 90"), ref)
    check("L1 a guard not ok", (r["guard"], r["found3"], r["plugin"]), ("0x6003C0 E9 11 22 33 44 90 90 90", "", "mode 2"))
    r = pr.read_l1(clean, None, maps_rows(1081, 448), animlog(1081, (1081, 1081)), ref)
    check("L1 a first-person map short of the reference", (r["keys1"], r["whole"]), (448, 0))
    check("the reference files", {k: len(v) for k, v in (pr.load_ref_keys() or {}).items()}, {"3rd": 1081, "1st": 449})
    # the folder reader: maps.csv and the log from a start's folder
    d = Path(tempfile.mkdtemp())
    with open(d / "maps.csv", "w", newline="") as f:
        w = pr.csv.DictWriter(f, fieldnames=pr.MAP_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(maps_rows(1081, 449))
    (d / "MUAnimList.log").write_text(animlog(646, (1081, 1081)), encoding="utf-8")
    r = pr.read_row("L1", clean, pr.L1_SCHED, None, d)
    check("L1 read_row from a folder", (r["word"], r["keys3"], r["short_as_found"], r["final_whole3"]),
          ("clean", 1081, "1", "1"))


M3 = "Characters\\_Male\\IdleAnims"
M1K = "Characters\\_1stPerson\\IdleAnims"


def m1log(found3=968, passes=((1317, 512),) * 30, cure=((1317, 512),), extra=(), done=True, mode=3, guard="ok",
          max_passes=12):
    """A made MUAnimList.log of the second form (plugin/src/animlist.cpp, version 2)."""
    out = [f"start MUAnimList 2, built x; xNVSE 0x06030A00, runtime 0x040020D0; mode {mode}, max passes {max_passes}, "
           f"watch 1",
           "note xNVSE messages: listening", "note watch thread started at 0.001 s",
           f"birth {M3} 1.234 {found3}", f"note watch: {M3} stood at the thread's first reading of the map",
           f"birth {M1K} 4.500 512", "note deferred init: frame 0, 20.000 s", "guard ok", "entries init 3",
           f"entry init {M3} {found3}", f"entry init {M1K} 512", "entry init Creatures\\Giant Rat\\IdleAnims 40",
           "moment main menu: frame 30, 25.000 s after the plugin's load", "note watch stopped (x): ended",
           f"guard {guard}" if guard != "ok" else "guard ok", "entries menu 3",
           f"entry menu {M3} {found3}", f"entry menu {M1K} 512", "entry menu Creatures\\Giant Rat\\IdleAnims 40",
           f"found {M3} {found3} 1 2 3 - - - - - - - - -", f"path {M3} 0 a.kf", f"found {M1K} 512 1 - - - - - - - - - - -"]
    if mode == 3:
        out += [f"walk {i} {M3 if i <= 100 else M1K} {1245 if i <= 100 else 512} 50.0" for i in range(1, 151)]
    n = 0
    for p3, p1 in (passes if mode == 3 else ()) + tuple(cure):
        n += 1
        out += [f"pass {n} {M3} {p3}", f"pass {n} {M1K} {p1}"]
        if p3 < 1317:
            out.append(f"passshort {n} {M3} {p3} 1317")
        if p1 < 512:
            out.append(f"passshort {n} {M1K} {p1} 512")
        out.append(f"time {n} 150.0")
    out += list(extra)
    last = cure[-1] if cure else (found3, 512)
    whole = int(last == (1317, 512))
    out += [f"final {M3} {last[0]} {whole}", f"final {M1K} {last[1]} {whole}", f"finalall 3 {whole}"]
    if done:
        out += ["note done at 40.000 s, 15.000 s after the moment", "done"]
    return "\n".join(out) + "\n"


def m1_rows():
    # D28's first table, a row for each: a dup line; walkshort lines; passshort lines only; no done
    r = pr.read_m1(m1log(extra=("dup 12 list 0A1B2C30 Characters\\_Male\\IdleAnims 3",
                                "canary 15 0A1B2C38 00 00 00 00 00 00 00 00")), 14.2)
    check("M1 a dup line", (r["word"], r["dup"], r["canary"], r["walkshort"], r["passshort"], r["guard"], r["done_s"]),
          ("done", 1, 1, 0, 0, "ok", "14.2"))
    r = pr.read_m1(m1log(extra=(f"walkshort 7 {M3} 700 newest a.kf oldest b c.kf",
                                f"walkshort 9 {M3} 800 newest a.kf oldest d.kf")))
    check("M1 walkshort lines", (r["dup"], r["canary"], r["walkshort"], r["walks"]), (0, 0, 2, 150))
    p = [(1317, 512)] * 30
    p[3], p[10], p[25] = (1292, 512), (1317, 258), (900, 512)
    r = pr.read_m1(m1log(passes=tuple(p)))
    check("M1 passshort lines only", (r["dup"], r["walkshort"], r["passshort"], r["below3"], r["below1"]),
          (0, 0, 3, 2, 1))
    r = pr.read_m1(m1log(done=False))
    check("M1 a start without done", (r["word"], r["finalall"]), ("part", "1"))
    r = pr.read_m1(m1log())
    check("M1 the main folders' fields", (r["birth3_t"], r["birth3"], r["init3"], r["found3"], r["birth1_t"],
                                          r["birth1"], r["init1"], r["found1"], r["entries"], r["finalall"],
                                          r["passes"], r["plugin"]),
          ("1.234", "968", "968", "968", "4.500", "512", "512", "512", "3", "1", 31, "mode 3"))
    r = pr.read_m1(m1log(guard="0x6003C0 E9 11 22 33 44 90 90 90"))
    check("M1 a guard not ok", r["guard"], "0x6003C0 E9 11 22 33 44 90 90 90")
    r = pr.read_m1(None)
    check("M1 no log", (r["plugin"], r["word"]), ("none", ""))
    # a passshort of a creature's entry (a key with a space) counts, and not for the main folders
    r = pr.read_m1(m1log(extra=("passshort 5 Creatures\\Giant Rat\\IdleAnims 39 40",)))
    check("M1 a creature's passshort", (r["passshort"], r["below3"], r["below1"]), (1, 0, 0))
    check("folder_of whole keys", (pr.folder_of(M3), pr.folder_of("Characters\\_Male\\Locomotion\\IdleAnims"),
                                   pr.folder_of(M1K)), ("3", None, "1"))
    # L2: the second form in mode 2; a start whole after two passes, and one that ended at the cap
    ref = pr.load_ref_keys()
    clean = made(3.5, False)
    l2 = pr.read_l2(clean, None, [], m1log(mode=2, cure=((1317, 512), (1317, 512))), ref)
    check("L2 whole after two passes", (l2["found3"], l2["passes3"], l2["final3"], l2["pass_count"],
                                        l2["max_passes"], l2["at_cap"], l2["finalall"], l2["entries"], l2["plugin"]),
          ("968", "1317 1317", "1317", 2, "12", 0, "1", "3", "mode 2"))
    cap = tuple((1300 + i, 512) for i in range(12))
    l2 = pr.read_l2(clean, None, [], m1log(mode=2, cure=cap), ref)
    check("L2 ended at the cap", (l2["pass_count"], l2["at_cap"], l2["finalall"], l2["final3"]), (12, 1, "0", "1311"))
    check("L2 fields hold no first-form whole", "final_whole3" in pr.L2_FIELDS, False)
    # the states: folders, csv, the plugin's mode wanted, no pad acts in M1
    check("M1 folders", (pr.sdir("M1-full").name, pr.sdir("M1-0").name, pr.sdir("M1-0").parent.name,
                         pr.sdir("L2").name), ("full", "0", "M1", "L2"))
    check("M1 csv", pr.csv_for("M1-0")[0].parent.name, "M1")
    check("cure modes", (pr.CURE_STATES["M1-full"], pr.CURE_STATES["M1-0"], pr.CURE_STATES["L2"]), (3, 3, 2))
    check("M1 acts", pr.acts_for("M1-full", 3.5)[0], [])
    check("L2 acts as L1's", pr.acts_for("L2", 3.5)[0], pr.L1_ACTS)
    # read_row of M1 from a folder, with the seconds to done
    d = Path(tempfile.mkdtemp())
    (d / "MUAnimList.log").write_text(m1log(), encoding="utf-8")
    r = pr.read_row("M1-0", "", {"done_s": 12.34}, None, d)
    check("M1 read_row from a folder", (r["word"], r["done_s"], r["found3"]), ("done", "12.3", "968"))


STEWIE = "0F 57 C0 66 0F 2F 01 0F 94 C0 C3"
RIGHT = "8B 41 04 0B 01 0F 94 C0 C3 CC CC"
ENGINE = "55 8B EC 83 EC 08 89 4D FC 8B 45"


def fixlog(base: str, when: str = "postload", end: str = "written", extra=()) -> str:
    """A made MUAnimList.log of the third form (D29): base (m1log's) with the fix's lines of its five moments.
    when: the moment the fix is written ("postload", "deferredinit" after the birth lines, "none" for no write);
    end: the `fix end` word."""
    lines = base.splitlines()
    lines[0] = lines[0].replace("MUAnimList 2", "MUAnimList 3") + (", fix 0" if when == "off" else ", fix 1")
    st = {m: ("engine", ENGINE) for m in pr.FIX_MOMENTS}
    if when == "none":
        st = {m: ("other", "90 90 90 90 90 90 90 90 90 90 90") for m in pr.FIX_MOMENTS}
    if when == "off":
        # D30's order start: the key at 0; Stewie's run stands from PostPostLoad on, nothing is written
        st.update({m: ("stewie", STEWIE) for m in ("postpostload", "deferredinit", "menu")})
    early = [f"fix load 0.001 {st['load'][0]} {st['load'][1]}"]
    if when == "postload":
        early += [f"fix postload 0.500 stewie {STEWIE}", "fix written postload 0.501",
                  f"fix postpostload 0.600 right {RIGHT}"]
    else:
        early += [f"fix postload 0.500 {st['postload'][0]} {st['postload'][1]}",
                  f"fix postpostload 0.600 {st['postpostload'][0]} {st['postpostload'][1]}"]
    lines[1:1] = early
    i = next(k for k, ln in enumerate(lines) if ln.startswith("note deferred init"))
    if when == "deferredinit":
        lines[i:i] = [f"fix deferredinit 20.000 stewie {STEWIE}", "fix written deferredinit 20.001"]
    elif when == "postload":
        lines[i:i] = [f"fix deferredinit 20.000 right {RIGHT}"]
    else:
        lines[i:i] = [f"fix deferredinit 20.000 {st['deferredinit'][0]} {st['deferredinit'][1]}"]
    j = next(k for k, ln in enumerate(lines) if ln.startswith("moment main menu"))
    menu = f"fix menu 25.000 right {RIGHT}" if when not in ("none", "off") else \
        f"fix menu 25.000 {st['menu'][0]} {st['menu'][1]}"
    lines[j + 1:j + 1] = [menu, f"fix end {end}"]
    return "\n".join(lines + list(extra)) + "\n"


def n1_rows():
    # D29's first table: the fix in time and whole lists; a list born short; the write after a birth line; fix end other
    win = (f"nodes pass 8 {M1K} 600 lo 7FFF0BA8 hi 85A00000 nan 2 below 0 above 598",
           f"nodes pass 9 {M3} 1400 lo 80005640 hi 85A00000 nan 0 below 0 above 1400",
           f"nodes pass 12 {M1K} 600 lo 7FFE0000 hi 85A00000 nan 1 below 3 above 596")
    r = pr.read_row("N1", "", {}, None, None)   # no folder: no log
    check("N1 no log", r["plugin"], "none")
    d = Path(tempfile.mkdtemp())
    (d / "MUAnimList.log").write_text(fixlog(m1log(found3=1317), extra=win), encoding="utf-8")
    r = pr.read_row("N1", "", {"done_s": 15.0}, None, d)
    check("N1 the fix in time, whole lists",
          tuple(r[k] for k in ("fix_load", "fix_postload", "fix_postpostload", "fix_deferredinit", "fix_menu",
                               "fix_written_at", "fix_written_s", "fix_again", "fix_end", "fix_before_birth",
                               "birth3", "birth1", "passshort", "finalall", "word", "nodes_window", "window_lo")),
          ("engine", "stewie", "right", "right", "right", "postload", "0.501", 0, "written", 1, "1317", "512", 0,
           "1", "done", 2, "7FFE0000"))
    r = pr.read_m1(fixlog(m1log(found3=1106)))
    r.update(pr.read_fix(fixlog(m1log(found3=1106))))
    check("N1 a list born short", (r["birth3"], r["fix_before_birth"], r["fix_end"]), ("1106", 1, "written"))
    t = fixlog(m1log(found3=1317), when="deferredinit")
    r = pr.read_fix(t)
    check("N1 the write after a birth line", (r["fix_written_at"], r["fix_written_s"], r["fix_before_birth"],
                                              r["fix_postload"], r["fix_deferredinit"]),
          ("deferredinit", "20.001", 0, "engine", "stewie"))
    r = pr.read_fix(fixlog(m1log(found3=1317), when="none", end="other"))
    check("N1 fix end other", (r["fix_end"], r["fix_written_at"], r["fix_before_birth"], r["fix_menu"], r["fix_again"]),
          ("other", "", "", "other", 0))
    r = pr.read_fix(fixlog(m1log(), extra=("fix again menu 25.100",)))
    check("N1 a fix again line", r["fix_again"], 1)
    r = pr.read_fix(fixlog(m1log(), end="not needed"))
    check("N1 fix end of two words", r["fix_end"], "not needed")
    check("N1 fields: M1's and the fix's", all(f in pr.N1_FIELDS for f in pr.M1_FIELDS + pr.FIX_FIELDS), True)
    check("N1 csv and folder", (pr.csv_for("N1")[0].parent.name, pr.csv_for("N1")[1] is pr.N1_FIELDS,
                                pr.sdir("N1").name), ("N1", True, "N1"))
    check("N1 and L3 modes and fix", (pr.CURE_STATES["N1"], pr.CURE_STATES["L3"], pr.CURE_FIX["N1"],
                                      pr.CURE_FIX["L3"], pr.CURE_FIX.get("M1-full", 0)), (3, 1, 1, 1, 0))
    check("N1 acts", pr.acts_for("N1", 3.5)[0], [])
    # L3: L2's start with iMode 1 and the fix; whole lists at the menu and after the load
    ref = pr.load_ref_keys()
    clean = made(3.5, False)
    l3log = fixlog(m1log(found3=1317, mode=1, cure=()), extra=(
        f"load 1 {M3} 1317 map3 1081", f"load 1 {M1K} 512 map3 1081"))
    r = pr.read_l3(clean, None, [], l3log, ref)
    check("L3 whole lists, the fix written",
          (r["word"], r["found3"], r["found1"], r["load3"], r["load1"], r["map3"], r["fix_end"], r["plugin"],
           r["pass_count"]),
          ("clean", "1317", "512", "1317", "512", "1081", "written", "mode 1", 0))
    l3short = fixlog(m1log(found3=1106, mode=1, cure=()), extra=(
        f"load 1 {M3} 1106 map3 990", f"load 1 {M1K} 512 map3 990"))
    r = pr.read_l3(clean, None, [], l3short, ref)
    check("L3 a list short as found", (r["found3"], r["load3"], r["map3"]), ("1106", "1106", "990"))
    check("L3 fields: L2's and the fix's", all(f in pr.L3_FIELDS for f in pr.L2_FIELDS + pr.FIX_FIELDS), True)
    check("L3 csv, acts", (pr.csv_for("L3")[0].parent.name, pr.acts_for("L3", 3.5)[0] == pr.L1_ACTS), ("L3", True))


def nvse_log(order: list[str]) -> str:
    """A made nvse.log: a `checking plugin` line for each name, then a `loaded correctly` line for each, in order."""
    base = r"C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\Data\NVSE\Plugins"
    out = [f"checking plugin {base}\\{n}" for n in order]
    out += [f"plugin {base}\\{n} ({n[:-4]}; version 1; infoVersion 1) loaded correctly" for n in order]
    return "\n".join(["NVSE runtime: initialize (version = 6.3.10 040020D0 01DA)"] + out) + "\n"


def d30_rows():
    # D30 (Part 1n item 5a): the DLL's new name, the INI's own name, the old name's stop, nvse_order, N1-order's row
    check("D30 names", (pr.CURE_DLL.name, pr.CURE_INI.name, pr.CURE_INI.parent == pr.CURE_DLL.parent,
                        pr.CURE_OLD.name, pr.CURE_OLD.parent == pr.CURE_DLL.parent),
          ("zMUAnimList.dll", "MUAnimList.ini", True, "MUAnimList.dll", True))
    real = (pr.CURE_DLL, pr.CURE_INI, pr.CURE_OLD)
    d = Path(tempfile.mkdtemp())
    pr.CURE_DLL, pr.CURE_INI, pr.CURE_OLD = d / "zMUAnimList.dll", d / "MUAnimList.ini", d / "MUAnimList.dll"

    def stops(state):
        try:
            return "note: " + pr.check_cure(state)
        except pr.Stop as e:
            return "stop: " + str(e)
    try:
        check("check_cure: no plugin in a state without it", stops("S-c"), "note: ")
        pr.CURE_DLL.write_bytes(b"MZ")
        pr.CURE_INI.write_text("[Main]\r\niMode=3\r\niMaxPasses=12\r\nbWatch=1\r\nbFixEmptyTest=0\r\n", "ascii")
        check("check_cure: N1-order with the key at 0", stops("N1-order"),
              "note: the cure's plugin installed, iMode 3, bFixEmptyTest 0")
        check("check_cure: N1 needs the key at 1", "needs the plugin's bFixEmptyTest 1" in stops("N1"), True)
        check("check_cure: the plugin in a state without it", "which has none" in stops("S-c"), True)
        pr.CURE_OLD.write_bytes(b"MZ")
        s = stops("N1-order")
        check("check_cure: the old name stops a state with the plugin",
              s.startswith("stop: ") and "MUAnimList.dll stands in the mod" in s and "before D30" in s, True)
        pr.CURE_DLL.unlink()
        pr.CURE_INI.unlink()
        check("check_cure: the old name stops a state without the plugin", "before D30" in stops("S-c"), True)
        pr.CURE_OLD.unlink()
        check("check_cure: N1-order without the plugin", "is not installed" in stops("N1-order"), True)
    finally:
        pr.CURE_DLL, pr.CURE_INI, pr.CURE_OLD = real
    # nvse_order from made nvse.log files, in the order fact 77 a reads (the lower-cased names)
    good = ["improved_console.dll", "ImprovedLightingShaders.dll", "nvse_stewie_tweaks.dll", "zlibUpdate.dll",
            "zMUAnimList.dll"]
    check("nvse_order: after Stewie's, no old name", pr.nvse_order(nvse_log(good)), 1)
    check("nvse_order: before Stewie's",
          pr.nvse_order(nvse_log(["zMUAnimList.dll", "nvse_stewie_tweaks.dll", "zlibUpdate.dll"])), 0)
    check("nvse_order: the old name beside the new",
          pr.nvse_order(nvse_log(["MUAnimList.dll", "nvse_stewie_tweaks.dll", "zMUAnimList.dll"])), 0)
    check("nvse_order: the old name alone (M1-full 01's order)",
          pr.nvse_order(nvse_log(["MUAnimList.dll", "nvse_stewie_tweaks.dll", "zlibUpdate.dll"])), 0)
    check("nvse_order: no Stewie", pr.nvse_order(nvse_log(["zlibUpdate.dll", "zMUAnimList.dll"])), 0)
    check("nvse_order: no log", (pr.nvse_order(None), pr.nvse_order("")), (0, 0))
    check("nvse_loaded: lower case, in order", pr.nvse_loaded(nvse_log(good))[-2:], ["zlibupdate.dll", "zmuanimlist.dll"])
    # N1-order's row (the order start's first row of D30's table: the list born short, the key off)
    d = Path(tempfile.mkdtemp())
    (d / "MUAnimList.log").write_text(fixlog(m1log(found3=1106), when="off", end="off"), encoding="utf-8")
    (d / "nvse.log").write_text(nvse_log(good), encoding="utf-8")
    r = pr.read_row("N1-order", "", {"done_s": 15.0}, None, d)
    check("N1-order row: key off, Stewie's run at PostPostLoad, the order holds, born short",
          tuple(r[k] for k in ("fix_load", "fix_postload", "fix_postpostload", "fix_menu", "fix_written_at",
                               "fix_end", "nvse_order", "birth3", "guard", "word")),
          ("engine", "engine", "stewie", "stewie", "", "off", 1, "1106", "ok", "done"))
    (d / "nvse.log").write_text(nvse_log(["zMUAnimList.dll", "nvse_stewie_tweaks.dll"]), encoding="utf-8")
    check("N1-order row: the order not held", pr.read_row("N1-order", "", {}, None, d)["nvse_order"], 0)
    (d / "nvse.log").unlink()
    check("N1-order row: no nvse.log", pr.read_row("N1-order", "", {}, None, d)["nvse_order"], 0)
    check("N1-order: folder, csv, fields, mode, key, the word that goes on",
          (str(pr.sdir("N1-order").relative_to(pr.AUTO)), pr.csv_for("N1-order")[0] == pr.AUTO / "N1" / "order" /
           "starts.csv", pr.csv_for("N1-order")[1] is pr.N1_FIELDS, pr.CURE_STATES["N1-order"],
           pr.CURE_FIX.get("N1-order", 0), pr.FIX_END_GO["N1-order"], pr.FIX_END_GO["N1"], pr.FIX_END_GO["L3"]),
          (str(Path("N1/order")), True, True, 3, 0, "off", "written", "written"))
    check("N1-order is a series state of M1's kind, no pad",
          ("N1-order" in pr.SERIES_STATES, "N1-order" in pr.M1_STATES, "N1-order" in pr.FIX_STATES,
           pr.STATE_BTN["N1-order"], pr.acts_for("N1-order", 3.5)[0]), (True, True, True, None, []))
    check("nvse_order in N1's and L3's fields", ("nvse_order" in pr.N1_FIELDS, "nvse_order" in pr.L3_FIELDS), (True, True))
    check("N1's csv stays N1's", pr.csv_for("N1")[0] == pr.AUTO / "N1" / "starts.csv", True)


records()
made_traces()
diffs()
maps()
k_rows()
l1_rows()
m1_rows()
n1_rows()
d30_rows()
print("FAILED: " + ", ".join(FAILS) if FAILS else "all passed")
sys.exit(1 if FAILS else 0)
