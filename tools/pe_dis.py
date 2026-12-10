# /// script
# requires-python = ">=3.10"
# dependencies = ["capstone"]
# ///
"""Read a 32-bit PE DLL from disk: sections, exports, strings' users, game addresses, disassembly.

    uv run pe_dis.py <dll> info
    uv run pe_dis.py <dll> game            immediates and displacements inside FalloutNV.exe's image
    uv run pe_dis.py <dll> str <text>      code that names a string (by its address)
    uv run pe_dis.py <dll> dis <va> [n]    disassemble n instructions from a virtual address
    uv run pe_dis.py <dll> xref <va>       code that names an address (call, jump, immediate, memory)
"""
import struct
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import X86_OP_IMM, X86_OP_MEM


class PE:
    def __init__(self, path):
        self.d = open(path, "rb").read()
        d = self.d
        pe = struct.unpack_from("<I", d, 0x3C)[0]
        nsec = struct.unpack_from("<H", d, pe + 6)[0]
        optsz = struct.unpack_from("<H", d, pe + 20)[0]
        opt = pe + 24
        self.base = struct.unpack_from("<I", d, opt + 28)[0]
        self.entry = struct.unpack_from("<I", d, opt + 16)[0]
        self.dirs = [struct.unpack_from("<II", d, opt + 96 + 8 * i) for i in range(16)]
        self.secs = []
        for i in range(nsec):
            o = opt + optsz + 40 * i
            name = d[o:o + 8].rstrip(b"\0").decode()
            vsz, va, rsz, raw = struct.unpack_from("<IIII", d, o + 8)
            self.secs.append((name, va, vsz, raw, rsz))

    def off(self, va):
        rva = va - self.base
        for name, sva, vsz, raw, rsz in self.secs:
            if sva <= rva < sva + max(vsz, rsz):
                return raw + (rva - sva)
        return None

    def sec(self, name):
        for s in self.secs:
            if s[0] == name:
                return s
        return None

    def exports(self):
        rva, size = self.dirs[0]
        if not rva:
            return {}
        o = self.off(self.base + rva)
        nfun, nname = struct.unpack_from("<II", self.d, o + 20)
        afun, aname, aord = struct.unpack_from("<III", self.d, o + 28)
        out = {}
        for i in range(nname):
            nrva = struct.unpack_from("<I", self.d, self.off(self.base + aname) + 4 * i)[0]
            no = self.off(self.base + nrva)
            name = self.d[no:self.d.index(b"\0", no)].decode()
            ordi = struct.unpack_from("<H", self.d, self.off(self.base + aord) + 2 * i)[0]
            frva = struct.unpack_from("<I", self.d, self.off(self.base + afun) + 4 * i)[0]
            out[name] = self.base + frva
        return out

    def imports(self):
        rva, size = self.dirs[1]
        out = {}
        if not rva:
            return out
        o = self.off(self.base + rva)
        while True:
            oft, _, _, nrva, ft = struct.unpack_from("<IIIII", self.d, o)
            if not nrva:
                break
            no = self.off(self.base + nrva)
            dll = self.d[no:self.d.index(b"\0", no)].decode()
            t = self.off(self.base + (oft or ft))
            i = 0
            while True:
                v = struct.unpack_from("<I", self.d, t + 4 * i)[0]
                if not v:
                    break
                if v & 0x80000000:
                    nm = "#%d" % (v & 0xFFFF)
                else:
                    fo = self.off(self.base + v) + 2
                    nm = self.d[fo:self.d.index(b"\0", fo)].decode()
                out[self.base + ft + 4 * i] = dll + "!" + nm
                i += 1
            o += 20
        return out


def text_insns(pe):
    name, va, vsz, raw, rsz = pe.sec(".text")
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.detail = True
    md.skipdata = True
    code = pe.d[raw:raw + min(vsz, rsz)]
    return (i for i in md.disasm(code, pe.base + va) if i.id != 0)


def cstr(pe, va):
    o = pe.off(va)
    if o is None:
        return None
    e = pe.d.find(b"\0", o)
    s = pe.d[o:e]
    if 2 <= len(s) < 200 and all(32 <= c < 127 for c in s):
        return s.decode()
    return None


def main():
    pe = PE(sys.argv[1])
    cmd = sys.argv[2]
    imps = pe.imports()
    if cmd == "info":
        print("base %08X entry %08X" % (pe.base, pe.base + pe.entry))
        for s in pe.secs:
            print("  %-8s va %08X vsize %06X raw %06X rsize %06X" % (s[0], pe.base + s[1], s[2], s[3], s[4]))
        for k, v in pe.exports().items():
            print("  export %s %08X" % (k, v))
        return
    if cmd == "game":
        lo, hi = 0x00401000, 0x01270000
        for ins in text_insns(pe):
            hits = []
            for op in ins.operands:
                if op.type == X86_OP_IMM and lo <= (op.imm & 0xFFFFFFFF) < hi:
                    hits.append(op.imm & 0xFFFFFFFF)
                if op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0 and lo <= (op.mem.disp & 0xFFFFFFFF) < hi:
                    hits.append(op.mem.disp & 0xFFFFFFFF)
            if hits:
                print("%08X  %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
        return
    if cmd == "str":
        want = sys.argv[3].encode()
        addrs = []
        start = 0
        while True:
            i = pe.d.find(want, start)
            if i < 0:
                break
            start = i + 1
            for name, sva, vsz, raw, rsz in pe.secs:
                if raw <= i < raw + rsz:
                    addrs.append(pe.base + sva + (i - raw))
        print("string at", ["%08X" % a for a in addrs])
        for ins in text_insns(pe):
            for op in ins.operands:
                v = None
                if op.type == X86_OP_IMM:
                    v = op.imm & 0xFFFFFFFF
                elif op.type == X86_OP_MEM:
                    v = op.mem.disp & 0xFFFFFFFF
                if v in addrs:
                    print("%08X  %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
        return
    if cmd == "xref":
        want = int(sys.argv[3], 16)
        for ins in text_insns(pe):
            for op in ins.operands:
                v = None
                if op.type == X86_OP_IMM:
                    v = op.imm & 0xFFFFFFFF
                elif op.type == X86_OP_MEM:
                    v = op.mem.disp & 0xFFFFFFFF
                if v == want:
                    print("%08X  %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
        return
    if cmd == "dis":
        va = int(sys.argv[3], 16)
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 60
        o = pe.off(va)
        md = Cs(CS_ARCH_X86, CS_MODE_32)
        md.detail = True
        k = 0
        for ins in md.disasm(pe.d[o:o + n * 15], va):
            note = ""
            for op in ins.operands:
                v = None
                if op.type == X86_OP_IMM:
                    v = op.imm & 0xFFFFFFFF
                elif op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0:
                    v = op.mem.disp & 0xFFFFFFFF
                if v is None:
                    continue
                if v in imps:
                    note = "  ; " + imps[v]
                else:
                    s = cstr(pe, v)
                    if s:
                        note = '  ; "%s"' % s
            print("%08X  %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str, note))
            k += 1
            if k >= n:
                break
        return


main()
