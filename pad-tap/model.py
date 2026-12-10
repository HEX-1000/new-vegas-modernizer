"""MU Pad Tap: the tap and hold rule of Dynamic Controller Mod and the bridge's edge rule, outside the game.

    python pad-tap/model.py [reference/wildcard/f6/r1/rb_pad.csv]

Part 1 repeats what Dynamic Controller Mod does with RB (script text of `Dynamic Controller.esp`, DCMxRB,
DCMxRBxButtonHold, DCMxRBxButtonRelease): a counter goes up by one in every frame the button is down; once
it is above Button_Timer the hold's key is tapped in every frame; at the release the tap's key is tapped
only if the counter is not above Button_Timer. Two things are not known and both are tried: whether the
first count comes in the frame of the press or the frame after, and where in a frame the press falls.
The pad log's times are steps of about 10.5 ms, so each measured press is taken that much shorter and longer.

Part 2 repeats frame.txt: the first frame that sees the key down calls JAM's function once; the key must
be seen up before the next call.
"""
import csv
import math
import sys
from pathlib import Path

FRAME = 1 / 60          # the game ran at 60 frames a second in every take (median 16.67 ms)
LOG_STEP = 0.0105       # the pad log's step
RB = 0x200


def presses(path):
    rows = list(csv.DictReader(open(path, newline="")))
    out, down, prev = [], None, 0
    for r in rows:
        t, b = float(r["t"]), int(r["buttons"]) & RB
        if b and not prev:
            down = t
        if prev and not b and down is not None:
            out.append(t - down)
            down = None
        prev = b
    return out


def frames_down(duration, phase):
    """Frames whose pad reading sees the button down: readings at k * FRAME, the press starts at phase * FRAME."""
    start = phase * FRAME
    return math.ceil((start + duration) / FRAME - 1e-9) - math.ceil(start / FRAME - 1e-9)


def dcm(frames, timer, count_in_press_frame):
    """What Dynamic Controller Mod does with a press seen down in `frames` frames: ("tap" or "hold", hold taps)."""
    count = frames if count_in_press_frame else max(frames - 1, 0)
    hold_taps = max(count - timer, 0)       # the hold's key is tapped in every frame with the counter above
    return ("hold" if count > timer else "tap"), hold_taps


def bridge(key_down_by_frame):
    """frame.txt: calls of JAM's function for a row of frames with the key down (1) or up (0)."""
    calls, last = 0, 0
    for down in key_down_by_frame:
        if not down:
            last = 0
        elif not last:
            last = 1
            calls += 1
    return calls


def main():
    checks = 0

    def check(cond, text):
        nonlocal checks
        checks += 1
        if not cond:
            sys.exit("FAILED: " + text)

    # ---- part 1: the rule itself
    for timer in range(8, 17):
        for first in (True, False):
            for n in range(0, 40):
                kind, taps = dcm(n, timer, first)
                count = n if first else max(n - 1, 0)
                check((kind == "tap") == (count <= timer), "tap iff the counter is not above the timer")
                check((taps > 0) == (kind == "hold"), "the hold's key only in a hold, the tap's key only in a tap")
    # a press seen down in one frame is always a tap; a press of a second is always a hold
    check(dcm(1, 13, True)[0] == "tap" and dcm(1, 13, False)[0] == "tap", "one frame is a tap")
    check(dcm(60, 13, True)[0] == "hold" and dcm(60, 13, False)[0] == "hold", "a second is a hold")
    # frames seen down for a duration: between floor and floor + 1
    for ms in range(10, 400, 7):
        d = ms / 1000
        seen = {frames_down(d, p / 20) for p in range(20)}
        check(min(seen) >= math.floor(d / FRAME + 1e-9) and max(seen) <= math.floor(d / FRAME + 1e-9) + 1,
              "frames seen down")

    # ---- the user's measured taps against each Button_Timer
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "reference/wildcard/f6/r1/rb_pad.csv"
    if not path.exists():
        # The measured file was deleted on 2026-12-10 (reference/DELETED.md); the model checks still run.
        print(f"{path} is gone: the measured taps are not checked")
    else:
        taps = presses(path)
        print(f"{len(taps)} presses of RB in {path.name}, all meant as taps: "
              f"{min(taps):.3f} to {max(taps):.3f} s ({min(taps) / FRAME:.1f} to {max(taps) / FRAME:.1f} frames)")
        print("Button_Timer   hold begins after     cases read as a hold   presses that can be read as a hold")
        table = {}
        for timer in range(10, 16):
            cases = wrong = 0
            at_risk = set()
            for i, d in enumerate(taps):
                for dd in (d - LOG_STEP, d, d + LOG_STEP):
                    for p in range(20):
                        for first in (True, False):
                            cases += 1
                            if dcm(frames_down(dd, p / 20), timer, first)[0] == "hold":
                                wrong += 1
                                at_risk.add(i)
            table[timer] = (wrong, len(at_risk))
            lo, hi = timer * FRAME, (timer + 2) * FRAME
            print(f"{timer:12d}   {lo:.3f} to {hi:.3f} s   {wrong:5d} of {cases:5d}         {len(at_risk)} of {len(taps)}")
        check(table[10][1] > 0, "with the scheme's 10 some measured taps can be read as holds")
        check(table[13] == (0, 0), "with 13 no measured tap is read as a hold")
        check(table[12] == (0, 0), "with 12 no measured tap is read as a hold")
        longest = max(taps) + LOG_STEP
        margin = 13 * FRAME - longest   # the earliest a hold can begin with 13, less the longest tap
        print(f"with 13: the longest measured tap ({longest:.3f} s with the log's step) ends {margin * 1000:.0f} ms "
              f"({margin / FRAME:.1f} frames) before a hold can begin")
        check(margin / FRAME >= 2, "two frames of room above the longest tap")

    # ---- part 2: the bridge
    check(bridge([0, 0, 1, 0, 0]) == 1, "a tap of one frame: one call")
    check(bridge([0, 1, 1, 0]) == 1, "a key seen down in two frames in a row: one call")
    check(bridge([0, 1, 0, 1, 0]) == 2, "two taps with one frame between: two calls")
    check(bridge([0] * 50) == 0, "no key: no call")
    check(bridge([1, 1, 1]) == 1, "down at the first frame: one call")
    # a whole press through both parts: the tap's key for one frame after a tap, never after a hold
    for timer in (10, 13, 15):
        for first in (True, False):
            for n in range(1, 40):
                kind, _ = dcm(n, timer, first)
                key = [0] * n + ([1] if kind == "tap" else [0]) + [0, 0]
                check(bridge(key) == (1 if kind == "tap" else 0), "one call for a tap, none for a hold")
    # ten taps in a row, eight frames down and twenty up: ten calls (on, off, on, ...)
    row = []
    for _ in range(10):
        row += [0] * 8 + [1] + [0] * 19
    check(bridge(row) == 10, "ten taps: ten calls")

    print(f"{checks} checks pass")


if __name__ == "__main__":
    main()
