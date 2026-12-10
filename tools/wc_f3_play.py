r"""F3, step 8 (docs/feature-plan.md, F3, "Step 8, the plan", item 2): the watcher for one of the user's takes.

    (PYTHONPATH must contain D:\Projects\universal-modder, as for capture_clip.py)
    python tools/wc_f3_play.py --mo2 <instance dir> <out dir> <name> [--max-min 25] [--no-rec]

It starts the recording (capture_clip.py rec, which waits up to 10 s for the game window to be in front), then
follows NVCombat.log, whose "clock:" lines (every 10 s, version 26) name the player's cell. It writes each cell
change to <out dir>/<name>-cells.txt and the reason it stopped. It stops when

  - the player is in an exterior cell again after having been in BisonSteve01 (000D6FAF) or BisonSteve02 (000D6FA8);
  - the take has run --max-min minutes (25);
  - FalloutNV.exe is gone.

A "cell none" or "cell unreadable" line (a loading screen between two rooms) changes nothing. A "state reset" line
(a reload after a death) is written down and does not stop the take. Only lines written after the start count.
The recording is ended through a stop file, so the video is finished properly, not cut.
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fnv_drive as fd  # noqa: E402

BISON = {"000D6FAF": "BisonSteve01", "000D6FA8": "BisonSteve02"}
CLOCK = re.compile(r"clock: t (?P<t>[-\d.]+) = unix ms (?P<ms>[\d.]+) = PC (?P<pc>\S+ \S+) local .*the player's cell "
                   r"(?P<cell>[0-9A-F]{8}) (?P<kind>interior|exterior)")
NONE = re.compile(r"the player's cell (none|unreadable)")


def game_running() -> bool:
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return '"falloutnv.exe"' in out


class Notes:
    def __init__(self, path: Path):
        self.path = path

    def __call__(self, text: str):
        line = f"{time.strftime('%H:%M:%S')} {text}"
        print(line, flush=True)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def new_lines(path: Path, state: dict):
    """Lines appended to the log since the last call (the log restarts at a game start: then from 0)."""
    try:
        size = path.stat().st_size
    except OSError:
        return []
    if size < state["pos"]:
        state["pos"] = 0
    if size == state["pos"]:
        return []
    with open(path, "rb") as fh:
        fh.seek(state["pos"])
        data = fh.read()
    cut = data.rfind(b"\n")
    if cut < 0:
        return []
    state["pos"] += cut + 1
    return data[:cut].decode("utf-8", errors="replace").splitlines()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mo2", required=True)
    p.add_argument("out_dir")
    p.add_argument("name")
    p.add_argument("--max-min", type=float, default=25.0)
    p.add_argument("--no-rec", action="store_true", help="follow the log only, no recording")
    a = p.parse_args()
    fd.use_instance(Path(a.mo2))
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    note = Notes(out / f"{a.name}-cells.txt")
    log = fd.PLUGIN_LOG
    state = {"pos": log.stat().st_size if log.exists() else 0}
    stop_file = out / f"{a.name}.stop"
    stop_file.unlink(missing_ok=True)
    base = str(out / a.name)
    rec = None
    if not a.no_rec:
        rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base,
                                str(a.max_min * 60 + 120), "--exe", "FalloutNV.exe", "--wait", "10",
                                "--stop-file", str(stop_file)],
                               stdout=subprocess.PIPE, text=True, encoding="utf-8")
        assert rec.stdout is not None
        for line in rec.stdout:
            note("rec: " + line.rstrip())
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
    t0 = time.time()
    note(f"watching {log} from byte {state['pos']}; limit {a.max_min:g} min")
    cell, been_in, why = None, False, None
    seen_game = game_running()
    while why is None:
        time.sleep(1.0)
        for line in new_lines(log, state):
            if "state reset" in line:
                note("state reset in NVCombat.log (a reload; the take goes on)")
            m = CLOCK.search(line)
            if not m:
                continue
            now = m["cell"] + " " + m["kind"]
            if now != cell:
                label = BISON.get(m["cell"], "")
                note(f"cell {now} {label} (log clock {m['pc']}, unix ms {m['ms']})")
                cell = now
            if m["cell"] in BISON:
                been_in = True
            elif been_in and m["kind"] == "exterior":
                why = f"the player is outside again ({now}) after BisonSteve01/02"
        if why is None:
            if time.time() - t0 > a.max_min * 60:
                why = f"{a.max_min:g} minutes passed"
            elif seen_game and not game_running():
                why = "FalloutNV.exe is gone"
            elif not seen_game:
                seen_game = game_running()
    note("stop: " + why)
    if rec is not None and rec.stdout is not None:
        stop_file.write_text("stop\n")
        for line in rec.stdout:
            note("rec: " + line.rstrip())
        rec.wait()
        stop_file.unlink(missing_ok=True)
    note(f"done after {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
