"""Run the close-menu script's branches by the game's own rules (script runner 0x5E1550), before and after the fix.

The rules, read from the game's memory image: a false if or elseif, and an else after a taken branch, skip as many
statements as their count says; else and elseif look only at the state on top of the stack; endif pops it.
"""
import struct
import build as b

NAMES = {b"\x17\x27": "EquipItemAlt", b"\xb7\x15": "EquipMe", b"\x1a\x27": "DropMeAlt", b"\xd9\x11": "CIOS",
         b"\xd2\x3c": "UnequipItems", b"\x19\x27": "DropAlt"}


def conditions(typ, sel, action, throwable, worn, bath):
    """(bytes to look for in the expression, its value), first match wins."""
    return [
        (struct.pack("<H", b.IS_EQUIPPED) + b"\x00\x00\x20\x30", not worn),
        (bytes.fromhex("5810140200000020313020"), throwable),
        (bytes.fromhex("560107003707"), bath),
        (b"HotkeyEquipSpeedIncrease", bath),
        (bytes.fromhex("560100000100420104"), typ in (1, 4)),
        (bytes.fromhex("560100000100420304"), typ == 3),
        (bytes.fromhex("56010000070042011404"), sel == -1),
        (bytes.fromhex("56010000070042011405"), sel != -1),
        (bytes.fromhex("560100001100420005"), action != 0),
        (bytes.fromhex("560100001100420204"), action == 2),
        (bytes.fromhex("207311002031203d3d"), action == 1),
        (bytes.fromhex("207311002032203d3d"), action == 2),
    ]


def run(code, stop, **case):
    """The equip, drop and unequip commands run before the statement that starts with `stop`, and the if depth there."""
    sts, conds, stack, out, i = b.split(code), conditions(**case), [], [], 2

    def value(st):
        for key, val in conds:
            if key in st:
                return val
        return False    # quest item, chem checks: not taken

    while not sts[i].startswith(stop):
        st, op = sts[i], b.opcode(sts[i])
        i += 1
        if op in (b.IF, b.ELSEIF):
            if op == b.IF:
                stack.append(False)
            if not stack[-1] and value(st):
                stack[-1] = True
            else:
                i += struct.unpack_from("<H", st, 4)[0]
        elif op == b.ELSE:
            if stack[-1]:
                i += struct.unpack_from("<H", st, 4)[0]
            stack[-1] = True
        elif op == b.ENDIF:
            if stack:
                stack.pop()
        elif op == b.REFCALL and st[4:6] in NAMES:
            out.append(NAMES[st[4:6]])
    return out, len(stack)


def main():
    src = open(b.SRC, "rb").read()
    old = dict(b.fields(b.records(src)[0]))[b"SCDA"]
    new = dict(b.fields(b.records(b.build(src))[0]))[b"SCDA"]
    stop = bytes.fromhex("58140800")    # the first EnableKey after the actions
    base = dict(typ=1, sel=0, action=2, throwable=False, worn=False, bath=False)
    cases = [
        ("throwable, not in hand", dict(typ=4, throwable=True), ["EquipItemAlt"]),
        ("throwable, in hand", dict(typ=4, throwable=True, worn=True), []),
        ("throwable, not in hand, BATH on", dict(typ=4, throwable=True, bath=True), ["EquipItemAlt", "CIOS"]),
        ("gun, not in hand", {}, ["EquipMe"]),
        ("gun, in hand", dict(worn=True), ["EquipMe"]),
        ("empty square", dict(sel=-1), ["UnequipItems"]),
        ("drop a throwable", dict(typ=4, throwable=True, action=1), ["DropMeAlt"]),
        ("drop a gun", dict(action=1), ["DropMeAlt"]),
        ("cancel", dict(action=0), []),
        ("aid", dict(typ=3), ["EquipItemAlt"]),
        ("drop aid", dict(typ=3, action=1), ["DropAlt"]),
    ]
    bad = 0
    for name, change, want in cases:
        case = {**base, **change}
        was, now = run(old, stop, **case), run(new, stop, **case)
        ok = now == (want, 0)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:34} before {was}  after {now}")
    raise SystemExit(bad)


if __name__ == "__main__":
    main()
