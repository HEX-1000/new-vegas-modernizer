r"""Stub test of tools/wc_final.py: every leg run against a small simulation instead of the game. No game, no window.

    python tools/test_wc_final.py [--keep]

The simulation answers the console as ConsoleOut.txt shows it ("<cmd>" then "<cmd> >> <value>", GetLOS's "sees",
IsInCombat's "is (not) in combat", tgm's "God Mode enabled."), moves the player on `coc` and `cow`, keeps the game's
cursor from relative mouse steps (clamped to 1920x1080, 1.49 and 1.21 px per count), opens the pause menu on Esc,
the load list on a click on LOAD, loads the row under the cursor on a click there (after the "content no longer
present" dialog for FinalStart in the copy), writes a save file on `save <name>` and F5, and dies when told to.

Checked: pick_rows; a --short run in the copy (every leg ok, the commands of each leg in order, the rows the clicks
hit are the rows chosen from the saves folder, the dialog's Yes at the start save's reload, no lamp line); a full run
in the original (20 Pip-Boy openings, 10 quick pairs, 30 list clicks, two frame passes, the lamp lines before the
gangers, no dialog); --from fight1; a process that dies in leg 2 (crashed, the run ends, exit 2); wait-check (the
saloon, T, 30 Rights, Tab, three pictures, the needs read twice; a need over 0 gives exit 1); a start spot that is
not the save's (exit 3). --profile (the needs-on pass, docs/final-pass-needs-on.md N-A item 2): the load list is
that profile's saves folder (the copy's is empty there), the reload takes FinalStart with the dialog's Yes, the stop
at a wrong spot names the profile; --original with --profile is refused. --pad keeps a connected pad on.
menu_kind on real pictures of reference/wildcard: the trial's two-row "Characters" list (start A, t1), needs-on's
list, the pause menu and the world; the rows' place (y 86 + 58.5 k) against the label bands drawn in both lists.
"""
import argparse
import io
import json
import os
import shutil
import sys
import tempfile
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"D:\Projects\universal-modder"]

import fnv_drive as fd  # noqa: E402
import wc_f3  # noqa: E402
import wc_final as wf  # noqa: E402

PLACES = [
    {"name": "lobby", "line": "coc TestLobby", "check": ("cell", "TestLobby"), "short": True},
    {"name": "town", "line": "cow WastelandNV 3 4", "check": ("world", "WastelandNV", 3, 4), "outdoors": True},
    {"name": "yard", "line": "cow WastelandNV 1 -2", "check": ("world", "WastelandNV", 1, -2),
     "spot": (5000.0, -7000.0, 100.0, 180.0), "outdoors": True, "short": True},
]
START = (100.0, 200.0)


class Sim:
    def __init__(self, saves: Path):
        self.saves = saves
        self.alive = True
        self.god = False
        self.x, self.y, self.z, self.h = START[0], START[1], 50.0, 90.0
        self.world, self.cell = "WastelandNV", None
        self.pad = 0
        self.typed: list[str] = []      # every console line, in order
        self.keys: list[str] = []
        self.cur = [960.0, 540.0]
        self.menu: str | None = None    # None, "pause", "list", "dialog"
        self.pending = ""               # the save a dialog holds back
        self.loaded: list[str] = []     # saves loaded from the list, in order
        self.dialog_yes = 0
        self.yes_at = wf.YES_DIALOG     # where the dialog's Yes stands (needs-on: 962 694, five plugin lines)
        self.die_after: str | None = None   # die when this console line is typed
        self.picked = None
        self.original = False
        self.need = 0.0

    def save_file(self, name: str):
        p = self.saves / f"{name}.fos"
        p.write_bytes(b"x")
        t = time.time() + len(self.typed) * 0.001 + len(self.keys) * 0.001
        os.utime(p, (t, t))

    # -- console
    def console(self, out, name, g, cmds, label):
        if not self.alive:
            raise SystemExit("could not open the console")
        lines = []
        for c in cmds:
            lines.append(f"[00:00:00] {c}")
            a = self.answer(c)
            for x in ([a] if isinstance(a, str) else a or []):
                lines.append(f"[00:00:00] {x}")
        with open(out / f"{name}-console.txt", "a", encoding="utf-8") as fh:
            fh.write(f"== {label}\n" + "\n".join(lines) + "\n")
        return lines

    def answer(self, c: str):
        self.typed.append(c)
        if self.die_after and c.startswith(self.die_after):
            self.alive = False
        low, p = c.lower(), c.split()
        if low == "tgm":
            self.god = not self.god
            return f"God Mode {'enabled' if self.god else 'disabled'}."
        if low == "getcontroller":
            return f"GetController >> {self.pad}"
        if low == "coc goodsprings":     # an exterior coc (wait-check)
            self.world, self.cell = "WastelandNV", None
            self.x, self.y = -18 * 4096 + 2048.0, 2048.0
            return None
        if low.startswith("coc "):
            self.cell, self.world = p[1], None
            return None
        if low.startswith("cow "):
            self.world, self.cell = p[1], None
            self.x, self.y = int(p[2]) * 4096 + 2048.0, int(p[3]) * 4096 + 2048.0
            return None
        if low.startswith("save "):
            self.save_file(c[5:])
            return None
        if low.startswith("player.getincell "):
            return f"{c} >> {1 if self.cell == p[1] else 0}"
        if low.startswith("player.getinworldspace "):
            return f"{c} >> {1 if self.world == p[1] else 0}"
        vals = {"player.getpos x": self.x, "player.getpos y": self.y, "player.getpos z": self.z,
                "player.getangle z": self.h, "player.getav carryweight": 300, "player.getav inventoryweight": 100}
        if low in vals:
            return f"{c} >> {vals[low]:.2f}"
        if low.startswith("player.getav "):     # the needs (wait-check)
            return f"{c} >> {self.need:.2f}"
        if low.startswith("player.setpos "):
            setattr(self, p[1].lower(), float(p[2]))
            return None
        if low.startswith("player.setangle z"):
            self.h = float(p[2])
            return None
        if low.startswith("prid "):
            self.picked = p[1]
            return None
        if low.startswith("getisreference "):
            return f"{c} >> 1.00"
        if low == "getdisabled":
            return "GetDisabled >> 1.00"
        if low.startswith("player.getlos "):
            return "Spike sees Powder Ganger"
        if low.endswith(".isincombat"):
            return "Powder Ganger is not in combat"
        if ".getdistance player" in low:
            return f"{c} >> 2000.00"
        if ".getpos z" in low:
            return f"{c} >> {self.z:.2f}"
        if ".getitemcount " in low:
            return f"{c} >> 3.00"
        if ".getav health" in low:
            return f"{c} >> 80.00"
        if ".getdead" in low:
            return f"{c} >> 0.00"
        return None


class FakeGame:
    def __init__(self, sim: Sim):
        self.sim = sim
        self.d = types.SimpleNamespace(focus=lambda: True)

    def c(self, line: str) -> str:
        s, p = self.sim, line.split()
        if not s.alive:
            raise SystemExit("no FalloutNV window")
        if p[0] == "rel":
            s.cur[0] = min(1919.0, max(0.0, s.cur[0] + int(p[1]) * wf.PX_PER_COUNT[0]))
            s.cur[1] = min(1079.0, max(0.0, s.cur[1] + int(p[2]) * wf.PX_PER_COUNT[1]))
        elif p[0] == "mup" and p[-1] == "left":
            self.left_click()
        return "ok"

    def near(self, xy, tol=12):
        return abs(self.sim.cur[0] - xy[0]) <= tol and abs(self.sim.cur[1] - xy[1]) <= tol

    def left_click(self):
        s = self.sim
        if s.menu == "pause" and self.near(wf.PAUSE_LOAD):
            s.menu = "list"
        elif s.menu == "list":
            rows = sorted(s.saves.glob("*.fos"), key=lambda q: q.stat().st_mtime, reverse=True)
            i = round((s.cur[1] - wf.ROW0_Y) / wf.ROW_DY)
            name = rows[i].stem if 0 <= i < len(rows) and abs(s.cur[0] - wf.ROW_X) < 50 else f"(nothing at {s.cur})"
            if name in ("FinalStart", "S0Frame") and not s.original:
                s.menu, s.pending = "dialog", name
            else:
                s.menu = None
                s.loaded.append(name)
        elif s.menu == "dialog" and self.near(s.yes_at):
            s.dialog_yes += 1
            s.menu = None
            s.loaded.append(s.pending)

    def key(self, vk: str, pause=0.12):
        s = self.sim
        if not s.alive:
            raise SystemExit("no FalloutNV window")
        s.keys.append(vk)
        if vk == wf.VK_ESC:
            s.menu = "pause" if s.menu is None else None
        elif vk == wf.VK_F5:
            s.save_file("Quicksave")

    def change_keys(self, release, press):
        self.sim.keys += [f"up {k}" for k in release] + [f"down {k}" for k in press]

    def turn(self, dx, dy, seconds):
        pass

    def console(self, cmds):
        for c in cmds:
            self.sim.answer(c)

    def set_console(self, want_open):
        return True

    def close(self):
        pass


class FakeProc:
    def __init__(self):
        self.stdout = io.StringIO("RTSS shared memory version 2 (stub)\n100 frames (stub)\n")

    def wait(self):
        return 0


def setup(root: Path, original: bool, sim_box: dict, final_start: bool = True,
          profile: str | None = None) -> tuple[Path, Sim]:
    mo2 = root / "mo2"
    prof = wf.ORIGINAL if original else (profile or wf.COPY)
    saves = mo2 / "profiles" / prof / "saves"
    saves.mkdir(parents=True)
    sim = Sim(saves)
    sim.original = original
    base = time.time() - 10000
    names = ["0xC0_Init_Save", "Save 2   Spike  Goodsprings  00 17 07", "Autosave - 1", "Autosave - 2", "Autosave - 3"]
    if not original:
        names += ["S0Frame", "F3Lab"] + (["FinalStart"] if final_start else [])
    for i, n in enumerate(names):
        p = saves / f"{n}.fos"
        p.write_bytes(b"x")
        os.utime(p, (base + i, base + i))
    sim_box["sim"] = sim
    return mo2, sim


def patch(sim_box: dict, calls: dict):
    def sim():
        return sim_box["sim"]
    wf.SCALE = 0.0005
    wf.START_SPOT = START
    wf.PLACES[:] = PLACES
    wf.alive = lambda: sim().alive
    wf.make_game = lambda: FakeGame(sim())
    wf.con = lambda out, name, g, cmds, label: sim().console(out, name, g, cmds, label)
    wf.shot = lambda path: Path(path).write_bytes(b"")
    wf.menu_seen = lambda path: sim().menu or "world"
    wf.heap_now = lambda: (300.0, 400.0)
    wf.probe_pass = lambda out, label: calls.setdefault("probe", []).append(label) or f"probe {label}: stub"
    wf.rtss_start = lambda path, seconds: (calls.setdefault("rtss", []).append(Path(path).name), FakeProc())[1]

    def frame(mo2, out):
        calls.setdefault("frame", []).append(out.name)
        return 0
    wf.run_frame_pass = frame
    wc_f3.con = lambda out, name, g, cmds, label: sim().console(out, name, g, cmds, label)
    wc_f3.Game = lambda: FakeGame(sim())
    wc_f3.time = types.SimpleNamespace(sleep=lambda s: None, strftime=time.strftime, perf_counter=time.perf_counter)
    fd.shot = lambda path, exe=None, scale=None, **k: Path(path).write_bytes(b"")
    fd.use_instance = lambda mo2: None


def row_bands(small: Path) -> list[tuple[int, int]]:
    """(top, bottom) on the 960x540 picture of each run of rows with bright label text in x 412..462, y 30..500."""
    from PIL import Image
    im = Image.open(small).convert("RGB").resize((960, 540))
    # labels: orange about (190..228, 138..186, 56..89), white about 196; the list's ground and the row box under 140
    lit = [any(px[0] > 160 for px in (im.getpixel((x, y)) for x in range(412, 462)))   # type: ignore[index]
           for y in range(30, 500)]
    bands, top = [], None
    for i, on in enumerate(lit + [False]):
        if on and top is None:
            top = i
        elif not on and top is not None:
            bands.append((top + 30, i - 1 + 30))
            top = None
    return bands


def fits_rows(bands: list[tuple[int, int]], n: int) -> bool:
    """n bands, and row k's y (full size) halved falls inside band k."""
    if len(bands) != n:
        return False
    return all(t <= round(wf.ROW0_Y + k * wf.ROW_DY) / 2 <= b for k, (t, b) in enumerate(bands))


def legs_csv(out: Path) -> list[dict]:
    import csv
    with open(out / "legs.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    root = Path(tempfile.mkdtemp(prefix="wc_final_stub_"))
    fails: list[str] = []

    def check(cond, text):
        print(("PASS " if cond else "FAIL ") + text, flush=True)
        if not cond:
            fails.append(text)

    box, calls = {}, {}
    patch(box, calls)
    try:
        # pick_rows
        rows = ["Quicksave", "Autosave - 3", "FinalYard", "Autosave - 1", "Save 2"]
        got = [n for _, n in wf.pick_rows(rows, 4, 4)]
        check(got == ["Autosave - 3", "Autosave - 1", "Autosave - 3", "Autosave - 1"], f"pick_rows autosaves {got}")
        got = wf.pick_rows(["A", "B", "C"], 2, 3)
        check(got == [(0, "A"), (1, "B"), (0, "A")], f"pick_rows without autosaves {got}")
        check(wf.pick_rows(rows, 4, 1, 1)[0] == (3, "Autosave - 1"), "pick_rows takes the k-th in turn")

        # menu_kind on real pictures (start B's Before): the trial's two-row "Characters" list, needs-on's list,
        # the pause menu and the world; then the rows' place against the rows drawn in those pictures
        ref = HERE.parent / "reference" / "wildcard"
        t1, ns = ref / "modern-into-needs-on" / "t1", ref / "final-needs-on" / "start1"
        kinds = {t1 / "load_enter_small.png": "list", t1 / "load_final_small.png": "list",
                 ns / "reload_row_small.png": "list", ns / "menu_reload_by_hand_small.png": "list",
                 t1 / "menu_frame_small.png": "pause", t1 / "menu_pause_small.png": "pause",
                 t1 / "start_small.png": "world", t1 / "after_reload_small.png": "world",
                 t1 / "menu_pause_close_small.png": "world"}
        got = {p.name: wf.menu_kind(str(p)) for p in kinds}
        check(got == {p.name: k for p, k in kinds.items()}, f"menu_kind on start A's and needs-on's pictures {got}")
        # the rows' labels (AUTO, #0002) in x 412..462 of the small picture: bands of bright rows
        check(fits_rows(row_bands(t1 / "load_enter_small.png"), 2)
              and fits_rows(row_bands(ns / "reload_row_small.png"), 7),
              f"row k at y 86 + 58.5 k hits the k-th label band: trial {row_bands(t1 / 'load_enter_small.png')}, "
              f"needs-on {row_bands(ns / 'reload_row_small.png')}")

        # --short in the copy
        mo2, sim = setup(root / "copy", False, box)
        out = root / "copy" / "out"
        calls.clear()
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--short", "run"])
        legs = legs_csv(out)
        check(rc == 0 and [r["leg"] for r in legs] == wf.LEGS and all(r["result"] == "ok" for r in legs),
              f"short copy: every leg ok ({[(r['leg'], r['result'], r['note']) for r in legs]})")
        t = sim.typed
        check(t[0] == "tgm" and "GetController" in t and t.index("GetController") < t.index("set gamehour to 12"),
              "start: tgm, the pad, noon")
        check(calls.get("frame") == ["frame_pass1"], f"short: one frame pass {calls.get('frame')}")
        check(sim.dialog_yes == 1 and sim.loaded[0] == "FinalStart", f"reload: FinalStart with the dialog's Yes "
              f"({sim.loaded[:1]}, yes {sim.dialog_yes})")
        trav = [c for c in t if c.startswith(("coc ", "cow "))]
        check(trav == ["coc TestLobby", "cow WastelandNV 1 -2"], f"short travel lines {trav}")
        check("player.SetPos X 5000.0" in t and "fw 000FFC88" in t and t.count("fw 000FFC88") == 1,
              "the yard: onto the spot, weather outdoors only")
        check(sim.keys.count(wf.VK_TAB) == 4, f"two Pip-Boy openings ({sim.keys.count(wf.VK_TAB)} Tabs)")
        check(not any(c.startswith("prid 000A67") for c in t), "copy: no lamp line")
        check("ref rB = player.placeatme 0016BA6B 1" in t and "rB.StartCombat player" in t, "one ganger released")
        spot_x = f"player.SetPos X {wf.YARD_SPOT[0]:.1f}"
        check(spot_x in t and t.index(spot_x) < t.index("ref rB = player.placeatme 0016BA6B 1"),
              "the player back on the lab spot before the ganger is placed")
        check("save FinalYard" in t and sim.keys.count(wf.VK_F5) == 2 and sim.keys.count(wf.VK_F9) == 2,
              "saves: FinalYard, two quick pairs")
        lst = sim.loaded[1:]
        check(len(lst) == 4 and all(n.lower().startswith("autosave") for n in lst[:3]) and lst[3] == "FinalYard",
              f"three list clicks on autosave rows, then FinalYard: {lst}")
        check("ref gkoE = player.placeatme 0010CD73 1" in t and "gkoE.kill" not in t, "one gecko, not killed")
        check(t.count('MessageBoxEx "Done. Quit from the pause menu."') == 1, "the end cue")
        check(set(calls.get("probe", [])) >= {"lobby", "yard", "fight1", "fight2", "end", "saves_3"},
              f"probe passes {calls.get('probe')}")
        check(all((out / f).exists() for f in ("start-console.txt", "travel-console.txt", "start_spot.json")),
              "notes written")

        # a full run in the original
        mo2, sim = setup(root / "orig", True, box)
        out = root / "orig" / "out"
        calls.clear()
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--original", "run"])
        legs = legs_csv(out)
        check(rc == 0 and all(r["result"] == "ok" for r in legs), f"full original: every leg ok "
              f"({[(r['leg'], r['result'], r['note']) for r in legs]})")
        t = sim.typed
        check(calls.get("frame") == ["frame_pass1", "frame_pass2"], f"two frame passes {calls.get('frame')}")
        check(sim.dialog_yes == 0 and sim.loaded[0] == "Save 2   Spike  Goodsprings  00 17 07",
              f"original reload: Save 2, no dialog ({sim.loaded[:1]})")
        check(len([c for c in t if c.startswith(("coc ", "cow "))]) == 3, "three travel lines")
        check(sim.keys.count(wf.VK_TAB) == 40, "20 Pip-Boy openings")
        i0, i1 = t.index("prid 000A6763"), t.index("prid 000A6776")
        check(i0 < i1 < t.index("ref rA = player.placeatme 0016BA6B 1"), "lamps off before the gangers")
        check(sim.keys.count(wf.VK_F5) == 10 and sim.keys.count(wf.VK_F9) == 10, "ten quick pairs")
        check(len(sim.loaded) == 1 + 30 + 1 and sim.loaded[-1] == "FinalYard", f"30 list loads and FinalYard "
              f"({len(sim.loaded)})")
        check([p for p in calls.get("probe", []) if p.startswith("saves_")] == ["saves_10", "saves_20", "saves_30"],
              "a probe pass after every ten loads")
        check(sum(c.endswith(".kill") for c in t) == 4 and "gkoE.kill" not in t, "gangers killed, geckos not")

        # --from fight1
        mo2, sim = setup(root / "from", False, box)
        out = root / "from" / "out"
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--short", "run", "--from", "fight1"])
        check(rc == 0 and [r["leg"] for r in legs_csv(out)] == ["fight1", "saves", "fight2", "end"],
              "--from fight1 runs fight1 to end")

        # the rehearsal, before Part B made FinalStart: the reload takes S0Frame, with the dialog
        mo2, sim = setup(root / "rehearsal", False, box, final_start=False)
        out = root / "rehearsal" / "out"
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--short", "frame"])
        check(rc == 0 and sim.loaded[:1] == ["S0Frame"] and sim.dialog_yes == 1,
              f"without FinalStart the reload takes S0Frame with the dialog ({sim.loaded[:1]}, exit {rc})")

        # --profile: the needs-on profile's saves, the copy's folder empty
        q = "[NoDelete] MU Hardcore Performance Needs On"
        mo2, sim = setup(root / "needs", False, box, profile=q)
        (mo2 / "profiles" / wf.COPY / "saves").mkdir(parents=True)
        out = root / "needs" / "out"
        calls.clear()
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--profile", q, "start"])
        rc2 = wf.main(["--mo2", str(mo2), "--out", str(out), "--profile", q, "frame"])
        legs = legs_csv(out)
        check(rc == 0 and rc2 == 0 and [(r["leg"], r["result"]) for r in legs] == [("start", "ok"), ("frame", "ok")]
              and sim.loaded[:1] == ["FinalStart"] and sim.dialog_yes == 1
              and calls.get("frame") == ["frame_pass1", "frame_pass2"]
              and not any(c.startswith("MessageBoxEx") for c in sim.typed),
              f"--profile needs-on: FinalStart from its own saves with the dialog's Yes, two frame passes, no cue "
              f"({sim.loaded[:1]}, yes {sim.dialog_yes}, exit {rc}/{rc2}, {calls.get('frame')})")
        sim.x = START[0] + 500
        buf = io.StringIO()
        old_out, sys.stdout = sys.stdout, buf
        try:
            rc = wf.main(["--mo2", str(mo2), "--out", str(root / "needs" / "out2"), "--profile", q, "start"])
        finally:
            sys.stdout = old_out
        check(rc == 3 and q in buf.getvalue(), f"--profile: a wrong spot stops and names the profile (exit {rc})")
        try:
            wf.main(["--mo2", str(mo2), "--out", str(out), "--original", "--profile", q, "start"])
            refused = False
        except SystemExit as e:
            refused = e.code == 2
        check(refused, "--original with --profile is refused")

        # --yes-dialog: the needs-on dialog's Yes stands lower; the default spot misses it, the option hits it
        mo2, sim = setup(root / "yes", False, box, profile=q)
        sim.yes_at = (962, 694)
        rc = wf.main(["--mo2", str(mo2), "--out", str(root / "yes" / "out1"), "--profile", q, "frame"])
        missed = sim.dialog_yes == 0
        mo2, sim = setup(root / "yes2", False, box, profile=q)
        sim.yes_at = (962, 694)
        rc2 = wf.main(["--mo2", str(mo2), "--out", str(root / "yes2" / "out"), "--profile", q,
                       "--yes-dialog", "962", "694", "frame"])
        check(missed and rc2 == 0 and sim.dialog_yes == 1 and sim.loaded[:1] == ["FinalStart"],
              f"--yes-dialog 962 694 clicks the lower Yes; the default missed it ({missed}, yes {sim.dialog_yes}, "
              f"exit {rc}/{rc2})")
        wf.YES_DIALOG = (962, 624)

        # a crash in leg 2
        mo2, sim = setup(root / "crash", False, box)
        out = root / "crash" / "out"
        sim.die_after = "cow WastelandNV 1 -2"
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--short", "run", "--from", "travel"])
        legs = legs_csv(out)
        check(rc == 2 and [(r["leg"], r["result"]) for r in legs] == [("travel", "crashed")],
              f"a dead process: crashed, the run ends ({[(r['leg'], r['result']) for r in legs]}, exit {rc})")

        # wait-check (Part A2): the saloon, T, 30 Rights, Tab, the needs read twice
        mo2, sim = setup(root / "wait", False, box)
        out = root / "wait" / "out"
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "wait-check"])
        t, k = sim.typed, sim.keys
        check(rc == 0 and "coc Goodsprings" in t and t.count("player.GetAV Hunger") == 2
              and k.index(wf.VK_T) < k.index(wf.VK_RIGHT) and k.count(wf.VK_RIGHT) == 30
              and k[-1] == wf.VK_TAB and all((out / f"{n}.png").exists() for n in ("wait_1h", "wait_24h", "wait_closed")),
              f"wait-check: the saloon, T, 30 Rights, Tab, three pictures, needs read twice (exit {rc}, keys {k})")
        mo2, sim = setup(root / "wait2", False, box)
        sim.need = 120.0
        rc = wf.main(["--mo2", str(mo2), "--out", str(root / "wait2" / "out"), "wait-check"])
        check(rc == 1, f"wait-check: a need over 0 gives exit 1 ({rc})")

        # --pad: a connected pad is kept on, no cue; without it the leg asks for it to go off
        mo2, sim = setup(root / "pad", False, box, profile=q)
        sim.pad = 1
        rc = wf.main(["--mo2", str(mo2), "--out", str(root / "pad" / "out"), "--profile", q, "--pad", "start"])
        legs = legs_csv(root / "pad" / "out")
        check(rc == 0 and legs[-1]["result"] == "ok" and not any(c.startswith("MessageBoxEx") for c in sim.typed),
              f"--pad: a connected pad kept on, start ok, no cue (exit {rc}, {legs[-1]['result']})")
        mo2, sim = setup(root / "pad2", False, box, profile=q)
        sim.pad = 1
        wf.main(["--mo2", str(mo2), "--out", str(root / "pad2" / "out"), "--profile", q, "start"])
        check(any(c.startswith('MessageBoxEx "Switch the pad off') for c in sim.typed),
              "without --pad a connected pad gets the cue")

        # the start spot
        mo2, sim = setup(root / "spot", False, box)
        out = root / "spot" / "out"
        sim.x = START[0] + 500
        rc = wf.main(["--mo2", str(mo2), "--out", str(out), "--short", "run"])
        check(rc == 3 and not (out / "legs.csv").exists(), f"not on the start spot: stop (exit {rc})")
    finally:
        if a.keep:
            print(f"kept {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)
    print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED: ' + '; '.join(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
