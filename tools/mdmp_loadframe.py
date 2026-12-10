"""Read the crash's exception, registers and the save load's locals from a Windows crash dump of FalloutNV.exe.

    python tools/mdmp_loadframe.py <dump>...

Windows Error Reporting writes a minidump of every FalloutNV.exe crash to %LOCALAPPDATA%\\CrashDumps
(FalloutNV.exe.<pid>.dmp; stacks and the modules' data, no heap). The files rotate, so copy a dump that matters
into reference/wildcard/crash/wer/ first.

For each dump: the exception (code, address, parameters, thread), the debug registers and the registers of the
faulting thread, the thread's stack range, and, when a frame of that thread returns to 0x0085084B, the locals of
the game's load function 0x847DF0 in its second pass (read 2026-12-07 in the exe's image):

    [frame-0x3F0] index of the record's load buffer (file order)    [frame-0x290] number of buffers
    [frame-0x3F8] the load buffer                                    [frame-0x3F4] the form the buffer gave
    [frame-0x3FC] the record's form ID                               [frame-0x404] the record's form type
    [frame-0x408] the last reference that passed the call at 0x84893A (GetIsReference, vtable +0xF0)

The frame is looked for on the ebp chain first, then by a scan of the thread's stack for the return address.
Needs no packages (tools/mdmp_read.py is imported for the dump's memory).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mdmp_read import Dump  # noqa: E402

LOAD_RETURN = 0x0085084B
REGS = [("edi", 156), ("esi", 160), ("ebx", 164), ("edx", 168), ("ecx", 172), ("eax", 176), ("ebp", 180),
        ("eip", 184), ("eflags", 192), ("esp", 196)]


def u32(dmp, va):
    b = dmp.read(va, 4) if va is not None else None
    return struct.unpack("<I", b)[0] if b and len(b) == 4 else None


def h(v):
    return "%08X" % v if v is not None else "--------"


def words(dmp, va, n):
    b = dmp.read(va, n) if va else None
    if not b:
        return "not in the dump"
    return " ".join("%08X" % x for x in struct.unpack("<%dI" % (len(b) // 4), b[:len(b) // 4 * 4]))


def find_frame(dmp, ebp, stack_lo, stack_hi):
    f = ebp
    for _ in range(64):
        ret, nxt = u32(dmp, f + 4), u32(dmp, f)
        if ret is None:
            break
        if ret == LOAD_RETURN:
            return f, "the ebp chain"
        if not nxt or nxt <= f:
            break
        f = nxt
    a = stack_lo & ~3
    while a < stack_hi:
        if u32(dmp, a) == LOAD_RETURN:
            return a - 4, "a scan of the stack"
        a += 4
    return None, None


def report(path):
    dmp = Dump(path)
    d = dmp.d
    print("=====", Path(path).name)
    if 6 not in dmp.streams:
        print("no exception stream")
        return
    rva, _size = dmp.streams[6]
    tid, _al, code, _flags, _rec, addr, npar, _u = struct.unpack_from("<IIIIQQII", d, rva)
    params = struct.unpack_from("<15Q", d, rva + 40)[:npar]
    _csize, crva = struct.unpack_from("<II", d, rva + 160)
    print("exception %08X at %08X, thread %d, parameters %s" % (
        code, addr & 0xFFFFFFFF, tid, " ".join("%X" % (p & 0xFFFFFFFF) for p in params)))
    _cflags, dr0, dr1, dr2, dr3, dr6, dr7 = struct.unpack_from("<7I", d, crva)
    r = {n: struct.unpack_from("<I", d, crva + o)[0] for n, o in REGS}
    print("debug registers: dr0 %08X dr1 %08X dr2 %08X dr3 %08X dr6 %08X dr7 %08X" % (dr0, dr1, dr2, dr3, dr6, dr7))
    print(" ".join("%s %08X" % (n, r[n]) for n in ("eip", "esp", "ebp", "eax", "ebx", "ecx", "edx", "esi", "edi",
                                                    "eflags")))
    print("eip is in:", dmp.where(r["eip"]) or "no module")
    lo = hi = 0
    for t in dmp.threads:
        if t.get("tid") == tid:
            lo, size, _rva = t["stack"]
            hi = lo + size
            print("the thread's dumped stack: %08X to %08X; esp is %s it" % (lo, hi, "inside" if lo <= r["esp"] < hi
                                                                              else "OUTSIDE"))
    print("stack at esp:", " ".join(h(u32(dmp, r["esp"] + 4 * i)) for i in range(12)))
    frame, how = find_frame(dmp, r["ebp"], lo, hi)
    if frame is None:
        print("no frame that returns to %08X" % LOAD_RETURN)
        return
    loc = lambda off: u32(dmp, frame - off)  # noqa: E731
    flag = dmp.read(frame - 0x3FD, 1)
    print("the load's frame %08X (by %s): buffer index %s (%s) of %s (%s)" % (
        frame, how, h(loc(0x3F0)), loc(0x3F0), h(loc(0x290)), loc(0x290)))
    print("  record's form ID %s, form type %s, the form %s, the load buffer %s" % (
        h(loc(0x3FC)), h(loc(0x404)), h(loc(0x3F4)), h(loc(0x3F8))))
    print("  last reference that passed the call %s, the mismatch byte %s, the function's argument %s" % (
        h(loc(0x408)), "%02X" % flag[0] if flag else "--", h(u32(dmp, frame + 8))))
    print("  the form's 0x68 bytes:", words(dmp, loc(0x3F4), 0x68))
    print("  the buffer's 0x30 bytes:", words(dmp, loc(0x3F8), 0x30))


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        report(p)


if __name__ == "__main__":
    main()
