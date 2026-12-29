"""Write a race menu preset with the player's face as it is in a save, and the hat-friendly Mags hair.

    python fixes/mags-player-face/preset_from_save.py <save.fos> <out.preset>

Reads the player's NPC record (form 7) after the name: race, original race, a flag, 50 + 30 + 50 floats, hair, eyes,
hair length, colour, number of head parts, sex. Everything is kept but the hair and the head parts.
"""
import struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import fos_records as F  # noqa: E402

ESP, HAIR, PART = "MU Mags Player Face.esp", 0x805, 0x806
d = Path(sys.argv[1]).read_bytes()
info, recs = F.parse(d)
o = info["loc"]["formid_array_offset"]
ids = struct.unpack_from("<%dI" % struct.unpack_from("<I", d, o)[0], d, o + 4)
x = next(r for r in recs if r["formid"] == 7)
name = info["player"].encode("cp1252")
p = d.index(name + b"|", x["offset"], x["offset"] + 14 + x["length"]) + len(name) + 1


def take(n):
    global p
    v = d[p:p + n]; assert d[p + n] == 0x7C, hex(p); p += n + 1
    return v


def form():
    f = ids[int.from_bytes(take(3), "big") - 1]
    return struct.pack("<I", f & 0xFFFFFF) + info["plugins"][f >> 24].encode("cp1252") + b"\0"


race, _, _ = form(), form(), take(1)
co = b"".join(take(4) for _ in range(130))
_, eyes, length, colour, parts, sex = form(), form(), take(4), take(4), take(1)[0], take(1)[0]
assert parts == 0 and sex == 1, (parts, sex)
own = lambda i: struct.pack("<I", i) + ESP.encode() + b"\0"
b = co + struct.pack("<I", sex) + length + colour + race + own(HAIR) + eyes + b"\1" + own(PART)
Path(sys.argv[2]).write_bytes(struct.pack("<2I", 1, len(b)) + b)
print(info["player"], info["playtime"], "->", sys.argv[2], len(b) + 8, "bytes")
