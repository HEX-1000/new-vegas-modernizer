"""Map rare NVCombat.log events (rival returns, escapes, deaths, flank starts and notices, loads) to the takes.

usage: python tools/s01_log_to_takes.py <D>   (D holds takeNN.clock.json, takeNN.mkv and logs/*/NVCombat.log)

A log time t becomes PC time through the log's clock lines (interpolated between the two nearest), and a take
position through the take's clock.json (first_bytes_unix_ms). The first frame was taken at or before that time,
so the true position is the same or a little later: on 2026-12-19 a HUD message showed 0.5 to 1.5 s after the
computed time (docs/s01-footage-map.md).
"""
import json, re, sys, subprocess
from pathlib import Path

D = Path(sys.argv[1])
CLOCK = re.compile(r"^\[ *([0-9.]+)\] clock: t ([0-9.]+) = unix ms ([0-9.]+)")
LINE = re.compile(r"^\[ *([0-9.]+)\] (.*)$")
KEEP = re.compile(
    r"rival message|rival: .*(returns|got away|is dead|candidate|death as read|summary|\d+ candidates)"
    r"|rival FAILED|rival hunt|flank notice at|strategy (none -> (flank|fall back))"
    r"|a load starts|state reset|exit message|squad notice: (?!the HUD)")


def takes():
    out = []
    for c in sorted(D.glob("take*.clock.json")):
        name = c.name.split(".")[0]
        j = json.loads(c.read_text())
        mkv = D / f"{name}.mkv"
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                    "default=nw=1:nk=1", str(mkv)], capture_output=True, text=True).stdout or 0)
        out.append((name, j["first_bytes_unix_ms"], dur))
    return out



def to_unix(t, pts):
    before = [p for p in pts if p[0] <= t]
    after = [p for p in pts if p[0] > t]
    if before and after:
        a, b = before[-1], after[0]
        return a[1] + (t - a[0]) / (b[0] - a[0]) * (b[1] - a[1])
    p = before[-1] if before else after[0]
    return p[1] + (t - p[0]) * 1000.0


def main():
    tk = takes()
    for log in sorted((D / "logs").glob("*/NVCombat.log")):
        pts, ev = [], []
        for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
            m = CLOCK.match(ln)
            if m:
                pts.append((float(m.group(2)), float(m.group(3))))
                continue
            m = LINE.match(ln)
            if m and KEEP.search(m.group(2)):
                ev.append((float(m.group(1)), m.group(2)))
        print(f"== {log.parent.name}: {len(pts)} clock lines, {len(ev)} events")
        for t, text in ev:
            u = to_unix(t, pts)
            where = "-"
            for name, fb, dur in tk:
                if fb <= u <= fb + dur * 1000:
                    s = (u - fb) / 1000
                    where = f"{name} {int(s // 60):02d}:{s % 60:05.2f}"
            print(f"{t:10.3f}  {where:18s}  {text[:200]}")


main()
