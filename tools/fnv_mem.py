# /// script
# requires-python = ">=3.10"
# dependencies = ["capstone"]
# ///
"""Read FalloutNV.exe's code and data from the running game, and disassemble from the copy.

The exe's code section is encrypted on disk (Steam stub), so engine code can only be read from
the running process. `dump` copies the exe's image out of the process once; every other command
works on that copy, with the game closed.

    python tools/fnv_mem.py dump                      (game running; writes reference/fnv/probe/mem/)
    uv run tools/fnv_mem.py dis 0x941B60 [-n 40]      disassemble N instructions from an address
    uv run tools/fnv_mem.py func 0x941B60 [-n 400]    disassemble the function that holds an address
    uv run tools/fnv_mem.py vt 0x108AA3C 0x458 0x45C  vtable entries at byte offsets
    uv run tools/fnv_mem.py xref 0x884EB0             call / jump sites and data words that name an address
    uv run tools/fnv_mem.py f32 0x11D044C [count]     floats at an address (u32, str likewise)
    uv run tools/fnv_mem.py who 0x6DAE050             the loaded module that holds an address

`dump` needs no packages. The dump is the user's own game image: it stays on this machine and is
never part of a release. Game settings: the value of a setting is at its address + 4.
"""
import ctypes
import ctypes.wintypes as wt
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEM_DIR = ROOT / "reference" / "fnv" / "probe" / "mem"
IMAGE_BASE = 0x00400000


# ---------------------------------------------------------------- dump

def find_pid(name):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class PROCESSENTRY32(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD),
                    ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD),
                    ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
                    ("szExeFile", ctypes.c_char * 260)]

    k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
    snap = k32.CreateToolhelp32Snapshot(0x2, 0)
    entry = PROCESSENTRY32()
    entry.dwSize = ctypes.sizeof(entry)
    pid = None
    ok = k32.Process32First(wt.HANDLE(snap), ctypes.byref(entry))
    while ok:
        if entry.szExeFile.decode("mbcs", "replace").lower() == name.lower():
            pid = entry.th32ProcessID
            break
        ok = k32.Process32Next(wt.HANDLE(snap), ctypes.byref(entry))
    k32.CloseHandle(wt.HANDLE(snap))
    return pid


def cmd_dump(args):
    out = Path(args[0]) if args else MEM_DIR
    out.mkdir(parents=True, exist_ok=True)
    pid = find_pid("FalloutNV.exe")
    if pid is None:
        print("FalloutNV.exe is not running")
        return 1
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    k32.OpenProcess.restype = wt.HANDLE
    handle = k32.OpenProcess(0x0410, False, pid)  # QUERY_INFORMATION | VM_READ
    if not handle:
        print("OpenProcess failed:", ctypes.get_last_error())
        return 1
    handle = wt.HANDLE(handle)

    def read(addr, size):
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t(0)
        ok = k32.ReadProcessMemory(handle, ctypes.c_void_p(addr), buf, ctypes.c_size_t(size), ctypes.byref(got))
        return buf.raw[:got.value] if ok else b""

    header = read(IMAGE_BASE, 0x1000)
    if header[:2] != b"MZ":
        print("no image at 0x400000")
        return 1
    pe = struct.unpack_from("<I", header, 0x3C)[0]
    size_of_image = struct.unpack_from("<I", header, pe + 0x50)[0]
    image = bytearray(size_of_image)
    missing = 0
    for off in range(0, size_of_image, 0x1000):
        page = read(IMAGE_BASE + off, 0x1000)
        if len(page) == 0x1000:
            image[off:off + 0x1000] = page
        else:
            missing += 1
    (out / "FalloutNV_image.bin").write_bytes(image)

    # Loaded modules (32-bit list), so a hook target outside the exe can be named.
    class MODULEINFO(ctypes.Structure):
        _fields_ = [("lpBaseOfDll", ctypes.c_void_p), ("SizeOfImage", wt.DWORD), ("EntryPoint", ctypes.c_void_p)]

    mods = (wt.HMODULE * 2048)()
    needed = wt.DWORD(0)
    lines = []
    if psapi.EnumProcessModulesEx(handle, mods, ctypes.sizeof(mods), ctypes.byref(needed), 0x01):
        count = needed.value // ctypes.sizeof(wt.HMODULE)
        for i in range(min(count, 2048)):
            info = MODULEINFO()
            name = ctypes.create_unicode_buffer(520)
            hmod = wt.HMODULE(mods[i])
            psapi.GetModuleInformation(handle, hmod, ctypes.byref(info), ctypes.sizeof(info))
            psapi.GetModuleFileNameExW(handle, hmod, name, 520)
            lines.append(f"{info.lpBaseOfDll or 0:08X} {info.SizeOfImage:08X} {name.value}")
    (out / "modules.txt").write_text("\n".join(sorted(lines)) + "\n", encoding="utf-8")
    k32.CloseHandle(handle)
    print(f"pid {pid}: image {size_of_image:#x} bytes, {missing} unreadable pages, {len(lines)} modules -> {out}")
    return 0


# ---------------------------------------------------------------- reading the copy

class Image:
    def __init__(self, folder=MEM_DIR):
        self.data = (folder / "FalloutNV_image.bin").read_bytes()
        self.mods = []
        mod_file = folder / "modules.txt"
        if mod_file.exists():
            for line in mod_file.read_text(encoding="utf-8").splitlines():
                parts = line.split(" ", 2)
                if len(parts) == 3:
                    self.mods.append((int(parts[0], 16), int(parts[1], 16), parts[2]))
        pe = struct.unpack_from("<I", self.data, 0x3C)[0]
        nsec = struct.unpack_from("<H", self.data, pe + 6)[0]
        opt = struct.unpack_from("<H", self.data, pe + 20)[0]
        self.sections = []
        for i in range(nsec):
            s = pe + 24 + opt + 40 * i
            name = self.data[s:s + 8].rstrip(b"\0").decode("latin1")
            vsize, vaddr = struct.unpack_from("<II", self.data, s + 8)
            chars = struct.unpack_from("<I", self.data, s + 36)[0]
            self.sections.append((name, IMAGE_BASE + vaddr, vsize, chars))

    def inside(self, addr):
        return IMAGE_BASE <= addr < IMAGE_BASE + len(self.data)

    def bytes(self, addr, size):
        off = addr - IMAGE_BASE
        return self.data[off:off + size]

    def u32(self, addr):
        return struct.unpack_from("<I", self.data, addr - IMAGE_BASE)[0]

    def code_range(self):
        for name, va, size, chars in self.sections:
            if name == ".text":
                return va, va + size
        return IMAGE_BASE + 0x1000, IMAGE_BASE + len(self.data)

    def who(self, addr):
        if self.inside(addr):
            for name, va, size, _c in self.sections:
                if va <= addr < va + size:
                    return f"FalloutNV.exe {name}"
            return "FalloutNV.exe"
        for base, size, path in self.mods:
            if base <= addr < base + size:
                return f"{Path(path).name}+{addr - base:#x}"
        return "?"

    def cstr(self, addr):
        if not self.inside(addr):
            return None
        off = addr - IMAGE_BASE
        end = self.data.find(b"\0", off, off + 96)
        if end < 0:
            return None
        s = self.data[off:end]
        if len(s) >= 4 and all(32 <= c < 127 for c in s):
            return s.decode("latin1")
        return None


def num(text):
    return int(text, 16) if text.lower().startswith("0x") else int(text, 16 if any(c in "abcdefABCDEF" for c in text) else 10)


def opt(args, flag, default):
    if flag in args:
        i = args.index(flag)
        value = args[i + 1]
        del args[i:i + 2]
        return num(value)
    return default


def disasm(img, start, count=None, end=None):
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    from capstone.x86 import X86_OP_IMM, X86_OP_MEM
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    md.detail = True
    size = (end - start) if end else 16 * (count or 40)
    lines = 0
    for ins in md.disasm(img.bytes(start, size), start):
        note = ""
        for op in ins.operands:
            value = None
            if op.type == X86_OP_IMM:
                value = op.imm & 0xFFFFFFFF
            elif op.type == X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0:
                value = op.mem.disp & 0xFFFFFFFF
            if value is None or value < 0x10000:
                continue
            if not img.inside(value):
                who = img.who(value)
                if who != "?":
                    note = f" ; -> {who}"
            else:
                text = img.cstr(value)
                if text and not ins.mnemonic.startswith(("j", "call")):
                    note = f' ; "{text}"'
        raw = ins.bytes.hex()
        print(f"{ins.address:08X}  {raw:<20s} {ins.mnemonic} {ins.op_str}{note}")
        lines += 1
        if count and lines >= count:
            break


def func_start(img, addr):
    """Nearest address at or before addr that follows padding (CC or 90) or a ret, scanning back."""
    lo, _hi = img.code_range()
    a = addr
    while a > lo:
        prev = img.bytes(a - 1, 1)[0]
        here = img.bytes(a, 3)
        if here[:3] == b"\x55\x8B\xEC" and prev in (0xCC, 0x90, 0xC3):
            return a
        if here[:3] == b"\x55\x8B\xEC" and img.bytes(a - 3, 1)[0] == 0xC2:
            return a
        a -= 1
    return addr


def cmd_dis(img, args):
    count = opt(args, "-n", 40)
    disasm(img, num(args[0]), count=count)


def cmd_func(img, args):
    count = opt(args, "-n", 400)
    addr = num(args[0])
    start = func_start(img, addr)
    print(f"; function start {start:08X} (heuristic), asked {addr:08X}")
    disasm(img, start, count=count)


def cmd_vt(img, args):
    base = num(args[0])
    for a in args[1:]:
        off = num(a)
        target = img.u32(base + off)
        print(f"[{base:08X}+{off:#05x}] = {target:08X}  {img.who(target)}")


def cmd_xref(img, args):
    target = num(args[0])
    lo, hi = img.code_range()
    code = img.bytes(lo, hi - lo)
    pos = 0
    while True:
        i = min((p for p in (code.find(b"\xE8", pos), code.find(b"\xE9", pos)) if p >= 0), default=-1)
        if i < 0 or i + 5 > len(code):
            break
        rel = struct.unpack_from("<i", code, i + 1)[0]
        if (lo + i + 5 + rel) & 0xFFFFFFFF == target:
            kind = "call" if code[i] == 0xE8 else "jmp"
            print(f"{lo + i:08X}  {kind}")
        pos = i + 1
    needle = struct.pack("<I", target)
    pos = 0
    while True:
        i = img.data.find(needle, pos)
        if i < 0:
            break
        print(f"{IMAGE_BASE + i:08X}  word ({img.who(IMAGE_BASE + i)})")
        pos = i + 1


def cmd_values(img, args, kind):
    addr = num(args[0])
    count = num(args[1]) if len(args) > 1 else 1
    if kind == "str":
        print(repr(img.cstr(addr)))
        return
    for i in range(count):
        raw = img.bytes(addr + 4 * i, 4)
        value = struct.unpack("<f" if kind == "f32" else "<I", raw)[0]
        print(f"{addr + 4 * i:08X}  " + (f"{value:.6g}" if kind == "f32" else f"{value:08X}"))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    cmd = args.pop(0)
    if cmd == "dump":
        return cmd_dump(args)
    img = Image()
    if cmd == "dis":
        cmd_dis(img, args)
    elif cmd == "func":
        cmd_func(img, args)
    elif cmd == "vt":
        cmd_vt(img, args)
    elif cmd == "xref":
        cmd_xref(img, args)
    elif cmd in ("f32", "u32", "str"):
        cmd_values(img, args, cmd)
    elif cmd == "who":
        print(img.who(num(args[0])))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
