r"""Find a form in the running FalloutNV.exe and watch its first dword for writes, from outside the game.

    python tools/fnv_watch.py find <form id> [<form id> ...]
    python tools/fnv_watch.py watch <form id> --out <folder> [--seconds N] [--stop FILE]
    python tools/fnv_watch.py watch --pid <pid> --addr <hex> --out <folder> [--seconds N] [--stop FILE]
    python tools/fnv_watch.py threads [--pid <pid>]

threads (version 36's sitting; "The load crash, the watch inside NVCombat", Build, item 3): for each thread of the
       game its ID, whether it is hidden from debuggers (NtQueryInformationThread, class 0x11, ThreadHideFromDebugger),
       its start address (class 9) and that address's module, in the order the threads were made (GetThreadTimes);
       the first is the main thread. Reads only; does not attach. Since 2026-12-07 `watch` is not used on the game for
       a write the main thread may make ("sitting 3 read", item 7); `find` and `threads` only read.

docs/feature-plan.md, F7, "The load crash, to catch". 64-bit Python, standard library only; the game is a 32-bit
(WOW64) process, so thread contexts go through Wow64GetThreadContext / Wow64SetThreadContext.

find:  the form's address from the game's form map (the map that 0x4839C0 reads: [0x11C54C0] is the map, +4 the
       bucket count, +8 the buckets; an entry is next, form ID, form; the bucket is the ID modulo the count). It
       prints the first dword (a plain reference's vtable is 0102F55C) and its module, the type byte (+4), the flags
       (+8), the ID at +0xC as a check, the base form's ID (the form at +0x20), the position (+0x30), the parent cell
       (+0x40), the pointer at +0x64 and the root node at its +0x14 (the path of 0x43FCD0, the reference's Get3D):
       the node's vtable, its module and its name (+8). Then the bytes from 0x80 before the form to 0x100 after its
       start, as dwords; a dword equal to the form's first dword is marked.
watch: attaches as a debugger (kill-on-exit off: the game lives on when the tool ends or dies) and sets a 4-byte
       write breakpoint (DR0, DR7 = 000D0001) on the form's first dword in every thread: those reported at the
       attach and those made later. The value is read once before the attach. Output in <out>:
         watch.txt    every line the tool prints, with clock times
         hits.jsonl   one JSON record per hit or fault (below)
         *.dmp        minidumps, written by tools/fnv_dump32.ps1 from 32-bit PowerShell while the game is held
       A hit's record: clock time, thread, the exception code, eip (the instruction AFTER the write: a data
       breakpoint traps after the writing instruction ran), its module, the 16 bytes before eip and the 16 at it,
       the registers, the dword's value now, and 96 stack dwords from esp with the module of each that lies in a
       module's code section.
       When the value first differs from the one read at the start, the tool prints `value changed` once and writes
       value_changed.dmp, then goes on watching.
       A first-chance exception that is not the watch's own and whose eip lies outside every module (heap data run
       as code: the 2026-12-06 crashes had eip 8D036002 and 8D03600B) gets the same record, plus the exception's
       parameters and the 0x80 bytes at ecx, and fault.dmp. Then the breakpoints are cleared in every thread and the
       tool detaches with the exception still pending: the system passes it on as not handled, so the game's own
       handlers and CrashLogger see it as they would without the watch.
       A second-chance exception (an exception no handler took while the tool was attached) gets the same record,
       second_chance.dmp and the same detach; the game then ends without a CrashLogger log, because a process
       under a debugger does not run its unhandled-exception filter.
       Every other exception goes back unhandled (C++ exceptions, thread names and the rest are the game's own).
       The end comes after --seconds, when the --stop file appears, at Ctrl+C, or when the game exits. The tool
       then holds every thread, clears the breakpoints, takes the debug events already queued (a hit among them is
       recorded), lets the threads go and detaches. Once a second it reads the dword; a change with no hit is
       printed as `value changed without a hit` (a kernel write, or a thread without the breakpoint).
       Exit code: 0 at a normal end, 3 when the attach fails, 4 when the game exited while watched.
--pid/--addr: watch any 32-bit process and address (the check outside the game, tools/fnv_watch_test/).

Lines to wait for in watch.txt: `watching <addr> in <n> threads` (the breakpoints are set; start what provokes the
write), `hit <n>`, `value changed`, `fault`, `detached`, `the process exited`, `end`.
"""
import ctypes
import ctypes.wintypes as wt
import json
import struct
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fnv_mem import find_pid  # noqa: E402

FORM_MAP = 0x011C54C0
REFR_VTABLE = 0x0102F55C
PS32 = r"C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe"
DUMP_PS1 = Path(__file__).resolve().parent / "fnv_dump32.ps1"

# debug events and statuses
EXCEPTION_DEBUG_EVENT, CREATE_THREAD_DEBUG_EVENT, CREATE_PROCESS_DEBUG_EVENT = 1, 2, 3
EXIT_THREAD_DEBUG_EVENT, EXIT_PROCESS_DEBUG_EVENT, LOAD_DLL_DEBUG_EVENT = 4, 5, 6
DBG_CONTINUE, DBG_EXCEPTION_NOT_HANDLED = 0x00010002, 0x80010001
BREAKPOINTS = (0x80000003, 0x4000001F)      # native, WOW64
SINGLE_STEPS = (0x80000004, 0x4000001E)     # native, WOW64 (a data breakpoint in 32-bit code comes as the second)
ERROR_SEM_TIMEOUT = 121

# WOW64_CONTEXT: 716 bytes
CTX_SIZE = 716
CTX_I386 = 0x00010000
CTX_CONTROL, CTX_INTEGER, CTX_SEGMENTS, CTX_DEBUG = CTX_I386 | 1, CTX_I386 | 2, CTX_I386 | 4, CTX_I386 | 0x10
CTX_ALL = CTX_CONTROL | CTX_INTEGER | CTX_SEGMENTS | CTX_DEBUG
OFF = {"Dr0": 4, "Dr6": 20, "Dr7": 24, "Edi": 156, "Esi": 160, "Ebx": 164, "Edx": 168, "Ecx": 172, "Eax": 176,
       "Ebp": 180, "Eip": 184, "EFlags": 192, "Esp": 196}
DR7_MASK = 0x000F0003            # L0, G0, RW0, LEN0
DR7_WRITE4 = 0x000D0001          # L0 on, RW0 = 01 (write), LEN0 = 11 (4 bytes)

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
H = wt.HANDLE
k32.OpenProcess.restype = H
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.ReadProcessMemory.argtypes = [H, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.DebugActiveProcess.argtypes = [wt.DWORD]
k32.DebugActiveProcessStop.argtypes = [wt.DWORD]
k32.DebugSetProcessKillOnExit.argtypes = [wt.BOOL]
k32.WaitForDebugEvent.argtypes = [ctypes.c_void_p, wt.DWORD]
k32.ContinueDebugEvent.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD]
k32.Wow64GetThreadContext.argtypes = [H, ctypes.c_void_p]
k32.Wow64SetThreadContext.argtypes = [H, ctypes.c_void_p]
k32.SuspendThread.argtypes = [H]
k32.SuspendThread.restype = wt.DWORD
k32.ResumeThread.argtypes = [H]
k32.ResumeThread.restype = wt.DWORD
k32.CloseHandle.argtypes = [H]
k32.VirtualQueryEx.argtypes = [H, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
k32.VirtualQueryEx.restype = ctypes.c_size_t
k32.K32GetMappedFileNameW.argtypes = [H, ctypes.c_void_p, wt.LPWSTR, wt.DWORD]
k32.WaitForSingleObject.argtypes = [H, wt.DWORD]


def clock():
    now = time.time()
    return time.strftime("%H:%M:%S", time.localtime(now)) + ".%03d" % int(now % 1 * 1000)


class Proc:
    """Reads a process's memory and names the module that holds an address."""

    def __init__(self, handle, pid):
        self.h = handle
        self.pid = pid
        self.mods = {}     # image base -> (name, size, [(code start, code end)])

    def read(self, addr, size):
        if addr < 0 or size <= 0:
            return None
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t(0)
        if not k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)) or got.value != size:
            return None
        return buf.raw

    def u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if b else None

    def region(self, addr):
        """(allocation base, type) of the region at addr, or None."""
        mbi = ctypes.create_string_buffer(48)
        if not k32.VirtualQueryEx(self.h, ctypes.c_void_p(addr), mbi, 48):
            return None
        alloc_base = struct.unpack_from("<Q", mbi, 8)[0]
        state, _protect, kind = struct.unpack_from("<III", mbi, 32)
        if state != 0x1000:          # MEM_COMMIT
            return alloc_base, 0
        return alloc_base, kind

    def module(self, addr):
        """(name, base, in code) when addr lies in a mapped image, else None."""
        for base, (name, size, code) in self.mods.items():
            if base <= addr < base + size:
                return name, base, any(a <= addr < b for a, b in code)
        r = self.region(addr)
        if not r or r[1] != 0x1000000:   # MEM_IMAGE
            return None
        base = r[0]
        info = self._load_module(base)
        if not info:
            return None
        name, size, code = info
        return name, base, any(a <= addr < b for a, b in code)

    def _load_module(self, base):
        hdr = self.read(base, 0x1000)
        if not hdr or hdr[:2] != b"MZ":
            return None
        pe = struct.unpack_from("<I", hdr, 0x3C)[0]
        if pe + 0x58 > len(hdr) or hdr[pe:pe + 4] != b"PE\0\0":
            return None
        nsec = struct.unpack_from("<H", hdr, pe + 6)[0]
        optsize = struct.unpack_from("<H", hdr, pe + 20)[0]
        size = struct.unpack_from("<I", hdr, pe + 0x50)[0]
        code = []
        for i in range(nsec):
            s = pe + 24 + optsize + 40 * i
            if s + 40 > len(hdr):
                break
            vsize, vaddr = struct.unpack_from("<II", hdr, s + 8)
            chars = struct.unpack_from("<I", hdr, s + 36)[0]
            if chars & 0x20000020:       # MEM_EXECUTE or CNT_CODE
                code.append((base + vaddr, base + vaddr + vsize))
        name_buf = ctypes.create_unicode_buffer(520)
        n = k32.K32GetMappedFileNameW(self.h, ctypes.c_void_p(base), name_buf, 520)
        name = name_buf.value.rsplit("\\", 1)[-1] if n else "image@%08X" % base
        self.mods[base] = (name, size, code)
        return self.mods[base]

    def who(self, addr):
        """'FalloutNV.exe 0084893A (code)', 'nvse_x.dll+0x1234 (code)', 'image ... (data)' or None."""
        m = self.module(addr)
        if not m:
            return None
        name, base, in_code = m
        where = ("%s %08X" % (name, addr)) if name.lower() == "falloutnv.exe" else ("%s+%#x" % (name, addr - base))
        return where + (" (code)" if in_code else " (data)")


def open_read(pid):
    # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ | SYNCHRONIZE
    h = k32.OpenProcess(0x0400 | 0x0010 | 0x00100000, False, pid)
    if not h:
        raise SystemExit("OpenProcess failed: error %d" % ctypes.get_last_error())
    return Proc(H(h), pid)


# ---------------------------------------------------------------- find

def lookup_form(p, form_id):
    fmap = p.u32(FORM_MAP)
    if not fmap:
        return None, "the form map pointer at %08X is empty" % FORM_MAP
    nb, buckets = p.u32(fmap + 4), p.u32(fmap + 8)
    if not nb or not buckets:
        return None, "the form map at %08X has no buckets" % fmap
    e = p.u32(buckets + (form_id % nb) * 4)
    steps = 0
    while e and steps < 10000:
        if p.u32(e + 4) == form_id:
            return p.u32(e + 8), None
        e = p.u32(e)
        steps += 1
    return None, "%08X is not in the form map (not in memory)" % form_id


def describe_form(p, form_id):
    """Lines that describe a form, and its address (or None)."""
    obj, why = lookup_form(p, form_id)
    if not obj:
        return [why], None
    b = p.read(obj, 0x68)
    if not b:
        return ["%08X: form at %08X cannot be read" % (form_id, obj)], None
    vt, = struct.unpack_from("<I", b, 0)
    kind = b[4]
    flags, ref_id = struct.unpack_from("<II", b, 8)
    base, = struct.unpack_from("<I", b, 0x20)
    x, y, z = struct.unpack_from("<fff", b, 0x30)
    cell, = struct.unpack_from("<I", b, 0x40)
    loaded, = struct.unpack_from("<I", b, 0x64)
    out = ["%08X: form at %08X" % (form_id, obj),
           "  first dword %08X (%s)%s" % (vt, p.who(vt) or "no module",
                                         "" if vt == REFR_VTABLE else "; a plain reference's is %08X" % REFR_VTABLE),
           "  type byte %02X, flags %08X, ID at +0xC %08X%s" % (kind, flags, ref_id,
                                                               "" if ref_id == form_id else " (NOT the asked ID)")]
    base_id = p.u32(base + 0xC) if base else None
    out.append("  base form %08X at %08X" % (base_id, base) if base_id is not None else "  base form pointer %08X" % base)
    out.append("  position %.1f %.1f %.1f" % (x, y, z))
    cell_id = p.u32(cell + 0xC) if cell else None
    out.append("  parent cell %s" % (("%08X at %08X" % (cell_id, cell)) if cell_id is not None else "%08X" % cell))
    if not loaded:
        out.append("  +0x64 is 0: no loaded data, no 3D")
    else:
        node = p.u32(loaded + 0x14)
        if not node:
            out.append("  +0x64 %08X, root node 0: no 3D" % loaded)
        else:
            nvt = p.u32(node)
            name_ptr = p.u32(node + 8)
            name = None
            if name_ptr:
                raw = p.read(name_ptr, 64) or b""
                name = raw.split(b"\0", 1)[0].decode("latin1", "replace")
            out.append("  +0x64 %08X, root node %08X: vtable %s (%s), name %r" % (
                loaded, node, "%08X" % nvt if nvt is not None else "?", p.who(nvt) if nvt else "no module", name))
    out.append("  bytes %08X..%08X (marked: equal to the first dword):" % (obj - 0x80, obj + 0x100))
    raw = p.read(obj - 0x80, 0x180)
    if not raw:
        out.append("    cannot be read")
    else:
        for row in range(0, 0x180, 0x20):
            words = struct.unpack_from("<8I", raw, row)
            cells = []
            for w in words:
                cells.append(("%08X*" if w == vt else "%08X ") % w)
            rel = row - 0x80
            out.append("    %08X %+05X  %s" % (obj - 0x80 + row, rel, " ".join(cells)))
    return out, obj


def cmd_find(args):
    pid = find_pid("FalloutNV.exe")
    if not pid:
        print("FalloutNV.exe is not running")
        return 1
    p = open_read(pid)
    for a in args:
        lines, _obj = describe_form(p, int(a, 16))
        print("\n".join(lines))
    return 0


# ---------------------------------------------------------------- watch

class Watch:
    def __init__(self, pid, addr, out, seconds, stop):
        self.pid, self.addr, self.out = pid, addr, out
        self.deadline = time.time() + seconds if seconds else None
        self.stop = stop
        self.threads = {}          # tid -> handle
        self.armed = False
        self.attached = False
        self.attach_bp_seen = False
        self.hits = 0
        self.changed = False
        self.start_value = None
        self.exited = None
        self.detached = False
        self.other = {}            # (code, first chance) -> count of exceptions passed back
        self.set_ok = self.set_fail = 0
        self.log = open(out / "watch.txt", "a", encoding="utf-8", newline="\n")
        self.jsonl = open(out / "hits.jsonl", "a", encoding="utf-8", newline="\n")
        self.p = None
        self.ev = ctypes.create_string_buffer(256)

    def say(self, text):
        line = "%s %s" % (clock(), text)
        print(line, flush=True)
        self.log.write(line + "\n")
        self.log.flush()

    # contexts ---------------------------------------------------------
    def get_ctx(self, th, flags=CTX_ALL):
        ctx = ctypes.create_string_buffer(CTX_SIZE)
        struct.pack_into("<I", ctx, 0, flags)
        if not k32.Wow64GetThreadContext(th, ctx):
            return None
        return ctx

    def set_dr(self, th, on):
        ctx = self.get_ctx(th, CTX_DEBUG)
        if ctx is None:
            return False
        dr7 = struct.unpack_from("<I", ctx, OFF["Dr7"])[0] & ~DR7_MASK
        if on:
            struct.pack_into("<I", ctx, OFF["Dr0"], self.addr)
            dr7 |= DR7_WRITE4
        else:
            struct.pack_into("<I", ctx, OFF["Dr0"], 0)
        struct.pack_into("<I", ctx, OFF["Dr7"], dr7)
        struct.pack_into("<I", ctx, OFF["Dr6"], 0)
        struct.pack_into("<I", ctx, 0, CTX_DEBUG)
        return bool(k32.Wow64SetThreadContext(th, ctx))

    def arm(self, tid, th):
        if self.set_dr(th, True):
            self.set_ok += 1
        else:
            self.set_fail += 1
            self.say("thread %d: the breakpoint could not be set (error %d)" % (tid, ctypes.get_last_error()))

    # records ----------------------------------------------------------
    def record(self, kind, tid, code, first, ex_addr, params=None):
        th = self.threads.get(tid)
        ctx = self.get_ctx(th) if th else None
        rec = {"kind": kind, "clock": clock(), "thread": tid, "code": "%08X" % code, "first_chance": bool(first),
               "exception_address": "%08X" % ex_addr}
        if params is not None:
            rec["parameters"] = ["%08X" % v for v in params]
        value = self.p.u32(self.addr)
        rec["value"] = "%08X" % value if value is not None else None
        if ctx is None:
            rec["context"] = "cannot be read (error %d)" % ctypes.get_last_error()
            return rec, None
        regs = {k: struct.unpack_from("<I", ctx, o)[0] for k, o in OFF.items()}
        rec["registers"] = {k.lower(): "%08X" % v for k, v in regs.items()}
        eip, esp = regs["Eip"], regs["Esp"]
        rec["eip_module"] = self.p.who(eip)
        before = self.p.read(eip - 16, 16)
        at = self.p.read(eip, 16)
        rec["bytes_before_eip"] = before.hex() if before else None
        rec["bytes_at_eip"] = at.hex() if at else None
        stack = self.p.read(esp, 96 * 4)
        if stack is None:
            # near the stack's top the 96 words run past the region: take what can be read, word by word
            parts = []
            for i in range(96):
                w = self.p.read(esp + 4 * i, 4)
                if w is None:
                    break
                parts.append(w)
            stack = b"".join(parts)
        words = []
        if stack:
            for i in range(len(stack) // 4):
                w = struct.unpack_from("<I", stack, 4 * i)[0]
                m = self.p.module(w) if w >= 0x10000 else None
                item = {"i": i, "value": "%08X" % w}
                if m and m[2]:
                    item["module"] = self.p.who(w)
                words.append(item)
        rec["stack"] = words
        return rec, regs

    def write_record(self, rec):
        self.jsonl.write(json.dumps(rec) + "\n")
        self.jsonl.flush()
        regs = rec.get("registers", {})
        self.say("  thread %d eip %s (%s) value %s" % (rec["thread"], regs.get("eip"),
                                                      rec.get("eip_module") or "outside every module",
                                                      rec.get("value")))
        if regs:
            self.say("  eax %s ebx %s ecx %s edx %s esi %s edi %s ebp %s esp %s" % tuple(
                regs[k] for k in ("eax", "ebx", "ecx", "edx", "esi", "edi", "ebp", "esp")))
        named = [w for w in rec.get("stack", []) if "module" in w]
        for w in named[:24]:
            self.say("  [esp+%#05x] %s %s" % (4 * w["i"], w["value"], w["module"]))

    def dump(self, name):
        path = self.out / name
        i = 2
        while path.exists():
            path = self.out / ("%s_%d.dmp" % (name[:-4], i))
            i += 1
        self.say("writing %s ..." % path.name)
        try:
            r = subprocess.run([PS32, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(DUMP_PS1),
                                "-ProcessId", str(self.pid), "-Out", str(path)],
                               capture_output=True, text=True, timeout=180)
            self.say("  %s" % (r.stdout.strip() or r.stderr.strip()[:300]))
        except Exception as e:      # noqa: BLE001 - a dump that fails must not stop the watch
            self.say("  the dump failed: %s" % e)

    # events -----------------------------------------------------------
    def on_exception(self, tid):
        u = 16
        code, _flags = struct.unpack_from("<II", self.ev, u)
        ex_addr = struct.unpack_from("<Q", self.ev, u + 16)[0]
        nparams = struct.unpack_from("<I", self.ev, u + 24)[0]
        params = list(struct.unpack_from("<15Q", self.ev, u + 32))[:min(nparams, 15)]
        first = struct.unpack_from("<I", self.ev, u + 152)[0]

        if code in BREAKPOINTS and not self.attach_bp_seen:
            self.attach_bp_seen = True
            self.armed = True
            for t, th in list(self.threads.items()):
                self.arm(t, th)
            self.say("watching %08X in %d threads (%d set, %d failed); value at the start %08X" % (
                self.addr, len(self.threads), self.set_ok, self.set_fail, self.start_value))
            return DBG_CONTINUE

        if code in SINGLE_STEPS:
            th = self.threads.get(tid)
            ctx = self.get_ctx(th, CTX_DEBUG) if th else None
            dr6 = struct.unpack_from("<I", ctx, OFF["Dr6"])[0] if ctx else 0
            if dr6 & 1:
                self.hits += 1
                self.say("hit %d" % self.hits)
                rec, _regs = self.record("hit", tid, code, first, ex_addr)
                rec["hit"] = self.hits
                self.write_record(rec)
                if th and ctx is not None:
                    struct.pack_into("<I", ctx, OFF["Dr6"], 0)
                    struct.pack_into("<I", ctx, 0, CTX_DEBUG)
                    k32.Wow64SetThreadContext(th, ctx)
                value = self.p.u32(self.addr)
                if value != self.start_value and not self.changed:
                    self.changed = True
                    self.say("value changed: %08X -> %s" % (self.start_value,
                                                           "%08X" % value if value is not None else "unreadable"))
                    self.dump("value_changed.dmp")
                return DBG_CONTINUE

        outside = ex_addr < 0x100000000 and self.p.module(ex_addr) is None
        if (first and outside) or not first:
            kind = "fault" if first else "second chance"
            self.say("%s: exception %08X at %08X, thread %d" % (kind, code, ex_addr, tid))
            rec, regs = self.record(kind, tid, code, first, ex_addr, params)
            if regs:
                at_ecx = self.p.read(regs["Ecx"], 0x80)
                rec["bytes_at_ecx"] = at_ecx.hex() if at_ecx else None
            self.write_record(rec)
            self.dump("fault.dmp" if first else "second_chance.dmp")
            self.detach_pending = True
            return DBG_EXCEPTION_NOT_HANDLED

        key = "%08X %s" % (code, "first" if first else "second")
        self.other[key] = self.other.get(key, 0) + 1
        return DBG_EXCEPTION_NOT_HANDLED

    def handle(self):
        """Handles the event in self.ev; returns the continue status."""
        code, _pid, tid = struct.unpack_from("<III", self.ev, 0)
        u = 16
        if code == EXCEPTION_DEBUG_EVENT:
            return self.on_exception(tid)
        if code == CREATE_PROCESS_DEBUG_EVENT:
            h_file, _h_proc, h_thread = struct.unpack_from("<QQQ", self.ev, u)
            if h_file:
                k32.CloseHandle(H(h_file))
            self.threads[tid] = H(h_thread)
            if self.armed:
                self.arm(tid, self.threads[tid])
        elif code == CREATE_THREAD_DEBUG_EVENT:
            h_thread = struct.unpack_from("<Q", self.ev, u)[0]
            self.threads[tid] = H(h_thread)
            if self.armed:
                self.arm(tid, self.threads[tid])
        elif code == EXIT_THREAD_DEBUG_EVENT:
            self.threads.pop(tid, None)
        elif code == EXIT_PROCESS_DEBUG_EVENT:
            self.exited = struct.unpack_from("<I", self.ev, u)[0]
        elif code == LOAD_DLL_DEBUG_EVENT:
            h_file = struct.unpack_from("<Q", self.ev, u)[0]
            if h_file:
                k32.CloseHandle(H(h_file))
        return DBG_CONTINUE

    def wait(self, ms):
        if k32.WaitForDebugEvent(self.ev, ms):
            return True
        err = ctypes.get_last_error()
        if err != ERROR_SEM_TIMEOUT:
            self.say("WaitForDebugEvent failed: error %d" % err)
            time.sleep(ms / 1000.0)
        return False

    def clear_all(self):
        cleared = 0
        for th in list(self.threads.values()):
            if self.set_dr(th, False):
                cleared += 1
        return cleared

    def finish(self):
        """Normal end: hold every thread, clear, take the queued events, let go, detach."""
        held = []
        for th in list(self.threads.values()):
            if k32.SuspendThread(th) != 0xFFFFFFFF:
                held.append(th)
        self.armed = False
        cleared = self.clear_all()
        drained = 0
        while self.wait(300):
            _code, _pid, tid = struct.unpack_from("<III", self.ev, 0)
            status = self.handle()
            drained += 1
            k32.ContinueDebugEvent(self.pid, tid, status)
            if self.exited is not None:
                break
        for th in held:
            k32.ResumeThread(th)
        if self.exited is None:
            ok = k32.DebugActiveProcessStop(self.pid)
            self.say("detached: %s; breakpoints cleared in %d of %d threads; %d queued events taken" % (
                "yes" if ok else "NO (error %d)" % ctypes.get_last_error(), cleared, len(self.threads), drained))
        self.detached = True

    def detach_now(self):
        """At a fault, with the event still pending: clear in every thread (all are held), then detach."""
        self.armed = False
        cleared = self.clear_all()
        ok = k32.DebugActiveProcessStop(self.pid)
        self.say("detached at the fault: %s; breakpoints cleared in %d of %d threads; the exception goes on to the "
                 "game" % ("yes" if ok else "NO (error %d)" % ctypes.get_last_error(), cleared, len(self.threads)))
        self.detached = True

    def run(self):
        self.p = open_read(self.pid)
        self.start_value = self.p.u32(self.addr)
        if self.start_value is None:
            self.say("%08X cannot be read in process %d" % (self.addr, self.pid))
            return 3
        self.say("process %d, address %08X (%s), value %08X; attaching" % (
            self.pid, self.addr, self.p.who(self.addr) or "not in a module", self.start_value))
        if not k32.DebugActiveProcess(self.pid):
            self.say("attach failed: error %d" % ctypes.get_last_error())
            return 3
        self.attached = True
        k32.DebugSetProcessKillOnExit(False)
        self.detach_pending = False
        pending = None
        last_check = time.time()
        reason = "?"
        try:
            while True:
                if self.deadline and time.time() >= self.deadline:
                    reason = "the time is up"
                    break
                if self.stop and self.stop.exists():
                    reason = "the stop file appeared"
                    break
                if self.armed and time.time() - last_check >= 1.0:
                    last_check = time.time()
                    v = self.p.u32(self.addr)
                    if v != self.start_value and not self.changed:
                        self.changed = True
                        self.say("value changed without a hit: %08X -> %s" % (
                            self.start_value, "%08X" % v if v is not None else "unreadable"))
                if not self.wait(100):
                    continue
                _code, _pid, tid = struct.unpack_from("<III", self.ev, 0)
                pending = tid
                status = self.handle()
                if self.detach_pending:
                    self.detach_now()
                    pending = None
                    reason = "the fault"
                    break
                k32.ContinueDebugEvent(self.pid, tid, status)
                pending = None
                if self.exited is not None:
                    reason = "the process exited"
                    break
        except KeyboardInterrupt:
            reason = "Ctrl+C"
            if pending is not None:
                k32.ContinueDebugEvent(self.pid, pending, DBG_CONTINUE)
        if self.exited is not None:
            self.say("the process exited (code %08X)" % (self.exited & 0xFFFFFFFF))
        elif not self.detached:
            self.finish()
        end_value = self.p.u32(self.addr) if self.exited is None else None
        self.say("end (%s): %d hits; value at the start %08X, now %s; value changed: %s" % (
            reason, self.hits, self.start_value, "%08X" % end_value if end_value is not None else "-",
            "yes" if self.changed else "no"))
        if self.other:
            self.say("exceptions passed back to the process: " + ", ".join(
                "%s x%d" % (k, n) for k, n in sorted(self.other.items())))
        self.log.close()
        self.jsonl.close()
        return 4 if self.exited is not None else 0


def opt(args, flag, default=None, cast=str):
    if flag in args:
        i = args.index(flag)
        value = args[i + 1]
        del args[i:i + 2]
        return cast(value)
    return default


def cmd_watch(args):
    out = opt(args, "--out", None, Path)
    seconds = opt(args, "--seconds", 0.0, float)
    stop = opt(args, "--stop", None, Path)
    pid = opt(args, "--pid", None, int)
    addr = opt(args, "--addr", None, lambda s: int(s, 16))
    if out is None:
        raise SystemExit("--out is required")
    out.mkdir(parents=True, exist_ok=True)
    if pid is None:
        pid = find_pid("FalloutNV.exe")
        if not pid:
            print("FalloutNV.exe is not running")
            return 1
    if addr is None:
        if not args:
            raise SystemExit("a form ID or --addr is required")
        form_id = int(args[0], 16)
        p = open_read(pid)
        lines, obj = describe_form(p, form_id)
        with open(out / "watch.txt", "a", encoding="utf-8", newline="\n") as f:
            f.write("%s find before the watch:\n%s\n" % (clock(), "\n".join(lines)))
        print("\n".join(lines))
        if not obj:
            return 3
        addr = obj
    return Watch(pid, addr, out, seconds, stop).run()


# ---------------------------------------------------------------- threads

class THREADENTRY32(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ThreadID", wt.DWORD),
                ("th32OwnerProcessID", wt.DWORD), ("tpBasePri", wt.LONG), ("tpDeltaPri", wt.LONG),
                ("dwFlags", wt.DWORD)]


def cmd_threads(args):
    """Each thread of the game: ID, hidden from debuggers or not, start address and its module, creation order.
    Reads only; does not attach."""
    pid = opt(args, "--pid", None, int) or find_pid("FalloutNV.exe")
    if not pid:
        print("FalloutNV.exe is not running")
        return 1
    k32.CreateToolhelp32Snapshot.restype = H
    k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
    k32.Thread32First.argtypes = [H, ctypes.POINTER(THREADENTRY32)]
    k32.Thread32Next.argtypes = [H, ctypes.POINTER(THREADENTRY32)]
    k32.OpenThread.restype = H
    k32.OpenThread.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    k32.GetThreadTimes.argtypes = [H] + [ctypes.POINTER(ctypes.c_ulonglong)] * 4
    nt = ctypes.WinDLL("ntdll")
    nt.NtQueryInformationThread.restype = ctypes.c_long
    nt.NtQueryInformationThread.argtypes = [H, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong,
                                            ctypes.POINTER(ctypes.c_ulong)]
    snap = k32.CreateToolhelp32Snapshot(0x4, 0)          # TH32CS_SNAPTHREAD
    if not snap or snap == H(-1).value:
        print("the thread snapshot failed: error %d" % ctypes.get_last_error())
        return 1
    tids = []
    te = THREADENTRY32()
    te.dwSize = ctypes.sizeof(te)
    ok = k32.Thread32First(snap, ctypes.byref(te))
    while ok:
        if te.th32OwnerProcessID == pid:
            tids.append(te.th32ThreadID)
        ok = k32.Thread32Next(snap, ctypes.byref(te))
    k32.CloseHandle(snap)
    p = open_read(pid)
    rows = []
    for tid in tids:
        h = k32.OpenThread(0x0040, False, tid)            # THREAD_QUERY_INFORMATION
        if not h:
            rows.append((None, tid, "cannot be opened (error %d)" % ctypes.get_last_error(), None, ""))
            continue
        hidden = ctypes.c_ubyte(0)
        st = nt.NtQueryInformationThread(h, 0x11, ctypes.byref(hidden), 1, None)    # ThreadHideFromDebugger
        hid = ("yes" if hidden.value else "no") if st == 0 else "status %08X" % (st & 0xFFFFFFFF)
        start = ctypes.c_void_p(0)
        st = nt.NtQueryInformationThread(h, 9, ctypes.byref(start), ctypes.sizeof(start), None)  # Win32StartAddress
        sa = (start.value or 0) if st == 0 else None
        times = [ctypes.c_ulonglong(0) for _ in range(4)]
        created = times[0].value if k32.GetThreadTimes(h, *[ctypes.byref(t) for t in times]) else None
        k32.CloseHandle(h)
        where = (p.who(sa) or "no module") if sa is not None and sa < 0x100000000 else "64-bit or unknown"
        rows.append((created, tid, hid, sa, where))
    rows.sort(key=lambda r: (r[0] is None, r[0] or 0))
    print("process %d: %d threads, in the order they were made (the first is the main thread)" % (pid, len(rows)))
    print("%5s  %-6s  %-22s  %-10s  %s" % ("order", "tid", "hidden from debuggers", "start", "start's module"))
    hidden_n = 0
    for i, (_c, tid, hid, sa, where) in enumerate(rows):
        hidden_n += hid == "yes"
        print("%5d  %-6d  %-22s  %-10s  %s" % (i + 1, tid, hid, "%08X" % sa if sa is not None else "?", where))
    print("hidden from debuggers: %d of %d" % (hidden_n, len(rows)))
    return 0


def main():
    args = sys.argv[1:]
    if not args or args[0] not in ("find", "watch", "threads"):
        print(__doc__)
        return 2
    cmd = args.pop(0)
    return {"find": cmd_find, "watch": cmd_watch, "threads": cmd_threads}[cmd](args)


if __name__ == "__main__":
    sys.exit(main())
