r"""The script that makes the trial starts with a pad of its own (docs/modern-into-needs-on.md, D25, Part 1j items 2
to 4 and 6, Part 2 "The series by script"). Windows only; the game is 32-bit FalloutNV.exe 1.4.0.525 through MO2.

    python -I tools/pad_robot.py serve
        makes one virtual Xbox 360 pad (vgamepad, ViGEmBus) and keeps it until `quit` or the process ends; every
        other command that presses talks to it on 127.0.0.1:47833. Made before MO2 starts, kept to the series' end.
    python -I tools/pad_robot.py quit
    python -I tools/pad_robot.py padcheck
        item 2: XInput shows the script's pad as the only one; tools/pad_watch.py rest at rest; a held X read as
        button 16384 (the probe's `sq`).
    python -I tools/pad_robot.py start --state S-c --n 1 [--press 3.5] [--shots]
        one start (Part 1j item 3) into reference\...\auto\<state>\<nn>\ and one row of auto\starts.csv.
    python -I tools/pad_robot.py series --state S-c [--from 1] [--to 9] [--shots]
        the state's starts in turn, press times 3.5, 7.0, 12.0 by the start's number (1, 4, 7 at 3.5 ...); a void
        start is made again (three in a row stop the series); stops on Part 2's technical stops.
    python -I tools/pad_robot.py read <console text> [--press 3.5]
        the reader alone, on a console text (a start's ConsoleOut.part.txt or a recorded ConsoleOut.leg.txt).
    python -I tools/pad_robot.py diff --start <folder> --at 7.0
    python -I tools/pad_robot.py diff --locked <folder> ... --clean <folder> ...
        item 4's `diff`: for one start, the offsets whose bytes are equal in the snapshots before --at, equal in
        those after it, and not the same on both sides; for two sets, per snapshot time, the offsets equal in all
        locked starts, equal in all clean starts, and not the same in both.
    python -I tools/pad_robot.py series --state K1 [--candidate 2]
    python -I tools/pad_robot.py series --state K2 --from 1 --to 6     then, after the second build, --from 7 --to 9
        the series of D26 (Part 1k item 4): S-full's state with the probe's refresh (build.py --refresh). Before
        each start the installed refresh must be the start's (K1: 12.0 s, no second load; K2: 1.0 s, and in starts
        7 to 9 the second load at 18.0 s; the candidate asked), or the series stops. K1 from the load line: X 0.12 s
        at 3.5, the stick 1.5 s at 6.5, X held 1.5 s at 9.0, the probe's refresh at 12.0, X at 15.0, the stick at
        18.0, X held at 21.0, the end at 24.0; snapshots and maps at 2.5, 11.5, 13.5, 19.5. K2 from each load line:
        the refresh at 1.0, X at 3.5, the stick at 6.5, X held at 9.0, the stick at 12.5, X at 14.5, the end at
        17.5; in starts 7 to 9 the probe loads FinalStart at 18.0 after the first load line (if no second load
        starts within 4 s, a box is taken to ask, as at CONTINUE: the pad's A, at most five times) and the same
        sequence runs from the second load line; snapshots and maps at 0.5, 2.5, 11.5 after each load line. The
        rows go to auto\K1\starts.csv and auto\K2\starts.csv (K1_FIELDS, K2_FIELDS).
    python -I tools/pad_robot.py diff --maps --locked <folder> ... --clean <folder> ...
    python -I tools/pad_robot.py diff --maps --start <folder>
        Part 1k item 2: for two sets, per load, snapshot time and AnimData (3rd, 1st), the keys every clean start's
        map holds and no locked start's, and the reverse; for one start, the keys gone and new between its
        snapshot times in turn (before and after the refresh). A map whose walk was not whole is left out.
    python -I tools/pad_robot.py refkeys
        Part 1l item 4: auto\ref_keys_3rd.txt and ref_keys_1st.txt, the keys of K1b 07's maps at 2.5 s (1081, 449).
    python -I tools/pad_robot.py series --state L1
        the series of D27 (Part 1l item 4): S-full's state and marks with the cure's plugin (build.py step cure),
        no refresh. Before each start zMUAnimList.dll (D30's name; MUAnimList.dll before it) must be installed (and
        in no other state; a MUAnimList.dll in the mod stops every state's start) and the reference
        files present. From the load line: X 0.12 s at 3.5, the stick 1.5 s at 6.5, X held 1.5 s at 9.0, the end at
        13.0; snapshots and maps at 2.5 and 11.5. MUAnimList.log is kept with the other logs; the session is the
        state's only with that log of this session. The row (L1_FIELDS, auto\L1\starts.csv): the word as in D25;
        keys3, keys1 and whole (every reference key held, both maps) at 2.5 s, keys3 at 11.5 s; from the plugin's
        log the guard, found, the pass totals, final and its whole, map3 of the first load line and short_as_found
        (found below final), for the player's folder and (suffix 1) the first-person folder.
    python -I tools/pad_robot.py image [--out reference\fnv\probe\mem-trial]
        Part 1m item 2 (D28): one start in the trial's state as it stands, to the main menu and 5 s more, the image
        of FalloutNV.exe copied out with tools/fnv_mem.py dump, then the end and restore of any start (folder
        auto\M1\image\01; the state's lists and snap in auto\M1\image).
    python -I tools/pad_robot.py series --state M1-full --to 6      then (S-0's lists) --state M1-0 --to 6
        the series M1 of D28 (Part 1m item 5): the cure's plugin in mode 3 (the probe), no load and no pad input. A
        start ends when MUAnimList.log holds `done`, or 240 s after the main menu (then "part"), and the game is
        ended by its process ID. Rows (M1_FIELDS) into auto\M1\starts.csv, folders auto\M1\full\NN and auto\M1\0\NN.
        Stops: a guard line not ok, two starts in a row without done, and the technical stops of the series.
    python -I tools/pad_robot.py series --state L2
        the series L2 of D28: L1's schedule, maps and row, with the plugin in mode 2 (the second form) and its
        finalall, pass count and cap (L2_FIELDS, auto\L2\starts.csv).
    python -I tools/pad_robot.py series --state N1 --to 6
    python -I tools/pad_robot.py series --state L3
        the series of D29 (Part 1n item 4): N1 is M1-full's start with the plugin's third form and the fix on
        (bFixEmptyTest=1; N1_FIELDS: M1's row with the fix's state at each of its five moments, the moment and
        seconds of `fix written`, `fix again` lines, the `fix end` word, whether the write lies before the first
        `birth` line, and the `nodes` lines that name a node in the window; auto\N1\starts.csv). L3 is L2's start
        with iMode 1 and the fix on (L3_FIELDS: L2's row with the fix's fields and both lists' totals after the
        load; auto\L3\starts.csv). Before each start the installed ini must hold the state's iMode and
        bFixEmptyTest (every other cure state: 0). A start whose `fix end` is not `written` stops the series.
    python -I tools/pad_robot.py series --state N1-order --to 1
        the order start of D30 (Part 1n item 5b): N1's state with bFixEmptyTest 0, folders and starts.csv under
        auto\N1\order; N1's row; the word that lets the series go on is `fix end off`. The rows of N1, N1-order
        and L3 hold nvse_order: 1 when the start's nvse.log loads zMUAnimList.dll after nvse_stewie_tweaks.dll
        and names no MUAnimList.dll, else 0.

The maps (Part 1k item 2, fact 69): at each snapshot time, for the third-person AnimData (process + 0x1C0) and the
first-person one (player + 0x690), the sequence map at AnimData + 0xDC is walked (NiTPtrMap: + 0x4 bucket count,
+ 0x8 the bucket array, + 0xC item count; an entry is next, key, value) into maps.csv: load, time asked and read,
which AnimData, its address, the map's address, buckets, the map's count, the keys walked, the keys in hex sorted,
and a note when the walk stopped short. The snapshots of Part 1k also hold 0x200 bytes at the first-person AnimData
(snap_<t>_anim1.bin; snap2_... after the second load).

One start (Part 1j item 3): before it no FalloutNV.exe, no ModOrganizer.exe, no DS4Windows.exe, one XInput pad (the
script's), FinalStart's two files set to now, the console text's size and the crash folders written down. MO2 is
started with `-p <trial> moshortcut://:FNV Wild Card` (as tools/fnv_drive.py `start` does, keeping MO2's process
ID). The main menu is taken as up 3 s after the first menu-mode line in the new console text (MENU_MARKS); then the
pad's A every 4 s, at most ten times, until NVCombat.log (new in this session) has "a load starts"; then no input.
The load line is the console's "MUPT load 1" line; the times below count from its own time stamp, so a late write of
the line does not move them (the delay is written down). The pad, from the load line (P = the press time asked):
X 0.12 s at P; the left stick forward 1.5 s at P + 3; X held 1.5 s at H = max(16, P + 5.5); the stick forward
1.5 s at H + 4.5 (3 s after the release); X 0.12 s at H + 6.5; the end 3 s later. Before each pad action the game's
window must be in front. The memory read runs from the load line to the end (item 4). The end: the game ended by
its process ID, MO2 closed by its own, the logs, the new console text, the poll and the snapshots copied, then
`mm_guard.py restore --keep <start>\written` against auto\<state>\snap.

The memory read (item 4), addresses from plugin/src/engine.h alone: the player at [0x011DEA3C], its process at
player + 0x68, in the process the wish for the weapon out (byte 0x134), the weapon out (byte 0x135), the anim action
(int16 0x2EC) and AnimData at 0x1C0; the player's X and Y at + 0x30 and + 0x34. A poll 100 times a second into
poll.csv; snapshots at 2.5, 5.0, 6.4, 8.2, 9.6, 11.5 and 15.0 s of 0x1000 bytes at the player, 0x600 at the process
and 0x200 at AnimData (snap_<t>_<region>.bin, the base addresses in snaps.csv). Only ReadProcessMemory.

The reader (D25 "The tests"): "void" with no "MUPT load 1"; "locked" when `out` does not reach 1 within 3 s of the
first press of X (sq 1); "clean" when it does and the held X brings `out` to 0 within 3 s; "part" anything else;
"nopress" when the trace has no press. Beside it: where the press fell against the 5.7 s and 8.8 s lines of fact 59
(CBD Redux's "Caliber based damage processed", "MU AM balance:"), by the console's own time stamps; whether the
position changed in each push of the stick. In a recorded session (no schedule) the held X is the first press at
least 3 s after the first that lasts 0.5 s or more, and a push is the first `mv` rise after the press it follows.
The console's stamp "[hh:mm:ss.0mmm]" holds milliseconds in four digits (read against the trace's own seconds,
2026-12-14).

PYTHONPATH must hold D:\Projects\universal-modder for the focus fallback and the rehearsal's pictures. Stub test:
tools/test_pad_robot.py. Written 2026-12-14 evening (middle lane); K1, K2 and the maps 2026-12-14 night (Part 1k).
"""
import argparse
import csv
import ctypes
import datetime as dt
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
from ctypes import wintypes as wt
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MO2 = Path(r"C:\Modlists\FNV Wild Card")
TRIAL = "[NoDelete] MU Needs On Trial"
ENTRY = "FNV Wild Card"
AUTO = ROOT / "reference" / "wildcard" / "modern-into-needs-on" / "auto"
NO_WINDOW = 0x08000000
PORT = 47833
AUTH = b"mu-pad-robot"

BTN_A, BTN_X = 0x1000, 0x4000
PRESS_TIMES = (3.5, 7.0, 12.0)
SNAP_TIMES = (2.5, 5.0, 6.4, 8.2, 9.6, 11.5, 15.0)
# the snapshot times each state names (Part 1k item 2), seconds after each load line
STATE_SNAPS = {"S-c": SNAP_TIMES, "S-full": SNAP_TIMES, "S-0": SNAP_TIMES, "K1": (2.5, 11.5, 13.5, 19.5), "K1b": (2.5, 11.5, 13.5, 19.5),
               "K2": (0.5, 2.5, 11.5), "L1": (2.5, 11.5), "L2": (2.5, 11.5), "L3": (2.5, 11.5)}
# anim1: the first-person AnimData (player + 0x690), from Part 1k on; folders of D25 have no such file
SNAP_SIZES = (("player", 0x1000), ("proc", 0x600), ("anim", 0x200), ("anim1", 0x200))

# plugin/src/engine.h
PLAYER_PTR = 0x011DEA3C
ACTOR_PROCESS = 0x68
REF_POS = 0x30
PROC_WANT_OUT = 0x134
PROC_OUT = 0x135
PROC_ANIM_ACTION = 0x2EC
PROC_ANIM_DATA = 0x1C0
# fact 68 and 69 (JIP LN's headers): the first-person AnimData, the sequence map in an AnimData, NiTPtrMap's fields
PLAYER_ANIM_1ST = 0x690
ANIM_SEQ_MAP = 0xDC
MAP_BUCKETS, MAP_ARRAY, MAP_COUNT = 0x04, 0x08, 0x0C
MAP_MAX_BUCKETS, MAP_MAX_KEYS = 0x10000, 4096
# the refresh's runner file in the installed mod (fixes/modern-settings/build.py --refresh, Part 1k item 3)
RF_RUNNER = MO2 / "mods" / "[NoDelete] MU Modern Settings" / "NVSE" / "plugins" / "scripts" / "gr_MUProbeRefresh.txt"
# the cure's plugin in the installed mod (build.py step cure, Part 1l item 3) and L1's reference keys (item 4)
# D30 (Part 1n item 5a): the DLL is zMUAnimList.dll, so it loads after nvse_stewie_tweaks.dll; the INI keeps its own
# name (the plugin opens it by a fixed name), so it is named here by itself and not from the DLL's path
CURE_DLL = MO2 / "mods" / "[NoDelete] MU Modern Settings" / "NVSE" / "Plugins" / "zMUAnimList.dll"
CURE_INI = CURE_DLL.parent / "MUAnimList.ini"
# the DLL's name before D30: left in $X it loads beside CURE_DLL, so no start begins while it stands there
CURE_OLD = CURE_DLL.parent / "MUAnimList.dll"
STEWIE_DLL = "nvse_stewie_tweaks.dll"
REF_KEYS = {"3rd": AUTO / "ref_keys_3rd.txt", "1st": AUTO / "ref_keys_1st.txt"}
REF_FROM = ("K1b", "07", 2.5)   # D27: the whole map, 1081 third-person keys and 449 first-person keys at 2.5 s

LOGS = ["nvse.log", "falloutnv_error.log", "CrashLogger.log", "ImprovedConsole.log", "JohnnyGuitarNVSE.log",
        "jip_ln_nvse.log", "ShowOffNVSE.log", "FalloutNV_d3d9.log", "NVCombat.log", "MUAnimList.log"]
MENU_MARKS = ("MUPR trace on", "Another Millenia startup finished", "MAPMOCallbackMenuMode")
CBD_MARK = "Caliber based damage processed"
AM_MARK = "MU AM balance:"
# what the session must show for each state (Part 2, "The series by script"); K1 and K2 are S-full's state with
# the refresh (Part 2, "The series of D26")
STATE_DLL = {"S-c": False, "S-full": True, "S-0": True, "K1": True, "K1b": True, "K2": True, "L1": True,
             "M1-full": True, "M1-0": True, "L2": True, "M1-img": True, "M2": True, "N1": True, "L3": True,
             "N1-order": True}
STATE_BTN = {"S-c": {1036}, "S-full": {9996, 9984}, "S-0": None, "K1": {9996, 9984}, "K1b": {9996, 9984}, "K2": {9996, 9984},
             "L1": {9996, 9984}, "L2": {9996, 9984}, "M1-full": None, "M1-0": None, "M1-img": None, "M2": None,
             "N1": None, "L3": {9996, 9984}, "N1-order": None}
# D28 (Part 1m items 2 and 5): M1's two states end at the main menu (no load, no pad); M1-img is item 2's one start
# for the trial's image. The cure's plugin is installed in these states and L1 and L2 only, with the iMode given
# (None: any). The folders: auto\M1\full, auto\M1\0, auto\M1\image; the others auto\<state>.
# D29 (Part 1n item 4): N1 is M1-full's state with the fix (bFixEmptyTest=1), L3 is L2's with iMode 1 and the fix.
# D30 (Part 1n item 5a): N1-order, the order start, is N1's state with bFixEmptyTest 0 (folders auto\N1\order).
M1_STATES = ("M1-full", "M1-0", "M2", "N1", "N1-order")
# M2 (an extra series after M1, 2026-12-15): M1-full's state with Stewie's bInlineVanillaFunctions=0 through a copy of
# its INI in $X; the guard is expected not to match (the engine's own code stands there), so the plugin makes no call
# and the watch thread's birth lines are the answer
GUARD_OPTIONAL = ("M2",)
MENU_STATES = M1_STATES + ("M1-img",)
CURE_STATES = {"L1": None, "L2": 2, "M1-full": 3, "M1-0": 3, "M2": 3, "N1": 3, "L3": 1, "N1-order": 3}
# the plugin's bFixEmptyTest each cure state needs (D29); every other cure state needs 0 (a missing key reads 0)
CURE_FIX = {"N1": 1, "L3": 1}
SERIES_STATES = sorted(s for s in STATE_DLL if s != "M1-img")   # M1-img is `image`'s alone
LIKE_L1 = ("L1", "L2", "L3")
STATE_DIR = {"M1-full": "M1/full", "M1-0": "M1/0", "M1-img": "M1/image", "N1-order": "N1/order"}
M1_LIMIT = 240.0     # a start of M1 ends at `done` or this many seconds after the main menu
M1_PASSES = 30       # the probe's calls before the cure
IMG_WAIT = 5.0       # item 2: the image is taken this long after the main menu
IMG_DIR = ROOT / "reference" / "fnv" / "probe" / "mem-trial"


def sdir(state: str) -> Path:
    return AUTO / STATE_DIR.get(state, state)
# K1b: K1 once more with fact 69's second candidate (D26's second row of K1), its own folder
K_STATES = ("K1", "K1b", "K2")
K1_LIKE = ("K1", "K1b")
STATE_CANDIDATE = {"K1": 1, "K1b": 2}

FIELDS = ["state", "n", "try", "when", "press_asked", "press_made", "fell", "press_after_cbd", "press_after_am",
          "out_within_3s", "push1_moved", "out_after_hold", "push2_moved", "out_after_last", "word",
          "wish_after_press", "btn", "controller", "dll", "state_ok", "line_delay", "note"]
# K1's row (Part 1k item 4): the first word as in D25; the refresh line's time after the load line; out after the
# press at 15.0; the move in the push at 18.0; the second word
K1_FIELDS = ["state", "n", "try", "when", "candidate", "press_made", "out_within_3s", "push1_moved", "out_after_hold",
             "word", "refresh_t", "press2_made", "out2", "push3_moved", "word2", "wish_after_press", "wish_after_press2",
             "btn", "controller", "dll", "state_ok", "line_delay", "note"]
# K2's row: for each load its word and its refresh line's time, and what the word rests on
K2_FIELDS = ["state", "n", "try", "when", "candidate", "loads", "reload_t"] + \
    [f"{f}_{k}" for k in (1, 2) for f in ("word", "refresh_t", "press_made", "out_within_3s", "push1_moved",
                                          "out_after_hold", "push2_moved", "out_after_last")] + \
    ["btn", "controller", "dll", "state_ok", "line_delay", "note"]
# L1's row (Part 1l item 4): the word as in D25; the maps at 2.5 s against the reference (keys3, keys1, whole) and
# keys3 at 11.5 s; from MUAnimList.log the guard, the totals as found, the passes' totals, the final totals and their
# whole, map3 of the first load line, short_as_found (found below final) for each folder
L1_FIELDS = ["state", "n", "try", "when", "press_made", "out_within_3s", "push1_moved", "out_after_hold", "word",
             "keys3", "keys1", "whole", "keys3_11", "guard", "found3", "passes3", "final3", "final_whole3",
             "short_as_found", "found1", "passes1", "final1", "final_whole1", "short1", "map3", "plugin",
             "wish_after_press", "btn", "controller", "dll", "state_ok", "line_delay", "note"]
# L2's row (Part 1m item 5): L1's, with the second form's finalall, the count of passes, the cap and whether the cure
# ended at it, and the entry count at the main menu in place of the first form's whole of each folder
L2_FIELDS = [f for f in L1_FIELDS if f not in ("final_whole3", "final_whole1")]
L2_FIELDS[L2_FIELDS.index("map3"):L2_FIELDS.index("map3")] = ["pass_count", "max_passes", "at_cap", "finalall",
                                                              "entries"]
# M1's row (Part 1m item 5): the counts of dup, canary, walkshort and passshort lines; for the two main folders (3 the
# player's, 1 the first person) the birth time and total, the total at init and as found, how many of the probe's 30
# passes were below best; the entry count at the main menu; finalall; the seconds from the main menu to done
M1_FIELDS = ["state", "n", "try", "when", "word", "guard", "dup", "canary", "walkshort", "passshort",
             "birth3_t", "birth3", "init3", "found3", "below3", "birth1_t", "birth1", "init1", "found1", "below1",
             "entries", "finalall", "done_s", "walks", "passes", "walkempty", "walkwindow", "heap_hi", "heap_window",
             "plugin", "dll", "state_ok", "note"]
# the fix's fields (D29, Part 1n item 4): the state at each of the five moments, the moment and seconds of `fix
# written`, the count of `fix again` lines, the `fix end` word, whether `fix written` lies before the first `birth` line
# in the log (1, 0; "" without either)
FIX_MOMENTS = ("load", "postload", "postpostload", "deferredinit", "menu")
FIX_FIELDS = [f"fix_{m}" for m in FIX_MOMENTS] + ["fix_written_at", "fix_written_s", "fix_again", "fix_end",
                                                    "fix_before_birth"]
# N1's row: M1's, with the fix's fields, nvse_order (D30: 1 when the start's nvse.log loads zMUAnimList.dll after
# nvse_stewie_tweaks.dll and names no MUAnimList.dll, else 0) and the `nodes` lines that name a node in the window
# (nan above 0), with the lowest `lo` of those lines. N1-order's row is N1's.
N1_FIELDS = M1_FIELDS[:M1_FIELDS.index("plugin")] + FIX_FIELDS + ["nvse_order", "nodes_window", "window_lo"] + \
    M1_FIELDS[M1_FIELDS.index("plugin"):]
# L3's row: L2's, with the fix's fields, nvse_order and both lists' totals after the first load (the `load 1` lines)
L3_FIELDS = L2_FIELDS[:L2_FIELDS.index("plugin")] + FIX_FIELDS + ["nvse_order", "load3", "load1"] + \
    L2_FIELDS[L2_FIELDS.index("plugin"):]
FIX_STATES = ("N1", "L3", "N1-order")
# the `fix end` word that lets a series of the state go on (D29; D30: the order start writes nothing)
FIX_END_GO = {"N1": "written", "L3": "written", "N1-order": "off"}
STATE_FIELDS = {"K1": K1_FIELDS, "K1b": K1_FIELDS, "K2": K2_FIELDS, "L1": L1_FIELDS, "L2": L2_FIELDS,
                "M1-full": M1_FIELDS, "M1-0": M1_FIELDS, "M2": M1_FIELDS, "N1": N1_FIELDS, "L3": L3_FIELDS,
                "N1-order": N1_FIELDS}
MOVED = 100   # game units in a 1.5 s push that count as "a move" (D25: 389 to 407 moving, 0 standing)


# ----------------------------------------------------------------------------------------------- the reader

STAMP = re.compile(r"^\[(\d\d):(\d\d):(\d\d)\.(\d{4})\] ?(.*)$")


def parse_console(text: str) -> list[tuple[float, str]]:
    """[(seconds of the day, the line's text)] for every stamped line; a day is added after midnight."""
    out, add, prev = [], 0.0, None
    for raw in text.splitlines():
        m = STAMP.match(raw)
        if not m:
            continue
        h, mi, s, ms, body = m.groups()
        sec = int(h) * 3600 + int(mi) * 60 + int(s) + int(ms) / 1000.0
        if prev is not None and sec + add < prev - 43200:
            add += 86400.0
        prev = sec + add
        out.append((sec + add, body))
    return out


def fields(body: str) -> dict:
    tok = body.split()
    return {tok[i]: tok[i + 1] for i in range(len(tok) - 1) if not re.fullmatch(r"-?[\d.]+", tok[i])}


def trace_lines(lines, load_idx, load=1):
    """[(t, stamp, fields)] of the trace lines after the load line of load `load`, up to the next load line."""
    out = []
    for stamp, body in lines[load_idx + 1:]:
        if body.startswith("MUPT load"):
            if not body.startswith(f"MUPT load {load} "):
                break
            continue
        m = re.match(r"MUPT (-?\d+\.\d+) ", body)
        if m:
            f = fields(body)
            out.append((float(m.group(1)), stamp, {k: int(float(v)) if re.fullmatch(r"-?\d+(\.\d+)?", v) else v
                                                    for k, v in f.items()}))
    return out


def presses(tr):
    """[(t_on, t_off or None, stamp_on)] of X (sq) from the trace."""
    out, on = [], None
    for t, stamp, f in tr:
        sq = f.get("sq", 0)
        if sq and on is None:
            on = (t, stamp)
        elif not sq and on is not None:
            out.append((on[0], t, on[1]))
            on = None
    if on is not None:
        out.append((on[0], None, on[1]))
    return out


def value_at(tr, t, key):
    """The field's value in the last trace line at or before t."""
    v = None
    for tt, _s, f in tr:
        if tt > t + 1e-9:
            break
        v = f.get(key)
    return v


def pos_at(tr, t):
    x, y = value_at(tr, t, "x"), value_at(tr, t, "y")
    return None if x is None or y is None else (x, y)


def moved(a, b):
    return None if a is None or b is None else round(math.hypot(b[0] - a[0], b[1] - a[1]))


def mv_push(tr, after):
    """A push in a recorded session: the first `mv` rise after `after`, to the next line with mv 0."""
    prev = value_at(tr, after, "mv") or 0
    start = None
    for t, _s, f in tr:
        if t <= after:
            continue
        mv = f.get("mv", 0)
        if start is None and mv and not prev:
            start = t
        elif start is not None and not mv:
            return start, t
        prev = mv
    return (start, start + 1.5) if start is not None else None


def load_index(lines, k=1):
    """The index of load k's line ("MUPT load <k> ... fp ...") in parse_console's lines, or None."""
    return next((i for i, (_s, b) in enumerate(lines) if b.startswith(f"MUPT load {k} ") and " fp " in b), None)


def refresh_time(lines, k=1):
    """Seconds from load k's line to the probe's "MUPR refresh <k> " line (console stamps), or None."""
    i = load_index(lines, k)
    if i is None:
        return None
    s = next((s for s, b in lines[i:] if b.startswith(f"MUPR refresh {k} ")), None)
    return None if s is None else round(s - lines[i][0], 2)


def read_session(text: str, sched: dict | None = None, poll: list | None = None, load_no: int = 1) -> dict:
    """The row's fields from a session's console text. sched (a start of the script): press, hold, last and the two
    pushes as (start, seconds), all from the load line. poll: the memory read's rows (t, wish, out, act, x, y), t
    from the first load line. load_no: the load read (its trace's seconds count from its own line; the poll's are
    moved by the two lines' distance)."""
    lines = parse_console(text)
    r = {k: "" for k in FIELDS}
    load = load_index(lines, load_no)
    if load is None:
        r["word"] = "void"
        return r
    t0 = lines[load][0]
    if poll and load_no != 1:
        first = load_index(lines, 1)
        shift = t0 - lines[first][0] if first is not None else 0.0
        poll = [(row[0] - shift,) + tuple(row[1:]) for row in poll]
    lf = fields(lines[load][1])
    r["btn"], r["controller"] = lf.get("btn", ""), lf.get("controller", "")
    nxt = next((i for i in range(load + 1, len(lines)) if lines[i][1].startswith("MUPT load ")
                and not lines[i][1].startswith(f"MUPT load {load_no} ")), len(lines))
    cbd = next((s for s, b in lines[load:nxt] if b.startswith(CBD_MARK)), None)
    am = next((s for s, b in lines[load:nxt] if b.startswith(AM_MARK)), None)
    r["_cbd"] = None if cbd is None else round(cbd - t0, 2)
    r["_am"] = None if am is None else round(am - t0, 2)
    tr = trace_lines(lines, load, load_no)
    pr = presses(tr)
    first = pr[0] if pr else None
    if sched and pr:
        first = next((p for p in pr if p[0] >= sched["press"] - 1.5), pr[0])
    if first is None:
        r["word"] = "nopress"
        return r
    p, p_stamp = first[0], first[2]
    r["press_made"] = f"{p:.2f}"
    b = value_at(tr, p, "btn")   # "btn after the load line": the value at the first press (P3: 1036 at load, 1548 on)
    if b is not None:
        r["btn"] = str(b)
    if sched:
        r["press_asked"] = f"{sched['press']:.1f}"
    if cbd is not None:
        r["press_after_cbd"] = f"{p_stamp - cbd:+.2f}"
    if am is not None:
        r["press_after_am"] = f"{p_stamp - am:+.2f}"
    if cbd is None or am is None:
        r["fell"] = "no " + ("CBD" if cbd is None else "AM") + " line"
    else:
        r["fell"] = "before both" if p_stamp < cbd else "between" if p_stamp < am else "after both"
    out1 = next((t for t, _s, f in tr if p <= t <= p + 3.0 and f.get("out") == 1), None)
    r["out_within_3s"] = "" if out1 is None else f"{out1 - p:.2f}"
    # the first push, the held X, the second push, the last X
    if sched:
        push1 = (sched["push1"][0], sched["push1"][0] + sched["push1"][1])
        hold = next((q for q in pr if q[0] >= sched["hold"] - 1.0), None)
        # L1's schedule (D27) ends with the held X: no second push and no last press
        push2 = None if sched.get("push2") is None else (sched["push2"][0], sched["push2"][0] + sched["push2"][1])
        last = None if sched.get("last") is None else next((q for q in pr if q[0] >= sched["last"] - 1.0), None)
    else:
        push1 = mv_push(tr, p)
        hold = next((q for q in pr if q[0] >= p + 3.0 and q[1] is not None and q[1] - q[0] >= 0.5), None) \
            or next((q for q in pr if q[0] >= p + 3.0), None)
        push2 = mv_push(tr, hold[0]) if hold else None
        last = None

    def push_moved(w):
        if w is None:
            return ""
        if poll:
            a = next(((row[4], row[5]) for row in poll if row[0] >= w[0]), None)
            b = next(((row[4], row[5]) for row in poll if row[0] >= w[1] + 0.3), None) or \
                ((poll[-1][4], poll[-1][5]) if poll else None)
            d = moved(a, b)
        else:
            d = moved(pos_at(tr, w[0]), pos_at(tr, w[1] + 0.3))
        return "" if d is None else str(d)

    r["push1_moved"] = push_moved(push1)
    r["push2_moved"] = push_moved(push2)
    hold_zero = False
    if hold:
        h = hold[0]
        v = value_at(tr, h + 3.0, "out")
        r["out_after_hold"] = "" if v is None else str(v)
        hold_zero = any(f.get("out") == 0 for t, _s, f in tr if h <= t <= h + 3.0)
        r["_hold"] = round(h, 2)
    if last:
        v = value_at(tr, last[0] + 3.0, "out")
        r["out_after_last"] = "" if v is None else str(v)
    if poll:
        w = [row[1] for row in poll if p <= row[0] <= p + 3.0]
        r["wish_after_press"] = "" if not w else f"max {max(w)} end {w[-1]}"
    if out1 is None:
        r["word"] = "locked"
    elif hold and hold_zero:
        r["word"] = "clean"
    else:
        r["word"] = "part"
    return r


def schedule(press: float) -> dict:
    hold = max(16.0, press + 5.5)
    return {"press": press, "push1": (press + 3.0, 1.5), "hold": hold, "push2": (hold + 4.5, 1.5),
            "last": hold + 6.5, "end": hold + 9.5}


def press_for(n: int, state: str = "S-c") -> float:
    return 3.5 if state in K_STATES or state in LIKE_L1 or state in MENU_STATES else PRESS_TIMES[(n - 1) % 3]


# Part 1k item 4: the pad's acts from each load line (seconds, name, pad op, its arguments) and the end
STICK = (0, 32767)
K1_ACTS = [(3.5, "X", "button", (BTN_X, 0.12)), (6.5, "stick 1", "stick", STICK + (1.5,)),
           (9.0, "X held", "button", (BTN_X, 1.5)), (15.0, "X 2", "button", (BTN_X, 0.12)),
           (18.0, "stick 2", "stick", STICK + (1.5,)), (21.0, "X held 2", "button", (BTN_X, 1.5))]
K2_ACTS = [(3.5, "X", "button", (BTN_X, 0.12)), (6.5, "stick 1", "stick", STICK + (1.5,)),
           (9.0, "X held", "button", (BTN_X, 1.5)), (12.5, "stick 2", "stick", STICK + (1.5,)),
           (14.5, "X last", "button", (BTN_X, 0.12))]
# the same acts as read_session's schedule: K1's "push2" is the push at 18.0 and its "last" the press at 15.0
K1_SCHED = {"press": 3.5, "push1": (6.5, 1.5), "hold": 9.0, "push2": (18.0, 1.5), "last": 15.0, "end": 24.0}
K2_SCHED = {"press": 3.5, "push1": (6.5, 1.5), "hold": 9.0, "push2": (12.5, 1.5), "last": 14.5, "end": 17.5}
K2_RELOAD = 18.0     # the probe's second load, after the first load line, in K2's starts 7 to 9
K2_RELOAD_FROM = 7
# D27 (Part 1l item 4): L1, S-full's state with the cure's plugin (build.py step cure). From the load line: X 0.12 s
# at 3.5, the stick 1.5 s at 6.5, X held 1.5 s at 9.0 (the held X read to 12.0), the end at 13.0
L1_ACTS = [(3.5, "X", "button", (BTN_X, 0.12)), (6.5, "stick 1", "stick", STICK + (1.5,)),
           (9.0, "X held", "button", (BTN_X, 1.5))]
L1_SCHED = {"press": 3.5, "push1": (6.5, 1.5), "hold": 9.0, "push2": None, "last": None, "end": 13.0}


def acts_for(state: str, press: float) -> tuple[list, float, dict]:
    """(acts, end, the reader's schedule) for one load of the state."""
    if state in K1_LIKE:
        return K1_ACTS, K1_SCHED["end"], K1_SCHED
    if state in LIKE_L1:
        return L1_ACTS, L1_SCHED["end"], L1_SCHED
    if state in MENU_STATES:
        return [], 0.0, {}
    if state == "K2":
        return K2_ACTS, K2_SCHED["end"], K2_SCHED
    s = schedule(press)
    return ([(s["press"], "X", "button", (BTN_X, 0.12)), (s["push1"][0], "stick 1", "stick", STICK + (s["push1"][1],)),
             (s["hold"], "X held", "button", (BTN_X, 1.5)), (s["push2"][0], "stick 2", "stick",
                                                              STICK + (s["push2"][1],)),
             (s["last"], "X last", "button", (BTN_X, 0.12))], s["end"], s)


def wants_reload(state: str, n: int) -> bool:
    return state == "K2" and n >= K2_RELOAD_FROM


def refresh_wanted(state: str, n: int) -> tuple[float, float] | None:
    """(refresh, reload) seconds the installed probe must carry for this start (Part 1k item 5), None: no refresh."""
    if state in K1_LIKE:
        return (12.0, 0.0)
    if state == "K2":
        return (1.0, K2_RELOAD if wants_reload(state, n) else 0.0)
    return None


def installed_refresh(path: Path = RF_RUNNER) -> dict | None:
    """The values of the installed refresh runner (build.py's RF_VARS lines), None when it is not installed."""
    if not path.exists():
        return None
    raw = path.read_bytes()
    out = {}
    for name, var in (("refresh", "*_MUPR_RfAt"), ("reload", "*_MUPR_RlAt"), ("candidate", "*_MUPR_RfCand")):
        hits = re.findall(rb'^Player\.AuxVarSetFlt "' + re.escape(var.encode()) + rb'" (-?[\d.]+)\r?$', raw, re.M)
        out[name] = float(hits[0]) if len(hits) == 1 else None
    return out


def word2_k1(word: str, out2: float | None, moved_after: int | None) -> str:
    """K1's second word (Part 1k item 4)."""
    if word == "locked":
        if out2 is None:
            return "not cured"
        return "cured" if moved_after is not None and moved_after >= MOVED else "part"
    if word == "clean":
        return "still clean" if out2 is not None else "harmed"
    return "part"


def read_k1(text: str, poll: list | None = None) -> dict:
    """K1's row fields from a session's console text (and the poll, for the moves and the wish)."""
    r = read_session(text, K1_SCHED, poll)
    row = {k: "" for k in K1_FIELDS}
    for k in ("press_made", "out_within_3s", "push1_moved", "out_after_hold", "word", "wish_after_press", "btn",
              "controller"):
        row[k] = r.get(k, "")
    if r["word"] in ("void", "nopress"):
        return row
    lines = parse_console(text)
    i = load_index(lines, 1)
    rt = refresh_time(lines, 1)
    row["refresh_t"] = "" if rt is None else f"{rt:.2f}"
    tr = trace_lines(lines, i, 1)
    p2 = next((q for q in presses(tr) if 14.0 <= q[0] < 20.0), None)
    if p2 is None:
        row["word2"] = "nopress"
        return row
    row["press2_made"] = f"{p2[0]:.2f}"
    o2 = next((t for t, _s, f in tr if p2[0] <= t <= p2[0] + 3.0 and f.get("out") == 1), None)
    row["out2"] = "" if o2 is None else f"{o2 - p2[0]:.2f}"
    row["push3_moved"] = r.get("push2_moved", "")
    mv = int(row["push3_moved"]) if str(row["push3_moved"]).lstrip("-").isdigit() else None
    if poll:
        w = [rw[1] for rw in poll if p2[0] <= rw[0] <= p2[0] + 3.0]
        row["wish_after_press2"] = "" if not w else f"max {max(w)} end {w[-1]}"
    row["word2"] = word2_k1(row["word"], None if o2 is None else o2 - p2[0], mv)
    return row


def read_k2(text: str, poll: list | None = None) -> dict:
    """K2's row fields: for each load (one, or two in starts 7 to 9) its word and its refresh line's time."""
    row = {k: "" for k in K2_FIELDS}
    lines = parse_console(text)
    idx = {k: load_index(lines, k) for k in (1, 2, 3)}
    row["loads"] = sum(1 for v in idx.values() if v is not None)
    if idx[1] is not None and idx[2] is not None:
        row["reload_t"] = f"{lines[idx[2]][0] - lines[idx[1]][0]:.2f}"
    for k in (1, 2):
        if idx[k] is None:
            if k == 1:
                row["word_1"] = "void"
            continue
        r = read_session(text, K2_SCHED, poll, load_no=k)
        rt = refresh_time(lines, k)
        row[f"refresh_t_{k}"] = "" if rt is None else f"{rt:.2f}"
        for f in ("word", "press_made", "out_within_3s", "push1_moved", "out_after_hold", "push2_moved",
                  "out_after_last"):
            row[f"{f}_{k}"] = r.get(f, "")
        if k == 1:
            row["btn"], row["controller"] = r.get("btn", ""), r.get("controller", "")
    return row


def folder_of(key: str) -> str | None:
    """"3" for the player's folder (Characters\\_Male\\IdleAnims), "1" for the first-person one, else None (the
    second form writes every entry, Locomotion's of the same folders among them, so the key must match whole)."""
    k = key.lower()
    return "3" if k == "characters\\_male\\idleanims" else "1" if k == "characters\\_1stperson\\idleanims" else None


def read_animlist(text: str | None) -> dict:
    """L1's fields from MUAnimList.log (the plugin of D27; its line kinds in plugin/src/animlist.cpp). plugin: "none"
    without a start line, "off" in mode 0, else "mode <m>"; guard: "ok", the bytes found, or ""; passes: the pass
    totals in turn; short_as_found / short1: 1 when found is below final, 0 when not, "" without both."""
    r = {k: "" for k in ("plugin", "guard", "found3", "passes3", "final3", "final_whole3", "short_as_found", "found1",
                         "passes1", "final1", "final_whole1", "short1", "map3")}
    if not text or not any(ln.startswith("start MUAnimList") for ln in text.splitlines()):
        r["plugin"] = "none"
        return r
    passes: dict[str, list[str]] = {"3": [], "1": []}
    for ln in text.splitlines():
        tok = ln.split()
        if not tok:
            continue
        kind = tok[0]
        if kind == "start":
            m = re.search(r"mode (\d)", ln)
            r["plugin"] = "off" if m and m.group(1) == "0" else f"mode {m.group(1)}" if m else "start"
        elif kind == "guard":
            r["guard"] = "ok" if tok[1:] == ["ok"] else " ".join(tok[1:])
        elif kind == "found" and len(tok) >= 3 and folder_of(tok[1]):
            r[f"found{folder_of(tok[1])}"] = tok[2]
        elif kind == "pass" and len(tok) >= 4 and folder_of(tok[2]):
            passes[folder_of(tok[2])].append(tok[3])
        elif kind == "final" and len(tok) >= 4 and folder_of(tok[1]):
            f = folder_of(tok[1])
            r[f"final{f}"], r[f"final_whole{f}"] = tok[2], tok[3]
        elif kind == "load" and len(tok) >= 6 and tok[1] == "1" and folder_of(tok[2]) == "3" and tok[4] == "map3":
            r["map3"] = tok[5]
    r["passes3"], r["passes1"] = " ".join(passes["3"]), " ".join(passes["1"])
    for f, key in (("3", "short_as_found"), ("1", "short1")):
        a, b = r[f"found{f}"], r[f"final{f}"]
        if re.fullmatch(r"-?\d+", a) and re.fullmatch(r"-?\d+", b):
            r[key] = "1" if int(a) < int(b) else "0"
    r.update(read_animlist2(text))
    return r


ENTRY_LINE = re.compile(r"^entry (init|menu|load \d+) (.+) (-?\d+)$")


def read_animlist2(text: str) -> dict:
    """The second form's fields (D28; plugin/src/animlist.cpp, version 2): pass_count (the calls, by `time` lines),
    max_passes (the start line's), at_cap (1 when the cure's passes reached it), finalall's whole, the entry count at
    the main menu."""
    r = {"pass_count": "", "max_passes": "", "at_cap": "", "finalall": "", "entries": ""}
    lines = text.splitlines()
    m = next((re.search(r"max passes (\d+)", ln) for ln in lines if ln.startswith("start MUAnimList")), None)
    if m:
        r["max_passes"] = m.group(1)
    times = sum(1 for ln in lines if ln.startswith("time "))
    r["pass_count"] = times if any(ln.startswith("start MUAnimList") for ln in lines) else ""
    for ln in lines:
        tok = ln.split()
        if tok[:1] == ["finalall"] and len(tok) >= 3:
            r["finalall"] = tok[2]
        elif tok[:2] == ["entries", "menu"] and len(tok) >= 3:
            r["entries"] = tok[2]
    mode3 = any(re.search(r"mode 3", ln) for ln in lines if ln.startswith("start MUAnimList"))
    cure = times - (M1_PASSES if mode3 else 0)
    if r["max_passes"] and times:
        r["at_cap"] = int(cure >= int(r["max_passes"]))
    return r


def read_m1(text: str | None, done_s: float | None = None) -> dict:
    """M1's row fields from MUAnimList.log (Part 1m item 5). word: "done" when the log holds `done`, else "part";
    "" without the plugin's start line. guard: "ok" when every guard line is ok, else the first that is not."""
    row = {k: "" for k in M1_FIELDS}
    if not text or not any(ln.startswith("start MUAnimList") for ln in text.splitlines()):
        row["plugin"] = "none"
        return row
    counts = {"dup": 0, "canary": 0, "walkshort": 0, "passshort": 0, "walkempty": 0, "walkwindow": 0}
    heap_hi, heap_window = "", 0
    below = {"3": 0, "1": 0}
    guards = []
    walks = 0
    for ln in text.splitlines():
        tok = ln.split()
        if not tok:
            continue
        kind = tok[0]
        if kind == "start":
            m = re.search(r"mode (\d)", ln)
            row["plugin"] = "off" if m and m.group(1) == "0" else f"mode {m.group(1)}" if m else "start"
        elif kind == "guard":
            guards.append("ok" if tok[1:] == ["ok"] else " ".join(tok[1:]))
        elif kind in counts:
            counts[kind] += 1
            if kind == "passshort" and len(tok) >= 5:
                m = re.fullmatch(r"passshort (\d+) (.+) (-?\d+) (-?\d+)", ln)
                f = folder_of(m.group(2)) if m else None
                if f and int(m.group(1)) <= M1_PASSES:
                    below[f] += 1
        elif kind == "walk":
            walks += 1
        elif kind == "heapblocks" and len(tok) >= 9:
            heap_hi = max(heap_hi, tok[6]) if heap_hi else tok[6]
            heap_window += int(tok[8])
        elif kind in ("birth",) and len(tok) >= 4 and folder_of(tok[1]):
            f = folder_of(tok[1])
            if not row[f"birth{f}_t"]:
                row[f"birth{f}_t"], row[f"birth{f}"] = tok[2], tok[3]
        elif kind == "entry":
            m = ENTRY_LINE.match(ln)
            if m and m.group(1) == "init" and folder_of(m.group(2)):
                row[f"init{folder_of(m.group(2))}"] = m.group(3)
        elif kind == "found" and len(tok) >= 3 and folder_of(tok[1]):
            row[f"found{folder_of(tok[1])}"] = tok[2]
        elif kind == "entries" and tok[1:2] == ["menu"] and len(tok) >= 3:
            row["entries"] = tok[2]
        elif kind == "finalall" and len(tok) >= 3:
            row["finalall"] = tok[2]
        elif ln.strip() == "done":
            row["word"] = "done"
    row.update(counts)
    row["below3"], row["below1"] = below["3"], below["1"]
    row["guard"] = next((g for g in guards if g != "ok"), "ok" if guards else "")
    row["walks"] = walks
    row["heap_hi"], row["heap_window"] = heap_hi, heap_window
    row["passes"] = sum(1 for ln in text.splitlines() if ln.startswith("time "))
    row["word"] = row["word"] or "part"
    row["done_s"] = "" if done_s is None else f"{done_s:.1f}"
    return row


def read_l2(text: str, poll: list | None = None, maps: list[dict] | None = None, animlog: str | None = None,
            ref: dict[str, set[int]] | None = None) -> dict:
    """L2's row fields: L1's (the word, the maps, the plugin's log) with the second form's fields."""
    r = read_l1(text, poll, maps, animlog, ref)
    row = {k: r.get(k, "") for k in L2_FIELDS}
    return row


def read_fix(text: str | None) -> dict:
    """The fix's fields from MUAnimList.log (the third form, D29; its `fix` lines in plugin/src/animlist.cpp), with
    nodes_window and window_lo (the `nodes` lines whose nan count is above 0) and load3, load1 (the `load 1` lines)."""
    r: dict = {k: "" for k in FIX_FIELDS + ["nodes_window", "window_lo", "load3", "load1"]}
    if not text:
        return r
    again, written_i, birth_i, nodes_w, lo = 0, None, None, 0, None
    for i, ln in enumerate(text.splitlines()):
        tok = ln.split()
        if not tok:
            continue
        if tok[0] == "fix" and len(tok) >= 3:
            if tok[1] in FIX_MOMENTS and len(tok) >= 4:
                r[f"fix_{tok[1]}"] = tok[3]
            elif tok[1] == "written" and len(tok) >= 4:
                if written_i is None:
                    written_i = i
                    r["fix_written_at"], r["fix_written_s"] = tok[2], tok[3]
            elif tok[1] == "again":
                again += 1
            elif tok[1] == "end":
                r["fix_end"] = " ".join(tok[2:])
        elif tok[0] == "birth" and birth_i is None:
            birth_i = i
        elif tok[0] == "nodes":
            m = re.search(r" lo ([0-9A-Fa-f]{8}) hi [0-9A-Fa-f]{8} nan (\d+)", ln)
            if m and int(m.group(2)) > 0:
                nodes_w += 1
                a = int(m.group(1), 16)
                lo = a if lo is None else min(lo, a)
        elif tok[0] == "load" and len(tok) >= 6 and tok[1] == "1" and tok[-2] == "map3":
            f = folder_of(" ".join(tok[2:-3]))
            if f:
                r[f"load{f}"] = tok[-3]
    r["fix_again"] = again
    if written_i is not None and birth_i is not None:
        r["fix_before_birth"] = int(written_i < birth_i)
    r["nodes_window"] = nodes_w
    r["window_lo"] = "" if lo is None else f"{lo:08X}"
    return r


def nvse_loaded(nvse: str | None) -> list[str]:
    """The file names (lower case) of the plugins nvse.log says `loaded correctly`, in its order: the order in
    which xNVSE calls a message's listeners (fact 76 b)."""
    return [m.group(1).lower() for m in
            re.finditer(r"^plugin .*?[\\/]([^\\/]+\.dll) \(.*\) loaded correctly", nvse or "", re.M | re.I)]


def nvse_order(nvse: str | None) -> int:
    """D30 (Part 1n item 5a): 1 when nvse.log loads zMUAnimList.dll after nvse_stewie_tweaks.dll and names no
    MUAnimList.dll on any line, else 0 (also without a log)."""
    if not nvse or re.search(r"[\\/ ]" + re.escape(CURE_OLD.name), nvse, re.I):
        return 0
    order = nvse_loaded(nvse)
    me, st = CURE_DLL.name.lower(), STEWIE_DLL.lower()
    return int(me in order and st in order and order.index(st) < order.index(me))


def check_cure(state: str) -> str:
    """Before a start: the cure's plugin as the state needs it. Raises Stop when the DLL's name of before (D30)
    stands in the mod, when a cure state lacks the DLL, its reference keys (L1's kind), its iMode or its
    bFixEmptyTest, and when a state without the plugin has it; else the note for run.txt ("" without the plugin)."""
    # D30: the DLL's name of before would load beside zMUAnimList.dll (or alone, in a state without the plugin)
    if CURE_OLD.exists():
        raise Stop(f"{CURE_OLD} stands in the mod (the DLL's name before D30); build.py's install removes it")
    # D27, D28: the cure's plugin is installed in L1, L2 and M1 (with the state's iMode) and in no other state
    if state not in CURE_STATES:
        if CURE_DLL.exists():
            raise Stop(f"the cure's plugin is installed in state {state}, which has none")
        return ""
    if not CURE_DLL.exists():
        raise Stop(f"state {state} needs the cure's plugin; {CURE_DLL} is not installed")
    if state in LIKE_L1 and load_ref_keys() is None:
        raise Stop(f"{state}'s reference keys are missing (pad_robot.py refkeys)")
    ini = CURE_INI.read_text("ascii", "replace") if CURE_INI.exists() else ""
    m = re.search(r"^iMode=(\d)", ini, re.M)
    want = CURE_STATES[state]
    if want is not None and (not m or int(m.group(1)) != want):
        raise Stop(f"state {state} needs the plugin's iMode {want}; the installed ini has "
                   f"{m.group(1) if m else 'none'}")
    mf = re.search(r"^bFixEmptyTest=(\d)", ini, re.M)
    have_fix, want_fix = (int(mf.group(1)) if mf else 0), CURE_FIX.get(state, 0)
    if have_fix != want_fix:
        raise Stop(f"state {state} needs the plugin's bFixEmptyTest {want_fix}; the installed ini has "
                   f"{mf.group(1) if mf else 'none (0)'}")
    return f"the cure's plugin installed, iMode {m.group(1) if m else 'unread'}, bFixEmptyTest {have_fix}"


def read_l3(text: str, poll: list | None = None, maps: list[dict] | None = None, animlog: str | None = None,
            ref: dict[str, set[int]] | None = None) -> dict:
    """L3's row fields: L2's with the fix's and the totals after the first load."""
    r = read_l1(text, poll, maps, animlog, ref)
    row = {k: r.get(k, "") for k in L3_FIELDS}
    row.update({k: v for k, v in read_fix(animlog).items() if k in L3_FIELDS})
    return row


def load_ref_keys(paths: dict[str, Path] = REF_KEYS) -> dict[str, set[int]] | None:
    """The reference keys ("3rd", "1st") from the two files, one hex key per line; None when a file is missing."""
    if not all(p.exists() for p in paths.values()):
        return None
    return {k: {int(x, 16) for x in p.read_text("ascii").split()} for k, p in paths.items()}


def map_keys(maps: list[dict], load: int, t: float, anim: str) -> set[int] | None:
    """The keys of one map row (maps.csv's fields) whose walk was whole; None when no such row or not whole."""
    for m in maps:
        if int(m["load"]) == load and abs(float(m["t_asked"]) - t) < 1e-6 and m["anim"] == anim:
            keys = {int(x, 16) for x in str(m["keys"]).split()}
            whole = not m["note"] and str(m["count"]).isdigit() and int(m["count"]) == len(keys)
            return keys if whole else None
    return None


def read_l1(text: str, poll: list | None = None, maps: list[dict] | None = None, animlog: str | None = None,
            ref: dict[str, set[int]] | None = None) -> dict:
    """L1's row fields: the word as in D25 (L1's schedule), the maps at 2.5 s against the reference and keys3 at 11.5
    s, and the plugin's log."""
    r = read_session(text, L1_SCHED, poll)
    row = {k: "" for k in L1_FIELDS}
    for k in ("press_made", "out_within_3s", "push1_moved", "out_after_hold", "word", "wish_after_press", "btn",
              "controller"):
        row[k] = r.get(k, "")
    maps = maps or []
    k3, k1, k3b = map_keys(maps, 1, 2.5, "3rd"), map_keys(maps, 1, 2.5, "1st"), map_keys(maps, 1, 11.5, "3rd")
    row["keys3"] = "" if k3 is None else len(k3)
    row["keys1"] = "" if k1 is None else len(k1)
    row["keys3_11"] = "" if k3b is None else len(k3b)
    if ref is not None and k3 is not None and k1 is not None:
        row["whole"] = int(ref["3rd"] <= k3 and ref["1st"] <= k1)
    row.update(read_animlist(animlog))
    return row


def cmd_refkeys(_a):
    """Part 1l item 4: the reference files from REF_FROM's maps.csv (the whole map of D27)."""
    state, n, t = REF_FROM
    rows = list(csv.DictReader(open(AUTO / state / n / "maps.csv", newline="")))
    for anim, p in REF_KEYS.items():
        keys = map_keys(rows, 1, t, anim)
        if keys is None:
            print(f"STOP: {state} {n} has no whole {anim} map at {t} s")
            return 2
        p.write_text("".join(f"{k:04X}\n" for k in sorted(keys)), encoding="ascii")
        print(f"{p}: {len(keys)} keys from {state} {n} at {t} s")
    return 0


def read_map(read, anim: int) -> dict:
    """The sequence map of one AnimData (fact 69: AnimData + 0xDC -> NiTPtrMap; + 0x4 buckets, + 0x8 the bucket
    array, + 0xC items; an entry is next, key, value). read(addr, n) gives the bytes it could read. keys: every key
    walked, sorted; count: the map's own item count; note: why a walk stopped short."""
    out = {"addr": anim, "map": 0, "buckets": 0, "count": "", "walked": 0, "keys": [], "note": ""}
    if not anim:
        out["note"] = "no AnimData"
        return out
    b = read(anim + ANIM_SEQ_MAP, 4)
    if len(b) != 4:
        out["note"] = "the map pointer unreadable"
        return out
    m = struct.unpack("<I", b)[0]
    out["map"] = m
    if not m:
        out["note"] = "no map"
        return out
    h = read(m, 0x10)
    if len(h) != 0x10:
        out["note"] = "the map unreadable"
        return out
    _vt, nb, arr, cnt = struct.unpack("<IIII", h)
    out["buckets"], out["count"] = nb, cnt
    if not arr or not 0 < nb <= MAP_MAX_BUCKETS:
        out["note"] = f"bucket count {nb} or array {arr:08X} out of range"
        return out
    raw = read(arr, nb * 4)
    if len(raw) != nb * 4:
        out["note"] = "the bucket array unreadable"
        return out
    keys: list[int] = []
    for (e,) in struct.iter_unpack("<I", raw):
        while e:
            if len(keys) >= MAP_MAX_KEYS:
                out["note"] = f"stopped at {MAP_MAX_KEYS} keys"
                break
            ent = read(e, 12)
            if len(ent) != 12:
                out["note"] = f"an entry at {e:08X} unreadable"
                break
            e, key, _val = struct.unpack("<III", ent)
            keys.append(key)
        if out["note"]:
            break
    out["walked"], out["keys"] = len(keys), sorted(keys)
    return out


# ----------------------------------------------------------------------------------------------- the pad

def pad(op, *args, timeout=10.0):
    from multiprocessing.connection import Client
    c = Client(("127.0.0.1", PORT), authkey=AUTH)
    try:
        c.send((op,) + args)
        if not c.poll(timeout + sum(a for a in args if isinstance(a, float))):
            raise RuntimeError(f"the pad server gave no answer to {op}")
        return c.recv()
    finally:
        c.close()


def cmd_serve(_a):
    import vgamepad as vg
    from multiprocessing.connection import Listener
    gp = vg.VX360Gamepad()
    gp.reset()
    gp.update()
    time.sleep(1.0)
    try:
        idx = gp.get_index()
    except Exception as e:   # noqa: BLE001
        idx = f"? ({e})"
    print(f"pad made, XInput index {idx}, pid {os.getpid()}", flush=True)
    with Listener(("127.0.0.1", PORT), authkey=AUTH) as lis:
        while True:
            with lis.accept() as c:
                msg = c.recv()
                op = msg[0]
                if op == "button":
                    btn, secs = msg[1], msg[2]
                    t_on = time.time()
                    gp.press_button(btn)
                    gp.update()
                    time.sleep(secs)
                    gp.release_button(btn)
                    gp.update()
                    c.send(("ok", t_on, time.time()))
                elif op == "stick":
                    x, y, secs = msg[1], msg[2], msg[3]
                    t_on = time.time()
                    gp.left_joystick(x, y)
                    gp.update()
                    time.sleep(secs)
                    gp.left_joystick(0, 0)
                    gp.update()
                    c.send(("ok", t_on, time.time()))
                elif op == "info":
                    c.send(("ok", idx, os.getpid()))
                elif op == "quit":
                    gp.reset()
                    gp.update()
                    c.send(("ok",))
                    break
                else:
                    c.send(("error", f"unknown {op}"))
    print("pad server ended", flush=True)


class _GP(ctypes.Structure):
    _fields_ = [("wButtons", ctypes.c_ushort), ("bLeftTrigger", ctypes.c_ubyte), ("bRightTrigger", ctypes.c_ubyte),
                ("sThumbLX", ctypes.c_short), ("sThumbLY", ctypes.c_short), ("sThumbRX", ctypes.c_short),
                ("sThumbRY", ctypes.c_short)]


class _ST(ctypes.Structure):
    _fields_ = [("dwPacketNumber", ctypes.c_uint), ("Gamepad", _GP)]


def xinput_slots() -> list[int]:
    xi = ctypes.windll.xinput1_4 if hasattr(ctypes.windll, "xinput1_4") else ctypes.windll.xinput1_3
    s = _ST()
    return [i for i in range(4) if xi.XInputGetState(i, ctypes.byref(s)) == 0]


def cmd_padcheck(_a):
    info = pad("info")
    print("pad server:", info)
    slots = xinput_slots()
    print("XInput slots with a pad:", slots)
    procs = running()
    if "ds4windows.exe" in procs:
        print("STOP: DS4Windows.exe runs")
        return 1
    if len(slots) != 1:
        print("STOP: XInput does not show exactly one pad")
        return 1
    env = dict(os.environ)
    r = subprocess.run([sys.executable, "-I", str(HERE / "pad_watch.py"), "rest"], capture_output=True, text=True,
                       env=env, creationflags=NO_WINDOW)
    print("at rest:\n" + r.stdout + r.stderr)
    th = threading.Thread(target=pad, args=("button", BTN_X, 3.0))
    th.start()
    time.sleep(0.4)
    r2 = subprocess.run([sys.executable, "-I", str(HERE / "pad_watch.py"), "rest"], capture_output=True, text=True,
                        env=env, creationflags=NO_WINDOW)
    th.join()
    print("X held by the script:\n" + r2.stdout + r2.stderr)
    ok = "buttons min 16384 max 16384" in r2.stdout and "buttons min 0 max 0" in r.stdout
    print("padcheck:", "both reads as asked" if ok else "STOP: the reads differ from what item 2 asks")
    return 0 if ok else 1


# ----------------------------------------------------------------------------------------------- processes

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32 = ctypes.WinDLL("user32", use_last_error=True)
k32.OpenProcess.restype = wt.HANDLE
k32.ReadProcessMemory.argtypes = (wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_size_t))
u32.GetForegroundWindow.restype = wt.HWND


def running() -> dict[str, list[int]]:
    """lower-case exe name -> pids."""
    txt = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                         creationflags=NO_WINDOW).stdout
    out: dict[str, list[int]] = {}
    for ln in txt.splitlines():
        cells = [c.strip('"') for c in ln.split('","')]
        if len(cells) >= 2 and cells[1].isdigit():
            out.setdefault(cells[0].lower(), []).append(int(cells[1]))
    return out


def alive(pid: int) -> bool:
    h = k32.OpenProcess(0x1000, False, pid)
    if not h:
        return False
    code = wt.DWORD()
    k32.GetExitCodeProcess(h, ctypes.byref(code))
    k32.CloseHandle(h)
    return code.value == 259   # STILL_ACTIVE


def front_pid() -> int:
    h = u32.GetForegroundWindow()
    pid = wt.DWORD()
    if h:
        u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return pid.value


def game_window(pid: int) -> bool:
    found = []
    cb_t = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def cb(h, _l):
        p = wt.DWORD()
        u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u32.IsWindowVisible(h):
            found.append(h)
        return True
    u32.EnumWindows(cb_t(cb), 0)
    return bool(found)


def focus_game() -> bool:
    try:
        sys.path.insert(0, r"D:\Projects\universal-modder")
        from um.win import Drive
        d = Drive("FalloutNV")
        ok = d.focus()
        d.close()
        return ok
    except Exception as e:   # noqa: BLE001
        print("focus failed:", e, flush=True)
        return False


class Mem:
    def __init__(self, pid: int):
        self.h = k32.OpenProcess(0x0010 | 0x1000, False, pid)
        if not self.h:
            raise OSError(f"OpenProcess {pid}: {ctypes.get_last_error()}")

    def read(self, addr: int, n: int) -> bytes:
        buf = ctypes.create_string_buffer(n)
        got = ctypes.c_size_t(0)
        if k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), buf, n, ctypes.byref(got)):
            return buf.raw[:got.value]
        # a page may be missing: read what can be read, page by page
        out = bytearray()
        a = addr
        while a < addr + n:
            step = min(0x1000 - (a & 0xFFF), addr + n - a)
            b = ctypes.create_string_buffer(step)
            if not k32.ReadProcessMemory(self.h, ctypes.c_void_p(a), b, step, ctypes.byref(got)):
                break
            out += b.raw[:got.value]
            a += step
        return bytes(out)

    def u32(self, addr: int) -> int:
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if len(b) == 4 else 0

    def close(self):
        k32.CloseHandle(self.h)


MAP_FIELDS = ["load", "t_asked", "t_read", "anim", "addr", "map", "buckets", "count", "walked", "keys", "note"]


class Poller(threading.Thread):
    """100 reads a second from the first load line (t counts from it), and the state's snapshots after each load
    line (add_load for the second): the bytes (snap_<t>_<region>.bin; snap2_... for load 2) and both sequence maps
    (maps.csv, Part 1k item 2)."""

    def __init__(self, pid: int, t0: float, out: Path, times=SNAP_TIMES):
        super().__init__(daemon=True)
        self.mem, self.t0, self.out, self.times = Mem(pid), t0, out, tuple(times)
        self.rows: list[tuple] = []
        self.snaps: list[dict] = []
        self.maps: list[dict] = []
        self.loads = {1: t0}
        self.todo = [(1, t) for t in self.times]
        self.lock = threading.Lock()
        self.stop = threading.Event()

    def add_load(self, k: int, t0k: float):
        with self.lock:
            self.loads[k] = t0k
            self.todo += [(k, t) for t in self.times]

    def bases(self):
        player = self.mem.u32(PLAYER_PTR)
        proc = self.mem.u32(player + ACTOR_PROCESS) if player else 0
        anim = self.mem.u32(proc + PROC_ANIM_DATA) if proc else 0
        anim1 = self.mem.u32(player + PLAYER_ANIM_1ST) if player else 0
        return player, proc, anim, anim1

    def snap(self, k: int, at: float, t_read: float, bases):
        player, proc, anim, anim1 = bases
        prefix = "snap" if k == 1 else f"snap{k}"
        rec = {"load": k, "t_asked": at, "t_read": round(t_read, 3), "player": f"{player:08X}",
               "proc": f"{proc:08X}", "anim": f"{anim:08X}", "anim1": f"{anim1:08X}"}
        for name, size in SNAP_SIZES:
            base = {"player": player, "proc": proc, "anim": anim, "anim1": anim1}[name]
            data = self.mem.read(base, size) if base else b""
            (self.out / f"{prefix}_{at:04.1f}_{name}.bin").write_bytes(data)
            rec[f"{name}_bytes"] = len(data)
        self.snaps.append(rec)
        for which, base in (("3rd", anim), ("1st", anim1)):
            m = read_map(self.mem.read, base)
            self.maps.append({"load": k, "t_asked": at, "t_read": round(t_read, 3), "anim": which,
                              "addr": f"{base:08X}", "map": f"{m['map']:08X}", "buckets": m["buckets"],
                              "count": m["count"], "walked": m["walked"],
                              "keys": " ".join(f"{x:04X}" for x in m["keys"]), "note": m["note"]})

    def run(self):
        while not self.stop.is_set():
            now = time.time()
            t = now - self.t0
            bases = self.bases()
            player, proc = bases[0], bases[1]
            if proc:
                b = self.mem.read(proc + PROC_WANT_OUT, 2)
                act = self.mem.read(proc + PROC_ANIM_ACTION, 2)
                pos = self.mem.read(player + REF_POS, 8)
                if len(b) == 2 and len(act) == 2 and len(pos) == 8:
                    x, y = struct.unpack("<ff", pos)
                    self.rows.append((round(t, 3), b[0], b[1], struct.unpack("<h", act)[0], round(x, 1),
                                      round(y, 1), player, proc))
            with self.lock:
                due = sorted(d for d in self.todo if d[0] in self.loads and now - self.loads[d[0]] >= d[1])
                self.todo = [d for d in self.todo if d not in due]
                t0s = dict(self.loads)
            for k, at in due:
                self.snap(k, at, now - t0s[k], bases)
            time.sleep(0.01)
        self.mem.close()

    def write(self):
        with open(self.out / "poll.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t", "wish", "out", "act", "x", "y", "player", "proc"])
            w.writerows([r[:6] + (f"{r[6]:08X}", f"{r[7]:08X}") for r in self.rows])
        with open(self.out / "snaps.csv", "w", newline="") as f:
            if self.snaps:
                w = csv.DictWriter(f, fieldnames=list(self.snaps[0]))
                w.writeheader()
                w.writerows(self.snaps)
        with open(self.out / "maps.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=MAP_FIELDS)
            w.writeheader()
            w.writerows(self.maps)


# ----------------------------------------------------------------------------------------------- one start

class Stop(Exception):
    """A technical stop of Part 2: the series ends."""


def game_dir() -> Path:
    for line in (MO2 / "ModOrganizer.ini").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("gamePath="):
            v = line.split("=", 1)[1].strip()
            if v.startswith("@ByteArray(") and v.endswith(")"):
                v = v[len("@ByteArray("):-1]
            return Path(v.replace("\\\\", "\\"))
    raise SystemExit("no gamePath in ModOrganizer.ini")


def crash_dirs() -> list[Path]:
    return [MO2 / "overwrite" / "Root" / "Crash Logs", game_dir() / "Crash Logs",
            Path(os.environ["LOCALAPPDATA"]) / "CrashDumps"]


def listing(d: Path) -> set[str]:
    return {p.name for p in d.iterdir()} if d.is_dir() else set()


def stamp_epoch(sec_of_day: float, near: float) -> float:
    """Seconds of the day (console stamp) -> epoch, on the day that puts it nearest to `near`."""
    day = dt.datetime.fromtimestamp(near).replace(hour=0, minute=0, second=0, microsecond=0)
    e = day.timestamp() + sec_of_day
    while e - near > 43200:
        e -= 86400
    while near - e > 43200:
        e += 86400
    return e


def game_root_files(gd: Path) -> set[str]:
    """The game folder's own files outside Data and the other folders, and its Crash Logs (relative paths)."""
    out = {p.name for p in gd.iterdir() if p.is_file()}
    if (gd / "Crash Logs").is_dir():
        out |= {f"Crash Logs\\{p.name}" for p in (gd / "Crash Logs").iterdir() if p.is_file()}
    return out


class Tail:
    """The console text from a byte position on. Root Builder's clear at the game's exit (rootbuilder.py, `clear`;
    the rehearsal of 2026-12-14 17:56) moves the game folder's ConsoleOut.txt into overwrite\\Root; `moved` reads
    on there from the same position."""

    def __init__(self, path: Path, moved: Path):
        self.path, self.moved, self.pos, self.buf, self.text = path, moved, path.stat().st_size, b"", ""

    def poll(self) -> list[str]:
        try:
            path = self.path
            if not path.exists() and self.moved.exists() and self.moved.stat().st_size >= self.pos:
                path = self.moved
            if path.stat().st_size < self.pos:   # the file was begun again
                self.pos, self.buf = 0, b""
            with open(path, "rb") as f:
                f.seek(self.pos)
                data = f.read()
        except OSError:
            return []
        self.pos += len(data)
        self.buf += data
        *done, self.buf = self.buf.split(b"\n")
        new = [d.decode("utf-8", "replace").rstrip("\r") for d in done]
        self.text += "".join(n + "\n" for n in new)
        return new


class Run:
    def __init__(self, state: str, n: int, tries: int, press: float, shots: bool, candidate: int = 1):
        self.state, self.n, self.tries, self.press, self.shots = state, n, tries, press, shots
        self.candidate = candidate
        self.out = sdir(state) / f"{n:02d}" if tries == 1 else sdir(state) / f"{n:02d}-try{tries}"
        self.notes: list[str] = []
        self.game = self.mo2 = None
        self.t_start = time.time()

    def note(self, text: str):
        line = f"{time.time() - self.t_start:7.2f}  {text}"
        self.notes.append(line)
        print(f"[{self.state} {self.n:02d}] {line}", flush=True)

    def shot(self, name: str):
        if not self.shots:
            return
        sys.path.insert(0, str(HERE))
        sys.path.insert(0, r"D:\Projects\universal-modder")
        try:
            import fnv_drive
            fnv_drive.shot(str(self.out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
        except BaseException as e:   # noqa: BLE001
            self.note(f"picture {name} failed: {e}")

    def before(self):
        procs = running()
        if "ds4windows.exe" in procs:
            raise Stop("DS4Windows.exe runs")
        busy = [p for p in ("falloutnv.exe", "modorganizer.exe") if p in procs]
        if busy:
            raise Stop(f"running before the start: {busy}")
        info = pad("info")
        slots = xinput_slots()
        if len(slots) != 1:
            raise Stop(f"XInput shows pads in slots {slots}, not the script's alone")
        self.note(f"pad {info}, XInput slots {slots}")
        if self.state in STATE_CANDIDATE and self.candidate != STATE_CANDIDATE[self.state]:
            raise Stop(f"state {self.state} goes with candidate {STATE_CANDIDATE[self.state]}, not {self.candidate}")
        want = refresh_wanted(self.state, self.n)
        have = installed_refresh()
        if want is None and have is not None:
            raise Stop(f"the probe's refresh is installed ({have}) in state {self.state}, which has none")
        if want is not None:
            if have is None:
                raise Stop(f"state {self.state} needs the probe's refresh {want}; none is installed")
            if (have["refresh"], have["reload"], have["candidate"]) != want + (float(self.candidate),):
                raise Stop(f"the installed refresh {have} is not {self.state} {self.n:02d}'s: refresh {want[0]}, "
                           f"reload {want[1]}, candidate {self.candidate}")
            self.note(f"installed refresh {have}: the start's")
        note = check_cure(self.state)
        if note:
            self.note(note)
        saves =MO2 / "profiles" / TRIAL / "saves"
        now = time.time()
        for ext in (".fos", ".nvse"):
            os.utime(saves / f"FinalStart{ext}", (now, now))
        self.gd = game_dir()
        self.console = Tail(self.gd / "ConsoleOut.txt", MO2 / "overwrite" / "Root" / "ConsoleOut.txt")
        self.gd_before = game_root_files(self.gd)
        self.note(f"FinalStart set to now; ConsoleOut.txt at {self.console.pos} bytes")

    def start_game(self):
        exe = MO2 / "ModOrganizer.exe"
        self.t_launch = time.time()
        p = subprocess.Popen([str(exe), "-p", TRIAL, f"moshortcut://:{ENTRY}"], cwd=str(MO2),
                             creationflags=NO_WINDOW)
        self.mo2 = p.pid
        self.note(f"MO2 started, pid {self.mo2}")
        t0 = time.time()
        while time.time() - t0 < 180:
            pids = running().get("falloutnv.exe", [])
            if pids and game_window(pids[0]):
                self.game = pids[0]
                self.note(f"game window, pid {self.game}")
                return
            time.sleep(1.0)
        raise Stop("no game window in 180 s")

    def check_game(self, where: str):
        if not alive(self.game):
            raise Crashed(where)

    def menu_line(self) -> bool:
        """The first menu-mode line in the new console text, then 3 s: the main menu is taken as up."""
        t0 = time.time()
        while True:
            self.check_game("before the main menu")
            new = self.console.poll()
            if any(any(m in ln for m in MENU_MARKS) for ln in new) or \
                    any(m in self.console.text for m in MENU_MARKS):
                break
            if time.time() - t0 > 240:
                self.note("no menu line in 240 s")
                return False
            time.sleep(0.5)
        self.note("menu line seen; 3 s")
        time.sleep(3.0)
        self.t_menu = time.time()
        return True

    def wait_done(self, limit: float = M1_LIMIT) -> float | None:
        """M1 (Part 1m item 5): until this session's MUAnimList.log holds `done`, at most `limit` s after the main
        menu; the seconds from the main menu to the moment it was seen, None at the limit. No input."""
        p = self.gd / "MUAnimList.log"
        last_note = 0.0
        while time.time() - self.t_menu < limit:
            self.check_game("at the main menu (the probe's work)")
            try:
                if p.stat().st_mtime >= self.t_launch - 1:
                    text = p.read_text("utf-8", "replace")
                    if any(ln.strip() == "done" for ln in text.splitlines()):
                        s = time.time() - self.t_menu
                        self.note(f"MUAnimList.log: done, {s:.1f} s after the main menu")
                        return s
            except OSError:
                pass
            if time.time() - last_note >= 30.0:
                last_note = time.time()
                self.note(f"waiting for done ({time.time() - self.t_menu:.0f} s after the main menu)")
            time.sleep(0.5)
        self.note(f"no done in {limit:.0f} s after the main menu")
        return None

    def menus(self) -> bool:
        if not self.menu_line():
            return False
        focused = False
        for i in range(10):
            self.check_game("in the main menu")
            if self.load_started():
                self.note(f"NVCombat.log: a load starts (after {i} presses of A)")
                return True
            if front_pid() != self.game:
                if focused or not focus_game():
                    raise Stop("the game's window is not in front at the main menu")
                focused = True
                self.note("the game's window brought to the front once")
                time.sleep(0.5)
            self.shot(f"menu_{i + 1:02d}")
            pad("button", BTN_A, 0.12)
            self.note(f"A ({i + 1})")
            for _ in range(8):
                time.sleep(0.5)
                if self.load_started():
                    break
        if self.load_started():
            self.note("NVCombat.log: a load starts (after 10 presses of A)")
            return True
        self.note("no load start after ten presses of A")
        self.shot("menu_end")
        return False

    def load_count(self) -> int:
        """The "a load starts" lines of this session's NVCombat.log (one per load)."""
        p = self.gd / "NVCombat.log"
        try:
            if p.stat().st_mtime < self.t_launch:
                return 0
            return p.read_text(encoding="utf-8", errors="replace").count("a load starts")
        except OSError:
            return 0

    def load_started(self) -> bool:
        return self.load_count() > 0

    def wait_load_line(self, k: int = 1, limit: float = 150.0):
        t0 = time.time()
        while time.time() - t0 < limit:
            self.check_game("in the load")
            for ln in self.console.poll():
                m = STAMP.match(ln)
                if m and m.group(5).startswith(f"MUPT load {k} ") and " fp " in m.group(5):
                    seen = time.time()
                    h, mi, s, ms = (int(v) for v in m.groups()[:4])
                    e = stamp_epoch(h * 3600 + mi * 60 + s + ms / 1000.0, seen)
                    if k == 1:
                        self.delay = seen - e
                    self.note(f"load line {k} {ln[:15]}; seen {seen - e:.3f} s after its stamp")
                    return e
            time.sleep(0.02)
        return None

    def sequence(self, t0: float, acts: list, end: float, tag: str = ""):
        """The pad's acts from a load line, then the wait to its end."""
        for at, what, op, args in acts:
            self.act(t0, at, what + tag, op, *args)
        time.sleep(max(0.0, t0 + end - time.time()))
        self.check_game(f"at the end{tag}")

    def second_load(self, t0: float, at: float) -> float:
        """K2's starts 7 to 9: the probe loads FinalStart `at` seconds after the first load line. If NVCombat.log has
        no second "a load starts" 4 s after that time (a box asks first, as at CONTINUE), the pad's A, at most five
        times, 4 s apart; then the second load line. Stop when it does not come in 150 s."""
        time.sleep(max(0.0, t0 + at - time.time()))
        start, presses, last = time.time(), 0, 0.0
        while time.time() - start < 150:
            self.check_game("in the second load")
            for ln in self.console.poll():
                m = STAMP.match(ln)
                if m and m.group(5).startswith("MUPR reload "):
                    self.note(f"the probe's reload line: {m.group(5)}")
                if m and m.group(5).startswith("MUPT load 2 ") and " fp " in m.group(5):
                    seen = time.time()
                    h, mi, s, ms = (int(v) for v in m.groups()[:4])
                    e = stamp_epoch(h * 3600 + mi * 60 + s + ms / 1000.0, seen)
                    self.note(f"load line 2 {ln[:15]}; seen {seen - e:.3f} s after its stamp; {presses} presses "
                              f"of A")
                    return e
            now = time.time()
            if self.load_count() < 2 and now - start > 4.0 and presses < 5 and now - last >= 4.0:
                if front_pid() != self.game:
                    raise Stop("the game's window is not in front before the second load")
                self.shot(f"reload_box_{presses + 1}")
                pad("button", BTN_A, 0.12)
                presses, last = presses + 1, time.time()
                self.note(f"no second load started: A ({presses})")
            time.sleep(0.05)
        raise Stop("no second load line within 150 s of the probe's load")

    def act(self, t0: float, at: float, what: str, op, *args):
        wait = t0 + at - time.time()
        if wait > 0:
            time.sleep(wait)
        self.check_game(f"at {what}")
        if front_pid() != self.game:
            raise Stop(f"the game's window is not in front at {what}")
        r = pad(op, *args)
        self.console.poll()
        self.note(f"{what}: asked {at:.2f}, made {r[1] - t0:.3f} to {r[2] - t0:.3f}")
        return r[1] - t0

    def end(self):
        if self.game and alive(self.game):
            subprocess.run(["taskkill", "/PID", str(self.game), "/F"], capture_output=True, creationflags=NO_WINDOW)
            for _ in range(40):
                if not alive(self.game):
                    break
                time.sleep(0.25)
            self.note("game ended by its pid")
        if self.mo2 and alive(self.mo2):
            subprocess.run(["taskkill", "/PID", str(self.mo2)], capture_output=True, creationflags=NO_WINDOW)
            for _ in range(240):
                if not alive(self.mo2):
                    break
                time.sleep(0.25)
            if alive(self.mo2):
                subprocess.run(["taskkill", "/PID", str(self.mo2), "/F"], capture_output=True,
                               creationflags=NO_WINDOW)
                time.sleep(1.0)
                self.note("MO2 did not close in 60 s; ended by force")
            else:
                self.note("MO2 closed")
        time.sleep(1.0)
        left = {k: v for k, v in running().items() if k in ("falloutnv.exe", "modorganizer.exe")}
        if left:
            raise Stop(f"still running after the end: {left}")

    def collect(self) -> list[str]:
        """The console text, the logs and this session's crash files, from the game folder or, where Root Builder
        moved them at the game's exit, from overwrite\\Root (only files written since the launch)."""
        for _ in range(3):
            self.console.poll()
            time.sleep(0.2)
        (self.out / "ConsoleOut.part.txt").write_text(self.console.text, encoding="utf-8")
        moved = MO2 / "overwrite" / "Root"
        for n in LOGS:
            for p in (self.gd / n, moved / n):
                if p.exists() and p.stat().st_mtime >= self.t_launch - 1:
                    shutil.copy2(p, self.out / n)
                    break
        new_crash = []
        for d in crash_dirs():
            if not d.is_dir():
                continue
            for src in sorted(d.iterdir()):
                if src.is_file() and src.stat().st_mtime >= self.t_launch - 1:
                    (self.out / "crash").mkdir(exist_ok=True)
                    shutil.copy2(src, self.out / "crash" / src.name)
                    new_crash.append(str(src))
        return new_crash

    def check_lists(self):
        """The trial's four list files against the state's copy (auto\\<state>\\lists, made before the state).
        MO2 ended by force after a start lost loadorder.txt once (S-c, 2026-12-14 18:24): a missing loadorder.txt
        comes back from the copy; any other difference stops the series (another order of mods or plugins)."""
        ref = sdir(self.state) / "lists"
        prof = MO2 / "profiles" / TRIAL
        for n in ("modlist.txt", "plugins.txt", "loadorder.txt", "archives.txt"):
            if not (prof / n).exists() and n == "loadorder.txt":
                shutil.copy2(ref / n, prof / n)
                self.note("loadorder.txt was missing after the start; put back from the state's copy")
                continue
            if not (prof / n).exists() or (prof / n).read_bytes() != (ref / n).read_bytes():
                raise Stop(f"the trial's {n} differs from the state's copy after the start")
        self.note("the four list files as the state's copy")

    def put_back(self):
        """The game folder's files that stood there before the start and that Root Builder moved away at the
        game's exit go back from the restore's kept bytes (written\\overwrite\\Root), so the game folder ends as a
        session by hand leaves it (its logs with this session's lines). Nothing else is put there."""
        kept = self.out / "written" / "overwrite" / "Root"
        back = []
        for rel in sorted(self.gd_before):
            dst, src = self.gd / rel, kept / rel
            if not src.exists():
                # a file Root Builder deploys from overwrite\Root and, unchanged in the session, only deleted at its
                # clear (yUI.log, S-full 07): it comes back from there, the same bytes
                src = MO2 / "overwrite" / "Root" / rel
            if not dst.exists() and src.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                back.append(rel)
        gone = sorted(r for r in self.gd_before if not (self.gd / r).exists())
        self.note(f"game folder: {len(back)} files put back from the kept bytes; missing still: {gone or 'none'}")
        if gone:
            raise Stop(f"files of the game folder missing after the start: {gone}")

    def restore(self):
        snap = sdir(self.state) / "snap"
        r = subprocess.run([sys.executable, str(HERE / "mm_guard.py"), "restore", "--mo2", str(MO2), "--snap",
                            str(snap), "--keep", str(self.out / "written")], capture_output=True, text=True,
                           creationflags=NO_WINDOW)
        (self.out / "restore.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
        last = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        self.note(f"restore: exit {r.returncode}, {last}")
        if r.returncode != 0:
            raise Stop(f"mm_guard restore exit {r.returncode}: {last}")

    def session_checks(self, row: dict, text: str = "") -> bool:
        nv = self.out / "NVCombat.log"
        new = nv.exists() and nv.stat().st_mtime >= self.t_launch
        nvse = (self.out / "nvse.log").read_text("utf-8", "replace") if (self.out / "nvse.log").exists() else ""
        dll = bool(re.search(r"Controller Support\.dll \(.*loaded correctly", nvse))
        row["dll"] = int(dll)
        if self.state in M1_STATES:
            # no load: no trace, so no controller or btn; the lists were checked against the state's copy
            log = self.out / "MUAnimList.log"
            text3 = log.read_text("utf-8", "replace") if log.exists() else ""
            has = log.stat().st_mtime >= self.t_launch - 1 and "start MUAnimList" in text3 if log.exists() else False
            mode3 = bool(re.search(r"^start MUAnimList \d+.*mode 3", text3, re.M))
            named = CURE_DLL.name.lower() in nvse_loaded(nvse)
            ok = new and dll == STATE_DLL[self.state] and has and mode3 and named
            self.note(f"session: NVCombat.log new {new}, Controller Support.dll {dll}, MUAnimList.log of this "
                      f"session {has}, mode 3 {mode3}, nvse.log names the plugin {named} -> "
                      f"{'the state' if ok else 'NOT the state'}")
            return ok
        want_btn = STATE_BTN[self.state]
        ok_btn = want_btn is None or (str(row["btn"]).isdigit() and int(row["btn"]) in want_btn)
        ok = new and str(row["controller"]) == "1" and dll == STATE_DLL[self.state] and ok_btn
        extra = ""
        if self.state in K_STATES:
            lines = parse_console(text)
            loads = [k for k in (1, 2, 3) if load_index(lines, k) is not None]
            refs = [k for k in loads if refresh_time(lines, k) is not None]
            want = 2 if wants_reload(self.state, self.n) else 1
            ok = ok and len(loads) == want and refs == loads
            extra = f", loads {len(loads)} (want {want}), refresh lines for {refs}"
        if self.state in LIKE_L1:
            log = self.out / "MUAnimList.log"
            has = log.exists() and log.stat().st_mtime >= self.t_launch - 1 and \
                "start MUAnimList" in log.read_text("utf-8", "replace")
            ok = ok and has
            extra = f", MUAnimList.log of this session {has}"
        self.note(f"session: NVCombat.log new {new}, controller {row['controller']}, Controller Support.dll "
                  f"{dll}, btn {row['btn']}{extra} -> {'the state' if ok else 'NOT the state'}")
        return ok


class Crashed(Exception):
    pass


def read_row(state: str, text: str, sched: dict, poll: list | None, folder: Path | None = None) -> dict:
    """The row's fields for the state's reader; L1 and L2 also read the start folder's maps.csv and MUAnimList.log,
    M1 the log alone (its seconds to done from run.txt's note, when there)."""
    log = (folder / "MUAnimList.log").read_text("utf-8", "replace") \
        if folder and (folder / "MUAnimList.log").exists() else None
    nvse = (folder / "nvse.log").read_text("utf-8", "replace") \
        if folder and (folder / "nvse.log").exists() else None
    if state in M1_STATES:
        row = read_m1(log, sched.get("done_s"))
        if state in FIX_STATES:
            row.update(read_fix(log))
            row["nvse_order"] = nvse_order(nvse)
        return row
    if state in LIKE_L1:
        maps = list(csv.DictReader(open(folder / "maps.csv", newline=""))) \
            if folder and (folder / "maps.csv").exists() else []
        reader = {"L1": read_l1, "L2": read_l2, "L3": read_l3}[state]
        row = reader(text, poll, maps, log, load_ref_keys())
        if state in FIX_STATES:
            row["nvse_order"] = nvse_order(nvse)
        return row
    if state in K1_LIKE:
        return read_k1(text, poll)
    if state == "K2":
        return read_k2(text, poll)
    return read_session(text, sched, poll)


def csv_for(state: str) -> tuple[Path, list[str]]:
    """Where the state's rows go and their fields: auto\\starts.csv for D25's states, auto\\<K>\\starts.csv for
    K1, K1b, K2, L1, L2 and L3, auto\\M1\\starts.csv for M1's two states, auto\\M2\\, auto\\N1\\ and
    auto\\N1\\order\\starts.csv for M2, N1 and N1-order (rows of other fields)."""
    if state in M1_STATES:
        return (sdir(state) if state in ("M2", "N1", "N1-order") else AUTO / "M1") / "starts.csv", STATE_FIELDS[state]
    if state in STATE_FIELDS:
        return AUTO / state / "starts.csv", STATE_FIELDS[state]
    return AUTO / "starts.csv", FIELDS


def one_start(state: str, n: int, tries: int, press: float, shots: bool, candidate: int = 1) -> dict:
    run = Run(state, n, tries, press, shots, candidate)
    run.out.mkdir(parents=True, exist_ok=True)
    acts, end, sched = acts_for(state, press)
    path, flds = csv_for(state)
    poller = None
    row = {k: "" for k in flds}
    row.update(state=state, n=n, word="")
    stop = None
    crashed = None
    try:
        run.before()
        run.start_game()
        if state in M1_STATES:
            # Part 1m item 5: no load, no pad; the end at `done` or M1_LIMIT s after the main menu
            if not run.menu_line():
                row["word"] = "void"
                row["note"] = "no menu line"
            else:
                sched = {"done_s": run.wait_done()}
                time.sleep(1.0)
        elif not run.menus():
            row["word"] = "void"
            row["note"] = "the menus were not passed"
        else:
            t0 = run.wait_load_line()
            if t0 is None:
                row["word"] = "void"
                row["note"] = "no MUPT load 1 line"
            else:
                poller = Poller(run.game, t0, run.out, STATE_SNAPS[state])
                poller.start()
                run.sequence(t0, acts, end)
                if wants_reload(state, n):
                    t0b = run.second_load(t0, K2_RELOAD)
                    poller.add_load(2, t0b)
                    run.sequence(t0b, acts, end, " (load 2)")
                run.shot("end")
    except Crashed as e:
        crashed = str(e)
        run.note(f"the game is gone ({crashed})")
    except Stop as e:
        stop = str(e)
        run.note(f"STOP: {stop}")
    finally:
        if poller:
            poller.stop.set()
            poller.join(2.0)
            poller.write()
        if hasattr(run, "console"):
            time.sleep(0.5)
            run.console.poll()   # before the game ends: Root Builder moves the file at its exit
        try:
            run.end()
        except Stop as e:
            stop = stop or str(e)
            run.note(f"STOP: {e}")
    new_crash = run.collect() if hasattr(run, "console") else []
    if hasattr(run, "console"):
        try:
            run.restore()
            run.put_back()
            run.check_lists()
        except Stop as e:
            stop = stop or str(e)
            run.note(f"STOP: {e}")
    text = getattr(run, "console", None).text if hasattr(run, "console") else ""
    poll = poller.rows if poller else None
    r = read_row(state, text, sched, poll, run.out)
    word_key = "word_1" if state == "K2" else "word"
    if state in M1_STATES and row["word"] == "void":
        row.update({k: v for k, v in r.items() if k in flds and v != "" and k != "word"})
    elif r.get(word_key) != "void" or not row["word"]:
        row.update({k: v for k, v in r.items() if k in flds and v != ""})
    if state == "K2":
        # the series' control reads "word" and "press_made": the first load's
        row["word"] = row.get("word_1") or row["word"]
        row["word_1"] = row["word"]
        row["press_made"] = r.get("press_made_1", "")
    if state in K_STATES:
        row["candidate"] = candidate
    elif state not in LIKE_L1 and state not in M1_STATES:
        row["press_asked"] = f"{press:.1f}"
    row["when"] = time.strftime("%Y-%m-%d %H:%M:%S")
    row["line_delay"] = f"{getattr(run, 'delay', float('nan')):.3f}"
    if crashed or new_crash:
        d22 = False
        for c in new_crash:
            p = Path(c)
            if p.suffix.lower() == ".log" and p.exists():
                t = p.read_text("utf-8", "replace")
                d22 = d22 or ("ParseNextLine" in t and "ParseLambda" in t)
        row["word"] = "crash-d22" if d22 and "before the main menu" in (crashed or "") else "crash"
        if state == "K2":
            row["word_1"] = row["word"]
        row["note"] = (row["note"] + "; " if row["note"] else "") + f"crash {crashed}; new files {new_crash}"
    if row["word"] not in ("void", "crash", "crash-d22") and text:
        row["state_ok"] = int(run.session_checks(row, text))
    if stop:
        row["note"] = (row["note"] + "; " if row["note"] else "") + f"STOP {stop}"
    row["try"] = tries
    (run.out / "run.txt").write_text("\n".join(run.notes) + "\n", encoding="utf-8")
    (run.out / "row.json").write_text(json.dumps({**row, "_cbd": r.get("_cbd"), "_am": r.get("_am"),
                                                  "_hold": r.get("_hold"), "sched": sched}, indent=1),
                                      encoding="utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=flds, extrasaction="ignore")
        if new_file:
            w.writeheader()
        w.writerow(row)
    print(json.dumps({k: row.get(k, "") for k in flds}), flush=True)
    if stop:
        raise Stop(stop)
    return row


def cmd_start(a):
    try:
        one_start(a.state, a.n, a.try_, a.press if a.press is not None else press_for(a.n, a.state), a.shots,
                  a.candidate)
    except Stop as e:
        print(f"STOP: {e}")
        return 3
    return 0


def cmd_series(a):
    n, voids, far = a.from_, 0, 0
    tries = {}
    d22_seen = set()
    while n <= a.to:
        tries[n] = tries.get(n, 0) + 1
        try:
            row = one_start(a.state, n, tries[n], press_for(n, a.state), a.shots, a.candidate)
        except Stop as e:
            print(f"SERIES STOPPED at {a.state} {n:02d}: {e}")
            return 3
        w = row["word"]
        if w == "void":
            voids += 1
            if voids >= 3:
                print(f"SERIES STOPPED: three void starts in a row ({a.state} {n:02d})")
                return 3
            continue
        voids = 0
        if w == "crash-d22":
            if n in d22_seen:
                print(f"SERIES STOPPED: a second crash of D22's kind at {a.state} {n:02d}")
                return 3
            d22_seen.add(n)
            continue
        if w == "crash":
            print(f"SERIES STOPPED: a crash not of D22's kind at {a.state} {n:02d}")
            return 3
        if str(row.get("state_ok")) != "1":
            print(f"SERIES STOPPED: the session was not the state's at {a.state} {n:02d}")
            return 3
        if a.state in FIX_STATES and row.get("fix_end") != FIX_END_GO[a.state]:
            # D29: N1's fourth row (`fix end other` or `not needed`), and Part 1n item 6's stop; in L3 the state's
            # build was not the one that runs; in N1-order (D30) anything but `off`
            print(f"SERIES STOPPED: fix end {row.get('fix_end') or '(none)'} at {a.state} {n:02d}")
            return 3
        if a.state in M1_STATES:
            # D28's first table, last row: a guard not ok, or a start without done twice in a row
            if row.get("guard") != "ok" and a.state not in GUARD_OPTIONAL:
                print(f"SERIES STOPPED: a guard line that is not ok at {a.state} {n:02d}: {row.get('guard')}")
                return 3
            far = far + 1 if w == "part" else 0
            if far >= 2:
                print(f"SERIES STOPPED: two starts in a row without done ({a.state} {n:02d})")
                return 3
            if str(row.get("dup")) not in ("", "0") or str(row.get("canary")) not in ("", "0"):
                print(f"!!! {a.state} {n:02d}: dup {row.get('dup')}, canary {row.get('canary')} (the series goes on)",
                      flush=True)
            n += 1
            continue
        made = row.get("press_made")
        off = abs(float(made) - press_for(n, a.state)) if made not in ("", None) else 99.0
        far = far + 1 if off > 1.5 else 0
        if far >= 2:
            print(f"SERIES STOPPED: the press fell more than 1.5 s from the time asked in two starts in a row")
            return 3
        if a.state == "S-0" and w == "locked":
            print(f"!!! A LOCKED START IN S-0: {n:02d} (reported at once; the series goes on)", flush=True)
        n += 1
    print(f"series {a.state} {a.from_}..{a.to} done")
    return 0


def cmd_image(a):
    """Part 1m item 2: one start in the trial's state as it stands (no plugin of the cure), to the main menu and
    IMG_WAIT s more; FalloutNV.exe's image copied out with tools/fnv_mem.py dump into --out (the lab copy stays where
    it is); then the end, the logs and the restore of any start (auto\\M1\\image\\01)."""
    run = Run("M1-img", 1, 1, 0.0, False)
    run.out.mkdir(parents=True, exist_ok=True)
    out = Path(a.out)
    stop = crashed = None
    dumped = None
    try:
        run.before()
        run.start_game()
        if run.menu_line():
            time.sleep(IMG_WAIT)
            run.check_game("before the dump")
            r = subprocess.run([sys.executable, str(HERE / "fnv_mem.py"), "dump", str(out)], capture_output=True,
                               text=True, creationflags=NO_WINDOW)
            dumped = r.returncode == 0
            run.note(f"fnv_mem.py dump: exit {r.returncode}: {(r.stdout + r.stderr).strip()}")
    except Crashed as e:
        crashed = str(e)
        run.note(f"the game is gone ({crashed})")
    except Stop as e:
        stop = str(e)
        run.note(f"STOP: {stop}")
    finally:
        if hasattr(run, "console"):
            time.sleep(0.5)
            run.console.poll()
        try:
            run.end()
        except Stop as e:
            stop = stop or str(e)
            run.note(f"STOP: {e}")
    new_crash = run.collect() if hasattr(run, "console") else []
    if hasattr(run, "console"):
        try:
            run.restore()
            run.put_back()
            run.check_lists()
        except Stop as e:
            stop = stop or str(e)
            run.note(f"STOP: {e}")
    run.note(f"image: {'taken' if dumped else 'NOT taken'}; crash {crashed}; new crash files {new_crash}")
    (run.out / "run.txt").write_text("\n".join(run.notes) + "\n", encoding="utf-8")
    if stop:
        print(f"STOP: {stop}")
        return 3
    return 0 if dumped and not crashed and not new_crash else 1


# ----------------------------------------------------------------------------------------------- diff

def load_snaps(folder: Path) -> dict[float, dict[str, bytes]]:
    out: dict[float, dict[str, bytes]] = {}
    for p in folder.glob("snap_*_*.bin"):
        m = re.fullmatch(r"snap_(\d+\.\d)_(\w+)\.bin", p.name)
        if m:
            out.setdefault(float(m.group(1)), {})[m.group(2)] = p.read_bytes()
    return out


def ranges(offs: list[int]) -> list[tuple[int, int]]:
    out = []
    for o in offs:
        if out and o == out[-1][1] + 1:
            out[-1] = (out[-1][0], o)
        else:
            out.append((o, o))
    return out


def diff_start(snaps: dict[float, dict[str, bytes]], at: float) -> dict[str, list[tuple[int, bytes, bytes]]]:
    """{region: [(offset, byte before, byte after)]} for offsets equal in every snapshot before `at`, equal in every
    one after it, and different across."""
    before = [snaps[t] for t in sorted(snaps) if t < at]
    after = [snaps[t] for t in sorted(snaps) if t > at]
    out = {}
    for region, _size in SNAP_SIZES:
        b = [s.get(region, b"") for s in before]
        a = [s.get(region, b"") for s in after]
        if not b or not a:
            out[region] = []
            continue
        n = min(len(x) for x in b + a)
        hits = []
        for o in range(n):
            vb = {x[o] for x in b}
            va = {x[o] for x in a}
            if len(vb) == 1 and len(va) == 1 and vb != va:
                hits.append((o, bytes([b[0][o]]), bytes([a[0][o]])))
        out[region] = hits
    return out


def diff_sets(locked: list[dict], clean: list[dict]) -> dict[float, dict[str, list[tuple[int, int, int]]]]:
    """{time: {region: [(offset, locked byte, clean byte)]}}."""
    out = {}
    for t in SNAP_TIMES:
        out[t] = {}
        for region, _size in SNAP_SIZES:
            L = [s.get(t, {}).get(region, b"") for s in locked]
            C = [s.get(t, {}).get(region, b"") for s in clean]
            if not L or not C or not all(L) or not all(C):
                out[t][region] = []
                continue
            n = min(len(x) for x in L + C)
            hits = []
            for o in range(n):
                vl = {x[o] for x in L}
                vc = {x[o] for x in C}
                if len(vl) == 1 and len(vc) == 1 and vl != vc:
                    hits.append((o, L[0][o], C[0][o]))
            out[t][region] = hits
    return out


def cmd_diff(a):
    if a.start:
        d = diff_start(load_snaps(Path(a.start)), a.at)
        for region, hits in d.items():
            print(f"{region}: {len(hits)} bytes")
            for lo, hi in ranges([h[0] for h in hits]):
                sel = [h for h in hits if lo <= h[0] <= hi]
                print(f"  +0x{lo:03X}..+0x{hi:03X}  before {b''.join(h[1] for h in sel).hex()}  "
                      f"after {b''.join(h[2] for h in sel).hex()}")
        return 0
    d = diff_sets([load_snaps(Path(p)) for p in a.locked], [load_snaps(Path(p)) for p in a.clean])
    for t, regions in d.items():
        for region, hits in regions.items():
            print(f"{t:4.1f} s {region}: {len(hits)} bytes")
            for lo, hi in ranges([h[0] for h in hits]):
                sel = [h for h in hits if lo <= h[0] <= hi]
                print(f"  +0x{lo:03X}..+0x{hi:03X}  locked {bytes(h[1] for h in sel).hex()}  "
                      f"clean {bytes(h[2] for h in sel).hex()}")
    return 0


def cmd_rerow(a):
    """The row of a start whose run ended before its row was written (S-full 01, 2026-12-14: the state's list
    copy was missing): read from the start's folder, as one_start reads it, and appended to the state's csv."""
    out = sdir(a.state) / f"{a.n:02d}"
    press = press_for(a.n, a.state)
    _acts, _end, sched = acts_for(a.state, press)
    poll = [(float(r["t"]), int(r["wish"]), int(r["out"]), int(r["act"]), float(r["x"]), float(r["y"]))
            for r in csv.DictReader(open(out / "poll.csv"))]
    text = (out / "ConsoleOut.part.txt").read_text("utf-8", "replace")
    r = read_row(a.state, text, sched, poll, out)
    path, flds = csv_for(a.state)
    row = {k: "" for k in flds}
    row.update({k: v for k, v in r.items() if k in flds and v != ""})
    row.update(state=a.state, n=a.n, note=a.note)
    if a.state in K_STATES:
        row["candidate"] = a.candidate
    elif a.state not in LIKE_L1:
        row["press_asked"] = f"{press:.1f}"
    row["try"] = 1
    row["when"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime((out / "run.txt").stat().st_mtime)) \
        if (out / "run.txt").exists() else ""
    nvse = (out / "nvse.log").read_text("utf-8", "replace") if (out / "nvse.log").exists() else ""
    dll = bool(re.search(r"Controller Support\.dll \(.*loaded correctly", nvse))
    want = STATE_BTN[a.state]
    row["dll"] = int(dll)
    ok = str(row["controller"]) == "1" and dll == STATE_DLL[a.state] and \
        (want is None or (str(row["btn"]).isdigit() and int(row["btn"]) in want))
    if a.state in K_STATES:
        lines = parse_console(text)
        loads = [k for k in (1, 2, 3) if load_index(lines, k) is not None]
        ok = ok and len(loads) == (2 if wants_reload(a.state, a.n) else 1) and \
            all(refresh_time(lines, k) is not None for k in loads)
    if a.state in LIKE_L1:
        ok = ok and row.get("plugin") not in ("", "none")
    row["state_ok"] = int(ok)
    with open(path, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=flds, extrasaction="ignore").writerow(row)
    print(json.dumps(row))
    return 0


def cmd_read(a):
    text = Path(a.file).read_text(encoding="utf-8", errors="replace")
    if a.state in K_STATES or a.state in LIKE_L1 or a.state in M1_STATES:
        r = read_row(a.state, text, {}, None, Path(a.file).parent)
    else:
        r = read_session(text, schedule(a.press) if a.press is not None else None)
    print(json.dumps(r, indent=1))
    return 0


# ----------------------------------------------------------------------------------------------- the maps

def load_maps(folder: Path) -> dict[tuple[int, float, str], set[int] | None]:
    """{(load, time asked, "3rd" or "1st"): the keys} from a start's maps.csv; None where the walk stopped short or
    the map's own count differs from the keys walked."""
    out: dict[tuple[int, float, str], set[int] | None] = {}
    p = folder / "maps.csv"
    if not p.exists():
        return out
    for r in csv.DictReader(open(p, newline="")):
        keys = {int(x, 16) for x in r["keys"].split()}
        whole = not r["note"] and str(r["count"]).isdigit() and int(r["count"]) == len(keys)
        out[(int(r["load"]), float(r["t_asked"]), r["anim"])] = keys if whole else None
    return out


def maps_sets(locked: list[dict], clean: list[dict]) -> list[tuple]:
    """[(load, time, anim, keys every clean start holds and no locked start holds, the reverse, counts locked,
    counts clean, starts left out)] for every (load, time, anim) both sets have."""
    out = []
    want = sorted({k for m in locked + clean for k in m})
    for key in want:
        L = [m.get(key) for m in locked if key in m]
        C = [m.get(key) for m in clean if key in m]
        left = sum(1 for x in L + C if x is None)
        L = [x for x in L if x is not None]
        C = [x for x in C if x is not None]
        if not L or not C:
            continue
        clean_only = set.intersection(*C) - set.union(*L)
        locked_only = set.intersection(*L) - set.union(*C)
        out.append(key + (sorted(clean_only), sorted(locked_only), [len(x) for x in L], [len(x) for x in C], left))
    return out


def maps_start(m: dict) -> list[tuple]:
    """[(load, anim, time before, time after, keys gone, keys new)] between a start's snapshot times in turn."""
    out = []
    for load in sorted({k[0] for k in m}):
        for anim in ("3rd", "1st"):
            times = sorted(k[1] for k in m if k[0] == load and k[2] == anim)
            for t1, t2 in zip(times, times[1:]):
                a, b = m[(load, t1, anim)], m[(load, t2, anim)]
                if a is None or b is None:
                    out.append((load, anim, t1, t2, None, None))
                else:
                    out.append((load, anim, t1, t2, sorted(a - b), sorted(b - a)))
    return out


def hexes(keys) -> str:
    return " ".join(f"{k:04X}" for k in keys) if keys else "none"


def cmd_diff_maps(a):
    if a.start:
        m = load_maps(Path(a.start))
        for load in sorted({k[0] for k in m}):
            for anim in ("3rd", "1st"):
                for t in sorted(k[1] for k in m if k[0] == load and k[2] == anim):
                    keys = m[(load, t, anim)]
                    print(f"load {load} {t:4.1f} s {anim}: " + ("walk not whole" if keys is None else
                                                                 f"{len(keys)} keys"))
        for load, anim, t1, t2, gone, new in maps_start(m):
            if gone is None:
                print(f"load {load} {anim} {t1:4.1f} -> {t2:4.1f} s: a walk not whole")
            else:
                print(f"load {load} {anim} {t1:4.1f} -> {t2:4.1f} s: gone {hexes(gone)}; new {hexes(new)}")
        return 0
    rows = maps_sets([load_maps(Path(p)) for p in a.locked], [load_maps(Path(p)) for p in a.clean])
    for load, t, anim, clean_only, locked_only, nl, nc, left in rows:
        print(f"load {load} {t:4.1f} s {anim}: keys locked {min(nl)}..{max(nl)}, clean {min(nc)}..{max(nc)}"
              + (f", {left} start(s) left out (walk not whole)" if left else ""))
        print(f"  every clean start, no locked start: {hexes(clean_only)}")
        print(f"  every locked start, no clean start: {hexes(locked_only)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("serve")
    sub.add_parser("quit")
    sub.add_parser("padcheck")
    s = sub.add_parser("start")
    s.add_argument("--state", required=True, choices=SERIES_STATES)
    s.add_argument("--n", type=int, required=True)
    s.add_argument("--try", dest="try_", type=int, default=1)
    s.add_argument("--press", type=float)
    s.add_argument("--shots", action="store_true")
    s.add_argument("--candidate", type=int, default=1, choices=(1, 2))
    se = sub.add_parser("series")
    se.add_argument("--state", required=True, choices=SERIES_STATES)
    se.add_argument("--from", dest="from_", type=int, default=1)
    se.add_argument("--to", type=int, default=9)
    se.add_argument("--shots", action="store_true")
    se.add_argument("--candidate", type=int, default=1, choices=(1, 2))
    rr = sub.add_parser("rerow")
    rr.add_argument("--state", required=True, choices=SERIES_STATES)
    rr.add_argument("--n", type=int, required=True)
    rr.add_argument("--note", default="")
    rr.add_argument("--candidate", type=int, default=1, choices=(1, 2))
    r = sub.add_parser("read")
    r.add_argument("file")
    r.add_argument("--press", type=float)
    r.add_argument("--state", default="S-c", choices=SERIES_STATES)
    d = sub.add_parser("diff")
    d.add_argument("--start")
    d.add_argument("--at", type=float)
    d.add_argument("--locked", nargs="*", default=[])
    d.add_argument("--clean", nargs="*", default=[])
    d.add_argument("--maps", action="store_true", help="the keys of the sequence maps (maps.csv), Part 1k item 2")
    im = sub.add_parser("image", help="Part 1m item 2: one start to the main menu and the image of FalloutNV.exe")
    im.add_argument("--out", default=str(IMG_DIR))
    sub.add_parser("refkeys", help="L1's reference keys from K1b 07's maps at 2.5 s (Part 1l item 4)")
    a = ap.parse_args(argv)
    if a.cmd == "refkeys":
        return cmd_refkeys(a)
    if a.cmd == "serve":
        cmd_serve(a)
        return 0
    if a.cmd == "quit":
        print(pad("quit"))
        return 0
    if a.cmd == "padcheck":
        return cmd_padcheck(a)
    if a.cmd in ("start", "series"):
        ctypes.WinDLL("winmm").timeBeginPeriod(1)   # 1 ms sleeps for the 100 Hz poll
        AUTO.mkdir(parents=True, exist_ok=True)
        return cmd_start(a) if a.cmd == "start" else cmd_series(a)
    if a.cmd == "image":
        AUTO.mkdir(parents=True, exist_ok=True)
        return cmd_image(a)
    if a.cmd == "read":
        return cmd_read(a)
    if a.cmd == "rerow":
        return cmd_rerow(a)
    return cmd_diff_maps(a) if a.maps else cmd_diff(a)


if __name__ == "__main__":
    sys.exit(main())
