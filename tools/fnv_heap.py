"""Sample the game's default heap from outside the running game: how full it is, and its peak through a load.

    python tools/fnv_heap.py once                               one reading, printed
    python tools/fnv_heap.py vm                                 the process's address space, one walk, printed
    python tools/fnv_heap.py watch <out.csv> [--ms 20] [--seconds N] [--stop FILE]

`watch` reads every --ms milliseconds until the game ends, N seconds pass, the --stop file appears or Ctrl+C. It
writes one CSV row per change (seconds since the start, clock time, used, committed) and prints the peak at the end.
It only reads memory; a load or a frozen main thread does not stop it.

The default heap is the block the game takes all its ordinary allocations from. Its size is fixed at the start by
xNVSE's `DefaultHeapInitialAllocMB` (400 in FNV Wild Card). When it cannot give a block, the game's out-of-memory
handler (0x00866A90) frees cached textures and cells and tries again; on 2026-12-01 that path froze the game in a
load (`docs/feature-plan.md`, D1, "The freeze decided").

Addresses, read from the game's own statistics function (0x00AAA0E0, behind entry 0x18 of the heap's table
0x010A28FC; Crash Logger calls it for its "Default Heap" line):
    0x011F6238 + 0x110   pointer to the default heap (the game's allocator reads it at 0x00AA3E69)
    heap + 0x14          size in bytes
    heap + 0x24          committed bytes
    heap + 0x2C          used bytes (the function's "used" when it does not walk the blocks)
    heap + 0x30          first address of the heap's memory
Crash Logger asks for the walk, so its number can differ a little from heap + 0x2C. Check a first reading against
what its logs showed: size 419,430,400; about 84 MiB used at the main menu, 240 to 270 MiB in the world.

`vm` (docs/final-pass-needs-on.md, N-A item 4; decision 20 of docs/final-pass.md names it as the first measurement
before a larger heap is decided): one VirtualQueryEx walk of the game's address space below 4 GiB (the 32-bit
process; FalloutNV.exe is large-address-aware in this list), printing the free space in all, the largest free block,
the number of free blocks of 64 MiB or more, and the committed and reserved totals. It only reads.
"""
import ctypes
import ctypes.wintypes as wt
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fnv_mem import find_pid  # noqa: E402

MEMORY_MANAGER = 0x011F6238
DEFAULT_HEAP_PTR = MEMORY_MANAGER + 0x110
MIB = 1048576.0

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_size_t)]
k32.WaitForSingleObject.argtypes = [wt.HANDLE, wt.DWORD]
k32.CloseHandle.argtypes = [wt.HANDLE]


class Game:
    def __init__(self):
        pid = find_pid("FalloutNV.exe")
        if not pid:
            raise SystemExit("FalloutNV.exe is not running")
        # PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE
        self.h = k32.OpenProcess(0x0010 | 0x1000 | 0x00100000, False, pid)
        if not self.h:
            raise SystemExit("OpenProcess failed: error %d" % ctypes.get_last_error())
        self.pid = pid

    def read(self, addr, size):
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t(0)
        if not k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)) or got.value != size:
            return None
        return buf.raw

    def alive(self):
        return k32.WaitForSingleObject(self.h, 0) == 0x102   # WAIT_TIMEOUT: still running

    def heap(self):
        """(heap address, size, committed, used, base) or None while the heap does not exist yet."""
        p = self.read(DEFAULT_HEAP_PTR, 4)
        if not p:
            return None
        heap = struct.unpack("<I", p)[0]
        if not heap:
            return None
        b = self.read(heap, 0x34)
        if not b:
            return None
        size, committed, used, base = (struct.unpack_from("<I", b, o)[0] for o in (0x14, 0x24, 0x2C, 0x30))
        return heap, size, committed, used, base


class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_void_p), ("AllocationBase", ctypes.c_void_p), ("AllocationProtect", wt.DWORD),
                ("PartitionId", wt.WORD), ("RegionSize", ctypes.c_size_t), ("State", wt.DWORD),
                ("Protect", wt.DWORD), ("Type", wt.DWORD)]


k32.VirtualQueryEx.restype = ctypes.c_size_t
k32.VirtualQueryEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
MEM_COMMIT, MEM_RESERVE, MEM_FREE = 0x1000, 0x2000, 0x10000
TOP = 0x100000000


def vm_walk(pid: int) -> dict:
    """One walk of the regions below 4 GiB: free, committed and reserved totals, the largest free block."""
    h = k32.OpenProcess(0x0400 | 0x0010, False, pid)     # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
    if not h:
        raise SystemExit("OpenProcess for VirtualQueryEx failed: error %d" % ctypes.get_last_error())
    try:
        tot = {MEM_FREE: 0, MEM_COMMIT: 0, MEM_RESERVE: 0}
        big, n_big, regions, addr = (0, 0), 0, 0, 0
        mbi = MBI()
        while addr < TOP:
            if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
                break
            base = mbi.BaseAddress or 0
            size = min(mbi.RegionSize, TOP - base)
            regions += 1
            tot[mbi.State] = tot.get(mbi.State, 0) + size
            if mbi.State == MEM_FREE:
                if size > big[1]:
                    big = (base, size)
                if size >= 64 * 1048576:
                    n_big += 1
            addr = base + mbi.RegionSize
        return {"free": tot[MEM_FREE], "committed": tot[MEM_COMMIT], "reserved": tot[MEM_RESERVE],
                "largest_free_at": big[0], "largest_free": big[1], "free_blocks_64mib": n_big, "regions": regions,
                "walked_to": addr}
    finally:
        k32.CloseHandle(h)


def vm_line(v: dict) -> str:
    return ("address space below 4 GiB: free %.1f MiB in all, largest free block %.1f MiB at %08X, %d free blocks of "
            "64 MiB or more; committed %.1f MiB, reserved %.1f MiB; %d regions, walked to %09X" % (
                v["free"] / MIB, v["largest_free"] / MIB, v["largest_free_at"], v["free_blocks_64mib"],
                v["committed"] / MIB, v["reserved"] / MIB, v["regions"], v["walked_to"]))


def line(r):
    heap, size, committed, used, base = r
    return "default heap at %08X: used %.2f MiB, committed %.2f MiB, size %.2f MiB (%.1f %% used), memory %08X..%08X" % (
        heap, used / MIB, committed / MIB, size / MIB, 100.0 * used / size if size else 0.0, base, base + size)


def opt(args, flag, default, cast):
    if flag in args:
        return cast(args[args.index(flag) + 1])
    return default


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("once", "watch", "vm"):
        raise SystemExit(__doc__)
    game = Game()
    if a[0] == "vm":
        print(time.strftime("%Y-%m-%d %H:%M:%S ") + vm_line(vm_walk(game.pid)))
        return
    if a[0] == "once":
        r = game.heap()
        print(line(r) if r else "the default heap cannot be read yet")
        return
    out = Path(a[1])
    step = opt(a, "--ms", 20, int) / 1000.0
    limit = opt(a, "--seconds", 0.0, float)
    stop = opt(a, "--stop", None, Path)
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    peak = (0, 0.0, "")
    peak_committed = 0
    size = 0
    last = None
    samples = 0
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("seconds,clock,used_bytes,committed_bytes\n")
        try:
            while game.alive():
                now = time.time()
                if limit and now - t0 >= limit:
                    break
                if stop and stop.exists():
                    break
                r = game.heap()
                if r:
                    samples += 1
                    _heap, size, committed, used, _base = r
                    if (used, committed) != last:
                        clock = time.strftime("%H:%M:%S", time.localtime(now)) + ".%03d" % int(now % 1 * 1000)
                        f.write("%.3f,%s,%d,%d\n" % (now - t0, clock, used, committed))
                        last = (used, committed)
                        if used > peak[0]:
                            peak = (used, now - t0, clock)
                        peak_committed = max(peak_committed, committed)
                time.sleep(step)
        except KeyboardInterrupt:
            pass
    if not samples:
        print("no reading: the default heap could not be read")
        return
    print("%d readings in %.1f s, heap size %.2f MiB" % (samples, time.time() - t0, size / MIB))
    print("peak used %.2f MiB (%.1f %% of the heap) at %s, %.1f s after the start; peak committed %.2f MiB" % (
        peak[0] / MIB, 100.0 * peak[0] / size if size else 0.0, peak[2], peak[1], peak_committed / MIB))
    if last:
        print("last reading: used %.2f MiB, committed %.2f MiB" % (last[0] / MIB, last[1] / MIB))


if __name__ == "__main__":
    main()
