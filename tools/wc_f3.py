r"""F3 (docs/feature-plan.md, F3): short fights at the NCR Correctional Facility yard; the user plays, Claude records.

    python tools/wc_f3.py --mo2 <instance dir> place <out dir> <set> [--load]
    python tools/wc_f3.py --mo2 <instance dir> go <out dir> <set> [--seconds <s>] [--end] [--fgs <strategy>]
        [--hurt-at <s>] [--late-at <s>] [--ini-at <s> --ini Section.key=value ...]
    python tools/wc_f3.py --mo2 <instance dir> walk <out dir> <seconds> [--run]
    python tools/wc_f3.py --mo2 <instance dir> kill <out dir> <ref> [<ref> ...] [--skip-disabled]
    python tools/wc_f3.py --mo2 <instance dir> still <out dir> <name>
    python tools/wc_f3.py --mo2 <instance dir> console <out dir> <line> [<line> ...]
    python tools/wc_f3.py --mo2 <instance dir> face <out dir> <ref>
    python tools/wc_f3.py --mo2 <instance dir> load <out dir> <save>
    python tools/wc_f3.py --mo2 <instance dir> watch <out dir> <seconds> [--face] [--walk <s>]
    python tools/wc_f3.py --mo2 <instance dir> visit <out dir> <ref> [--load] [--off <dx> <dy> <dz>]
        [--parent <id>] [--fight <ref> ...]
    python tools/wc_f3.py --mo2 <instance dir> back <out dir>
    python tools/wc_f3.py --mo2 <instance dir> rouse <out dir> <ref> [<ref> ...]
    python tools/wc_f3.py --mo2 <instance dir> make <out dir> [--mode 2] [--wait 600] [--front 20] [--every 10]
        [--tries 6]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with the
lab save `F3Lab` (NCR Correctional Facility yard, the player in Leather Armor with the 10mm SMG, third person
facing south). The save does not keep `tgm`: `place --load` types it after the load and reads the console's
answer, and types it once more if the answer was "God Mode disabled." (it is a toggle and stays on across loads
within one game session).

place: with --load, `load F3Lab` first and `tgm` as above. Then the set's Powder Gangers (`PowderGangerGunHM2`,
       0016BA6B, their own inventory) are placed and held with `SetRestrained 1` (they cannot move or attack).
       Each one is checked where it stands: the player must see him (`player.GetLOS rX`, "can see"; the player
       faces south toward the men, who face away from him), he must stand within 150 units
       of the player's height (not on a roof, not fallen under the ground) and at least 1000 units away. A man
       who fails is moved to the next candidate spot (nearer the player, then to the west, the open side of the
       yard) and checked again. Then each one's dynamite (WeapNVDynamite 000BA0F3), Stimpaks (00015169) and weapon
       are read, and a picture is kept (fight<set>_placed.png). Writes fight<set>-place.json with each man's spot
       and checks. Claude reads the picture before `go`: all men must be seen in open ground.
go:    `SetRestrained 0` for each man and, for sets with combat, `StartCombat player`. The recorder starts
       (capture_clip.py rec, fight<set>.mp4), a message box tells the user what to do, and the fight runs
       --seconds (the recorder beeps once at its start and twice at its end). After it the same counts are read
       again, with each one's health, death, combat state and distance (once more 10 s later if the reading
       fails). A drop in the dynamite count is a throw or a drop at death; a drop in the Stimpaks is a heal.
       --end shows the closing message box.
Both write <out>/fight<set>-console.txt (the console lines with times); the recorder writes
fight<set>-actions.txt and the recording under <out>/raw/.

Sets:
  1  four in front (south, 1800 to 2400 units), `StartCombat player`: cover, a group's turns, flanks, grenades,
     falling back (SPEC.md behaviours 1 to 5). The user takes cover and stays in one spot for about a minute.
  2  three far in front (2700 to 2900 units), not in combat: the user crouches, shoots one from hiding, then
     hides out of sight 30 to 40 s (behaviours 7 and 6).
  3  three in front, `StartCombat player`: the user hides behind a building corner and does not shoot for 40 s
     (behaviours 3 and 6, which sets 1 and 2 did not reach because the user cleared them in 20 to 30 s).
  4  set 3 with rC at (500, -1200), where `place` found open ground (step 2, 2026-12-01; run with the mod off and
     on). Each man is given dynamite up to 3 and Stimpaks up to 1, so the counts are the same in every fight; the
     weapons stay the leveled list's and are read.
  5  set 4 and a fourth man rD at (250, -2400), 150 s (step 3, the engine's squad layer): the user holds one spot
     in the open for 30 s, hides 20 s, then fights. Dynamite and Stimpaks as in set 4. `go --fgs FLANK` (fight
     C) types `rA.fgs FLANK` after `StartCombat`, up to three tries 1 s apart while the answer is "not in combat".
     History: 90 s in the plan; fight A (2026-12-01) ended mid-fight, so 150 s. Right after `StartCombat` each
     man is still his own group for about 5 s, and `fgs` answers "The combat group has only one member".
     Step 4 (fight D): the cue asks for 30 s in the open and 45 s behind a corner (the search).
Sets 6 to 8 (step 4, docs/feature-plan.md, F3, "After step 3"; Claude drives, the player stands in `tgm` and does
not shoot, no cue box). The gangers stand at set 5's spots with rD at (-50, -2400), where `place` put him in
fights A and C of step 3 (set 5's own spot never passed the line of sight), and get set 5's dynamite and Stimpaks.
NCR troopers are `NCRTrooperHMGun2` (000A46EF, "NCR Trooper", not a named person; its inventory comes through its
templates from NCRTrooperAAMTEMPLATE: service rifle with ammo, knife; read with the record scanner on 2026-12-01).
A trooper is checked only for height (within 150 units of the player's) and kept where he lands: he stands near or
behind the player, where the player's line of sight cannot reach. The troopers' console names are ncrA to ncrD and
the fifth gecko's gkoE: a script variable may not be named like a console command, and `tb` (ToggleBorders) and
`tc` (ToggleControlsDriven) are ones. The fifth gecko was first named rEx, and `ref rEx = player.placeatme ...`
answered "Error on line 1" (step 5, 2026-12-01; why was not read), so the set had four geckos until he was placed
again by hand as gkoE.
  6  companions: set 5's four gangers and two troopers 150 units left and right of the player (ncrA, ncrB), each with
     `SetPlayerTeammate 1` after placing. `go`: the gangers `StartCombat player`; the troopers are left to the
     player's group. 120 s.
  7  a pack without guns: five geckos (`NVCrGecko`, 0010CD73) at set 5's four spots and (0, -1500), `StartCombat
     player`, 90 s. `place` reads each one's health; at 30 s of the recording `go` types `DamageAV Health` with
     three quarters of it for each (`hurt`).
  8  squad against squad: four troopers 400 units north of the player (ncrA to ncrD, 300 units apart) and set 5's
     four gangers; after placing, the player is moved 600 units west (the yard's open side) and turned to face
     110 degrees (east-south-east, both sides in view). `go`: `StartCombat` pair by pair, each trooper on one
     ganger and back (nobody on the player), 120 s. `place` reads the gangers' health; at 60 s `go` brings them
     to a quarter as in set 7.
  The `DamageAV` line is the only console line typed while these fights record. With `--hurt-at <s>` the time is
  changed (0: no hurt).
  Set 6's `place` reads `ncrA.GetPlayerTeammate` and `ncrB.GetPlayerTeammate` after `SetPlayerTeammate 1` (step
  5; step 4 did not read whether it took, and the console's answer to the setter was "Player teammate >> 0").
Set 9 (step 5, docs/feature-plan.md, F3, "After step 4"; Claude drives, the player stands in `tgm`, no cue box):
  9  the late joiners: set 6's four gangers (set 5's spots, rD at (-50, -2400)) with set 5's dynamite and
     Stimpaks. `go` releases rA and rB (`SetRestrained 0`, `StartCombat player`) and types the same two lines for
     rC and rD at 6 s of the recording (`late`), 60 s. The group then makes its first pick as a pair and gets
     its third and fourth member later. With `--late-at <s>` the time is changed (0: rC and rD released with the
     others). If rC and rD are already in combat before their release, the fight is fight D's pattern.
Set 10 (step 6, docs/feature-plan.md, F3, "Version 24"; Claude drives, the player stands in `tgm`, no cue box):
  10 set 9's four gangers released together, `place` reads their health and `go` brings them to a quarter at
     30 s of the recording as in set 7, 90 s: the squad log's ratio before and after the hurt.
  11 one ganger alone at set 5's rB (0, -2100), nobody hurt, 60 s (step 7: a lone man weighed at sight).
Set 12 (F7, rivals, plugin version 34; docs/feature-plan.md, F7, "The take, the plan"):
  12 the Jackal set: four different `Jackal Gang Member` bases of FalloutNV.esm, each with an `E` line in
     NVCombat_Rivals.txt (VJackalGangMaleA 001689A0, VJackalGangMaleB 001689A1, VJackalGangFemaleA 00168999,
     VJackalGangMaleC 001689A2), at set 5's spots with rD at (-50, -2400); `go` as set 5 (`StartCombat player`),
     40 s. No dynamite or Stimpak counts (they are the Powder Gangers').
     `go --ini-at <s> --ini Rival.iDebugMake=2` writes the keys into the copy's NVCombat.ini at that time of the
     recording (the plugin reads the file again within half a second) and keeps a still 2 s later
     (fight<set>_ini.png: the escape message).
walk: holds Shift+W ("always run" is on, so a walk; --run: W alone) for <seconds>, with a still before and after
      (walk_before.png, walk_after.png). From the lab spot the player faces south, the yard's open side.
kill: `<ref>.kill` for each console name (rA ...) or reference ID (FF000C01 ...), then `<ref>.GetDead`. With
      --skip-disabled a reference whose `GetDisabled` reads 1 (a rival's put-away original) is left alone; with
      --skip-ref <id> the reference for which `GetIsReference <id>` reads 1 is left alone.
still: one picture of the game window, <out>/<name>.png.
console: the lines typed as given, their answers printed (F7: `save F7Take`).
face: turns the player toward a reference (both positions read, `player.SetAngle Z`), then a still
      face_<ref>.png: he is in view. It does not show a name: F7 take 1's pictures have no crosshair (the
      weapon put away) and no name; read a reference's JIP name with `console <out> "<ref>.LNGetName"`.
load: `load <save>` as `place --load` does it, then `tgm` (read from "God Mode enabled."). Both check that the load
      started ("a load starts" in NVCombat.log within 30 s, the line typed twice at most, else they stop before
      anything else is typed) and note the load's "rival load:" line. The console, which stays open after a
      console load and pauses the game, is closed once the "rival load:" line has come, or 40 s after "a load
      starts" when none comes ([Rival] bLog 0), and ConsoleOut.txt has been still for 8 s.
watch: follows NVCombat.log for <seconds>; a still of each "rival message:" line as it comes (msg_<n>.png) and
       3 and 6 s later (msg_<n>_3s.png, msg_<n>_6s.png), since the HUD shows the message seconds late; with
       --face, `face` toward the rival once a "rival hunt:" line reads 1500 units or less (after the walk); with
       --walk <s>, Shift+W is held for the first <s> seconds (as `walk`), so a return during the walk is seen;
       with --start <place json> (with --walk) the player is first put back on the spot and heading `place` read
       after the load, and after the walk the straight distance walked is noted (the return's point needs a
       trail point 1500 to 4000 units away; F7 take 1 run 6 walked into a dead end from where the fight left him);
       stops after " is dead;".
visit: (F7 plugin version 35, docs/feature-plan.md, F7, "Version 35's take") with --load, `load F3Lab` and `tgm` as
       `load` does. Then a marker is placed where the player stands (`ref rLab = player.placeatme 0000003B 1`, an
       XMarker; `back` returns to it) and the player's spot is read. Then, before the move, `GetDisabled` and
       `GetDead` of <ref> and of each --fight reference, and `GetDisabled` of --parent (each must read 0; one that
       does not is noted as "NOT 0", and the command goes on). Then `player.moveto <ref> <dx> <dy> <dz>` (default
       600 600 200: north-east of Gage's 001629A7, so that FPGE's 0010A72B is the nearest man and TLD's two men,
       about 2700 units off, are not; sent by `move_player`, which closes the console after the loading screen and
       waits for a "sight:" line of NVCombat.log). <ref>'s `GetPos X/Y/Z` is read before the move, and after it
       the player's distance from that spot (the measure of the move: about the offset's length), the distance to
       <ref> now (he may have run since) and `GetInWorldspace WastelandNV` (once more 15 s later when not read),
       `face` toward <ref>, `StartCombat player` for each --fight reference and, 3 s later, their `IsInCombat`
       (the console prints "<name> is in combat" or "... is not in combat": 1 or 0). Stills visit_loaded.png (with --load), face_<ref>.png and
       visit_there.png. Writes visit.json.
back:  `player.moveto rLab` (the marker `visit` placed) by `move_player`, `player.SetAngle Z` to the heading `visit` read, the
       distance to rLab and `GetInWorldspace WastelandNV` read; a still back.png. From the lab spot the yard's open
       side is south, so `watch --walk 30` after it walks there. "NOT back" when the distance is not under 200; then
       the marker stays for a new try. Back: `rLab.Disable` and `rLab.MarkForDelete` (since 2026-12-07). The
       engine gives a placed XMarker a plain NiNode, and without NVCombat's [Fix] bSet3DGuard `Set3D` writes 4
       bytes behind it at the placement and in every load of a save that holds it; the marker of 2026-12-06,
       FF0023E5, stayed in the lab line's saves and was the load crash's object (docs/feature-plan.md, F7, "The
       load crash, sitting 6 read").
rouse: (version 35's take, step 5, the hybrid way) each given man's `GetDead`, `IsInCombat` and distance from the
       player; `StartCombat player` for each living one within 3800 units, `IsInCombat` 3 s later, `face` toward the
       nearest. Writes rouse.json; exit 2 when no given man lives within 3800 units.
make:  (step 5, while the user fights the second man) waits for FalloutNV's window in front, then after --front s of
       it in front writes `Rival.iDebugMake` 0 and 2.5 s later --mode (2) into the copy's INI, and reads the
       plugin's "rival" lines of the next 4 s. After "no man F10 judged ..." it tries again every --every s of the
       game in front, --tries times at most, within 300 s. Only game time in front counts: behind another window the
       game pauses, and the plugin takes only a man F10 judged in the last 5 s. The key ends at 0. Writes make.json;
       exit 0 after "... is a candidate", else 2.
walk, kill, still, console, face, load, watch, visit, back, rouse and make write <out>/<command>-console.txt.
kill, face and visit reach a reference ID that starts with a digit (001629A7) by `prid <id>`, a check that the pick
took (`GetIsReference <id>` reads 1) and the bare command, then `prid player`: Improved Console cannot parse
`001629A7.GetDisabled` (version 35's take, 2026-12-06). The `console` command types lines as given.
In every set `place` reads the player's carry weight and inventory weight after the load and, if the inventory is
within 10 of the limit, raises the carry weight to 50 over it (`player.ModAV CarryWeight`): on 2026-12-01 the
player weighed 188.15 against 175 and could only walk. It also keeps a first-person picture
(fight<set>_placed_fp.png), because in third person the player's body hides a man ahead-left.
History: sets 1 to 3 were run on 2026-12-01 (step 1) with one command, `fight`, that placed the men at fixed
offsets without a check and started the fight at once. Set 2 put one man inside Cell Block B's wall and set 3 put
two of three out of the open (`step1/fight3_placed.png`); the engine then moved a stuck man behind the hiding
player. So step 2 split it into `place` (with the checks above) and `go`.
"""
import argparse
import ctypes
import json
import math
import re
import sys
import time
from pathlib import Path

import fnv_drive as fd
import nvc_ini
import wc_s3
from fnv_drive import Game
from wc_p3_v16 import Rec

DYN, STIM = "000BA0F3", "00015169"
PG = "0016BA6B"
TROOPER = "000A46EF"   # NCRTrooperHMGun2
GECKO = "0010CD73"     # NVCrGecko
# set 5's spots with rD where `place` put him in step 3's fights A and C
GANGERS5 = {"rA": (-500, -1800), "rB": (0, -2100), "rC": (500, -1200), "rD": (-50, -2400)}
# set 12: VJackalGangMaleA, VJackalGangMaleB, VJackalGangFemaleA, VJackalGangMaleC (NVCombat_Rivals.txt, E lines)
JACKALS = {"rA": "001689A0", "rB": "001689A1", "rC": "00168999", "rD": "001689A2"}
SETS = {
    "1": {"refs": {"rA": (-500, -1800), "rB": (0, -2100), "rC": (500, -1800), "rD": (250, -2400)},
          "combat": True,
          "cue": "FIGHT 1 - press A. Four Powder Gangers attack from the south. Take cover and stay in the SAME "
                 "spot for about 1 minute, shooting from cover. Wound them first, do not kill fast. Then fight "
                 "freely until the two beeps, then let go."},
    "2": {"refs": {"rA": (-400, -2700), "rB": (0, -2900), "rC": (400, -2700)},
          "combat": False,
          "cue": "FIGHT 2 - press A, then CROUCH at once. Three Powder Gangers far to the south do not know you. "
                 "Shoot one from hiding. Then hide out of their sight for 30-40 s without shooting. Then fight "
                 "freely until the two beeps, then let go."},
    "3": {"refs": {"rA": (-500, -1800), "rB": (0, -2100), "rC": (500, -1800)},
          "combat": True,
          "cue": "FIGHT 3 - press A. Three Powder Gangers attack from the south. Go behind a building corner out of "
                 "their sight and stay there. Do NOT shoot for 40 s: watch whether they come around or search. "
                 "Then fight. Do not loot. At the two beeps let go and stay in the game."},
    # set 4 (2026-12-01, step 2): set 3 with rC where `place` found open ground; at set 3's (500, -1800) the
    # engine moved him to 799 units from the player (inside a building's collision), which made the "blink"
    "4": {"refs": {"rA": (-500, -1800), "rB": (0, -2100), "rC": (500, -1200)},
          "combat": True,
          "cue": "FIGHT 4 - press A. Three Powder Gangers attack from the south. Go behind a building corner out of "
                 "their sight and stay there. Do NOT shoot for 40 s: watch whether they come around or search. "
                 "Then fight. Do not loot. At the two beeps let go and stay in the game."},
    # set 5 (2026-12-01, step 3, the engine's squad layer): set 4's spots and a fourth man, so that two men get
    # the flank role when all four carry guns (docs/feature-plan.md, F3, "The engine's squad layer")
    # step 3's cue (fights A to C): "... hold ONE spot for 30 s without shooting. Then go behind a building corner
    # out of their sight and wait 20 s. Then fight. ..."; step 4's fight D waits 45 s, for the search
    "5": {"refs": {"rA": (-500, -1800), "rB": (0, -2100), "rC": (500, -1200), "rD": (250, -2400)},
          "combat": True, "seconds": 150.0,
          # every cue of sets 1 to 5 (230 to 330 characters) is missing from ConsoleOut.txt and never showed in
          # the game (the user, 2026-12-01: only the closing "Done" box came); the 30-character closing box did.
          # A long pasted line is lost, so a cue stays under 100 characters and the full steps go in the chat
          "cue": "FIGHT D - press A. Open spot 30 s, no shooting. Then behind a corner 45 s. Then fight."},
    # sets 6 to 8 (step 4): Claude drives, no cue box; see the module's text
    "6": {"refs": dict(GANGERS5), "near": {"ncrA": (-150, 0), "ncrB": (150, 0)}, "near_base": TROOPER,
          "teammates": True, "combat": True, "seconds": 120.0, "cue": None},
    "7": {"refs": dict(GANGERS5, gkoE=(0, -1500)), "base": GECKO, "combat": True, "seconds": 90.0, "cue": None,
          "hurt_at": 30.0},
    "8": {"refs": dict(GANGERS5), "near": {"ncrA": (-450, 400), "ncrB": (-150, 400), "ncrC": (150, 400), "ncrD": (450, 400)},
          "near_base": TROOPER, "combat": "sides", "seconds": 120.0, "cue": None, "hurt_at": 60.0,
          "player_aside": (-600.0, 110.0)},
    # set 9 (step 5): rC and rD released at 6 s of the recording, after the pair's first pick
    "9": {"refs": dict(GANGERS5), "combat": True, "seconds": 60.0, "cue": None,
          "late": ("rC", "rD"), "late_at": 6.0},
    # set 10 (step 6, plugin version 24's measurement): the four gangers released together, hurt to a quarter at
    # 30 s, so the log shows each man's ratio before and after; 90 s
    "10": {"refs": dict(GANGERS5), "combat": True, "seconds": 90.0, "cue": None, "hurt_at": 30.0},
    # set 11 (step 7, plugin version 25, `[Squad] bWeighOnSight`): one ganger alone at set 5's rB, straight ahead
    # of the player, nobody hurt; 60 s: does a lone man weighed at sight give way?
    "11": {"refs": {"rB": GANGERS5["rB"]}, "combat": True, "seconds": 60.0, "cue": None},
    # set 12 (F7, plugin version 34): four Jackal Gang Member bases with `E` lines, so each can become a rival
    "12": {"refs": dict(GANGERS5), "base": JACKALS["rA"], "bases": dict(JACKALS), "combat": True, "seconds": 40.0,
           "cue": None},
}
DYN_EACH, STIM_EACH = 3, 1   # sets 4 and 5: each man is given dynamite and Stimpaks up to these counts
END_CUE = "Done - go back to Claude Code."
# candidate spots after the set's own one, as steps from it: nearer the player (+y, the player faces -y), then
# west (-x; the picture of set 3 shows open ground right of the view's centre, buildings on the left)
STEPS = ((0, 300), (0, 600), (-300, 0), (-300, 300), (-600, 300), (-600, 600), (300, 300))
MAX_DZ, MIN_DIST, MIN_APART = 150.0, 1000.0, 300.0


def con(out: Path, name: str, g: Game, cmds: list[str], label: str) -> list[str]:
    lines = wc_s3.console_lines(cmds, g, wait_s=0.8)
    with open(out / f"{name}-console.txt", "a", encoding="utf-8") as fh:
        fh.write(f"== {time.strftime('%H:%M:%S')} {label}\n" + "\n".join(lines) + "\n")
    print(f"-- {label}", flush=True)
    for ln in lines:
        if ">>" in ln or "Slot" in ln or "combat" in ln or "rror" in ln or "God Mode" in ln or "strategy" in ln:
            print(ln, flush=True)
    return lines


def unix_ms() -> float:
    """The PC's clock as unix milliseconds, as capture_clip.py and NVCombat 25 read it."""
    ft = ctypes.c_ulonglong()
    ctypes.windll.kernel32.GetSystemTimePreciseAsFileTime(ctypes.byref(ft))
    return (ft.value - 116444736000000000) / 10000.0


def note(out: Path, name: str, text: str):
    line = f"== {time.strftime('%H:%M:%S')} {text}"
    print(line, flush=True)
    with open(out / f"{name}-console.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def values(lines: list[str], cmds: list[str]) -> dict[str, float]:
    """The first '>>' value after each command's echo line in ConsoleOut.txt."""
    out, cur = {}, None
    for ln in lines:
        body = ln.split("] ", 1)[-1].strip()
        if body in cmds:
            cur = body
            continue
        if cur and cur not in out:
            if " can't see " in body:  # GetLOS prints "Spike sees Powder Ganger" or "... can't see ...", no number
                out[cur] = 0.0
            elif " sees " in body or " can see " in body:
                out[cur] = 1.0
            # IsInCombat prints the exe's "%s is in combat" or "%s is not in combat" (FalloutNV.exe 0xC34750,
            # 0xC3473C), no number; after `prid <id>` the name was empty (" is in combat", version 35's take, 19:42)
            elif body.endswith("is not in combat"):
                out[cur] = 0.0
            elif body.endswith("is in combat"):
                out[cur] = 1.0
            elif ">>" in body:
                try:
                    out[cur] = float(body.rsplit(">>", 1)[1].split()[0])
                except (ValueError, IndexError):
                    pass
    return out


def numeric_id(r: str) -> bool:
    """A reference ID that starts with a digit (001629A7, 16020914). Improved Console reads `001629A7.GetDisabled`
    as an NVSE expression and fails ("Unquoted argument ... Invalid operands for operator ."; F7 version 35's take,
    second sitting, 2026-12-06: every such line), while `prid 001629A7` and then the bare command work (F3 step 6,
    `prid 000A6763`, `GetDisabled >> 1`). Console names (rA) and IDs that start with a letter (FF000C01, F7 take 1)
    work as `<ref>.<command>`. As an argument (`player.GetDistance 001629A7`, `player.moveto 001629A7`) any ID
    works."""
    return bool(re.fullmatch(r"[0-9][0-9A-Fa-f]{7}", r))


def ref_read(out: Path, name: str, g: Game, ref: str, funcs: list[str], label: str) -> tuple[dict, list[str]]:
    """`<ref>.<f>` for each f in funcs: {f: value or None} and the console lines. A digit-leading ID goes through
    `prid <ref>`, `GetIsReference <ref>` (the pick took: 1), the bare commands, `prid player`; when the pick did not
    read 1 every value is None (the bare commands then went to another reference)."""
    if not numeric_id(ref):
        cmds = [f"{ref}.{f}" for f in funcs]
        lines = con(out, name, g, cmds, label)
        v = values(lines, cmds)
        return {f: v.get(c) for f, c in zip(funcs, cmds)}, lines
    pick = f"GetIsReference {ref}"
    cmds = [f"prid {ref}", pick] + funcs + ["prid player"]   # every echo in cmds, so no answer goes to the wrong one
    lines = con(out, name, g, cmds, f"{label} (prid {ref})")
    v = values(lines, cmds)
    if v.get(pick) != 1.0:
        note(out, name, f"prid {ref}: {pick} read {v.get(pick)}, not 1; its values are not taken")
        return {f: None for f in funcs}, lines
    return {f: v.get(f) for f in funcs}, lines


def ref_do(out: Path, name: str, g: Game, ref: str, funcs: list[str], label: str) -> bool:
    """`<ref>.<f>` for each f in funcs (commands whose answers are not read). A digit-leading ID is first picked and
    checked alone (`ref_read` with no commands), then picked again for the commands, so a pick that fails sends
    nothing to another reference. Returns False when the check failed and nothing was sent."""
    if not numeric_id(ref):
        con(out, name, g, [f"{ref}.{f}" for f in funcs], label)
        return True
    pick = f"GetIsReference {ref}"
    ok = values(con(out, name, g, [f"prid {ref}", pick, "prid player"], f"{label}: pick {ref}?"),
                [f"prid {ref}", pick, "prid player"]).get(pick) == 1.0
    if not ok:
        note(out, name, f"prid {ref} did not pick it ({pick} not 1): {'; '.join(funcs)} NOT sent")
        return False
    con(out, name, g, [f"prid {ref}"] + funcs + ["prid player"], f"{label} (prid {ref})")
    return True


def god_on(out: Path, name: str, g: Game) -> bool:
    for _ in range(2):
        txt = " ".join(con(out, name, g, ["tgm"], "tgm"))
        if "God Mode enabled" in txt:
            return True
        if "God Mode disabled" not in txt:
            break
    note(out, name, "tgm: 'God Mode enabled.' not read; check in the game before the fight")
    return False


def check_near(out: Path, name: str, g: Game, r: str, x: float, y: float) -> dict:
    """A trooper near the player (sets 6 and 8): move, settle, read only the height and the distance."""
    con(out, name, g, [f"{r}.moveto player {x} {y} 0"], f"{r} to {x} {y}")
    time.sleep(3.0)
    cmds = [f"{r}.GetPos Z", "player.GetPos Z", f"{r}.GetDistance player"]
    v = values(con(out, name, g, cmds, f"{r} check"), cmds)
    z, pz, dist = (v.get(c) for c in cmds)
    res = {"offset": [x, y], "los": None, "z": z, "player_z": pz, "dist": dist}
    res["dz"] = None if z is None or pz is None else round(z - pz, 1)
    res["ok"] = res["dz"] is not None and abs(res["dz"]) <= MAX_DZ
    note(out, name, f"{r} at {x} {y}: dz {res['dz']} dist {dist} -> {'ok' if res['ok'] else 'NOT ok'}")
    return res


def check(out: Path, name: str, g: Game, r: str, x: float, y: float) -> dict:
    """Move r to the offset, let it settle, read whether it stands in open ground."""
    con(out, name, g, [f"{r}.moveto player {x} {y} 0"], f"{r} to {x} {y}")
    time.sleep(3.0)
    # the player's line of sight to him: the player faces south toward the men; a placed man faces the player's
    # heading (away from the player), and `rX.GetLOS player` gave "can't see" at every spot on 2026-12-01
    cmds = [f"player.GetLOS {r}", f"{r}.GetPos Z", "player.GetPos Z", f"{r}.GetDistance player",
            f"{r}.IsInCombat"]
    v = values(con(out, name, g, cmds, f"{r} check"), cmds)
    los, z, pz, dist = (v.get(c) for c in cmds[:4])
    res = {"offset": [x, y], "los": los, "z": z, "player_z": pz, "dist": dist, "in_combat": v.get(cmds[4])}
    res["dz"] = None if z is None or pz is None else round(z - pz, 1)
    res["ok"] = (los == 1.0 and res["dz"] is not None and abs(res["dz"]) <= MAX_DZ
                 and dist is not None and dist >= MIN_DIST)
    note(out, name, f"{r} at {x} {y}: los {los} dz {res['dz']} dist {dist} -> {'ok' if res['ok'] else 'NOT ok'}")
    return res


LOAD_START_WAIT = 30.0   # s for NVCombat.log's "a load starts" after the console line
LOAD_TRIES = 2
LOAD_RESET_WAIT = 600.0  # s for the "state reset" after the start (run 5, 2026-12-06: 332 s; 300 s was short)
NO_RIVAL_WAIT = 40.0  # s after "a load starts" that stand for "rival load:" when no such line came (bLog 0)
COUT_QUIET = 8.0    # s without growth of ConsoleOut.txt, after the signal, before the console key
CLOSE_LATEST = 90.0  # s after the signal when the console key is pressed even if ConsoleOut.txt still grows
CLOSE_WAIT = 30.0   # s for the "state reset" after a console key press before the next one
CLOSE_TRIES = 3


def load_save(out: Path, name: str, g: Game, save: str) -> bool:
    """`load <save>` by console, then `tgm` (a save does not keep it); returns whether "God Mode enabled." was read.
    The load must show as a new "a load starts" line in NVCombat.log within LOAD_START_WAIT s; else the line is
    typed again, LOAD_TRIES times in all, and then the command stops (SystemExit) before anything else is typed.
    F7 take 1 run 4 (2026-12-05): the console got "v" in place of `load F3Lab` (the paste's Ctrl was lost), nothing
    loaded, and the old wait went on after 150 s as it did after every load, so the take ran in the user's own save.
    Then up to LOAD_RESET_WAIT s for the next "state reset": a console load of F3Lab took 148 to 152 s from "a load
    starts" in F7 take 1 runs 1 to 3 (21 to 93 s in F3), 332 s in run 5. After it the load's "rival load:" line (plugin version 34)
    is written into the notes as read; a missing one is noted too. Then 3 s for the world to settle.
    Since 2026-12-06 the wait closes the console itself after the load (the comment in the body says why). Its
    signal is the load's "rival load:" line, or, when no such line has come, the moment NO_RIVAL_WAIT s after "a
    load starts" was seen (since 2026-12-07). Until then a load without the line waited the whole LOAD_RESET_WAIT with
    the console open and the game paused: the copy has [Rival] bLog 0, so sitting 6's three console loads of L2219
    (2026-12-07) took 14 to 19 s and their "state reset" came 631 s after "a load starts" (docs/feature-plan.md,
    F7, "The load crash, sitting 6 read", item 6). 40 s: the loads take 14 to 19 s, a key pressed inside the loading
    screen is lost, and the next press comes CLOSE_WAIT s later. Each press's note names its signal."""
    def text() -> str:
        try:
            return fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""
    t0 = text()
    if not t0:
        note(out, name, f"NVCombat.log not readable ({fd.PLUGIN_LOG}); the load cannot be checked: stop")
        raise SystemExit(f"NVCombat.log not readable; load {save} not typed")
    starts0, resets0 = t0.count("a load starts"), t0.count("state reset")
    started, t_load, t_started = False, time.perf_counter(), 0.0
    for i in range(1, LOAD_TRIES + 1):
        t_load = time.perf_counter()
        g.console([f"load {save}"])
        note(out, name, f"load {save} (try {i} of {LOAD_TRIES})")
        while time.perf_counter() - t_load < LOAD_START_WAIT:
            time.sleep(1.0)
            if text().count("a load starts") > starts0:
                started, t_started = True, time.perf_counter()
                break
        if started:
            note(out, name, f"'a load starts' in NVCombat.log {time.perf_counter() - t_load:.1f} s after the line")
            break
        note(out, name, f"no 'a load starts' in NVCombat.log within {LOAD_START_WAIT:.0f} s: the line did not "
             "arrive (ConsoleHistory.txt in the game folder shows what the console got)")
    if not started:
        note(out, name, f"load {save} did not start after {LOAD_TRIES} tries: stop; nothing else typed")
        raise SystemExit(f"load {save} did not start after {LOAD_TRIES} tries")
    # The console stays open after a console load (its close key is lost in the loading screen), and an open
    # console pauses the game: no camera frame, so no "state reset", until the console is closed. F7 take 1 runs 1
    # to 8 and version 35's take (2026-12-06): the reset came 3 s after this function's late console key in every
    # console load (150, 330 and 630 s), and version 35's take was killed at 437 s as a freeze. So once the load's
    # "rival load:" line is there and ConsoleOut.txt has stopped growing (the scripts after a load write there, then
    # pause with the game), the console key is pressed, at most CLOSE_TRIES times CLOSE_WAIT s apart. With [Rival]
    # bLog 0 no "rival load:" line comes; then NO_RIVAL_WAIT s after "a load starts" is the signal in its place.
    cout = fd.GAME_DIR / "ConsoleOut.txt"

    def cout_size() -> int:
        try:
            return cout.stat().st_size
        except OSError:
            return -1
    reset, presses, t_sig, sig, size, t_size = False, 0, None, "", cout_size(), time.perf_counter()
    t_press = 0.0
    while time.perf_counter() - t_load < LOAD_START_WAIT + LOAD_RESET_WAIT:
        time.sleep(1.0)
        now, s = time.perf_counter(), cout_size()
        if s != size:
            size, t_size = s, now
        if text().count("state reset") > resets0:
            reset = True
            note(out, name, f"state reset in NVCombat.log {now - t_load:.1f} s after the line"
                 + (f", after {presses} console key press(es)" if presses else ""))
            break
        if t_sig is None and "rival load:" in text()[len(t0):]:
            t_sig, sig = now, "'rival load:'"
        elif t_sig is None and now - t_started >= NO_RIVAL_WAIT:
            t_sig, sig = now, f"no 'rival load:' line {NO_RIVAL_WAIT:.0f} s after 'a load starts'"
        if t_sig is None or presses >= CLOSE_TRIES:
            continue
        quiet = now - t_size >= COUT_QUIET and now - t_sig >= COUT_QUIET
        if (presses == 0 and (quiet or now - t_sig >= CLOSE_LATEST)) or \
                (presses and now - t_press >= CLOSE_WAIT):
            g.key("0xA3", 0.1)
            presses, t_press = presses + 1, now
            note(out, name, f"console key {presses} of {CLOSE_TRIES} pressed {now - t_load:.1f} s after the line "
                 f"({now - t_sig:.1f} s after the signal, {sig}; ConsoleOut.txt still for {now - t_size:.1f} s)")
    else:
        note(out, name, f"no new 'state reset' in NVCombat.log within {LOAD_RESET_WAIT:.0f} s "
             f"({presses} console key presses); going on")
    time.sleep(1.0)
    new = text()[len(t0):]
    rl = [ln.strip() for ln in new.splitlines() if "rival load:" in ln]
    note(out, name, ("after the load: " + " | ".join(rl)) if rl else "after the load: no 'rival load:' line")
    time.sleep(2.0)
    if not reset:
        g.key("0xA3", 0.1)  # the console stays open after a load (the old way, when no reset came)
    time.sleep(1.5)
    fd.shot(str(out / f"{name}_loaded.png"), exe="FalloutNV.exe", scale=0.5)
    return god_on(out, name, g)


def cmd_place(a):
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    s = SETS[a.set]
    name = f"fight{a.set}"
    g = Game()
    god = None
    if a.load:
        god = load_save(out, name, g, "F3Lab")
        # step 5b, item 1 (2026-12-02): shooting the lamp 000A6763 crashed the game with the layer off; the list's
        # patch gave the lamp a collision tree that names triangles its data lacks (step 7, crash 1, read). Since
        # then `[NoDelete] MU Collision Fixes` puts the game's own lamp back, so the lamps stay on unless asked.
        if a.lamp_off:
            lamp = " ".join(con(out, name, g, ["prid 000A6763", "disable", "GetDisabled", "prid player"], "lamp off"))
            note(out, name, "lamp 000A6763 " + ("disabled" if "GetDisabled >> 1" in lamp else "NOT confirmed disabled"))
    state ={"set": a.set, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "tgm": god, "refs": {}}
    # 2026-12-01: after the step's first fight the player weighed 188.15 against a carry weight of 175, so he
    # could only walk; read it now and lift the limit the same way in every fight
    wc = ["player.GetAV CarryWeight", "player.GetAV InventoryWeight"]
    # the worn body armour: a faction's outfit is its disguise (step 1); F3Lab has Leather Armor
    w = values(con(out, name, g, wc + ["player.GetEquippedObject 2"], "weight and armour"), wc)
    state["carry"], state["inventory"] = w.get(wc[0]), w.get(wc[1])
    if state["carry"] is not None and state["inventory"] is not None and state["inventory"] > state["carry"] - 10:
        add = int(state["inventory"] - state["carry"]) + 50
        con(out, name, g, [f"player.ModAV CarryWeight {add}"] + wc, "weight raised")
        state["carry_added"] = add
    # F7 take 1 run 6 (2026-12-06): the fight left the player a few hundred units east of the lab spot, and the walk
    # south from there ended in a dead-end gap between two buildings (walk_after.png), so no trail point lay 1500 units
    # away; `watch --start <this json>` puts him back on this spot and heading before the walk
    sp = PLAYER_SPOT
    spv = values(con(out, name, g, sp, "the player's spot"), sp)
    state["player"] = {k: spv.get(c) for k, c in zip(("x", "y", "z", "heading"), sp)}
    taken: list[tuple[float, float]] = []
    base = s.get("base", PG)
    for r, (x0, y0) in s["refs"].items():
        b = s.get("bases", {}).get(r, base)   # set 12: a base per man
        con(out, name, g, [f"ref {r} = player.placeatme {b} 1", f"{r}.SetRestrained 1"], f"place {r}")
        tried, best = [], None
        for dx, dy in ((0, 0),) + STEPS:
            x, y = x0 + dx, y0 + dy
            if any(((x - tx) ** 2 + (y - ty) ** 2) ** 0.5 < MIN_APART for tx, ty in taken):
                continue
            res = check(out, name, g, r, x, y)
            tried.append(res)
            if res["ok"]:
                best = res
                break
        if not tried:  # every candidate too near a man placed before: take the set's own spot
            tried.append(check(out, name, g, r, x0, y0))
            best = tried[0] if tried[0]["ok"] else None
        if best is None:  # none passed: leave him at the spot that saw the player, else the set's own spot
            best = next((t for t in tried if t["los"] == 1.0), tried[0])
            if best is not tried[-1]:
                con(out, name, g, [f"{r}.moveto player {best['offset'][0]} {best['offset'][1]} 0"], f"{r} back")
            note(out, name, f"{r}: NO spot passed; left at {best['offset']}; move him by hand before go")
        taken.append(tuple(best["offset"]))
        state["refs"][r] = {"spot": best, "tried": tried}
    # sets 6 and 8: troopers near the player; a spot that fails the height check is moved toward the player
    for r, (x0, y0) in s.get("near", {}).items():
        con(out, name, g, [f"ref {r} = player.placeatme {s['near_base']} 1", f"{r}.SetRestrained 1"], f"place {r}")
        tried = []
        for f in (1.0, 0.5):
            tried.append(check_near(out, name, g, r, x0 * f, y0 * f))
            if tried[-1]["ok"]:
                break
        else:
            note(out, name, f"{r}: NO spot passed the height check; move him by hand before go")
        state["refs"][r] = {"spot": tried[-1], "tried": tried, "near": True}
        if s.get("teammates"):
            con(out, name, g, [f"{r}.SetPlayerTeammate 1"], f"{r} teammate")
            # step 5: read whether it took (1 is wanted)
            tm = [f"{r}.GetPlayerTeammate"]
            got = values(con(out, name, g, tm, f"{r} teammate read"), tm).get(tm[0])
            state["refs"][r]["teammate"] = got
            note(out, name, f"{r}.GetPlayerTeammate: {got} -> {'ok' if got == 1.0 else 'NOT a teammate'}")
    if s.get("hurt_at"):
        # the health each one has as placed: `go` takes three quarters of it at the set's time
        hc = [f"{r}.GetAV Health" for r in s["refs"]]
        hv = values(con(out, name, g, hc, "health as placed"), hc)
        state["health"] = {r: hv.get(f"{r}.GetAV Health") for r in s["refs"]}
        note(out, name, "health as placed: " + ", ".join(f"{r} {h}" for r, h in state["health"].items()))
    if a.set in ("4", "5", "6", "8", "9", "10"):
        cnt =[f"{r}.GetItemCount {i}" for r in s["refs"] for i in (DYN, STIM)]
        v = values(con(out, name, g, cnt, "counts as placed"), cnt)
        add = []
        for r in s["refs"]:
            for item, want in ((DYN, DYN_EACH), (STIM, STIM_EACH)):
                have = int(v.get(f"{r}.GetItemCount {item}", want))
                if have < want:
                    add.append(f"{r}.AddItem {item} {want - have}")
        if add:
            con(out, name, g, add, "counts made equal")
        state["added"] = add
    before = []
    for r in s["refs"]:
        if s.get("base", PG) == PG:
            before += [f"{r}.GetItemCount {DYN}", f"{r}.GetItemCount {STIM}", f"{r}.GetEquippedObject 5"]
    for r in s.get("near", {}):
        before += [f"{r}.GetEquippedObject 5", f"{r}.GetAV Health"]
    if before:
        con(out, name, g, before, "before")
    if s.get("player_aside"):
        # set 8: the player out of the line between the two sides, facing both
        dx, heading = s["player_aside"]
        pc = ["player.GetPos X", "player.GetPos Y", "player.GetPos Z"]
        pv = values(con(out, name, g, pc, "player before the move"), pc)
        px = pv.get(pc[0])
        if px is None:
            note(out, name, "player.GetPos X not read; the player was NOT moved aside; move him by hand before go")
        else:
            con(out, name, g, [f"player.SetPos X {px + dx:.1f}", f"player.SetAngle Z {heading:.0f}"], "player aside")
            time.sleep(2.0)
            pv2 = values(con(out, name, g, pc, "player after the move"), pc)
            state["player_aside"] = {"before": pv, "after": pv2}
            dz = (None if pv2.get(pc[2]) is None or pv.get(pc[2]) is None else round(pv2[pc[2]] - pv[pc[2]], 1))
            note(out, name, f"player moved {dx:.0f} in x, facing {heading:.0f}; height change {dz}")
    fd.shot(str(out / f"{name}_placed.png"), exe="FalloutNV.exe", scale=0.5)
    # the player's body hides a man ahead-left in third person: one picture in first person (F), then back
    g.key("0x46", 0.1)
    time.sleep(2.0)
    fd.shot(str(out / f"{name}_placed_fp.png"), exe="FalloutNV.exe", scale=0.5)
    g.key("0x46", 0.1)
    time.sleep(1.5)
    (out / f"{name}-place.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
    print("\nspots:", flush=True)
    for r, v in state["refs"].items():
        b = v["spot"]
        print(f"  {r}: {b['offset']} los {b['los']} dz {b['dz']} dist {b['dist']} "
              f"{'ok' if b['ok'] else 'NOT ok'} (tried {len(v['tried'])})", flush=True)
    print(f"tgm: {god}; read {name}_placed.png before go", flush=True)


def cmd_go(a):
    out: Path = a.out
    s = SETS[a.set]
    name = f"fight{a.set}"
    g = Game()
    near = list(s.get("near", {}))
    # set 9: the late men stay held until `late_at` of the recording (0: released with the others)
    late_at = a.late_at if a.late_at is not None else s.get("late_at")
    late_refs = [r for r in s.get("late", ()) if late_at]
    first = [r for r in s["refs"] if r not in late_refs]
    rel = [f"{r}.SetRestrained 0" for r in first + near]
    if s["combat"] == "sides":
        # set 8: each trooper on one ganger and back, nobody on the player
        for t, r in zip(near, s["refs"]):
            rel += [f"{t}.StartCombat {r}", f"{r}.StartCombat {t}"]
    elif s["combat"]:
        rel += [f"{r}.StartCombat player" for r in first]
    late = [c for r in late_refs for c in (f"{r}.SetRestrained 0", f"{r}.StartCombat player")]
    g.console(rel)
    note(out, name, "released: " + "; ".join(rel))
    t_rel = time.perf_counter()
    seconds = a.seconds if a.seconds is not None else s.get("seconds", 60.0)
    hurt_at = a.hurt_at if a.hurt_at is not None else s.get("hurt_at")
    hurt = []
    if hurt_at:
        health = json.loads((out / f"{name}-place.json").read_text(encoding="utf-8")).get("health", {})
        hurt = [f"{r}.DamageAV Health {0.75 * h:.1f}" for r, h in health.items() if h]
        if not hurt:
            note(out, name, "hurt: no health was read at placing; nothing will be typed")
    if a.fgs:
        # step 3, fight C: start the strategy by the console (ForceGroupStrategy); it needs the actor in combat
        r0 = next(iter(s["refs"]))
        for i in range(3):
            txt = " ".join(con(out, name, g, [f"{r0}.fgs {a.fgs}"], f"fgs try {i + 1}"))
            if "Group strategy set to" in txt:
                note(out, name, f"fgs {a.fgs}: set")
                break
            if "not in combat" not in txt:
                note(out, name, f"fgs {a.fgs}: no known answer; see the console lines")
                break
            time.sleep(1.0)
        else:
            note(out, name, f"fgs {a.fgs}: still 'not in combat' after 3 tries")
    rec = Rec(out, name, seconds)
    if s["cue"]:
        g.console([f'MessageBoxEx "{s["cue"]}"'])
        rec.note("cue shown", "cue")
    # timed console lines (`hurt`, `late`); the time counts from the recording's start, which the video shows
    timed = []
    if hurt and hurt_at:
        timed.append((hurt_at, "hurt", hurt))
    if late:
        timed.append((late_at, "late", late))
    if a.ini:
        timed.append((a.ini_at, "ini", a.ini))
    for at, kind, cmds in sorted(timed, key=lambda e: e[0]):
        time.sleep(max(0.0, at - (time.perf_counter() - rec.t0)))
        rec.note(f"{kind}: " + "; ".join(cmds), kind)
        if kind == "ini":
            # F7 (set 12): keys into the copy's INI, which the plugin reads again within half a second; a still 2 s
            # later shows the corner message
            nvc_ini.set_values({tuple(p.split("=", 1)[0].split(".", 1)): p.split("=", 1)[1] for p in cmds},
                               nvc_ini.ini_path(a.mo2, "[NoDelete] MU NVCombat"))
            note(out, name, f"ini written at {time.perf_counter() - rec.t0:.1f} s of the recording: " + "; ".join(cmds))
            time.sleep(2.0)
            fd.shot(str(out / f"{name}_ini.png"), exe="FalloutNV.exe", scale=0.5)
            note(out, name, f"still {name}_ini.png at {time.perf_counter() - rec.t0:.1f} s of the recording")
            continue
        pc0 = unix_ms()
        g.console(cmds)
        pc1 = unix_ms()
        rec.note(f"{kind} typed", f"{kind}_done")
        # version 25: the PC's clock round the typing, to check the video's clock (F3, "Version 25, the design")
        note(out, name, f"{kind} typed at {time.perf_counter() - rec.t0:.1f} s of the recording (PC unix ms "
                        f"{pc0:.0f} to {pc1:.0f}): " + "; ".join(cmds))
    # read the counts as soon as the recorder has stopped and before the mux: on 2026-12-01 both readings after
    # the mux failed (the window picture of the console check timed out after 20 s). Until step 3 the wait was
    # `seconds - 0.4` after the cue box, which came about 1 to 2 s after the recording's start
    time.sleep(max(0.0, seconds + 1.5 - (time.perf_counter() - rec.t0)))
    note(out, name, f"recording over, {time.perf_counter() - t_rel:.1f} s after the release")
    # version 25: the video's clock (capture_clip.py, watch_first_bytes). With NVCombat's clock lines a log time
    # maps to the video: video t = PC time - first frame, the first frame at or before `first_bytes_unix_ms`.
    clock = Path(rec.base + ".clock.json")
    try:
        c = json.loads(clock.read_text(encoding="utf-8"))
        note(out, name, f"video clock: ffmpeg started at PC unix ms {c['ffmpeg_start_unix_ms']}, its first bytes "
                        f"at {c['first_bytes_unix_ms']} (the first frame at or before)")
    except (OSError, ValueError, KeyError) as e:
        note(out, name, f"video clock: no {clock.name} ({type(e).__name__})")
    after = []
    for r in s["refs"]:
        if s.get("base", PG) == PG:
            after += [f"{r}.GetItemCount {DYN}", f"{r}.GetItemCount {STIM}"]
        after += [f"{r}.GetDead", f"{r}.GetAV Health", f"{r}.IsInCombat", f"{r}.GetDistance player"]
    for r in near:
        after += [f"{r}.GetDead", f"{r}.GetAV Health", f"{r}.IsInCombat", f"{r}.GetDistance player"]
    try:
        con(out, name, g, after, "after")
    except Exception as e:  # 2026-12-01, set 3: the window picture timed out 1 s after the recorder stopped
        note(out, name, f"after failed ({type(e).__name__}); again in 10 s")
        time.sleep(10)
        con(out, name, g, after, "after (2nd)")
    # the end cue comes before the mp4 encode (step 5, 2026-12-01: the encode of a 150 s take ran over 10 min,
    # and the user had gone to the terminal, where the cue's keys would have landed)
    if a.end:
        g.console([f'MessageBoxEx "{END_CUE}"'])
        note(out, name, "end cue shown")
    rec.finish({"set": a.set, "refs": s["refs"], "near": s.get("near", {}), "hurt": hurt,
                "late": late, "late_at": late_at if late else None})
    note(out, name, frozen_note(out / f"{name}.mp4"))


def frozen_spans(clip: Path, min_s: float = 3.0) -> list[tuple[float, float | None]]:
    """Spans of the clip whose picture does not change for min_s or more (ffmpeg freezedetect): (start, end),
    end None when it lasts to the clip's end. On 2026-12-06 (F7 take 1, run 5) the window capture stopped
    delivering frames at 18 s of a 40 s take while the game ran on; the clip then repeats the last frame."""
    import subprocess
    r = subprocess.run([fd.ffmpeg_win(), "-hide_banner", "-i", str(clip), "-map", "0:v",
                        "-vf", f"freezedetect=n=0.001:d={min_s}", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=fd.NO_WINDOW)
    spans: list[tuple[float, float | None]] = []
    for m in re.finditer(r"freeze_(start|end): ([\d.]+)", r.stderr):
        if m.group(1) == "start":
            spans.append((float(m.group(2)), None))
        elif spans:
            spans[-1] = (spans[-1][0], float(m.group(2)))
    return spans


def frozen_note(clip: Path) -> str:
    if not clip.exists():
        return f"frozen picture: no {clip.name} to check"
    spans = frozen_spans(clip)
    if not spans:
        return f"frozen picture: none of 3 s or more in {clip.name}"
    txt = ", ".join(f"{s0:.1f} s to {'the end' if s1 is None else f'{s1:.1f} s'}" for s0, s1 in spans)
    return (f"frozen picture in {clip.name}: {txt} (the window capture got no frames; the log is the record "
            f"for that time)")


def cmd_walk(a):
    """Shift+W (a walk, "always run" being on) or W alone (--run) for a.seconds, a still before and after."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    fd.shot(str(out / "walk_before.png"), exe="FalloutNV.exe", scale=0.5)
    keys = [fd.VK_W] if a.run else [fd.VK_LSHIFT, fd.VK_W]
    note(out, "walk", f"{'run' if a.run else 'walk'} forward {a.seconds:g} s")
    g.change_keys([], keys)
    try:
        time.sleep(a.seconds)
    finally:
        g.change_keys(list(reversed(keys)), [])
    note(out, "walk", "keys released")
    time.sleep(1.0)
    fd.shot(str(out / "walk_after.png"), exe="FalloutNV.exe", scale=0.5)


def cmd_kill(a):
    """`<ref>.kill` for each reference (console name or reference ID), then `GetDead`."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    for r in a.refs:
        if a.skip_ref:
            # F7 take 1 run 3 (2026-12-05): the put-away original read GetDisabled 0 three minutes after Disable and
            # MarkForDelete, and KillActor on it answered 0.00 and did nothing; name the original by its ID instead
            rv, lines = ref_read(out, "kill", g, r, [f"GetIsReference {a.skip_ref}"], f"{r} is {a.skip_ref}?")
            v = rv[f"GetIsReference {a.skip_ref}"]
            if v == 1.0:
                note(out, "kill", f"{r}: is {a.skip_ref}, the put-away original; left alone")
                continue
            gone = f"INVALID OBJECT REFERENCE '{a.skip_ref.upper()}'"
            if v is None and any(gone in ln.upper() for ln in lines):
                # F7 take 1 run 7 (2026-12-06): the console cannot compile a line that names an ID the game no longer
                # has; the original was deleted after MarkForDelete (it answered "requires a reference" since 14:37:48)
                note(out, "kill", f"{r}: {a.skip_ref} no longer exists in the game (the console cannot name it), so "
                                  f"{r} is not it; killed")
            elif v is None:
                note(out, "kill", f"{r}: GetIsReference not read")
        if a.skip_disabled:
            v = ref_read(out, "kill", g, r, ["GetDisabled"], f"{r} disabled?")[0]["GetDisabled"]
            if v == 1.0:
                note(out, "kill", f"{r}: disabled; left alone")
                continue
            if v is None:
                note(out, "kill", f"{r}: GetDisabled not read; killed anyway")
        ref_do(out, "kill", g, r, ["kill"], f"kill {r}")
    time.sleep(1.0)
    dead = {r: ref_read(out, "kill", g, r, ["GetDead"], f"{r} dead?")[0]["GetDead"] for r in a.refs}
    note(out, "kill", "GetDead: " + ", ".join(f"{r} {d}" for r, d in dead.items()))


def cmd_still(a):
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    fd.shot(str(out / f"{a.name}.png"), exe="FalloutNV.exe", scale=0.5)
    note(out, "still", f"{a.name}.png")


def cmd_console(a):
    """The lines as typed, the console's answers kept in <out>/console-console.txt and printed."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    for ln in con(out, "console", g, a.lines, "console"):
        print(ln, flush=True)


def face(out: Path, g: Game, ref: str):
    """Turn the player toward a reference (its heading from the two positions, 0 north, clockwise), then a still
    (face_<ref>.png) that shows him in view; F7 take 1's had no crosshair and no name (the weapon put away)."""
    me = player_xy(out, "face", g, "the player's position")
    rv = ref_read(out, "face", g, ref, ["GetPos X", "GetPos Y"], f"position of {ref}")[0]
    if me is None or rv["GetPos X"] is None or rv["GetPos Y"] is None:
        note(out, "face", "a position was not read; the player was NOT turned")
        return
    h = math.degrees(math.atan2(rv["GetPos X"] - me[0], rv["GetPos Y"] - me[1])) % 360.0
    con(out, "face", g, [f"player.SetAngle Z {h:.0f}"], f"face {ref}")
    time.sleep(1.0)
    fd.shot(str(out / f"face_{ref}.png"), exe="FalloutNV.exe", scale=0.5)
    note(out, "face", f"turned to {h:.0f} degrees toward {ref}; still face_{ref}.png")


def cmd_face(a):
    a.out.mkdir(parents=True, exist_ok=True)
    face(a.out, Game(), a.ref)


PLAYER_SPOT = ["player.GetPos X", "player.GetPos Y", "player.GetPos Z", "player.GetAngle Z"]


def player_xy(out: Path, name: str, g: Game, label: str) -> tuple[float, float] | None:
    pc = PLAYER_SPOT[:2]
    v = values(con(out, name, g, pc, label), pc)
    return None if any(v.get(c) is None for c in pc) else (v[pc[0]], v[pc[1]])


def to_start(out: Path, name: str, g: Game, place_json: Path) -> tuple[float, float] | None:
    """Puts the player on the spot and heading `place` read after the load (its json's "player"); returns where he
    stands then, or None when the json has no spot or the position was not read (the walk starts where he is)."""
    try:
        st = json.loads(Path(place_json).read_text(encoding="utf-8")).get("player") or {}
    except (OSError, ValueError) as e:
        note(out, name, f"{place_json} not read ({e}); the walk starts where the player stands")
        return None
    if any(st.get(k) is None for k in ("x", "y", "z", "heading")):
        note(out, name, f"{place_json} has no player spot; the walk starts where the player stands")
        return None
    was = player_xy(out, name, g, "the player before the move to the start")
    # Z a little above the spot: he drops onto the ground, never into it
    con(out, name, g, [f"player.SetPos X {st['x']:.1f}", f"player.SetPos Y {st['y']:.1f}",
                       f"player.SetPos Z {st['z'] + 20:.1f}", f"player.SetAngle Z {st['heading']:.0f}"], "to the start")
    time.sleep(2.0)
    now = player_xy(out, name, g, "the player at the start")
    if now is None:
        note(out, name, "the player's position after the move was not read")
        return None
    off = math.hypot(now[0] - st["x"], now[1] - st["y"])
    moved = "?" if was is None else f"{math.hypot(now[0] - was[0], now[1] - was[1]):.0f}"
    note(out, name, f"back on place's spot: moved {moved} units, now {off:.0f} from the spot, facing {st['heading']:.0f}")
    return now


def cmd_watch(a):
    """Follows NVCombat.log for a.seconds from its present end: every line with "rival" goes to
    <out>/watch-console.txt; each "rival message:" line gets a still (msg_<n>.png) at once and two more 3 and 6 s
    later (msg_<n>_3s.png, msg_<n>_6s.png); with --face, the first
    "rival hunt:" line at 1500 units or less turns the player toward the rival of the last "returns" line (`face`).
    Stops early after a line with " is dead;"."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game() if a.face or a.walk else None
    start = to_start(out, "watch", g, a.start) if a.walk and a.start else None
    log = fd.PLUGIN_LOG
    pos = log.stat().st_size if log.exists() else 0
    rest, shots, rival, faced = "", 0, None, False
    late = []   # (perf_counter time, still name) of the later stills of messages
    t0 = time.perf_counter()
    note(out, "watch", f"following {log} for {a.seconds:g} s")
    keys = [fd.VK_LSHIFT, fd.VK_W]
    walking = bool(a.walk)
    if walking:   # --walk: Shift+W held for the first a.walk seconds ("always run" is on, so a walk)
        fd.shot(str(out / "walk_before.png"), exe="FalloutNV.exe", scale=0.5)
        g.change_keys([], keys)
        note(out, "watch", f"walk forward {a.walk:g} s")
    try:
        while time.perf_counter() - t0 < a.seconds:
            time.sleep(0.5)
            for due, name in [x for x in late if x[0] <= time.perf_counter()]:
                late.remove((due, name))
                fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=0.5)
                note(out, "watch", f"still {name}.png")
            if walking and time.perf_counter() - t0 >= a.walk:
                g.change_keys(list(reversed(keys)), [])
                walking = False
                note(out, "watch", "walk over, keys released")
                fd.shot(str(out / "walk_after.png"), exe="FalloutNV.exe", scale=0.5)
                if start:   # the plugin takes the return's point from the walk's trail: 1500 units or more are needed
                    end = player_xy(out, "watch", g, "the player after the walk")
                    note(out, "watch", "the walk: " + ("position not read" if end is None else
                         f"{math.hypot(end[0] - start[0], end[1] - start[1]):.0f} units in a straight line from its start"))
            try:
                data = log.read_bytes()
            except OSError:
                continue
            if len(data) < pos:   # a new log: the game started again
                pos, rest = 0, ""
            text = rest + data[pos:].decode("utf-8", errors="replace")
            pos = len(data)
            parts = text.split("\n")
            rest = parts.pop()    # a line not ended yet
            dead = False
            for ln in parts:
                if "rival" not in ln:
                    continue
                note(out, "watch", ln.strip())
                m = re.search(r"rival: .* returns \(slot \d+, rank \d+\) .*?: ([0-9A-F]{8});", ln)
                if m:
                    rival = m.group(1)
                if "rival message:" in ln:
                    shots += 1
                    fd.shot(str(out / f"msg_{shots}.png"), exe="FalloutNV.exe", scale=0.5)
                    note(out, "watch", f"still msg_{shots}.png")
                    # the HUD shows corner messages one after another, seconds after the log line (F7 take 1: msg_1
                    # empty, msg_2 showed message 1), so two later stills of the same message
                    now = time.perf_counter()
                    late += [(now + 3.0, f"msg_{shots}_3s"), (now + 6.0, f"msg_{shots}_6s")]
                m = re.search(r"rival hunt: .*?: in memory, (\d+) units from the player", ln)
                if a.face and not walking and not faced and rival and m and int(m.group(1)) <= 1500:
                    faced = True
                    face(out, g, rival)
                if " is dead;" in ln:
                    dead = True
            if dead:
                break
    finally:
        if walking:
            g.change_keys(list(reversed(keys)), [])
            note(out, "watch", "walk cut short; keys released")
    note(out, "watch", f"stopped after {time.perf_counter() - t0:.0f} s; {shots} stills of messages")


def cmd_load(a):
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    g = Game()
    god = load_save(out, "load", g, a.save)
    note(out, "load", f"tgm: {god}")


XMARKER = "0000003B"   # FalloutNV.esm's XMarker (STAT), the target of `back`
MOVE_WAIT = 20.0       # s after a far `moveto` for the cells to load before the console is used
MOVE_SETTLE = 8.0      # s after the move's line by which its loading screen has begun (19:22:52 -> 19:22:56 on 2026-12-06)
SIGHT_WAIT = 15.0      # s for one "sight:" line of NVCombat.log (one every 10 s of game frames while F8 is on)
MOVE_CLOSE_TRIES = 3


def move_player(out: Path, name: str, g: Game, cmd: str, label: str):
    """A far `player.moveto`: the line, then the console closed and the game seen running.
    Version 35's take, 2026-12-06: `con` (console_checked) sent `player.moveto 001629A7 600 600 200`, the loading
    screen began within 4 s, the close key was lost in it, and the brightness check failed three times ("could not
    close the console"); the open console then paused the game (NVCombat.log silent after the move's "rival trail:
    emptied" line). The console load of F3Lab loses its close key the same way (`load_save`).
    Here the line goes with `Game.console` (close key at once), and the sign of a running game is a new "sight:" line
    in NVCombat.log (F8 writes one every 10 s of camera frames; a paused game writes none). Before the move one such
    line must come within SIGHT_WAIT s; otherwise the sign is not there and the old way stays: MOVE_WAIT s, then one
    console key with the brightness compared (Game.load_save's check). After the move the count is taken MOVE_SETTLE s
    after the line (the loading screen has begun by then); with no new "sight:" line by MOVE_WAIT + SIGHT_WAIT s the
    console key is
    pressed, at most MOVE_CLOSE_TRIES times SIGHT_WAIT s apart, each noted. No line after the last press: stop."""
    def sights() -> int:
        try:
            return fd.PLUGIN_LOG.read_text(encoding="utf-8", errors="replace").count("sight:")
        except OSError:
            return -1

    def wait_sight(base: int, until: float) -> bool:
        while time.perf_counter() < until:
            time.sleep(1.0)
            if sights() > base:
                return True
        return False

    s0 = sights()
    have_sign = s0 >= 0 and wait_sight(s0, time.perf_counter() + SIGHT_WAIT)
    note(out, name, "before the move: a new 'sight:' line in NVCombat.log" if have_sign else
         f"before the move: no new 'sight:' line in {SIGHT_WAIT:.0f} s; the console is checked by brightness")
    cout = fd.GAME_DIR / "ConsoleOut.txt"
    n0 = cout.stat().st_size if cout.exists() else 0
    t_cmd = time.perf_counter()
    g.console([cmd])
    if not have_sign:
        time.sleep(MOVE_WAIT)
        g.d.focus()
        before = fd.brightness()
        g.key(fd.VK_CONSOLE, pause=0.6)
        after = fd.brightness()
        if after < before - 3:
            g.key(fd.VK_CONSOLE, pause=0.5)
        note(out, name, f"after the move: console check by brightness {before:.1f} -> {after:.1f}"
             + (" (it opened: closed again)" if after < before - 3 else ""))
    else:
        time.sleep(max(0.0, t_cmd + MOVE_SETTLE - time.perf_counter()))
        base = sights()
        running = wait_sight(base, t_cmd + MOVE_WAIT + SIGHT_WAIT)   # the loading screen plus one 10 s count
        presses = 0
        while not running and presses < MOVE_CLOSE_TRIES:
            g.key(fd.VK_CONSOLE, pause=0.1)
            presses += 1
            note(out, name, f"no new 'sight:' line {time.perf_counter() - t_cmd:.1f} s after the move's line: "
                 f"console key {presses} of {MOVE_CLOSE_TRIES} pressed")
            base = sights()
            running = wait_sight(base, time.perf_counter() + SIGHT_WAIT)
        if not running:
            note(out, name, f"no 'sight:' line after {presses} console key presses: the game stands paused; stop")
            raise SystemExit("the game stands paused after the move")
        note(out, name, f"the game runs: a new 'sight:' line {time.perf_counter() - t_cmd:.1f} s after the move's "
             f"line ({presses} console key presses)")
        time.sleep(max(0.0, t_cmd + MOVE_WAIT - time.perf_counter()))
    lines = []
    if cout.exists():
        with open(cout, "rb") as fh:
            fh.seek(n0)
            lines = fh.read().decode("utf-8", "replace").splitlines()
    with open(out / f"{name}-console.txt", "a", encoding="utf-8") as fh:
        fh.write(f"== {time.strftime('%H:%M:%S')} {label}\n" + "\n".join(lines) + "\n")
    print(f"-- {label}", flush=True)


def moved(out: Path, name: str, g: Game, ref: str, spot: tuple | None = None) -> dict:
    """The distance to a reference and whether the player stands in WastelandNV, read after a move (once more after
    15 s when the distance was not read: the load screen may still be up). With spot (x, y, z: where the reference
    stood before the move), also the player's position and "spot": his distance from that point. A man the move
    brings the player to may run at once (version 35's take, 19:42: 001629A7 gave way 2.4 s after the move and
    stood 3584 units off when GetDistance came, 22 s after it), so the spot is the measure of where the move put
    the player, GetDistance only what the man did since."""
    q = [f"player.GetDistance {ref}", "player.GetInWorldspace WastelandNV"]
    if spot is not None:
        q += PLAYER_SPOT[:3]
    v = values(con(out, name, g, q, f"after the move to {ref}"), q)
    if v.get(q[0]) is None:
        time.sleep(15.0)
        v = values(con(out, name, g, q, f"after the move to {ref}, again"), q)
    m: dict = {"dist": v.get(q[0]), "wasteland": v.get(q[1])}
    if spot is not None:
        p = [v.get(c) for c in PLAYER_SPOT[:3]]
        m["player"] = p
        m["spot"] = None if None in p or None in spot else round(math.dist(p, spot), 2)  # type: ignore[arg-type]
    return m


def cmd_visit(a):
    """F7 version 35's take: from F3Lab to a placed man whose reference has an enable parent. The marker rLab placed
    here stays until `back` reads the return as back and removes it (`cmd_back` says why it must not stay)."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    name = "visit"
    g = Game()
    state = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "ref": a.ref, "off": a.off, "tgm": None}
    if a.load:
        state["tgm"] = load_save(out, name, g, "F3Lab")
        fd.shot(str(out / "visit_loaded.png"), exe="FalloutNV.exe", scale=0.5)
    con(out, name, g, [f"ref rLab = player.placeatme {XMARKER} 1"], "a marker where the player stands (rLab)")
    spv = values(con(out, name, g, PLAYER_SPOT, "the player's spot"), PLAYER_SPOT)
    state["player"] = {k: spv.get(c) for k, c in zip(("x", "y", "z", "heading"), PLAYER_SPOT)}
    reads = [(r, ["GetDisabled", "GetDead"]) for r in [a.ref] + [r for r in a.fight if r != a.ref]]
    if a.parent:
        reads.append((a.parent, ["GetDisabled"]))
    state["before"] = {}
    for r, funcs in reads:
        rv = ref_read(out, name, g, r, funcs, f"before the move: {r}")[0]
        state["before"].update({f"{r}.{f}": x for f, x in rv.items()})
    bad = [f"{c} {x}" for c, x in state["before"].items() if x != 0.0]
    note(out, name, "before the move: " + (", ".join(f"{c} {x}" for c, x in state["before"].items())) +
         (f"; NOT 0: {', '.join(bad)}" if bad else "; all 0"))
    pos = ref_read(out, name, g, a.ref, ["GetPos X", "GetPos Y", "GetPos Z"], f"before the move: {a.ref}'s spot")[0]
    spot = tuple(pos[f"GetPos {k}"] for k in "XYZ")
    state["spot"] = list(spot)
    note(out, name, f"before the move: {a.ref} stands at {spot}" +
         ("" if None not in spot else "; NOT read, the move's distance from his spot cannot be taken"))
    dx, dy, dz = a.off
    move_player(out, name, g, f"player.moveto {a.ref} {dx:g} {dy:g} {dz:g}",
                f"the player to {a.ref} {dx:g} {dy:g} {dz:g}")
    state["there"] = moved(out, name, g, a.ref, spot)
    t = state["there"]
    note(out, name, f"at {a.ref}: {t['spot']} units from his spot before the move (the offset is "
                    f"{math.dist((0, 0, 0), a.off):.0f}), {t['dist']} units from him now, GetInWorldspace "
                    f"WastelandNV {t['wasteland']}")
    face(out, g, a.ref)
    if a.fight:
        sent = [r for r in a.fight if ref_do(out, name, g, r, ["StartCombat player"], f"StartCombat {r}")]
        state["start_combat_sent"] = sent
        time.sleep(3.0)
        state["in_combat"] = {r: ref_read(out, name, g, r, ["IsInCombat"], f"{r} in combat?")[0]["IsInCombat"]
                              for r in a.fight}
        note(out, name, "IsInCombat: " + ", ".join(f"{r} {x}" for r, x in state["in_combat"].items()))
    fd.shot(str(out / "visit_there.png"), exe="FalloutNV.exe", scale=0.5)
    (out / "visit.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
    note(out, name, "visit.json written; read visit_there.png")


def cmd_back(a):
    """Back to the marker `visit` placed, facing as the player faced there. A return read as back (under 200 units)
    removes the marker (`rLab.Disable`, `rLab.MarkForDelete`): the engine gives a reference placed by `placeatme`
    with XMarker as its base a plain NiNode, and without NVCombat's guard `Set3D` writes behind that node at the
    placement and in every load of a save that holds the marker (F7, "The load crash, sitting 6 read"; the marker
    of 2026-12-06 20:48:51, FF0023E5, was the load crash's object). "NOT back" keeps it, so `back` can be tried
    again."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    name = "back"
    g = Game()
    try:
        heading = json.loads((out / "visit.json").read_text(encoding="utf-8"))["player"]["heading"]
    except (OSError, ValueError, KeyError, TypeError):
        heading = None
    move_player(out, name, g, "player.moveto rLab", "the player to rLab")
    if heading is not None:
        con(out, name, g, [f"player.SetAngle Z {heading:.0f}"], "facing as at the visit's start")
    m = moved(out, name, g, "rLab")
    ok = m["dist"] is not None and m["dist"] < 200.0
    note(out, name, f"at rLab: {m['dist']} units from it, GetInWorldspace WastelandNV {m['wasteland']}, facing "
                    f"{heading} -> {'back' if ok else 'NOT back'}")
    if ok:
        # the marker goes (docs/feature-plan.md, F7, "The load crash, sitting 6 read", items 4 and 8): the engine
        # gives a placed XMarker a plain NiNode, and without NVCombat's [Fix] bSet3DGuard `Set3D` writes 4 bytes
        # behind it at the placement and in every load of a save that holds it. "NOT back" keeps it for a new try.
        con(out, name, g, ["rLab.Disable", "rLab.MarkForDelete"], "the marker rLab removed")
        note(out, name, "rLab: Disable and MarkForDelete typed (when the engine deletes it was not read; a save "
                        "made after it is checked with tools/fos_records.py)")
    else:
        note(out, name, "rLab kept: the return did not read as back, so `back` can be tried again")
    time.sleep(1.0)
    fd.shot(str(out / "back.png"), exe="FalloutNV.exe", scale=0.5)


ROUSE_NEAR = 3800.0   # the plugin's iDebugMake takes a man judged within 4000 units of the player; a margin for his run


def cmd_rouse(a):
    """F7 version 35's take, step 5 (the hybrid way, 2026-12-06): before the user fights the second man, each given
    man's `GetDead`, `IsInCombat` and `player.GetDistance`; `StartCombat player` for each living one within
    ROUSE_NEAR units; 3 s later `IsInCombat` again; then `face` toward the nearest of them. Fourth sitting: 0010A72B
    read IsInCombat 1 after `visit`, but 150 s later F10 no longer judged him (Gage, 3580 units off, was the nearest
    man judged), so `iDebugMake` found no man after Gage's death. Exit 2 when no given man lives within ROUSE_NEAR."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    name = "rouse"
    g = Game()
    state: dict = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "men": {}}
    for r in a.refs:
        rv = ref_read(out, name, g, r, ["GetDead", "IsInCombat"], f"{r}: dead? in combat?")[0]
        q = f"player.GetDistance {r}"
        d = values(con(out, name, g, [q], f"{r}: distance"), [q]).get(q)
        state["men"][r] = {"dead": rv["GetDead"], "in_combat": rv["IsInCombat"], "dist": d}
        note(out, name, f"{r}: GetDead {rv['GetDead']}, IsInCombat {rv['IsInCombat']}, {d} units from the player")
    alive = sorted((m["dist"], r) for r, m in state["men"].items()
                   if m["dead"] == 0.0 and m["dist"] is not None and m["dist"] < ROUSE_NEAR)
    state["roused"] = [r for _, r in alive]
    if not alive:
        (out / "rouse.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
        note(out, name, f"no given man is alive within {ROUSE_NEAR:.0f} units: stop")
        raise SystemExit(2)
    sent = [r for _, r in alive if ref_do(out, name, g, r, ["StartCombat player"], f"StartCombat {r}")]
    time.sleep(3.0)
    state["after"] = {r: ref_read(out, name, g, r, ["IsInCombat"], f"{r} in combat?")[0]["IsInCombat"] for r in sent}
    note(out, name, f"StartCombat sent to {', '.join(sent) or 'none'}; IsInCombat after it: " +
         ", ".join(f"{r} {x}" for r, x in state["after"].items()))
    face(out, g, alive[0][1])
    state["faced"] = alive[0][1]
    (out / "rouse.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
    note(out, name, f"rouse.json written; the player faces {alive[0][1]}")


def cmd_make(a):
    """F7 version 35's take, step 5 (the hybrid way): while the user fights in the game, `Rival.iDebugMake` 0 and,
    MAKE_GAP s later, a.mode; the plugin's lines that follow are read from NVCombat.log. The key is changed only
    while FalloutNV's window is in front (the game pauses behind another window, and the plugin takes only a man F10
    judged in the last 5 s of game time): first a.front s after the window came to the front, then, after the line
    "no man F10 judged ...", once more every a.every s while it is in front, a.tries times in all. Waits a.wait s at
    most for the window. Writes make.json; exit 0 after "... is a candidate", 2 otherwise. The key ends at 0."""
    out: Path = a.out
    out.mkdir(parents=True, exist_ok=True)
    name = "make"
    ini = nvc_ini.ini_path(a.mo2, "[NoDelete] MU NVCombat")
    log = fd.PLUGIN_LOG

    def front() -> bool:
        return fd.front_window()[0].lower() == "falloutnv.exe"

    def set_make(v: int):
        nvc_ini.set_values({("Rival", "iDebugMake"): str(v)}, ini)

    def wait_front(until: float) -> bool:
        while time.perf_counter() < until:
            if front():
                return True
            time.sleep(0.5)
        return False

    state: dict = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "tries": [], "made": False}
    t0 = time.perf_counter()
    note(out, name, f"waiting up to {a.wait:g} s for FalloutNV's window in front")
    if not wait_front(t0 + a.wait):
        note(out, name, "FalloutNV's window never came to the front: the key was NOT changed; stop")
        (out / "make.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
        raise SystemExit(2)
    note(out, name, f"FalloutNV in front; the first change in {a.front:g} s of it in front")
    deadline = time.perf_counter() + MAKE_MAX   # no wait below runs past it

    def in_front_for(s: float):   # only time with the game in front counts (it pauses behind another window)
        n = 0.0
        while n < s and time.perf_counter() < deadline:
            time.sleep(0.5)
            if front():
                n += 0.5

    in_front_for(a.front)
    try:
        for i in range(a.tries):
            if i:
                in_front_for(a.every)
            if time.perf_counter() >= deadline:
                note(out, name, f"try {i + 1}: {MAKE_MAX:g} s since the game first came to the front; no more tries")
                break
            if not wait_front(min(deadline, time.perf_counter() + 120.0)):
                note(out, name, f"try {i + 1}: FalloutNV not in front for 120 s; no more tries")
                break
            set_make(0)
            time.sleep(MAKE_GAP)
            pos = log.stat().st_size if log.exists() else 0
            if not front():
                note(out, name, f"try {i + 1}: FalloutNV left the front during the gap; the key stays 0, the try counts")
                continue
            set_make(a.mode)
            note(out, name, f"try {i + 1}: Rival.iDebugMake 0, then {a.mode} written")
            got, end = [], time.perf_counter() + MAKE_READ
            while time.perf_counter() < end:
                time.sleep(0.5)
                try:
                    text = log.read_bytes()[pos:].decode("utf-8", errors="replace")
                except OSError:
                    continue
                got = [ln.strip() for ln in text.splitlines() if "rival" in ln]
            for ln in got:
                note(out, name, ln)
            state["tries"].append(got)
            if any("is a candidate" in ln for ln in got):
                state["made"] = True
                break
            if not any("no man F10 judged" in ln for ln in got):
                note(out, name, f"try {i + 1}: no 'rival debug:' line in {MAKE_READ:g} s")
    finally:
        set_make(0)
        note(out, name, "Rival.iDebugMake 0 written")
        (out / "make.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
    note(out, name, "a candidate was made: tell the user to stop shooting" if state["made"] else
         f"no candidate after {len(state['tries'])} tries: stop")
    if not state["made"]:
        raise SystemExit(2)


MAKE_GAP = 2.5    # s with iDebugMake 0 (the plugin reads the file within 0.5 s and the key's change once a second)
MAKE_READ = 4.0   # s of NVCombat.log read after the change (the five lines of an escape came within 1 ms in step 4)
MAKE_MAX = 300.0  # s after the game first came to the front by which every try has been made


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mo2", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("place")
    pl.add_argument("out", type=Path)
    pl.add_argument("set", choices=sorted(SETS))
    pl.add_argument("--load", action="store_true")
    pl.add_argument("--lamp-off", action="store_true",
                    help="after --load, disable the lamp 000A6763 (before MU Collision Fixes, 2026-12-02)")
    go = sub.add_parser("go")
    go.add_argument("out", type=Path)
    go.add_argument("set", choices=sorted(SETS))
    go.add_argument("--seconds", type=float, default=None, help="default: the set's own, else 60")
    go.add_argument("--end", action="store_true")
    go.add_argument("--fgs", default="", help="after StartCombat type `rA.fgs <name>` (step 3, fight C)")
    go.add_argument("--hurt-at", type=float, default=None,
                    help="seconds into the recording for the set's DamageAV line (sets 7 and 8; 0: none)")
    go.add_argument("--late-at", type=float, default=None,
                    help="seconds into the recording for releasing the set's late men (set 9; 0: with the others)")
    go.add_argument("--ini-at", type=float, default=10.0, help="seconds into the recording for --ini (set 12)")
    go.add_argument("--ini", action="append", default=[], metavar="Section.key=value",
                    help="written into the copy's NVCombat.ini at --ini-at (F7: Rival.iDebugMake=2)")
    wk = sub.add_parser("walk")
    wk.add_argument("out", type=Path)
    wk.add_argument("seconds", type=float)
    wk.add_argument("--run", action="store_true", help="W alone (\"always run\" is on): a run")
    kl = sub.add_parser("kill")
    kl.add_argument("out", type=Path)
    kl.add_argument("refs", nargs="+", help="console names (rA ...) or reference IDs (FF000C01 ...)")
    kl.add_argument("--skip-disabled", action="store_true", help="leave a reference whose GetDisabled reads 1")
    kl.add_argument("--skip-ref", default="", help="leave the reference with this ID (GetIsReference reads 1)")
    st = sub.add_parser("still")
    st.add_argument("out", type=Path)
    st.add_argument("name")
    cs = sub.add_parser("console")
    cs.add_argument("out", type=Path)
    cs.add_argument("lines", nargs="+")
    fc = sub.add_parser("face")
    fc.add_argument("out", type=Path)
    fc.add_argument("ref", help="console name or reference ID")
    ld = sub.add_parser("load")
    ld.add_argument("out", type=Path)
    ld.add_argument("save")
    wt = sub.add_parser("watch")
    wt.add_argument("out", type=Path)
    wt.add_argument("seconds", type=float)
    wt.add_argument("--face", action="store_true", help="turn toward the rival once he is within 1500 units")
    wt.add_argument("--walk", type=float, default=0.0, help="hold Shift+W for the first N seconds of the watch")
    wt.add_argument("--start", type=Path, default=None,
                    help="with --walk: place's json (fight12-place.json); the walk starts from its player spot")
    vs = sub.add_parser("visit")
    vs.add_argument("out", type=Path)
    vs.add_argument("ref", help="the placed man's reference ID (F7 version 35: 001629A7)")
    vs.add_argument("--load", action="store_true", help="load F3Lab first (tgm after it)")
    vs.add_argument("--off", type=float, nargs=3, default=[600.0, 600.0, 200.0], metavar=("DX", "DY", "DZ"),
                    help="the player's offset from the man (default 600 600 200)")
    vs.add_argument("--parent", default="", help="the enable parent whose GetDisabled is read first (16020914)")
    vs.add_argument("--fight", nargs="*", default=[], help="references given `StartCombat player` after the move")
    bk = sub.add_parser("back")
    bk.add_argument("out", type=Path)
    ro = sub.add_parser("rouse")
    ro.add_argument("out", type=Path)
    ro.add_argument("refs", nargs="+", help="the men who may become the second rival (0010A72B 1B0235C7 1B0235C5)")
    mk = sub.add_parser("make")
    mk.add_argument("out", type=Path)
    mk.add_argument("--mode", type=int, default=2, help="the iDebugMake value (2: he gets away at once)")
    mk.add_argument("--wait", type=float, default=600.0, help="s to wait for FalloutNV's window in front")
    mk.add_argument("--front", type=float, default=20.0, help="s of the game in front before the first change")
    mk.add_argument("--every", type=float, default=10.0, help="s of the game in front between two tries")
    mk.add_argument("--tries", type=int, default=6)
    a = p.parse_args()
    fd.use_instance(a.mo2)
    fd.VK_CONSOLE = "0xA3"   # the list's console key (Right Ctrl)
    {"place": cmd_place, "go": cmd_go, "walk": cmd_walk, "kill": cmd_kill, "still": cmd_still,
     "console": cmd_console, "face": cmd_face, "load": cmd_load, "watch": cmd_watch, "visit": cmd_visit,
     "back": cmd_back, "rouse": cmd_rouse, "make": cmd_make}[a.cmd](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
