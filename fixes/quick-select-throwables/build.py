r"""Repair Quick Select Throwables' close-menu script (crash of 2026-12-28 18:25:30).

QuickSelectCloseMenu (0100C503, an override of QuickSelect.esp's) equips the picked weapon when the menu key is let go.
Two things are changed in it, in the compiled script and in its source text:

1. A throwable that is already in hand is not equipped again. The list's script sent EquipItemAlt for it; the game's
   equip queue keeps the raw address of the worn stack's extra data list, and that list can be freed before it is used.
2. Seven jump counts are one too high: the compiler counted the line `ref rEquipSpeedIncrease`, declared inside the
   blocks, as a statement. With OptionalBATHIntegration=0 the jump over the BATH block lands on the `else` of the block
   outside it, so EquipMe, meant for guns, runs after EquipItemAlt. The counts are set right, and the declaration
   moves to the top of the source text, so that a recompile does not bring the fault back.

The new lines add bytes, so the block length, the two while loops' jump addresses, the script header's length and the
record's and group's sizes move with them. No other record changes. The list's file is read, never written.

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
NAME = "Quick Select Throwables.esp"
SRC = os.path.join(ROOT, "mods", "Quick Select Throwables", NAME)
DST = os.path.join(ROOT, "mods", "[NoDelete] MU Quick Select Throwables Fix", NAME)
SRC_SIZE = 64264
GROUP, RECORD, FORM = 0x7E, 0x96, 0x0100C503
BEGIN, END, IF, ELSE, ELSEIF, ENDIF, REFCALL = 0x10, 0x11, 0x16, 0x17, 0x18, 0x19, 0x1C
WHILE, LOOP = 0x153B, 0x153C
IS_EQUIPPED = 0x15B9
# QuickSelectShowMenu's own `QuickSelect.aEquipped[i] = rItem.IsEquipped`, which gives the opcode
IS_EQUIPPED_USE = bytes.fromhex("560304006206" "560100000f00" "18" "580200b915")
WRONG = {2: (69, 68), 5: (28, 27), 10: (22, 21), 19: (12, 11), 20: (8, 7), 22: (5, 4), 23: (3, 2)}
EQUIP = 21  # the statement Player.EquipItemAlt (rWepInvRef.gbo)
EQUIP_CODE = bytes.fromhex("1c0001001727" "0f00" "0100ffff0b005802000314" "04000000")


def need(ok, what):
    if not ok:
        raise SystemExit(f"FAILED: {what}; nothing written")


def fields(rec):
    """[(type, data)] of a record's bytes, with a check that the fields fill it."""
    size, pos, out = struct.unpack_from("<I", rec, 4)[0], 24, []
    need(size == len(rec) - 24, "a record's size")
    while pos < len(rec):
        t, n = struct.unpack_from("<4sH", rec, pos)
        out.append((t, rec[pos + 6:pos + 6 + n]))
        pos += 6 + n
    need(pos == len(rec), "a record's fields do not fill it")
    return out


def records(buf):
    pos, out = 24 + struct.unpack_from("<I", buf, 4)[0], []
    need(pos == GROUP and struct.unpack_from("<I", buf, pos + 4)[0] == len(buf) - GROUP, "the group does not fill the file")
    pos += 24
    while pos < len(buf):
        n = 24 + struct.unpack_from("<I", buf, pos + 4)[0]
        out.append(buf[pos:pos + n])
        pos += n
    need(pos == len(buf), "the records do not fill the group")
    return out


def split(code):
    pos, out = 0, []
    while pos < len(code):
        op, n = struct.unpack_from("<HH", code, pos)
        size = 8 + struct.unpack_from("<H", code, pos + 6)[0] if op == REFCALL else 4 + n
        out.append(code[pos:pos + size])
        pos += size
    need(pos == len(code), "the compiled script does not parse to its last byte")
    return out


def opcode(st):
    return struct.unpack_from("<H", st)[0]


def put16(st, at, value):
    return st[:at] + struct.pack("<H", value) + st[at + 2:]


def put32(st, at, value):
    return st[:at] + struct.pack("<I", value) + st[at + 4:]


def true_counts(sts):
    """{index of an if, elseif or else: the statements up to the branch that closes it}."""
    stack, out = [], {}
    for i, st in enumerate(sts):
        op = opcode(st)
        if op in (ELSE, ELSEIF, ENDIF):
            j = stack.pop()
            out[j] = i - j - 1
        if op in (IF, ELSE, ELSEIF):
            stack.append(i)
    need(not stack, "an if without endif")
    return out


def loop_ends(sts):
    """{index of a while: the code offset after its loop statement}."""
    stack, out, pos = [], {}, 0
    for i, st in enumerate(sts):
        pos += len(st)
        if opcode(st) == WHILE:
            stack.append(i)
        elif opcode(st) == LOOP:
            out[stack.pop()] = pos
    need(not stack, "a while without loop")
    return out


def verify_code(code, wrong):
    """The compiled script is consistent, but for the listed wrong counts."""
    sts = split(code)
    for i, n in true_counts(sts).items():
        got = struct.unpack_from("<H", sts[i], 4)[0]
        need((got, n) == wrong[i] if i in wrong else got == n, f"the jump count of statement {i} is {got}, not {n}")
    for i, end in loop_ends(sts).items():
        need(struct.unpack_from("<I", sts[i], 4)[0] == end, f"the jump of the while at statement {i}")
    need(opcode(sts[1]) == BEGIN and opcode(sts[-1]) == END, "begin and end")
    need(struct.unpack_from("<I", sts[1], 6)[0] == len(code) - len(sts[0]) - len(sts[1]), "the block's length")
    return sts


def fix_code(code):
    sts = verify_code(code, WRONG)
    need(sts[EQUIP] == EQUIP_CODE, "EquipItemAlt is not where it was read")
    # if rWepInvRef.IsEquipped == 0
    expr = b"\x20\x72\x02\x00\x58" + struct.pack("<HH", IS_EQUIPPED, 0) + b"\x20\x30\x20\x3d\x3d"
    guard = struct.pack("<HHHH", IF, 4 + len(expr), 1, len(expr)) + expr
    sts[EQUIP:EQUIP + 1] = [guard, sts[EQUIP], struct.pack("<HH", ENDIF, 0)]
    for i, n in true_counts(sts).items():
        sts[i] = put16(sts[i], 4, n)
    for i, end in loop_ends(sts).items():
        sts[i] = put32(sts[i], 4, end)
    sts[1] = put32(sts[1], 6, sum(map(len, sts[2:])))
    new = b"".join(sts)
    verify_code(new, {})
    return new


def once(text, old, new):
    need(text.count(old) == 1, f"a source line is not unique: {old!r}")
    return text.replace(old, new)


def fix_text(text):
    tab = b"\t" * 6
    text = once(text, b"\t" * 8 + b"ref rEquipSpeedIncrease\r\n", b"")
    text = once(text, b"ref rTemp\r\n", b"ref rTemp\r\nref rEquipSpeedIncrease\r\n")
    line = b"Player.EquipItemAlt (rWepInvRef.gbo)\r\n"
    return once(text, tab + line, tab + b"if rWepInvRef.IsEquipped == 0 ; MU: not again when already in hand\r\n" + tab + b"\t"
                + line + tab + b"endif\r\n")


def build(src):
    need(len(src) == SRC_SIZE, "the list's plugin has another size (updated?)")
    recs = records(src)
    need(struct.unpack_from("<4sIII", recs[0])[::3] == (b"SCPT", FORM), "the record is not at its place")
    menu = [f for r in recs for f in [dict(fields(r))] if f.get(b"EDID") == b"QuickSelectShowMenu\0"]
    need(len(menu) == 1 and IS_EQUIPPED_USE in menu[0][b"SCDA"], "IsEquipped's opcode")
    old, body = fields(recs[0]), b""
    code = fix_code(dict(old)[b"SCDA"])
    for t, data in old:
        if t == b"SCHR":
            need(struct.unpack_from("<I", data, 8)[0] == len(dict(old)[b"SCDA"]), "the script header's length")
            data = put32(data, 8, len(code))
        elif t == b"SCDA":
            data = code
        elif t == b"SCTX":
            data = fix_text(data)
        body += struct.pack("<4sH", t, len(data)) + data
    rec = put32(recs[0][:24], 4, len(body)) + body
    out = src[:GROUP + 24] + rec + b"".join(recs[1:])
    out = put32(out, GROUP + 4, len(out) - GROUP)

    new = records(out)
    need(new[1:] == recs[1:] and out[:GROUP] == src[:GROUP], "another record changed")
    changed = [a[0] for a, b in zip(old, fields(new[0])) if a != b]
    need(changed == [b"SCHR", b"SCDA", b"SCTX"] and len(old) == len(fields(new[0])), f"the changed fields: {changed}")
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
