"""MU Flashlight: add the reach light's record to Pointlight Pip-Light's plugin.

    python flashlight/make_esp.py

Reads `orig/RoniPiplight.esp` (the installed file, 5,464 bytes) and writes `mod/RoniPiplight.esp` with one more
LIGH record at the end of the LIGH group: editor ID `MUFlashlightReach`, a copy of `RoniFlashlightLightFar` with
radius 16 and fade (FNAM) 0, its form ID from the header's next object ID. The header's record count and next ID
and the LIGH group's size are raised. Every old record keeps its bytes; the script checks that and stops if not.

Design: docs/feature-plan.md, F9, "The reach, decided" and "The reach, to build", step 2. The record is dark on
purpose: if the frame function does not compile, the sixth light shows nothing and the flashlight is as before.
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "orig" / "RoniPiplight.esp"
DST = HERE / "mod" / "RoniPiplight.esp"

NEW_EDID = b"MUFlashlightReach"
COPY_OF = b"RoniFlashlightLightFar"
RADIUS = 16
FADE = 0.0


def subrecords(body):
    pos = 0
    out = []
    while pos < len(body):
        stype = body[pos:pos + 4]
        size = struct.unpack_from("<H", body, pos + 4)[0]
        out.append((stype, body[pos + 6:pos + 6 + size]))
        pos += 6 + size
    return out


def pack_sub(stype, value):
    return stype + struct.pack("<H", len(value)) + value


def top_groups(data, start):
    """(label, offset, size) of each top-level group after the TES4 record."""
    out = []
    pos = start
    while pos < len(data):
        assert data[pos:pos + 4] == b"GRUP", data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        out.append((data[pos + 8:pos + 12], pos, size))
        pos += size
    assert pos == len(data)
    return out


def group_records(data, gpos, gsize):
    """(offset, header bytes, body) of each record in a group of plain records."""
    out = []
    pos = gpos + 24
    while pos < gpos + gsize:
        size = struct.unpack_from("<I", data, pos + 4)[0]
        out.append((pos, data[pos:pos + 24], data[pos + 24:pos + 24 + size]))
        pos += 24 + size
    assert pos == gpos + gsize
    return out


def build(data):
    assert data[:4] == b"TES4"
    tes4_size = struct.unpack_from("<I", data, 4)[0]
    tes4_body = data[24:24 + tes4_size]
    subs = subrecords(tes4_body)
    assert subs[0][0] == b"HEDR" and len(subs[0][1]) == 12
    version, num_records, next_id = struct.unpack("<fII", subs[0][1])
    masters = [v for t, v in subs if t == b"MAST"]
    new_id = (len(masters) << 24) | next_id

    groups = top_groups(data, 24 + tes4_size)
    ligh = [g for g in groups if g[0] == b"LIGH"]
    assert len(ligh) == 1
    _, gpos, gsize = ligh[0]
    recs = group_records(data, gpos, gsize)

    src = [r for r in recs if dict(subrecords(r[2])).get(b"EDID", b"").rstrip(b"\0") == COPY_OF]
    assert len(src) == 1
    _, src_head, src_body = src[0]
    for _, _, body in recs:
        assert dict(subrecords(body)).get(b"EDID", b"").rstrip(b"\0") != NEW_EDID, "already has the record"

    new_subs = []
    for t, v in subrecords(src_body):
        if t == b"EDID":
            v = NEW_EDID + b"\0"
        elif t == b"DATA":
            assert len(v) == 32
            v = v[:4] + struct.pack("<I", RADIUS) + v[8:]
        elif t == b"FNAM":
            assert len(v) == 4
            v = struct.pack("<f", FADE)
        new_subs.append(pack_sub(t, v))
    new_body = b"".join(new_subs)
    new_head = src_head[:4] + struct.pack("<I", len(new_body)) + src_head[8:12] + struct.pack("<I", new_id) + src_head[16:]
    new_rec = new_head + new_body

    hedr = struct.pack("<fII", version, num_records + 1, next_id + 1)
    new_tes4_body = pack_sub(b"HEDR", hedr) + tes4_body[6 + 12:]
    assert len(new_tes4_body) == tes4_size
    out = bytearray(data[:24] + new_tes4_body)
    for label, pos, size in groups:
        grp = data[pos:pos + size]
        if label == b"LIGH":
            grp = grp[:4] + struct.pack("<I", size + len(new_rec)) + grp[8:] + new_rec
        out += grp
    return bytes(out), new_id, (num_records, next_id)


def check(old, new, new_id):
    """Every old record's bytes are in the new file unchanged; the new record is the only addition."""
    def all_records(data):
        tes4_size = struct.unpack_from("<I", data, 4)[0]
        out = {}
        for _, gpos, gsize in top_groups(data, 24 + tes4_size):
            for _, head, body in group_records(data, gpos, gsize):
                out[struct.unpack_from("<I", head, 12)[0]] = head + body
        return out
    a = all_records(old)
    b = all_records(new)
    assert set(b) - set(a) == {new_id}, sorted(set(b) ^ set(a))
    for fid, raw in a.items():
        assert b[fid] == raw, "record %08X changed" % fid
    return len(a)


def main():
    data = SRC.read_bytes()
    if len(data) != 5464:
        sys.exit("orig/RoniPiplight.esp is %d bytes, not 5,464: not the installed 2.1.0 file" % len(data))
    new, new_id, (num_records, next_id) = build(data)
    kept = check(data, new, new_id)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(new)
    print("wrote %s, %d bytes (was %d)" % (DST, len(new), len(data)))
    print("MUFlashlightReach: form %08X (script text: GetFormFromMod \"RoniPiplight.esp\" \"%06X\")"
          % (new_id, new_id & 0xFFFFFF))
    print("header: records %d -> %d, next object ID %X -> %X; %d old records byte for byte"
          % (num_records, num_records + 1, next_id, next_id + 1, kept))


if __name__ == "__main__":
    main()
