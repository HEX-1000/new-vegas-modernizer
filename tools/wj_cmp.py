# Compare every file of one installed mod folder against the wabbajack's expected xxHash64.
import sys, zipfile, json, base64, struct, os
import xxhash
wj, mo2, mod = sys.argv[1], sys.argv[2], sys.argv[3]
ml = json.loads(zipfile.ZipFile(wj).read("modlist"))
pre = ("mods\\" + mod + "\\").lower()
exp = {d["To"][len(pre):].lower(): d for d in ml["Directives"] if d.get("To", "").lower().startswith(pre)}
def h64(p):
    x = xxhash.xxh64()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): x.update(b)
    return base64.b64encode(struct.pack("<Q", x.intdigest())).decode()
root = os.path.join(mo2, "mods", mod)
same = 0; seen = set()
for dp, dn, fn in os.walk(root):
    for n in fn:
        p = os.path.join(dp, n); rel = os.path.relpath(p, root).lower(); seen.add(rel)
        d = exp.get(rel)
        if d is None: print("NOT IN LIST", rel); continue
        if h64(p) == d["Hash"]: same += 1
        else: print("CHANGED", rel, "size", os.path.getsize(p), "list size", d["Size"], d["$type"])
for rel in exp:
    if rel not in seen: print("MISSING", rel)
print("same", same, "of", len(exp))
