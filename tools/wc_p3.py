r"""P3, the aim camera while sneaking and walking sideways (docs/feature-plan.md, "P3"): the light lane's take.

    python tools/wc_p3.py --mo2 <instance dir> con <out dir> <command> [<command> ...]
    python tools/wc_p3.py --mo2 <instance dir> place <out dir>
    python tools/wc_p3.py --mo2 <instance dir> weapon <out dir> pistol|rifle
    python tools/wc_p3.py --mo2 <instance dir> sneak <out dir> on|off
    python tools/wc_p3.py --mo2 <instance dir> state <out dir> <name> [--keys A] [--hold 3.0] [--pic-at 1.5]
    python tools/wc_p3.py --mo2 <instance dir> set <out dir> <tag> [--states a fA fD b c d e]
    python tools/wc_p3.py --mo2 <instance dir> clip <out dir> <name> [--seconds 22]
    python tools/wc_p3.py measure <out dir> <name> [<name> ...]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1`, a save loaded, third person. The console is on Right Ctrl, sneak on Left Ctrl (a toggle).

con:     console commands; the lines ConsoleOut.txt gained go to <out dir>/console.txt.
place:   the player to the road spot of F2 (x -69316.6, y 2218.8, heading 276.5), view level.
weapon:  holsters, equips the 9mm Pistol or the Varmint Rifle by console, draws it (checked by weapon_out).
sneak:   taps Left Ctrl until the frame log's mv_in has the sneak bit (0x400) set or cleared.
state:   one state of the take: right mouse down (aim), --lead s, the keys down (none: a still state), a full-size
         picture <name>.png at --pic-at s, the keys up at --hold s, aim up, 1.2 s. Writes <name>-frames.csv,
         <name>-actions.txt (seconds from the aim's press) and prints the middle second's medians (measure).
set:     one weapon's states in the plan's order: a (standing, still), fA and fD (standing, A, D), then sneak on,
         b (still), c (A), d (D), e (W), sneak off. Each state name is <tag>_<state>. --states picks some.
clip:    a recording of (b) to (d) without pictures (sneak on, b, c, d, sneak off): raw/<name>.* and <name>.mp4,
         <name>-actions.txt with seconds from the recording's start.
measure: per state, the median over the middle second of the 3 s (from 1.0 to 2.0 s after the keys went down)
         of b_dd4, advance, chase, the eye height dd4_z - pos_z, the camera height out_z - pos_z, the camera's
         side distance from the eye point ((out - dd4) along the camera's right axis r0 r3 r6), the camera's
         height over the eye point out_z - dd4_z, the view's pitch (asin r7, up positive), the aim blend a,
         the sneak bit, the key bits and the travel.
         Appends to <out dir>/medians.csv and prints a table.

The state's time line is found in the frame log by the first row with aim_on = 1 (the aim's press, a frame or
two late) and the measured seconds between the aim's press and the keys' press.
"""
import argparse
import csv
import json
import math
import statistics
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
import wc_s3
from fnv_drive import Game, frame_now, last_row, slice_log, wait, PISTOL, RIFLE, VK_F, VK_R

HERE = Path(__file__).resolve().parent
VKS = {"W": "0x57", "A": "0x41", "S": "0x53", "D": "0x44"}
VK_LCTRL = "0xA2"
SNEAK_BIT = 0x400
ROAD = ("-69316.6", "2218.8", "8380", "276.5")
WEAPON = {"pistol": PISTOL, "rifle": RIFLE}
# state: (sneaking, keys)
STATES = {"a": (False, []), "fA": (False, ["A"]), "fD": (False, ["D"]),
          "b": (True, []), "c": (True, ["A"]), "d": (True, ["D"]), "e": (True, ["W"])}
MED_KEYS = ["n", "a", "sneak", "keys", "b_dd4", "advance", "chase", "eye_h", "cam_h", "cam_over_eye", "side",
            "travel", "pitch", "third", "weapon_out", "heading", "view_yaw"]


def log(out: Path, text: str):
    line = f"{time.strftime('%H:%M:%S')}  {text}"
    print(line, flush=True)
    with open(out / "actions.txt", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def con(out: Path, g: Game, cmds: list[str]) -> list[str]:
    lines = wc_s3.console_lines(cmds, g, wait_s=0.8)
    with open(out / "console.txt", "a", encoding="utf-8") as fh:
        fh.write(f"== {time.strftime('%Y-%m-%d %H:%M:%S')}\n" + "\n".join(lines) + "\n")
    log(out, "console: " + "; ".join(cmds))
    print("\n".join(lines), flush=True)
    return lines


def sneaking(r: dict) -> bool:
    return bool(int(r.get("mv_in", "0") or "0", 16) & SNEAK_BIT)


def cmd_place(out: Path, g: Game):
    x, y, z, h = ROAD
    con(out, g, [f"player.setpos x {x}", f"player.setpos y {y}", f"player.setpos z {z}", f"player.setangle z {h}",
                 "player.setangle x 0"])
    wait(1.5)
    r = last_row()
    log(out, f"placed: pos {float(r['pos_x']):.1f} {float(r['pos_y']):.1f} {float(r['pos_z']):.1f}, heading "
             f"{math.degrees(float(r['heading'])) % 360:.2f}, third {r['third']}, weapon_out {r['weapon_out']}")


def set_drawn(out: Path, g: Game, want: bool):
    for _ in range(3):
        if (last_row().get("weapon_out") == "1") == want:
            log(out, f"weapon_out {int(want)}")
            return
        if want:
            g.key(VK_R)
        else:
            g.c(f"hold {VK_R} 1200")
        wait(2.5)
    sys.exit(f"weapon_out did not become {int(want)}")


def cmd_weapon(out: Path, g: Game, which: str):
    set_drawn(out, g, False)
    con(out, g, [f"player.additem {WEAPON[which]} 1 1", f"player.equipitem {WEAPON[which]} 0 1"])
    wait(1.5)
    set_drawn(out, g, True)
    wait(1.0)


def cmd_sneak(out: Path, g: Game, want: bool):
    for _ in range(3):
        r = last_row()
        if sneaking(r) == want:
            log(out, f"sneak {int(want)} (mv_in {r.get('mv_in')})")
            return
        g.key(VK_LCTRL)
        wait(1.2)
    sys.exit(f"the sneak bit did not become {int(want)}")


def third_check(out: Path, g: Game):
    for _ in range(3):
        if last_row().get("third") == "1":
            log(out, "third person")
            return
        g.key(VK_F, pause=2.0)
    sys.exit("the frame log does not say third person")


def run_state(out: Path, g: Game, name: str, keys: list[str], hold: float, pic_at: float, lead: float,
              picture: bool = True, note=None):
    vks = [VKS[k.upper()] for k in keys]
    f0 = frame_now()
    t_aim = time.perf_counter()
    g.c(f"mdown {fd.CENTER[0]} {fd.CENTER[1]} right")
    lines = ["0.000  aim down"]
    if note:
        note(f"{name}: aim down")
    wait(lead)
    t_keys = time.perf_counter()
    for vk in vks:
        g.c(f"key {vk} down")
    lines.append(f"{t_keys - t_aim:.3f}  keys down {'+'.join(keys) or '(none)'}")
    if note:
        note(f"{name}: keys down {'+'.join(keys) or '(none)'}")
    if picture:
        wait(max(0.0, pic_at - (time.perf_counter() - t_keys)))
        t_p0 = time.perf_counter()
        g.d.focus()
        fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
        t_p1 = time.perf_counter()
        lines.append(f"{t_p0 - t_aim:.3f}  picture called ({t_p0 - t_keys:.2f} s after the keys), returned "
                     f"{t_p1 - t_aim:.3f}")
    wait(max(0.0, hold - (time.perf_counter() - t_keys)))
    t_up = time.perf_counter()
    for vk in vks:
        g.c(f"key {vk} up")
    g.c("mup right")
    lines.append(f"{t_up - t_aim:.3f}  keys up, aim up ({t_up - t_keys:.2f} s after the keys)")
    if note:
        note(f"{name}: keys up, aim up")
    wait(1.2)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    lines.append(f"frames {f0} to {f1}, {n} rows")
    meta = {"keys": keys, "lead": t_keys - t_aim, "hold": t_up - t_keys, "f0": f0, "f1": f1,
            "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / f"{name}-actions.txt").write_text("\n".join(lines) + "\n" + json.dumps(meta) + "\n", encoding="utf-8")
    if picture:
        print(out / f"{name}.png", flush=True)
    return meta


def medians(out: Path, name: str) -> dict:
    meta = json.loads((out / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])
    with open(out / f"{name}-frames.csv", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("have_cam") == "1"]
    i_aim = next((i for i, r in enumerate(rows) if r.get("aim_on") == "1"), None)
    if i_aim is None:
        return {"state": name, "note": "no row with aim_on = 1"}
    t_keys = float(rows[i_aim]["t"]) + meta["lead"]
    mid = [r for r in rows if t_keys + 1.0 <= float(r["t"]) <= t_keys + 2.0]
    if not mid:
        return {"state": name, "note": "no rows in the middle second"}

    def med(fn):
        return statistics.median(fn(r) for r in mid)

    def side(r):
        rx, ry, rz = float(r["r0"]), float(r["r3"]), float(r["r6"])
        return sum((float(r[f"out_{c}"]) - float(r[f"dd4_{c}"])) * v for c, v in zip("xyz", (rx, ry, rz)))

    x0, y0 = float(mid[0]["pos_x"]), float(mid[0]["pos_y"])
    bits = sorted({int(r["mv_in"], 16) & 0x0F for r in mid})
    res = {
        "state": name, "n": len(mid),
        "a": round(med(lambda r: float(r["a"])), 3),
        "sneak": round(sum(1 for r in mid if int(r["mv_in"], 16) & SNEAK_BIT) / len(mid), 2),
        "keys": "/".join(f"{b:X}" for b in bits),
        "b_dd4": round(med(lambda r: float(r["b_dd4"])), 1),
        "advance": round(med(lambda r: float(r["advance"])), 1),
        "chase": round(med(lambda r: float(r["chase"])), 1),
        "eye_h": round(med(lambda r: float(r["dd4_z"]) - float(r["pos_z"])), 1),
        "cam_h": round(med(lambda r: float(r["out_z"]) - float(r["pos_z"])), 1),
        "cam_over_eye": round(med(lambda r: float(r["out_z"]) - float(r["dd4_z"])), 1),
        "side": round(med(side), 1),
        "travel": round(math.hypot(float(mid[-1]["pos_x"]) - x0, float(mid[-1]["pos_y"]) - y0), 1),
        "pitch": round(math.degrees(math.asin(max(-1.0, min(1.0, med(lambda r: float(r["r7"])))))), 1),
        "third": "/".join(sorted({r["third"] for r in mid})),
        "weapon_out": "/".join(sorted({r["weapon_out"] for r in mid})),
        "heading": round(math.degrees(med(lambda r: float(r["heading"]))) % 360, 1),
        "view_yaw": round(math.degrees(med(lambda r: float(r["view_yaw"]))) % 360, 1),
    }
    return res


def cmd_measure(out: Path, names: list[str]):
    res = [medians(out, n) for n in names]
    path = out / "medians.csv"
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["state"] + MED_KEYS + ["note"])
        if new:
            w.writeheader()
        for r in res:
            w.writerow(r)
    cols = ["state"] + MED_KEYS
    print("  ".join(cols), flush=True)
    for r in res:
        print("  ".join(str(r.get(k, "")) for k in cols) + (f"  {r['note']}" if "note" in r else ""), flush=True)


def cmd_set(out: Path, g: Game, tag: str, states: list[str], hold: float, pic_at: float, lead: float):
    third_check(out, g)
    names = []
    sneak_now = None
    for s in [s for s in STATES if s in states]:
        want, keys = STATES[s]
        if want != sneak_now:
            cmd_sneak(out, g, want)
            sneak_now = want
            wait(0.8)
        name = f"{tag}_{s}"
        log(out, f"state {name}: sneak {int(want)}, keys {'+'.join(keys) or '(none)'}")
        run_state(out, g, name, keys, hold, pic_at, lead)
        names.append(name)
    if sneak_now:
        cmd_sneak(out, g, False)
    cmd_measure(out, names)


def cmd_clip(out: Path, g: Game, name: str, seconds: float, hold: float, lead: float):
    third_check(out, g)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    base = str(out / "raw" / name)
    lines: list[str] = []
    t0 = [time.perf_counter()]

    def note(text: str):
        lines.append(f"{time.perf_counter() - t0[0]:7.2f}  {text}")
        print(lines[-1], flush=True)

    rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(seconds),
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    t0[0] = time.perf_counter()
    note("recording started")
    wait(1.0)
    g.key(VK_LCTRL)
    note("Left Ctrl (sneak)")
    wait(1.5)
    for s in ("b", "c", "d"):
        run_state(out, g, f"{name}_{s}", STATES[s][1], hold, 0.0, lead, picture=False, note=note)
    g.key(VK_LCTRL)
    note("Left Ctrl (sneak off)")
    note("script done")
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    clip = out / f"{name}.mp4"
    fd.cmd_finish(argparse.Namespace(out_base=base, clip=str(clip)))
    head = [f"wc_p3.py clip {name}, {time.strftime('%Y-%m-%d %H:%M:%S')}", "seconds from 'recording started', step:"]
    (out / f"{name}-actions.txt").write_text("\n".join(head + lines) + "\n", encoding="utf-8")
    print(clip, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("con")
    c.add_argument("out", type=Path)
    c.add_argument("commands", nargs="+")
    pl = sub.add_parser("place")
    pl.add_argument("out", type=Path)
    w = sub.add_parser("weapon")
    w.add_argument("out", type=Path)
    w.add_argument("which", choices=list(WEAPON))
    sn = sub.add_parser("sneak")
    sn.add_argument("out", type=Path)
    sn.add_argument("onoff", choices=["on", "off"])
    st = sub.add_parser("state")
    st.add_argument("out", type=Path)
    st.add_argument("name")
    st.add_argument("--keys", nargs="*", default=[])
    se = sub.add_parser("set")
    se.add_argument("out", type=Path)
    se.add_argument("tag")
    se.add_argument("--states", nargs="+", default=list(STATES), choices=list(STATES))
    cl = sub.add_parser("clip")
    cl.add_argument("out", type=Path)
    cl.add_argument("name")
    cl.add_argument("--seconds", type=float, default=22.0)
    for q in (st, se, cl):
        q.add_argument("--hold", type=float, default=3.0)
        q.add_argument("--pic-at", type=float, default=1.5)
        q.add_argument("--lead", type=float, default=1.0, help="seconds of aim before the keys go down")
    m = sub.add_parser("measure")
    m.add_argument("out", type=Path)
    m.add_argument("names", nargs="+")
    a = p.parse_args()
    if a.cmd == "measure":
        cmd_measure(a.out, a.names)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    try:
        if a.cmd == "con":
            con(a.out, g, a.commands)
        elif a.cmd == "place":
            cmd_place(a.out, g)
        elif a.cmd == "weapon":
            cmd_weapon(a.out, g, a.which)
        elif a.cmd == "sneak":
            cmd_sneak(a.out, g, a.onoff == "on")
        elif a.cmd == "state":
            third_check(a.out, g)
            run_state(a.out, g, a.name, a.keys, a.hold, a.pic_at, a.lead)
            cmd_measure(a.out, [a.name])
        elif a.cmd == "set":
            cmd_set(a.out, g, a.tag, a.states, a.hold, a.pic_at, a.lead)
        else:
            cmd_clip(a.out, g, a.name, a.seconds, a.hold, a.lead)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
