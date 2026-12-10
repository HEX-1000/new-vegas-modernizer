"""Drive Mafia: Definitive Edition for the reference clips (MODLOG "Reference capture list").

The user starts the game (Free Ride, 1600x900 window) and puts the character at the spot; the session sends the
keys and mouse of each take, so the input is the same every time and the same as in the FNV takes. Input goes
through universal-modder's WinDrive (SendInput, scan codes), only while the game window is in front.

Usage (PYTHONPATH must contain D:\\Projects\\universal-modder):
    python tools/mafia_drive.py shot <out.png>          one frame of the game window (and <out>_small.png)
    python tools/mafia_drive.py raw "<WinDrive command>" ...
        WinDrive commands as they are ("hold 0x57 2000", "rel 100 0", "key 0x10 down", "sleep 500", ...).
"""
import sys
import time

from um.win import Drive, shot

PROC = "mafiadefinitiveedition"
EXE = PROC + ".exe"


class Game:
    def __init__(self):
        self.d = Drive(PROC)
        if not self.d.ready.endswith("window"):
            sys.exit(f"no {PROC} window ({self.d.ready})")
        self.d.cmd("scanmode on")
        if not self.d.focus():
            sys.exit(f"could not bring {PROC} to the front")
        time.sleep(0.4)

    def c(self, line: str) -> str:
        return self.d.cmd(line)

    def turn(self, dx_total: int, dy_total: int, seconds: float, hz: float = 125.0):
        """Relative mouse motion spread evenly over `seconds`. Large single events lose counts in Mafia
        (200 and 600 counts sent in two events turned the camera about the same, 2026-11-24)."""
        t0 = time.perf_counter()
        sx = sy = 0
        while True:
            t = time.perf_counter() - t0
            f = min(1.0, t / seconds) if seconds > 0 else 1.0
            wx, wy = round(dx_total * f), round(dy_total * f)
            if wx != sx or wy != sy:
                self.c(f"rel {wx - sx} {wy - sy}")
                sx, sy = wx, wy
            if f >= 1.0:
                break
            time.sleep(1.0 / hz)

    def close(self):
        self.d.close()


# Keyboard bindings read from the game's profile (gameinputmodule.pf, keyboard section, 2026-11-24): UP W, DOWN S,
# LEFT A, RIGHT D, SPRINT left Shift (held), WALK_SWITCH Caps Lock (toggle), STALK left Ctrl, WEAPON_SELECT_LEFT 1
# (drew the revolver in the test), WEAPON_SELECT_RIGHT 2, HOLSTER H, FIRE left mouse, ZOOM (aim) right mouse.
# No control named CROUCH is bound.
W, S, A, D = "0x57", "0x53", "0x41", "0x44"
SHIFT, CAPS, CTRL, HOLSTER = "0xA0", "0x14", "0xA2", "0x48"
SLOT1, SLOT2 = "0x31", "0x32"


def down(g, *keys):
    for k in keys:
        g.c(f"key {k} down")


def up(g, *keys):
    for k in keys:
        g.c(f"key {k} up")


def tap(g, k, wait=0.0):
    g.c(f"key {k} tap")
    time.sleep(wait)


def move(g, keys, seconds, stand=2.0):
    down(g, *keys)
    time.sleep(seconds)
    up(g, *reversed(keys))
    time.sleep(stand)


def m03(g):
    """Straight line: walk, jog, sprint, jog into sprint, sprint into jog; then walk, jog, sprint with the pistol.
    Needs about 180 m of free road; the first try (2026-11-24) ran into traffic and a corner."""
    m03_1(g)
    m03_2(g)
    m03_3(g)


def m03_1(g):
    """M03 in three parts of about 55 m each (turn around between them): unarmed walk, jog, sprint."""
    time.sleep(1.0)
    tap(g, CAPS, 0.2)
    move(g, [W], 5.0)                      # walk
    tap(g, CAPS, 0.2)
    move(g, [W], 5.0)                      # jog
    move(g, [SHIFT, W], 5.0)               # sprint


def m03_2(g):
    """Unarmed: jog 2 s into sprint 3 s; sprint 3 s into jog 2 s."""
    time.sleep(1.0)
    down(g, W)                             # jog 2 s, then sprint 3 s
    time.sleep(2.0)
    down(g, SHIFT)
    time.sleep(3.0)
    up(g, SHIFT, W)
    time.sleep(2.0)
    down(g, SHIFT, W)                      # sprint 3 s, then jog 2 s
    time.sleep(3.0)
    up(g, SHIFT)
    time.sleep(2.0)
    up(g, W)
    time.sleep(2.0)


def m03_3(g):
    """Pistol drawn: walk, jog, sprint."""
    time.sleep(1.0)
    tap(g, SLOT1, 2.0)                     # pistol
    tap(g, CAPS, 0.2)
    move(g, [W], 5.0)                      # walk, pistol
    tap(g, CAPS, 0.2)
    move(g, [W], 5.0)                      # jog, pistol
    move(g, [SHIFT, W], 5.0)               # sprint, pistol
    tap(g, HOLSTER, 1.0)


def m05_pistol(g):
    """M05 with the pistol, in place: crouch (STALK, a tap toggles) and stand twice, then crouched 3 s forward."""
    time.sleep(1.0)
    tap(g, SLOT1, 2.0)
    for _ in range(2):
        tap(g, CTRL, 1.5)
        tap(g, CTRL, 1.5)
    tap(g, CTRL, 1.0)
    move(g, [W], 3.0, stand=1.0)
    tap(g, CTRL, 2.0)
    tap(g, HOLSTER, 1.0)


def aim(g, on: bool):
    g.c("mdown 800 450 right" if on else "mup right")   # tested 2026-11-24: no camera jolt


def m15_weapon(g, slot, draw_wait):
    tap(g, slot, draw_wait)
    aim(g, True)
    time.sleep(1.0)
    for k in (A, D, W, S):                 # left, right, forward, back, 2 s each, no pause
        down(g, k)
        time.sleep(2.0)
        up(g, k)
    aim(g, False)
    time.sleep(2.0)
    down(g, W)                             # jog 2 s, aim 2 s while moving, release, jog 1 s
    time.sleep(2.0)
    aim(g, True)
    time.sleep(2.0)
    aim(g, False)
    time.sleep(1.0)
    up(g, W)
    time.sleep(2.0)


def m15(g):
    """Moving while aiming: pistol, then the long gun."""
    time.sleep(1.0)
    m15_weapon(g, SLOT1, 2.0)
    m15_weapon(g, SLOT2, 2.5)
    tap(g, HOLSTER, 1.0)


COUNTS_PER_DEG = 600 / 180   # slow turns (2 s for 600 counts): 600 = 180 degrees, 1200 = a full turn (2026-11-24)


def m12(g):
    """Starts and stops from the side: view turned 90 degrees left, so the camera sits at the character's right
    and his forward is the camera's right (D). Jog 3 s, stand 2, sprint 3 s, stand 2, walk 3 s."""
    time.sleep(1.0)
    g.turn(-round(90 * COUNTS_PER_DEG), 0, 1.5)
    time.sleep(1.5)
    move(g, [D], 3.0)                      # jog
    move(g, [SHIFT, D], 3.0)               # sprint
    tap(g, CAPS, 0.2)
    move(g, [D], 3.0)                      # walk
    tap(g, CAPS, 0.2)


def m13_set(g, keys_fwd, fwd_diag_s):
    """W then S, W then D, W then A, 3 s each without a pause. The W/S pair runs along the road. For the side
    changes the view is turned 45 degrees off the road first (left before D, right before A), so the second leg
    crosses back and the character stays on the road (a road about 20 m wide, 2026-11-24)."""
    t = lambda deg: g.turn(round(deg * COUNTS_PER_DEG), 0, 1.0)  # noqa: E731
    time.sleep(1.0)
    down(g, *keys_fwd, W)
    time.sleep(3.0)
    up(g, W)
    down(g, S)
    time.sleep(3.0)
    up(g, S, *keys_fwd)
    time.sleep(2.0)
    t(-45)
    time.sleep(1.0)
    down(g, *keys_fwd, W)
    time.sleep(fwd_diag_s)
    up(g, W)
    down(g, D)
    time.sleep(3.0)
    up(g, D, *keys_fwd)
    time.sleep(2.0)
    t(90)
    time.sleep(1.0)
    down(g, *keys_fwd, W)
    time.sleep(fwd_diag_s)
    up(g, W)
    down(g, A)
    time.sleep(3.0)
    up(g, A, *keys_fwd)
    time.sleep(2.0)
    t(-45)                                 # view back along the road


def m13_jog(g):
    m13_set(g, [], 3.0)


def m13_sprint(g):
    """Sprint: the diagonal first legs are 2 s (20 m of sprint does not fit across the road)."""
    m13_set(g, [SHIFT], 2.0)


def m13_sprint_a(g):
    """Retake of the sprint set's third pair (forward, then left) alone: the first take ran into people on the
    pavement because the pair started right of the road's centre."""
    time.sleep(1.0)
    g.turn(round(45 * COUNTS_PER_DEG), 0, 1.0)
    time.sleep(1.0)
    down(g, SHIFT, W)
    time.sleep(1.5)
    up(g, W)
    down(g, A)
    time.sleep(3.0)
    up(g, A, SHIFT)
    time.sleep(2.0)
    g.turn(-round(45 * COUNTS_PER_DEG), 0, 1.0)


def m14_round(g):
    """Camera to the front, W 3 s; then the camera to the side, W 3 s. Both runs go along the road: before the side
    run the character is turned a quarter by a short step, so the camera looks along the road at his flank."""
    t = lambda deg, s=1.5: g.turn(round(deg * COUNTS_PER_DEG), 0, s)  # noqa: E731
    t(180)                                 # camera at his front
    time.sleep(1.0)
    move(g, [W], 3.0)
    t(90, 1.0)                             # a quarter step so he faces across the road
    tap_hold(g, W, 0.4)
    time.sleep(1.5)
    t(-90, 1.0)                            # camera back along the road: now at his side
    time.sleep(1.0)
    move(g, [W], 3.0)


def tap_hold(g, k, seconds):
    down(g, k)
    time.sleep(seconds)
    up(g, k)


def m14(g):
    """Body and camera: unarmed, then the pistol drawn; then aim from the front and from the side."""
    time.sleep(1.0)
    m14_round(g)
    tap(g, SLOT1, 2.0)
    m14_round(g)
    g.turn(round(180 * COUNTS_PER_DEG), 0, 1.5)   # front
    time.sleep(1.0)
    aim(g, True)
    time.sleep(2.0)
    aim(g, False)
    time.sleep(1.5)
    g.turn(round(90 * COUNTS_PER_DEG), 0, 1.0)    # side
    time.sleep(1.0)
    aim(g, True)
    time.sleep(2.0)
    aim(g, False)
    time.sleep(1.5)
    tap(g, HOLSTER, 1.0)


TAKES = {"M14": (56.0, m14), "M13-sprint-A": (13.0, m13_sprint_a),"M13-jog": (35.0, m13_jog),"M13-sprint": (33.0, m13_sprint), "M12": (23.0, m12),"M15": (46.0, m15),"M05-pistol": (20.0, m05_pistol), "M03": (64.0, m03),"M03-1": (24.0, m03_1), "M03-2": (16.0, m03_2), "M03-3": (26.0, m03_3)}


def cmd_take(name, out_base):
    import subprocess
    from pathlib import Path
    seconds, fn = TAKES[name]
    Path(out_base).parent.mkdir(parents=True, exist_ok=True)
    g = Game()
    rec = subprocess.Popen([sys.executable, str(Path(__file__).resolve().parent / "capture_clip.py"), "rec", out_base,
                            str(seconds), "--exe", EXE, "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    t0 = time.perf_counter()
    try:
        fn(g)
    finally:
        up(g, W, S, A, D, SHIFT, CTRL)
        g.c("mup right")
    print(f"script done after {time.perf_counter() - t0:.2f} s of {seconds} s", flush=True)
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    g.close()


def main():
    c = sys.argv[1]
    if c == "shot":
        out = sys.argv[2]
        shot(out, exe=EXE)
        small = out[:-4] + "_small.png"
        shot(small, exe=EXE, scale=0.5)
        print(out, small)
    elif c == "take":
        cmd_take(sys.argv[2], sys.argv[3])
    elif c == "turn":
        g = Game()
        g.turn(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]))
        time.sleep(1.0)
        g.close()
    elif c == "raw":
        g = Game()
        for line in sys.argv[2:]:
            if line.startswith("sleep "):
                time.sleep(float(line.split()[1]) / 1000)
                print(line, "-> ok", flush=True)
            else:
                print(line, "->", g.c(line), flush=True)
        g.close()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
