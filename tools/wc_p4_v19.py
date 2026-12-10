r"""P4, plugin version 19's take (docs/feature-plan.md, P4, "Version 19", "The take", items 4, 6, 7 and 9).

    python tools/wc_p4_v19.py --mo2 <instance dir> stance <out dir> <name>
    python tools/wc_p4_v19.py --mo2 <instance dir> aimin <out dir> <name>
    python tools/wc_p4_v19.py --mo2 <instance dir> keep <out dir> <name>
    python tools/wc_p4_v19.py --mo2 <instance dir> review <out dir> <name>
    python tools/wc_p4_v19.py heads <out dir> <name> [<name> ...] [--fps 60] [--x0 0] [--x1 620]
    python tools/wc_p4_v19.py an <out dir> <name> [<name> ...]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1`, third person, a weapon drawn, `tgm` on; the player is put on the spot before
(tools/wc_p3.py place). Every recording command writes <name>.mp4 (60 fps), <name>-frames.csv (the frame log's
rows) and <name>-actions.txt (seconds from the recording's start, then a JSON line with the marks), as
tools/wc_p3_v16.py walk does. Left Ctrl is the sneak (a toggle), A walks left, R held holsters.

stance: item 4. Sneak off first. Aim down, 1.5 s standing, Left Ctrl (sneak), 1.5 s, Left Ctrl (stand), 1.5 s,
        aim up.
aimin:  item 6. Sneak on first. A down, 1.0 s (the sneak walk at rest), aim down, 1.0 s, aim up, 1.0 s, A up.
keepcon: item 7 again: the still sneak at aim, the rifle unequipped by console while the aim is held.
keep:   item 7. Sneak on first. A down, 0.5 s, aim down, 1.5 s, R held 1.2 s (holster) with the aim still held,
        1.5 s, aim up, 0.5 s, A up.
review: item 9, one clip per weapon. Sneak off first. Aim down, 1.5 s standing, Left Ctrl (sneak), 1.5 s, A down
        3.0 s, A up, 1.5 s, Left Ctrl (stand), 1.5 s, aim up.
heads:  the hair's top in every frame of <name>.mp4 at --fps (tools/head_top.py on x --x0 to --x1, y 0 to 700;
        0 is a cut head). Writes <name>-heads.csv; prints per part between the marks (from the mark + 0.6 s to
        the next mark) the median, the lowest y and the frames at 0, and every run of frames at 0 or under 15.
an:     the frame log's rows against the marks: per part the medians of cam_height, aim_height, aim_cls, a,
        sneak_q, the sneak bit of mv_out, the camera over the feet; the largest step of cam_height in one frame
        and where; for each change of the sneak bit the time until sneak_q has gone the whole way.
"""
import argparse
import csv
import json
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VK = {"A": "0x41", "R": "0x52", "LCTRL": "0xA2"}
SNEAK_BIT = 0x400


def game_imports():
    global fd, wait, frame_now, slice_log, wc_p3, Rec
    import fnv_drive as fd  # noqa: F401
    from fnv_drive import wait, frame_now, slice_log  # noqa: F401
    import wc_p3  # noqa: F401
    from wc_p3_v16 import Rec  # noqa: F401


def start(out: Path, g, name: str, seconds: float, sneak: bool):
    wc_p3.third_check(out, g)
    wc_p3.cmd_sneak(out, g, sneak)
    wait(0.8)
    f0 = frame_now()
    rec = Rec(out, name, seconds)
    wait(0.5)
    return f0, rec


def end(out: Path, name: str, f0: int, rec, meta: dict):
    wait(0.8)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    rec.note(f"script done; frames {f0} to {f1}, {n} rows")
    rec.finish(dict(meta, f0=f0, f1=f1))


def tap(g, rec, key: str, label: str, mark: str):
    g.key(VK[key])
    rec.note(label, mark)


def cmd_stance(out: Path, g, name: str):
    f0, rec = start(out, g, name, 0.5 + 1.5 * 3 + 0.4 + 2.5, False)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.5)
    tap(g, rec, "LCTRL", "Left Ctrl (sneak)", "sneak")
    wait(1.5)
    tap(g, rec, "LCTRL", "Left Ctrl (stand)", "stand")
    wait(1.5)
    g.aim(False)
    rec.note("aim up", "aim_up")
    end(out, name, f0, rec, {"cmd": "stance"})


def cmd_aimin(out: Path, g, name: str):
    f0, rec = start(out, g, name, 0.5 + 3.0 + 2.5, True)
    g.c(f"key {VK['A']} down")
    rec.note("A down", "keys")
    wait(1.0)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.0)
    g.aim(False)
    rec.note("aim up", "aim_up")
    wait(1.0)
    g.c(f"key {VK['A']} up")
    rec.note("A up", "keys_up")
    end(out, name, f0, rec, {"cmd": "aimin"})


def cmd_keep(out: Path, g, name: str):
    f0, rec = start(out, g, name, 0.5 + 0.5 + 1.5 + 1.2 + 1.5 + 0.5 + 2.5, True)
    g.c(f"key {VK['A']} down")
    rec.note("A down", "keys")
    wait(0.5)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.5)
    rec.note("R down (holster, aim held)", "holster")
    g.c(f"hold {VK['R']} 1200")
    rec.note("R up", "holster_up")
    wait(1.5)
    g.aim(False)
    rec.note("aim up", "aim_up")
    wait(0.5)
    g.c(f"key {VK['A']} up")
    rec.note("A up", "keys_up")
    end(out, name, f0, rec, {"cmd": "keep"})


def cmd_keepcon(out: Path, g, name: str):
    """item 7 again: R held under a held aim did not holster in the game (2026-11-29), so the weapon is taken
    away by console (`player.unequipitem` of the Varmint Rifle) while the aim is held, in the still sneak."""
    f0, rec = start(out, g, name, 0.5 + 1.5 + 9.0 + 1.5 + 0.5 + 2.5, True)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.5)
    rec.note("console: unequip the rifle (aim held)", "unequip")
    g.console([f"player.unequipitem {fd.RIFLE} 0 1"])
    rec.note("console closed", "console_closed")
    wait(1.5)
    g.aim(False)
    rec.note("aim up", "aim_up")
    end(out, name, f0, rec, {"cmd": "keepcon"})


def cmd_review(out: Path, g, name: str):
    f0, rec = start(out, g, name, 0.5 + 1.5 + 1.5 + 3.0 + 1.5 + 1.5 + 0.4 + 2.5, False)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.5)
    tap(g, rec, "LCTRL", "Left Ctrl (sneak)", "sneak")
    wait(1.5)
    g.c(f"key {VK['A']} down")
    rec.note("A down", "keys")
    wait(3.0)
    g.c(f"key {VK['A']} up")
    rec.note("A up", "keys_up")
    wait(1.5)
    tap(g, rec, "LCTRL", "Left Ctrl (stand)", "stand")
    wait(1.5)
    g.aim(False)
    rec.note("aim up", "aim_up")
    end(out, name, f0, rec, {"cmd": "review"})


# ---------------------------------------------------------------- analysis (no game needed)

def load_meta(out: Path, name: str) -> dict:
    return json.loads((out / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])


def parts_of(marks: dict) -> list[tuple[str, float, float]]:
    seq = sorted((t, k) for k, t in marks.items() if k != "rec")
    res = []
    for i, (t, k) in enumerate(seq):
        t1 = seq[i + 1][0] if i + 1 < len(seq) else t + 1.0
        res.append((k, t, t1))
    return res


def cmd_heads(out: Path, name: str, fps: float, x0: int, x1: int, scratch: Path):
    sys.path.insert(0, str(HERE))
    import head_top
    from um.win import ffmpeg_win
    meta = load_meta(out, name)
    d = scratch / f"heads_{name}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-i", str(out / f"{name}.mp4"),
                    "-vf", f"fps={fps},crop={x1 - x0}:700:{x0}:0", str(d / "f%04d.png")], check=True)
    res = []
    for p in sorted(d.glob("f*.png")):
        t = (int(p.stem[1:]) - 1) / fps
        h = head_top.head_top(p, 0, x1 - x0, 12, 700)
        res.append((round(t, 4), h[0] if h else None))
    with open(out / f"{name}-heads.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_clip", "head_top_y"])
        w.writerows(res)
    print(f"-- {name}: {len(res)} frames at {fps} fps, x {x0} to {x1}")
    for k, t0, t1 in parts_of(meta["marks"]):
        v = [y for t, y in res if t0 + 0.6 <= t <= t1 and y is not None]
        allv = [y for t, y in res if t0 <= t <= t1 and y is not None]
        if v:
            print(f"  {k:10s} {t0:6.2f} to {t1:6.2f}: median {statistics.median(v)}, lowest {min(v)}, highest "
                  f"{max(v)}, n {len(v)}; whole part: at 0 in {sum(1 for y in allv if y == 0)} of {len(allv)}")
    runs, cur = [], None
    for t, y in res:
        low = y is not None and y < 15
        if low and cur is None:
            cur = [t, t, y]
        elif low:
            cur[1], cur[2] = t, min(cur[2], y)
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    for a, b, y in runs:
        print(f"  under 15 px: {a:.3f} to {b:.3f} ({round((b - a) * fps) + 1} frames), lowest {y}")
    return res


def fl(r: dict, k: str) -> float:
    try:
        return float(r[k])
    except (KeyError, TypeError, ValueError):
        return float("nan")


def sneak_bit(r: dict) -> int:
    return int(bool(int(r.get("mv_out") or "0", 16) & SNEAK_BIT))


def cmd_an(out: Path, name: str):
    meta = load_meta(out, name)
    with open(out / f"{name}-frames.csv", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("have_cam") == "1"]
    i_aim = next(i for i, r in enumerate(rows) if r.get("aim_on") == "1")
    off = fl(rows[i_aim], "t") - meta["marks"]["aim"]
    print(f"-- {name}: {len(rows)} rows; log t - clip t = {off:.3f} (first aim_on row)")
    for k, t0, t1 in parts_of(meta["marks"]):
        sel = [r for r in rows if t0 + 0.6 <= fl(r, "t") - off <= t1]
        if not sel:
            continue

        def med(key):
            v = [fl(r, key) for r in sel]
            return round(statistics.median(v), 2)
        print(f"  {k:10s} {t0:6.2f}: cam_height {med('cam_height')}, aim_height {med('aim_height')}, aim_cls "
              f"{sorted({str(r.get('aim_cls')) for r in sel})}, a {med('a')}, sneak_q {med('sneak_q')}, sneak bit "
              f"{sorted({sneak_bit(r) for r in sel})}, weapon_out {sorted({str(r.get('weapon_out')) for r in sel})}, "
              f"cam over feet {round(statistics.median([fl(r, 'out_z') - fl(r, 'pos_z') for r in sel]), 2)}, n "
              f"{len(sel)}")
    steps = [(abs(fl(b, "cam_height") - fl(a, "cam_height")), fl(b, "t") - off, fl(a, "cam_height"),
              fl(b, "cam_height")) for a, b in zip(rows, rows[1:])]
    big = max(steps)
    print(f"  largest cam_height step in one frame: {big[0]:.3f} at clip t {big[1]:.3f} ({big[2]:.2f} to "
          f"{big[3]:.2f}); cam_height from {fl(rows[0], 'cam_height'):.2f} to max "
          f"{max(fl(r, 'cam_height') for r in rows):.2f}")
    for i in range(1, len(rows)):
        if sneak_bit(rows[i]) == sneak_bit(rows[i - 1]):
            continue
        want = float(sneak_bit(rows[i]))
        t_ch = fl(rows[i], "t")
        j = next((j for j in range(i, len(rows)) if abs(fl(rows[j], "sneak_q") - want) < 1e-4), None)
        t_done = f"{fl(rows[j], 't') - t_ch:.3f} s" if j is not None else "not reached"
        print(f"  sneak bit to {int(want)} at clip t {t_ch - off:.3f}: sneak_q {fl(rows[i], 'sneak_q'):.3f} in "
              f"that row, all the way in {t_done}; cam over feet then "
              f"{fl(rows[i], 'out_z') - fl(rows[i], 'pos_z'):.2f}")
    for i in range(1, len(rows)):
        for key in ("aim_cls", "weapon_out"):
            if rows[i].get(key) != rows[i - 1].get(key):
                print(f"  {key} {rows[i - 1].get(key)} to {rows[i].get(key)} at clip t {fl(rows[i], 't') - off:.3f}"
                      f" (a {fl(rows[i], 'a'):.3f}, aim_height {fl(rows[i], 'aim_height'):.2f}, cam_height "
                      f"{fl(rows[i], 'cam_height'):.2f})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("--scratch", type=Path, default=Path.cwd() / "_scratch")
    sub = p.add_subparsers(dest="cmd", required=True)
    for c in ("stance", "aimin", "keep", "keepcon", "review"):
        s = sub.add_parser(c)
        s.add_argument("out", type=Path)
        s.add_argument("name")
    h = sub.add_parser("heads")
    h.add_argument("out", type=Path)
    h.add_argument("names", nargs="+")
    h.add_argument("--fps", type=float, default=60.0)
    h.add_argument("--x0", type=int, default=0)
    h.add_argument("--x1", type=int, default=620)
    an = sub.add_parser("an")
    an.add_argument("out", type=Path)
    an.add_argument("names", nargs="+")
    a = p.parse_args()
    if a.cmd == "heads":
        for n in a.names:
            cmd_heads(a.out, n, a.fps, a.x0, a.x1, a.scratch)
        return 0
    if a.cmd == "an":
        for n in a.names:
            cmd_an(a.out, n)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    game_imports()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = fd.Game()
    try:
        {"stance": cmd_stance, "aimin": cmd_aimin, "keep": cmd_keep, "keepcon": cmd_keepcon,
         "review": cmd_review}[a.cmd](a.out, g, a.name)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
