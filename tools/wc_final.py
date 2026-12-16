r"""The final pass's common path (docs/final-pass.md, "The common path"): one driver, the same in the copy and in the
original profile. It never starts or closes the game, types no `load` in the console and reads no NVCombat.log.

    python tools/wc_final.py --mo2 <instance dir> --out <folder> [--original | --profile <name>] [--short] run [--from <leg>]
    python tools/wc_final.py --mo2 <instance dir> --out <folder> [--original | --profile <name>] [--short] <leg>
    python tools/wc_final.py --mo2 <instance dir> --out <folder> menu-probe
    python tools/wc_final.py --mo2 <instance dir> --out <folder> wait-check

Legs, in order: start, frame, travel, pipboy, fight1, saves, fight2, end (docs/final-pass.md has what each does).
--original: the original profile (its saves folder; leg 4 disables the two lamps 000A6763 and 000A6776 first; no
"content no longer present" dialog at the start save's reload). --short: the rehearsal (Part A item 10): leg 1's
first pass and the reload from the pause menu (no pass 2), two places, two Pip-Boy openings, one ganger, two quick
pairs and three list clicks, one gecko.
menu-probe: Esc, a click on the pause menu's LOAD, a picture of the list (menu_list.png), Esc twice; for the
rehearsal, to read the rows' places on the screen.
--profile: the MO2 profile whose saves folder the load list shows (default the copy). The needs-on profile's pass
(docs/final-pass-needs-on.md, N-C) gives "[NoDelete] MU Hardcore Performance Needs On"; its FinalStart comes from
the original profile's Spike save as the copy's does, so the reload answers the "content no longer present" dialog
there too. --original is the same as --profile "FNV Wild Card - Hardcore - Performance Mode" plus the original's
own rules (the lamps, no dialog); the two are not given together.
--pad: leg start keeps a connected pad on (noted) instead of asking for it to go off; for a start the user plays
with the pad. The other legs drive the mouse and keys and are not tried with a pad on.
wait-check: Part A2. `coc` to the Prospector Saloon, the needs read, the wait menu by T, pictures at 1 and 24 hours
(Right 30 times, the slider stops at 24) and after Tab closes it, the needs read again (wait-needs.json). Exit 1 if a need is not 0.

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The console is on Right Ctrl.

What each leg writes into <out>: <leg>-console.txt (console lines and notes with times), pictures, RTSS frame
files (rtss_*.csv), proc264.jsonl (fnv_proc264's passes), and one row of legs.csv: leg, start, end, result (ok,
failed, crashed), the heap's used and committed MiB at the end, a note. A leg whose own check fails is `failed` and
`run` goes on with the next; a game process that is gone is `crashed` and ends the run.

Where a leg knows something from: the console's answers (ConsoleOut.txt in the game folder, written by the
console mod, not by our plugin), pictures, RTSS, fnv_heap (the default heap) and fnv_proc264 (the high-process
lists).
"""
import argparse
import csv
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"D:\Projects\universal-modder"]

import fnv_drive as fd  # noqa: E402
import wc_f3  # noqa: E402
from wc_f3 import values  # noqa: E402

COPY = "[NoDelete] MU Hardcore Performance"
ORIGINAL = "FNV Wild Card - Hardcore - Performance Mode"
LEGS = ["start", "frame", "travel", "pipboy", "fight1", "saves", "fight2", "end"]
SCALE = 1.0          # the stub test sets it near 0: every wait of this module goes through pause()

# --- the start save's spot (leg 0). None until the rehearsal reads it (S0Frame and Save 2 are the same bytes).
START_SPOT = (-69316.6, 2218.8)     # (x, y), read in the rehearsal 2026-12-07 after `load S0Frame` (heading 276.5)
SPOT_TOLERANCE = 50.0

# --- the places of leg 2 (docs/final-pass.md, "The common path", leg 2; the table is reference/wildcard/final/
# offline/places.md). check: ("cell", <EDID for GetInCell>) or ("world", <WRLD EDID>, cell x, cell y).
# spot: (x, y, z, heading) the player is put on after the arrival (the yard: F3Lab's lab spot).
# The lab spot: F3Lab's, where `place` stood the player before set 8 moved him aside (f3/step7b/r1/fight8-place.json,
# player_aside.before), facing south as F3Lab does.
YARD_SPOT = (-33183.6, -26005.3, 5917.1, 180.0)
WN = "WastelandNV"


def _ext(name, line, world, gx, gy, **k):
    return dict(name=name, line=line, check=("world", world, gx, gy), outdoors=True, **k)


def _int(name, edid, **k):
    return dict(name=name, line=f"coc {edid}", check=("cell", edid), **k)


# Read from FalloutNV.esm on 2026-12-07 (reference/wildcard/final/offline/places.md, with the doubts named there).
# An exterior place is checked by the worldspace and the cell grid within one cell (coc puts the player at a marker
# that may stand in the next cell); an interior by GetInCell.
PLACES: list[dict] = [
    _ext("primm", "coc PrimmCentral", WN, -14, -13),
    _int("bisonsteve", "BisonSteve01", short=True),
    _ext("yard", f"cow {WN} -9 -7", WN, -9, -7, spot=YARD_SPOT, short=True),
    _ext("goodsprings", "coc Goodsprings", WN, -18, 0),
    _int("prospector", "GSProspectorSaloonInterior"),
    _ext("nipton", "coc Nipton", WN, -8, -23),
    _ext("novac", "coc Novac", WN, 5, -9),
    _ext("bouldercity", "coc BoulderCity", WN, 12, 5),
    _ext("mccarran", "cow WastelandNVmini 1 -6", "WastelandNVmini", 1, -6),
    _ext("freeside", "coc FreesideCentral", "FreesideWorld", -1, 0),
    _ext("strip", "coc StripStation", "TheStripWorldNew", 0, 0),
    _int("tops", "TOPSCasino"),
    _ext("fort", "coc TheFort", WN, 22, 11),
    _ext("yard2", f"cow {WN} -9 -7", WN, -9, -7, spot=YARD_SPOT),
]

# --- the pause menu, 1920x1080 (NOTES.md, S2 and S3: LOAD at (1816, 512), a row at x 1024, Yes of the "content
# no longer present" dialog at (962, 624); the game's cursor moves about 1.49 px per count across, 1.21 down).
# Measured in the rehearsal (2026-12-07): the list's first row at y 86, a row every 58.5 px, 15 rows on the first
# screen, newest first as the saves folder by write time; the cursor 1.50 px per count across, 1.14 down (from the
# top left corner, 1200 and 416 counts in steps of 150 and 52 gave (1800, 474)).
PAUSE_LOAD = (1816, 512)
ROW_X = 1024
ROW0_Y, ROW_DY = 86, 58.5
FIRST_SCREEN = 15
YES_DIALOG = (962, 624)
PX_PER_COUNT = (1.50, 1.14)
CLICK_MS = 150

# keys
VK_TAB, VK_ESC, VK_F5, VK_F9, VK_W = "0x09", "0x1B", "0x74", "0x78", "0x57"
VK_T, VK_RIGHT = "0x54", "0x27"     # the wait menu (Part A2's wait-check)
VK_CONSOLE = "0xA3"
TURN_360 = 5714       # third-person mouse counts for a full turn (NOTES.md: 0.0630 degrees per count)
WEATHER = "000FFC88"
LAMPS = ("000A6763", "000A6776")
PG, GECKO = wc_f3.PG, wc_f3.GECKO

# one ganger and one gecko for --short
wc_f3.SETS.setdefault("final1", {"refs": {"rB": wc_f3.GANGERS5["rB"]}, "combat": True, "cue": None})
wc_f3.SETS.setdefault("final7s", {"refs": {"gkoE": (0, -1500)}, "base": GECKO, "combat": True, "cue": None})

ARRIVE_WAIT = 150.0   # s after a travel line or a load by which the console must answer in the world
ARRIVE_EVERY = 8.0
FIGHT_SECONDS = 75.0
END_WAIT = 600.0


class Crashed(Exception):
    pass


class LegFailed(Exception):
    pass


# ---- the outside world (the stub test replaces these)

def pause(s: float):
    time.sleep(s * SCALE)


def alive() -> bool:
    from fnv_mem import find_pid
    return bool(find_pid("FalloutNV.exe"))


def make_game():
    fd.VK_CONSOLE = VK_CONSOLE
    return fd.Game()


def con(out: Path, name: str, g, cmds: list[str], label: str) -> list[str]:
    return wc_f3.con(out, name, g, cmds, label)


def shot(path: Path):
    fd.shot(str(path), exe="FalloutNV.exe", scale=0.5)


def orange(path: str, box: tuple) -> int:
    """Pixels of the menus' orange text in box (x0, y0, x1, y1 on a 960x540 picture)."""
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((960, 540)).crop(box)
    return sum(1 for r, g, b in im.getdata() if r > 200 and 120 < g < 210 and b < 110)  # type: ignore[misc]


def dark(path: str, box: tuple) -> int:
    """Pixels under the pause menu's dark see-through box in box (x0, y0, x1, y1 on a 960x540 picture)."""
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((960, 540)).crop(box)
    return sum(1 for r, g, b in im.getdata() if r + g + b < 330)  # type: ignore[misc]


LIST_HEAD = (400, 5, 520, 28)   # the "Characters" title over the list of the needs-on profile and the trial


def menu_kind(small: str) -> str:
    """'list', 'pause' or 'world' from a 960x540 picture. Measured in the rehearsal (2026-12-07): the pause menu's
    box has over 2000 orange pixels (the world under 10), the load list's rows over 3000 (closed under 50).
    The needs-on start (2026-12-13): Goodsprings' sand in the box at the end of frame pass 1 gave 2622 orange
    pixels, so the menu also needs its dark see-through box: open over sky and over sand 17372 and 17618 of 22876
    pixels darker than 330 (r+g+b); the sand picture 1053, the Pip-Boy's 1326 (orange 2822).
    The list of the needs-on profile and of the trial is titled "Characters" (one row per save, newest first, the
    rows where the original's stand). With two rows (trial start A, 2026-12-13) its rows gave 511 orange pixels, under
    the rows' line; the title gives 171 to 184 in needs-on's pictures and 280 in the trial's, every other picture of
    reference/ (barter, container, wait, Pip-Boy, pause, world, the dialog's loading screen) 110 or fewer."""
    if orange(small, (400, 30, 620, 465)) > 1000 or orange(small, LIST_HEAD) > 150:
        return "list"
    box = (812, 185, 945, 357)
    if orange(small, box) > 1000 and dark(small, box) > 10000:
        return "pause"
    return "world"


def menu_seen(path: Path) -> str:
    """A picture of the game, then menu_kind on its small copy."""
    shot(path)
    return menu_kind(str(path.with_name(path.stem + "_small.png")))


def heap_now():
    """(used MiB, committed MiB) or None."""
    import fnv_heap
    try:
        r = fnv_heap.Game().heap()
    except SystemExit:
        return None
    return None if not r else (r[3] / fnv_heap.MIB, r[2] / fnv_heap.MIB)


def probe_pass(out: Path, label: str) -> str:
    """One pass of fnv_proc264 into <out>/proc264.jsonl; the summary line."""
    import fnv_proc264 as fp
    try:
        game = fp.Game()
        summary, _lines = fp.probe(game, False)
    except SystemExit as e:
        return f"probe: no pass ({e})"
    row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "label": label}
    row.update(summary)
    with open(out / "proc264.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row) + "\n")
    return (f"probe {label}: {summary['actors']} actors, {summary['high_process']} high, {summary['entries']} "
            f"entries, {len(summary['bad'])} NOT forms")


def rtss_start(path: Path, seconds: float):
    return subprocess.Popen([sys.executable, str(HERE / "rtss_frames.py"), "rec", str(path), str(seconds)],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            creationflags=fd.NO_WINDOW)


def run_frame_pass(mo2: Path, out: Path) -> int:
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([r"D:\Projects\universal-modder", str(HERE)]))
    r = subprocess.run([sys.executable, str(HERE / "wc_run.py"), "--mo2", str(mo2), str(out), "--rifle",
                        "--seconds", "135"], env=env, creationflags=fd.NO_WINDOW)
    return r.returncode


def place_set(out: Path, mo2: Path, set_name: str):
    wc_f3.cmd_place(argparse.Namespace(out=out, set=set_name, load=False, lamp_off=False, mo2=mo2))


# ---- helpers

class Ctx:
    def __init__(self, a):
        self.a = a
        self.out: Path = a.out
        self.mo2: Path = a.mo2
        self.original: bool = a.original
        self.short: bool = a.short
        self.pad: bool = getattr(a, "pad", False)
        self.profile = ORIGINAL if a.original else (getattr(a, "profile", None) or COPY)
        self.g = None
        self.leg = ""

    def game(self):
        if self.g is None:
            self.g = make_game()
        return self.g

    def close_game(self):
        """Our driver closed, so that a tool with its own (wc_run.py, wc_f3.cmd_place) has the window alone."""
        if self.g is not None:
            try:
                self.g.close()
            except Exception:
                pass
            self.g = None

    def note(self, text: str):
        line = f"== {time.strftime('%H:%M:%S')} {text}"
        print(line, flush=True)
        with open(self.out / f"{self.leg}-console.txt", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")

    def con(self, cmds: list[str], label: str) -> list[str]:
        self.check_alive()
        return con(self.out, self.leg, self.game(), cmds, label)

    def read(self, cmds: list[str], label: str) -> dict:
        return values(self.con(cmds, label), cmds)

    def check_alive(self):
        if not alive():
            raise Crashed("the game process is gone")

    def wait(self, s: float):
        """A wait that notices a crash within a second."""
        end = time.perf_counter() + s * SCALE
        while True:
            self.check_alive()
            left = end - time.perf_counter()
            if left <= 0:
                break
            time.sleep(min(1.0, left))

    def pic(self, name: str):
        try:
            shot(self.out / f"{name}.png")
            self.note(f"picture {name}.png")
        except (SystemExit, Exception) as e:  # a picture that fails is noted; it does not end the leg
            self.note(f"picture {name}.png failed: {e}")

    def heap(self) -> tuple | None:
        h = heap_now()
        self.note("heap: " + (f"used {h[0]:.1f} MiB, committed {h[1]:.1f} MiB" if h else "not read"))
        return h

    def probe(self, label: str):
        self.note(probe_pass(self.out, label))

    def cue(self, text: str):
        assert len(text) < 100, "a cue stays under 100 characters (NOTES.md, F3 step 4)"
        self.game().console([f'MessageBoxEx "{text}"'])
        self.note(f"cue: {text}")

    def god(self) -> bool:
        for _ in range(2):
            txt = " ".join(self.con(["tgm"], "tgm"))
            if "God Mode enabled" in txt:
                return True
            if "God Mode disabled" not in txt:
                break
        return False

    def spot(self) -> dict:
        cmds = ["player.GetPos X", "player.GetPos Y", "player.GetPos Z", "player.GetAngle Z"]
        v = self.read(cmds, "the player's spot")
        return {k: v.get(c) for k, c in zip(("x", "y", "z", "heading"), cmds)}

    def rtss(self, name: str, seconds: float):
        p = rtss_start(self.out / f"rtss_{name}.csv", seconds)
        first = p.stdout.readline().strip() if p.stdout else ""
        self.note(f"rtss {name}: {first}")
        if not first.startswith("RTSS shared memory"):
            self.note(f"rtss {name}: the recording did not start")
        return p

    def rtss_end(self, p, name: str):
        rest = p.stdout.read() if p.stdout else ""
        p.wait()
        for ln in rest.splitlines():
            self.note(f"rtss {name}: {ln.strip()}")

    def saves_by_time(self) -> list[str]:
        """The saves folder's .fos names, newest first: the load list's order."""
        d = self.mo2 / "profiles" / self.profile / "saves"
        fos = sorted(d.glob("*.fos"), key=lambda p: p.stat().st_mtime, reverse=True)
        return [p.stem for p in fos]

    # -- the cursor and the pause menu
    def cursor_to(self, x: int, y: int):
        g = self.game()
        # home: the top left corner (the game clamps its cursor at the screen's edge). Steps sent without a wait
        # were partly lost in the rehearsal; 30 ms between steps reached LOAD exactly.
        for _ in range(8):
            g.c("rel -600 -600")
            pause(0.03)
        pause(0.3)
        cx, cy = round(x / PX_PER_COUNT[0]), round(y / PX_PER_COUNT[1])
        n = max(1, math.ceil(max(abs(cx), abs(cy)) / 150))
        steps = [(round(cx * (k + 1) / n) - round(cx * k / n), round(cy * (k + 1) / n) - round(cy * k / n))
                 for k in range(n)]
        for sx, sy in steps:
            g.c(f"rel {sx} {sy}")
            pause(0.03)

    def click(self, x: int, y: int):
        g = self.game()
        g.c(f"mdown {x} {y} left")
        pause(CLICK_MS / 1000.0)
        g.c("mup left")

    def wait_menu(self, want: str, seconds: float, label: str) -> bool:
        t0 = time.perf_counter()
        while True:
            seen = menu_seen(self.out / f"menu_{self.leg}.png")
            if seen == want:
                return True
            if time.perf_counter() - t0 > seconds * max(SCALE, 0.001):
                self.note(f"{label}: the picture shows {seen}, not {want}")
                return False
            pause(0.7)

    def open_load_list(self):
        """Esc, the pause menu seen in a picture (a mouse step before it turns the view instead), the cursor onto
        LOAD, a click, the list seen. The rehearsal had the menu late once."""
        g = self.game()
        g.d.focus()     # a picture of the game behind the terminal did not show its open menu (rehearsal)
        pause(0.5)
        if menu_seen(self.out / f"menu_{self.leg}.png") != "pause":    # an earlier try may have left it open
            g.key(VK_ESC, 0.15)
            pause(1.0)
            if not self.wait_menu("pause", 8.0, "Esc"):
                raise LegFailed("the pause menu did not open")
        for attempt in range(2):
            self.cursor_to(*PAUSE_LOAD)
            pause(0.3)
            self.click(*PAUSE_LOAD)
            pause(1.0)
            if self.wait_menu("list", 4.0, f"LOAD click {attempt + 1}"):
                return
        raise LegFailed("the load list did not open")

    def load_row(self, index: int, name: str, label: str, dialog: bool = False) -> bool:
        """Esc, LOAD, the cursor onto row <index> (0 the top), a picture, a click; with dialog, Yes of the "content
        no longer present" dialog. Then the wait for the world. Returns whether the console answered there."""
        self.open_load_list()
        y = round(ROW0_Y + index * ROW_DY)
        self.cursor_to(ROW_X, y)
        pause(0.3)
        self.note(f"{label}: row {index} '{name}' at ({ROW_X}, {y})")
        self.pic(f"{label}_row")
        t0 = time.perf_counter()
        self.click(ROW_X, y)
        if dialog:
            pause(2.0)
            self.pic(f"{label}_dialog")
            self.cursor_to(*YES_DIALOG)
            self.click(*YES_DIALOG)
            self.note(f"{label}: Yes of the dialog clicked")
        ok = self.arrived(None, label)
        self.note(f"{label}: {'in the world' if ok else 'NOT in the world'} {time.perf_counter() - t0:.1f} s "
                  f"after the click")
        return ok

    def arrived(self, check, label: str) -> bool:
        """After a travel line or a load: every ARRIVE_EVERY s a checked console call, until it answers (the console
        opens only in the world) and, with a check, the player is in the target. The console a load leaves open
        is closed first by its own picture check (fd.Game.set_console)."""
        g = self.game()
        t0 = time.perf_counter()
        pause(ARRIVE_EVERY)
        while (time.perf_counter() - t0) < ARRIVE_WAIT * max(SCALE, 0.001):
            self.check_alive()
            try:
                # a console left open by the load is closed by console_checked's own picture check (set_console)
                if check is None:
                    v = self.read(["player.GetPos X"], f"{label}: in the world?")
                    if v.get("player.GetPos X") is not None:
                        return True
                elif check[0] == "cell":
                    c = f"player.GetInCell {check[1]}"
                    if self.read([c], f"{label}: in {check[1]}?").get(c) == 1.0:
                        return True
                else:
                    cmds = [f"player.GetInWorldspace {check[1]}", "player.GetPos X", "player.GetPos Y"]
                    v = self.read(cmds, f"{label}: in {check[1]}?")
                    x, y = v.get(cmds[1]), v.get(cmds[2])
                    if v.get(cmds[0]) == 1.0 and x is not None and y is not None and \
                            abs(math.floor(x / 4096) - check[2]) <= 1 and abs(math.floor(y / 4096) - check[3]) <= 1:
                        return True
            except SystemExit as e:   # the console did not open: still loading
                self.note(f"{label}: no console yet ({e})")
            pause(ARRIVE_EVERY)
        return False

    def put_on(self, s: tuple, label: str) -> bool:
        x, y, z, h = s
        self.con([f"player.SetPos X {x:.1f}", f"player.SetPos Y {y:.1f}", f"player.SetPos Z {z + 20:.1f}",
                  f"player.SetAngle Z {h:.0f}"], f"{label}: onto the spot")
        pause(2.0)
        now = self.spot()
        if now["x"] is None or now["y"] is None:
            return False
        off = math.hypot(now["x"] - x, now["y"] - y)
        self.note(f"{label}: {off:.0f} units from the spot")
        return off < 100.0


# ---- the legs

def leg_start(c: Ctx):
    c.check_alive()
    if not c.god():
        raise LegFailed("tgm: 'God Mode enabled.' not read")
    sp = c.spot()
    c.note(f"spot: {sp}")
    (c.out / "start_spot.json").write_text(json.dumps(sp), encoding="utf-8")
    if START_SPOT is None:
        c.note("START_SPOT not set yet (the rehearsal reads it): the spot is written, not checked")
    elif sp["x"] is None or math.hypot(sp["x"] - START_SPOT[0], sp["y"] - START_SPOT[1]) > SPOT_TOLERANCE:
        raise SystemExit(f"the player is not on the start save's spot {START_SPOT} (read {sp}): stop. In "
                         f"'{c.profile}', CONTINUE did not load the start save; the user loads FinalStart from the "
                         f"LOAD list, then 'start' again")
    pad = "GetController"
    v = c.read([pad], "the pad")
    if v.get(pad) == 1.0 and c.pad:
        c.note("the pad is connected; --pad: kept on (a start played by hand with the pad)")
    elif v.get(pad) == 1.0:
        c.cue("Switch the pad off now (DS4Windows or unplug). Then wait.")
        for _ in range(12):
            c.wait(10.0)
            v = c.read([pad], "the pad again")
            if v.get(pad) == 0.0:
                break
        else:
            raise LegFailed("the pad still reads as connected")
    elif v.get(pad) is None:
        c.note("GetController not read")
    c.con(["set gamehour to 12"], "noon")
    c.heap()
    c.pic("start")


def leg_frame(c: Ctx):
    c.close_game()
    rc = run_frame_pass(c.mo2, c.out / "frame_pass1")
    c.note(f"pass 1: wc_run.py exit {rc}")
    c.check_alive()
    # --short keeps the reload (the mouse on a row and, in the copy, the dialog are unknowns) and skips pass 2
    rows = c.saves_by_time()
    # FinalStart is made in Part B; the rehearsal, before it, reloads S0Frame (the same bytes)
    start = "Save 2   Spike  Goodsprings  00 17 07" if c.original else \
        ("FinalStart" if "FinalStart" in rows else "S0Frame")
    if start not in rows or rows.index(start) >= FIRST_SCREEN:
        c.note(f"{start} is not on the load list's first screen ({rows[:FIRST_SCREEN]}): the user loads it")
        c.cue(f"Load the save {start[:20]} from the pause menu now.")
        ok = c.arrived(None, "reload by the user")
    else:
        p = c.rtss("reload", 40.0)
        ok = c.load_row(rows.index(start), start, "reload", dialog=not c.original)
        c.rtss_end(p, "reload")
    if not ok:
        raise LegFailed("the reload did not end in the world")
    c.con(["set gamehour to 12"], "noon")
    if c.short:
        return
    c.close_game()
    rc = run_frame_pass(c.mo2, c.out / "frame_pass2")
    c.note(f"pass 2: wc_run.py exit {rc}")
    c.check_alive()


def leg_travel(c: Ctx):
    places = places_for(c.short)
    if not places:
        raise LegFailed("no places: PLACES is empty (Part A item 11 writes them)")
    failed = []
    for i, pl in enumerate(places):
        label = f"p{i:02d}_{pl['name']}"
        c.con(["set gamehour to 12"], f"{label}: noon")
        c.game().console([pl["line"]])
        c.note(f"{label}: {pl['line']}")
        if not c.arrived(pl["check"], label):
            c.note(f"{label}: NOT arrived within {ARRIVE_WAIT:.0f} s")
            failed.append(pl["name"])
            continue
        if pl.get("spot") and not c.put_on(pl["spot"], label):
            failed.append(pl["name"])
        if pl.get("outdoors"):
            c.con([f"fw {WEATHER}"], f"{label}: weather")
        c.heap()
        c.probe(pl["name"])
        p = c.rtss(label, 40.0)
        g = c.game()
        c.wait(3.0)
        g.turn(TURN_360, 0, 14.0 * SCALE)
        g.change_keys([], [VK_W])
        c.wait(6.0)
        g.change_keys([VK_W], [])
        g.turn(-TURN_360, 0, 14.0 * SCALE)
        c.wait(3.0)
        c.rtss_end(p, label)
        c.pic(label)
    if failed:
        raise LegFailed("places not reached or not put on the spot: " + ", ".join(failed))


def leg_pipboy(c: Ctx):
    n = 2 if c.short else 20
    p = c.rtss("pipboy", n * 6.5 + 5.0)
    g = c.game()
    for i in range(n):
        c.check_alive()
        g.key(VK_TAB, 0.1)
        c.note(f"Tab {i + 1} (open)")
        c.wait(3.5)
        if i == 0:
            c.pic("pipboy_open")
        g.key(VK_TAB, 0.1)
        c.wait(3.0)
    c.rtss_end(p, "pipboy")


def fight(c: Ctx, set_name: str, kill_after: bool):
    s = wc_f3.SETS[set_name]
    # The rehearsal (2026-12-07): leg 2's walk of 6 s at the yard left the player about 1500 units from the lab
    # spot, facing a wall; no man found a spot in sight there and the fights hit the wall. So the spot first.
    if not c.put_on(YARD_SPOT, "back on the lab spot"):
        raise LegFailed("the player could not be put back on the lab spot")
    c.close_game()
    place_set(c.out, c.mo2, set_name)
    pj = c.out / f"fight{set_name}-place.json"
    if pj.is_file():
        refs = json.loads(pj.read_text(encoding="utf-8")).get("refs", {})
        bad = [r for r, v in refs.items() if not (v.get("spot") or {}).get("ok")]
        if bad:
            raise LegFailed(f"no spot in sight for {', '.join(bad)} (fight{set_name}-place.json); no fight")
    rel = [f"{r}.SetRestrained 0" for r in s["refs"]] + [f"{r}.StartCombat player" for r in s["refs"]]
    p = c.rtss(c.leg, FIGHT_SECONDS + 2.0)
    c.con(rel, "released")
    c.wait(FIGHT_SECONDS)
    c.rtss_end(p, c.leg)
    after = []
    for r in s["refs"]:
        if s.get("base", PG) == PG:
            after += [f"{r}.GetItemCount {wc_f3.DYN}", f"{r}.GetItemCount {wc_f3.STIM}"]
        after += [f"{r}.GetDead", f"{r}.GetAV Health", f"{r}.IsInCombat", f"{r}.GetDistance player"]
    v = c.read(after, "after")
    (c.out / f"{c.leg}-after.json").write_text(json.dumps(v, indent=1), encoding="utf-8")
    if kill_after:
        alive_refs = [r for r in s["refs"] if v.get(f"{r}.GetDead") != 1.0]
        if alive_refs:
            c.con([f"{r}.kill" for r in alive_refs], "survivors killed")
    c.pic(f"{c.leg}_after")
    c.probe(c.leg)


def leg_fight1(c: Ctx):
    if c.original:
        for ref in LAMPS:
            v = c.read([f"prid {ref}", f"GetIsReference {ref}", "disable", "GetDisabled", "prid player"],
                       f"lamp {ref} off")
            if v.get(f"GetIsReference {ref}") != 1.0 or v.get("GetDisabled") != 1.0:
                raise LegFailed(f"lamp {ref}: the pick or GetDisabled did not read 1; no fight")
            c.note(f"lamp {ref} disabled")
    fight(c, "final1" if c.short else "5", kill_after=True)


def pick_rows(rows: list[str], first_screen: int, count: int, taken: int = 0) -> list[tuple[int, str]]:
    """The rows of leg 5's clicks: the autosave rows of the first screen in turn; none: every row of it in turn."""
    screen = list(enumerate(rows[:first_screen]))
    auto = [(i, n) for i, n in screen if n.lower().startswith("autosave")]
    pool = auto or screen
    return [pool[(taken + k) % len(pool)] for k in range(count)] if pool else []


def leg_saves(c: Ctx):
    g = c.game()
    c.con(["save FinalYard"], "save FinalYard")
    c.wait(3.0)
    pairs = 2 if c.short else 10
    for i in range(pairs):
        g.key(VK_F5, 0.1)
        c.note(f"quicksave {i + 1}")
        c.wait(3.0)
        g.key(VK_F9, 0.1)
        c.note(f"quickload {i + 1}")
        if not c.arrived(None, f"quickload{i + 1:02d}"):
            raise LegFailed(f"quickload {i + 1} did not end in the world")
    clicks = 3 if c.short else 30
    for k in range(clicks):
        rows = c.saves_by_time()
        idx, name = pick_rows(rows, FIRST_SCREEN, 1, k)[0]
        if not c.load_row(idx, name, f"list{k + 1:02d}"):
            raise LegFailed(f"list load {k + 1} ('{name}') did not end in the world")
        if (k + 1) % 10 == 0 or k + 1 == clicks:
            c.probe(f"saves_{k + 1}")
    rows = c.saves_by_time()
    if "FinalYard" in rows and rows.index("FinalYard") < FIRST_SCREEN:
        ok = c.load_row(rows.index("FinalYard"), "FinalYard", "back_to_yard")
    else:
        c.cue("Load the save FinalYard from the pause menu now.")
        ok = c.arrived(None, "FinalYard by the user")
    if not ok:
        raise LegFailed("FinalYard did not load")


def leg_fight2(c: Ctx):
    fight(c, "final7s" if c.short else "7", kill_after=False)


def leg_end(c: Ctx):
    c.heap()
    c.probe("end")
    c.pic("end")
    c.cue("Done. Quit from the pause menu.")
    c.close_game()
    t0 = time.perf_counter()
    while alive() and time.perf_counter() - t0 < END_WAIT * SCALE:
        pause(1.0)
    c.note(f"the game process {'still runs' if alive() else 'ended'} {time.perf_counter() - t0:.0f} s after the cue")


LEG_FUNCS = {"start": leg_start, "frame": leg_frame, "travel": leg_travel, "pipboy": leg_pipboy,
             "fight1": leg_fight1, "saves": leg_saves, "fight2": leg_fight2, "end": leg_end}


def places_for(short: bool) -> list[dict]:
    if not short:
        return PLACES
    return [p for p in PLACES if p.get("short")]


def run_leg(c: Ctx, leg: str) -> str:
    c.leg = leg
    t0 = time.strftime("%Y-%m-%d %H:%M:%S")
    result, why = "ok", ""
    try:
        LEG_FUNCS[leg](c)
    except Crashed as e:
        result, why = "crashed", str(e)
    except Exception as e:   # LegFailed and any error of the driver
        result, why = (("crashed", f"the process is gone ({e})") if not alive()
                       else ("failed", f"{type(e).__name__}: {e}"))
    except SystemExit as e:  # fnv_drive ends with SystemExit when the console or the window fails
        if not alive():
            result, why = "crashed", f"the process is gone ({e})"
        elif leg == "start":
            raise
        else:
            result, why = "failed", f"SystemExit: {e}"
    if result != "crashed":
        c.close_game()
    h = heap_now() if result != "crashed" else None
    if result != "ok":
        try:
            c.note(f"leg {leg}: {result}: {why}")
        except Exception:
            pass
    new = not (c.out / "legs.csv").exists()
    with open(c.out / "legs.csv", "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["leg", "start", "end", "result", "heap_used_mib", "heap_committed_mib", "note"])
        w.writerow([leg, t0, time.strftime("%Y-%m-%d %H:%M:%S"), result, f"{h[0]:.1f}" if h else "",
                    f"{h[1]:.1f}" if h else "", why])
    print(f"leg {leg}: {result}{(': ' + why) if why else ''}", flush=True)
    return result


def menu_probe(c: Ctx):
    c.leg = "menu"
    c.open_load_list()
    c.pic("menu_list")
    c.note("rows (newest first): " + " | ".join(c.saves_by_time()[:FIRST_SCREEN]))
    g = c.game()
    g.key(VK_ESC, 0.15)     # Esc in the list closes the pause menu too (rehearsal)
    pause(1.0)
    c.wait_menu("world", 5.0, "back in the world")


NEEDS = ["player.GetAV Hunger", "player.GetAV Dehydration", "player.GetAV SleepDeprevation"]  # the game's spelling
# Goodsprings, outdoors: the saloon's coc put the player on a wall top ("You cannot wait in the air.", 2026-12-07)
WAIT_PLACE = _ext("goodsprings", "coc Goodsprings", WN, -18, 0)


def wait_check(c: Ctx):
    """Part A2 (docs/final-pass.md): the wait menu without [H] Sleep Wait Hardcore Needs. In the Prospector Saloon
    (no enemies near, so the menu opens): the needs read, T, a picture, Right 30 times (the slider stops at 24), a picture, Tab
    to close the menu without waiting, a picture, the needs read again. The pictures are judged by eye."""
    c.leg = "wait"
    c.check_alive()
    c.con(["set gamehour to 12"], "noon")
    line = str(WAIT_PLACE["line"])
    c.game().console([line])
    c.note(line)
    if not c.arrived(WAIT_PLACE["check"], "wait place"):
        raise LegFailed(f"{line} was not reached")
    c.wait(4.0)     # a coc can leave the player falling for a moment
    v = c.read(NEEDS, "needs before")
    c.note("needs before: " + ", ".join(f"{k.split()[-1]} {v.get(k)}" for k in NEEDS))
    cb = " ".join(c.con(["player.IsInCombat"], "in combat?"))
    if "not in combat" not in cb:
        raise LegFailed(f"the player reads as in combat ({cb.strip()}); the menu would not open")
    g = c.game()
    g.d.focus()
    pause(0.5)
    g.key(VK_T, 0.12)
    c.wait(2.0)
    c.pic("wait_1h")
    for _ in range(30):    # the slider stops at 24; one press of 23 was lost (2026-12-07)
        g.key(VK_RIGHT, 0.06)
        pause(0.12)
    c.wait(1.0)
    c.pic("wait_24h")
    g.key(VK_TAB, 0.12)
    c.wait(2.0)
    c.pic("wait_closed")
    v = c.read(NEEDS, "needs after")
    c.note("needs after: " + ", ".join(f"{k.split()[-1]} {v.get(k)}" for k in NEEDS))
    (c.out / "wait-needs.json").write_text(json.dumps(v, indent=1), encoding="utf-8")
    if any(v.get(k) != 0.0 for k in NEEDS):
        raise LegFailed("a need does not read 0")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--original", action="store_true")
    p.add_argument("--profile", default=None, help=f"the MO2 profile (default {COPY!r})")
    p.add_argument("--short", action="store_true")
    p.add_argument("--pad", action="store_true",
                   help="leg start keeps a connected pad on instead of waiting for it to go off (a start by hand)")
    p.add_argument("cmd", choices=["run", "menu-probe", "wait-check"] + LEGS)
    p.add_argument("--from", dest="from_leg", choices=LEGS, default="start")
    p.add_argument("--yes-dialog", type=int, nargs=2, default=None, metavar=("X", "Y"),
                   help=f"Yes of the 'content no longer present' dialog (default {YES_DIALOG}; the needs-on "
                        "profile's dialog lists five plugins and its Yes stands at 962 694, 2026-12-13)")
    a = p.parse_args(argv)
    if a.original and a.profile:
        p.error("--original and --profile are not given together")
    if a.yes_dialog:
        globals()["YES_DIALOG"] = tuple(a.yes_dialog)
    if a.mo2.exists():
        fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    c = Ctx(a)
    if a.cmd == "menu-probe":
        menu_probe(c)
        return 0
    if a.cmd == "wait-check":
        c.leg = "wait"
        try:
            wait_check(c)
        except (LegFailed, Crashed) as e:
            print(f"wait-check: {type(e).__name__}: {e}", flush=True)
            return 2 if isinstance(e, Crashed) else 1
        finally:
            c.close_game()
        print("wait-check: done; judge wait_1h.png, wait_24h.png and wait_closed.png", flush=True)
        return 0
    legs = LEGS[LEGS.index(a.from_leg):] if a.cmd == "run" else [a.cmd]
    for leg in legs:
        try:
            r = run_leg(c, leg)
        except SystemExit as e:
            print(f"leg {leg}: stop: {e}", flush=True)
            return 3
        if r == "crashed":
            print("the game process is gone: the run ends here", flush=True)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
