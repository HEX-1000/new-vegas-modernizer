"""Summarise NVCombat_sight.csv per condition window of reference/wildcard/f8/conditions.json (NPCs FF002420.. : who 2 rows)."""
import csv, json, sys, collections
CSV = r"C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\NVCombat_sight.csv"
cond = json.load(open(r"D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\f8\conditions.json"))
rows = list(csv.DictReader(open(CSV)))
ids = sys.argv[1:] or ["FF002420","FF002426","FF00242A","FF00242B","FF00242C","FF00242D","FF00242E"]
for name, w in cond.items():
    print(f"== {name} (t {w['t0']:.0f}-{w['t1']:.0f})")
    for i in ids:
        rs = [r for r in rows if r["who"]=="2" and r["looker"]==i and w["t0"]<=float(r["t"])<=w["t1"]]
        if not rs: print(f"  {i}: no rows"); continue
        n=len(rs); seen=sum(r["seen"]=="1" for r in rs)
        vs=[float(r["v"]) for r in rs]; lt=[float(r["light"]) for r in rs]
        sn=sum(r["sneaking"]=="1" for r in rs)
        print(f"  {i} dist {float(rs[0]['dist']):6.0f} rows {n:3d} seen {seen:3d} light {min(lt):.0f}-{max(lt):.0f} v {min(vs):.0f}..{max(vs):.0f} sneaking {sn}/{n} los {sum(r['los']=='1' for r in rs)} out {sum(r['out']=='1' for r in rs)}")
