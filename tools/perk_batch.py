"""Rebuild a perk console batch for the current load order of an MO2 profile.

Reads the perks an old batch adds (player.addperk lines, one per rank), finds each perk's record in the current
load order by its local form id and plugin (old ID's local part + the plugin name taken from the old load
order is not stored, so the match is: same local id, same FULL name), drops the excluded perks and writes a new
batch with the current IDs.

Usage: python perk_batch.py <modlist root> <profile> <perks.md> <old batch> <new batch> [--drop ID ...]
IDs in --drop are old IDs as they appear in the old batch.
"""
import argparse
import os
import re
import struct
import zlib

ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("profile")
ap.add_argument("perks_md")
ap.add_argument("old")
ap.add_argument("new")
ap.add_argument("--drop", nargs="*", default=[])
a = ap.parse_args()

pdir = os.path.join(a.root, "profiles", a.profile)
stock = os.path.join(a.root, "[NoDelete] Stock New Vegas", "Data")
enabled = [l[1:].strip() for l in open(os.path.join(pdir, "modlist.txt"), encoding="utf-8") if l.startswith("+")]
plugins = [l.strip() for l in open(os.path.join(pdir, "plugins.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
index = {n.lower(): os.path.join(stock, n) for n in os.listdir(stock)}
for mod in reversed(enabled):
    d = os.path.join(a.root, "mods", mod)
    if os.path.isdir(d):
        for n in os.listdir(d):
            if n.lower().endswith((".esp", ".esm")):
                index[n.lower()] = os.path.join(d, n)
lo = {p.lower(): i for i, p in enumerate(plugins)}

# names of the old IDs, from perks.md
names = {}
for l in open(a.perks_md, encoding="utf-8"):
    m = re.match(r"\| ([0-9A-F]{8}) \| \d+ \| \d+ \| ([^|]+) \|", l)
    if m:
        names[m.group(1)] = m.group(2).strip()

# current PERK records that are new in their plugin: (local id, name) -> [global ids]
cur = {}
for pl in plugins:
    path = index.get(pl.lower())
    if not path:
        continue
    buf = open(path, "rb").read()
    hsz = struct.unpack_from("<I", buf, 4)[0]
    nmast = buf[24:24 + hsz].count(b"MAST")
    pos = 24 + hsz
    while pos < len(buf) and buf[pos:pos + 4] == b"GRUP":
        gsize = struct.unpack_from("<I", buf, pos + 4)[0]
        if buf[pos + 8:pos + 12] == b"PERK":
            p = pos + 24
            while p < pos + gsize:
                rsize, flags, fid = struct.unpack_from("<III", buf, p + 4)
                if fid >> 24 == nmast:  # defined in this plugin
                    data = buf[p + 24:p + 24 + rsize]
                    if flags & 0x40000:
                        data = zlib.decompress(data[4:])
                    m = re.search(rb"FULL(..)", data, re.S)
                    full = ""
                    if m:
                        n = int.from_bytes(m.group(1), "little")
                        full = data[m.end():m.end() + n].rstrip(b"\0").decode("cp1252", "replace").strip()
                    gid = (lo[pl.lower()] << 24) | (fid & 0xFFFFFF)
                    cur.setdefault((fid & 0xFFFFFF, full), []).append(gid)
                p += 24 + rsize
        pos += gsize

order, ranks = [], {}
for l in open(a.old, encoding="utf-8"):
    m = re.match(r"\s*player\.addperk\s+([0-9A-Fa-f]{8})", l)
    if m:
        i = m.group(1).upper()
        if i not in ranks:
            order.append(i)
        ranks[i] = ranks.get(i, 0) + 1

drop = {d.upper() for d in a.drop}
out, missing = [], []
for i in order:
    if i in drop:
        print(f"dropped {i} {names.get(i, '?')}")
        continue
    key = (int(i, 16) & 0xFFFFFF, names.get(i, ""))
    hits = cur.get(key, [])
    if len(hits) != 1:
        missing.append((i, names.get(i, "?"), hits))
        continue
    out += [f"player.addperk {hits[0]:08X}"] * ranks[i]
for m in missing:
    print("NOT MAPPED", m)
with open(a.new, "w", encoding="utf-8", newline="\r\n") as f:
    f.write("\n".join(out) + "\n")
print(f"{len(order) - len(drop & set(order))} perks, {len(out)} lines -> {a.new}; changed IDs:",
      sum(1 for i in order if i not in drop and cur.get((int(i, 16) & 0xFFFFFF, names.get(i, "")), [None])[0] not in (None, int(i, 16))))
