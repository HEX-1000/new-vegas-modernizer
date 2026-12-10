r"""The final pass's comparison (docs/final-pass.md, Part A item 6): the copy's start against the original's.

    python tools/final_compare.py --copy <start folder> --original <start folder> [--out <compare.md>]
        [--s0 reference/wildcard/s0/run/rtss.csv]

A start folder is what `tools/wc_final.py --out` wrote (legs.csv, rtss_*.csv, frame_pass1/ and frame_pass2/ with
wc_run.py's rtss.csv, proc264.jsonl) and what the light lane put beside it: heap.csv (`fnv_heap.py watch`),
nvse.log, NVCombat.log (the copy), and the crash logs under crash\ (any *.log there).

Writes (default reference/wildcard/final/compare.md): per leg both results, the heap at the leg's end, the RTSS
numbers (median, p95, p99, largest, frames over 33.4 ms) of the leg's recordings, the probe's bad entries; per start
the heap's peaks used and committed, the crash logs, the error lines of nvse.log the other start lacks, and for the
copy NVCombat.log's fault and guard lines; for pass 2 of leg 1 the stop rule's four tests (docs/wildcard-port.md,
"Stop rule", decided 2026-11-27) for the copy against the original and against S0's numbers. Each number that
crosses a limit of "The pass rule" (docs/final-pass.md, Part E) is marked LIMIT. No verdict is written.
"""
import argparse
import csv
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rtss_frames import read_rows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S0 = {"median": 16.68, "p95": 16.80, "p99": 16.92, "largest": 41.08, "over33": 4}   # docs/wildcard-port.md
CONSOLE_STEPS = (55.0, 57.6)    # s of a wc_run.py pass: the two console steps before the rifle
PAIR_GAP = (65.3, 65.9)         # s between the two frames of the list's own timer pair
PLACE_MEDIAN, PLACE_P99 = 1.0, 3.0     # ms over the original's, per place of leg 2 (Claude; Part E item 3)
HEAP_LIMIT_MIB = 720.0          # 90 % of 800 (Part E item 4)
MIB = 1048576.0


def stats(path: Path) -> dict | None:
    if not path.is_file():
        return None
    rows = read_rows(str(path))
    fr = [(t, v / 1000.0) for t, k, v, _ in rows if k == "f"]
    ms = [m for _, m in fr]
    if len(ms) < 2:
        return None
    q = statistics.quantiles(ms, n=100)
    return {"frames": len(ms), "median": statistics.median(ms), "p95": q[94], "p99": q[98], "largest": max(ms),
            "over33": sum(m > 33.4 for m in ms), "long": [(round(t, 2), round(m, 2)) for t, m in fr if m > 33.4]}


def stop_tests(s: dict, ref: dict) -> list[str]:
    """The stop rule's four tests for a second pass; each event found, as text."""
    ev = []
    if s["median"] > ref["median"] + 0.1:
        ev.append(f"median {s['median']:.2f} more than 0.1 ms over {ref['median']:.2f}")
    if s["p99"] > ref["p99"] + 0.1:
        ev.append(f"p99 {s['p99']:.2f} more than 0.1 ms over {ref['p99']:.2f}")
    big = [x for x in s["long"] if x[1] >= 50.0]
    if big:
        ev.append(f"frames of 50 ms or more: {big}")
    if s["over33"] >= 5:
        ev.append(f"{s['over33']} frames over 33.4 ms (a fifth one)")
    pair = set()
    for i, (t1, _) in enumerate(s["long"]):
        for t2, _ in s["long"][i + 1:]:
            if PAIR_GAP[0] <= t2 - t1 <= PAIR_GAP[1]:
                pair |= {t1, t2}
    other = [x for x in s["long"] if not (CONSOLE_STEPS[0] <= x[0] <= CONSOLE_STEPS[1]) and x[0] not in pair]
    if other:
        ev.append(f"frames over 33.4 ms neither a console step nor the pair: {other}")
    return ev


def legs(d: Path) -> dict:
    p = d / "legs.csv"
    if not p.is_file():
        return {}
    with open(p, encoding="utf-8") as f:
        out = {}
        for r in csv.DictReader(f):
            out.setdefault(r["leg"], []).append(r)   # a leg run again after a crash has two rows
        return out


def probe_bad(d: Path) -> dict:
    out = {}
    p = d / "proc264.jsonl"
    if p.is_file():
        for ln in p.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            if r.get("bad"):
                out[r.get("label", "?")] = r["bad"]
    return out


def heap_peaks(d: Path):
    p = d / "heap.csv"
    if not p.is_file():
        return None
    used = com = 0
    with open(p, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            used, com = max(used, int(r["used_bytes"])), max(com, int(r["committed_bytes"]))
    return used / MIB, com / MIB


def log_lines(p: Path, pat: str) -> list[str]:
    if not p.is_file():
        return []
    rx = re.compile(pat, re.I)
    return [ln.rstrip() for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if rx.search(ln)]


def strip_time(ln: str) -> str:
    return re.sub(r"^\s*\[?[\d:.\s]+\]?\s*", "", ln)


def fmt(s: dict | None) -> str:
    if not s:
        return "no recording"
    return (f"median {s['median']:.2f}, p95 {s['p95']:.2f}, p99 {s['p99']:.2f}, largest {s['largest']:.2f}, "
            f"over 33.4 ms {s['over33']} ({s['frames']} frames)")


def recordings(d: Path, leg: str) -> list[Path]:
    if leg == "frame":
        return [d / "frame_pass1" / "rtss.csv", d / "frame_pass2" / "rtss.csv"]
    if leg == "travel":
        return sorted(d.glob("rtss_p[0-9][0-9]_*.csv"))
    return sorted(d.glob(f"rtss_{leg}.csv"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--copy", type=Path, required=True)
    ap.add_argument("--original", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "reference" / "wildcard" / "final" / "compare.md")
    a = ap.parse_args()
    C, O = a.copy, a.original
    L = []
    w = L.append
    w("# The final pass: the copy against the original (made by tools/final_compare.py)\n")
    w(f"Copy: `{C}`. Original: `{O}`. LIMIT marks a number over a limit of docs/final-pass.md, Part E. "
      "No verdict here.\n")
    lc, lo = legs(C), legs(O)
    w("## Per leg\n")
    w("| leg | copy | original | heap at the end, copy (used / committed MiB) | original |")
    w("|---|---|---|---|---|")
    for leg in ["start", "frame", "travel", "pipboy", "fight1", "saves", "fight2", "end"]:
        def cell(rows):
            return "; ".join(r["result"] + (f" ({r['note']})" if r["note"] else "") for r in rows) if rows else "-"

        def hp(rows):
            return "; ".join(f"{r['heap_used_mib']} / {r['heap_committed_mib']}" for r in rows) if rows else "-"
        w(f"| {leg} | {cell(lc.get(leg))} | {cell(lo.get(leg))} | {hp(lc.get(leg))} | {hp(lo.get(leg))} |")
    w("")
    w("## Frame times\n")
    for leg in ["frame", "travel", "pipboy", "fight1", "fight2"]:
        rc = recordings(C, leg)
        names = sorted({p.name if leg != "frame" else p.parent.name for p in rc + recordings(O, leg)})
        for n in names:
            pc = (C / n / "rtss.csv") if leg == "frame" else C / n
            po = (O / n / "rtss.csv") if leg == "frame" else O / n
            sc, so = stats(pc), stats(po)
            mark = ""
            if leg == "travel" and sc and so:
                if sc["median"] > so["median"] + PLACE_MEDIAN or sc["p99"] > so["p99"] + PLACE_P99:
                    mark = " LIMIT (median over 1.0 ms or p99 over 3.0 ms above the original's)"
            w(f"- {leg} {n}: copy {fmt(sc)}; original {fmt(so)}{mark}")
    for name, d in (("copy", C), ("original", O)):
        st = stats(d / "rtss_reload.csv")
        if st:
            gaps = sorted(m for _, m in st["long"])
            w(f"- the reload from the pause menu, {name}: largest frame {st['largest']:.0f} ms"
              f"{' LIMIT (5 s or more: not warm)' if st['largest'] >= 5000 else ''}; frames over 33.4 ms {gaps[-5:]}")
    w("")
    w("## Pass 2 of leg 1, the stop rule's four tests\n")
    sc, so = stats(C / "frame_pass2" / "rtss.csv"), stats(O / "frame_pass2" / "rtss.csv")
    for label, s in (("copy", sc), ("original", so)):
        if not s:
            w(f"- {label}: no pass 2")
            continue
        w(f"- {label}: {fmt(s)}; frames over 33.4 ms at {s['long']}")
        ev = stop_tests(s, S0)
        w(f"  - against S0: " + ("LIMIT " + "; ".join(ev) if ev else "no stop event"))
    if sc and so:
        ev = stop_tests(sc, so)
        w("- the copy against the original: " + ("LIMIT " + "; ".join(ev) if ev else "no stop event"))
    w("")
    w("## Per start\n")
    nv = {}
    for name, d in (("copy", C), ("original", O)):
        pk = heap_peaks(d)
        if pk:
            mark = " LIMIT (over 720 MiB)" if name == "copy" and pk[1] > HEAP_LIMIT_MIB else ""
            w(f"- {name}: heap peak used {pk[0]:.1f} MiB, committed {pk[1]:.1f} MiB{mark}")
        else:
            w(f"- {name}: no heap.csv")
        crashes = sorted((d / "crash").glob("*.log")) if (d / "crash").is_dir() else []
        w(f"- {name}: crash logs: " + (", ".join(p.name for p in crashes) if crashes else "none") +
          (" LIMIT" if crashes else ""))
        bad = probe_bad(d)
        w(f"- {name}: probe passes with entries that are not forms: " +
          ("; ".join(f"{k}: {len(v)} ({v[0]['actor']} value {v[0]['value']})" for k, v in bad.items()) if bad
           else "none") + (" LIMIT" if bad else ""))
        nv[name] = {strip_time(x) for x in log_lines(d / "nvse.log", r"error|fail|cannot|unable")}
    for name, other in (("copy", "original"), ("original", "copy")):
        only = sorted(nv[name] - nv[other])
        w(f"- error lines of the {name}'s nvse.log the {other}'s lacks: {len(only)}" +
          (" LIMIT" if only and name == "copy" else ""))
        for x in only[:40]:
            w(f"  - `{x[:200]}`")
    faults = log_lines(C / "NVCombat.log", r"fault")
    guards = log_lines(C / "NVCombat.log", r"set3d guard")
    installed = [g for g in guards if "installed" in g]
    refs = [g for g in guards if "set3d guard: ref" in g]
    other = [g for g in refs if "FF0023E5" not in g.upper()]
    w(f"- copy NVCombat.log: fault lines {len(faults)}{' LIMIT' if faults else ''}; guard 'installed' lines "
      f"{len(installed)}{'' if installed else ' LIMIT (none)'}; guard lines for a reference {len(refs)}, for one "
      f"other than FF0023E5 {len(other)}")
    for x in (faults + other)[:40]:
        w(f"  - `{x[:200]}`")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{a.out}: {len(L)} lines; LIMIT marks: {sum('LIMIT' in x for x in L)}")


if __name__ == "__main__":
    main()
