r"""P3, plugin version 16's take (docs/camera-design.md, "Sneak walk at aim", the take's items 2 to 9).

    python tools/wc_p3_v16.py --mo2 <instance dir> walk <out dir> <name> [--keys A] [--still 1.5] [--walk 3.0]
                              [--after 1.5] [--sneak on|off|keep]
    python tools/wc_p3_v16.py heads <out dir> <name> [--fps 20]
    python tools/wc_p3_v16.py track <out dir> <name>
    python tools/wc_p3_v16.py --mo2 <instance dir> pose <out dir> <name> turn|shot|reload [--counts 900]
    python tools/wc_p3_v16.py --mo2 <instance dir> walkshot <out dir> <name> [--keys A] [--walk 1.5]
    python tools/wc_p3_v16.py --mo2 <instance dir> face <degrees>

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1`, third person, a weapon drawn. The sneak is set before a recording starts (`--sneak`), so
the clip holds no toggle.

walk:     a recording of one aim: aim down, --still s still, the keys down for --walk s, the keys up, --after s
          still, aim up. Writes <name>.mp4 (60 fps), <name>-frames.csv (the frame log's rows),
          <name>-actions.txt (seconds from the recording's start, and a JSON line).
heads:    the hair's top in the clip's frames (tools/head_top.py; frames cut to x 120 to 620 by ffmpeg at --fps):
          the median of the still part before the keys (aim + 0.6 s to the keys), of the walk (keys + 1.0 s to
          the keys' release) and of the still part after (release + 0.6 s to the aim's release), and the rows
          around the keys' press and release. Writes <name>-heads.csv.
track:    the frame log's rows around the keys' press and release: t from the keys, sneak_walk, raise_p,
          cam_height, the setting as found (gs_pos_z), the camera over the feet (out_z - pos_z), the point under
          the crosshair (d30_z - pos_z) and its distance from the camera; and the medians before and during the
          walk.
pose:     the still sneak at aim (sneak on first): aim down, 1.0 s, then turn (--counts mouse counts over 1.0 s,
          picture at 0.5 s into the turn), shot (left click, picture right after) or reload (R tapped, picture
          0.6 s after). Writes <name>.png, <name>-frames.csv, <name>-actions.txt.
face:     turns the camera by mouse to a yaw (0 north, 90 east), read from the frame log's view axis.
walkshot: a recording (sneak set before by tools/wc_p3.py sneak on): aim down, 1.0 s, the keys down, after --walk s one shot, 0.8 s more walk, the
          keys up, 1.0 s, aim up. The hole against the crosshair is read from the clip's frames.
"""
import argparse
import csv
import json
import math
import shutil
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import fnv_drive as fd
import head_top
import wc_p3
from fnv_drive import Game, frame_now, slice_log, wait, VK_R

HERE = Path(__file__).resolve().parent
VKS = wc_p3.VKS


class Rec:
    """capture_clip.py rec in the background; notes are seconds from the recording's start."""

    def __init__(self, out: Path, name: str, seconds: float):
        (out / "raw").mkdir(parents=True, exist_ok=True)
        self.out, self.name, self.base = out, name, str(out / "raw" / name)
        self.lines: list[str] = []
        self.marks: dict[str, float] = {}
        self.p = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", self.base, str(seconds),
                                   "--exe", "FalloutNV.exe", "--wait", "10"],
                                  stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
        assert self.p.stdout is not None
        for line in self.p.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
        self.t0 = time.perf_counter()
        self.note("recording started", "rec")

    def note(self, text: str, mark: str | None = None):
        t = time.perf_counter() - self.t0
        self.lines.append(f"{t:7.3f}  {text}")
        if mark:
            self.marks[mark] = t
        print(self.lines[-1], flush=True)

    def finish(self, meta: dict):
        assert self.p.stdout is not None
        for line in self.p.stdout:
            print("rec:", line.rstrip(), flush=True)
        self.p.wait()
        clip = self.out / f"{self.name}.mp4"
        fd.cmd_finish(argparse.Namespace(out_base=self.base, clip=str(clip)))
        head = [f"wc_p3_v16.py {self.name}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
                "seconds from 'recording started', step:"]
        meta = dict(meta, marks=self.marks, time=time.strftime("%Y-%m-%d %H:%M:%S"))
        (self.out / f"{self.name}-actions.txt").write_text("\n".join(head + self.lines) + "\n" + json.dumps(meta)
                                                          + "\n", encoding="utf-8")
        print(clip, flush=True)


def set_sneak(out: Path, g: Game, how: str):
    if how != "keep":
        wc_p3.cmd_sneak(out, g, how == "on")
        wait(0.8)


def cmd_walk(out: Path, g: Game, name: str, keys: list[str], still: float, walk: float, after: float, sneak: str):
    wc_p3.third_check(out, g)
    set_sneak(out, g, sneak)
    vks = [VKS[k.upper()] for k in keys]
    f0 = frame_now()
    rec = Rec(out, name, 0.8 + still + walk + after + 1.5)
    wait(0.5)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(still)
    for vk in vks:
        g.c(f"key {vk} down")
    rec.note(f"keys down {'+'.join(keys) or '(none)'}", "keys")
    wait(walk)
    for vk in vks:
        g.c(f"key {vk} up")
    rec.note("keys up", "keys_up")
    wait(after)
    g.aim(False)
    rec.note("aim up", "aim_up")
    wait(0.8)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    rec.note(f"script done; frames {f0} to {f1}, {n} rows")
    rec.finish({"keys": keys, "still": still, "walk": walk, "after": after, "f0": f0, "f1": f1})


def load_meta(out: Path, name: str) -> dict:
    return json.loads((out / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])


def rows_of(out: Path, name: str) -> list[dict]:
    with open(out / f"{name}-frames.csv", newline="") as fh:
        return [r for r in csv.DictReader(fh) if r.get("have_cam") == "1"]


def log_offset(rows: list[dict], meta: dict) -> float:
    """Frame log t minus clip t, from the first row with aim_on = 1 and the aim's note."""
    i = next(i for i, r in enumerate(rows) if r.get("aim_on") == "1")
    return float(rows[i]["t"]) - meta["marks"]["aim"]


def cmd_heads(out: Path, name: str, fps: float, scratch: Path):
    meta = load_meta(out, name)
    m = meta["marks"]
    d = scratch / f"heads_{name}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    subprocess.run([fd.ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-i", str(out / f"{name}.mp4"),
                    "-vf", f"fps={fps},crop=500:700:120:0", str(d / "f%04d.png")], check=True)
    res = []
    for p in sorted(d.glob("f*.png")):
        t = (int(p.stem[1:]) - 1) / fps
        h = head_top.head_top(p, 0, 500, 12, 700)
        res.append((t, h[0] if h else None))
    with open(out / f"{name}-heads.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_clip", "head_top_y"])
        w.writerows(res)

    def med(t0, t1):
        v = [y for t, y in res if t0 <= t <= t1 and y is not None]
        return (statistics.median(v), min(v), max(v), len(v)) if v else None

    end_walk = m.get("keys_up", m["keys"] + meta.get("walk", 0))
    parts = {"still before": med(m["aim"] + 0.6, m["keys"]),
             "walk": med(m["keys"] + 1.0, end_walk),
             "still after": med(end_walk + 0.6, m.get("aim_up", end_walk + 1.5))}
    for k, v in parts.items():
        print(f"{name} {k}: " + (f"median {v[0]}, min {v[1]}, max {v[2]}, n {v[3]}" if v else "no frames"))
    for label, t_ev in (("keys down", m["keys"]), ("keys up", end_walk)):
        seq = [f"{t - t_ev:+.2f}:{y}" for t, y in res if -0.3 <= t - t_ev <= 0.8]
        print(f"{name} around {label}: " + " ".join(seq))
    return parts


def cmd_track(out: Path, name: str):
    meta = load_meta(out, name)
    rows = rows_of(out, name)
    off = log_offset(rows, meta)
    m = meta["marks"]
    t_keys = m["keys"] + off
    t_up = m.get("keys_up", m["keys"] + meta.get("walk", 0)) + off

    def f(r, k):
        return float(r[k])

    def dist(r):
        return math.dist([f(r, "out_x"), f(r, "out_y"), f(r, "out_z")], [f(r, "d30_x"), f(r, "d30_y"), f(r, "d30_z")])

    def line(r, t_ev):
        return (f"{f(r, 't') - t_ev:+.3f}  sw {r['sneak_walk']}  p {f(r, 'raise_p'):.3f}  h {f(r, 'cam_height'):7.2f}"
                f"  gs {f(r, 'gs_pos_z'):7.2f}  cam {f(r, 'out_z') - f(r, 'pos_z'):6.2f}"
                f"  d30 {f(r, 'd30_z') - f(r, 'pos_z'):7.2f}  dist {dist(r):7.1f}  mv_out {r['mv_out']}")

    for label, t_ev in (("keys down", t_keys), ("keys up", t_up)):
        print(f"-- {name}, around {label} (t from it)")
        for r in rows:
            if -0.1 <= f(r, "t") - t_ev <= 0.6:
                print(line(r, t_ev))

    def med(t0, t1, fn):
        v = [fn(r) for r in rows if t0 <= f(r, "t") <= t1]
        return round(statistics.median(v), 2) if v else None

    t_aim = m["aim"] + off
    for label, (t0, t1) in (("still", (t_aim + 0.6, t_keys)), ("walk", (t_keys + 1.0, t_up))):
        print(f"{name} {label}: cam {med(t0, t1, lambda r: f(r, 'out_z') - f(r, 'pos_z'))}, d30 over feet "
              f"{med(t0, t1, lambda r: f(r, 'd30_z') - f(r, 'pos_z'))}, d30 z {med(t0, t1, lambda r: f(r, 'd30_z'))}, "
              f"dist {med(t0, t1, dist)}, height {med(t0, t1, lambda r: f(r, 'cam_height'))}")


def cmd_pose(out: Path, g: Game, name: str, what: str, counts: int):
    wc_p3.third_check(out, g)
    f0 = frame_now()
    t0 = time.perf_counter()
    lines = []

    def note(text):
        lines.append(f"{time.perf_counter() - t0:.3f}  {text}")
        print(lines[-1], flush=True)

    g.aim(True)
    note("aim down")
    wait(1.0)
    if what == "turn":
        th = threading.Thread(target=g.turn, args=(counts, 0, 1.0))
        th.start()
        note(f"turn start, {counts} counts over 1.0 s")
        wait(0.5)
        fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
        note("picture returned")
        th.join()
        note("turn done")
    elif what == "shot":
        g.c("mdown 800 450 left")
        wait(0.06)
        g.c("mup left")
        note("shot")
        fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
        note("picture returned")
    else:
        g.key(VK_R, pause=0.1)
        note("R tapped")
        wait(0.6)
        fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)
        note("picture returned")
    wait(1.0)
    g.aim(False)
    note("aim up")
    wait(1.0)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    note(f"frames {f0} to {f1}, {n} rows")
    (out / f"{name}-actions.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_walkshot(out: Path, g: Game, name: str, keys: list[str], walk: float):
    wc_p3.third_check(out, g)
    vks = [VKS[k.upper()] for k in keys]
    f0 = frame_now()
    rec = Rec(out, name, 0.8 + 1.0 + walk + 0.8 + 1.0 + 1.5)
    wait(0.5)
    g.aim(True)
    rec.note("aim down", "aim")
    wait(1.0)
    for vk in vks:
        g.c(f"key {vk} down")
    rec.note(f"keys down {'+'.join(keys)}", "keys")
    wait(walk)
    g.c("mdown 800 450 left")
    wait(0.06)
    g.c("mup left")
    rec.note("shot", "shot")
    wait(0.8)
    for vk in vks:
        g.c(f"key {vk} up")
    rec.note("keys up", "keys_up")
    wait(1.0)
    g.aim(False)
    rec.note("aim up", "aim_up")
    wait(0.8)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    rec.note(f"script done; frames {f0} to {f1}, {n} rows")
    rec.finish({"keys": keys, "walk": walk, "f0": f0, "f1": f1})


def view_yaw() -> float:
    r = fd.last_row()
    return math.degrees(math.atan2(float(r["r1"]), float(r["r4"]))) % 360


def cmd_face(g: Game, target: float, per_count: float):
    """Turn the camera by mouse until its yaw (from the view axis r1, r4) is target. With M3 on, the mouse turns
    the camera and the body follows only at aim or in motion, so `player.setangle z` is not enough."""
    for _ in range(4):
        need = (target - view_yaw() + 180) % 360 - 180
        if abs(need) < 0.15:
            break
        g.c(f"rel {round(need / per_count)} 0")
        wait(0.4)
    print(f"view yaw {view_yaw():.2f}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    p.add_argument("--scratch", type=Path, default=Path.cwd() / "_scratch")
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("walk")
    w.add_argument("out", type=Path)
    w.add_argument("name")
    w.add_argument("--keys", nargs="*", default=["A"])
    w.add_argument("--still", type=float, default=1.5)
    w.add_argument("--walk", type=float, default=3.0)
    w.add_argument("--after", type=float, default=1.5)
    w.add_argument("--sneak", choices=["on", "off", "keep"], default="on")
    h = sub.add_parser("heads")
    h.add_argument("out", type=Path)
    h.add_argument("names", nargs="+")
    h.add_argument("--fps", type=float, default=20.0)
    t = sub.add_parser("track")
    t.add_argument("out", type=Path)
    t.add_argument("names", nargs="+")
    po = sub.add_parser("pose")
    po.add_argument("out", type=Path)
    po.add_argument("name")
    po.add_argument("what", choices=["turn", "shot", "reload"])
    po.add_argument("--counts", type=int, default=900)
    ws = sub.add_parser("walkshot")
    ws.add_argument("out", type=Path)
    ws.add_argument("name")
    ws.add_argument("--keys", nargs="*", default=["A"])
    ws.add_argument("--walk", type=float, default=1.5)
    fa = sub.add_parser("face")
    fa.add_argument("degrees", type=float)
    fa.add_argument("--per-count", type=float, default=0.0629, help="degrees per mouse count at rest (measured)")
    a = p.parse_args()
    if a.cmd == "heads":
        for n in a.names:
            cmd_heads(a.out, n, a.fps, a.scratch)
        return 0
    if a.cmd == "track":
        for n in a.names:
            cmd_track(a.out, n)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if a.cmd != "face":
        a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    try:
        if a.cmd == "face":
            cmd_face(g, a.degrees, a.per_count)
        elif a.cmd == "walk":
            cmd_walk(a.out, g, a.name, a.keys, a.still, a.walk, a.after, a.sneak)
        elif a.cmd == "pose":
            cmd_pose(a.out, g, a.name, a.what, a.counts)
        else:
            cmd_walkshot(a.out, g, a.name, a.keys, a.walk)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
