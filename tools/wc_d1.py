r"""D1 part 4 in the game (docs/feature-plan.md, D1, "Part 4", items 5 to 10): the sweep's stills and the walks.

    python tools/wc_d1.py --mo2 <instance dir> con <out dir> <command> [<command> ...]
    python tools/wc_d1.py --mo2 <instance dir> studio <out dir>
    python tools/wc_d1.py --mo2 <instance dir> sweep <out dir> <list.tsv> [--only TAG ...] [--from TAG] [--skip TAG ...] [--wait 4]
                                                     [--ai off|on]
    python tools/wc_d1.py --mo2 <instance dir> shot <out dir> <tag>
    python tools/wc_d1.py --mo2 <instance dir> walk <out dir> <tag> <cell> [--secs 40] [--at X Y Z] [--heading Z]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. Each command appends to
<out dir>/actions.txt and the console's answers to <out dir>/console.txt.

The studio: the player stands on Goodsprings' street (x -70352, y -981, z 8140), faces south, looks 8 degrees
down, at noon in clear weather (NVWastelandClear), god mode on. The HUD stays on: `tm` hides the console too,
and the console check, which reads the picture's brightness, then fails (2026-12-01, `part4/on5/`).
The sweep places a copy of each base form (`placeatme`) FAR units in front of the player, facing the player (the
player faces north while the copy is placed and moved, then turns south to it: the copy takes the player's heading,
and `setangle` does not turn a copy with its AI off), holds it with SetRestrained, takes a full-size still after --wait s, then a face still with the view
narrowed by the console's `fov`, and disables the copy at the next entry. A copy has the base form's look; the
NPC placed in the world is not touched. list.tsv: tag, base form ID, then form IDs of armors to put on the copy
(optional), tab-separated; a line starting with # is skipped.

Three rules since 2026-11-30 (docs/feature-plan.md, D1, "Part 4, the crash decided"):
- A copy is never deleted (no `markfordelete`), only disabled. On 2026-11-30 the game crashed when the sweep
  deleted a copy that held the player in a conversation: Charisma Overhaul reads the conversation's partner in
  every frame and read freed memory. A disabled copy stays in memory until the game is closed; no save is
  written in a sweep session.
- --ai off (the default): the copy's AI is switched off in the console batch that places it (`SetActorsAI 0`),
  so none of its packages runs: no conversation, no fight. An entry with an armor column keeps its AI on, so
  that the armor is put on as in the first take; those base forms have no conversation package.
  --ai on is the first take's method (SetRestrained only).
- After the full still the sweep asks the console whether the dialogue menu is open (`menumode 1009`). If it
  is, or if the answer or the copy's reference cannot be read, the sweep takes the face still, sends nothing
  more to the game and ends with exit code 3. The copy is left as it is.

<out dir>/last_copy.txt holds the last copy and the game's process ID; a copy of another game process is
ignored. Use a new <out dir> for each game session all the same, so that no still is overwritten.

walk: `coc <cell>` (with --at, `setpos` to that spot after the load: a coc into CampMCTermInt01 puts the player
outside its rooms, in the dark, where the console check fails), 10 s to load, then two passes of the same input (W held --secs/2 s, a slow full turn while
held, W again), the second one recorded with RTSS (tools/rtss_frames.py, <tag>_rtss.csv) while nvidia-smi
reads the GPU memory in use every second (<tag>_gpu.csv).
"""
import argparse
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game

HERE = Path(__file__).resolve().parent
STUDIO = [
    "set gamehour to 12",
    "fw 000FFC88 1",   # with 1 the weather is set at once; without it the sky stayed pink, 3 % into the fade
                       # after a coc from the Fort (2026-11-30)
    "player.setpos x -70352", "player.setpos y -981", "player.setpos z 8140",
    "player.setangle z 180", "player.setangle x 8",
]
FAR = 200         # units in front of the player (about 2.8 m): no activation prompt, no greeting
FACE_FOV = 25     # the face still: the world FOV narrowed by console, the copy where it stands
FACE_PITCH = 0
FOV_BACK = "fov 90 80"   # the copy's fDefaultWorldFOV and fDefault1stPersonFOV (falloutcustom.ini)
AI_OFF = "rD1.setactorsai 0"   # the game's own function (the name is in FalloutNV.exe); not yet run in this list
DLG_ASK = "menumode 1009"      # 1009 is the dialogue menu; the console prints the answer as "... >> 1.00"
STOPPED = 3                    # exit code: the sweep ended early and sent nothing more to the game


def game_pid() -> str:
    """The process ID of FalloutNV.exe, or "" when it is not running or cannot be read."""
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq FalloutNV.exe", "/FO", "CSV", "/NH"],
                       capture_output=True, text=True, creationflags=fd.NO_WINDOW)
    m = re.search(r'"FalloutNV\.exe","(\d+)"', r.stdout, re.I)
    return m.group(1) if m else ""


def dialogue_open(lines: list[str]):
    """The console's answer to DLG_ASK among the lines of a batch: True, False, or None when it is not there.
    The answer is the first line with ">> <number>" after the line that echoes the command."""
    asked = False
    for ln in lines:
        if not asked:
            asked = DLG_ASK in ln.lower()
            continue
        m = re.search(r">>\s*(-?\d+(?:\.\d+)?)", ln)
        if m:
            return float(m.group(1)) != 0
    return None


def log(out: Path, text: str):
    line = f"{time.strftime('%H:%M:%S')}  {text}"
    print(line, flush=True)
    with open(out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def con(out: Path, g: Game, cmds: list[str]) -> list[str]:
    lines = wc_s3.console_lines(cmds, g, wait_s=0.8)
    with open(out / "console.txt", "a", encoding="utf-8") as fh:
        fh.write(f"== {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(lines) + "\n")
    return lines


def pic(out: Path, name: str):
    p = out / f"{name}.png"
    fd.shot(str(p), exe="FalloutNV.exe")
    return p


def read_list(path: Path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        rows.append((cols[0], cols[1], [c for c in cols[2:] if c]))
    return rows


def sweep(out: Path, g: Game, rows, wait_s: float, ai_off: bool = True) -> int:
    pid = game_pid()
    last = None
    state = out / "last_copy.txt"
    if state.exists():
        old = state.read_text().split()
        if len(old) == 2 and pid and old[1] == pid:
            last = old[0]
        elif old:
            log(out, f"last_copy.txt names {old[0]} of another game process: ignored")
    first = True
    for tag, base, armors in rows:
        cmds = []
        if last:
            cmds += [f"{last}.disable"]          # never markfordelete: see the docstring
        cmds += [FOV_BACK] + (STUDIO if first else ["set gamehour to 12", "player.setangle x 8"])
        first = False
        # the copy takes the player's heading from the moveto, and a copy with its AI off does not turn by
        # setangle (2026-11-30, Melissa's check): place it while the player faces north, then turn the player
        cmds += ["player.setangle z 0", f"ref rD1 = player.placeatme {base} 1", f"rD1.moveto player 0 -{FAR} 0",
                 "player.setangle z 180", "rD1.setangle z 0", "rD1.setrestrained 1"]
        no_ai = ai_off and not armors
        if no_ai:
            cmds += [AI_OFF]
        for a in armors:
            cmds += [f"rD1.additem {a} 1", f"rD1.equipitem {a}"]
        cmds += ['printc "D1REF %i" rD1']
        lines = con(out, g, cmds)
        ref = None
        for ln in lines:
            m = re.search(r"D1REF ([0-9A-Fa-f]{8})", ln)
            if m:
                ref = m.group(1).upper()
        bad = [ln for ln in lines if re.search(r"error|invalid|not found|unknown|failed", ln, re.I)]
        last = ref
        state.write_text(f"{last} {pid}" if last else "")
        time.sleep(wait_s)
        pic(out, tag)
        dlg = None
        if ref:
            # the face: the same place, the view narrowed (the console's fov) and level; and the dialogue menu's state
            dlg = dialogue_open(con(out, g, [f"fov {FACE_FOV}", f"player.setangle x {FACE_PITCH}", DLG_ASK]))
            time.sleep(2.0)
            pic(out, tag + "_face")
        log(out, f"{tag}: base {base} copy {ref} armors {armors} ai {'off' if no_ai else 'on'} dialogue {dlg} "
                 f"{'PROBLEM: ' + ' | '.join(bad) if bad else ''}")
        if not ref or dlg is not False:
            why = ("no reference read for the copy" if not ref else
                   "the dialogue menu is open" if dlg else "no answer read to " + DLG_ASK)
            log(out, f"STOP at {tag}: {why}. Nothing more is sent to the game; the copy is left as it is.")
            return STOPPED
    if last:
        con(out, g, [f"{last}.disable", FOV_BACK, "player.setangle x 8"])
        state.write_text("")
        log(out, f"disabled the last copy {last}")
    return 0


def gpu_poll(path: Path, stop: threading.Event):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("t,used_mib,total_mib\n")
        t0 = time.perf_counter()
        while not stop.is_set():
            r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, creationflags=fd.NO_WINDOW)
            used, total = [x.strip() for x in r.stdout.strip().split(",")[:2]] if r.stdout.strip() else ("", "")
            fh.write(f"{time.perf_counter() - t0:.1f},{used},{total}\n")
            fh.flush()
            stop.wait(1.0)


def walk_pass(g: Game, secs: float):
    half = secs / 2
    g.c(f"key {fd.VK_W} down")
    time.sleep(half / 2)
    g.turn(3142, 0, half)          # a slow full turn while walking (counts not calibrated here, kept equal)
    time.sleep(half / 2)
    g.c(f"key {fd.VK_W} up")


def walk(out: Path, g: Game, tag: str, cell: str, secs: float, at=None, heading=None):
    # at: x y z after the coc, for a cell whose coc point is outside its rooms (CampMCTermInt01 put the player in
    # the void on 2026-11-30); heading: the player's z angle there
    spot = [f"player.setpos {k} {v:g}" for k, v in zip("xyz", at)] if at else []
    if heading is not None:
        spot += [f"player.setangle z {heading:g}"]
    for n in (1, 2):
        # coc last: the load closes the console, and a line pasted after it sent its Ctrl+V to the game, where
        # Ctrl toggles sneak (2026-11-30: two of four recorded passes were walked sneaking)
        con(out, g, ["set gamehour to 12", f"coc {cell}"])
        log(out, f"{tag}: coc {cell}" + (f" then {' '.join(f'{v:g}' for v in at)}" if at else ""))
        time.sleep(10)
        con(out, g, spot + ["player.setangle x 0"])
        time.sleep(2 if at else 0)
        if n == 1:
            pic(out, f"{tag}_pass1_start")
            walk_pass(g, secs)
            log(out, f"{tag}: first pass done")
    stop = threading.Event()
    th = threading.Thread(target=gpu_poll, args=(out / f"{tag}_gpu.csv", stop), daemon=True)
    rec = subprocess.Popen([sys.executable, str(HERE / "rtss_frames.py"), "rec", str(out / f"{tag}_rtss.csv"),
                            str(secs + 2)], creationflags=fd.NO_WINDOW)
    th.start()
    time.sleep(1.0)
    pic(out, f"{tag}_start")
    walk_pass(g, secs)
    pic(out, f"{tag}_end")
    rec.wait()
    stop.set()
    th.join()
    log(out, f"{tag}: second pass recorded")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("con")
    c.add_argument("out", type=Path)
    c.add_argument("cmds", nargs="+")
    s = sub.add_parser("studio")
    s.add_argument("out", type=Path)
    w = sub.add_parser("sweep")
    w.add_argument("out", type=Path)
    w.add_argument("list", type=Path)
    w.add_argument("--only", nargs="*")
    w.add_argument("--from", dest="start")
    w.add_argument("--skip", nargs="*", help="tags left out (the session with Dragbody off: the on_ entry)")
    w.add_argument("--wait", type=float, default=4.0)
    w.add_argument("--ai", choices=["off", "on"], default="off")
    h = sub.add_parser("shot")
    h.add_argument("out", type=Path)
    h.add_argument("tag")
    k = sub.add_parser("walk")
    k.add_argument("out", type=Path)
    k.add_argument("tag")
    k.add_argument("cell")
    k.add_argument("--secs", type=float, default=40.0)
    k.add_argument("--at", type=float, nargs=3, metavar=("X", "Y", "Z"), help="setpos after the coc")
    k.add_argument("--heading", type=float, help="the player's z angle after --at")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"   # the list's console key (Right Ctrl)
    g = Game()
    if a.cmd == "con":
        lines = con(a.out, g, a.cmds)
        log(a.out, "console: " + "; ".join(a.cmds))
        print("\n".join(lines), flush=True)
    elif a.cmd == "studio":
        lines = con(a.out, g, STUDIO)
        log(a.out, "studio")
        print("\n".join(lines), flush=True)
    elif a.cmd == "sweep":
        rows = read_list(a.list)
        if a.only:
            rows = [r for r in rows if r[0] in a.only]
        if a.start:
            i = [r[0] for r in rows].index(a.start)
            rows = rows[i:]
        if a.skip:
            rows = [r for r in rows if r[0] not in a.skip]
        return sweep(a.out, g, rows, a.wait, a.ai == "off")
    elif a.cmd == "shot":
        pic(a.out, a.tag)
        log(a.out, f"shot {a.tag}")
    elif a.cmd == "walk":
        walk(a.out, g, a.tag, a.cell, a.secs, a.at, a.heading)
    return 0


if __name__ == "__main__":
    sys.exit(main())
