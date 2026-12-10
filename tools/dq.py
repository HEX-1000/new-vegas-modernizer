# /// script
# requires-python = ">=3.10"
# dependencies = ["capstone"]
# ///
"""Queries on a Windows dump of FalloutNV.exe, also a full one of about 2 GiB: the file is mapped (mmap), not read
into memory. Made on 2026-12-07 from the load crash's scripts (reference/wildcard/crash/20261207/sit5/read/dq.py,
dq_lib.py, disfn.py and sit6/read/cmp_code.py, which stay as they are).

    python tools/dq.py <dump> info
    python tools/dq.py <dump> ranges [lo hi]            the dump's memory ranges (hex va)
    python tools/dq.py <dump> mem <va> [bytes]          dwords, with module names and RTTI names of vtable pointers
    python tools/dq.py <dump> find <dword> [lo hi]      every aligned dword equal to the value (va range optional)
    python tools/dq.py <dump> findb <hexbytes> [lo hi]  every place of a byte string
    python tools/dq.py <dump> str <va>                  the C string at va
    python tools/dq.py <dump> form <formid> ...         where the game's form map puts a form ID, and its header
    python tools/dq.py <dump> where <va> ...            module and offset of addresses
    uv run tools/dq.py <dump> dis <va> [count] [--from-start]
                                                        disassemble from the dump (any module); --from-start
                                                        begins after the last run of CC bytes before va
    uv run tools/dq.py <dump> diff <lo> <hi>            the dump's bytes of FalloutNV.exe against the image copy
                                                        reference/fnv/probe/mem/FalloutNV_image.bin (2026-11-25):
                                                        runs that differ (a plugin's patch or hook shows as one)

`dis` and `diff` need capstone (`uv run` reads the header above); the other commands need no package.
`form` reads the form map at 0x011C54C0 (its bucket count at +4, the buckets at +8; an entry is next, ID, form).
Checked on 2026-12-07 on sitting 5's full dump (reference/wildcard/crash/20261207/sit5/run1/FalloutNV.exe.9352.dmp):
`form FF0023E5` gives "at 2627B000", `diff 0x4698A0 0x469FD3` gives 0 runs, `diff 0x853500 0x853700` gives 2:
the rel32 of the call at 0x853562 (to nvse_stewie_tweaks.dll+0x2D5A0, its index lookup) and of the jump at
0x853570 (to +0x2D670).
"""
import mmap
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mdmp_read import Dump  # noqa: E402

IMAGE = HERE.parent / "reference" / "fnv" / "probe" / "mem" / "FalloutNV_image.bin"
BASE = 0x00400000
FORM_MAP = 0x011C54C0
FIND_MAX = 4000


def load(path):
    """mdmp_read.Dump over a mapped file (Dump() itself reads the whole file into memory)."""
    f = open(path, "rb")
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    dmp = Dump.__new__(Dump)
    dmp.d = d = m
    sig, _ver, nstreams, dir_rva, _chk, dmp.time, dmp.flags = struct.unpack_from("<4sIIIIIQ", d, 0)
    if sig != b"MDMP":
        raise SystemExit("not a minidump")
    dmp.streams = {}
    for i in range(nstreams):
        typ, size, rva = struct.unpack_from("<III", d, dir_rva + 12 * i)
        dmp.streams[typ] = (rva, size)
    dmp.modules = dmp._modules()
    dmp.unloaded = dmp._unloaded()
    dmp.mem = dmp._memory()
    dmp.threads = dmp._threads()
    dmp.tinfo = dmp._thread_info()
    return dmp


class Img:
    """The exe's image copy: its bytes and the RTTI names of its vtables."""

    def __init__(self):
        self.d = IMAGE.read_bytes()

    def u32(self, va):
        o = va - BASE
        if 0 <= o <= len(self.d) - 4:
            return struct.unpack_from("<I", self.d, o)[0]
        return None

    def rtti(self, vt):
        """Class name when vt is a vtable of the exe (by the image's RTTI), else ''."""
        if not (0x00FD0000 <= vt < 0x01200000):
            return ""
        col = self.u32(vt - 4)
        if col is None or not (0x00FD0000 <= col < 0x01200000):
            return ""
        td = self.u32(col + 12)
        off = self.u32(col + 4)
        if td is None or not (0x01100000 <= td < 0x01270000):
            return ""
        o = td + 8 - BASE
        e = self.d.find(b"\0", o)
        s = self.d[o:e]
        if not s.startswith(b".?A") or len(s) > 120:
            return ""
        name = s.decode("ascii", "replace")[4:].rstrip("@")
        return name + ("+0x%X" % off if off else "")


def u32(dmp, va):
    b = dmp.read(va, 4)
    return struct.unpack("<I", b)[0] if b and len(b) == 4 else None


def hx(s):
    return int(s, 16)


def operand_note(dmp, ins, strings=False):
    """The module of an address operand and, with strings, the C string it points to."""
    note = ""
    for tok in ins.op_str.replace("[", " ").replace("]", " ").replace(",", " ").split():
        if tok.startswith("0x") and len(tok) >= 8:
            try:
                v = int(tok, 16)
            except ValueError:
                continue
            w = dmp.where(v)
            if w:
                note = "  ; " + w
            if strings and dmp.module_at(v) is not None:
                s2 = bytes(dmp.read(v, 60) or b"").split(b"\0")[0]
                if len(s2) >= 4 and all(32 <= c < 127 for c in s2):
                    note += ' "%s"' % s2.decode()
    return note


def cmd_dis(dmp, va, count, from_start):
    from capstone import CS_ARCH_X86, CS_MODE_32, Cs
    lo = va
    if from_start:
        back = bytes(dmp.read(va - 0x1000, 0x1000) or b"")
        i = len(back)
        while i >= 2 and not (back[i - 1] == 0xCC and back[i - 2] == 0xCC):
            i -= 1
        if i >= 2:
            lo = va - len(back) + i
        print("start %08X (after the CC run before %08X)" % (lo, va) if lo != va else
              "no CC run in the 0x1000 bytes before %08X; from it" % va)
        count += max(0, (va - lo)) // 2
    code = bytes(dmp.read(lo, count * 15) or b"")
    if not code:
        raise SystemExit("address %08X is not in the dump" % lo)
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for j, ins in enumerate(md.disasm(code, lo)):
        if j >= count:
            break
        print("%08X  %-22s %-6s %s%s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str,
                                        operand_note(dmp, ins, strings=True)))


def cmd_diff(dmp, lo, hi):
    img = Img()
    live = bytes(dmp.read(lo, hi - lo) or b"")
    if len(live) < hi - lo:
        raise SystemExit("%08X..%08X: the dump has %d of the %d bytes" % (lo, hi, len(live), hi - lo))
    old = img.d[lo - BASE:hi - BASE]
    if len(old) < hi - lo:
        raise SystemExit("%08X..%08X lies outside the image copy" % (lo, hi))
    runs = []
    i = 0
    while i < len(live):
        if live[i] != old[i]:
            j = i   # a run ends after three bytes that agree
            while j < len(live) and (live[j] != old[j] or (j + 1 < len(live) and live[j + 1] != old[j + 1])
                                     or (j + 2 < len(live) and live[j + 2] != old[j + 2])):
                j += 1
            runs.append((lo + i, lo + j))
            i = j
        else:
            i += 1
    print("%08X..%08X: %d runs differ" % (lo, hi, len(runs)))
    for s, e in runs:
        print("--- %08X..%08X" % (s, e))
        print("    image: %s" % old[s - lo:e - lo].hex(" "))
        print("    dump:  %s" % live[s - lo:e - lo].hex(" "))
        try:
            from capstone import CS_ARCH_X86, CS_MODE_32, Cs
        except ImportError:
            continue
        md = Cs(CS_ARCH_X86, CS_MODE_32)
        for ins in md.disasm(live[s - lo:min(e - lo + 8, len(live))], s):
            print("    %08X  %-6s %s%s" % (ins.address, ins.mnemonic, ins.op_str, operand_note(dmp, ins)))


def cmd_mem(dmp, va, n):
    img = Img()
    b = dmp.read(va, n)
    if b is None:
        raise SystemExit("address %08X is not in the dump" % va)
    for o in range(0, len(b) - 3, 4):
        v = struct.unpack_from("<I", b, o)[0]
        note = dmp.where(v)
        r = img.rtti(v)
        if r:
            note += "  vtable " + r
        else:
            t = u32(dmp, v) if v >= 0x10000 and not dmp.module_at(v) else None
            if t is not None:
                r2 = img.rtti(t)
                if r2:
                    note += "  -> object " + r2
        asc = "".join(chr(c) if 32 <= c < 127 else "." for c in b[o:o + 4])
        print("%08X +%03X  %08X  %s  %s" % (va + o, o, v, asc, note))


def cmd_form(dmp, ids):
    img = Img()
    mp = u32(dmp, FORM_MAP)
    if mp is None:
        raise SystemExit("the form map's pointer %08X is not in the dump" % FORM_MAP)
    n, buckets = u32(dmp, mp + 4), u32(dmp, mp + 8)
    if not n or buckets is None:
        raise SystemExit("the form map at %08X is not in the dump" % mp)
    for fid in ids:
        e = u32(dmp, buckets + 4 * (fid % n))
        found = None
        while e:
            if u32(dmp, e + 4) == fid:
                found = u32(dmp, e + 8)
                break
            e = u32(dmp, e)
        if not found:
            print("%08X: not in the form map" % fid)
            continue
        vt = u32(dmp, found)
        if vt is None:
            print("%08X: at %08X, not in the dump" % (fid, found))
            continue
        print("%08X: at %08X, vtable %08X %s, type %02X, flags %08X, id %08X" % (
            fid, found, vt, img.rtti(vt), (u32(dmp, found + 4) or 0) & 0xFF, u32(dmp, found + 8) or 0,
            u32(dmp, found + 0xC) or 0))


def cmd_find(dmp, pat, align, lo, hi):
    n = 0
    for start, size, rva in dmp.mem:
        if start + size <= lo or start >= hi:
            continue
        p, end = rva, rva + size
        while True:
            i = dmp.d.find(pat, p, end)
            if i < 0:
                break
            va = start + (i - rva)
            p = i + 1
            if va % align or not lo <= va < hi:
                continue
            print("%08X  %s" % (va, dmp.where(va)))
            n += 1
            if n >= FIND_MAX:
                print("stopped at %d" % FIND_MAX)
                return
    print("%d found" % n)


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    from_start = "--from-start" in a
    if from_start:
        a.remove("--from-start")
    dmp = load(a[0])
    cmd = a[1]
    lo = hx(a[2]) if cmd == "ranges" and len(a) > 2 else 0
    hi = hx(a[3]) if cmd == "ranges" and len(a) > 3 else 0xFFFFFFFF
    if cmd == "info":
        print("flags 0x%X, %d ranges, %d bytes of memory, %d threads, %d modules" % (
            dmp.flags, len(dmp.mem), sum(m[1] for m in dmp.mem), len(dmp.threads), len(dmp.modules)))
        print("streams", sorted(dmp.streams.items()))
    elif cmd == "ranges":
        for start, size, _rva in dmp.mem:
            if start + size > lo and start < hi:
                print("%08X..%08X  %8X" % (start, start + size, size))
    elif cmd == "mem":
        cmd_mem(dmp, hx(a[2]), int(a[3], 0) if len(a) > 3 else 0x40)
    elif cmd in ("find", "findb"):
        pat = struct.pack("<I", hx(a[2])) if cmd == "find" else bytes.fromhex(a[2])
        cmd_find(dmp, pat, 4 if cmd == "find" else 1, hx(a[3]) if len(a) > 3 else 0,
                 hx(a[4]) if len(a) > 4 else 0xFFFFFFFF)
    elif cmd == "str":
        print(repr(bytes(dmp.read(hx(a[2]), 256) or b"").split(b"\0")[0]))
    elif cmd == "form":
        cmd_form(dmp, [hx(s) for s in a[2:]])
    elif cmd == "where":
        for s in a[2:]:
            print("%08X %s" % (hx(s), dmp.where(hx(s)) or "(no module)"))
    elif cmd == "dis":
        cmd_dis(dmp, hx(a[2]), int(a[3], 0) if len(a) > 3 else 30, from_start)
    elif cmd == "diff":
        cmd_diff(dmp, hx(a[2]), hx(a[3]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
