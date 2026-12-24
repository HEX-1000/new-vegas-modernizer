"""Test of tools/f7_table.py's rules on made-up bases and lines (version 47), and a check of the written table's form.

    python tools/test_f7_table.py
"""
import collections
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f7_table as ft  # noqa: E402

FAILS = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def stops(fn, *a):
    try:
        fn(*a)
    except SystemExit:
        return True
    return False


def main():
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "src.txt"
        src.write_text("; a comment\nG | ncr_trooper | * | ncr | soldier | f\nG | raider | Raider | raider | raider | g\n"
                       "N | ncr | f | Abbott\n", encoding="utf-8")
        g, n, w, t, q = ft.read_src(src)
        check("a G line has a class", g == [["ncr_trooper", "*", "ncr", "soldier", "f"],
                                            ["raider", "Raider", "raider", "raider", "g"]] and n == [["ncr", "f", "Abbott"]])
        for bad in ("G | raider | Raider | raider | raider", "G | raider | Raider | raider | raider | x"):
            src.write_text(bad + "\n", encoding="utf-8")
            check("stops at: " + bad, stops(ft.read_src, src))

    rule = {("ncr", "*"): "ncr", ("ncr", "Scout"): "scout", ("raider", "Raider"): "raider"}
    check('"*" takes every full name of its kind, a line with the name goes first, no other kind',
          ft.band_of(rule, "ncr", "Trooper") == "ncr" and ft.band_of(rule, "ncr", "Scout") == "scout" and
          ft.band_of(rule, "raider", "Cook-Cook") is None and ft.band_of(rule, "robot", "Trooper") is None)

    # template, template flags, ACBS flags, health; 100 is a leveled list
    npcs = {1: (0, 0, 0, 50), 2: (1, 1, 1, 0), 3: (100, 1, 0, 50), 4: (3, 1, 0, 50), 5: (3, 2, 0, 50), 6: (100, 0, 0, 50),
            7: (8, 1, 0, 50), 8: (7, 1, 0, 50), 9: (77, 1, 0, 50), 10: (1, 2, 0, 0), 11: (12, 2, 0, 90), 12: (0, 0, 0, 0),
            100: None}
    got = {g: ft.traits(g, npcs) for g in npcs if g != 100}
    check("traits: his own, a template's, a template's without the flag",
          got[1] == ("npc", 1) and got[2] == ("npc", 1) and got[5] == ("npc", 5))
    check("traits from a leveled list: directly, through a template, whatever the flags of the direct one say",
          got[3][0] == got[4][0] == got[6][0] == "list")
    check("traits: a ring of templates ends, a template that is not in the load order is no list",
          got[7][0] == got[8][0] == "npc" and got[9] == ("npc", 9))
    check("health: his own, the template's with the flag \"use stats\", unknown",
          [ft.health(g, npcs) for g in (1, 2, 10, 11, 55)] == [50, 0, 50, 0, None])
    check("a corpse: no health, or the name says so; not a Dead Horse, not health worked out by level",
          ft.is_corpse("A", "Boomer", 0) and ft.is_corpse("DEADRaider1", "Viper", None) and
          ft.is_corpse("X", "Dead Prospector", 40) and not ft.is_corpse("NVDLC02DeadHorse1", "Dead Horse", 40) and
          not ft.is_corpse("Boomer1", "Boomer", None))
    check("a child by his race", ft.is_child("CaucasianChild") and not ft.is_child("Caucasian"))
    check("one person: only by a \"*\" line, placed once, a name fewer than three have",
          ft.is_person(False, True, 1) and not ft.is_person(True, True, 1) and not ft.is_person(False, False, 1) and
          not ft.is_person(False, True, 3))

    counts = collections.Counter(ncr=3, marked=2)
    check("a band with two bases left stays out, one with three stays, one with none stays out",
          ft.small_bands(["ncr", "marked", "sorrows"], counts) == ["marked", "sorrows"])
    sexes = {("ncr", "m"): 5, ("ncr", "f"): 1, ("legion", "m"): 9, ("pg", "m"): 3}
    names = {("ncr", "m"): 12, ("ncr", "f"): 8, ("legion", "m"): 12, ("pg", "m"): 4}
    check("names: enough; no names for a sex without bases is no error",
          ft.name_gaps(["ncr", "legion", "pg"], sexes, names) == [])
    check("names: a band without names for a sex it has bases of is an error; one name short too",
          ft.name_gaps(["ncr", "legion", "pg"], sexes, {("ncr", "m"): 11, ("legion", "m"): 12, ("pg", "m"): 4}) ==
          [("ncr", "m", 11, 12), ("ncr", "f", 0, 8)])

    # the table as written
    rows = [x.split("\t") for x in (HERE.parent / "plugin" / "NVCombat_Rivals.txt").read_text(encoding="utf-8").splitlines()
            if x and not x.startswith(";")]
    bands = {r[1]: r for r in rows if r[0] == "B"}
    bases = collections.Counter(r[3] for r in rows if r[0] == "E")
    named = {r[1] for r in rows if r[0] == "N"}
    check(f"the table: {len(bands)} bands with a class, each with three bases or more and with names, no other band",
          all(len(r) == 4 and r[3] in ("g", "f") for r in bands.values()) and set(bases) == set(bands) == named and
          min(bases.values()) >= ft.MIN_BASES)
    check("the table: version 41's six bands are gangs", all(bands[b][3] == "g" for b in ft.PROBE))
    check("the table: no Legion band (version 49)", "legion" not in bands)
    print("ALL PASSED" if not FAILS else f"{len(FAILS)} FAILED")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
