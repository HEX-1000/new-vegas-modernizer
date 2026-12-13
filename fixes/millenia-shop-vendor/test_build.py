"""Stub test of build.py's repair on made-up plugins in memory (no real file read or written).

    python fixes/millenia-shop-vendor/test_build.py

Cases: a plugin with one short NPC_ record (inside a nested group, beside a full one and another record type) is
repaired: the record grows by 232, its groups too, the rest is the same bytes, and the output passes the build's own
checks. A compressed NPC_ record, a field short by another length, only one of the two fields short, and a second
short record each make the build stop. A broken group size is refused by the parser.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

fails = []


def check(cond, text):
    print(("PASS " if cond else "FAIL ") + text)
    if not cond:
        fails.append(text)


def field(t: bytes, v: bytes) -> bytes:
    return t + struct.pack("<H", len(v)) + v


def rec(t: bytes, fid: int, data: bytes, flags: int = 0) -> bytes:
    return t + struct.pack("<IIIIHH", len(data), flags, fid, 0, 15, 0) + data


def grp(label: bytes, body: bytes, gtype: int = 0) -> bytes:
    return b"GRUP" + struct.pack("<I", 24 + len(body)) + label + struct.pack("<iII", gtype, 0, 0) + body


def npc(fid: int, ggs: int = 200, gga: int = 120, gts: int = 200, compressed: bool = False) -> bytes:
    data = (field(b"EDID", b"npc%X\0" % fid) + field(b"ACBS", b"\1" * 24)
            + field(b"FGGS", bytes(i % 256 for i in range(ggs)))
            + field(b"FGGA", b"\2" * gga) + field(b"FGTS", b"\3" * gts) + field(b"NAM6", b"\0" * 4))
    if compressed:
        return rec(b"NPC_", fid, struct.pack("<I", len(data)) + zlib.compress(data), build.COMPRESSED)
    return rec(b"NPC_", fid, data)


def plugin(npcs: list[bytes]) -> bytes:
    tes4 = rec(b"TES4", 0, field(b"HEDR", b"\0" * 12) + field(b"MAST", b"FalloutNV.esm\0"))
    misc = grp(b"MISC", rec(b"MISC", 0x01000800, field(b"EDID", b"thing\0")))
    # one NPC_ inside a nested group (a type-1 child group), to check that every parent's size grows
    inner = grp(struct.pack("<I", 0x01000801), npcs[0], 1)
    return tes4 + misc + grp(b"NPC_", inner + b"".join(npcs[1:]))


def stops(buf: bytes) -> str | None:
    try:
        build.repair(buf)
    except build.Fail as e:
        return str(e)
    return None


src = plugin([npc(0x01000801, ggs=84, gts=84), npc(0x01000802)])
out, rep = build.repair(src)
check(rep["fid"] == 0x01000801 and rep["grow"] == 232 and len(out) == len(src) + 232,
      f"one short record repaired: {rep}")
check([g[2] - g[1] for g in rep["groups"]] == [232, 232], f"both parent groups grow by 232: {rep['groups']}")
items = build.parse(out)
t = [x for x in items if x.get("fid") == 0x01000801][0]
fl = dict(build.fields(build.record_data(out, t)))
check(len(fl[b"FGGS"]) == 200 and len(fl[b"FGTS"]) == 200 and fl[b"FGGS"][84:] == b"\0" * 116
      and fl[b"FGTS"][:84] == b"\3" * 84, "FGGS and FGTS are the old 84 bytes and 116 zeros")
check(out[:t["pos"] - 48] == src[:t["pos"] - 48] and out.endswith(src[-len(npc(0x01000802)):]),
      "bytes before the groups and the record after are the same")
e = stops(out)
check(e is not None and "0 NPC_ records" in e, f"the output has no short record left: {e}")

e = stops(plugin([npc(0x01000801, ggs=84, gts=84), npc(0x01000802, compressed=True)]))
check(e is not None and "compressed" in e, f"a compressed record stops the build: {e}")
e = stops(plugin([npc(0x01000801, ggs=80, gts=80)]))
check(e is not None and "other lengths" in e, f"a field short by another length stops the build: {e}")
e = stops(plugin([npc(0x01000801, ggs=84, gts=200)]))
check(e is not None and "other lengths" in e, f"only one of the two fields short stops the build: {e}")
e = stops(plugin([npc(0x01000801, ggs=84, gts=84), npc(0x01000802, gga=100)]))
check(e is not None and "other lengths" in e, f"a short FGGA stops the build: {e}")
e = stops(plugin([npc(0x01000801, ggs=84, gts=84), npc(0x01000802, ggs=84, gts=84)]))
check(e is not None and "2 NPC_ records" in e, f"a second short record stops the build: {e}")
bad = bytearray(src)
label = src.index(b"NPC_", 24)              # the top group's label; its size is the 4 bytes before it
struct.pack_into("<I", bad, label - 4, 30)
e = stops(bytes(bad))
check(e is not None, f"a broken group size is refused: {e}")

print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED'}")
sys.exit(1 if fails else 0)
