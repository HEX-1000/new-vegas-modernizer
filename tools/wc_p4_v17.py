r"""P4, plugin version 17's take (docs/feature-plan.md, P4, "Version 17's take", items 2 to 6).

    python tools/wc_p4_v17.py --mo2 <instance dir> still <out dir> <name> [--aim] [--hold 1.2]
    python tools/wc_p4_v17.py --mo2 <instance dir> poses <out dir> <tag> [--aim] [--rest] [--poses now A B C]
    python tools/wc_p4_v17.py --mo2 <instance dir> states <out dir> <name> [--rec]
    python tools/wc_p4_v17.py --mo2 <instance dir> stateaims <out dir> <tag>
    python tools/wc_p4_v17.py --mo2 <instance dir> motion <out dir> <name> --legs fwd|side|view|wall [--rec]
    python tools/wc_p4_v17.py --mo2 <instance dir> path <out dir> <name> [--strength 1]
    python tools/wc_p4_v17.py --mo2 <instance dir> knock <out dir> <name> [--keys D --hold 0.5] [--mouse 0]
                              [--rec SECONDS] [--aim-first]
    python tools/wc_p4_v17.py --mo2 <instance dir> spot <x> <y> <z> <view>
    python tools/wc_p4_v17.py project <frames.csv> [<frames.csv> ...]
    python tools/wc_p4_v17.py states-an <out dir> <name>
    python tools/wc_p4_v17.py motion-an <out dir> <name>
    python tools/wc_p4_v17.py getup-an <frames.csv> [<frames.csv> ...]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1` (`bLogMove = 1` for knock), third person, `tgm` on. Bindings of the list: W runs ("always
run" on), Caps Lock toggles it (a walk), Left Shift is the sprint, Left Ctrl the sneak (a toggle), R draws (a
tap) and holsters (held), F the view, Right Ctrl the console.

still:     a full-size picture <name>.png; with --aim the right mouse button is held --hold s first. Writes
           <name>-frames.csv (the rows of the still) and prints `project` for its last rows.
poses:     the four rest poses of the design (now 38/-15/179, A 45/-18/150, B 50/-20/130, C 55/-22/110), set
           in the copy's INI one after the other (Camera.fRestSide, fRestHeight, fRestDistance; the plugin reads
           the file again within 0.5 s); per pose a still at rest (--rest) and one at full aim (--aim). Names
           <tag>_<pose>_rest and <tag>_<pose>_aim. The INI is left at the last pose.
states:    item 4. Holstered and standing at the start: R tap (draw), 3 s, Left Ctrl (sneak), 3 s, Left Ctrl
           (stand), 3 s, R held (holster), 3 s. --rec records it. <name>-frames.csv, <name>-actions.txt.
stateaims: item 4's aims: draw, 2 s, aim 1.5 s with a picture (<tag>_drawn_aim), aim up 2 s, sneak, 2 s, aim
           1.5 s with a picture (<tag>_sneak_aim), aim up, stand, holster.
motion:    item 5. fwd: Caps Lock (walk), W 3 s, Caps Lock (run) 3 s, Left Shift (sprint) 3 s, all up, 2 s.
           side: A 2 s, 1.5 s, D 2 s, 1.5 s, S 2 s, 1.5 s. view: W 2 s, F (first person) 1.5 s, F (third) 2 s,
           all up. wall: Left Shift + W 2 s, all up.
path:      item 6, the review path: Dynamic.fStrength set first; recorded: walk 2 s, run 2 s, sprint 2 s, stop
           1.5 s, A 1.5 s, stop 1 s, D 1.5 s, stop 1 s, sneak 1.5 s, draw 2 s, aim 1.5 s, a shot, 1 s, aim up
           1 s, holster 2.5 s, stand 1.5 s. The player is put on the spot given by `spot` before (the caller).
knock:     item 2: wc_p2_talk's place at S3's street spot with view 90 (W tap: body and view together), --keys
           held --hold s (D 0.5: the body about 90 degrees from the view, S 1.0: about 180, '' none), --aim-first
           (aim 1 s before the knockdown), then `pushactoraway player 5` from Easy Pete; --mouse N moves the mouse
           N counts a second to the right from the push until `knocked` is 0; after that 3 s, D 1 s (the body
           turns to the key), 2 s. Writes <name>-frames.csv, <name>-NVCombat.log, pictures, <name>.mp4 with --rec.
spot:      the player to x y z with the view turned to <view> and the body brought to it (a W tap), level.
project:   per row (the last of each 0.5 s): the player's middle (pos + 60 up) projected through the camera node
           (out, r0..r8, the FOV fov_out across 1920 px): px left of the picture's centre, the camera's distance
           along the view axis, and cam_side, cam_height, cam_dist, aim_dist, a, dyn_on.
states-an: item 4's numbers from <name>-frames.csv: the events (weapon_out, the sneak bit), the values just
           before the next event, the time from an event until the row's weight is 0.95 or 0.05, and the glides:
           per row cam_dist, chase of the next row, b_head, and rows where b_head does not follow.
motion-an: item 5's numbers: per leg the steady part (1.0 s after its start to its end): medians, spread and
           row-to-row spread of dyn_fwd, dyn_right; medians of cam_dist, fov_out, cam_side, the ground speed.
getup-an:  item 2's rows: the row in which `knocked` goes from 5 to 6, and the rows around it: heading,
           view_yaw, seat_rot, turn_getup, the camera's yaw atan2(r1, r4) and the steps against the row before.
"""
import argparse
import csv
import json
import math
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSES = {"now": (38, -15, 179), "A": (45, -18, 150), "B": (50, -20, 130), "C": (55, -22, 110)}
VK = {"W": "0x57", "A": "0x41", "S": "0x53", "D": "0x44", "R": "0x52", "F": "0x46", "CAPS": "0x14",
      "LSHIFT": "0xA0", "LCTRL": "0xA2"}
SNEAK_BIT = 0x400
STREET = (-71850.0, 2230.0, 8354.0)


# ---------------------------------------------------------------- reading the frame log (no game needed)

def rows_of(path: Path) -> list[dict]:
    with open(path, newline="") as fh:
        return [r for r in csv.DictReader(fh) if r.get("have_cam") == "1"]


def fl(r: dict, k: str) -> float:
    try:
        return float(r[k])
    except (KeyError, ValueError, TypeError):
        return float("nan")


def deg(v) -> float:
    return math.degrees(float(v)) % 360


def project(r: dict) -> dict:
    """The player's middle through the camera node of the row."""
    d = [fl(r, "pos_x") - fl(r, "out_x"), fl(r, "pos_y") - fl(r, "out_y"), fl(r, "pos_z") + 60 - fl(r, "out_z")]
    right = (fl(r, "r0"), fl(r, "r3"), fl(r, "r6"))
    fwd = (fl(r, "r1"), fl(r, "r4"), fl(r, "r7"))
    up = (fl(r, "r2"), fl(r, "r5"), fl(r, "r8"))
    x = sum(a * b for a, b in zip(d, right))
    y = sum(a * b for a, b in zip(d, fwd))
    z = sum(a * b for a, b in zip(d, up))
    fov = fl(r, "fov_out")
    f = 960.0 / math.tan(math.radians(fov) / 2) if fov == fov and fov > 1 else 960.0
    return {"left_px": -f * x / y if y else float("nan"), "up_px": f * z / y if y else float("nan"),
            "depth": y, "fov": fov, "f": f}


def cmd_project(paths: list[Path]):
    for p in paths:
        rows = rows_of(p)
        print(f"-- {p.name}: {len(rows)} rows")
        last_t = -1.0
        for r in rows:
            if fl(r, "t") - last_t < 0.5 and r is not rows[-1]:
                continue
            last_t = fl(r, "t")
            pr = project(r)
            print(f"t {fl(r, 't'):8.3f}  left {pr['left_px']:6.1f} px  depth {pr['depth']:6.1f}  fov {pr['fov']:5.2f}  "
                  f"side {r.get('cam_side')}  height {r.get('cam_height')}  dist {r.get('cam_dist')}  "
                  f"aim_dist {r.get('aim_dist')}  a {r.get('a')}  dyn_on {r.get('dyn_on')}  b_head {r.get('b_head')}  "
                  f"chase {r.get('chase')}")


def sneaking(r: dict) -> bool:
    try:
        return bool(int(r.get("mv_in", "0") or "0", 16) & SNEAK_BIT)
    except ValueError:
        return False


def cmd_states_an(out: Path, name: str):
    rows = rows_of(out / f"{name}-frames.csv")
    ev = []
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        if a.get("weapon_out") != b.get("weapon_out"):
            ev.append((i, f"weapon_out {a.get('weapon_out')} -> {b.get('weapon_out')}", "dyn_drawn",
                       b.get("weapon_out") == "1"))
        if sneaking(a) != sneaking(b):
            ev.append((i, f"sneak {int(sneaking(a))} -> {int(sneaking(b))}", "dyn_sneak", sneaking(b)))
    ev.sort()
    print(f"{name}: {len(rows)} rows, t {fl(rows[0], 't'):.3f} to {fl(rows[-1], 't'):.3f}")
    for n, (i, what, col, up) in enumerate(ev):
        t0 = fl(rows[i], "t")
        end = ev[n + 1][0] - 1 if n + 1 < len(ev) else len(rows) - 1
        target = 0.95 if up else 0.05
        hit = next((r for r in rows[i:end + 1] if (fl(r, col) >= target if up else fl(r, col) <= target)), None)
        t_hit = f"{fl(hit, 't') - t0:.3f} s" if hit else "not reached"
        e = rows[end]
        print(f"t {t0:8.3f}  {what}: {col} at {target} after {t_hit}; at the state's end (t {fl(e, 't'):.3f}): "
              f"cam_side {e.get('cam_side')}, cam_height {e.get('cam_height')}, cam_dist {e.get('cam_dist')}, "
              f"fov_out {e.get('fov_out')}, dyn_drawn {e.get('dyn_drawn')}, dyn_sneak {e.get('dyn_sneak')}, "
              f"dyn_sprint {e.get('dyn_sprint')}, dyn_on {e.get('dyn_on')}, chase {e.get('chase')}, "
              f"b_head {e.get('b_head')}")
        # the glide: rows from the event while cam_dist moves
        glide = []
        for j in range(i, min(end, i + 90)):
            glide.append(j)
        bad = []
        lines = []
        for j in glide:
            r, nx = rows[j], rows[j + 1]
            dc = fl(nx, "cam_dist") - fl(r, "cam_dist")
            db = fl(nx, "b_head") - fl(r, "b_head")
            lines.append(f"    t {fl(r, 't') - t0:+.3f}  cam_dist {fl(r, 'cam_dist'):8.3f}  next chase "
                         f"{fl(nx, 'chase'):8.3f}  b_head {fl(r, 'b_head'):8.3f}  d cam {dc:+.3f}  d b_head {db:+.3f}")
            if abs(fl(nx, "chase") - fl(r, "cam_dist")) > 0.05 and r.get("dyn_on") == "1":
                bad.append(f"chase of the next row {fl(nx, 'chase'):.3f} vs cam_dist {fl(r, 'cam_dist'):.3f} "
                           f"at t {fl(r, 't') - t0:+.3f}")
            if abs(dc) > 0.05 and (abs(db) < 0.01 or abs(db) > 3 * abs(dc) + 0.5):
                bad.append(f"b_head step {db:+.3f} against cam_dist step {dc:+.3f} at t {fl(r, 't') - t0:+.3f}")
        moving = [ln for ln, j in zip(lines, glide) if abs(fl(rows[j + 1], "cam_dist") - fl(rows[j], "cam_dist")) > 0.01]
        print(f"  glide rows with cam_dist moving: {len(moving)}; first ones:")
        for ln in moving[:6]:
            print(ln)
        print(f"  rows that do not follow: {len(bad)}" + ("" if not bad else "; " + "; ".join(bad[:6])))


def legs_of(out: Path, name: str):
    meta = json.loads((out / f"{name}-actions.txt").read_text(encoding="utf-8").strip().splitlines()[-1])
    return meta


def cmd_motion_an(out: Path, name: str):
    meta = legs_of(out, name)
    rows = rows_of(out / f"{name}-frames.csv")
    marks = meta["legs"]   # [(label, t_start, t_end)] in seconds from the script's t0
    # every motion take presses a key in its first leg: its first row with a key bit in mv_in is that leg's start
    r0 = next((r for r in rows if int(r.get("mv_in", "0") or "0", 16) & 0x0F), rows[0])
    t_base = fl(r0, "t") - marks[0][1]
    print(f"{name}: {len(rows)} rows; the first key row at log t {fl(r0, 't'):.3f} (frame {r0['frame']}), "
          f"the script's t0 at log t {t_base:.3f}")
    for label, s0, s1 in marks:
        a0, a1 = t_base + s0 + 1.0, t_base + s1
        part = [r for r in rows if a0 <= fl(r, "t") <= a1]
        if len(part) < 5:
            print(f"  {label}: {len(part)} rows")
            continue

        def col(k):
            return [fl(r, k) for r in part]

        def st(v):
            v = [x for x in v if x == x]
            return (f"median {statistics.median(v):.3f}, sd {statistics.pstdev(v):.3f}, min {min(v):.3f}, "
                    f"max {max(v):.3f}")

        fwd = col("dyn_fwd")
        steps = [b - a for a, b in zip(fwd, fwd[1:])]
        dt = fl(part[-1], "t") - fl(part[0], "t")
        speed = math.hypot(fl(part[-1], "pos_x") - fl(part[0], "pos_x"), fl(part[-1], "pos_y") - fl(part[0], "pos_y"))
        print(f"  {label} ({len(part)} rows, {dt:.2f} s): ground speed {speed / dt if dt else 0:.1f}; "
              f"mv_base {statistics.median(col('mv_base')):.1f}")
        print(f"    dyn_fwd   {st(fwd)}; row-to-row sd {statistics.pstdev(steps):.4f}")
        print(f"    dyn_right {st(col('dyn_right'))}")
        print(f"    cam_dist  {st(col('cam_dist'))}; fov_out {st(col('fov_out'))}")
        print(f"    cam_side  {st(col('cam_side'))}; dyn_trail {st(col('dyn_trail'))}; dyn_sprint "
              f"{st(col('dyn_sprint'))}; dt_game {st(col('dt_game'))}")


def cmd_getup_an(paths: list[Path]):
    for p in paths:
        rows = rows_of(p)
        print(f"-- {p.name}: {len(rows)} rows")
        idx = [i for i in range(1, len(rows)) if rows[i - 1].get("knocked") == "5" and rows[i].get("knocked") == "6"]
        seq = []
        last = None
        for r in rows:
            k = r.get("knocked")
            if k != last:
                seq.append(f"{k}@{r['frame']}")
                last = k
        print("  knocked sequence: " + " ".join(seq))
        gl = [r for r in rows if abs(fl(r, "turn_getup")) > 1e-6]
        for r in gl:
            print(f"  turn_getup {math.degrees(fl(r, 'turn_getup')):+.2f} deg in frame {r['frame']} (knocked {r['knocked']})")
        for i in idx:
            print(f"  5 -> 6 at row {i}, frame {rows[i]['frame']}:")
            for j in range(max(1, i - 3), min(len(rows), i + 5)):
                a, b = rows[j - 1], rows[j]

                def cy(r):
                    return math.degrees(math.atan2(fl(r, "r1"), fl(r, "r4"))) % 360

                def dd(x, y):
                    return (y - x + 180) % 360 - 180

                print(f"    frame {b['frame']} knocked {b['knocked']}: heading {deg(b['heading']):7.2f} "
                      f"({dd(deg(a['heading']), deg(b['heading'])):+7.2f})  view_yaw {deg(b['view_yaw']):7.2f} "
                      f"({dd(deg(a['view_yaw']), deg(b['view_yaw'])):+6.2f})  seat_rot {fl(b, 'seat_rot'):+8.4f} "
                      f"({math.degrees(fl(b, 'seat_rot') - fl(a, 'seat_rot')):+7.2f} deg)  turn_getup "
                      f"{math.degrees(fl(b, 'turn_getup')):+7.2f}  cam yaw {cy(b):7.2f} ({dd(cy(a), cy(b)):+6.2f})  "
                      f"turn_moved {b.get('turn_moved')}  owned {b.get('owned')}")


# ---------------------------------------------------------------- driving the game

def game_imports():
    global fd, Game, wait, last_row, frame_now, slice_log, wc_p3, wc_s3, wc_p2, wc_p2_talk
    import fnv_drive as fd  # noqa: F401
    from fnv_drive import Game, wait, last_row, frame_now, slice_log  # noqa: F401
    import wc_p3  # noqa: F401
    import wc_s3  # noqa: F401
    import wc_p2  # noqa: F401
    import wc_p2_talk  # noqa: F401


class Rec:
    """capture_clip.py rec in the background; notes are seconds from the recording's start."""

    def __init__(self, out: Path, name: str, seconds: float):
        (out / "raw").mkdir(parents=True, exist_ok=True)
        self.out, self.name, self.base = out, name, str(out / "raw" / name)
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

    def finish(self):
        assert self.p.stdout is not None
        for line in self.p.stdout:
            print("rec:", line.rstrip(), flush=True)
        self.p.wait()
        clip = self.out / f"{self.name}.mp4"
        fd.cmd_finish(argparse.Namespace(out_base=self.base, clip=str(clip)))
        print(clip, flush=True)


class Script:
    """Notes with seconds from t0, the frame number at t0, and the legs' times."""

    def __init__(self, out: Path, name: str):
        self.out, self.name = out, name
        self.f0 = frame_now()
        self.lines: list[str] = []
        self.legs: list[tuple[str, float, float]] = []
        self.marks: dict[str, float] = {}
        self.t0 = time.perf_counter()
        self.frame_t0 = int(last_row()["frame"])
        self.t_frame_t0 = time.perf_counter() - self.t0   # seconds after t0 at which frame_t0 was read
        self.note("t0")

    def now(self) -> float:
        return time.perf_counter() - self.t0

    def note(self, text: str, mark: str | None = None):
        t = self.now()
        self.lines.append(f"{t:7.3f}  {text}")
        if mark:
            self.marks[mark] = t
        print(self.lines[-1], flush=True)

    def leg(self, label: str, press: list[str], release: list[str], seconds: float, g):
        g.change_keys([VK[k] for k in release], [VK[k] for k in press])
        s0 = self.now()
        self.note(f"{label}: up {'+'.join(release) or '-'}, down {'+'.join(press) or '-'}")
        wait(seconds)
        self.legs.append((label, s0, self.now()))

    def tap(self, g, key: str, label: str, after: float = 0.0, pause: float = 0.12, press: float = 0.0):
        if press:
            g.c(f"key {VK[key]} down")
            time.sleep(press)
            g.c(f"key {VK[key]} up")
            time.sleep(pause)
        else:
            g.key(VK[key], pause=pause)
        self.note(label, label)
        if after:
            wait(after)

    def done(self, extra: dict | None = None):
        wait(0.8)
        f1 = frame_now()
        n = slice_log(self.f0, f1, self.out / f"{self.name}-frames.csv")
        self.note(f"frames {self.f0} to {f1}, {n} rows")
        meta = dict(extra or {}, legs=self.legs, marks=self.marks, f0=self.f0, f1=f1, frame_t0=self.frame_t0,
                    t_frame_t0=self.t_frame_t0, time=time.strftime("%Y-%m-%d %H:%M:%S"))
        (self.out / f"{self.name}-actions.txt").write_text("\n".join(self.lines) + "\n" + json.dumps(meta) + "\n",
                                                           encoding="utf-8")


def ini_set(mo2: Path, pairs: list[str]):
    r = subprocess.run([sys.executable, str(HERE / "nvc_ini.py"), "--mo2", str(mo2), "set", *pairs],
                       capture_output=True, text=True)
    print(f"ini: {' '.join(pairs)} -> {r.returncode} {r.stdout.strip()} {r.stderr.strip()}", flush=True)
    if r.returncode:
        sys.exit("nvc_ini.py failed")
    wait(1.2)


def shot(out: Path, name: str):
    fd.shot(str(out / f"{name}.png"), exe="FalloutNV.exe", scale=1.0)


def cmd_still(out: Path, g, name: str, aim: bool, hold: float):
    f0 = frame_now()
    if aim:
        g.aim(True)
        wait(hold)
    g.d.focus()
    shot(out, name)
    if aim:
        wait(0.2)
        g.aim(False)
        wait(0.8)
    f1 = frame_now()
    slice_log(f0, f1, out / f"{name}-frames.csv")
    rows = rows_of(out / f"{name}-frames.csv")
    # the row of the picture: at aim the last row with a >= 0.999; at rest the last row
    pick = [r for r in rows if (fl(r, "a") >= 0.999 if aim else True)]
    r = pick[-1] if pick else rows[-1]
    pr = project(r)
    info = {k: r.get(k) for k in ("frame", "t", "a", "cam_side", "cam_height", "cam_dist", "aim_dist", "dyn_on",
                                  "fov_out", "b_head", "chase", "weapon_out", "zoom")}
    info.update(left_px=round(pr["left_px"], 1), up_px=round(pr["up_px"], 1), depth=round(pr["depth"], 1),
                view_yaw=round(deg(r["view_yaw"]), 2), pitch=round(math.degrees(math.asin(max(-1, min(1, fl(r, "r7"))))), 2))
    (out / f"{name}-still.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    print(f"{name}: {info}", flush=True)
    return info


def cmd_poses(out: Path, g, mo2: Path, tag: str, poses: list[str], rest: bool, aim: bool):
    wc_p3.third_check(out, g)
    for p in poses:
        s, h, d = POSES[p]
        ini_set(mo2, [f"Camera.fRestSide={s}", f"Camera.fRestHeight={h}", f"Camera.fRestDistance={d}"])
        wait(1.0)
        if rest:
            cmd_still(out, g, f"{tag}_{p}_rest", False, 0)
        if aim:
            cmd_still(out, g, f"{tag}_{p}_aim", True, 1.2)


def cmd_states(out: Path, g, name: str, rec: bool):
    wc_p3.third_check(out, g)
    wc_p3.set_drawn(out, g, False)
    wc_p3.cmd_sneak(out, g, False)
    wait(1.0)
    r = Rec(out, name, 18.0) if rec else None
    s = Script(out, name)
    wait(1.0)
    s.tap(g, "R", "draw", 3.0)
    s.tap(g, "LCTRL", "sneak", 3.0)
    s.tap(g, "LCTRL", "stand", 3.0)
    g.c(f"hold {VK['R']} 1200")
    s.note("holster (R held 1.2 s)", "holster")
    wait(3.0)
    s.done()
    if r:
        r.finish()


def cmd_stateaims(out: Path, g, tag: str):
    wc_p3.third_check(out, g)
    wc_p3.set_drawn(out, g, True)
    wc_p3.cmd_sneak(out, g, False)
    wait(2.0)
    cmd_still(out, g, f"{tag}_drawn_aim", True, 1.5)
    wait(2.0)
    wc_p3.cmd_sneak(out, g, True)
    wait(2.0)
    cmd_still(out, g, f"{tag}_sneak_aim", True, 1.5)
    wait(1.0)
    wc_p3.cmd_sneak(out, g, False)
    wc_p3.set_drawn(out, g, False)


def cmd_motion(out: Path, g, name: str, legs: str, rec: bool):
    wc_p3.third_check(out, g)
    length = {"fwd": 16.0, "side": 15.0, "view": 11.0, "wall": 8.0}[legs]
    r = Rec(out, name, length) if rec else None
    s = Script(out, name)
    wait(1.0)
    if legs == "fwd":
        s.tap(g, "CAPS", "Caps Lock (walk)", 0.3, pause=0.15)
        s.leg("walk", ["W"], [], 3.0, g)
        s.tap(g, "CAPS", "Caps Lock (run)", pause=0.15)
        s.leg("run", [], [], 3.0, g)
        s.leg("sprint", ["LSHIFT"], [], 3.0, g)
        s.leg("stop", [], ["W", "LSHIFT"], 2.0, g)
    elif legs == "side":
        s.leg("A", ["A"], [], 2.0, g)
        s.leg("stop A", [], ["A"], 1.5, g)
        s.leg("D", ["D"], [], 2.0, g)
        s.leg("stop D", [], ["D"], 1.5, g)
        s.leg("S", ["S"], [], 2.0, g)
        s.leg("stop S", [], ["S"], 1.5, g)
    elif legs == "view":
        s.leg("run", ["W"], [], 2.0, g)
        s.tap(g, "F", "F (first person)", press=0.15)
        s.leg("run first", [], [], 1.5, g)
        s.tap(g, "F", "F (third person)", press=0.15)
        s.leg("run third", [], [], 2.0, g)
        s.leg("stop", [], ["W"], 1.5, g)
    else:
        s.leg("sprint", ["LSHIFT", "W"], [], 2.0, g)
        s.leg("stop", [], ["W", "LSHIFT"], 1.5, g)
    s.done({"legs_kind": legs})
    if r:
        r.finish()


def cmd_path(out: Path, g, mo2: Path, name: str, strength: float):
    ini_set(mo2, [f"Dynamic.fStrength={strength:g}"])
    wc_p3.third_check(out, g)
    wc_p3.set_drawn(out, g, False)
    wc_p3.cmd_sneak(out, g, False)
    wait(1.5)
    r = Rec(out, name, 30.0)
    s = Script(out, name)
    wait(1.0)
    s.tap(g, "CAPS", "Caps Lock (walk)", 0.3, pause=0.15)
    s.leg("walk", ["W"], [], 2.0, g)
    s.tap(g, "CAPS", "Caps Lock (run)", pause=0.15)
    s.leg("run", [], [], 2.0, g)
    s.leg("sprint", ["LSHIFT"], [], 2.0, g)
    s.leg("stop", [], ["W", "LSHIFT"], 1.5, g)
    s.leg("A", ["A"], [], 1.5, g)
    s.leg("stop A", [], ["A"], 1.0, g)
    s.leg("D", ["D"], [], 1.5, g)
    s.leg("stop D", [], ["D"], 1.0, g)
    s.tap(g, "LCTRL", "sneak", 1.5)
    s.tap(g, "R", "draw", 2.0)
    g.aim(True)
    s.note("aim down", "aim")
    wait(1.5)
    g.c("mdown 800 450 left")
    wait(0.06)
    g.c("mup left")
    s.note("shot", "shot")
    wait(1.0)
    g.aim(False)
    s.note("aim up", "aim_up")
    wait(1.0)
    g.c(f"hold {VK['R']} 1200")
    s.note("holster (R held 1.2 s)", "holster")
    wait(2.5)
    s.tap(g, "LCTRL", "stand", 1.5)
    s.done({"strength": strength})
    r.finish()


def cmd_spot(g, x: float, y: float, z: float, view: float):
    ns = argparse.Namespace(x=x, y=y, z=z, view=view)
    wc_p2_talk.place(g, ns)
    wc_s3.console_lines(["player.setangle x 0"], g, wait_s=0.8)
    wait(1.0)
    print(wc_p2_talk.state(), flush=True)


def cmd_knock(out: Path, g, a):
    out.mkdir(parents=True, exist_ok=True)
    ns = argparse.Namespace(x=STREET[0], y=STREET[1], z=STREET[2], view=90.0, keys=a.keys, hold=a.hold)
    wc_p2_talk.place(g, ns)
    if a.keys:
        wc_p2_talk.turn(g, ns)
    if a.first:
        g.key(VK["F"], pause=2.0)
        print(f"first person: third {last_row().get('third')}", flush=True)
    if a.aim_first:
        g.aim(True)
        wait(1.0)
        g.aim(False)
        wait(1.0)
    g.d.focus()
    fd.shot(str(out / f"{a.name}_before.png"), exe="FalloutNV.exe", scale=0.5)
    m = {"frame": frame_now(), "log": fd.PLUGIN_LOG.stat().st_size, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / f"{a.name}.mark").write_text(json.dumps(m) + "\n", encoding="utf-8")
    print(f"mark {m}; {wc_p2_talk.state()}", flush=True)
    rec = Rec(out, a.name, a.rec) if a.rec else None
    if rec:
        wait(1.0)
    t0 = time.time()
    lines = wc_s3.console_lines(["prid EasyPeteRef", "pushactoraway player 5"], g, wait_s=0.3)
    print("console:", " | ".join(lines), flush=True)
    stop = threading.Event()

    def mouse():
        while not stop.is_set():
            g.c(f"rel {max(1, round(a.mouse / 20))} 0")
            time.sleep(0.05)

    th = None
    if a.mouse:
        th = threading.Thread(target=mouse, daemon=True)
        th.start()
    wait(1.0)
    fd.shot(str(out / f"{a.name}_down.png"), exe="FalloutNV.exe", scale=0.5)
    for _ in range(50):
        if last_row().get("knocked") == "0":
            break
        wait(0.3)
    if th:
        stop.set()
        th.join()
    print(f"knocked {last_row().get('knocked')} at {time.time() - t0:.1f} s; {wc_p2_talk.state()}", flush=True)
    wait(3.0)
    fd.shot(str(out / f"{a.name}_up.png"), exe="FalloutNV.exe", scale=0.5)
    print(f"up: {wc_p2_talk.state()}", flush=True)
    g.d.focus()
    g.change_keys([], [VK["D"]])
    wait(1.0)
    g.change_keys([VK["D"]], [])
    wait(2.0)
    if rec:
        rec.finish()
    fd.shot(str(out / f"{a.name}_after.png"), exe="FalloutNV.exe", scale=0.5)
    if a.first:
        g.key(VK["F"], pause=2.0)
        print(f"back: third {last_row().get('third')}", flush=True)
    f1 = frame_now()
    n = slice_log(m["frame"] - 60, f1, out / f"{a.name}-frames.csv")
    with open(fd.PLUGIN_LOG, "rb") as fh:
        fh.seek(m["log"])
        new = fh.read().decode("utf-8", "replace")
    (out / f"{a.name}-NVCombat.log").write_text(new, encoding="utf-8")
    print(f"{a.name}: frames {m['frame']}..{f1}, {n} rows", flush=True)
    for ln in new.splitlines():
        if "turn:" in ln or "FAULT" in ln or "knock" in ln or "handed" in ln:
            print("log:", ln, flush=True)
    print(f"after: {wc_p2_talk.state()}", flush=True)
    cmd_getup_an([out / f"{a.name}-frames.csv"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("still")
    s.add_argument("out", type=Path)
    s.add_argument("name")
    s.add_argument("--aim", action="store_true")
    s.add_argument("--hold", type=float, default=1.2)
    po = sub.add_parser("poses")
    po.add_argument("out", type=Path)
    po.add_argument("tag")
    po.add_argument("--aim", action="store_true")
    po.add_argument("--rest", action="store_true")
    po.add_argument("--poses", nargs="+", default=list(POSES), choices=list(POSES))
    st = sub.add_parser("states")
    st.add_argument("out", type=Path)
    st.add_argument("name")
    st.add_argument("--rec", action="store_true")
    sa = sub.add_parser("stateaims")
    sa.add_argument("out", type=Path)
    sa.add_argument("tag")
    mo = sub.add_parser("motion")
    mo.add_argument("out", type=Path)
    mo.add_argument("name")
    mo.add_argument("--legs", choices=["fwd", "side", "view", "wall"], required=True)
    mo.add_argument("--rec", action="store_true")
    pa = sub.add_parser("path")
    pa.add_argument("out", type=Path)
    pa.add_argument("name")
    pa.add_argument("--strength", type=float, default=1.0)
    kn = sub.add_parser("knock")
    kn.add_argument("out", type=Path)
    kn.add_argument("name")
    kn.add_argument("--keys", default="")
    kn.add_argument("--hold", type=float, default=0.5)
    kn.add_argument("--mouse", type=float, default=0.0, help="mouse counts a second while down")
    kn.add_argument("--rec", type=float)
    kn.add_argument("--aim-first", action="store_true")
    kn.add_argument("--first", action="store_true", help="first person for the knockdown, third again after")
    sp = sub.add_parser("spot")
    sp.add_argument("x", type=float)
    sp.add_argument("y", type=float)
    sp.add_argument("z", type=float)
    sp.add_argument("view", type=float)
    pr = sub.add_parser("project")
    pr.add_argument("paths", type=Path, nargs="+")
    sn = sub.add_parser("states-an")
    sn.add_argument("out", type=Path)
    sn.add_argument("name")
    mn = sub.add_parser("motion-an")
    mn.add_argument("out", type=Path)
    mn.add_argument("name")
    gu = sub.add_parser("getup-an")
    gu.add_argument("paths", type=Path, nargs="+")
    a = p.parse_args()
    if a.cmd == "project":
        cmd_project(a.paths)
        return 0
    if a.cmd == "states-an":
        cmd_states_an(a.out, a.name)
        return 0
    if a.cmd == "motion-an":
        cmd_motion_an(a.out, a.name)
        return 0
    if a.cmd == "getup-an":
        cmd_getup_an(a.paths)
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    game_imports()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    if hasattr(a, "out"):
        a.out.mkdir(parents=True, exist_ok=True)
    g = Game()
    try:
        if a.cmd == "still":
            cmd_still(a.out, g, a.name, a.aim, a.hold)
        elif a.cmd == "poses":
            cmd_poses(a.out, g, a.mo2, a.tag, a.poses, a.rest, a.aim)
        elif a.cmd == "states":
            cmd_states(a.out, g, a.name, a.rec)
        elif a.cmd == "stateaims":
            cmd_stateaims(a.out, g, a.tag)
        elif a.cmd == "motion":
            cmd_motion(a.out, g, a.name, a.legs, a.rec)
        elif a.cmd == "path":
            cmd_path(a.out, g, a.mo2, a.name, a.strength)
        elif a.cmd == "knock":
            cmd_knock(a.out, g, a)
        elif a.cmd == "spot":
            cmd_spot(g, a.x, a.y, a.z, a.view)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
