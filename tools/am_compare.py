"""Compare Another Millenia guns with vanilla peers (reads reference/weapons/am_dps.csv from am_dps.py).

Peer: the vanilla gun (base game, DLC, GRA) with the highest DPS of the same ammo list, class
(pistol: anim 3-4, rifle: 5-7, heavy: 8-9) and fire mode (automatic or not). A normal AM gun is compared with
vanilla normal guns only; an AM unique with all vanilla guns. Unique: editor ID has 'Unique' or ends in U<digit>.
Falls back to the same ammo and fire mode in any class, then to the same class and fire mode with any ammo.
Flag: DPS above LIMIT times the peer's.
"""
import csv
import re
from pathlib import Path

LIMIT = 1.15
SRC = Path(__file__).resolve().parent.parent / "reference" / "weapons" / "am_dps.csv"
V = {"falloutnv.esm", "deadmoney.esm", "honesthearts.esm", "oldworldblues.esm", "lonesomeroad.esm",
     "gunrunnersarsenal.esm"}
AM = {"mil.esp", "mil_add-on.esp", "mil-shop.esp", "another millenia+addon compat.esp"}


def cls(r):
    a = int(r["anim"])
    return "pistol" if a in (3, 4) else "rifle" if a in (5, 6, 7) else "heavy"


def unique(r):
    return bool(re.search(r"Unique|U\d+$", r["edid"]))


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    for r in rows:
        r["dps"] = float(r["dps"])
        r["c"] = cls(r)
        r["u"] = unique(r)
    van = [r for r in rows if r["origin"] in V]
    out = []
    for r in (x for x in rows if x["origin"] in AM):
        pool = van if r["u"] else [v for v in van if not v["u"]]
        peer, how = None, ""
        for how, test in (("same", lambda v: v["ammo"] == r["ammo"] and v["c"] == r["c"] and v["auto"] == r["auto"]),
                          ("ammo", lambda v: v["ammo"] == r["ammo"] and v["auto"] == r["auto"]),
                          ("class", lambda v: v["c"] == r["c"] and v["auto"] == r["auto"])):
            cand = [v for v in pool if test(v)]
            if cand:
                peer = max(cand, key=lambda v: v["dps"])
                break
        ratio = r["dps"] / peer["dps"] if peer and peer["dps"] else 0.0
        out.append((ratio, r, peer, how))
    out.sort(key=lambda t: -t[0])
    dst = SRC.with_name("am_compare.csv")
    fh = open(dst, "w", newline="", encoding="utf-8")
    w = csv.writer(fh)
    w.writerow(["ratio", "flag", "edid", "name", "unique", "ammo", "class", "auto", "cbd", "dmg", "sps", "dps",
                "peer", "peer_dps", "match"])
    for ratio, r, p, how in out:
        w.writerow(["%.2f" % ratio, "X" if ratio > LIMIT else "", r["edid"], r["name"], int(r["u"]), r["ammo"],
                    r["c"], r["auto"], r["cbd"], r["cbd_dmg"], "%.2f" % float(r["sps"]), "%.1f" % r["dps"],
                    p["name"] if p else "", "%.1f" % p["dps"] if p else "", how])
    fh.close()
    print(dst, len(out), "AM guns,", sum(t[0] > LIMIT for t in out), "above", LIMIT)


if __name__ == "__main__":
    main()
