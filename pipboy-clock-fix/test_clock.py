"""Run the original and the changed clock script in the model and compare the readings.

    python pipboy-clock-fix/test_clock.py

The first scenario is the take of 2026-11-24 in `lab` (MODLOG.md, Log, "Pip-Boy clock fault", item 2):
the original script has to give the four wrong dates that were read from the pictures, digit by digit.
That ties the model to a measurement. The other scenarios have no measurement behind them.
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
from nvse_sim import Script, World  # noqa: E402

_args = argparse.ArgumentParser(description="Compare the original and the changed clock script in the model.")
build.source_args(_args)
_a = _args.parse_args()
build.configure(_a.mo2, _a.source_mod)

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
# drum -> (degrees per face, what each face shows)
FACES = {
    "PB25K_Day10": (45, "01230123"), "PB25K_Day1": (36, "0123456789"), "PB25K_Month": (30, MONTHS),
    "PB25K_Year1000": (36, "0123456789"), "PB25K_Year100": (36, "0123456789"),
    "PB25K_Year10": (36, "0123456789"), "PB25K_Year1": (36, "0123456789"),
    "PB25K_Hour10": (60, "012012"), "PB25K_Hour1": (36, "0123456789"),
    "PB25K_Minute10": (60, "012345"), "PB25K_Minute1": (36, "0123456789"),
}
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

SRC = build.SOURCE / "NVSE"
ORIGINAL = (SRC / "User_Defined_Functions" / "PB25K_Clock_Update.txt").read_text(encoding="ascii")
CHANGED = (build.DIST / build.REL).read_text(encoding="ascii")
INIT = (SRC / "Plugins" / "Scripts" / "ln_PB25K_Clock.txt").read_text(encoding="ascii")
CONTROL = (SRC / "User_Defined_Functions" / "PB25K_Clock_ControlDown.txt").read_text(encoding="ascii")
REST = build.rest_matrices()


class Rig:
    """One game process: the model, the three scripts, and the things a player does."""

    def __init__(self, update_text, fps=60.0, reset_on_raise=False):
        self.world = World(REST)
        self.world.dt = 1.0 / fps
        self.fps = fps
        self.update = Script(update_text, "PB25K_Clock_Update")
        self.init = Script(INIT, "ln_PB25K_Clock")
        self.control = Script(CONTROL, "PB25K_Clock_ControlDown")
        self.reset_on_raise = reset_on_raise
        self.clock_runs_in_menu = False   # True models an unpaused Pip-Boy

    # time ------------------------------------------------------------
    def set_time(self, year, month, day, hour, minute, second=20):
        g = self.world.globals
        g[0x35], g[0x36], g[0x37] = float(year), float(month), float(day)
        g[0x38] = hour + (minute * 60 + second) / 3600.0

    def advance(self, game_seconds):
        g = self.world.globals
        g[0x38] += game_seconds / 3600.0
        while g[0x38] >= 24.0:
            g[0x38] -= 24.0
            g[0x37] += 1
            if g[0x37] > DAYS_IN_MONTH[int(g[0x36])]:
                g[0x37] = 1.0
                g[0x36] += 1
                if g[0x36] > 11:
                    g[0x36] = 0.0
                    g[0x35] += 1

    # the player --------------------------------------------------------
    def frames(self, seconds):
        for _ in range(max(1, round(seconds * self.fps))):
            if self.world.menu == 0 or self.clock_runs_in_menu:
                self.advance(30.0 * self.world.dt)   # timescale 30
            self.update.run(self.world)

    def load(self, year, month, day, hour, minute):
        self.world.menu = 0
        self.set_time(year, month, day, hour, minute)
        self.init.run(self.world)
        self.frames(0.5)

    def open(self, seconds=3.0):
        self.control.run(self.world, 14)
        if self.reset_on_raise:
            self.world.reset_model()
        self.frames(0.4)                  # the raise, still game mode
        self.world.menu = 1
        self.frames(seconds)

    def close(self):
        self.world.menu = 0
        self.frames(0.5)

    def read(self):
        """The strip as a player reads it. A drum between two faces, or tilted, reads as '?'."""
        shown = {}
        for name, (step, faces) in FACES.items():
            turn, tilt = self.world.turn_from_rest(name)
            face = -turn / step
            if abs(face - round(face)) > 0.02 or abs(tilt) > 1e-6:
                shown[name] = "?"
            else:
                shown[name] = faces[round(face) % len(faces)]
        s = shown
        return "%s%s %s %s%s%s%s %s%s%s%s" % (
            s["PB25K_Day10"], s["PB25K_Day1"], s["PB25K_Month"], s["PB25K_Year1000"], s["PB25K_Year100"],
            s["PB25K_Year10"], s["PB25K_Year1"], s["PB25K_Hour10"], s["PB25K_Hour1"], s["PB25K_Minute10"],
            s["PB25K_Minute1"])

    def now(self):
        g = self.world.globals
        hour = int(g[0x38])
        minute = int((g[0x38] - hour) * 60 + 0.001)
        return "%02d %s %04d %02d%02d" % (g[0x37], MONTHS[int(g[0x36])], g[0x35], hour, minute)


FAILED = []


def check(label, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {label}: {got}" + ("" if ok else f"   (wanted {want})"))
    if not ok:
        FAILED.append(label)


def lab_take(text, **kw):
    """The take of 2026-11-24: load Save 3 (12:08), open at 12:12, 12:19, 12:26, load again, open at 12:25.

    The opening times are the ones the wrong readings imply (each reading minus the one before, digit by
    digit); the pictures do not show them otherwise.
    """
    rig = Rig(text, **kw)
    out = []
    rig.load(2281, 9, 20, 12, 8)
    for minute in (12, 19, 26):
        rig.set_time(2281, 9, 20, 12, minute)
        rig.open()
        out.append(rig.read())
        rig.close()
    rig.load(2281, 9, 20, 12, 8)
    rig.set_time(2281, 9, 20, 12, 25)
    rig.open()
    out.append(rig.read())
    return out


def main():
    print("1. The lab take, original script, drums never reset (the measured readings)")
    measured = ["20 OCT 2281 1212", "00 JUL 4462 2421", "20 APR 6643 0647", "00 JAN 8824 1802"]
    for i, (got, want) in enumerate(zip(lab_take(ORIGINAL), measured), 1):
        check(f"R{i}", got, want)

    print("2. The lab take, changed script, drums never reset")
    right = ["20 OCT 2281 1212", "20 OCT 2281 1219", "20 OCT 2281 1226", "20 OCT 2281 1225"]
    for i, (got, want) in enumerate(zip(lab_take(CHANGED), right), 1):
        check(f"R{i}", got, want)

    print("3. The same take where the model is rebuilt at every raise (what the original assumes)")
    for i, (got, want) in enumerate(zip(lab_take(ORIGINAL, reset_on_raise=True), right), 1):
        check(f"original R{i}", got, want)
    for i, (got, want) in enumerate(zip(lab_take(CHANGED, reset_on_raise=True), right), 1):
        check(f"changed  R{i}", got, want)

    print("4. Changed script at 163 fps, drums never reset")
    for i, (got, want) in enumerate(zip(lab_take(CHANGED, fps=163.0), right), 1):
        check(f"R{i}", got, want)

    print("5. Changed script: the model is rebuilt while the menu is open")
    rig = Rig(CHANGED)
    rig.load(2281, 9, 20, 12, 8)
    rig.open()
    rig.world.reset_model()
    check("the frame of the rebuild", rig.read(), "00 JAN 0000 0000")
    rig.frames(1 / 60)
    check("one frame later", rig.read(), rig.now())
    rig2 = Rig(ORIGINAL)
    rig2.load(2281, 9, 20, 12, 8)
    rig2.open()
    rig2.world.reset_model()
    rig2.frames(1.0)
    print(f"       original, one second after the rebuild: {rig2.read()} (information)")

    print("6. Changed script: opening after the day, the month and the year turned over")
    for label, start, wait in (("next minute", (2281, 9, 20, 12, 8), 2.0),
                               ("next hour", (2281, 9, 20, 12, 59), 2.0),
                               ("midnight", (2281, 9, 20, 23, 59), 2.0),
                               ("month end", (2281, 9, 31, 23, 59), 2.0),
                               ("year end", (2281, 11, 31, 23, 59), 2.0),
                               ("three days later", (2281, 9, 20, 12, 8), 3 * 2880.0)):
        rig = Rig(CHANGED)
        rig.load(*start)
        rig.open()
        rig.close()
        rig.frames(wait)
        rig.open()
        check(label, rig.read(), rig.now())

    print("6b. Changed script: opening in the first minute after a turn-over (the roll from the minute before)")
    for label, at in (("xx:00", (2281, 9, 20, 13, 0)), ("midnight", (2281, 9, 21, 0, 0)),
                      ("first of the month", (2281, 10, 1, 0, 0)), ("first of the year", (2282, 0, 1, 0, 0)),
                      ("day 10", (2281, 9, 10, 0, 0)), ("xx:10", (2281, 9, 20, 13, 10))):
        rig = Rig(CHANGED)
        rig.load(2281, 9, 5, 12, 8)
        rig.open()
        rig.close()
        rig.set_time(*at)
        rig.open(seconds=0.05)
        early = rig.read()
        rig.frames(3.0)
        check(label, rig.read(), rig.now())
        print(f"       0.05 s after the raise: {early}")

    print("7. Both scripts: the menu stays open and time runs (an unpaused Pip-Boy), drums never reset")
    for name, text in (("original", ORIGINAL), ("changed ", CHANGED)):
        for label, start in (("over midnight", (2281, 9, 20, 23, 57)), ("over the year end", (2281, 11, 31, 23, 57))):
            rig = Rig(text)
            rig.clock_runs_in_menu = True
            rig.load(*start)
            rig.open(seconds=12.0)       # six game minutes
            rig.clock_runs_in_menu = False
            rig.frames(2.0)              # let the last roll finish
            check(f"{name} {label}", rig.read(), rig.now())

    print("8. Changed script: cost with the menu open and nothing to do")
    rig = Rig(CHANGED)
    rig.load(2281, 9, 20, 12, 8)
    rig.open()
    before = rig.world.commands
    rig.frames(1.0)
    check("SetNifBlockRotation calls in 60 idle frames", rig.world.commands - before, 0)

    print("FAILED: " + ", ".join(FAILED) if FAILED else "all checks pass")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
