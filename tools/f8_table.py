"""F8: player-as-target rows of the F8 NPCs, grouped by distance rung, sneaking and light bucket (whole CSV, t > 290)."""
import csv, collections
CSV = r"C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\NVCombat_sight.csv"
rungs = {"FF002420":700,"FF001128":1400,"FF00242A":2800,"FF00242B":4200,"FF00242C":5600,"FF00242D":7000,"FF00242E":8050}
def bucket(l):
    for lo,hi in ((0,7),(8,14),(15,15),(16,30),(31,50),(51,70),(71,200)):
        if lo<=l<=hi: return f"{lo}-{hi}"
g = collections.defaultdict(list)
for r in csv.DictReader(open(CSV)):
    if r["who"]!="2" or r["looker"] not in rungs or float(r["t"])<290: continue
    g[(r["sneaking"], bucket(float(r["light"])), rungs[r["looker"]])].append(r)
print("sneak light   dist   rows seen%  los%   v min..max (mean)")
for k in sorted(g, key=lambda k:(k[0], int(k[1].split('-')[0]), k[2])):
    rs=g[k]; v=[float(r["v"]) for r in rs]
    print(f"  {k[0]}   {k[1]:>6} {k[2]:6d} {len(rs):5d} {100*sum(r['seen']=='1' for r in rs)/len(rs):5.0f} {100*sum(r['los']=='1' for r in rs)/len(rs):5.0f}  {min(v):5.0f}..{max(v):4.0f} ({sum(v)/len(v):.0f})")
