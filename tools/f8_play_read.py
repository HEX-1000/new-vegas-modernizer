"""Read the F8 play's NVCombat_sight.csv: callers, why codes, and whether the scale changed who is seen.

For a scaled row (why 0) the formula got dist / k. The value without the scale is rebuilt from the row's own
terms: every term carries the distance factor d = (1 - x / DMAX) ** EXP, so with r = d(dist) / d(dist / k):
sight0 = sight * r, sound0 = sound * r, pterm0 = (pterm + 0.5 * sneaking * sval) * r - 0.5 * sneaking * sval.
"""
import collections
import csv
import sys

DMAX = 6132.0
EXP = 5.0
UNIT_M = 0.0143


def dfac(x):
    return max(0.0, 1.0 - x / DMAX) ** EXP


def band(light):
    if light >= 70:
        return "day(70+)"
    if light <= 15:
        return "night(<=15)"
    return "between"


def main():
    path = sys.argv[1]
    rows = list(csv.DictReader(open(path, newline="")))
    t = [float(r["t"]) for r in rows]
    print(f"rows {len(rows)}, t {min(t):.1f} to {max(t):.1f} s")

    print("\nfrom x who:")
    c = collections.Counter((r["from"], r["who"]) for r in rows)
    for key, n in sorted(c.items()):
        print(f"  {key[0]} who {key[1]}: {n}")

    print("\nwhy x who:")
    c = collections.Counter((r["who"], r["why"]) for r in rows)
    for key, n in sorted(c.items()):
        print(f"  who {key[0]} why {key[1]}: {n}")

    print("\nout x who (1 outdoors):")
    c = collections.Counter((r["who"], r["out"]) for r in rows)
    for key, n in sorted(c.items()):
        print(f"  who {key[0]} out {key[1]}: {n}")

    for who, label in (("2", "the player as target"), ("0", "NPC to NPC (one row in 20)")):
        print(f"\n== {label}, scaled rows (why 0) ==")
        stat = collections.defaultdict(lambda: collections.Counter())
        far = collections.defaultdict(float)
        lookers = collections.defaultdict(set)
        sneak_far = collections.defaultdict(float)
        beyond_dmax = collections.Counter()
        dist_hist = collections.defaultdict(lambda: collections.Counter())
        for r in rows:
            if r["who"] != who or r["why"] != "0":
                continue
            dist = float(r["dist"])
            k = float(r["k"])
            light = int(float(r["light"]))
            b = band(light)
            v = float(r["v"])
            sneaking = int(r["sneaking"])
            sval = float(r["sval"])
            ds = dfac(dist / k)
            d0 = dfac(dist)
            ratio = d0 / ds if ds > 0 else 0.0
            half = 0.5 * sneaking * sval
            v0 = -35.0 + float(r["sight"]) * ratio + float(r["sound"]) * ratio + (float(r["pterm"]) + half) * ratio - half
            stat[b]["rows"] += 1
            if v > 0:
                stat[b]["seen with the scale"] += 1
                bucket = int(dist // 1000) * 1000
                dist_hist[b][bucket] += 1
                if v0 <= 0:
                    stat[b]["seen only because of the scale"] += 1
                    lookers[b].add(r["looker"])
                    if dist > far[b]:
                        far[b] = dist
                    if sneaking and dist > sneak_far[b]:
                        sneak_far[b] = dist
                    if dist >= DMAX:
                        beyond_dmax[b] += 1
                else:
                    stat[b]["seen without it too"] += 1
            else:
                stat[b]["not seen"] += 1
        for b in ("day(70+)", "between", "night(<=15)"):
            s = stat[b]
            if not s:
                print(f"  {b}: no rows")
                continue
            print(f"  {b}: " + ", ".join(f"{k2} {n}" for k2, n in s.items()))
            if far[b]:
                print(f"     farthest seen only because of the scale: {far[b]:.0f} units ({far[b] * UNIT_M:.0f} m); "
                      f"lookers {len(lookers[b])}; sneaking target farthest {sneak_far[b]:.0f} units; "
                      f"at or beyond Dmax {beyond_dmax[b]}")
            if dist_hist[b]:
                print("     seen rows by distance: " + ", ".join(
                    f"{lo}-{lo + 999}: {n}" for lo, n in sorted(dist_hist[b].items())))

    print("\n== light of player-as-target rows outdoors (all why) ==")
    c = collections.Counter()
    for r in rows:
        if r["who"] == "2" and r["out"] == "1":
            light = int(float(r["light"]))
            c[min(light // 10 * 10, 100)] += 1
    print("  " + ", ".join(f"{lo}: {n}" for lo, n in sorted(c.items())))

    print("\n== k values used (why 0) ==")
    c = collections.Counter()
    for r in rows:
        if r["why"] == "0":
            c[round(float(r["k"]) * 2) / 2] += 1
    print("  " + ", ".join(f"k {kk:g}: {n}" for kk, n in sorted(c.items())))

    print("\n== NPC to NPC rows at 6,132 units or more (reach the formula only through hook B) ==")
    n_all = n_seen = n_v = 0
    for r in rows:
        if r["who"] == "0" and float(r["dist"]) >= DMAX:
            n_all += 1
            if r["seen"] == "1":
                n_seen += 1
                if float(r["v"]) > 0:
                    n_v += 1
    print(f"  rows {n_all}, seen (line of sight in the cone) {n_seen}, v above 0 {n_v}")

    print("\n== the player's own look (who 1) ==")
    c = collections.Counter(r["why"] for r in rows if r["who"] == "1")
    print("  why: " + ", ".join(f"{w}: {n}" for w, n in sorted(c.items())))

    print("\n== combat flag among rows where the player is seen only because of the scale ==")
    c = collections.Counter()
    for r in rows:
        if r["who"] == "2" and r["why"] == "0" and float(r["v"]) > 0:
            c[(r["alert"], r["combat"])] += 1
    print("  (alert, combat): " + ", ".join(f"{a}: {n}" for a, n in sorted(c.items())))


main()
