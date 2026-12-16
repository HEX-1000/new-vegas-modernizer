"""Stub test of tools/fov_watch.py: row() against a fake memory, summary() on made rows. No game.

    python tools/test_fov_watch.py
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fov_watch as fw  # noqa: E402


class FakeGame:
    def __init__(self, mem: dict):
        self.mem = mem

    def read(self, addr, size):
        return self.mem.get((addr, size))

    def u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if b else None


def main() -> int:
    fails = []

    def check(cond, text):
        print(("PASS " if cond else "FAIL ") + text)
        if not cond:
            fails.append(text)

    pc, graph = 0x20000000, 0x30000000
    mem = {(fw.PLAYER_PTR, 4): struct.pack("<I", pc), (fw.WORLD_GRAPH_PTR, 4): struct.pack("<I", graph),
           (graph + fw.GRAPH_FOV, 4): struct.pack("<f", 50.2), (pc + fw.PC_WORLD_FOV, 4): struct.pack("<f", 65.0),
           (pc + fw.PC_THIRD, 1): b"\x01", (pc + fw.PC_SCOPE, 1): b"\x00"}
    r = fw.row(FakeGame(mem), 1.23456)
    check(r["t"] == 1.235 and abs(r["graph_fov"] - 50.2) < 1e-4 and r["world_fov"] == 65.0 and r["third"] == 1
          and r["scope"] == 0, f"row reads the five fields {r}")
    check(fw.row(FakeGame({}), 0.0)["graph_fov"] is None, "no player or graph: None, no error")

    rows = [{"t": i * 0.01, "graph_fov": v, "third": 1} for i, v in enumerate([90, 70, 50.2, 50.2, 50.25, 80])]
    rows += [{"t": 0.06 + i * 0.01, "graph_fov": 90, "third": 0} for i in range(3)]
    s = fw.summary(rows)
    check(s[0].startswith("third=1: 6 rows, graph_fov least 50.20, most 90.00, 0.03 s"), f"third view {s[0]}")
    check(s[1].startswith("third=0: 3 rows, graph_fov least 90.00"), f"first view {s[1]}")
    check(fw.summary([])[0] == "third=1: no rows", "no rows")
    print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
