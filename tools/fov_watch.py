r"""The world camera's FOV of the running game, read from outside the game (docs/modern-into-needs-on.md, start B
item 4). NVCombat's frame log has `fov_out`, but its switch (`[Debug] bLog` in NVCombat.ini) is not to be touched
in the trial; the value it logs is the one the engine's world FOV call passes on to the scene graph, so it is read
there instead.

    python tools/fov_watch.py rec <out.csv> <seconds> [--hz 100]
    python tools/fov_watch.py sum <file.csv>

rec: every 1/hz s a row: t (s), graph_fov (BSSceneGraph of the world, +0xBC: what the camera draws with), world_fov
(the player's +0x670: the engine's own wish), third (+0x64A) and scope (+0x64F) bytes. At the end the summary.
sum: per run of rows with third = 1, the least graph_fov and how long it stayed within 0.1 of it; the same for
third = 0. Addresses from plugin/src/engine.h (kWorldGraphPtr, kGraphFov, kPlayerPtr, kPcWorldFov, kPcThird,
kPcScope). It only reads.
"""
import argparse
import csv
import struct
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PLAYER_PTR = 0x011DEA3C
WORLD_GRAPH_PTR = 0x011DEB7C
GRAPH_FOV = 0xBC
PC_WORLD_FOV = 0x670
PC_THIRD = 0x64A
PC_SCOPE = 0x64F
FIELDS = ["t", "graph_fov", "world_fov", "third", "scope"]


def f32(b) -> float | None:
    return struct.unpack("<f", b)[0] if b else None


def row(game, t: float) -> dict:
    pc = game.u32(PLAYER_PTR)
    graph = game.u32(WORLD_GRAPH_PTR)
    third = game.read(pc + PC_THIRD, 1) if pc else None
    scope = game.read(pc + PC_SCOPE, 1) if pc else None
    return {"t": round(t, 3), "graph_fov": f32(game.read(graph + GRAPH_FOV, 4)) if graph else None,
            "world_fov": f32(game.read(pc + PC_WORLD_FOV, 4)) if pc else None,
            "third": third[0] if third else None, "scope": scope[0] if scope else None}


def summary(rows: list[dict]) -> list[str]:
    """Per view (third 1 or 0): the least graph_fov, the most, and the seconds within 0.1 of the least."""
    out = []
    for view in (1, 0):
        vals = [(float(r["t"]), float(r["graph_fov"])) for r in rows
                if str(r["third"]) == str(view) and r["graph_fov"] not in (None, "")]
        if not vals:
            out.append(f"third={view}: no rows")
            continue
        lo = min(v for _, v in vals)
        hi = max(v for _, v in vals)
        dt = sorted(t for t, _ in vals)
        step = (dt[-1] - dt[0]) / max(1, len(dt) - 1)
        near = sum(1 for _, v in vals if v - lo <= 0.1) * step
        out.append(f"third={view}: {len(vals)} rows, graph_fov least {lo:.2f}, most {hi:.2f}, "
                   f"{near:.2f} s within 0.1 of the least")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("rec")
    p.add_argument("out", type=Path)
    p.add_argument("seconds", type=float)
    p.add_argument("--hz", type=float, default=100.0)
    p = sub.add_parser("sum")
    p.add_argument("file", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "sum":
        with open(a.file, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    else:
        from fnv_proc264 import Game
        game = Game()
        rows = []
        t0 = time.perf_counter()
        while (t := time.perf_counter() - t0) < a.seconds:
            rows.append(row(game, t))
            time.sleep(1.0 / a.hz)
        with open(a.out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        print(f"{len(rows)} rows into {a.out}")
    for ln in summary(rows):
        print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main())
