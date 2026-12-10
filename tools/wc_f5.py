r"""F5, the trial of Take Cover, step 6: Claude's checks with keys and mouse (docs/feature-plan.md, F5, "The trial,
the steps", step 6, items 1 to 4). Notes and results go to reference/wildcard/f5/ (trial-results.md is written by
hand from this tool's report).

    python tools/wc_f5.py --mo2 <instance dir> prep <out dir>
    python tools/wc_f5.py --mo2 <instance dir> ref <out dir> <name>
    python tools/wc_f5.py --mo2 <instance dir> cover <out dir> <name> [--kind wall|corner|low] [--peek] [--slide]
                          [--crouch] [--lean] [--first] [--peek-key alt|rmb] [--push 1.6] [--tries 2] [--keep-god]
    python tools/wc_f5.py report <out dir>
  helpers for placing the player (no recording):
    python tools/wc_f5.py --mo2 <instance dir> state
    python tools/wc_f5.py --mo2 <instance dir> shot <out dir> <name>
    python tools/wc_f5.py --mo2 <instance dir> face <view yaw, degrees clockwise from north>
    python tools/wc_f5.py --mo2 <instance dir> turn <degrees, + is right>
    python tools/wc_f5.py --mo2 <instance dir> walk <W|A|S|D> <seconds>
    python tools/wc_f5.py --mo2 <instance dir> approach [--max 5]
    python tools/wc_f5.py --mo2 <instance dir> mark <out dir> <spot>
    python tools/wc_f5.py --mo2 <instance dir> back <out dir> <spot>

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with Take Cover
ticked and NVCombat's `[Debug] bLog = 1` (the frame log); `bLogMove` is not needed: every column read here
(`pos_*`, `heading`, `r0` to `r8`, `out_*`, `gs_pos_x`, `gs_pos_z`, `cam_*`, `third`, `weapon_out`) is filled
without it. The console is on Right Ctrl. The game must be in front and stay there.

The pad gate (docs/feature-plan.md, F5, "Step 6's stop, read and decided"): prep, ref and cover first read JIP's
`GetController` ("GetController >> 0"). While a pad is connected JIP's `IsControlPressed` reads only the pad, and
the mod's entry test (`IsControlPressed 0`) never sees W. Any answer but 0 ends the command with "a pad is
connected" (or "no answer") before any key reaches the game.

prep:     `load F3Lab` (waits for NVCombat.log's "state reset", up to 150 s), `tgm` read as "God Mode enabled.", the
          carry weight raised if the inventory is within 10 of it, decision 3's kit given up to its counts, the 9mm
          Pistol equipped and drawn, third person. Writes prep.json and prep_ready.png.
ref:      item 1 (and item 4's runs after leaving), recorded: 2 s still (the camera's rest values), runs of 1 s to
          W, S, A and D with 1.5 s still after each (the body's heading against the travel), then first person, the
          aim (right mouse) with Q held 1.5 s, then with E held 1.5 s (the roll), third person again, then Q alone
          (Auto Move has no key in the copy since 2026-12-05: the travel in 2 s is wanted under 5 units; more than
          50 is reported as "Auto Move still on Q") and Q again, then E alone (a picture before and after). Run it
          once before any cover (ref0) and once after the last (ref1), both from `back <out> start` (prep marks F3Lab's own
          place, facing the yard's open ground: Auto Move needs room ahead); `report` compares them.
cover:    items 2 to 4 at the place the player stands, recorded. The player stands facing the obstacle (`face`,
          `approach`, `mark`, `back`). Steps: 1.5 s still and a picture; W held until the player is blocked (at
          most 4 s); Q pressed with W still held, both held --push s (Take Cover's way: forward and Q held, the
          position unchanged for 0.7 s; script lines 151 to 222); released; 1.5 s; a picture; the console reads
          IsIdlePlaying, GetRestrained, IsSneaking, the position and the angle, GetController and the quest's
          variables. If IsIdlePlaying is not 1 and the
          camera's fOverShoulderPosX did not move, the push is tried again (--tries in all).
          The quest's variables: before the recording the load index comes from `GetModIndex "TakeCoverMod.esp"`
          ("Mod Index: XX"), the quest is XX000ADD (1CoverQuest; by its editor ID if the form ID gives nothing).
          xNVSE's `SetVariable` sets PosX and PosX2 to 0 before each push; xNVSE's `GetVariable` prints nothing
          in the console (its source), so the game's `ShowQuestVars` reads them ("<name> = <value>"). If the set
          does not show in that read, the values before each push are read instead and compared. After a push
          with no cover the summary gets one line: "pad connected" (GetController 1); "the script did not see
          the keys" (PosX2 unchanged, script line 160 never ran); "the entry was reached, the idle did not play"
          (PosX2 within 5 units of the player's X; then `EnableKey` 30, 32, 257 and 33 are typed, which script
          lines 200 to 203 took); anything else starts with "unknown". In cover, in this order
          and only if asked:
            --peek   `tgm` off (it keeps the ammo count still; no enemy is placed before step 7), the 9mm rounds
                     read, the peek key held (script: `IsControlPressed 6`; --peek-key alt is Left Alt, the game's
                     second aim key; rmb is the right mouse button, which the script disables in some states),
                     a picture at 0.8 s, three left clicks 0.45 s apart (script: `IsKeyPressed 256` fires once per
                     press), held to 3 s, let go, 1.5 s, a picture, the rounds read, `tgm` on again;
            --slide  A held 1 s, a picture, 1 s, D held 1 s, a picture (script lines 650 and 718);
            --crouch C tapped (script line 968), 2 s, a picture, IsSneaking read; C tapped again, 2 s, a picture;
            --lean   the aim held (right mouse and Left Alt), Q held 1 s with a picture, E held 1 s with a picture.
          Then the leave: S held 0.4 s (script line 239: `IsIdlePlaying` and `IsKeyPressed 31`; the page names no
          key, trial-facts.md's "Q again" is line 279, the sneaking entry), 1.5 s, IsIdlePlaying read; if still 1,
          S held 1 s once more. Then 1.5 s, a picture, and a drift check: if the player travels more than 50 units in
          1 s with no key down, Auto Move is on (Q pressed with W starts it), and Q is tapped to stop it (noted). The
          console reads again; a player left sneaking gets Left Ctrl (noted). --first: first person before the
          push (the script switches to third person at the start and back at the end; `third` is read after).
          Results: <name>.json and <name>-summary.txt (the time from Q down to the camera's first move and to the
          position held, the pose's reads, the largest change of the view's heading and of the camera's place in
          one frame at each event against the still before, the view's heading and the camera after leaving
          against before, the body in cover, the ammo count), <name>.mp4, <name>-frames.csv, pictures.
report:   one table of every ref and cover result in the folder, with ref1 against ref0 by the plan's measure
          (heading within 10 degrees of travel after 0.5 s; camera values within 1 unit; the roll).

Times: the frame log's `t` is NVCombat's QueryPerformanceCounter seconds since its start, and Python's
perf_counter reads the same counter, so one offset maps the driver's times to rows (Clock: the least of
perf_counter minus the newest row's `t` at a few of the log's half-second writes).

Angles: the view's yaw is atan2(r1, r4) (the camera's view axis, column 1 of the rotation; tools/wc_f2.py),
clockwise from north like `heading`; the roll is asin(r6) (positive: the picture's right side up).
"""
import argparse
import csv
import json
import math
import re
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import fnv_drive as fd
import wc_f3
from fnv_drive import Game

VK_W, VK_A, VK_S, VK_D = "0x57", "0x41", "0x53", "0x44"
VK_Q, VK_E, VK_C, VK_F, VK_R = "0x51", "0x45", "0x43", "0x46", "0x52"
VK_LALT, VK_LCTRL, VK_CONSOLE = "0xA4", "0xA2", "0xA3"
KEYS = {"W": VK_W, "A": VK_A, "S": VK_S, "D": VK_D}

# decision 3's kit (docs/feature-plan.md, F5): item, count wanted at least
PISTOL9, AMMO9 = "000E3778", "0008ED03"
KIT = [("10mm rounds", "00004241", 300), ("9mm Pistol", PISTOL9, 1), ("9mm rounds", AMMO9, 150),
       ("Hunting Shotgun", "0008ED0B", 1), ("shotgun shells", "0008ECF5", 60), ("Varmint Rifle", "0007EA24", 1),
       ("5.56mm rounds", "00004240", 150), ("Stimpaks", "00015169", 10)]
READS = ["player.IsIdlePlaying", "player.GetRestrained", "player.IsSneaking", "player.GetPos X", "player.GetPos Y",
         "player.GetPos Z", "player.GetAngle Z"]
DEG_PER_COUNT = 0.1375   # third person at FOV 90 (tools/wc_s3.py); `face` corrects itself from the log
CLICK_AT = (800, 450)    # fnv_drive's CENTER; wc_f2 fires with it in this copy
CTRL = "GetController"   # JIP: 1 while a pad is connected and the game's controller not disabled
MODIDX = 'GetModIndex "TakeCoverMod.esp"'   # xNVSE: "Mod Index: XX"
QUEST_LOCAL, QUEST_EDID = "000ADD", "1CoverQuest"   # the plugin's QUST record, 01000ADD in TakeCoverMod.esp
QVARS = ("PosX", "PosX2", "check", "check1")       # 1CoverQuestScript lines 29 to 36
ENTRY_KEYS = (30, 32, 257, 33)                     # DisableKey in script lines 200 to 203
QVAR_RE = re.compile(r"^(?:\d+\s+)?([A-Za-z_]\w*)\s*=\s*(-?\d+(?:\.\d+)?)\s*$")


def values(lines: list[str], cmds: list[str]) -> dict:
    """wc_f3.values (the first '>>' value after each command's echo), and the answers with no '>>': the game's
    "Spike is not restrained" / " is not sneaking" (and their "is" forms) as 0 or 1, xNVSE's "Mod Index: XX"
    (hex), and ShowQuestVars' "<name> = <value>" lines, kept as "<cmd>:<name in lower case>"."""
    out: dict = wc_f3.values(lines, cmds)
    cur = None
    for ln in lines:
        body = ln.split("] ", 1)[-1].strip()
        if body in cmds:
            cur = body
            continue
        if cur is None:
            continue
        if cur.lower().startswith(("showquestvars ", "sqv ")):
            m = QVAR_RE.match(body)
            if m:
                out.setdefault(f"{cur}:{m.group(1).lower()}", float(m.group(2)))
            continue
        if cur in out:
            continue
        low = body.lower()
        if low.endswith(("is not restrained", "is not sneaking")):
            out[cur] = 0.0
        elif low.endswith(("is restrained", "is sneaking")):
            out[cur] = 1.0
        elif low.startswith("mod index:"):
            try:
                out[cur] = float(int(body.split(":", 1)[1].strip(), 16))
            except ValueError:
                pass
    return out


# ---------------------------------------------------------------- the frame log

def newest_row() -> dict | None:
    """The newest complete row of the frame log, no wait."""
    p = fd.FRAME_LOG
    with open(p, "rb") as fh:
        header = fh.readline().decode("utf-8", "replace").strip().split(",")
        fh.seek(max(0, p.stat().st_size - 20000))
        lines = [ln for ln in fh.read().decode("utf-8", "replace").split("\n") if ln.strip()]
    for ln in reversed(lines):
        cells = ln.strip().split(",")
        if len(cells) == len(header) and cells[0].isdigit():
            return dict(zip(header, cells))
    return None


class Clock:
    """perf_counter minus the frame log's `t`: both are QueryPerformanceCounter seconds, one offset apart."""

    def __init__(self):
        self.offset: float | None = None

    def sync(self, seconds: float = 2.2) -> float:
        p = fd.FRAME_LOG
        size = p.stat().st_size
        best = None
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            s = p.stat().st_size
            if s != size:
                pc = time.perf_counter()
                size = s
                r = newest_row()
                if r is not None:
                    off = pc - float(r["t"])
                    best = off if best is None else min(best, off)
            time.sleep(0.004)
        if best is None:
            sys.exit("the frame log did not grow in 2 s: is [Debug] bLog = 1 and the game in front, not paused?")
        self.offset = best
        return best

    def t(self, pc: float) -> float:
        assert self.offset is not None
        return pc - self.offset


def load_rows(path: Path) -> list[dict]:
    rows = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                e = {"frame": int(r["frame"]), "t": float(r["t"]), "x": float(r["pos_x"]), "y": float(r["pos_y"]),
                     "z": float(r["pos_z"]), "heading": math.degrees(float(r["heading"])) % 360,
                     "third": r.get("third"), "weapon_out": r.get("weapon_out"), "cam": r.get("have_cam") == "1",
                     "gs_x": float(r["gs_pos_x"]), "gs_z": float(r["gs_pos_z"]), "mv": mv_word(r)}
                for k in ("cam_side", "cam_height", "cam_dist", "fov_out", "dyn_sneak"):
                    e[k] = float(r[k]) if r.get(k) not in (None, "") else None
                if e["cam"]:
                    rr = [float(r[f"r{i}"]) for i in range(9)]
                    e["yaw"] = math.degrees(math.atan2(rr[1], rr[4])) % 360
                    e["roll"] = math.degrees(math.asin(max(-1.0, min(1.0, rr[6]))))
                    e["ox"], e["oy"], e["oz"] = float(r["out_x"]), float(r["out_y"]), float(r["out_z"])
                    rn = math.hypot(rr[0], rr[3]) or 1.0
                    fn = math.hypot(rr[1], rr[4]) or 1.0
                    dx, dy = e["ox"] - e["x"], e["oy"] - e["y"]
                    e["off_side"] = (dx * rr[0] + dy * rr[3]) / rn
                    e["off_back"] = -(dx * rr[1] + dy * rr[4]) / fn
                    e["off_up"] = e["oz"] - e["z"]
            except (KeyError, ValueError, TypeError):
                continue
            rows.append(e)
    return rows


def wrap(a: float) -> float:
    return (a + 180.0) % 360.0 - 180.0


def within(rows: list[dict], t0: float, t1: float, cam: bool = False) -> list[dict]:
    return [e for e in rows if t0 <= e["t"] <= t1 and (e["cam"] or not cam)]


def med(vals: list) -> float | None:
    vals = [v for v in vals if v is not None]
    return round(statistics.median(vals), 3) if vals else None


def circ_med(vals: list[float]) -> float | None:
    """The median of angles near each other (degrees), taken around the first one."""
    if not vals:
        return None
    ref = vals[0]
    return round((ref + statistics.median(wrap(v - ref) for v in vals)) % 360, 3)


CAM_KEYS = ("gs_x", "gs_z", "cam_side", "cam_height", "cam_dist", "off_side", "off_back", "off_up", "fov_out")


def rest_values(rows: list[dict], t0: float, t1: float) -> dict:
    rs = within(rows, t0, t1, cam=True)
    out = {k: med([e.get(k) for e in rs]) for k in CAM_KEYS}
    out["yaw"] = circ_med([e["yaw"] for e in rs])
    out["heading"] = circ_med([e["heading"] for e in rs])
    out["rows"] = len(rs)
    return out


def m3_run(rows: list[dict], t_down: float, t_up: float) -> dict:
    """From 0.5 s after the key went down to its release: the body's heading against the travel (rows with a
    ground speed above 100 units/s); and the travel against the view at the key's press."""
    rs = within(rows, t_down - 0.1, t_up)
    diffs, travels = [], []
    for a, b in zip(rs, rs[1:]):
        if b["t"] < t_down + 0.5:
            continue
        dt = b["t"] - a["t"]
        d = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
        if dt <= 0 or d / dt < 100:
            continue
        tr = math.degrees(math.atan2(b["x"] - a["x"], b["y"] - a["y"])) % 360
        travels.append(tr)
        diffs.append(abs(wrap(b["heading"] - tr)))
    tr_med = circ_med(travels)
    v_med = circ_med([e["yaw"] for e in within(rows, t_down - 0.3, t_down, cam=True)])
    return {"rows": len(diffs), "heading_vs_travel_median": med(diffs),
            "heading_vs_travel_max": round(max(diffs), 2) if diffs else None,
            "travel_vs_view": round(wrap(tr_med - v_med), 1) if tr_med is not None and v_med is not None else None,
            "distance": round(math.hypot(rs[-1]["x"] - rs[0]["x"], rs[-1]["y"] - rs[0]["y"]), 1) if rs else None}


def jumps(rows: list[dict], t0: float, t1: float) -> dict:
    """The largest change in one frame of the view's yaw (degrees) and of the camera's place (units)."""
    rs = within(rows, t0, t1, cam=True)
    best_yaw = best_cam = (0.0, None)
    for a, b in zip(rs, rs[1:]):
        dyaw = abs(wrap(b["yaw"] - a["yaw"]))
        dcam = math.dist((a["ox"], a["oy"], a["oz"]), (b["ox"], b["oy"], b["oz"]))
        if dyaw > best_yaw[0]:
            best_yaw = (dyaw, b["frame"])
        if dcam > best_cam[0]:
            best_cam = (dcam, b["frame"])
    return {"rows": len(rs), "yaw_step_max": round(best_yaw[0], 2), "yaw_frame": best_yaw[1],
            "cam_step_max": round(best_cam[0], 2), "cam_frame": best_cam[1]}


def first_change(rows: list[dict], t_from: float, key: str, base: float, tol: float = 1.0) -> float | None:
    """Seconds from t_from to the first row whose value differs from base by more than tol (angles wrapped for
    `heading`)."""
    for e in rows:
        if e["t"] >= t_from and e.get(key) is not None:
            d = wrap(e[key] - base) if key == "heading" else e[key] - base
            if abs(d) > tol:
                return round(e["t"] - t_from, 3)
    return None


def rows_heading(rows: list[dict], t: float) -> float:
    """The body's heading in the last row at or before t."""
    before = [e for e in rows if e["t"] <= t]
    return (before[-1] if before else rows[0])["heading"]


def first_held(rows: list[dict], t_from: float, hold: float = 0.5, tol: float = 1.0) -> float | None:
    """Seconds from t_from to the first row from which the ground position stays within tol for hold s."""
    rs = [e for e in rows if e["t"] >= t_from]
    for i, e in enumerate(rs):
        ok, last = True, e["t"]
        for f in rs[i + 1:]:
            if math.hypot(f["x"] - e["x"], f["y"] - e["y"]) > tol:
                ok = False
                break
            last = f["t"]
            if f["t"] - e["t"] >= hold:
                break
        if ok and last - e["t"] >= hold:
            return round(e["t"] - t_from, 3)
    return None


def body_in(rows: list[dict], t0: float, t1: float) -> dict:
    rs = within(rows, t0, t1)
    if not rs:
        return {"rows": 0}
    h0 = rs[0]["heading"]
    hs = [wrap(e["heading"] - h0) for e in rs]
    steps = [abs(wrap(b["heading"] - a["heading"])) for a, b in zip(rs, rs[1:])]
    return {"rows": len(rs), "heading_range": round(max(hs) - min(hs), 2),
            "heading_step_max": round(max(steps), 2) if steps else 0.0,
            "pos_range": round(max(math.hypot(e["x"] - rs[0]["x"], e["y"] - rs[0]["y"]) for e in rs), 1)}


def roll_in(rows: list[dict], t0: float, t1: float) -> float | None:
    return med([e["roll"] for e in within(rows, t0, t1, cam=True)])


# ---------------------------------------------------------------- the game

class Run:
    """One command's game side: the console log, events in perf_counter time, pictures."""

    def __init__(self, g: Game, out: Path, name: str):
        self.g, self.out, self.name = g, out, name
        out.mkdir(parents=True, exist_ok=True)
        self.ev: list[tuple[str, float]] = []
        self.notes: list[str] = []
        self.rec: Any = None

    def mark(self, what: str):
        pc = time.perf_counter()
        self.ev.append((what, pc))
        if self.rec is not None:
            self.rec.note(what, None)
        else:
            print(f"-- {what}", flush=True)
        return pc

    def note(self, text: str):
        self.notes.append(text)
        wc_f3.note(self.out, self.name, text)

    def pic(self, tag: str):
        self.g.d.focus()
        fd.shot(str(self.out / f"{self.name}_{tag}.png"), exe="FalloutNV.exe", scale=0.5)

    def con(self, cmds: list[str], label: str) -> dict:
        lines = console(self.out, self.name, self.g, cmds, label)
        return values(lines, cmds)

    def down(self, *vks: str):
        self.g.change_keys([], list(vks))

    def up(self, *vks: str):
        self.g.change_keys(list(vks), [])

    def tap(self, vk: str, what: str, after: float):
        self.mark(what)
        self.g.key(vk, pause=0.08)
        time.sleep(after)


def console(out: Path, name: str, g: Game, cmds: list[str], label: str) -> list[str]:
    """wc_f3.con: the console lines with times into <name>-console.txt. A name so the stub can replace it."""
    return wc_f3.con(out, name, g, cmds, label)


def reads(run: Run, label: str, quest: str | None = None) -> dict:
    """READS by their short names; with a quest also GetController and the quest's variables (ShowQuestVars)."""
    cmds = READS + ([CTRL, f"ShowQuestVars {quest}"] if quest else [])
    v = run.con(cmds, label)
    out = {k.split(".", 1)[1].replace(" ", ""): v.get(k) for k in READS}
    if quest:
        out[CTRL] = v.get(CTRL)
        out.update({n: v.get(f"ShowQuestVars {quest}:{n.lower()}") for n in QVARS})
    return out


def pad_gate(run: Run, extra: list[str] | None = None) -> dict:
    """GetController (and `extra` in the same console block) before any key of the command. Anything but 0 ends
    the command; the console's own keys are all that was sent."""
    cmds = [CTRL] + (extra or [])
    v = run.con(cmds, "pad check (GetController, wanted 0)")
    c = v.get(CTRL)
    if c != 0.0:
        why = "a pad is connected" if c == 1.0 else "GetController gave no answer"
        run.note(f"{why} (GetController {c}): the command ends here, no key was sent to the game")
        raise SystemExit(f"{why} (GetController {c}); nothing was sent. Switch the DS4 off (or read the "
                         f"console) and run the command again.")
    run.note("GetController 0: no pad connected")
    return v


def quest_vars(run: Run, quest: str, label: str, zero: bool = False) -> dict | None:
    """The quest's QVARS by ShowQuestVars, with PosX and PosX2 set to 0 first if `zero`; None if no variable
    line was read."""
    show = f"ShowQuestVars {quest}"
    cmds = ([f'SetVariable "{n}" 0 {quest}' for n in ("PosX", "PosX2")] if zero else []) + [show]
    v = run.con(cmds, label)
    got = {n: v.get(f"{show}:{n.lower()}") for n in QVARS}
    return got if any(x is not None for x in got.values()) else None


def find_quest(run: Run, mod_index: float | None) -> tuple[str | None, bool]:
    """The quest's console name (form ID, else editor ID) and whether SetVariable's 0 shows in ShowQuestVars."""
    names = ([f"{int(mod_index):02X}{QUEST_LOCAL}"] if mod_index is not None and mod_index < 0xFF else []) \
        + [QUEST_EDID]
    for q in names:
        got = quest_vars(run, q, f"quest variables by {q}: PosX and PosX2 set to 0, then read", zero=True)
        if got is not None:
            ok = got["PosX"] == 0.0 and got["PosX2"] == 0.0
            run.note(f"quest {q}: {got}; SetVariable "
                     + ("took" if ok else "did NOT take: the values before each push are read instead"))
            return q, ok
    run.note(f"the quest's variables were not read (ShowQuestVars by {', '.join(names)}); Mod Index {mod_index}")
    return None, False


def no_cover_line(r: dict, before: dict | None) -> str:
    """One of the plan's three lines for a push with no cover. r: the reads after the push (GetController, the
    quest's variables, GetPosX); before: the quest's variables before the push, or None when they were set to 0."""
    c, p2, px = r.get(CTRL), r.get("PosX2"), r.get("GetPosX")
    if c == 1.0:
        return "pad connected"
    if c != 0.0:
        return f"unknown: GetController gave {c}"
    if p2 is None:
        return "unknown: the quest's PosX2 was not read"
    b2 = 0.0 if before is None else before.get("PosX2")
    if b2 is None:
        return "unknown: PosX2 before the push was not read"
    near = px is not None and abs(p2 - px) <= 5.0
    if abs(p2 - b2) < 0.001:
        if near:
            return f"unknown: PosX2 {p2} unchanged, and it was at the player's X before the push"
        return "the script did not see the keys"
    if near:
        return "the entry was reached, the idle did not play"
    return f"unknown: PosX2 moved to {p2}, not within 5 units of the player's X {px}"


def ensure_third(run: Run, want: bool = True) -> bool:
    for _ in range(2):
        r = fd.last_row()
        if (r.get("third") == "1") == want:
            return True
        run.tap(VK_F, f"F: to {'third' if want else 'first'} person", 2.2)
    ok = (fd.last_row().get("third") == "1") == want
    if not ok:
        run.note(f"third person {'on' if want else 'off'} NOT reached (frame log `third`)")
    return ok


def ensure_drawn(run: Run) -> bool:
    for _ in range(2):
        if fd.last_row().get("weapon_out") == "1":
            return True
        run.tap(VK_R, "R: draw", 2.5)
    ok = fd.last_row().get("weapon_out") == "1"
    if not ok:
        run.note("weapon_out did not become 1")
    return ok


def god(run: Run, want: bool) -> bool | None:
    """Type `tgm` until its answer is the wanted state (two tries); None if no answer was read."""
    for _ in range(2):
        txt = " ".join(console(run.out, run.name, run.g, ["tgm"], f"tgm (want {'on' if want else 'off'})"))
        if ("God Mode enabled" in txt) == want and ("God Mode" in txt):
            return True
        if "God Mode" not in txt:
            run.note("tgm: no 'God Mode' answer read")
            return None
    run.note(f"tgm: god mode {'on' if want else 'off'} NOT reached")
    return False


def start_rec(run: Run, seconds: float):
    import wc_p3_v16
    run.rec = wc_p3_v16.Rec(run.out, run.name, seconds)


def finish(run: Run, f0: int, meta: dict) -> list[dict]:
    f1 = fd.frame_now()
    n = fd.slice_log(f0, f1, run.out / f"{run.name}-frames.csv")
    run.note(f"frames {f0} to {f1}, {n} rows")
    if run.rec is not None:
        run.rec.finish(meta)
    return load_rows(run.out / f"{run.name}-frames.csv")


def save(run: Run, res: dict, summary: list[str]):
    (run.out / f"{run.name}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (run.out / f"{run.name}-summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary), flush=True)


# ---------------------------------------------------------------- prep

def cmd_prep(g: Game, a):
    run = Run(g, a.out, "prep")
    pad_gate(run)
    n0 = fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace").count("state reset")
    t_load = time.perf_counter()
    g.console(["load F3Lab"])
    run.note("load F3Lab")
    while time.perf_counter() - t_load < 150.0:
        time.sleep(1.0)
        if fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace").count("state reset") > n0:
            run.note(f"state reset in NVCombat.log {time.perf_counter() - t_load:.1f} s after the load")
            break
    else:
        run.note("no new 'state reset' in NVCombat.log within 150 s; going on")
    time.sleep(3.0)
    g.key(VK_CONSOLE, 0.1)   # the console stays open after a load
    time.sleep(1.5)
    res = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "tgm": god(run, True)}
    wc = ["player.GetAV CarryWeight", "player.GetAV InventoryWeight"]
    w = run.con(wc, "weight")
    carry, inv = w.get(wc[0]), w.get(wc[1])
    res["carry"], res["inventory"] = carry, inv
    cnt = [f"player.GetItemCount {form}" for _, form, _ in KIT]
    have = run.con(cnt, "kit before")
    add = []
    for (label, form, want), c in zip(KIT, cnt):
        h = int(have.get(c, 0) or 0)
        if h < want:
            add.append(f"player.AddItem {form} {want - h}")
    if add:
        run.con(add, "kit added")
    res["kit_added"] = add
    after = run.con(cnt, "kit after")
    res["kit"] = {label: after.get(c) for (label, _, _), c in zip(KIT, cnt)}
    w2 = run.con(wc, "weight after the kit")
    carry, inv = w2.get(wc[0]), w2.get(wc[1])
    if carry is not None and inv is not None and inv > carry - 10:
        lift = int(inv - carry) + 50
        run.con([f"player.ModAV CarryWeight {lift}"] + wc, "weight raised")
        res["carry_added"] = lift
    run.con([f"player.EquipItem {PISTOL9}", "player.GetEquippedObject 5", "player.GetEquippedWeaponType"],
            "9mm Pistol equipped")
    time.sleep(1.0)
    res["third"] = ensure_third(run, True)
    res["drawn"] = ensure_drawn(run)
    run.pic("ready")
    # F3Lab's own place, facing the yard's open ground to the south: where `ref` runs (`back <out> start`)
    cmd_mark(g, argparse.Namespace(out=a.out, spot="start"))
    (a.out / "prep.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1), flush=True)
    short = [k for k, (lb, _, want) in zip(res["kit"], KIT) if (res["kit"][k] or 0) < want]
    print(f"tgm {res['tgm']}, third {res['third']}, drawn {res['drawn']}, kit short of: {short or 'nothing'}; "
          f"read {a.out / 'prep_ready.png'}", flush=True)


# ---------------------------------------------------------------- ref

def cmd_ref(g: Game, a):
    run = Run(g, a.out, a.name)
    pad_gate(run)
    ensure_third(run, True)
    ensure_drawn(run)
    clock = Clock()
    clock.sync()
    f0 = fd.frame_now()
    start_rec(run, 55.0)
    ev = {}
    time.sleep(0.3)
    ev["rest0"] = run.mark("still (rest values)")
    time.sleep(2.0)
    ev["rest1"] = run.mark("still over")
    for k in "WSAD":
        ev[f"{k}_down"] = run.mark(f"{k} down")
        run.down(KEYS[k])
        time.sleep(1.0)
        run.up(KEYS[k])
        ev[f"{k}_up"] = run.mark(f"{k} up")
        time.sleep(1.5)
    run.tap(VK_F, "F: first person", 2.2)
    ev["first"] = time.perf_counter()
    g.c(f"mdown {CLICK_AT[0]} {CLICK_AT[1]} right")
    ev["aim_down"] = run.mark("aim down (right mouse)")
    time.sleep(0.8)
    for k, vk in (("Q", VK_Q), ("E", VK_E)):
        ev[f"lean{k}_down"] = run.mark(f"{k} down (lean)")
        run.down(vk)
        time.sleep(1.5)
        run.up(vk)
        ev[f"lean{k}_up"] = run.mark(f"{k} up")
        time.sleep(0.8)
    g.c("mup right")
    ev["aim_up"] = run.mark("aim up")
    time.sleep(0.8)
    run.tap(VK_F, "F: third person", 2.2)
    ev["autoQ"] = run.mark("Q alone (Auto Move)")
    g.key(VK_Q, pause=0.08)
    time.sleep(2.0)
    ev["autoQ_end"] = run.mark("Q again")
    g.key(VK_Q, pause=0.08)
    time.sleep(1.5)
    ev["stop_end"] = run.mark("still after Auto Move")
    run.pic("before_E")
    ev["E"] = run.mark("E alone (activate)")
    g.key(VK_E, pause=0.08)
    time.sleep(1.5)
    run.pic("after_E")
    time.sleep(0.5)
    rows = finish(run, f0, {"cmd": "ref"})
    T = {k: clock.t(v) for k, v in ev.items()}
    res = {"cmd": "ref", "name": a.name, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "events_t": T,
           "rest": rest_values(rows, T["rest0"] + 0.3, T["rest1"]),
           "runs": {k: m3_run(rows, T[f"{k}_down"], T[f"{k}_up"]) for k in "WSAD"},
           "roll": {"aim": roll_in(rows, T["aim_down"] + 0.4, T["leanQ_down"]),
                    "Q": roll_in(rows, T["leanQ_down"] + 0.7, T["leanQ_up"]),
                    "E": roll_in(rows, T["leanE_down"] + 0.7, T["leanE_up"])},
           "third_in_lean": sorted({e["third"] for e in within(rows, T["aim_down"], T["aim_up"])}),
           "auto_move": {"travel_2s": travel(rows, T["autoQ"], T["autoQ_end"]),
                         "travel_after_second_Q": travel(rows, T["autoQ_end"] + 0.5, T["stop_end"]),
                         # the check of the signal `cover` uses after leaving: rows with mv_in's forward bit
                         "forward_bit_share": share(rows, T["autoQ"] + 0.3, T["autoQ_end"]),
                         "forward_bit_share_after": share(rows, T["autoQ_end"] + 0.5, T["stop_end"])},
           "notes": run.notes}
    rs = res["rest"]
    summary = [f"{a.name}: rest yaw {rs['yaw']}, fOverShoulderPosX {rs['gs_x']}, Z {rs['gs_z']}, cam_side "
               f"{rs['cam_side']}, cam_height {rs['cam_height']}, cam_dist {rs['cam_dist']}, camera from the player: "
               f"side {rs['off_side']}, back {rs['off_back']}, up {rs['off_up']}, fov {rs['fov_out']}"]
    for k, v in res["runs"].items():
        summary.append(f"  run {k}: heading vs travel median {v['heading_vs_travel_median']}, max "
                       f"{v['heading_vs_travel_max']} ({v['rows']} rows); travel vs view {v['travel_vs_view']}; "
                       f"{v['distance']} units")
    summary.append(f"  roll (first person): aim {res['roll']['aim']}, Q {res['roll']['Q']}, E {res['roll']['E']}; "
                   f"third during the lean {res['third_in_lean']}")
    am = res["auto_move"]
    res["q_alone"] = q_alone_verdict(am["travel_2s"])
    summary.append(f"  Q alone: {am['travel_2s']} units in 2 s: {res['q_alone']}; after Q again: "
                   f"{am['travel_after_second_Q']} units; E: see {a.name}_before_E.png, {a.name}_after_E.png")
    save(run, res, summary)


def q_alone_verdict(travel_2s: float | None) -> str:
    """Auto Move has no key in the copy (Auto Move=00FFFFFF since 2026-12-05): Q alone must not move the player."""
    if travel_2s is None:
        return "travel NOT read"
    if travel_2s > 50:
        return "Auto Move still on Q"
    if travel_2s < 5:
        return "ok (wanted under 5)"
    return "NOT under 5 (and not Auto Move)"


def share(rows: list[dict], t0: float, t1: float) -> float | None:
    rs = within(rows, t0, t1)
    return round(sum(1 for e in rs if e["mv"] & 1) / len(rs), 2) if rs else None


def travel(rows: list[dict], t0: float, t1: float) -> float | None:
    rs = within(rows, t0, t1)
    if len(rs) < 2:
        return None
    return round(math.hypot(rs[-1]["x"] - rs[0]["x"], rs[-1]["y"] - rs[0]["y"]), 1)


# ---------------------------------------------------------------- cover

def in_cover(r: dict, gs_before: float | None) -> bool:
    """IsIdlePlaying 1 (the mod's idles hold the pose), or the camera's fOverShoulderPosX moved from before."""
    if r.get("IsIdlePlaying") == 1.0:
        return True
    row = fd.last_row()
    try:
        return gs_before is not None and abs(float(row["gs_pos_x"]) - gs_before) > 1.0
    except (KeyError, ValueError):
        return False


def mv_word(r: dict) -> int:
    v = r.get("mv_in", "0") or "0"
    return int(v, 16) if v.lower().startswith("0x") else int(float(v))


def auto_move_now() -> tuple[bool, float | None]:
    """With no key down: the movement word's forward bit (mv_in & 1, always logged; Auto Move sets it), or more
    than 50 units of travel in 1 s. Against a wall Auto Move travels nothing, so the word decides there."""
    r0 = newest_row()
    time.sleep(1.0)
    r1 = newest_row()
    if not r0 or not r1:
        return False, None
    drift = round(math.hypot(float(r1["pos_x"]) - float(r0["pos_x"]), float(r1["pos_y"]) - float(r0["pos_y"])), 1)
    return bool(mv_word(r1) & 1) or drift > 50, drift


def approach(run: Run, max_s: float) -> dict:
    """W held until the ground position changes by under 3 units in 0.5 s (blocked), at most max_s. W stays down."""
    run.down(VK_W)
    t0 = run.mark("W down (approach)")
    prev, blocked = None, False
    while time.perf_counter() - t0 < max_s:
        time.sleep(0.25)
        r = newest_row()
        if r is None:
            continue
        p = (float(r["pos_x"]), float(r["pos_y"]), float(r["t"]))
        if prev is not None and p[2] - prev[2] >= 0.4 and time.perf_counter() - t0 > 0.6:
            if math.hypot(p[0] - prev[0], p[1] - prev[1]) < 3.0:
                blocked = True
                break
            prev = p
        elif prev is None:
            prev = p
    run.mark("blocked" if blocked else f"not blocked after {max_s:g} s")
    return {"blocked": blocked, "seconds": round(time.perf_counter() - t0, 2)}


def cmd_cover(g: Game, a):
    run = Run(g, a.out, a.name)
    gate = pad_gate(run, [MODIDX])
    quest, zero_ok = find_quest(run, gate.get(MODIDX))
    if not a.first:
        ensure_third(run, True)
    ensure_drawn(run)
    pre = reads(run, "before")
    pre_god = None
    clock = Clock()
    clock.sync()
    gs_before = float(fd.last_row()["gs_pos_x"])
    if a.first:
        ensure_third(run, False)
    f0 = fd.frame_now()
    # a console block inside a recording takes 5 to 9 s (NOTES.md, S4 way A); a recording that runs past the
    # script only adds still time, one that ends early loses the leave, so the estimate is generous. Each push
    # has the quest's block before it and two more reads after it.
    est = 20 + a.tries * (a.approach + a.push + 14 + 18) + (55 if a.peek else 0) + (15 if a.slide else 0) \
        + (28 if a.crouch else 0) + (16 if a.lean else 0) + 40
    start_rec(run, est)
    ev: dict[str, float] = {}
    res = {"cmd": "cover", "name": a.name, "kind": a.kind, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
           "options": {k: getattr(a, k) for k in ("peek", "slide", "crouch", "lean", "first", "peek_key", "push",
                                                  "tries", "keep_god")},
           "mod_index": gate.get(MODIDX), "quest": quest, "set_variable_took": zero_ok,
           "reads_before": pre, "gs_x_before": gs_before, "pushes": []}
    time.sleep(0.3)
    ev["still0"] = run.mark("still")
    time.sleep(1.5)
    run.pic("before")
    ev["still1"] = run.mark("still over")
    covered = False
    for i in range(a.tries):
        qv_before = None
        if quest and zero_ok:
            run.con([f'SetVariable "{n}" 0 {quest}' for n in ("PosX", "PosX2")],
                    f"push {i + 1}: PosX and PosX2 set to 0")
        elif quest:
            qv_before = quest_vars(run, quest, f"push {i + 1}: the quest's variables before") or {}
        ap = approach(run, a.approach)
        ev[f"q_down{i}"] = run.mark(f"push {i + 1}: Q down, W held")
        run.down(VK_Q)
        time.sleep(a.push)
        run.up(VK_Q, VK_W)
        ev[f"push_up{i}"] = run.mark(f"push {i + 1}: W and Q up")
        time.sleep(1.5)
        run.pic(f"in{i + 1}")
        r = reads(run, f"after push {i + 1}", quest)
        covered = in_cover(r, gs_before)
        push = {"approach": ap, "reads": r, "in_cover": covered, "quest_before": qv_before}
        res["pushes"].append(push)
        run.note(f"push {i + 1}: {'IN COVER' if covered else 'no cover'} (IsIdlePlaying {r.get('IsIdlePlaying')}, "
                 f"GetRestrained {r.get('GetRestrained')}, IsSneaking {r.get('IsSneaking')})")
        if covered:
            break
        if not quest:
            r[CTRL] = run.con([CTRL], f"push {i + 1}: GetController").get(CTRL)
        push["no_cover"] = no_cover_line(r, qv_before if not zero_ok else None)
        run.note(f"push {i + 1}, no cover: {push['no_cover']} (GetController {r.get(CTRL)}, PosX {r.get('PosX')}, "
                 f"PosX2 {r.get('PosX2')}, check {r.get('check')}, check1 {r.get('check1')}, player X "
                 f"{r.get('GetPosX')})")
        if push["no_cover"].startswith("the entry was reached"):
            run.con([f"EnableKey {k}" for k in ENTRY_KEYS], "the keys script lines 200 to 203 took, enabled")
            push["keys_enabled"] = list(ENTRY_KEYS)
    res["covered"] = covered
    if covered:
        ev["in_still0"] = run.mark("in cover, still")
        time.sleep(1.5)
        ev["in_still1"] = run.mark("in cover, still over")
        if a.peek:
            if not a.keep_god:
                pre_god = god(run, False)
            ammo0 = run.con([f"player.GetItemCount {AMMO9}"], "9mm rounds before the peek")
            res["ammo_before"] = ammo0.get(f"player.GetItemCount {AMMO9}")
            if a.peek_key == "alt":
                run.down(VK_LALT)
            else:
                g.c(f"mdown {CLICK_AT[0]} {CLICK_AT[1]} right")
            ev["peek_down"] = run.mark(f"peek key down ({a.peek_key})")
            time.sleep(0.8)
            run.pic("peek")
            for k in range(3):
                run.mark(f"shot {k + 1}")
                g.c(f"mdown {CLICK_AT[0]} {CLICK_AT[1]}")
                time.sleep(0.08)
                g.c("mup")
                time.sleep(0.37)
            time.sleep(max(0.0, 3.0 - (time.perf_counter() - ev["peek_down"])))
            if a.peek_key == "alt":
                run.up(VK_LALT)
            else:
                g.c("mup right")
            ev["peek_up"] = run.mark("peek key up")
            time.sleep(1.5)
            run.pic("peek_after")
            ammo1 = run.con([f"player.GetItemCount {AMMO9}"], "9mm rounds after the peek")
            res["ammo_after"] = ammo1.get(f"player.GetItemCount {AMMO9}")
            if not a.keep_god:
                res["god_back_on"] = god(run, True)
            res["reads_after_peek"] = reads(run, "after the peek")
        if a.slide:
            for k, vk in (("A", VK_A), ("D", VK_D)):
                ev[f"slide{k}_down"] = run.mark(f"slide: {k} down")
                run.down(vk)
                time.sleep(1.0)
                run.up(vk)
                ev[f"slide{k}_up"] = run.mark(f"slide: {k} up")
                time.sleep(0.3)
                run.pic(f"slide{k}")
            time.sleep(0.5)
            res["reads_after_slide"] = reads(run, "after the slide")
        if a.crouch:
            ev["crouch"] = run.mark("C tapped (crouch)")
            g.key(VK_C, pause=0.08)
            time.sleep(2.0)
            run.pic("crouch")
            res["reads_crouch"] = reads(run, "crouched")
            ev["crouch_r"] = time.perf_counter()
            res["dyn_sneak_crouch"] = fd.last_row().get("dyn_sneak")
            ev["crouch2"] = run.mark("C tapped again")
            g.key(VK_C, pause=0.08)
            time.sleep(2.0)
            run.pic("crouch2")
            res["reads_crouch2"] = reads(run, "after C again")
        if a.lean:
            g.c(f"mdown {CLICK_AT[0]} {CLICK_AT[1]} right")
            run.down(VK_LALT)
            ev["lean_aim"] = run.mark("aim held (right mouse and Left Alt)")
            time.sleep(0.8)
            for k, vk in (("Q", VK_Q), ("E", VK_E)):
                ev[f"lean{k}_down"] = run.mark(f"{k} down (aim held)")
                run.down(vk)
                time.sleep(0.6)
                run.pic(f"lean{k}")
                run.up(vk)
                ev[f"lean{k}_up"] = run.mark(f"{k} up")
                time.sleep(0.6)
            run.up(VK_LALT)
            g.c("mup right")
            ev["lean_aim_up"] = run.mark("aim let go")
            time.sleep(1.0)
            res["reads_after_lean"] = reads(run, "after the lean")
        ev["leave0"] = run.mark("leave: S down")
        run.down(VK_S)
        time.sleep(0.4)
        run.up(VK_S)
        time.sleep(1.5)
        lv = reads(run, "after S")
        res["leave_tries"] = 1
        if lv.get("IsIdlePlaying") == 1.0:
            run.note("IsIdlePlaying still 1 after S: S held 1 s once more")
            ev["leave1"] = run.mark("leave: S down again")
            run.down(VK_S)
            time.sleep(1.0)
            run.up(VK_S)
            time.sleep(1.5)
            lv = reads(run, "after S again")
            res["leave_tries"] = 2
        res["reads_after_S"] = lv
    ev["after0"] = run.mark("after: still")
    time.sleep(1.5)
    run.pic("after")
    ev["after1"] = run.mark("after: still over")
    auto, drift = auto_move_now()
    res["drift_1s"], res["auto_move_after"] = drift, auto
    if auto:
        run.note(f"Auto Move on after leaving (forward bit in mv_in with no key down; {drift} units in 1 s): "
                 "Q tapped")
        ev["autostop"] = run.mark("Q tapped (Auto Move off)")
        g.key(VK_Q, pause=0.08)
        time.sleep(1.0)
        res["auto_move_after_Q"] = auto_move_now()[0]
    res["reads_after"] = reads(run, "after")
    if res["reads_after"].get("IsSneaking") == 1.0:
        run.note("the player sneaks after leaving: Left Ctrl tapped")
        g.key(VK_LCTRL, pause=0.08)
        time.sleep(1.0)
        res["sneak_after_ctrl"] = reads(run, "after Left Ctrl")
    if pre_god is False or res.get("god_back_on") is False:
        run.note("god mode state uncertain: type tgm by hand and read the answer before the next step")
    time.sleep(0.5)
    res["third_after"] = fd.last_row().get("third")
    rows = finish(run, f0, {"cmd": "cover", "name": a.name})
    T = {k: clock.t(v) for k, v in ev.items()}
    res["events_t"] = T
    res["analysis"] = analyse_cover(rows, T, res)
    res["notes"] = run.notes
    save(run, res, cover_summary(res))


def analyse_cover(rows: list[dict], T: dict, res: dict) -> dict:
    an: dict = {}
    base = rest_values(rows, T["still0"] + 0.2, T["still1"])
    an["before"] = base
    an["still_jumps"] = jumps(rows, T["still0"] + 0.2, T["still1"])
    last = len(res["pushes"]) - 1
    if last >= 0:
        q = T[f"q_down{last}"]
        # the player stands blocked before Q, so the position says nothing of the pose's start; the enter idle may
        # turn the body, and the camera's setting moves when the cover's stand-still idle starts (lines 1833 to
        # 1876). The pose itself is read in the clip from the Q-down note.
        an["push"] = {"to_camera_move": first_change(rows, q, "gs_x", base["gs_x"] or 0.0, 1.0),
                      "to_body_turn": first_change(rows, q, "heading", rows_heading(rows, q), 2.0),
                      "position_held_from": first_held(rows, q),
                      "jumps": jumps(rows, q - 0.2, q + 3.0)}
    if res.get("covered"):
        an["in_cover"] = rest_values(rows, T["in_still0"], T["in_still1"])
        an["body_in_cover"] = body_in(rows, T["in_still0"], T["in_still1"])
        if "peek_down" in T:
            an["peek"] = {"down_jumps": jumps(rows, T["peek_down"] - 0.2, T["peek_down"] + 1.5),
                          "up_jumps": jumps(rows, T["peek_up"] - 0.2, T["peek_up"] + 1.5),
                          "during": rest_values(rows, T["peek_down"] + 0.6, T["peek_up"]),
                          "body": body_in(rows, T["peek_down"], T["peek_up"])}
        for k in "AD":
            if f"slide{k}_down" in T:
                rs = within(rows, T[f"slide{k}_down"], T[f"slide{k}_up"] + 0.3)
                an[f"slide{k}"] = {"moved": travel(rows, T[f"slide{k}_down"], T[f"slide{k}_up"] + 0.3),
                                   "heading_change": round(wrap(rs[-1]["heading"] - rs[0]["heading"]), 1)
                                   if rs else None}
        if "crouch" in T:
            an["crouch"] = {"jumps": jumps(rows, T["crouch"] - 0.2, T["crouch"] + 2.0),
                            "camera": rest_values(rows, T["crouch"] + 1.2, T["crouch"] + 2.0)}
        for k in "QE":
            if f"lean{k}_down" in T:
                an[f"lean{k}"] = {"roll": roll_in(rows, T[f"lean{k}_down"] + 0.3, T[f"lean{k}_up"]),
                                  "moved": travel(rows, T[f"lean{k}_down"], T[f"lean{k}_up"] + 0.5),
                                  "jumps": jumps(rows, T[f"lean{k}_down"] - 0.1, T[f"lean{k}_up"] + 0.5)}
        if "lean_aim" in T:
            an["lean_aim_roll"] = roll_in(rows, T["lean_aim"] + 0.4, T["leanQ_down"])
        lv = T.get("leave1", T["leave0"])
        an["leave"] = {"jumps": jumps(rows, T["leave0"] - 0.2, lv + 2.5),
                       "to_camera_move": first_change(rows, T["leave0"], "gs_x", an["in_cover"]["gs_x"] or 0.0, 1.0)}
    after = rest_values(rows, T["after0"] + 0.2, T["after1"])
    an["after"] = after
    if base["yaw"] is not None and after["yaw"] is not None:
        an["yaw_after_vs_before"] = round(wrap(after["yaw"] - base["yaw"]), 2)
    an["camera_after_vs_before"] = {k: (round(after[k] - base[k], 2) if after[k] is not None and base[k] is not None
                                        else None) for k in CAM_KEYS}
    an["pos_moved"] = travel(rows, T["still0"], T["after1"])
    an["third_seen"] = sorted({e["third"] for e in rows})
    return an


def cover_summary(res: dict) -> list[str]:
    an = res["analysis"]
    L = [f"{res['name']} ({res['kind']}): {'IN COVER' if res['covered'] else 'NO COVER'} after "
         f"{len(res['pushes'])} push(es)",
         f"  Mod Index {res.get('mod_index')}, quest {res.get('quest')}, SetVariable took "
         f"{res.get('set_variable_took')}"]
    for i, p in enumerate(res["pushes"]):
        L.append(f"  push {i + 1}: approach blocked {p['approach']['blocked']} in {p['approach']['seconds']} s; "
                 f"reads {p['reads']}")
        if p.get("no_cover"):
            L.append(f"  push {i + 1}, no cover: {p['no_cover']}"
                     + (f" (EnableKey {p['keys_enabled']} typed)" if p.get("keys_enabled") else ""))
    if "push" in an:
        L.append(f"  from Q down: the camera's fOverShoulderPosX moves after {an['push']['to_camera_move']} s, the "
                 f"body turns after {an['push']['to_body_turn']} s, the position is held from "
                 f"{an['push']['position_held_from']} s; largest step in one frame: view yaw "
                 f"{an['push']['jumps']['yaw_step_max']} deg, camera {an['push']['jumps']['cam_step_max']} units "
                 f"(still before: {an['still_jumps']['yaw_step_max']} deg, {an['still_jumps']['cam_step_max']} units)")
    if res["covered"]:
        ic, b = an["in_cover"], an["before"]
        L.append(f"  camera before: fOverShoulderPosX {b['gs_x']}, Z {b['gs_z']}, side {b['off_side']}, back "
                 f"{b['off_back']}, up {b['off_up']}; in cover: {ic['gs_x']}, {ic['gs_z']}, {ic['off_side']}, "
                 f"{ic['off_back']}, {ic['off_up']}")
        bc = an["body_in_cover"]
        L.append(f"  body in cover (1.5 s still): heading range {bc.get('heading_range')} deg, largest step "
                 f"{bc.get('heading_step_max')}, position range {bc.get('pos_range')} units")
        if "peek" in an:
            pk = an["peek"]
            L.append(f"  peek ({res['options']['peek_key']}): rounds {res.get('ammo_before')} -> "
                     f"{res.get('ammo_after')}; at the peek's start yaw step {pk['down_jumps']['yaw_step_max']}, "
                     f"camera {pk['down_jumps']['cam_step_max']}; at its end {pk['up_jumps']['yaw_step_max']}, "
                     f"{pk['up_jumps']['cam_step_max']}; camera during: fOverShoulderPosX {pk['during']['gs_x']}, side "
                     f"{pk['during']['off_side']}; body heading range {pk['body'].get('heading_range')}, position "
                     f"range {pk['body'].get('pos_range')}; reads after {res.get('reads_after_peek')}")
        for k in "AD":
            if f"slide{k}" in an:
                L.append(f"  slide {k}: moved {an[f'slide{k}']['moved']} units, heading change "
                         f"{an[f'slide{k}']['heading_change']} deg")
        if "crouch" in an:
            L.append(f"  crouch: reads {res.get('reads_crouch')}, dyn_sneak {res.get('dyn_sneak_crouch')}, camera "
                     f"fOverShoulderPosX {an['crouch']['camera']['gs_x']}, up {an['crouch']['camera']['off_up']}; "
                     f"after C again {res.get('reads_crouch2')}")
        for k in "QE":
            if f"lean{k}" in an:
                L.append(f"  in cover, aim held, {k}: roll {an[f'lean{k}']['roll']} (aim alone "
                         f"{an.get('lean_aim_roll')}), moved {an[f'lean{k}']['moved']} units, yaw step "
                         f"{an[f'lean{k}']['jumps']['yaw_step_max']}")
        L.append(f"  leave by S ({res.get('leave_tries')} tries): reads {res.get('reads_after_S')}; yaw step "
                 f"{an['leave']['jumps']['yaw_step_max']}, camera {an['leave']['jumps']['cam_step_max']}; the camera "
                 f"moves after {an['leave']['to_camera_move']} s")
    L.append(f"  after leaving: view yaw {an.get('yaw_after_vs_before')} deg from before; camera change "
             f"{an['camera_after_vs_before']}; drift {res.get('drift_1s')} units in 1 s; third {res.get('third_after')} "
             f"(seen {an['third_seen']}); reads {res.get('reads_after')}")
    for n in res.get("notes", []):
        L.append(f"  note: {n}")
    return L


# ---------------------------------------------------------------- report

def cmd_report(a):
    out: Path = a.out
    res = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob("*.json"))
           if p.stem != "prep" and not p.stem.endswith("-place")}
    refs = {k: v for k, v in res.items() if v.get("cmd") == "ref"}
    covers = {k: v for k, v in res.items() if v.get("cmd") == "cover"}
    L = [f"# F5 step 6, report of {out} ({time.strftime('%Y-%m-%d %H:%M')})", ""]
    if refs:
        L += ["## Reference runs", "",
              "| name | yaw | gs_x | gs_z | side | back | up | W | S | A | D | roll aim | Q | E | Q alone |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, v in refs.items():
            rs, ru, ro = v["rest"], v["runs"], v["roll"]
            L.append(f"| {k} | {rs['yaw']} | {rs['gs_x']} | {rs['gs_z']} | {rs['off_side']} | {rs['off_back']} | "
                     f"{rs['off_up']} | " + " | ".join(str(ru[d]["heading_vs_travel_median"]) for d in "WSAD")
                     + f" | {ro['aim']} | {ro['Q']} | {ro['E']} | {v['auto_move']['travel_2s']} |")
        if len(refs) >= 2:
            names = list(refs)
            r0, r1 = refs[names[0]], refs[names[-1]]
            L += ["", f"{names[-1]} against {names[0]} (wanted: each run's median within 10 degrees; camera values "
                      "within 1 unit; the roll as before):"]
            for d in "WSAD":
                m = r1["runs"][d]["heading_vs_travel_median"]
                L.append(f"- run {d}: {m} ({'ok' if m is not None and m <= 10 else 'NOT ok'}); before "
                         f"{r0['runs'][d]['heading_vs_travel_median']}")
            for c in ("gs_x", "gs_z", "cam_side", "cam_height", "cam_dist", "off_side", "off_back", "off_up"):
                x0, x1 = r0["rest"][c], r1["rest"][c]
                dd = None if x0 is None or x1 is None else round(x1 - x0, 2)
                L.append(f"- {c}: {x0} -> {x1} ({dd}; {'ok' if dd is not None and abs(dd) <= 1 else 'NOT ok'})")
            for k in ("Q", "E"):
                L.append(f"- roll {k}: {r0['roll'][k]} -> {r1['roll'][k]}")
            L.append(f"- Q alone: {r0['auto_move']['travel_2s']} -> {r1['auto_move']['travel_2s']} units in 2 s")
    if covers:
        L += ["", "## Covers", "",
              "| name | kind | cover | pushes | to camera | to body turn | pose reads | peek rounds | yaw after | drift | third |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, v in covers.items():
            an = v["analysis"]
            p = an.get("push", {})
            rd = v["pushes"][-1]["reads"] if v["pushes"] else {}
            pose = f"idle {rd.get('IsIdlePlaying')} restr {rd.get('GetRestrained')} sneak {rd.get('IsSneaking')}"
            L.append(f"| {k} | {v['kind']} | {v['covered']} | {len(v['pushes'])} | {p.get('to_camera_move')} | "
                     f"{p.get('to_body_turn')} | {pose} | {v.get('ammo_before')} -> {v.get('ammo_after')} | "
                     f"{an.get('yaw_after_vs_before')} | {v.get('drift_1s')} | {v.get('third_after')} |")
        L += ["", "Findings by the plan's list (each needs a clip of about 10 s from the cover's mp4):"]
        for k, v in covers.items():
            an = v["analysis"]
            f = []
            bc = an.get("body_in_cover", {})
            if bc.get("heading_range", 0) > 5 or bc.get("pos_range", 0) > 5:
                f.append(f"the body turns or moves in cover (heading range {bc.get('heading_range')}, position "
                         f"{bc.get('pos_range')})")
            y = an.get("yaw_after_vs_before")
            if y is not None and abs(y) > 10:
                f.append(f"the view ends {y} degrees from where it was")
            cam = an.get("camera_after_vs_before", {})
            moved = {c: d for c, d in cam.items() if d is not None and abs(d) > 1 and c != "fov_out"}
            if moved:
                f.append(f"the camera's values differ after leaving: {moved}")
            if v.get("covered") and v.get("ammo_before") is not None and v.get("ammo_after") is not None \
                    and v["ammo_before"] - v["ammo_after"] != 3:
                f.append(f"the rounds fell by {v['ammo_before'] - v['ammo_after']}, not 3")
            for i, p in enumerate(v.get("pushes", [])):
                if p.get("no_cover"):
                    f.append(f"push {i + 1}, no cover: {p['no_cover']}")
            for n in v.get("notes", []):
                if "Auto Move" in n or "sneaks after" in n or "NOT" in n:
                    f.append(n)
            L.append(f"- {k}: " + ("; ".join(f) if f else "none by the numbers; read the pictures"))
    L += ["", "The two-pose camera and the body's shake are also read in the pictures and clips; NVCombat.log's "
              "faults are read by hand."]
    text = "\n".join(L) + "\n"
    (out / "report.md").write_text(text, encoding="utf-8")
    print(text, flush=True)


# ---------------------------------------------------------------- helpers for placing

def view_yaw_now() -> float:
    r = fd.last_row()
    return math.degrees(math.atan2(float(r["r1"]), float(r["r4"]))) % 360


def face(g: Game, target: float):
    per = DEG_PER_COUNT
    for _ in range(6):
        y0 = view_yaw_now()
        d = wrap(target - y0)
        if abs(d) < 0.5:
            break
        g.turn(round(d / per), 0, max(0.3, abs(d) / 120.0))
        time.sleep(0.3)
        moved = wrap(view_yaw_now() - y0)
        if abs(moved) > 2 and abs(d) > 2:
            per = per * moved / d if moved * d > 0 else per   # learn the scale from the last turn
    print(f"view yaw {view_yaw_now():.2f} (wanted {target:.2f})", flush=True)


def describe(r: dict) -> str:
    yaw = math.degrees(math.atan2(float(r["r1"]), float(r["r4"]))) % 360
    return (f"frame {r['frame']}: pos {float(r['pos_x']):.1f} {float(r['pos_y']):.1f} {float(r['pos_z']):.1f}, "
            f"heading {math.degrees(float(r['heading'])) % 360:.1f}, view yaw {yaw:.1f}, third {r['third']}, "
            f"weapon_out {r['weapon_out']}, fOverShoulderPosX {r['gs_pos_x']}, Z {r['gs_pos_z']}, cam_side "
            f"{r.get('cam_side')}, cam_dist {r.get('cam_dist')}")


def cmd_mark(g: Game, a):
    r = fd.last_row()
    p = a.out / "spots.json"
    spots = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    spots[a.spot] = {"x": float(r["pos_x"]), "y": float(r["pos_y"]), "z": float(r["pos_z"]),
                     "heading": math.degrees(float(r["heading"])) % 360, "yaw": view_yaw_now()}
    a.out.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(spots, indent=1), encoding="utf-8")
    print(f"{a.spot}: {spots[a.spot]}", flush=True)


def cmd_back(g: Game, a):
    s = json.loads((a.out / "spots.json").read_text(encoding="utf-8"))[a.spot]
    run = Run(g, a.out, "back")
    run.con([f"player.SetPos X {s['x']:.1f}", f"player.SetPos Y {s['y']:.1f}", f"player.SetPos Z {s['z']:.1f}",
             f"player.SetAngle Z {s['heading']:.1f}"], f"back to {a.spot}")
    time.sleep(1.5)
    face(g, s["yaw"])
    print(describe(fd.last_row()), flush=True)


def cmd_walk(g: Game, a):
    vk = KEYS[a.key.upper()]
    g.change_keys([], [vk])
    time.sleep(a.seconds)
    g.change_keys([vk], [])
    time.sleep(0.5)
    print(describe(fd.last_row()), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("prep")
    s.add_argument("out", type=Path)
    s = sub.add_parser("ref")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s = sub.add_parser("cover")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s.add_argument("--kind", choices=["wall", "corner", "low"], default="wall")
    for f in ("peek", "slide", "crouch", "lean", "first", "keep_god"):
        s.add_argument("--" + f.replace("_", "-"), dest=f, action="store_true")
    s.add_argument("--peek-key", choices=["alt", "rmb"], default="alt")
    s.add_argument("--push", type=float, default=1.6, help="seconds W and Q are held together")
    s.add_argument("--tries", type=int, default=2, help="pushes at most")
    s.add_argument("--approach", type=float, default=4.0, help="seconds of W at most before Q")
    s = sub.add_parser("report")
    s.add_argument("out", type=Path)
    sub.add_parser("state")
    s = sub.add_parser("shot")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s = sub.add_parser("face")
    s.add_argument("yaw", type=float)
    s = sub.add_parser("turn")
    s.add_argument("degrees", type=float)
    s = sub.add_parser("walk")
    s.add_argument("key", choices=list("WASDwasd"))
    s.add_argument("seconds", type=float)
    s = sub.add_parser("approach")
    s.add_argument("--max", type=float, default=5.0)
    s = sub.add_parser("mark")
    s.add_argument("out", type=Path)
    s.add_argument("spot")
    s = sub.add_parser("back")
    s.add_argument("out", type=Path)
    s.add_argument("spot")
    a = p.parse_args()
    if a.cmd == "report":
        cmd_report(a)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = VK_CONSOLE
    if a.cmd == "state":
        print(describe(fd.last_row()), flush=True)
        return 0
    g = Game()
    try:
        if a.cmd == "prep":
            cmd_prep(g, a)
        elif a.cmd == "ref":
            cmd_ref(g, a)
        elif a.cmd == "cover":
            cmd_cover(g, a)
        elif a.cmd == "shot":
            a.out.mkdir(parents=True, exist_ok=True)
            fd.shot(str(a.out / f"{a.name}.png"), exe="FalloutNV.exe", scale=0.5)
            print(describe(fd.last_row()), flush=True)
        elif a.cmd == "face":
            face(g, a.yaw)
        elif a.cmd == "turn":
            face(g, (view_yaw_now() + a.degrees) % 360)
        elif a.cmd == "walk":
            cmd_walk(g, a)
        elif a.cmd == "approach":
            import tempfile
            run = Run(g, Path(tempfile.gettempdir()) / "wc_f5", "approach")
            res = approach(run, a.max)
            g.change_keys([VK_W], [])
            print(res, describe(fd.last_row()), flush=True)
        elif a.cmd == "mark":
            cmd_mark(g, a)
        elif a.cmd == "back":
            cmd_back(g, a)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
