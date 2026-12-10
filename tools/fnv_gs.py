# /// script
# requires-python = ">=3.10"
# ///
"""Find game settings by name in the copy of FalloutNV.exe's image and list the code that names them.

    uv run tools/fnv_gs.py <regex> [<regex> ...]        e.g.  uv run tools/fnv_gs.py AutoAim OverShoulder

Works on the image `tools/fnv_mem.py dump` wrote (reference/fnv/probe/mem/), with the game closed. A game
setting is 12 bytes: a vtable pointer, the value, a pointer to the name. The script finds each name's text,
then the word that points at it; the setting starts 8 bytes before that word and its value is at +4. Code
names the setting's own address (`mov ecx, <address>` before a call of 0x403E20, which returns the value's
address), so the places listed are the words in the code section equal to that address. The last two places
of a setting, from 0xF00000 up, are the start-up code that builds it; the ones before them are the game's
uses. The values printed are those of the dump (profile `lab` at the main menu).
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fnv_mem  # noqa: E402


def words(data, value):
    needle = struct.pack("<I", value)
    out, pos = [], 0
    while True:
        i = data.find(needle, pos)
        if i < 0:
            return out
        out.append(fnv_mem.IMAGE_BASE + i)
        pos = i + 1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    img = fnv_mem.Image()
    data, base = img.data, fnv_mem.IMAGE_BASE
    lo, hi = img.code_range()
    pats = [re.compile(p.encode(), re.I) for p in sys.argv[1:]]
    seen = set()
    for m in re.finditer(rb"[fibsu][A-Z0-9][A-Za-z0-9_]{3,60}\0", data):
        name = m.group()[:-1]
        if data[m.start() - 1] != 0 or not any(p.search(name) for p in pats):
            continue
        for w in words(data, base + m.start()):
            setting = w - 8
            # a setting lies in the data after the code and starts with a vtable pointer into the image; the
            # other words that point at the name are in the code that sets the setting up at start
            if setting in seen or not img.inside(setting) or lo <= setting < hi or not img.inside(img.u32(setting)):
                continue
            seen.add(setting)
            raw = img.bytes(setting + 4, 4)
            value = f"{struct.unpack('<f', raw)[0]:.6g}" if name[:1] == b"f" else str(struct.unpack("<i", raw)[0])
            code = [a for a in words(data, setting) if lo <= a < hi]
            print(f"{name.decode():36s} {setting:08X}  value {value:>10s}  named in code at "
                  f"{', '.join(f'{a:08X}' for a in code) or 'no place'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
