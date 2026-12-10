r"""Third person in power armor: pictures at rest and at full aim (docs/wildcard-port.md, S6 notes, 2026-11-27).

    python tools/wc_pa_aim.py --mo2 <instance dir> con <out dir> <command> [<command> ...]
    python tools/wc_pa_aim.py --mo2 <instance dir> wear <out dir> pa|suit
    python tools/wc_pa_aim.py --mo2 <instance dir> third <out dir>
    python tools/wc_pa_aim.py --mo2 <instance dir> stills <out dir> <tag> [--weapons pistol rifle]
    python tools/wc_pa_aim.py --mo2 <instance dir> aim <out dir> <name> [Section.key=value ...]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1` (the frame log gives weapon_out and the camera row), a save is loaded and the player stands
in the world.

con: console commands; the lines ConsoleOut.txt gained go to <out dir>/console.txt.
wear: pa puts on T-45d and its helmet (Power Armor Training added first); suit takes both off and puts on the
      Vault 21 jumpsuit. GetEquipped and GetScale are read after.
third: presses the view key until the frame log says third person.
stills: for each weapon: equipped by console, drawn, a picture at rest, a picture at full aim (right mouse
        button held 1.2 s). Files <tag>_<weapon>_rest.png and <tag>_<weapon>_aim.png at full size, and a row
        of the frame log per picture in <out dir>/rows.csv.
aim: sets the given NVCombat.ini values (the plugin reads the file again within half a second), then one
     full-aim picture <name>.png of the weapon in the hands. The values stay; set them back with another call.
"""
import argparse
import csv
import sys
import time
from pathlib import Path

import fnv_drive as fd
import nvc_ini
import wc_s3
from fnv_drive import Game, last_row, shot, wait, PISTOL, RIFLE, VK_F, VK_R

T45D, T45D_HELMET, VAULT21, PA_TRAINING = "00014E13", "00014C08", "00104184", "00058FDF"
WEAPON = {"pistol": PISTOL, "rifle": RIFLE}
# cam_side to aim_dist are plugin version 9's, the rest after them version 10's or older columns added for it
# (empty with an older DLL). Use a new <out dir> for a take with them: rows.csv gets its header once.
# For a shot: gs_shot_max is the engine's shot limit; d30 is the point the engine turns the shot toward (what
# the crosshair is on) and out the camera's place, so their distance is how far the wall is from the camera;
# r1, r4, r7 are the view direction.
ROW_KEYS = ["t", "third", "weapon_out", "aim_on", "u", "wpn_class", "fov_engine", "fov_out", "b_dd4",
            "advance", "gs_pos_x", "gs_pos_z", "chase", "pos_x", "pos_y", "pos_z", "heading",
            "cam_side", "side_seen", "pa_scale", "pa_on", "aim_dist",
            "gs_shot_max", "d30_x", "d30_y", "d30_z", "out_x", "out_y", "out_z", "r1", "r4", "r7"]


def log(a, text: str):
    line = f"{time.strftime('%H:%M:%S')}  {text}"
    print(line, flush=True)
    with open(a.out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def con(a, g: Game, cmds: list[str]) -> list[str]:
    lines = wc_s3.console_lines(cmds, g, wait_s=0.8)
    with open(a.out / "console.txt", "a", encoding="utf-8") as fh:
        fh.write(f"== {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(lines) + "\n")
    log(a, "console: " + "; ".join(cmds))
    print("\n".join(lines), flush=True)
    return lines


def pic(a, g: Game, name: str):
    g.d.focus()
    shot(str(a.out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
    r = last_row()
    new = not (a.out / "rows.csv").exists()
    with open(a.out / "rows.csv", "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["picture"] + ROW_KEYS)
        if new:
            w.writeheader()
        w.writerow({"picture": name, **{k: r.get(k, "") for k in ROW_KEYS}})
    log(a, f"picture {name}: " + ", ".join(f"{k} {r.get(k, '')}" for k in
                                             ("third", "weapon_out", "aim_on", "u", "fov_out", "advance")))


def set_drawn(a, g: Game, want: bool):
    for _ in range(3):
        if (last_row().get("weapon_out") == "1") == want:
            log(a, f"weapon_out {int(want)}")
            return
        if want:
            g.key(VK_R)
        else:
            g.c(f"hold {VK_R} 1200")
        wait(2.5)
    sys.exit(f"weapon_out did not become {int(want)}")


def aim_pic(a, g: Game, name: str, hold: float = 1.2):
    g.aim(True)
    wait(hold)
    pic(a, g, name)
    g.aim(False)
    wait(1.5)


def cmd_wear(a, g: Game):
    if a.what == "pa":
        con(a, g, [f"player.addperk {PA_TRAINING}", f"player.additem {T45D} 1 1", f"player.equipitem {T45D} 0 1",
                   f"player.additem {T45D_HELMET} 1 1", f"player.equipitem {T45D_HELMET} 0 1"])
    else:
        con(a, g, [f"player.unequipitem {T45D_HELMET} 0 1", f"player.unequipitem {T45D} 0 1",
                   f"player.additem {VAULT21} 1 1", f"player.equipitem {VAULT21} 0 1"])
    wait(2.5)
    con(a, g, [f"player.getequipped {T45D}", f"player.getequipped {T45D_HELMET}", "player.getscale"])


def cmd_third(a, g: Game):
    for _ in range(3):
        if last_row().get("third") == "1":
            log(a, "third person")
            return
        g.key(VK_F, pause=2.0)
    sys.exit("the frame log does not say third person")


def cmd_stills(a, g: Game):
    for w in a.weapons:
        set_drawn(a, g, False)
        con(a, g, [f"player.additem {WEAPON[w]} 1 1", f"player.equipitem {WEAPON[w]} 0 1"])
        wait(1.5)
        set_drawn(a, g, True)
        wait(1.0)
        pic(a, g, f"{a.tag}_{w}_rest")
        aim_pic(a, g, f"{a.tag}_{w}_aim")


def cmd_aim(a, g: Game):
    if a.pairs:
        pairs = {}
        for item in a.pairs:
            left, value = item.split("=", 1)
            sec, key = left.split(".", 1)
            pairs[(sec, key)] = value
        nvc_ini.set_values(pairs, nvc_ini.ini_path(a.mo2, "[NoDelete] MU NVCombat"))
        log(a, "ini " + " ".join(a.pairs))
        wait(1.5)
    aim_pic(a, g, a.name)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("con")
    c.add_argument("out", type=Path)
    c.add_argument("commands", nargs="+")
    w = sub.add_parser("wear")
    w.add_argument("out", type=Path)
    w.add_argument("what", choices=["pa", "suit"])
    t = sub.add_parser("third")
    t.add_argument("out", type=Path)
    s = sub.add_parser("stills")
    s.add_argument("out", type=Path)
    s.add_argument("tag")
    s.add_argument("--weapons", nargs="+", choices=list(WEAPON), default=["pistol", "rifle"])
    m = sub.add_parser("aim")
    m.add_argument("out", type=Path)
    m.add_argument("name")
    m.add_argument("pairs", nargs="*", metavar="Section.key=value")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    if a.cmd == "con":
        con(a, g, a.commands)
    elif a.cmd == "wear":
        cmd_wear(a, g)
    elif a.cmd == "third":
        cmd_third(a, g)
    elif a.cmd == "stills":
        cmd_stills(a, g)
    else:
        cmd_aim(a, g)
    g.close()


if __name__ == "__main__":
    main()
