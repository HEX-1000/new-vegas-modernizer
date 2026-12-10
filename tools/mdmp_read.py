# /// script
# requires-python = ">=3.10"
# dependencies = ["capstone"]
# ///
"""Read a 32-bit Windows minidump (MiniDumpWriteDump) of a frozen or crashed game: modules, threads, stacks, handles.

    uv run mdmp_read.py <dump> info                      header, system, streams, module list
    uv run mdmp_read.py <dump> threads                   one line per thread: times, start address, eip
    uv run mdmp_read.py <dump> stack <tid> [--map DIR..] return addresses on a thread's stack (tid decimal or 0x hex)
    uv run mdmp_read.py <dump> handles [type]            the handle table (type, name, counts, owner of a mutant)
    uv run mdmp_read.py <dump> mem <va> [n]              n bytes of dumped memory at an address, as dwords
    uv run mdmp_read.py <dump> dis <va> [n] --map DIR..  n instructions of a module's file at a dumped address

A stack line is a dword on the stack that points into a module. With --map the module's file is looked up by name
under the given folders (recursively; the game folder and the mod folders), and a line is marked "call" when the
bytes before the address in that file are a call instruction, and "-" when they are not (then it is data or an
old value, not a return address; --all shows these too). Lines without a file are marked "?". The frame chain
(ebp) is marked "F". A --map entry NAME=FILE gives a flat memory image of a module instead of its file:
FalloutNV.exe's code is encrypted on disk, so pass FalloutNV.exe=reference/fnv/probe/mem/FalloutNV_image.bin.
A "call" line is still only a candidate: a stack keeps return addresses of calls that have returned.
"""
import os
import struct
import sys


class Dump:
    def __init__(self, path):
        self.d = d = open(path, "rb").read()
        sig, ver, nstreams, dir_rva, _chk, self.time, self.flags = struct.unpack_from("<4sIIIIIQ", d, 0)
        if sig != b"MDMP":
            raise SystemExit("not a minidump")
        self.streams = {}
        for i in range(nstreams):
            typ, size, rva = struct.unpack_from("<III", d, dir_rva + 12 * i)
            self.streams[typ] = (rva, size)
        self.modules = self._modules()
        self.unloaded = self._unloaded()
        self.mem = self._memory()
        self.threads = self._threads()
        self.tinfo = self._thread_info()

    def _str(self, rva):
        n = struct.unpack_from("<I", self.d, rva)[0]
        return self.d[rva + 4:rva + 4 + n].decode("utf-16-le", "replace")

    def _modules(self):
        out = []
        if 4 not in self.streams:
            return out
        rva, _ = self.streams[4]
        n = struct.unpack_from("<I", self.d, rva)[0]
        for i in range(n):
            o = rva + 4 + 108 * i
            base, size, _chk, stamp, name_rva = struct.unpack_from("<QIIII", self.d, o)
            fi = struct.unpack_from("<13I", self.d, o + 24)
            ver = "%d.%d.%d.%d" % (fi[2] >> 16, fi[2] & 0xFFFF, fi[3] >> 16, fi[3] & 0xFFFF) if fi[0] == 0xFEEF04BD else ""
            out.append({"base": base, "size": size, "stamp": stamp, "path": self._str(name_rva), "ver": ver})
        out.sort(key=lambda m: m["base"])
        return out

    def _unloaded(self):
        out = []
        if 14 not in self.streams:
            return out
        rva, _ = self.streams[14]
        hdr, ent, n = struct.unpack_from("<III", self.d, rva)
        for i in range(n):
            o = rva + hdr + ent * i
            base, size, _chk, stamp, name_rva = struct.unpack_from("<QIIII", self.d, o)
            out.append({"base": base, "size": size, "stamp": stamp, "path": self._str(name_rva)})
        return out

    def _memory(self):
        out = []
        if 5 in self.streams:
            rva, _ = self.streams[5]
            n = struct.unpack_from("<I", self.d, rva)[0]
            for i in range(n):
                start, size, drva = struct.unpack_from("<QII", self.d, rva + 4 + 16 * i)
                out.append((start, size, drva))
        if 9 in self.streams:
            rva, _ = self.streams[9]
            n, base = struct.unpack_from("<QQ", self.d, rva)
            for i in range(n):
                start, size = struct.unpack_from("<QQ", self.d, rva + 16 + 16 * i)
                out.append((start, size, base))
                base += size
        out.sort()
        return out

    def _threads(self):
        out = []
        if 3 not in self.streams:
            return out
        rva, _ = self.streams[3]
        n = struct.unpack_from("<I", self.d, rva)[0]
        for i in range(n):
            o = rva + 4 + 48 * i
            tid, susp, pclass, prio, teb, sstart, ssize, srva, csize, crva = struct.unpack_from("<IIIIQQIIII", self.d, o)
            ctx = {}
            if csize >= 204:
                names = ("gs", "fs", "es", "ds", "edi", "esi", "ebx", "edx", "ecx", "eax", "ebp", "eip", "cs", "eflags", "esp", "ss")
                vals = struct.unpack_from("<16I", self.d, crva + 140)
                ctx = dict(zip(names, vals))
            out.append({"tid": tid, "suspend": susp, "pclass": pclass, "prio": prio, "teb": teb,
                        "stack": (sstart, ssize, srva), "ctx": ctx, "ctx_size": csize})
        return out

    def _thread_info(self):
        out = {}
        if 17 not in self.streams:
            return out
        rva, _ = self.streams[17]
        hdr, ent, n = struct.unpack_from("<III", self.d, rva)
        for i in range(n):
            o = rva + hdr + ent * i
            tid, dflags, derr, exitst, create, exit_, kernel, user, start, aff = struct.unpack_from("<IIIIQQQQQQ", self.d, o)
            out[tid] = {"create": create, "kernel": kernel / 1e7, "user": user / 1e7, "start": start, "flags": dflags}
        return out

    def module_at(self, va):
        for m in self.modules:
            if m["base"] <= va < m["base"] + m["size"]:
                return m
        return None

    def where(self, va):
        m = self.module_at(va)
        if m:
            return "%s+0x%X" % (os.path.basename(m["path"]), va - m["base"])
        for m in self.unloaded:
            if m["base"] <= va < m["base"] + m["size"]:
                return "(unloaded) %s+0x%X" % (os.path.basename(m["path"]), va - m["base"])
        return ""

    def read(self, va, n):
        for start, size, rva in self.mem:
            if start <= va < start + size:
                n = min(n, start + size - va)
                return self.d[rva + (va - start):rva + (va - start) + n]
        return None


class Files:
    """Module files on disk, found by base name under the --map folders."""

    def __init__(self, roots):
        self.images = {}
        self.roots = []
        for r in roots:                              # NAME=FILE: a flat memory image of module NAME
            if "=" in r and not os.path.exists(r):
                name, path = r.split("=", 1)
                self.images[name.lower()] = open(path, "rb").read()
            else:
                self.roots.append(r)
        self.index = None
        self.cache = {}

    def _build(self):
        self.index = {}
        for root in self.roots:
            if os.path.isfile(root):
                self.index.setdefault(os.path.basename(root).lower(), []).append(root)
                continue
            for dp, _dn, fn in os.walk(root):
                for f in fn:
                    if f.lower().endswith((".dll", ".exe", ".asi", ".dll.mohidden")):
                        self.index.setdefault(f.lower(), []).append(os.path.join(dp, f))

    def pe(self, mod):
        """The parsed file of a dumped module, or None. The module's own path is tried first."""
        key = mod["path"].lower()
        if key in self.cache:
            return self.cache[key]
        if self.index is None:
            self._build()
        cands = []
        wow = mod["path"].replace("\\System32\\", "\\SysWOW64\\").replace("\\system32\\", "\\SysWOW64\\")
        for c in (wow, mod["path"]):                 # a 32-bit process sees SysWOW64 as System32
            if os.path.isfile(c) and c not in cands:
                cands.append(c)
        cands += self.index.get(os.path.basename(mod["path"]).lower(), [])
        found = None
        for c in cands:
            try:
                d = open(c, "rb").read()
                pe = struct.unpack_from("<I", d, 0x3C)[0]
                stamp = struct.unpack_from("<I", d, pe + 8)[0]
                size = struct.unpack_from("<I", d, pe + 24 + 56)[0]
            except Exception:
                continue
            if stamp == mod["stamp"] and size == mod["size"]:
                found = (c, d, pe)
                break
        self.cache[key] = found
        return found

    def exports(self, mod):
        """Sorted (rva, name) of the module file's named exports."""
        key = "exp:" + mod["path"].lower()
        if key in self.cache:
            return self.cache[key]
        out = []
        f = self.pe(mod)
        if f:
            _path, d, pe = f
            rva, _size = struct.unpack_from("<II", d, pe + 24 + 96)
            o = self._off(d, pe, rva) if rva else None
            if o is not None:
                _nfun, nname = struct.unpack_from("<II", d, o + 20)
                afun, aname, aord = struct.unpack_from("<III", d, o + 28)
                fo, no, oo = (self._off(d, pe, x) for x in (afun, aname, aord))
                for i in range(nname):
                    so = self._off(d, pe, struct.unpack_from("<I", d, no + 4 * i)[0])
                    name = d[so:d.index(b"\0", so)].decode("ascii", "replace")
                    ordi = struct.unpack_from("<H", d, oo + 2 * i)[0]
                    out.append((struct.unpack_from("<I", d, fo + 4 * ordi)[0], name))
                out.sort()
        self.cache[key] = out
        return out

    def symbol(self, mod, va):
        """The nearest named export at or below an address: a hint, the address may lie in a later function."""
        rva = va - mod["base"]
        best = None
        for r, name in self.exports(mod):
            if r > rva:
                break
            best = (r, name)
        if best and rva - best[0] < 0x1000:
            return "%s+0x%X" % (best[1], rva - best[0])
        return ""

    @staticmethod
    def _off(d, pe, rva):
        nsec = struct.unpack_from("<H", d, pe + 6)[0]
        optsz = struct.unpack_from("<H", d, pe + 20)[0]
        for i in range(nsec):
            o = pe + 24 + optsz + 40 * i
            vsz, sva, rsz, raw = struct.unpack_from("<IIII", d, o + 8)
            if sva <= rva < sva + max(vsz, rsz):
                return raw + (rva - sva)
        return None

    def bytes_at(self, mod, va, n, before=0):
        img = self.images.get(os.path.basename(mod["path"]).lower())
        if img is not None:                          # a flat image of the module as it stood in memory
            o = va - mod["base"] - before
            return img[o:o + n + before] if 0 <= o < len(img) else None
        f = self.pe(mod)
        if not f:
            return None
        _path, d, pe = f
        nsec = struct.unpack_from("<H", d, pe + 6)[0]
        optsz = struct.unpack_from("<H", d, pe + 20)[0]
        rva = va - mod["base"] - before
        for i in range(nsec):
            o = pe + 24 + optsz + 40 * i
            vsz, sva, rsz, raw = struct.unpack_from("<IIII", d, o + 8)
            if sva <= rva < sva + rsz:
                return d[raw + (rva - sva):raw + (rva - sva) + n + before]
        return None


def is_call_before(b):
    """b: the 7 bytes before a candidate return address."""
    if b is None or len(b) < 7:
        return None
    if b[2] == 0xE8:
        return True
    if b[5] == 0xFF and (b[6] >> 3) & 7 == 2 and b[6] >> 6 in (0, 3) and b[6] & 7 not in (4, 5):
        return True                                  # call reg / call [reg]
    if b[4] == 0xFF and (b[5] >> 3) & 7 == 2 and (b[5] >> 6 == 1 or (b[5] >> 6 == 0 and b[5] & 7 == 4)):
        return True                                  # call [reg+d8] / call [sib]
    if b[3] == 0xFF and (b[4] >> 3) & 7 == 2 and b[4] >> 6 == 1 and b[4] & 7 == 4:
        return True                                  # call [sib+d8]
    if b[1] == 0xFF and (b[2] >> 3) & 7 == 2 and (b[2] >> 6 == 2 or (b[2] >> 6 == 0 and b[2] & 7 == 5)):
        return True                                  # call [reg+d32] / call [d32]
    if b[0] == 0xFF and (b[1] >> 3) & 7 == 2 and b[1] & 7 == 4 and (b[1] >> 6 == 2 or b[1] >> 6 == 0):
        return True                                  # call [sib+d32]
    return False


def cmd_info(dmp):
    import datetime
    print("time %s UTC, flags 0x%X, streams %s" % (
        datetime.datetime.fromtimestamp(dmp.time, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), dmp.flags,
        ", ".join("%d (%d bytes)" % (t, s[1]) for t, s in sorted(dmp.streams.items()))))
    if 7 in dmp.streams:
        rva, _ = dmp.streams[7]
        arch, _lvl, _rev, ncpu, _pt, major, minor, build = struct.unpack_from("<HHHBBIII", dmp.d, rva)
        print("system: arch %d, %d processors, Windows %d.%d build %d" % (arch, ncpu, major, minor, build))
    print("%d threads, %d memory ranges (%d bytes), %d modules, %d unloaded" % (
        len(dmp.threads), len(dmp.mem), sum(m[1] for m in dmp.mem), len(dmp.modules), len(dmp.unloaded)))
    for m in dmp.modules:
        print("%08X %8X  %-12s %s" % (m["base"], m["size"], m["ver"], m["path"]))
    for m in dmp.unloaded:
        print("unloaded %08X %8X  %s" % (m["base"], m["size"], m["path"]))


def cmd_threads(dmp):
    print("%-7s %-4s %-5s %9s %9s  %-36s %-36s %s" % ("tid", "susp", "prio", "kernel s", "user s", "start", "eip", "esp"))
    for t in dmp.threads:
        ti = dmp.tinfo.get(t["tid"], {})
        c = t["ctx"]
        start = ti.get("start", 0)
        print("%-7d %-4d %-5d %9.3f %9.3f  %-36s %-36s %08X" % (
            t["tid"], t["suspend"], t["prio"], ti.get("kernel", -1), ti.get("user", -1),
            dmp.where(start) or "%08X" % start, dmp.where(c.get("eip", 0)) or "%08X" % c.get("eip", 0), c.get("esp", 0)))


def cmd_stack(dmp, tid, files, show_all=False):
    t = next((t for t in dmp.threads if t["tid"] == tid), None)
    if not t:
        raise SystemExit("no thread %d" % tid)
    c = t["ctx"]
    sstart, ssize, srva = t["stack"]
    em = dmp.module_at(c["eip"])
    print("thread %d: eip %08X %s  %s" % (tid, c["eip"], dmp.where(c["eip"]), files.symbol(em, c["eip"]) if files and em else ""))
    print("  eax %08X ebx %08X ecx %08X edx %08X esi %08X edi %08X ebp %08X esp %08X" % (
        c["eax"], c["ebx"], c["ecx"], c["edx"], c["esi"], c["edi"], c["ebp"], c["esp"]))
    print("  stack memory %08X..%08X (%d bytes)" % (sstart, sstart + ssize, ssize))
    data = dmp.d[srva:srva + ssize]
    frames = set()
    ebp = c["ebp"]
    for _ in range(400):
        if not (sstart <= ebp < sstart + ssize - 8) or ebp & 3:
            break
        frames.add(ebp + 4)
        nxt = struct.unpack_from("<I", data, ebp - sstart)[0]
        if nxt <= ebp:
            break
        ebp = nxt
    for o in range(0, ssize - 3, 4):
        addr = sstart + o
        if addr < c["esp"]:
            continue
        v = struct.unpack_from("<I", data, o)[0]
        m = dmp.module_at(v)
        if not m:
            continue
        mark = "?"
        if files:
            ok = is_call_before(files.bytes_at(m, v, 0, before=7))
            mark = "?" if ok is None else ("call" if ok else "-")
        if mark == "-" and not show_all:
            continue
        sym = files.symbol(m, v) if files else ""
        print("  %08X  %08X  %-4s %s %s  %s" % (addr, v, mark, "F" if addr in frames else " ", dmp.where(v), sym))


def cmd_handles(dmp, want=None):
    if 12 not in dmp.streams:
        raise SystemExit("no handle stream")
    rva, _ = dmp.streams[12]
    hdr, ent, n, _res = struct.unpack_from("<IIII", dmp.d, rva)
    counts = {}
    for i in range(n):
        o = rva + hdr + ent * i
        h, type_rva, name_rva, attr, access, hcount, pcount = struct.unpack_from("<QIIIIII", dmp.d, o)
        typ = dmp._str(type_rva) if type_rva else ""
        name = dmp._str(name_rva) if name_rva else ""
        counts[typ] = counts.get(typ, 0) + 1
        extra = ""
        if ent >= 40:
            info_rva = struct.unpack_from("<I", dmp.d, o + 32)[0]
            while info_rva:
                nxt, ityp, isize = struct.unpack_from("<III", dmp.d, info_rva)
                body = dmp.d[info_rva + 12:info_rva + 12 + isize]
                if ityp == 1 and isize >= 12:        # MiniThreadInformation1: CLIENT_ID-like (pid, tid)
                    extra += " thread info %s" % (struct.unpack_from("<%dI" % (isize // 4), body),)
                elif ityp in (2, 3):                 # mutant: count, owned, abandoned / owner pid, tid
                    extra += " mutant info%d %s" % (ityp - 1, struct.unpack_from("<%dI" % (isize // 4), body),)
                else:
                    extra += " info type %d (%d bytes) %s" % (ityp, isize, body[:32].hex())
                info_rva = nxt
        if want is None or typ.lower() == want.lower():
            print("%6X  %-22s handles %-3d pointers %-6d %s%s" % (h, typ, hcount, pcount, name, extra))
    print("; ".join("%s %d" % kv for kv in sorted(counts.items())))


def cmd_mem(dmp, va, n):
    b = dmp.read(va, n)
    if b is None:
        raise SystemExit("address %08X is not in the dump" % va)
    for o in range(0, len(b) - 3, 4):
        v = struct.unpack_from("<I", b, o)[0]
        print("%08X  %08X  %s" % (va + o, v, dmp.where(v)))


def cmd_dis(dmp, va, n, files):
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    m = dmp.module_at(va)
    if not m:
        raise SystemExit("address %08X is in no module" % va)
    code = files.bytes_at(m, va, n * 15)
    if not code:
        raise SystemExit("no file with the dump's time stamp and size, and no image, for %s" % m["path"])
    print(dmp.where(va))
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for k, ins in enumerate(md.disasm(code, va)):
        if k >= n:
            break
        print("  %08X  %-20s %s %s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str))


def main():
    a = sys.argv[1:]
    roots = []
    if "--map" in a:
        i = a.index("--map")
        roots = a[i + 1:]
        a = a[:i]
    show_all = "--all" in a
    a = [x for x in a if x != "--all"]
    if len(a) < 2:
        raise SystemExit(__doc__)
    dmp = Dump(a[0])
    files = Files(roots) if roots else None
    if a[1] == "info":
        cmd_info(dmp)
    elif a[1] == "threads":
        cmd_threads(dmp)
    elif a[1] == "stack":
        cmd_stack(dmp, int(a[2], 0), files, show_all)
    elif a[1] == "handles":
        cmd_handles(dmp, a[2] if len(a) > 2 else None)
    elif a[1] == "mem":
        cmd_mem(dmp, int(a[2], 16), int(a[3], 0) if len(a) > 3 else 64)
    elif a[1] == "dis":
        cmd_dis(dmp, int(a[2], 16), int(a[3], 0) if len(a) > 3 else 20, files)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
