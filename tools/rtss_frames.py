"""Frame times of a running game, read from RivaTuner Statistics Server's shared memory.

    python tools/rtss_frames.py rec <out.csv> <seconds> [--exe FalloutNV.exe]
    python tools/rtss_frames.py sum <file.csv> [<file.csv> ...] [--from S] [--to S]

`rec` polls RTSS's shared memory ("RTSSSharedMemoryV2") about once a millisecond. RTSS updates the last
frame's time (dwFrameTime) every frame, but its frame counter (dwFrames, with dwTime0 and dwTime1) only
once per counting period of about a second (found 2026-11-26: a first version that waited for the
counter got one row per second). So a change of dwFrameTime is taken as a new frame (two frames in a
row with the same microsecond value count as one; at a frame cap the values still differ by a few us),
and each new period gives a row of its own. CSV columns: t (seconds since the start), kind ("f" a frame,
"p" a period), value (f: the frame's time in us; p: frames RTSS counted in the period), period_ms (p:
the period's length). `sum` prints, for frames: count, median, 95th and 99th percentile, the largest,
the count over 25 and 33.4 ms; for periods: frames per second, lowest and median; and how many frames
RTSS counted that the poll did not see. The same source is used for every run so that runs can be
compared (the stop rule of docs/wildcard-port.md); NVCombat's own `dt_raw` is a second source, not
mixed with this. Files of the first version (columns t,frame_us,skipped) are read as periods only.

Needs RTSS running and hooked into the game (its OSD or limiter active for it). Layout of the shared
memory as in RTSS's SDK header RTSSSharedMemory.h (version 2): header dwSignature 'RTSS', dwVersion,
dwAppEntrySize, dwAppArrOffset, dwAppArrSize; app entry dwProcessID, szName[260], dwFlags, dwTime0,
dwTime1, dwFrames, dwFrameTime (microseconds). Written from memory of that header; `rec` checks the
signature and prints the game's entry, and the frame times must agree with the 59.95 fps limit
(about 16,680 us) before the numbers are used.
"""
import argparse
import ctypes
import statistics
import struct
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

FILE_MAP_READ = 0x0004
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenFileMappingW.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)
k32.OpenFileMappingW.restype = wintypes.HANDLE
k32.MapViewOfFile.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t)
k32.MapViewOfFile.restype = ctypes.c_void_p
k32.UnmapViewOfFile.argtypes = (ctypes.c_void_p,)
k32.CloseHandle.argtypes = (wintypes.HANDLE,)

SIGNATURE = 0x52545353   # 'RTSS' as a C multi-character constant


def pid_of(exe: str) -> int | None:
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH", "/FI", f"IMAGENAME eq {exe}"],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        cells = [c.strip('"') for c in line.split('","')]
        if len(cells) > 1 and cells[0].lower() == exe.lower():
            return int(cells[1])
    return None


class Shm:
    def __init__(self):
        self.h = k32.OpenFileMappingW(FILE_MAP_READ, False, "RTSSSharedMemoryV2")
        if not self.h:
            sys.exit("RTSS shared memory not found (is RTSS running?)")
        self.p = k32.MapViewOfFile(self.h, FILE_MAP_READ, 0, 0, 0)
        if not self.p:
            sys.exit(f"MapViewOfFile failed ({ctypes.get_last_error()})")
        sig, ver, self.entry_size, self.arr_offset, self.arr_size = struct.unpack("<5I", self.read(0, 20))
        if sig != SIGNATURE:
            sys.exit(f"unexpected signature 0x{sig:08X}")
        self.version = ver

    def read(self, off: int, n: int) -> bytes:
        return ctypes.string_at(self.p + off, n)

    def find(self, pid: int) -> int | None:
        for i in range(self.arr_size):
            off = self.arr_offset + i * self.entry_size
            if struct.unpack("<I", self.read(off, 4))[0] == pid:
                return off
        return None

    def entry(self, off: int):
        """(name, flags, time0 ms, time1 ms, frames, frame time us)"""
        name = self.read(off + 4, 260).split(b"\0", 1)[0].decode("mbcs", "replace")
        return (name,) + struct.unpack("<5I", self.read(off + 264, 20))

    def close(self):
        k32.UnmapViewOfFile(self.p)
        k32.CloseHandle(self.h)


def cmd_rec(a):
    pid = pid_of(a.exe)
    if not pid:
        sys.exit(f"{a.exe} is not running")
    shm = Shm()
    off = shm.find(pid)
    if off is None:
        sys.exit(f"RTSS has no entry for {a.exe} (pid {pid}); is it hooked?")
    name, flags, t0, t1, frames, ft = shm.entry(off)
    print(f"RTSS shared memory version 0x{shm.version:08X}, entry {name} pid {pid}, flags 0x{flags:X}, "
          f"period {t1 - t0} ms with {frames} frames, last frame {ft} us", flush=True)
    rows = []   # (t, kind, value, period_ms)
    last_t0, last_ft = t0, ft
    start = time.perf_counter()
    end = start + a.seconds
    while True:
        now = time.perf_counter()
        if now >= end:
            break
        _, _, t0, t1, frames, ft = shm.entry(off)
        if ft != last_ft:
            rows.append((now - start, "f", ft, 0))
            last_ft = ft
        if t0 != last_t0:
            rows.append((now - start, "p", frames, t1 - t0))
            last_t0 = t0
        time.sleep(0.001)
    shm.close()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("t,kind,value,period_ms\n" + "".join(f"{t:.4f},{k},{v},{p}\n" for t, k, v, p in rows),
                   encoding="utf-8")
    print(f"{sum(k == 'f' for _, k, _, _ in rows)} frames in {a.seconds:.0f} s -> {out}", flush=True)
    summary(rows, str(out))


def summary(rows, label: str):
    ms = [v / 1000.0 for _, k, v, _ in rows if k == "f"]
    periods = [(v, p) for _, k, v, p in rows if k == "p" and p > 0]
    parts = [label + ":"]
    if ms:
        q = statistics.quantiles(ms, n=100) if len(ms) > 1 else [ms[0]] * 99
        parts.append(f"{len(ms)} frames, median {statistics.median(ms):.2f} ms, p95 {q[94]:.2f}, p99 {q[98]:.2f}, "
                     f"largest {max(ms):.2f}, over 25 ms {sum(m > 25 for m in ms)}, "
                     f"over 33.4 ms {sum(m > 33.4 for m in ms)};")
    if periods:
        fps = [1000.0 * v / p for v, p in periods]
        counted = sum(v for v, _ in periods)
        parts.append(f"{len(periods)} periods, fps lowest {min(fps):.1f}, median {statistics.median(fps):.1f}, "
                     f"frames RTSS counted {counted}")
        if ms:
            parts.append(f"(seen by the poll {len(ms)})")
    print(" ".join(parts) if len(parts) > 1 else f"{label}: no rows")


def read_rows(path: str):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    rows = []
    if lines and lines[0] == "t,frame_us,skipped":   # first version: one row per period, skipped = frames - 1
        for line in lines[1:]:
            t, _, s = line.split(",")
            rows.append((float(t), "p", int(s) + 1, 1016))   # period length not kept then; RTSS showed 1015-1016 ms
        return rows
    for line in lines[1:]:
        t, k, v, p = line.split(",")
        rows.append((float(t), k, int(v), int(p)))
    return rows


def cmd_sum(a):
    for f in a.files:
        rows = [r for r in read_rows(f)
                if (a.from_s is None or r[0] >= a.from_s) and (a.to_s is None or r[0] <= a.to_s)]
        summary(rows, f)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rec")
    r.add_argument("out")
    r.add_argument("seconds", type=float)
    r.add_argument("--exe", default="FalloutNV.exe")
    s = sub.add_parser("sum")
    s.add_argument("files", nargs="+")
    s.add_argument("--from", dest="from_s", type=float)
    s.add_argument("--to", dest="to_s", type=float)
    a = p.parse_args()
    cmd_rec(a) if a.cmd == "rec" else cmd_sum(a)


if __name__ == "__main__":
    main()
