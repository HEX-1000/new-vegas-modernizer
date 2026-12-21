"""For the rival table's E bases: the NPC's template and the template's record type (LVLN makes a new base at spawn)."""
import struct, sys
from pathlib import Path
sys.path.insert(0, r"D:\Projects\New Vegas Mods\mash-ups\tools")
import esp_records as er

table, files = Path(sys.argv[1]), sys.argv[2:]
types, tplt, edid, npcflags = {}, {}, {}, {}
for p in files:
    data = Path(p).read_bytes()
    name = Path(p).name.lower()
    for rtype, flags, fid, payload in er.records(data):
        key = (name, fid & 0xFFFFFF) if (fid >> 24) == 0 or name != "falloutnv.esm" else (name, fid & 0xFFFFFF)
        # record IDs are relative to the file's master list; keep (file, low 24 bits) for the file's own records
        types[(name, fid)] = rtype
        if rtype == b"NPC_":
            f = {}
            for t, v in er.subrecords(payload):
                f.setdefault(t, v)
            edid[(name, fid)] = er.edid(payload)
            if b"TPLT" in f:
                tplt[(name, fid)] = struct.unpack_from("<I", f[b"TPLT"])[0]
            acbs = f.get(b"ACBS")
            npcflags[(name, fid)] = struct.unpack_from("<H", acbs, 0x16)[0] if acbs and len(acbs) >= 0x18 else None
counts = {}
for ln in table.read_text(encoding="utf-8", errors="replace").splitlines():
    parts = ln.split("\t")
    if len(parts) < 4 or parts[0] not in ("E", "R", "B"):
        continue
    kind, f, low, band = parts[0], parts[1].lower(), int(parts[2], 16), parts[3]
    # own records of a plugin carry its master count as top byte; FalloutNV.esm has none
    cand = [k for k in edid if k[0] == f and (k[1] & 0xFFFFFF) == low and (f == "falloutnv.esm" or (k[1] >> 24) > 0)]
    if f == "falloutnv.esm":
        cand = [k for k in edid if k[0] == f and k[1] == low]
    if not cand:
        continue
    k = cand[0]
    t = tplt.get(k, 0)
    # template: FalloutNV ids have top byte 0; resolve in FalloutNV first
    tt = types.get(("falloutnv.esm", t)) if (t >> 24) == 0 else types.get((f, t))
    res = tt.decode() if tt else ("-" if not t else "?")
    counts[(kind, res)] = counts.get((kind, res), 0) + 1
    if kind == "E" and res == "LVLN" or low in (0x167DFB, 0x0028E2):
        print(kind, f, f"{low:06X}", band, edid[k], f"tplt {t:08X} {res} templflags {npcflags.get(k)}")
print(counts)
