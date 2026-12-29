r"""Move one check in Mod Delivery's grab script below its merchant check (crash of 2026-12-28 13:08:49).

SCPTModDeliveryGrabUDF (0A000DFD) runs on every press of the grab control. It asks GetLifeState of whatever is under
the crosshair before it looks the thing up in its merchant list. JohnnyGuitar's GetLifeState reads offset 0x108 with no
type check, but only actors are that long; on an ashtray the read ran past the object into an unmapped page (C0000005).

The build copies the plugin and moves the block `if GetLifeState ... return endif` to just after the block
`if isrefinlist FLSTModDeliveryMerchants ... == -1 return endif`, in the compiled script and in its source text. No
byte is added, removed or changed otherwise: file size, form IDs, variables and references stay. Compiled `if` jumps
count statements inside the block, so a block can move whole. The list's file is read, never written.

Left as it is: The Sink's main computer is in the merchant list and is not an actor, so it is still asked.

Usage:
  python build.py            build, check and install into the MU mod folder
  python build.py --check    build and check; write nothing
  python build.py --status   compare the installed file with a fresh build (exit 0 equal, 1 not)
"""
import hashlib
import os
import struct
import sys

ROOT = r"C:\Modlists\FNV Wild Card"
SRC = os.path.join(ROOT, "mods", "[O] Mod Delivery", "Mod Delivery.esp")
DST = os.path.join(ROOT, "mods", "[NoDelete] MU Mod Delivery Grab Fix", "Mod Delivery.esp")
SRC_SIZE = 104379
RECORD = 0x79C9
FORM = 0x0A000DFD
# offsets in the compiled script: the life state block, what follows it, the end of the merchant block
LIFE, NEXT, END = 327, 374, 515
RETURN_ENDIF = bytes.fromhex("1e0000001900" "0000")
LIFE_CODE = bytes.fromhex("1600230001001f00207202005847310000203020213d207202005847310000203520213d202626") + RETURN_ENDIF
LIST_CODE = bytes.fromhex("16001900010015002058111508000200720b007203002031207e203d3d") + RETURN_ENDIF


def need(ok, what):
    if not ok:
        raise SystemExit(f"FAILED: {what}; nothing written")


def move(buf, a, b, c):
    """Swap buf[a:b] and buf[b:c]."""
    return buf[:a] + buf[b:c] + buf[a:b] + buf[c:]


def fields(buf):
    """{type: (data offset, size)} of the target record, with a check that its fields fill it."""
    typ, size, flags, form = struct.unpack_from("<4sIII", buf, RECORD)
    need(typ == b"SCPT" and form == FORM and not flags & 0x40000, "the record is not at its place")
    pos, end, out = RECORD + 24, RECORD + 24 + size, {}
    while pos < end:
        t, n = struct.unpack_from("<4sH", buf, pos)
        out.setdefault(t, (pos + 6, n))
        pos += 6 + n
    need(pos == end, "the record's fields do not fill it")
    return out


def statements(code):
    pos, out = 0, []
    while pos < len(code):
        op, n = struct.unpack_from("<HH", code, pos)
        size = 8 + struct.unpack_from("<H", code, pos + 6)[0] if op == 0x1C else 4 + n
        out.append(code[pos:pos + size])
        pos += size
    need(pos == len(code), "the compiled script does not parse to its last byte")
    return out


def text_block(text, start):
    a = text.index(start)
    need(text.count(start) == 1, "a source line is not unique")
    return a, text.index(b"\tendif\r\n", a) + len(b"\tendif\r\n")


def build(src):
    need(len(src) == SRC_SIZE, "the list's plugin has another size (updated?)")
    f = fields(src)
    co, cn = f[b"SCDA"]
    to, tn = f[b"SCTX"]
    code, text = src[co:co + cn], src[to:to + tn]
    need(code[LIFE:NEXT] == LIFE_CODE, "the life state block is not as read")
    need(code[END - len(LIST_CODE):END] == LIST_CODE, "the merchant block is not as read")
    new_code = move(code, LIFE, NEXT, END)
    a, b = text_block(text, b"\tif rCrosshairRef.GetLifeState != 0")
    _, c = text_block(text, b"\tif isrefinlist FLSTModDeliveryMerchants rCrosshairBase == -1")
    new_text = move(text, a, b, c)
    out = src[:co] + new_code + src[co + cn:]
    out = out[:to] + new_text + out[to + tn:]

    need(len(out) == len(src) and fields(out) == f, "the size or the field layout changed")
    old, new = statements(code), statements(new_code)
    need(sorted(old) == sorted(new) and old != new, "the statements are not the same set")
    i = new_code.index(LIFE_CODE)
    need(new_code.index(LIST_CODE) + len(LIST_CODE) == i, "the life state block does not follow the merchant block")
    need(new_text.index(b"isrefinlist FLST") < new_text.index(b"rCrosshairRef.GetLifeState"), "the source order")
    inside = set(range(co + LIFE, co + END)) | set(range(to + a, to + c))
    need(all(x == y or n in inside for n, (x, y) in enumerate(zip(src, out))), "a byte outside the blocks changed")
    return out


def main():
    with open(SRC, "rb") as fh:
        out = build(fh.read())
    sha = hashlib.sha256(out).hexdigest()[:16]
    if "--status" in sys.argv:
        same = os.path.exists(DST) and open(DST, "rb").read() == out
        print("installed file equals the build" if same else "installed file DIFFERS or is missing", sha)
        return 0 if same else 1
    print("checks passed", len(out), sha)
    if "--check" not in sys.argv:
        os.makedirs(os.path.dirname(DST), exist_ok=True)
        with open(DST, "wb") as fh:
            fh.write(out)
        print("written", DST)
    return 0


if __name__ == "__main__":
    sys.exit(main())
