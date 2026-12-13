r"""Repair the vendor's FaceGen fields in Another Millenia Shop Add-on's mil-Shop.esp (docs/final-pass-needs-on.md,
decision N12, Part N-C2 step 1).

The NPC_ record 0700BFE2 (aaaMilleniaShopNVVendor) of the list's mil-Shop.esp has FGGS and FGTS fields of 84 bytes,
21 floats; the game's format is 200 bytes, 50 floats. When the game builds the NPC it adds the race's FaceGen values
to the NPC's in a loop over the race's count, and the array's range check calls the CRT's invalid-parameter handler
at value 22 (C0000417, the crashes of 2026-12-13 10:35:14 and 10:39:22).

The build copies the plugin and pads both fields to 200 bytes with 116 zero bytes after the 84 present. The record's
data size grows by 232, and so does every group that holds it. Nothing else changes. Before it writes, the build
checks its own output: it parses to its last byte with the same count of groups and records; the TES4 record and
every other record are the same bytes; in the repaired record every other field is the same bytes in the same order
and the two fields begin with the old 84 bytes and end in zeros; every NPC_ record then has FGGS 200, FGGA 120 and
FGTS 200. A check that fails writes nothing. The list's file is read, never written.

Usage:
  python build.py            build and install into the MU mod folder (the plugin is the mod's only file)
  python build.py --check    build, check and print the change; write nothing
  python build.py --status   compare the installed file with a fresh build (exit 0 equal, 1 not)
"""
import argparse
import hashlib
import os
import struct
import sys
import zlib

ROOT = r"C:\Modlists\FNV Wild Card"
SRC = os.path.join(ROOT, "mods", "[Classic] [O] [DUST] Another Millenia Shop Add-on NV", "mil-Shop.esp")
DST = os.path.join(ROOT, "mods", "[NoDelete] MU Millenia Shop Fix", "mil-Shop.esp")
SRC_SIZE = 62830
SRC_SHA256 = "18DA1338315274783BB7909508EB5B75E20045F45317ADCE775EB41E65EA0A10"
TARGET = 0x0700BFE2
TARGET_DATA = 751
OUT_SIZE = 63062

HDR = 24                      # record and group header size in this game's plugins
COMPRESSED = 0x00040000       # record flag: data is zlib-compressed
FULL = {b"FGGS": 200, b"FGGA": 120, b"FGTS": 200}
SHORT = 84                    # the one short length this build repairs
PADDED = (b"FGGS", b"FGTS")


class Fail(Exception):
    pass


# ---- parsing

def parse(buf: bytes) -> list[dict]:
    """Every record and group in file order, each with its offset, its parent groups' offsets and its header data.
    Raises Fail unless the groups nest exactly and the last item ends at the last byte."""
    items: list[dict] = []

    def walk(pos: int, end: int, parents: list[int]) -> None:
        while pos < end:
            if pos + HDR > end:
                raise Fail(f"a header at 0x{pos:X} runs past 0x{end:X}")
            typ = buf[pos:pos + 4]
            size = struct.unpack_from("<I", buf, pos + 4)[0]
            if typ == b"GRUP":
                if size < HDR or pos + size > end:
                    raise Fail(f"group at 0x{pos:X} has size {size}, past 0x{end:X}")
                items.append({"kind": "group", "pos": pos, "size": size, "parents": list(parents),
                              "label": buf[pos + 8:pos + 12]})
                walk(pos + HDR, pos + size, parents + [pos])
                pos += size
            else:
                flags, fid = struct.unpack_from("<II", buf, pos + 8)
                if pos + HDR + size > end:
                    raise Fail(f"record {typ!r} at 0x{pos:X} runs past 0x{end:X}")
                items.append({"kind": "record", "pos": pos, "type": typ, "size": size, "flags": flags, "fid": fid,
                              "parents": list(parents)})
                pos += HDR + size
        if pos != end:
            raise Fail(f"items end at 0x{pos:X}, not at 0x{end:X}")

    walk(0, len(buf), [])
    if not items or items[0].get("type") != b"TES4":
        raise Fail("the file does not begin with a TES4 record")
    return items


def fields(data: bytes) -> list[tuple[bytes, bytes]]:
    """(type, bytes) of each field of a record's data, an XXXX size field folded into the field it sizes."""
    out, pos, big = [], 0, None
    while pos < len(data):
        if pos + 6 > len(data):
            raise Fail(f"a field header at {pos} runs past the record's {len(data)} bytes")
        typ, n = data[pos:pos + 4], struct.unpack_from("<H", data, pos + 4)[0]
        pos += 6
        if big is not None:
            n, big = big, None
        if pos + n > len(data):
            raise Fail(f"field {typ!r} runs past the record's data")
        if typ == b"XXXX":
            big = struct.unpack_from("<I", data, pos)[0]
        else:
            out.append((typ, data[pos:pos + n]))
        pos += n
    return out


def pack_fields(fl: list[tuple[bytes, bytes]]) -> bytes:
    out = bytearray()
    for typ, val in fl:
        if len(val) > 0xFFFF:
            out += b"XXXX" + struct.pack("<HI", 4, len(val)) + typ + struct.pack("<H", 0)
        else:
            out += typ + struct.pack("<H", len(val))
        out += val
    return bytes(out)


def record_data(buf: bytes, it: dict) -> bytes:
    return buf[it["pos"] + HDR:it["pos"] + HDR + it["size"]]


def npc_fields(buf: bytes, it: dict) -> list[tuple[bytes, bytes]]:
    data = record_data(buf, it)
    if it["flags"] & COMPRESSED:
        data = zlib.decompress(data[4:])
    return fields(data)


# ---- the repair

def repair(buf: bytes) -> tuple[bytes, dict]:
    """The repaired file and a report. Raises Fail when the input is not the one case this build repairs: exactly one
    NPC_ record whose FGGS and FGTS are both 84 bytes, not compressed, every other FaceGen field full length."""
    items = parse(buf)
    npcs = [it for it in items if it["kind"] == "record" and it["type"] == b"NPC_"]
    short = []
    for it in npcs:
        if it["flags"] & COMPRESSED:
            raise Fail(f"NPC_ {it['fid']:08X} is compressed; this build reads only plain records")
        fl = npc_fields(buf, it)
        lens = {t: [len(v) for tt, v in fl if tt == t] for t in FULL}
        bad = {t: ls for t, ls in lens.items() if ls and ls != [FULL[t]]}
        if not bad:
            continue
        if set(bad) != set(PADDED) or any(ls != [SHORT] for ls in bad.values()):
            raise Fail(f"NPC_ {it['fid']:08X} has FaceGen fields of other lengths: "
                       + ", ".join(f"{t.decode()} {ls}" for t, ls in lens.items()))
        short.append(it)
    if len(short) != 1:
        raise Fail(f"{len(short)} NPC_ records with short FGGS and FGTS; this build repairs exactly one")
    t = short[0]
    fl = npc_fields(buf, t)
    new_fl = [(typ, val + b"\0" * (FULL[typ] - len(val)) if typ in PADDED else val) for typ, val in fl]
    new_data = pack_fields(new_fl)
    if pack_fields(fl) != record_data(buf, t):
        raise Fail(f"NPC_ {t['fid']:08X}: its fields do not pack back to the same bytes")
    grow = len(new_data) - t["size"]
    out = bytearray(buf[:t["pos"]])
    out += buf[t["pos"]:t["pos"] + 4] + struct.pack("<I", len(new_data)) + buf[t["pos"] + 8:t["pos"] + HDR]
    out += new_data
    out += buf[t["pos"] + HDR + t["size"]:]
    for g in t["parents"]:
        old = struct.unpack_from("<I", buf, g + 4)[0]
        struct.pack_into("<I", out, g + 4, old + grow)
    rep = {"fid": t["fid"], "old_data": t["size"], "new_data": len(new_data), "grow": grow,
           "groups": [(buf[g + 8:g + 12].decode("latin1"), struct.unpack_from("<I", buf, g + 4)[0],
                       struct.unpack_from("<I", out, g + 4)[0]) for g in t["parents"]],
           "in_size": len(buf), "out_size": len(out)}
    check(buf, bytes(out), t["fid"])
    return bytes(out), rep


def check(old: bytes, new: bytes, fid: int) -> None:
    """The output's own checks (Part N-C2 step 1). Raises Fail."""
    a, b = parse(old), parse(new)
    count = lambda xs, k: sum(x["kind"] == k for x in xs)  # noqa: E731
    if count(a, "group") != count(b, "group") or count(a, "record") != count(b, "record"):
        raise Fail("the output's count of groups or records differs")
    ra = [x for x in a if x["kind"] == "record"]
    rb = [x for x in b if x["kind"] == "record"]
    for x, y in zip(ra, rb):
        if (x["type"], x["fid"]) != (y["type"], y["fid"]):
            raise Fail(f"record order differs at {x['type']!r} {x['fid']:08X}")
        hx = old[x["pos"]:x["pos"] + HDR + x["size"]]
        hy = new[y["pos"]:y["pos"] + HDR + y["size"]]
        if x["fid"] != fid or x["type"] != b"NPC_":
            if hx != hy:
                raise Fail(f"record {x['type'].decode()} {x['fid']:08X} changed")
            continue
        if hx[:4] + hx[8:HDR] != hy[:4] + hy[8:HDR]:
            raise Fail(f"NPC_ {fid:08X}: header beyond the size changed")
        fx, fy = fields(hx[HDR:]), fields(hy[HDR:])
        if [t for t, _ in fx] != [t for t, _ in fy]:
            raise Fail(f"NPC_ {fid:08X}: field order changed")
        for (t, vx), (_, vy) in zip(fx, fy):
            if t in PADDED:
                if not (len(vy) == FULL[t] and vy[:len(vx)] == vx and vy[len(vx):] == b"\0" * (FULL[t] - len(vx))):
                    raise Fail(f"NPC_ {fid:08X}: {t.decode()} is not the old bytes and zeros")
            elif vx != vy:
                raise Fail(f"NPC_ {fid:08X}: field {t.decode()} changed")
    for y in rb:
        if y["type"] != b"NPC_":
            continue
        lens = {t: [len(v) for tt, v in npc_fields(new, y) if tt == t] for t in FULL}
        if any(ls and ls != [FULL[t]] for t, ls in lens.items()):
            raise Fail(f"after the repair NPC_ {y['fid']:08X} has " +
                       ", ".join(f"{t.decode()} {ls}" for t, ls in lens.items()))


# ---- the real file

def build_real() -> tuple[bytes, dict]:
    buf = open(SRC, "rb").read()
    h = hashlib.sha256(buf).hexdigest().upper()
    if len(buf) != SRC_SIZE or h != SRC_SHA256:
        raise Fail(f"the input is not the expected file: {len(buf)} bytes, SHA-256 {h}")
    out, rep = repair(buf)
    if rep["fid"] != TARGET or rep["old_data"] != TARGET_DATA or rep["grow"] != 232 or len(out) != OUT_SIZE:
        raise Fail(f"the repair is not the expected one: {rep}")
    npcs = [it for it in parse(out) if it["kind"] == "record" and it["type"] == b"NPC_"]
    rep["npcs"] = len(npcs)
    return out, rep


def say(rep: dict, out: bytes) -> None:
    print(f"NPC_ {rep['fid']:08X}: FGGS and FGTS 84 -> 200 bytes (116 zeros each); "
          f"data {rep['old_data']} -> {rep['new_data']}")
    for label, a, b in rep["groups"]:
        print(f"group {label}: size {a} -> {b}")
    print(f"file {rep['in_size']} -> {rep['out_size']} bytes, SHA-256 {hashlib.sha256(out).hexdigest().upper()}")
    print(f"checks passed: {rep.get('npcs', '?')} NPC_ records with FGGS 200, FGGA 120, FGTS 200")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--status", action="store_true")
    a = ap.parse_args()
    try:
        out, rep = build_real()
    except Fail as e:
        print(f"STOP: {e}; nothing written")
        return 2
    if a.status:
        if not os.path.isfile(DST):
            print(f"not installed: {DST}")
            return 1
        inst = open(DST, "rb").read()
        same = inst == out
        print(f"{'the installed file is the build' if same else 'the installed file DIFFERS from the build'}: "
              f"{DST} SHA-256 {hashlib.sha256(inst).hexdigest().upper()}, build "
              f"{hashlib.sha256(out).hexdigest().upper()}")
        others = [n for n in os.listdir(os.path.dirname(DST)) if n != "mil-Shop.esp"]
        if others:
            print(f"other files in the mod folder: {', '.join(others)}")
        return 0 if same else 1
    say(rep, out)
    if a.check:
        print("--check: nothing written")
        return 0
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "wb") as f:
        f.write(out)
    print(f"wrote {DST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
