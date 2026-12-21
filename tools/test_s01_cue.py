"""Stub test of tools/s01_cue.py: a fake plugin answers each INI write with a "settings: camera" line, a fake
player loads the save after each cue. For both blocks it checks the keys in force at each go cue, the live part's
writes in order with their hold times, the release values at the end, STOP, and the error path (a plugin that never
answers). The cam block also runs a stand-in for fov_watch.py.

    python tools/test_s01_cue.py
"""
import hashlib
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s01_cue  # noqa: E402

SCALE = 0.05
INI_TEXT = ("[Camera]\r\nbEnable = 1\r\nfRestFOV = 81\r\nfRestSide = 55\r\n\r\n[Weight]\r\nbEnable = 1\r\n\r\n"
            "[Debug]\r\nbLog = 0\r\nbProbeFov = 0\r\niProbeWrite = 0\r\n\r\n[Turn]\r\nbEnable = 1\r\n")
FAKE_FOV = [sys.executable, "-c", "import time; time.sleep(0.1)"]


def values(path: Path) -> dict:
    out, sec = {}, ""
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("["):
            sec = s[1:s.index("]")]
        elif "=" in s:
            k, v = s.split("=", 1)
            out[(sec, k.strip())] = v.strip()
    return out


class World:
    def __init__(self, root: Path, answer=True):
        self.ini = root / "NVCombat.ini"
        self.log = root / "NVCombat.log"
        self.out = root / "out"
        self.out.mkdir()
        self.ini.write_bytes(INI_TEXT.encode())
        self.log.write_text("[    0.001] settings: camera 1 (start)\n", encoding="utf-8")
        self.answer = answer
        self.t0 = time.monotonic()
        self.lock = threading.Lock()
        self.reads = []          # INI values each time the fake plugin read the file
        self.at_go = []          # INI values at each go cue
        self.sleeps = []         # every sleep the cue asked for, in seconds
        self.go_event = threading.Event()
        self.done_event = threading.Event()
        self.short = 0
        self.ends = 0            # the two long high beeps at the end of a live part
        self.stop = False

    def append(self, text: str):
        with self.lock, open(self.log, "a", encoding="utf-8") as f:
            f.write(f"[{time.monotonic() - self.t0:9.3f}] {text}\n")

    def plugin(self):
        last = hashlib.sha256(self.ini.read_bytes()).digest()
        while not self.stop:
            h = hashlib.sha256(self.ini.read_bytes()).digest()
            if h != last:
                last = h
                self.reads.append(values(self.ini))
                if self.answer:
                    time.sleep(0.01)
                    self.append("settings: camera 1 (read again)")
            time.sleep(0.003)

    def beep(self, hz, ms):
        if hz == 1500 and ms == 120:
            self.short += 1
            if self.short % 3 == 0:
                self.at_go.append(values(self.ini))
                self.go_event.set()
        elif hz == 1500 and ms == 400:
            self.ends += 1
            if self.ends % 2 == 0:
                self.done_event.set()

    def sleep(self, s):
        self.sleeps.append(s)
        time.sleep(s)

    def load(self):
        self.append("state reset (game loaded)")
        time.sleep(0.5 * SCALE)
        self.append("state reset (game loaded)")

    def player(self, kinds):
        time.sleep(0.05)
        for kind in kinds:
            self.go_event.clear()
            self.done_event.clear()
            self.load()
            if not self.go_event.wait(10):
                return
            if kind == "live" and not self.done_event.wait(10):
                return
            time.sleep(0.05)
        self.load()


def run_block(root: Path, block, answer=True, start=0, fov_cmd=None):
    w = World(root, answer)
    cue = s01_cue.Cue(block, w.ini, w.log, w.out, beep=w.beep, sleep=w.sleep, fov_cmd=fov_cmd, scale=SCALE)
    kinds = [p[2] for p in block.parts[start:]]
    threads = [threading.Thread(target=w.plugin, daemon=True), threading.Thread(target=w.player, args=(kinds,),
                                                                                  daemon=True)]
    for t in threads:
        t.start()
    err = None
    try:
        cue.run(start)
    except RuntimeError as e:
        err = e
        cue.release()
    w.stop = True
    return w, err


def in_order(states: list, seen: list) -> bool:
    """True when every state of `states` is met in `seen` (a list of dicts), in that order."""
    i = 0
    for s in seen:
        if i < len(states) and all(s.get(k) == v for k, v in states[i].items()):
            i += 1
    return i == len(states)


def check_block(check, root: Path, block, fov_cmd=None):
    w, err = run_block(root, block, fov_cmd=fov_cmd)
    tag = block.name
    check(err is None, f"{tag}: the block runs to its end")
    check(len(w.at_go) == len(block.parts), f"{tag}: one go cue per part ({len(w.at_go)})")
    cur = dict(s01_cue.RELEASE)
    for (name, keys, kind), seen in zip(block.parts, w.at_go):
        cur.update(keys)
        sub = {k: seen.get(k) for k in cur}
        check(sub == cur, f"{tag} {name}: the keys in force at the go cue {sub}")
        if kind == "live":
            for keys_live, _ in block.live:
                cur.update(keys_live)
    states, state = [], dict(s01_cue.RELEASE)
    for keys, _ in block.live:
        state = {**state, **keys}
        states.append(dict(state))
    check(in_order(states, w.reads), f"{tag}: the live writes read by the plugin in order, each with every key")
    holds = [s for s in w.sleeps if s > 1.0 * SCALE]
    want = [s01_cue.LIVE_LEAD * SCALE] + [h * SCALE for _, h in block.live]
    check(holds[:len(want)] == want, f"{tag}: the lead and the hold times {[round(h / SCALE, 2) for h in holds]}")
    end = values(w.ini)
    check(all(end[k] == v for k, v in s01_cue.RELEASE.items()), f"{tag}: the release values at the end")
    check(end[("Debug", "bLog")] == "0" and end[("Debug", "bProbeFov")] == "0",
          f"{tag}: keys the block does not name are untouched")
    check((w.out / "STOP").exists(), f"{tag}: STOP written at the end")
    cues = (w.out / "cues.txt").read_text(encoding="utf-8")
    live_part = next(n for n, _, k in block.parts if k == "live")
    n = len(block.live)
    check(cues.count(f"set {live_part} change") == n and cues.count(f"read by the plugin ({live_part} change") == n,
          f"{tag}: {n} writes and {n} reads in cues.txt")
    check(f"{live_part} changes done" in cues, f"{tag}: the end of the live part noted")
    data = w.ini.read_bytes()
    check(data.count(b"\r\n") > 0 and b"\n" not in data.replace(b"\r\n", b""), f"{tag}: line ends kept (CRLF)")
    return w, cues


def main() -> int:
    fails = []

    def check(ok, what):
        print(("ok   " if ok else "FAIL ") + what)
        if not ok:
            fails.append(what)

    cam = s01_cue.BLOCKS["cam"]
    check([p[0] for p in cam.parts] == ["cam1", "cam2"] and [p[2] for p in cam.parts] == ["live", "fov"],
          "cam: two parts, live then fov")
    check(cam.live[0] == ({("Camera", "bEnable"): "0", ("Debug", "iProbeWrite"): "9"}, 5.0)
          and cam.live[1] == ({("Camera", "bEnable"): "1", ("Debug", "iProbeWrite"): "0"}, 3.0),
          "cam: the game's own camera in one write for 5 s, then the mod's for 3 s")
    check([list(k.values())[0] for k, _ in cam.live[2:]] == ["0", "110", "55", "65", "90", "81"]
          and all(h == 3.0 for _, h in cam.live[2:]), "cam: side 0, 110, 55, FOV 65, 90, 81, 3 s apart")
    check(cam.fov_seconds == 40 and cam.fov_part() == "cam2", "cam: fov_watch for 40 s in cam2")

    root = Path(tempfile.mkdtemp(prefix="s01cue_"))
    try:
        w, cues = check_block(check, root, cam, fov_cmd=FAKE_FOV)
        check("fov_watch started for 40 s" in cues and "cam2-fov.csv" in cues, "cam: fov_watch started in cam2")
        check("fov_watch ended with 0" in cues, "cam: the end waits for fov_watch")
        check((w.out / "cam2-fov.txt").exists(), "cam: fov_watch's output file")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    root = Path(tempfile.mkdtemp(prefix="s01cue_"))
    try:
        check_block(check, root, s01_cue.BLOCKS["block-a"])
    finally:
        shutil.rmtree(root, ignore_errors=True)

    root = Path(tempfile.mkdtemp(prefix="s01cue_"))
    try:
        w, err = run_block(root, cam, start=1)
        check(err is None and len(w.at_go) == 1, "cam --from cam2: one part")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    root = Path(tempfile.mkdtemp(prefix="s01cue_"))
    try:
        a = s01_cue.BLOCKS["block-a"]
        w, err = run_block(root, a, start=[p[0] for p in a.parts].index("g06-off"))
        check(err is None and len(w.at_go) == 4, "block-a --from g06-off: four parts")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    root = Path(tempfile.mkdtemp(prefix="s01cue_"))
    try:
        w, err = run_block(root, cam, answer=False)
        check(err is not None and "settings: camera" in str(err), "cam, a plugin that never answers: an error")
        end = values(w.ini)
        check(all(end[k] == v for k, v in s01_cue.RELEASE.items()), "after the error: the release values")
        check(not (w.out / "STOP").exists(), "after the error: no STOP")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
