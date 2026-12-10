"""F8: check NVCombat_sight.csv against the sight formula, and with [Sight] on, that the scale did what it should.

For every row whose target is seen, the formula's sight and Perception terms are computed again from the row's
own arguments at the distance the formula got: the logged distance divided by k when `why` is 0 (scaled), the
logged distance otherwise. The formula as session 1 fitted it (docs/feature-plan.md, F8, "After measurement
session 1"; tools/f8_ranges.py):

    d     = (1 - x / Dmax) ** 5          Dmax 6,132 outdoors, 3,066 indoors
    sight = d * light * 1.4 * (1 + 0.01 * moving + 0.2 * running)
    pterm = ((10 + 8 * per) * d * (1 + 0.2 * alert - 0.4 * combat) - sneaking * sval) * 0.5

Rows of a sleeping or ambushing looker, a large target or a Stealth Boy do not fit these lines (their arguments
are not logged); they show up as misses, so a few misses near an NPC who sleeps are not a fault of the scale.

    python tools/f8_check.py <csv> [--t0 SECONDS] [--t1 SECONDS]

Prints, per caller (`from`) and `why`: rows, how many fit (within 0.05 or 0.5 %), the k seen, and the first misses.
Then, for the player as target, the `why` counts: with bOn 1 every seen row outdoors should be `why` 0 (scaled),
and the player's own look (`from` 0096C5BB, `who` 1) `why` 8 while bPlayerLooks is 0.
"""
import argparse
import collections
import csv
from dataclasses import dataclass, field


@dataclass
class Group:
    rows: int = 0
    fit: int = 0
    ks: set = field(default_factory=set)
    misses: list = field(default_factory=list)


def expected(r, dist):
    out = r["out"] == "1"
    dmax = 6132.0 if out else 3066.0
    base = max(0.0, 1.0 - dist / dmax)
    d = base ** 5
    light = int(r["light"])
    sight = d * light * 1.4 * (1 + 0.01 * int(r["moving"]) + 0.2 * int(r["running"]))
    m = 1 + 0.2 * int(r["alert"]) - 0.4 * int(r["combat"])
    pterm = ((10 + 8 * int(r["per"])) * d * m - int(r["sneaking"]) * int(r["sval"])) * 0.5
    return sight, pterm


def close(a, b):
    return abs(a - b) <= max(0.05, 0.005 * abs(b))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--t0", type=float, default=-1e9)
    p.add_argument("--t1", type=float, default=1e9)
    a = p.parse_args()
    groups = collections.defaultdict(Group)
    whys = collections.Counter()
    for r in csv.DictReader(open(a.csv)):
        t = float(r["t"])
        if not (a.t0 <= t <= a.t1):
            continue
        whys[(r["from"], r["who"], r["why"])] += 1
        if r["seen"] != "1" or r["inv"] == "1":
            continue
        k = float(r["k"]) if r["why"] == "0" else 1.0
        if k <= 0:
            continue
        s, pt = expected(r, float(r["dist"]) / k)
        g = groups[(r["from"], r["why"])]
        g.rows += 1
        g.ks.add(round(k, 2))
        if close(float(r["sight"]), s) and close(float(r["pterm"]), pt):
            g.fit += 1
        elif len(g.misses) < 3:
            g.misses.append(f"t {r['t']} {r['looker']}->{r['target']} dist {r['dist']} k {k:g} sight {r['sight']} "
                        f"(formula {s:.3f}) pterm {r['pterm']} (formula {pt:.3f})")
    print("seen rows: from, why: rows, fit, k values")
    for key in sorted(groups):
        g = groups[key]
        n, ok, ks, miss = g.rows, g.fit, g.ks, g.misses
        print(f"  {key[0]} why {key[1]}: {n} rows, {ok} fit ({100.0 * ok / n:.1f} %), k {sorted(ks)}")
        for m in miss:
            print("     miss: " + m)
    print("all rows: from, who, why: rows (why 0 scaled, 1 off, 2 not seen, 3 Stealth Boy, 4 indoors, 5 sneaking with "
          "bSneaking 0, 6 beyond fMaxRange, 7 k 1, 8 the player looks or the looker unread)")
    for key in sorted(whys):
        print(f"  {key[0]} who {key[1]} why {key[2]}: {whys[key]}")


if __name__ == "__main__":
    main()
