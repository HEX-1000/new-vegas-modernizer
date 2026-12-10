r"""Stub test of tools/wc_f3.py's `load_save` (the console closed after a console load) and `back` (the marker
removed after a return read as back). No game, no window: a made-up clock, a made-up game and made-up log files.

    python tools/test_wc_f3_load.py [--keep]

PYTHONPATH is set here (this folder and D:\Projects\universal-modder, which fnv_drive imports).

The clock is wc_f3's `time` replaced: `sleep` moves it on at once and lets the made-up game write what is due by
then. The game writes "a load starts" into NVCombat.log 2 s after `load <save>` (or never, when the load does not
start), grows ConsoleOut.txt every second until a set time after the start, writes a "rival load:" line at a set
time (or never: [Rival] bLog 0), and writes "state reset" 3 s after a console key press that comes after the
loading screen (a press before `lost_until` s after the start is lost, as in the game). `tgm` answers "God Mode
enabled.".

What is checked (docs/feature-plan.md, F7, "The load crash, the tools", items 1 and 2):
  - with a "rival load:" line the first press comes COUT_QUIET s after the later of the line and ConsoleOut.txt's
    last growth, as before 2026-12-07;
  - without one the first press comes 40 to 50 s after "a load starts", and the function returns when "state
    reset" is written after it; with the first press lost, the second comes CLOSE_WAIT s later;
  - a load that does not start stops (SystemExit) after LOAD_TRIES lines, with nothing else typed;
  - `back` types `rLab.Disable` and `rLab.MarkForDelete` after a return read as back and not after "NOT back".
"""
import argparse
import json
import shutil
import sys
import tempfile
import time as real_time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"D:\Projects\universal-modder"]

fake_rec = types.ModuleType("wc_p3_v16")
fake_rec.Rec = object
sys.modules.setdefault("wc_p3_v16", fake_rec)

import fnv_drive as fd  # noqa: E402
import wc_f3  # noqa: E402


class Sim:
    """The made-up clock and game. Times are s on the made-up clock."""

    def __init__(self, d: Path, starts=True, rival_at=None, cout_until=20.0, lost_until=20.0):
        self.plog, self.cout = d / "NVCombat.log", d / "ConsoleOut.txt"
        self.plog.write_text("[    0.000] NVCombat 37\n[    1.000] a load starts\n[    9.000] state reset\n",
                             encoding="utf-8")
        self.cout.write_text("old line\n", encoding="utf-8")
        self.t = 1000.0
        self.starts, self.rival_at, self.cout_until, self.lost_until = starts, rival_at, cout_until, lost_until
        self.t_start = None      # when "a load starts" is written
        self.events = []         # (time, text) for NVCombat.log
        self.typed: list[str] = []
        self.presses: list[float] = []   # press times, s after "a load starts"
        self.reset_at = None
        self.last_grow = None

    # -- the clock (wc_f3's `time`)
    def perf_counter(self) -> float:
        return self.t

    def sleep(self, s: float):
        end = self.t + max(0.0, s)
        while self.t < end:
            self.t = min(end, self.t + 0.25)
            self.due()

    @staticmethod
    def strftime(fmt: str) -> str:
        return real_time.strftime(fmt)

    def due(self):
        for ev in [e for e in self.events if e[0] <= self.t]:
            self.events.remove(ev)
            with open(self.plog, "a", encoding="utf-8") as fh:
                fh.write(f"[{ev[0]:9.3f}] {ev[1]}\n")
            if ev[1] == "state reset":
                self.reset_at = ev[0] - self.t_start
        if self.t_start is not None and self.t - self.t_start <= self.cout_until:
            if self.last_grow is None or self.t - self.last_grow >= 1.0:
                with open(self.cout, "a", encoding="utf-8") as fh:
                    fh.write("a script line\n")
                self.last_grow = self.t

    # -- the game (wc_f3.Game)
    def console(self, cmds):
        for c in cmds:
            self.typed.append(c)
            if c.startswith("load ") and self.starts and self.t_start is None:
                self.t_start = self.t + 2.0
                self.events.append((self.t_start, "a load starts"))
                if self.rival_at is not None:
                    self.events.append((self.t_start + self.rival_at, "rival load: 0 rivals"))

    def key(self, vk, pause=0.12):
        assert vk == "0xA3", vk
        self.typed.append("<console key>")
        if self.t_start is None:
            return
        since = self.t - self.t_start
        self.presses.append(since)
        if since >= self.lost_until and self.reset_at is None and not any(e[1] == "state reset" for e in self.events):
            self.events.append((self.t + 3.0, "state reset"))

    def console_lines(self, cmds, g, wait_s=0.8):
        out = []
        for c in cmds:
            self.typed.append(c)
            out.append(f"[00:00:00] {c}")
            if c == "tgm":
                out.append("[00:00:00] God Mode enabled.")
        return out


def check(cond: bool, text: str, fails: list[str]):
    print(("PASS " if cond else "FAIL ") + text, flush=True)
    if not cond:
        fails.append(text)


def run_load(d: Path, label: str, **kw) -> tuple[Sim, object]:
    sub = d / label
    sub.mkdir()
    sim = Sim(sub, **kw)
    fd.PLUGIN_LOG, fd.GAME_DIR = sim.plog, sub
    wc_f3.time = sim
    wc_f3.wc_s3.console_lines = sim.console_lines
    fd.shot = lambda path, exe=None, scale=1.0: Path(path).write_bytes(b"")
    try:
        res = wc_f3.load_save(sub, "load", sim, "L2219")
    except SystemExit as e:
        res = e
    print(f"[{label}] presses at {[round(p, 1) for p in sim.presses]} s after 'a load starts'; reset at "
          f"{sim.reset_at}; result {res!r}", flush=True)
    return sim, res


def run_back(d: Path, label: str, dist: float) -> Sim:
    sub = d / label
    sub.mkdir()
    sim = Sim(sub)
    fd.PLUGIN_LOG, fd.GAME_DIR = sim.plog, sub
    wc_f3.time = sim
    wc_f3.wc_s3.console_lines = sim.console_lines
    fd.shot = lambda path, exe=None, scale=1.0: Path(path).write_bytes(b"")
    (sub / "visit.json").write_text(json.dumps({"player": {"heading": 180.0}}), encoding="utf-8")
    wc_f3.Game = lambda: sim
    wc_f3.move_player = lambda out, name, g, cmd, label: sim.typed.append(cmd)
    wc_f3.moved = lambda out, name, g, ref, spot=None: {"dist": dist, "wasteland": 1.0}
    wc_f3.cmd_back(argparse.Namespace(out=sub))
    print(f"[{label}] typed {sim.typed}", flush=True)
    return sim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder")
    a = ap.parse_args()
    d = Path(tempfile.mkdtemp(prefix="wc_f3_load_stub_"))
    fails: list[str] = []
    q = wc_f3.COUT_QUIET

    # 1. with the line: the line at 18 s, ConsoleOut.txt grows to 22 s -> the first press 8 s after 22 s
    sim, res = run_load(d, "rival", rival_at=18.0, cout_until=22.0)
    want = 22.0 + q
    check(len(sim.presses) == 1 and abs(sim.presses[0] - want) <= 1.5,
          f"with 'rival load:': one press at about {want:.0f} s ({sim.presses})", fails)
    check(res is True and sim.reset_at is not None, "with 'rival load:': returns after the reset, god mode read", fails)
    txt = (d / "rival" / "load-console.txt").read_text(encoding="utf-8")
    check("after the signal, 'rival load:'" in txt and "after 1 console key press(es)" in txt,
          "with 'rival load:': the note names the line as the signal", fails)

    # 1b. the line comes late (60 s) while ConsoleOut.txt stopped at 20 s: the 40 s signal is taken first
    sim, res = run_load(d, "rival_late", rival_at=60.0, cout_until=20.0)
    check(len(sim.presses) == 1 and 40.0 <= sim.presses[0] <= 50.0,
          f"'rival load:' after 40 s: the first press at 40 to 50 s ({sim.presses})", fails)

    # 2. without the line: ConsoleOut.txt grows to 20 s -> the first press at 40 to 50 s, the return after the reset
    sim, res = run_load(d, "norival", rival_at=None, cout_until=20.0)
    check(len(sim.presses) == 1 and 40.0 <= sim.presses[0] <= 50.0,
          f"without 'rival load:': one press 40 to 50 s after 'a load starts' ({sim.presses})", fails)
    check(res is True and sim.reset_at is not None and sim.reset_at > sim.presses[0],
          f"without 'rival load:': the reset after the press ({sim.reset_at}), returns", fails)
    txt = (d / "norival" / "load-console.txt").read_text(encoding="utf-8")
    check("no 'rival load:' line 40 s after 'a load starts'" in txt and "after 1 console key press(es)" in txt,
          "without 'rival load:': the note names the 40 s signal", fails)

    # 2b. without the line, the first press lost (the loading screen up to 60 s): the second CLOSE_WAIT s later
    sim, res = run_load(d, "norival_lost", rival_at=None, cout_until=20.0, lost_until=60.0)
    check(len(sim.presses) == 2 and 40.0 <= sim.presses[0] <= 50.0
          and abs(sim.presses[1] - sim.presses[0] - wc_f3.CLOSE_WAIT) <= 1.5 and res is True,
          f"first press lost: the second {wc_f3.CLOSE_WAIT:.0f} s later, then the reset ({sim.presses})", fails)

    # 3. the load does not start: SystemExit after LOAD_TRIES lines, nothing else typed
    sim, res = run_load(d, "nostart", starts=False)
    check(isinstance(res, SystemExit) and sim.typed == ["load L2219"] * wc_f3.LOAD_TRIES,
          f"no start: stops after {wc_f3.LOAD_TRIES} lines ({sim.typed})", fails)

    # 4. back: the marker removed only after a return read as back
    sim = run_back(d, "back_ok", 35.0)
    check("rLab.Disable" in sim.typed and "rLab.MarkForDelete" in sim.typed
          and sim.typed.index("rLab.Disable") > sim.typed.index("player.moveto rLab"),
          "back: Disable and MarkForDelete typed after the return", fails)
    sim = run_back(d, "back_not", 900.0)
    check(not any(c.startswith("rLab.") for c in sim.typed), "NOT back: nothing typed to rLab", fails)
    txt = (d / "back_not" / "back-console.txt").read_text(encoding="utf-8")
    check("rLab kept" in txt, "NOT back: the note says the marker is kept", fails)

    print(f"\n{len(fails)} failed; folder {d}", flush=True)
    if not a.keep and not fails:
        shutil.rmtree(d, ignore_errors=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
