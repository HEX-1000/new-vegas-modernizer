r"""P4, the shake's try (docs/feature-plan.md, P4, "The shake's try", items 3 to 6).

    python tools/wc_p4_shake.py --mo2 <instance dir> clip <out dir> <name> [--seconds 5] [--view third|first]
                                [--aim] [--keys W]
    python tools/wc_p4_shake.py --mo2 <instance dir> hit <out dir> <name> [--seconds 12] [--dist 600]
    python tools/wc_p4_shake.py shift <out dir> <name> [<name> ...] [--x0 1000 --y0 150 --w 900 --h 700]

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1` (the view and the weapon are read from the frame log), a weapon drawn when --aim or hit is
used, `tgm` on; the player is put on the spot before (tools/wc_p3.py place). Every recording command writes
<name>.mp4 (60 fps), <name>-frames.csv (the frame log's rows) and <name>-actions.txt, as tools/wc_p4_v19.py does.

clip:  sets the view (F until the frame log's `third` matches), then with --aim holds the right mouse button and
       waits 1.2 s for the aim-in; records --seconds; with --keys holds the keys from 0.3 s after the recording's
       start to its end. The aim is let go after the recording.
hit:   third person. Puts a Powder Ganger with a gun (PowderGangerGunHM2, 0016BA6B) --dist units in front of the
       player by console, then records --seconds without input: the ganger's shots hit and miss the player.
shift: the picture's shift in every frame of <name>.mp4 against the clip's first frame and against the frame
       before, by phase correlation (numpy) on the grey crop x --x0..+w, y --y0..+h (no HUD; the character is
       left of it in third person). Writes <name>-shift.csv (frame, dx0, dy0, dx1, dy1, peak) and prints the root
       mean square and the largest of the frame-to-frame shift and of the shift from the clip's mean position,
       in px.
"""
import argparse
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VK_W = "0x57"
VK_F = "0x46"
GANGER = "0016BA6B"


def game_imports():
    global fd, wait, frame_now, slice_log, last_row, wc_p3, Rec
    import fnv_drive as fd  # noqa: F401
    from fnv_drive import wait, frame_now, slice_log, last_row  # noqa: F401
    import wc_p3  # noqa: F401
    from wc_p3_v16 import Rec  # noqa: F401


def set_view(out: Path, g, view: str):
    want = "1" if view == "third" else "0"
    for _ in range(3):
        if last_row().get("third") == want:
            wc_p3.log(out, f"view {view}")
            return
        g.key(VK_F, pause=2.0)
        wait(1.0)
    sys.exit(f"the frame log does not say {view} person")


def cmd_clip(out: Path, g, name: str, seconds: float, view: str, aim: bool, keys: list[str]):
    set_view(out, g, view)
    wait(0.8)
    if aim:
        g.aim(True)
        wait(1.2)
    f0 = frame_now()
    rec = Rec(out, name, seconds + 0.5)
    if aim:
        rec.note("aim held since 1.2 s before the recording", "aim")
    vks = {"W": VK_W}
    if keys:
        wait(0.3)
        for k in keys:
            g.c(f"key {vks[k]} down")
        rec.note(f"keys down {'+'.join(keys)}", "keys")
        wait(seconds - 0.3)
        for k in keys:
            g.c(f"key {vks[k]} up")
        rec.note("keys up", "keys_up")
    else:
        wait(seconds)
    rec.note("end of the clip's input", "end")
    wait(0.5)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    rec.note(f"script done; frames {f0} to {f1}, {n} rows")
    rec.finish({"cmd": "clip", "view": view, "aim": aim, "keys": keys, "seconds": seconds, "f0": f0, "f1": f1})
    if aim:
        g.aim(False)


def cmd_hit(out: Path, g, name: str, seconds: float, dist: float):
    set_view(out, g, "third")
    wc_p3.con(out, g, [f"player.placeatme {GANGER} 1 {dist:.0f} 0"])
    wait(0.5)
    f0 = frame_now()
    rec = Rec(out, name, seconds + 0.5)
    rec.note("ganger placed before the recording", "placed")
    wait(seconds)
    rec.note("end", "end")
    wait(0.5)
    f1 = frame_now()
    n = slice_log(f0, f1, out / f"{name}-frames.csv")
    rec.note(f"script done; frames {f0} to {f1}, {n} rows")
    rec.finish({"cmd": "hit", "seconds": seconds, "dist": dist, "f0": f0, "f1": f1})


# ---------------------------------------------------------------- analysis (no game needed)

def frames_of(clip: Path, x0: int, y0: int, w: int, h: int):
    import numpy as np
    sys.path.insert(0, str(HERE))
    import fnv_drive as fdm
    p = subprocess.Popen([fdm.ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-i", str(clip), "-vf",
                          f"crop={w}:{h}:{x0}:{y0},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    assert p.stdout is not None
    size = w * h
    while True:
        b = p.stdout.read(size)
        if len(b) < size:
            break
        yield np.frombuffer(b, dtype=np.uint8).reshape(h, w).astype(np.float32)
    p.wait()


def phase_shift(fa, fb, win):
    """The shift of fb against fa in px (x right, y down) with a parabolic sub-pixel peak, and the peak's height."""
    import numpy as np
    a = np.fft.rfft2((fa - fa.mean()) * win)
    b = np.fft.rfft2((fb - fb.mean()) * win)
    r = np.conj(a) * b
    r /= np.abs(r) + 1e-9
    c = np.fft.irfft2(r, s=fa.shape)
    iy, ix = np.unravel_index(int(np.argmax(c)), c.shape)
    h, w = c.shape

    def sub(m1, m0, p1):
        d = m1 - 2 * m0 + p1
        return 0.0 if d == 0 else 0.5 * (m1 - p1) / d

    dy = iy + sub(c[(iy - 1) % h, ix], c[iy, ix], c[(iy + 1) % h, ix])
    dx = ix + sub(c[iy, (ix - 1) % w], c[iy, ix], c[iy, (ix + 1) % w])
    if dy > h / 2:
        dy -= h
    if dx > w / 2:
        dx -= w
    return dx, dy, float(c[iy, ix])


def cmd_shift(out: Path, name: str, x0: int, y0: int, w: int, h: int):
    import numpy as np
    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    rows = []
    first = prev = None
    for i, f in enumerate(frames_of(out / f"{name}.mp4", x0, y0, w, h)):
        if first is None:
            first = prev = f
            rows.append((i, 0.0, 0.0, 0.0, 0.0, 1.0))
            continue
        dx0, dy0, _ = phase_shift(first, f, win)
        dx1, dy1, pk = phase_shift(prev, f, win)
        rows.append((i, dx0, dy0, dx1, dy1, pk))
        prev = f
    with open(out / f"{name}-shift.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["frame", "dx0", "dy0", "dx1", "dy1", "peak"])
        for r in rows:
            wr.writerow([r[0]] + [f"{v:.4f}" for v in r[1:]])
    a = np.array(rows[1:])
    step = np.hypot(a[:, 3], a[:, 4])
    pos = a[:, 1:3] - a[:, 1:3].mean(axis=0)
    dev = np.hypot(pos[:, 0], pos[:, 1])
    still = int((step < 0.05).sum())
    print(f"{name}: {len(rows)} frames; step rms {math.sqrt((step ** 2).mean()):.3f} px, largest {step.max():.3f} px, "
          f"frames with a step under 0.05 px {still}; from the mean position rms {math.sqrt((dev ** 2).mean()):.3f} "
          f"px (x {pos[:, 0].std():.3f}, y {pos[:, 1].std():.3f}), largest {dev.max():.3f} px; peak median "
          f"{float(np.median(a[:, 5])):.3f}", flush=True)
    return {"name": name, "frames": len(rows), "step_rms": float(math.sqrt((step ** 2).mean())),
            "step_max": float(step.max()), "still_frames": still, "dev_rms": float(math.sqrt((dev ** 2).mean())),
            "dev_x": float(pos[:, 0].std()), "dev_y": float(pos[:, 1].std()), "dev_max": float(dev.max())}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path)
    p.add_argument("--console-vk", default="0xA3")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clip")
    c.add_argument("out", type=Path)
    c.add_argument("name")
    c.add_argument("--seconds", type=float, default=5.0)
    c.add_argument("--view", choices=["third", "first"], default="third")
    c.add_argument("--aim", action="store_true")
    c.add_argument("--keys", nargs="*", default=[])
    ht = sub.add_parser("hit")
    ht.add_argument("out", type=Path)
    ht.add_argument("name")
    ht.add_argument("--seconds", type=float, default=12.0)
    ht.add_argument("--dist", type=float, default=600.0)
    s = sub.add_parser("shift")
    s.add_argument("out", type=Path)
    s.add_argument("names", nargs="+")
    s.add_argument("--x0", type=int, default=1000)
    s.add_argument("--y0", type=int, default=150)
    s.add_argument("--w", type=int, default=900)
    s.add_argument("--h", type=int, default=700)
    a = p.parse_args()
    if a.cmd == "shift":
        res = [cmd_shift(a.out, n, a.x0, a.y0, a.w, a.h) for n in a.names]
        with open(a.out / "shift-summary.jsonl", "a", encoding="utf-8") as fh:
            for r in res:
                fh.write(json.dumps(r) + "\n")
        return 0
    if not a.mo2:
        sys.exit("--mo2 <instance dir> is needed")
    game_imports()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    a.out.mkdir(parents=True, exist_ok=True)
    g = fd.Game()
    try:
        if a.cmd == "clip":
            cmd_clip(a.out, g, a.name, a.seconds, a.view, a.aim, a.keys)
        else:
            cmd_hit(a.out, g, a.name, a.seconds, a.dist)
    finally:
        g.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
