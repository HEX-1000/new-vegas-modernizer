r"""The episode's cued blocks (docs/video-take-order.md): INI changes made from Claude's side while the player stays
in the game, with beeps as cues.

    python tools/s01_cue.py --mo2 <instance dir> --game <game dir> --out <folder> cam [--from <part>]
    python tools/s01_cue.py --mo2 <instance dir> --game <game dir> --out <folder> block-a [--from <part>]

cam is the camera take of the controlled sitting (docs/video-plan.md, Decided 5), two parts. cam1: nobody touches
the pad; after the go cue and a 3 s lead the game's own camera values come back for 5 s (Camera.bEnable=0 with
Debug.iProbeWrite=9 in one write), then the mod's (bEnable=1, iProbeWrite=0) for 3 s, then fRestSide 0, 110, 55
and fRestFOV 65, 90, 81, 3 s apart, then the end cue. cam2: tools/fov_watch.py for 40 s while the player aims.
block-a is the older block of eight parts (G01 to G07), kept for the record; the take order no longer runs it.

Why cam1 needs no load (plugin/src/main.cpp as read 2026-12-19): with [Camera] bEnable=0 and [Debug] bProbeFov=0
UpdateState's FOV layer is off, so the world FOV call passes the engine's own value from the next frame on;
WriteRest stops writing the side, height and distance settings; and a change of iProbeWrite to 9 while the game
runs makes ProbeWrite write the values captured before any write back, once (CheckSettings, ProbeWrite). With
bEnable=1 again WriteRest writes the mod's values in the next camera frame. iProbeWrite going back to 0 asks for
nothing, so the next cam1 asks for its write again.

The signal is the player's own load: every load of the block's save writes "state reset (game loaded)" into
NVCombat.log (twice, about 0.5 s apart). At each load the script sets the next part's keys in NVCombat.ini through
tools/nvc_ini.py, waits for the plugin's new "settings: camera" line (the plugin reads the file again within half
a second), then gives the go cue: three short high beeps. A live part then makes its timed changes, each one
waiting for the plugin's line, and ends with two long high beeps. A fov part runs tools/fov_watch.py. The load
after the last part ends the block: the script writes the release values, creates <out>/STOP (the recorder's stop
file) and gives one long low beep.

Every event goes to <out>/cues.txt with the PC's local time to the millisecond. An error (no "settings:" line
within 5 s, no NVCombat.log) gives a long very low beep, is written there, and exits 1; the release values are
written back on every exit. The blocks, their parts and keys are in BLOCKS below; --from starts at a later part.
"""
import argparse
import datetime as dt
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nvc_ini import ini_path, set_values  # noqa: E402

LOAD_LINE = "state reset (game loaded)"
SETTINGS_LINE = "] settings: camera "
# the release values of the keys the blocks change (the INI of 0.38.0 as it stands in needs-on)
RELEASE = {("Camera", "bEnable"): "1", ("Debug", "iProbeWrite"): "0", ("Camera", "fRestSide"): "55",
           ("Camera", "fRestFOV"): "81", ("Weight", "bEnable"): "1", ("Turn", "bEnable"): "1"}


def _one(sec: str, key: str, value: str) -> dict:
    return {(sec, key): value}


# the six changes of G03 after the game's own camera, each held 3 s
TUNE = [(_one("Camera", "fRestSide", v), 3.0) for v in ("0", "110", "55")] + \
       [(_one("Camera", "fRestFOV", v), 3.0) for v in ("65", "90", "81")]
GAME_OWN = {("Camera", "bEnable"): "0", ("Debug", "iProbeWrite"): "9"}
MOD_OWN = {("Camera", "bEnable"): "1", ("Debug", "iProbeWrite"): "0"}


@dataclass
class Block:
    name: str
    parts: list          # (part, keys set at the load that starts it, "act" | "live" | "fov")
    live: list           # (keys written in one write, seconds held after the plugin read them)
    fov_seconds: int

    def fov_part(self) -> str:
        return next(name for name, _, kind in self.parts if kind == "fov")


BLOCKS = {
    "cam": Block("cam", [("cam1", {}, "live"), ("cam2", {}, "fov")],
                 [(GAME_OWN, 5.0), (MOD_OWN, 3.0)] + TUNE, 40),
    "block-a": Block("block A", [
        ("g01", GAME_OWN, "act"),
        ("g02", MOD_OWN, "act"),
        ("g03", {}, "live"),
        ("g04", {}, "fov"),
        ("g06-off", _one("Weight", "bEnable", "0"), "act"),
        ("g06-on", _one("Weight", "bEnable", "1"), "act"),
        ("g07-off", _one("Turn", "bEnable", "0"), "act"),
        ("g07-on", _one("Turn", "bEnable", "1"), "act"),
    ], TUNE, 150),
}
LIVE_LEAD = 3.0                      # seconds between the go cue and the first change
LOAD_QUIET = 2.0                     # a load is over when no new load line came for this long
SETTINGS_WAIT = 5.0


def now_text() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def keys_text(keys: dict) -> str:
    return ", ".join(f"{s}.{k}={v}" for (s, k), v in keys.items())


class Cue:
    def __init__(self, block: Block, ini: Path, log: Path, out: Path, beep=None, sleep=time.sleep, fov_cmd=None,
                 scale=1.0):
        self.block = block
        self.ini, self.log, self.out = ini, log, out
        self.beep = beep or _winbeep
        self.sleep = sleep
        self.fov_cmd = fov_cmd
        self.scale = scale
        self.pos = log.stat().st_size if log.exists() else 0
        self.fov = None

    def note(self, text: str):
        line = f"{now_text()} {text}"
        print(line, flush=True)
        with open(self.out / "cues.txt", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def new_lines(self) -> list[str]:
        if not self.log.exists():
            return []
        size = self.log.stat().st_size
        if size < self.pos:          # the game started again and the log is new
            self.pos = 0
        if size == self.pos:
            return []
        with open(self.log, "rb") as f:
            f.seek(self.pos)
            data = f.read(size - self.pos)
        cut = data.rfind(b"\n") + 1  # only whole lines; the rest is read next time
        self.pos += cut
        return data[:cut].decode("utf-8", "replace").splitlines()

    def wait_load(self):
        """Blocks until a load is seen and then quiet for LOAD_QUIET s."""
        seen = None
        while True:
            if any(LOAD_LINE in ln for ln in self.new_lines()):
                seen = time.monotonic()
            elif seen is not None and time.monotonic() - seen >= LOAD_QUIET * self.scale:
                return
            self.sleep(0.1 * self.scale)

    def set_keys(self, keys: dict, why: str):
        if not keys:
            return
        self.new_lines()             # what came before the write does not count as the answer
        set_values(dict(keys), self.ini)
        self.note(f"set {why}: {keys_text(keys)}")
        end = time.monotonic() + SETTINGS_WAIT * self.scale
        while time.monotonic() < end:
            if any(SETTINGS_LINE in ln for ln in self.new_lines()):
                self.note(f"read by the plugin ({why})")
                return
            self.sleep(0.05 * self.scale)
        raise RuntimeError(f"no 'settings: camera' line within {SETTINGS_WAIT} s after the write ({why})")

    def go(self, part: str):
        self.note(f"go {part}")
        for _ in range(3):
            self.beep(1500, 120)
            self.sleep(0.08 * self.scale)

    def live(self, part: str):
        self.sleep(LIVE_LEAD * self.scale)
        for keys, hold in self.block.live:
            self.set_keys(keys, f"{part} change {keys_text(keys)}")
            self.sleep(hold * self.scale)
        self.note(f"{part} changes done")
        for _ in range(2):
            self.beep(1500, 400)
            self.sleep(0.15 * self.scale)

    def start_fov(self):
        if self.fov_cmd is None:
            return
        part = self.block.fov_part()
        self.fov = subprocess.Popen(self.fov_cmd, stdout=open(self.out / f"{part}-fov.txt", "w"),
                                    stderr=subprocess.STDOUT)
        self.note(f"fov_watch started for {self.block.fov_seconds} s: {self.out / f'{part}-fov.csv'}")

    def run(self, start: int = 0):
        names = [p[0] for p in self.block.parts]
        self.note(f"{self.block.name} from {names[start]}; waiting for the first load")
        for name, keys, kind in self.block.parts[start:]:
            self.wait_load()
            self.note(f"load seen; part {name}")
            self.set_keys(keys, name)
            self.go(name)
            if kind == "live":
                self.live(name)
            elif kind == "fov":
                self.start_fov()
        self.wait_load()
        self.note("load seen after the last part; the block ends")
        self.release()
        (self.out / "STOP").write_text(f"{self.block.name}\n", encoding="utf-8")
        self.note("STOP written")
        self.beep(500, 1000)
        if self.fov is not None:
            self.fov.wait()
            self.note(f"fov_watch ended with {self.fov.returncode}")

    def release(self):
        set_values(dict(RELEASE), self.ini)
        self.note("release values written: " + keys_text(RELEASE))


def _winbeep(hz: int, ms: int):
    import winsound
    winsound.Beep(hz, ms)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--mod", default="[NoDelete] MU NVCombat")
    p.add_argument("--game", type=Path, required=True, help="the game folder (NVCombat.log at its top)")
    p.add_argument("--out", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd, block in BLOCKS.items():
        b = sub.add_parser(cmd)
        b.add_argument("--from", dest="start", default=block.parts[0][0], choices=[x[0] for x in block.parts])
    a = p.parse_args(argv)
    block = BLOCKS[a.cmd]
    ini = ini_path(a.mo2, a.mod)
    log = a.game / "NVCombat.log"
    if not ini.exists() or not log.exists():
        print(f"missing: {ini if not ini.exists() else log}", file=sys.stderr)
        return 2
    a.out.mkdir(parents=True, exist_ok=True)
    fov_cmd = [sys.executable, str(HERE / "fov_watch.py"), "rec", str(a.out / f"{block.fov_part()}-fov.csv"),
               str(block.fov_seconds)]
    cue = Cue(block, ini, log, a.out, fov_cmd=fov_cmd)
    try:
        cue.run([x[0] for x in block.parts].index(a.start))
        return 0
    except BaseException as e:   # an error or Ctrl+C: the release values go back either way
        cue.note(f"ERROR: {e!r}")
        cue.release()
        _winbeep(300, 1500)
        return 1


if __name__ == "__main__":
    sys.exit(main())
