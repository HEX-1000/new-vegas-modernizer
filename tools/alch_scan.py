"""List the winning ALCH records (food, drink, chems) of a Mod Organizer profile's active plugins.

Reads the profile's plugins.txt (active plugins in load order) and modlist.txt (mod priority), finds each
plugin in the highest-priority enabled mod that has it (else the game's Data folder), parses every ALCH record
and keeps the last plugin's version of each form. Writes reference/consumables/alch.csv with the console form
id (load index + object id), names, flags, value, weight and the effects (MGEF editor ids with magnitude and
duration).

    python tools/alch_scan.py "C:\\Modlists\\FNV Wild Card" "[NoDelete] MU Hardcore Performance Needs On"
"""
import csv
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reference" / "consumables" / "alch.csv"


def records(data, want):
    """Yield (type, flags, formid, body) for records of the wanted types; GRUPs are entered."""
    i, n = 0, len(data)
    while i + 24 <= n:
        t = data[i:i + 4]
        size = struct.unpack_from("<I", data, i + 4)[0]
        if t == b"GRUP":
            i += 24
            continue
        flags, fid = struct.unpack_from("<II", data, i + 8)
        if t in want:
            body = data[i + 24:i + 24 + size]
            if flags & 0x40000:
                body = zlib.decompress(body[4:])
            yield t, flags, fid, body
        i += 24 + size


def subs(body):
    j = 0
    while j + 6 <= len(body):
        t = body[j:j + 4]
        n = struct.unpack_from("<H", body, j + 4)[0]
        yield t, body[j + 6:j + 6 + n]
        j += 6 + n


def zstr(b):
    return b.split(b"\0", 1)[0].decode("cp1252", errors="replace")


def main(base, profile):
    base = Path(base)
    prof = base / "profiles" / profile
    plugins = [l.strip() for l in (prof / "plugins.txt").read_text(encoding="utf-8").splitlines()
               if l.strip() and not l.startswith("#")]
    mods = [l[1:].strip() for l in (prof / "modlist.txt").read_text(encoding="utf-8").splitlines()
            if l.startswith("+")]
    data_dir = base / "[NoDelete] Stock New Vegas" / "Data"

    def find(name):
        for m in mods:
            p = base / "mods" / m / name
            if p.is_file():
                return p
        p = data_dir / name
        return p if p.is_file() else None

    index = {p.lower(): i for i, p in enumerate(plugins)}
    win = {}      # global formid -> (plugin, fields)
    mgef = {}     # global formid -> editor id
    for p in plugins:
        path = find(p)
        if path is None:
            print("not found:", p)
            continue
        data = path.read_bytes()
        hdr = next(records(data, {b"TES4"}))[3]
        masters = [zstr(b) for t, b in subs(hdr) if t == b"MAST"]
        own = index[p.lower()]

        def glob(fid):
            mi = fid >> 24
            name = masters[mi] if mi < len(masters) else p
            return (index.get(name.lower(), own) << 24) | (fid & 0xFFFFFF)

        for t, flags, fid, body in records(data, {b"ALCH", b"MGEF"}):
            g = glob(fid)
            sb = list(subs(body))
            edid = next((zstr(b) for s, b in sb if s == b"EDID"), "")
            if t == b"MGEF":
                mgef[g] = edid
                continue
            name = next((zstr(b) for s, b in sb if s == b"FULL"), "")
            enit = next((b for s, b in sb if s == b"ENIT"), b"")
            value, eflags = (struct.unpack_from("<iB", enit) if len(enit) >= 5 else (0, 0))
            weight = next((struct.unpack("<f", b)[0] for s, b in sb if s == b"DATA" and len(b) == 4), 0.0)
            effects, cur = [], None
            for s, b in sb:
                if s == b"EFID":
                    cur = glob(struct.unpack("<I", b)[0])
                elif s == b"EFIT" and cur is not None:
                    mag, _area, dur = struct.unpack_from("<III", b)
                    effects.append((cur, mag, dur))
                    cur = None
            win[g] = (p, edid, name, value, eflags, weight, effects)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["form", "plugin", "edid", "name", "food", "medicine", "value", "weight", "effects"])
        for g in sorted(win):
            p, edid, name, value, eflags, weight, effects = win[g]
            eff = "; ".join("%s %d/%ds" % (mgef.get(e, "%08X" % e), m, d) for e, m, d in effects)
            w.writerow(["%08X" % g, p, edid, name, int(bool(eflags & 2)), int(bool(eflags & 4)), value,
                        round(weight, 2), eff])
    print(len(win), "ALCH records ->", OUT)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
