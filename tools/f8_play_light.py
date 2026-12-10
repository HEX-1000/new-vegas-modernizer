"""F8 play CSV: light over the log's clock, per 60 s window, and the indoor rows that miss the outdoor check."""
import collections
import csv
import statistics
import sys


def line(vals):
    if not vals:
        return "-"
    return f"{min(vals):3d} {int(statistics.median(vals)):3d} {max(vals):3d} (n {len(vals)})"


def main():
    rows = list(csv.DictReader(open(sys.argv[1], newline="")))
    win = collections.defaultdict(lambda: {"p": [], "n": [], "in": 0, "scaled": 0, "seen": 0})
    for r in rows:
        w = int(float(r["t"]) // 60)
        light = int(float(r["light"]))
        if r["out"] != "1":
            win[w]["in"] += 1
            continue
        if r["who"] == "2":
            win[w]["p"].append(light)
            if r["why"] == "0":
                win[w]["scaled"] += 1
                if float(r["v"]) > 0:
                    win[w]["seen"] += 1
        elif r["who"] == "0":
            win[w]["n"].append(light)
    print("window  player's light min med max      NPC targets' light min med max   indoor rows  player scaled / seen")
    for w in sorted(win):
        d = win[w]
        print(f"{w * 60:5d} s  {line(d['p']):28s}  {line(d['n']):28s}  {d['in']:5d}   {d['scaled']:4d} / {d['seen']:4d}")

    print("\nNPC targets' light, all outdoor NPC-to-NPC rows:")
    c = collections.Counter()
    for r in rows:
        if r["who"] == "0" and r["out"] == "1":
            c[min(int(float(r["light"])) // 10 * 10, 100)] += 1
    print("  " + ", ".join(f"{lo}: {n}" for lo, n in sorted(c.items())))

    print("\nindoor rows (why 4) with a seen target, by looker and (alert, combat):")
    c = collections.Counter()
    for r in rows:
        if r["why"] == "4" and r["seen"] == "1":
            c[(r["looker"], r["alert"], r["combat"])] += 1
    for key, n in c.most_common(12):
        print(f"  {key}: {n}")


main()
