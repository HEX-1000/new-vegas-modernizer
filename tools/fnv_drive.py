"""Drive Fallout: New Vegas for the camera survey (MODLOG "First slice", "Step 1, the survey").

The game must run windowed (1600x900) through MO2. Input goes through universal-modder's WinDrive
(SendInput, scan codes), only while the game window is in front. A change of movement keys in a movement
take is sent by this script itself as one SendInput call (`send_keys`, since 2026-11-24).

Usage (PYTHONPATH must contain D:\\Projects\\universal-modder). Every command but `finish` needs
`--mo2 <instance dir>` before the command: the game folder (where NVCombat writes its logs) is read
from that instance's ModOrganizer.ini (`gamePath`). Example for FNV Wild Card (2026-11-26):
    python tools/fnv_drive.py --mo2 "C:\\Modlists\\FNV Wild Card" shot out.png

    python tools/fnv_drive.py --mo2 <dir> --profile <profile> start [--entry "FNV Wild Card"] [--wait 180]
        starts the game through MO2 as the user would (ModOrganizer.exe -p <profile>
        "moshortcut://:<entry>") and waits until the game's window exists. MO2 must be closed first.
    python tools/fnv_drive.py shot <out.png>
        one frame of the game window (writes <out>_small.png too, half size).
    python tools/fnv_drive.py con "<command>" ["<command>" ...]
        opens the console, pastes each command through the clipboard (Console Paste), Enter,
        closes the console. The clipboard text is restored after.
    python tools/fnv_drive.py raw "<WinDrive command>" ...
        WinDrive commands as they are ("key 0x52", "rel 100 0", "sleep 500", ...).
    python tools/fnv_drive.py take <F00|F01|F02> <out_base> [--no-load] [--counts-per-turn N]
              [--pitch-counts N] [--level-counts N] [--zoom-out N]
        loads Save 3 (console `load`), prepares the take (third person, wheel fully out, pistol drawn:
        see PREP), starts tools/capture_clip.py rec for the take's length, waits for its start line, and
        plays the take's input script (see SCRIPTS).
    python tools/fnv_drive.py frames <prefix>
        rest framing check: Save 3, third person, one screenshot unarmed and one with the pistol drawn.
    python tools/fnv_drive.py finish <out_base> <clip.mp4>
        raw take -> constant 60 fps mp4 (a frame the capture missed becomes a repeat of the one before,
        as in the Mafia clips), with the game-only audio.
    python tools/fnv_drive.py move <take> <configuration> [--sprint-key VK] [--walk shift|caps]
        movement takes of MODLOG "Feature 3: movement weight" (see MOVE_TAKES). Loads Save 4, prepares,
        plays the take and writes into reference/fnv/probe/move/<configuration>/: the take's rows of the
        frame log (<take>-frames.csv), NVCombat.log (<take>-NVCombat.log), the times of the script's steps
        (<take>-actions.txt), a picture before the take, and for the recorded takes the raw take, a
        60 fps clip and a contact sheet.

Mouse scale: see COUNTS_FIRST and COUNTS_THIRD. Vanilla third person pitch stops at +-89 degrees.

Why a script and not the user's hand: the same input for every camera configuration, so differences in
the clips come from the camera, not from the turn speed.
"""
import argparse
import ctypes
import json
import shutil
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

from um.win import Drive, ffmpeg_win
from um.win import shot as window_shot

HERE = Path(__file__).resolve().parent
PROC = "FalloutNV"
CENTER = (800, 450)

VK_CONSOLE = "0xC0"   # ` key
VK_ENTER = "0x0D"
VK_CTRL = "0x11"
VK_V = "0x56"
VK_R = "0x52"         # ready / holster weapon
VK_F = "0x46"         # toggle first / third person (lab profile binding)

PISTOL = "000E3778"   # 9mm Pistol (FalloutNV.esm)
RIFLE = "0007EA24"    # Varmint Rifle
MINIGUN = "0000433F"  # WeapMinigun (FalloutNV.esm, found by EDID 2026-11-25)
T51B = "000A6F77"     # ArmorPowerT51b: needs Power Armor Training, so it was NOT worn in the first F19 takes
METAL = "0003307F"    # ArmorMetal, heavy armor, 35 lb, no perk needed (found by EDID 2026-11-25)
FIGHT_REF = "00104F0A"   # a Goodsprings settler, walks north of the white house (F16)
SAVE3 = "Save 3   test  Goodsprings  00 19 45"   # MODLOG "Step 1, the survey": the camera spot
SAVE4 = "Save 4"   # MODLOG "Feature 3", step 1 item 3: the movement spot, Goodsprings main street, facing east
VK_W, VK_A, VK_S, VK_D = "0x57", "0x41", "0x53", "0x44"
VK_LSHIFT = "0xA0"    # with "always run" on (as in Save 4): walk while held
VK_LCTRL = "0xA2"     # sneak (toggle)
VK_CAPS = "0x14"      # "always run" toggle
# Third person with NVCombat's rest camera (FOV 65) turns 99.31 degrees per 1000 counts (MODLOG, check of
# plugin version 4, item 2); the vanilla camera turns 114.59.
COUNTS_90_REST = 906
COUNTS_180_REST = 1813
# Set by use_instance() from --mo2 (the managed game folder of the MO2 instance).
GAME_DIR = FRAME_LOG = PLUGIN_LOG = Path("unset-give-mo2")


def game_path(mo2: Path) -> Path:
    """The managed game folder from ModOrganizer.ini: gamePath=@ByteArray(C:\\\\...\\\\folder)."""
    for line in (mo2 / "ModOrganizer.ini").read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("gamePath="):
            v = line.split("=", 1)[1].strip()
            if v.startswith("@ByteArray(") and v.endswith(")"):
                v = v[len("@ByteArray("):-1]
            return Path(v.replace("\\\\", "\\"))
    sys.exit(f"no gamePath in {mo2 / 'ModOrganizer.ini'}")


def use_instance(mo2: Path):
    global GAME_DIR, FRAME_LOG, PLUGIN_LOG
    GAME_DIR = game_path(mo2)
    if not (GAME_DIR / "FalloutNV.exe").exists():
        sys.exit(f"no FalloutNV.exe in {GAME_DIR}")
    FRAME_LOG = GAME_DIR / "NVCombat_frames.csv"
    PLUGIN_LOG = GAME_DIR / "NVCombat.log"
# Mouse counts for 360 degrees of heading, measured 2026-11-23 (vanilla camera, lab profile). Third person
# turns 0.002 rad per count (fMouseSensitivity 0.0020) on both axes: 1000 counts = 114.59 degrees, 3142
# counts = 359.95. First person turns 55/75 of that (fDefault1stPersonFOV / fDefaultWorldFOV, likely the
# reason): 1000 counts = 84.03 degrees, 4284 counts = 360.00. Check again for each camera mod.
COUNTS_FIRST = 4284
COUNTS_THIRD = 3142
LEVEL_THIRD = 777       # 89 degrees (vanilla third person pitch stop) at 0.11459 degrees per count
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW: a console window popping up would take focus, and FNV pauses


# ---- one SendInput call for a key change (MODLOG "Decisions before step 2", item 7) ----
# WinDrive sends one key per command, so a change of movement keys (release W, press A) was two commands a
# few ms apart. These structures send all events of one change in a single SendInput call, built as
# WinDrive's scan mode builds them: vk 0, the scan code from MapVirtualKey, KEYEVENTF_SCANCODE.

class _KeybdInput(ctypes.Structure):
    _fields_ = [("vk", wintypes.WORD), ("scan", wintypes.WORD), ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("extra", ctypes.c_size_t)]


class _MouseInput(ctypes.Structure):   # only so that the union, and INPUT, have their real size
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("data", wintypes.DWORD),
                ("flags", wintypes.DWORD), ("time", wintypes.DWORD), ("extra", ctypes.c_size_t)]


class _InputUnion(ctypes.Union):
    _fields_ = [("ki", _KeybdInput), ("mi", _MouseInput)]


class _Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _InputUnion)]


_user32 = ctypes.WinDLL("user32", use_last_error=True)
_user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(_Input), ctypes.c_int)
_user32.SendInput.restype = wintypes.UINT
_user32.MapVirtualKeyW.argtypes = (wintypes.UINT, wintypes.UINT)
_user32.MapVirtualKeyW.restype = wintypes.UINT
_EXTENDED_VK = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E, 0xA3, 0xA5}   # as WinDrive's Key()
KEYEVENTF_EXTENDEDKEY, KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE = 0x0001, 0x0002, 0x0008


def send_keys(events: list[tuple[str, bool]]):
    """[(virtual key "0x57", up?), ...] in one SendInput call, in the order given."""
    arr = (_Input * len(events))()
    for i, (vk, up) in enumerate(events):
        v = int(vk, 16)
        arr[i].type = 1   # INPUT_KEYBOARD
        arr[i].u.ki.vk = 0
        arr[i].u.ki.scan = _user32.MapVirtualKeyW(v, 0)
        arr[i].u.ki.flags = (KEYEVENTF_SCANCODE | (KEYEVENTF_KEYUP if up else 0)
                             | (KEYEVENTF_EXTENDEDKEY if v in _EXTENDED_VK else 0))
    n = _user32.SendInput(len(events), arr, ctypes.sizeof(_Input))
    if n != len(events):
        sys.exit(f"SendInput sent {n} of {len(events)} key events (error {ctypes.get_last_error()})")


_user32.GetForegroundWindow.restype = wintypes.HWND
_user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
_user32.GetClientRect.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
_user32.ClientToScreen.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.POINT))
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_kernel32.OpenProcess.restype = wintypes.HANDLE
_kernel32.QueryFullProcessImageNameW.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                  ctypes.POINTER(wintypes.DWORD))


def front_window() -> tuple[str, tuple[int, int, int, int] | None]:
    """The foreground window's exe file name and its client area on the screen (x, y, width, height)."""
    h = _user32.GetForegroundWindow()
    if not h:
        return "none", None
    pid = wintypes.DWORD()
    _user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    name = "?"
    ph = _kernel32.OpenProcess(0x1000, False, pid.value)   # PROCESS_QUERY_LIMITED_INFORMATION
    if ph:
        buf = ctypes.create_unicode_buffer(1024)
        n = wintypes.DWORD(len(buf))
        if _kernel32.QueryFullProcessImageNameW(ph, 0, buf, ctypes.byref(n)):
            name = buf.value.rsplit("\\", 1)[-1]
        _kernel32.CloseHandle(ph)
    r = wintypes.RECT()
    p = wintypes.POINT(0, 0)
    if not (_user32.GetClientRect(h, ctypes.byref(r)) and _user32.ClientToScreen(h, ctypes.byref(p))):
        return name, None
    return name, (p.x, p.y, r.right - r.left, r.bottom - r.top)


def shot(out: str, exe=None, hwnd=None, title=None, scale: float | None = None, timeout=8) -> str:
    """One frame of the game window -> PNG (and <out>_small.png with scale), as um.win.shot.
    The window picture (gfxcapture) sometimes gets no frame while the game runs and is in front: on 2026-12-01
    twice, and on 2026-12-06 (F7 take 1, run 5) the recording's picture stopped at 18 s and every later window
    picture timed out, although the log ran on and FalloutNV took the foreground. Then this takes the screen's
    picture (ddagrab, Desktop Duplication) of the game's client area, only while FalloutNV is in front."""
    try:
        return window_shot(out, exe=exe, hwnd=hwnd, title=title, scale=scale, timeout=timeout)
    except subprocess.TimeoutExpired:
        why = f"got no frame in {timeout} s"
    except SystemExit as e:
        why = f"failed ({e.code})"
    name, area = front_window()
    if name.lower() != PROC.lower() + ".exe" or area is None:
        sys.exit(f"the window picture of {PROC} {why}, and {PROC} is not in front (front: {name}); "
                 f"the user brings the game to the front (Alt+Tab)")
    x, y, w, h = area
    dst = Path(out).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    src = (f"ddagrab=output_idx=0:draw_mouse=0:framerate=30:offset_x={x}:offset_y={y}:video_size={w}x{h},"
           f"hwdownload,format=bgra")
    r = subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src,
                        "-frames:v", "1", str(dst)], capture_output=True, text=True, timeout=20,
                       creationflags=NO_WINDOW)
    if r.returncode or not dst.exists():
        sys.exit(f"the window picture of {PROC} {why}, and the screen's picture failed too: {r.stderr.strip()[-400:]}")
    print(f"shot: the window picture {why}; {dst.name} is the screen's picture of {PROC}'s area "
          f"{w}x{h} at {x},{y} ({PROC} in front)", file=sys.stderr, flush=True)
    if scale:
        from PIL import Image
        im = Image.open(dst)
        small = dst.with_name(dst.stem + "_small.png")
        im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS).save(small)
        print(small)
    return str(dst)


def ps(cmd: str) -> str:
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
                       capture_output=True, text=True, encoding="utf-8", creationflags=NO_WINDOW)
    return r.stdout


def get_clip() -> str | None:
    out = ps("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
             "$c = Get-Clipboard -Raw; if ($c -ne $null) { [Console]::Out.Write($c) }")
    return out if out else None


def set_clip(text: str):
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                    "[Console]::InputEncoding = [Text.Encoding]::UTF8; "
                    "Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
                   input=text, text=True, encoding="utf-8", check=True, creationflags=NO_WINDOW)


class Game:
    def __init__(self):
        self.d = Drive(PROC)
        if not self.d.ready.endswith("window"):
            sys.exit("no FalloutNV window")
        self.d.cmd("scanmode on")
        if not self.d.focus():
            sys.exit("could not bring FalloutNV to the front")
        time.sleep(0.3)

    def c(self, line: str) -> str:
        return self.d.cmd(line)

    def key(self, vk: str, pause=0.12):
        self.d.key(vk, pause=pause)

    def change_keys(self, release: list[str], press: list[str]):
        """Release, then press, in one SendInput call; sent only while the driver's `fg` names the game."""
        if not release and not press:
            return
        if self.c("fg").lower() != PROC.lower():
            self.d.focus()
            time.sleep(0.3)
            if self.c("fg").lower() != PROC.lower():
                sys.exit("FalloutNV is not in front; key change not sent")
        send_keys([(k, True) for k in release] + [(k, False) for k in press])

    def console(self, commands: list[str]):
        old = get_clip()
        try:
            self.key(VK_CONSOLE, pause=0.6)
            for cmd in commands:
                set_clip(cmd)
                time.sleep(0.1)
                self.c(f"key {VK_CTRL} down")
                # F7 take 1 run 4 and version 35's take (2026-12-05/06): the first line after the console opened
                # arrived as "v" (Ctrl not seen with V); Ctrl is now held 0.1 s before V, the console 0.6 s open
                time.sleep(0.1)
                self.key(VK_V, pause=0.05)
                self.c(f"key {VK_CTRL} up")
                time.sleep(0.15)
                self.key(VK_ENTER, pause=0.35)
            self.key(VK_CONSOLE, pause=0.4)
        finally:
            if old is not None:
                set_clip(old)

    def load_save3(self):
        self.load_save(SAVE3)

    def set_console(self, want_open: bool) -> bool:
        """Open or close the console and check it by the picture (an open console darkens it). In a dark view
        the change is small: 9.28 -> 7.17 facing the clinic's blackboard (2026-12-13), so a change of 15 % counts
        too."""
        for _ in range(3):
            b0 = brightness()
            self.key(VK_CONSOLE, pause=0.6)
            b1 = brightness()
            if (want_open and (b1 < b0 - 3 or b1 < b0 * 0.85)) or \
                    (not want_open and (b1 > b0 + 3 or b1 > b0 / 0.85)):
                return True
        return False

    def console_checked(self, commands: list[str], wait_s: float = 0.5):
        """Console commands with the console's state checked before and after. A close key was lost while
        a long batch ran (2026-11-24); the next paste then went to the game as V and opened VATS."""
        old = get_clip()
        try:
            if not self.set_console(True):
                sys.exit("could not open the console")
            for cmd in commands:
                set_clip(cmd)
                time.sleep(0.1)
                self.c(f"key {VK_CTRL} down")
                time.sleep(0.1)   # as in `console`: Ctrl held before V
                self.key(VK_V, pause=0.05)
                self.c(f"key {VK_CTRL} up")
                time.sleep(0.15)
                self.key(VK_ENTER, pause=0.5)
            time.sleep(wait_s)
            if not self.set_console(False):
                sys.exit("could not close the console")
        finally:
            if old is not None:
                set_clip(old)

    def load_save(self, name: str):
        """Load a save by console and make sure the console is closed afterwards. The closing key is
        sometimes lost in the loading screen (2026-11-23), and keys sent to an open console do nothing in
        the game. An open console darkens the picture: toggle once, compare, toggle back if it got darker."""
        self.console([f'load "{name}"'])
        wait(12.0)
        self.d.focus()
        before = brightness()
        self.key(VK_CONSOLE, pause=0.6)
        after = brightness()
        if after < before - 3:
            self.key(VK_CONSOLE, pause=0.5)
        print(f"console check: brightness {before:.1f} -> {after:.1f}", flush=True)

    def turn(self, dx_total: int, dy_total: int, seconds: float, hz: float = 125.0):
        """Relative mouse motion spread evenly over `seconds` (a steady turn)."""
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

    def aim(self, down: bool):
        if down:
            self.c(f"mdown {CENTER[0]} {CENTER[1]} right")
        else:
            self.c("mup right")

    def close(self):
        self.d.close()


def wait(s: float):
    time.sleep(s)


def brightness() -> float:
    """Mean grey level of the top right quarter of the game window (no console text there)."""
    import tempfile
    from PIL import Image, ImageStat
    p = Path(tempfile.gettempdir()) / "fnv_drive_probe.png"
    shot(str(p), exe="FalloutNV.exe")
    im = Image.open(p).convert("L")
    w, h = im.size
    return ImageStat.Stat(im.crop((w // 2, 0, w, h // 2))).mean[0]


# Each take: (seconds to record, function(game, args)). Times follow MODLOG "Step 1, the survey".
def f00(g: Game, a):
    """First person, holstered: still 2 s, full turn left over 7 s, still 1 s, full turn right, still 1 s.
    --turn-seconds changes the 7 s of each turn (L1's sweeps turn slower)."""
    n = a.counts_per_turn
    wait(2.0)
    g.turn(-n, 0, a.turn_seconds)
    wait(1.0)
    g.turn(n, 0, a.turn_seconds)
    wait(1.0)


def f01(g: Game, a):
    """Third person, holstered, the M01 sequence: full turn left, full turn right, up to the stop and
    hold 2 s, down to the stop and hold 2 s, back to level."""
    n, p = a.counts_per_turn, a.pitch_counts
    wait(1.0)
    g.turn(-n, 0, 4.0)
    wait(1.0)
    g.turn(n, 0, 4.0)
    wait(1.0)
    g.turn(0, -p, 1.5)                # mouse up = look up (y negative); p is past the stop
    wait(2.0)
    g.turn(0, 2 * p, 3.0)             # through level to the bottom stop
    wait(2.0)
    g.turn(0, -a.level_counts, 1.5)   # bottom stop back to level
    wait(1.0)


def f02(g: Game, a):
    """Third person: pistol drawn, aim, hold 1.3 s, release, wait 1.3 s, five times, mouse untouched,
    no firing. Then the rifle: holster (hold R), equip by console, draw (tap R), the same five cycles."""
    wait(1.0)
    for _ in range(5):
        g.aim(True)
        wait(1.3)
        g.aim(False)
        wait(1.3)
    g.c(f"hold {VK_R} 1200")
    wait(1.5)
    g.console([f"player.equipitem {RIFLE}"])
    wait(1.0)
    g.key(VK_R)
    wait(2.5)
    for _ in range(5):
        g.aim(True)
        wait(1.3)
        g.aim(False)
        wait(1.3)
    wait(0.5)


def prep_third(g: Game, a):
    g.key(VK_F, pause=2.0)
    for _ in range(a.zoom_out):
        g.c("wheel -120")
        time.sleep(0.1)
    wait(1.5)


def prep_f02(g: Game, a):
    prep_third(g, a)
    g.console([f"player.equipitem {PISTOL}"])
    wait(1.0)
    g.key(VK_R)
    wait(3.0)


# take: (seconds recorded, preparation before recording, input script while recording)
SCRIPTS = {
    "F00": (20.0, None, f00),
    "F01": (24.0, prep_third, f01),
    "F02": (40.0, prep_f02, f02),
}


def cmd_take(a):
    seconds, prep, fn = SCRIPTS[a.take]
    if a.take == "F00":
        seconds = 6.0 + 2 * a.turn_seconds        # 20 s with the default 7 s a turn
    if a.counts_per_turn is None:
        a.counts_per_turn = COUNTS_FIRST if a.take == "F00" else COUNTS_THIRD
    Path(a.out_base).parent.mkdir(parents=True, exist_ok=True)
    g = Game()
    if not a.no_load:
        g.load_save3()
    if prep:
        prep(g, a)
    shot(a.out_base + "_pre.png", exe="FalloutNV.exe")   # the state the take starts from, to check later
    rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", a.out_base, str(seconds),
                            "--exe", "FalloutNV.exe", "--wait", "10"],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
    assert rec.stdout is not None
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
        if line.startswith("recording started"):
            break
    else:
        sys.exit("recorder ended before it started")
    t0 = time.perf_counter()
    fn(g, a)
    print(f"script done after {time.perf_counter() - t0:.2f} s of {seconds} s", flush=True)
    for line in rec.stdout:
        print("rec:", line.rstrip(), flush=True)
    rec.wait()
    g.close()


# ---- movement takes: MODLOG "Feature 3: movement weight", step 1 item 4 and step 2 ----
# Every take starts from a fresh load of Save 4: Goodsprings main street at -71850, 2230, heading 90 (east),
# third person, holstered, "always run" on. The street is clear and flat for 3840 units to the east. North of
# it, between x -71000 and -70750, the ground is clear for 1160 units; a 3 s run from the start ends there
# (x -70820), which is where the sideways legs go. A take whose moves would leave the street is split into
# parts, each from its own load. Between two moves the character stands 2 s.

MOVE_OUT = HERE.parent / "reference" / "fnv" / "probe" / "move"


class Steps:
    """Plays a take and keeps the time of every step, counted from the start of the take."""

    def __init__(self, g: Game, a):
        self.g, self.a = g, a
        self.t0 = time.perf_counter()
        self.lines: list[str] = []

    def note(self, text: str):
        line = f"{time.perf_counter() - self.t0:7.2f}  {text}"
        self.lines.append(line)
        print(line, flush=True)

    def stand(self, s: float):
        wait(s)

    def down(self, keys):
        self.g.change_keys([], list(keys))

    def up(self, keys):
        self.g.change_keys(list(reversed(keys)), [])

    def legs(self, name: str, legs):
        """Movement keys held one leg after the other without a pause: [(keys, seconds), ...]. Each change
        of keys (the old ones released, the new ones pressed) is one SendInput call."""
        self.note(f"{name}: " + ", then ".join(f"{'+'.join(KEY_NAMES[k] for k in keys)} {s:g} s" for keys, s in legs))
        prev = []
        for keys, s in legs:
            self.g.change_keys([k for k in reversed(prev) if k not in keys], [k for k in keys if k not in prev])
            wait(s)
            prev = keys
        self.up(prev)
        self.note(f"{name}: keys released")

    def run(self, name: str, s: float, keys=(VK_W,)):
        self.legs(name, [(list(keys), s)])

    def walk(self, name: str, s: float):
        """Walk forward. 'shift': hold Shift with W ("always run" is on). 'caps': switch "always run" off
        for the move, for configurations that use Shift for a sprint."""
        if self.a.walk == "caps":
            self.g.key(VK_CAPS, pause=0.2)
            self.legs(name + " (Caps Lock)", [([VK_W], s)])
            self.g.key(VK_CAPS, pause=0.2)
        else:
            self.legs(name, [([VK_LSHIFT, VK_W], s)])

    def sprint_key(self):
        if not self.a.sprint_key:
            sys.exit("this take needs --sprint-key (the configuration's sprint key)")
        return self.a.sprint_key

    def turn(self, name: str, counts: int, s: float):
        self.note(f"{name}: mouse {counts:+d} counts over {s:g} s")
        self.g.turn(counts, 0, s)
        self.note(f"{name}: done")

    def aim(self, on: bool):
        self.note("aim " + ("down" if on else "up"))
        self.g.aim(on)

    def tap(self, name: str, vk: str, after: float):
        self.note(name)
        self.g.key(vk)
        wait(after)


KEY_NAMES = {VK_W: "W", VK_A: "A", VK_S: "S", VK_D: "D", VK_LSHIFT: "Shift"}


def mv_walk_run(st: Steps):
    """F03 part: walk 5 s, run 5 s."""
    st.stand(1.0)
    st.walk("walk", 5.0)
    st.stand(2.0)
    st.run("run", 5.0)
    st.stand(2.0)


def mv_sprint(st: Steps):
    """F03 part, only where the configuration has a sprint: sprint 5 s."""
    k = st.sprint_key()
    KEY_NAMES[k] = "sprint"
    st.stand(1.0)
    st.legs("sprint", [([k, VK_W], 5.0)])
    st.stand(2.0)


def mv_run_sprint(st: Steps):
    """F03 part: run 2 s and sprint 3 s without stopping."""
    k = st.sprint_key()
    KEY_NAMES[k] = "sprint"
    st.stand(1.0)
    st.legs("run into sprint", [([VK_W], 2.0), ([VK_W, k], 3.0)])
    st.stand(2.0)


def mv_sprint_run(st: Steps):
    """F03 part: sprint 3 s, release the sprint key and run 2 s more."""
    k = st.sprint_key()
    KEY_NAMES[k] = "sprint"
    st.stand(1.0)
    st.legs("sprint into run", [([VK_W, k], 3.0), ([VK_W], 2.0)])
    st.stand(2.0)


def mv_f13(st: Steps):
    """F13: run forward 3 s then S 3 s; forward 3 s then A 3 s (north, into the clear ground); the view
    turned 90 degrees right (south), then forward 3 s (back to the street) and D 3 s (west, along it)."""
    st.stand(1.0)
    st.legs("W then S", [([VK_W], 3.0), ([VK_S], 3.0)])
    st.stand(2.0)
    st.legs("W then A", [([VK_W], 3.0), ([VK_A], 3.0)])
    st.stand(1.0)
    st.turn("view 90 degrees right", COUNTS_90_REST, 1.0)
    st.stand(2.0)
    st.legs("W then D", [([VK_W], 3.0), ([VK_D], 3.0)])
    st.stand(2.0)


def diagonal_legs(st: Steps, prefix: str):
    """The four diagonal legs of F13d (MODLOG "Decisions before step 2", item 1). Before each leg the view
    is turned by mouse counts while standing, so that in `vanilla` (body heading = view) each leg travels
    east along the street: heading 135 then W+A, 45 then W+D, 225 then S+A, 315 then S+D. 1 s standing after
    each view turn, 2 s after each leg. Turns at 90 degrees per second of the rest camera's counts."""
    for deg, keys, label in [(45, [VK_W, VK_A], "heading 135"), (-90, [VK_W, VK_D], "heading 45"),
                             (180, [VK_S, VK_A], "heading 225"), (90, [VK_S, VK_D], "heading 315")]:
        counts = round(COUNTS_90_REST * deg / 90)
        st.turn(f"{prefix}view to {label}", counts, abs(deg) / 90.0)
        st.stand(1.0)
        st.legs(f"{prefix}{label}", [(keys, 2.0)])
        st.stand(2.0)


def mv_f13d(st: Steps):
    """F13d, third person, holstered: four diagonal legs, each after a view turn (see diagonal_legs)."""
    st.stand(1.0)
    diagonal_legs(st, "")


def mv_f13dp(st: Steps):
    """F13dp, pistol drawn: the four legs of F13d; then the view turned back to heading 90 (east, the
    street's direction; the decision gives no heading for this part), aim held, W+A, W+D, S+A, S+D 2 s each
    without a pause, aim released."""
    st.stand(1.0)
    diagonal_legs(st, "pistol: ")
    st.turn("pistol: view back to heading 90", round(COUNTS_90_REST * 135 / 90), 1.5)
    st.stand(1.0)
    st.aim(True)
    wait(0.5)
    st.legs("aiming: W+A, W+D, S+A, S+D",
            [([VK_W, VK_A], 2.0), ([VK_W, VK_D], 2.0), ([VK_S, VK_A], 2.0), ([VK_S, VK_D], 2.0)])
    wait(0.3)
    st.aim(False)
    st.stand(2.0)


def mv_f14(st: Steps):
    """F14: a run of 3 s to get room (not part of the take's list), then, holstered and standing: the view
    turned 180 degrees over 3 s, 1 s, W 3 s. The same with the pistol drawn. Then, pistol drawn: the view
    turned 180 degrees, aim held 2 s."""
    st.stand(1.0)
    st.run("positioning run", 3.0)
    st.stand(2.0)
    st.turn("holstered: view 180 degrees", COUNTS_180_REST, 3.0)
    st.stand(1.0)
    st.run("holstered: W after the turn", 3.0)
    st.stand(2.0)
    st.tap("draw the pistol (R)", VK_R, 2.5)
    st.turn("pistol: view 180 degrees", COUNTS_180_REST, 3.0)
    st.stand(1.0)
    st.run("pistol: W after the turn", 3.0)
    st.stand(2.0)
    st.turn("pistol: view 180 degrees, then aim", COUNTS_180_REST, 3.0)
    st.aim(True)
    wait(2.0)
    st.aim(False)
    st.stand(1.5)


def mv_f15(st: Steps):
    """F15, weapon drawn: a run of 3 s to the clear ground (not part of the take's list). Aim held: A 2 s,
    D 2 s, W 2 s, S 2 s, release. Run forward 2 s, hold aim 2 s while still running, release, run 1 s more."""
    st.stand(1.0)
    st.run("positioning run", 3.0)
    st.stand(2.0)
    st.aim(True)
    wait(0.5)
    st.legs("aiming: A, D, W, S", [([VK_A], 2.0), ([VK_D], 2.0), ([VK_W], 2.0), ([VK_S], 2.0)])
    wait(0.3)
    st.aim(False)
    st.stand(2.0)
    st.note("run, aim while running: W 5 s, aim from 2 s to 4 s")
    st.down([VK_W])
    wait(2.0)
    st.aim(True)
    wait(2.0)
    st.aim(False)
    wait(1.0)
    st.up([VK_W])
    st.note("run, aim while running: keys released")
    st.stand(2.0)


def mv_f05(st: Steps):
    """F05: sneak key, W 3 s, sneak key again; holstered, then with the pistol drawn."""
    st.stand(1.0)
    st.tap("holstered: sneak key", VK_LCTRL, 1.5)
    st.run("holstered: sneak W", 3.0)
    st.stand(1.0)
    st.tap("holstered: sneak key again", VK_LCTRL, 2.0)
    st.tap("draw the pistol (R)", VK_R, 2.5)
    st.tap("pistol: sneak key", VK_LCTRL, 1.5)
    st.run("pistol: sneak W", 3.0)
    st.stand(1.0)
    st.tap("pistol: sneak key again", VK_LCTRL, 2.0)


def mv_stand_fight(st: Steps):
    """F17: the player stands, pistol drawn, a hostile settler comes (--f16-seconds)."""
    st.note("no input, fight")
    wait(st.a.f16_seconds)


def mv_f16(st: Steps):
    """F16: no input, people in view (--f16-seconds, 30 by default)."""
    st.note("no input")
    wait(st.a.f16_seconds)


VK_SPACE = "0x20"     # jump
VK_TAB = "0x09"       # Pip-Boy
VK_ESC = "0x1B"       # pause menu


def mv_m0x(st: Steps):
    """M0x, the extra steps of stage M0 (docs/movement-design.md, probes P3, P4 and P6): a jump standing and
    one in a run; W with "always run" switched off by Caps Lock; the view key held 4 s with a mouse turn and a
    pitch move (vanity camera); first person with W, a mouse turn and A; the Pip-Boy 3 s; the pause menu 3 s."""
    st.stand(1.0)
    st.tap("jump, standing (Space)", VK_SPACE, 2.0)
    st.note("run with a jump: W 3 s, Space at 1.5 s")
    st.down([VK_W])
    wait(1.5)
    st.note("jump in the run (Space)")
    st.g.key(VK_SPACE)
    wait(1.5)
    st.up([VK_W])
    st.note("run with a jump: keys released")
    st.stand(2.0)
    st.tap("Caps Lock: always run off", VK_CAPS, 0.6)
    st.run("W with always run off", 2.0)
    st.stand(0.5)
    st.tap("Caps Lock: always run on", VK_CAPS, 1.0)
    st.note("view key down (vanity camera)")
    st.g.c(f"key {VK_F} down")
    wait(1.0)
    st.turn("vanity: mouse right", 600, 1.5)
    st.note("vanity: mouse down 200 counts over 1 s")
    st.g.turn(0, 200, 1.0)
    wait(0.5)
    st.g.c(f"key {VK_F} up")
    st.note("view key up")
    st.stand(2.5)
    st.tap("view key tapped: to first person", VK_F, 2.5)
    st.run("first person: W", 2.0)
    st.stand(0.5)
    st.turn("first person: mouse right", 400, 1.0)
    st.legs("first person: A", [([VK_A], 1.5)])
    st.stand(0.5)
    st.tap("view key tapped: to third person", VK_F, 2.5)
    st.tap("Pip-Boy opened (Tab)", VK_TAB, 3.0)
    st.tap("Pip-Boy closed (Tab)", VK_TAB, 2.5)
    st.tap("pause menu opened (Esc)", VK_ESC, 3.0)
    st.tap("pause menu closed (Esc)", VK_ESC, 2.0)


def mv_m0y(st: Steps):
    """M0y, probe P6 of the movement design, the keys while in the air: a jump from standing with W pressed
    0.25 s after Space and held 1.5 s; a run of 1.5 s, a jump, W released 0.15 s after Space; a run of 1.5 s, a
    jump, S pressed in place of W 0.15 s after Space and held 1 s."""
    st.stand(1.0)
    st.note("standing jump (Space), then W down for 1.5 s")
    st.g.key(VK_SPACE, pause=0.25)
    st.note("W down in the air")
    st.down([VK_W])
    wait(1.5)
    st.up([VK_W])
    st.note("W up")
    st.stand(2.5)
    st.note("run 1.5 s, jump, W up in the air")
    st.down([VK_W])
    wait(1.5)
    st.g.key(VK_SPACE, pause=0.15)
    st.up([VK_W])
    st.note("W up in the air")
    st.stand(2.5)
    st.note("run 1.5 s, jump, S in place of W in the air, S held 1 s")
    st.down([VK_W])
    wait(1.5)
    st.g.key(VK_SPACE, pause=0.15)
    st.g.change_keys([VK_W], [VK_S])
    st.note("S for W in the air")
    wait(1.0)
    st.up([VK_S])
    st.note("S up")
    st.stand(2.5)


def prep_none(g: Game, a):
    wait(1.0)


def prep_equip(form: str, draw: bool):
    def prep(g: Game, a):
        cmds = [f"player.equipitem {form}"]
        if form not in (PISTOL, RIFLE):
            cmds.insert(0, f"player.additem {form} 1")   # the player does not carry it in Save 4
        g.console_checked(cmds)
        wait(1.0)
        if draw:
            g.key(VK_R)
            wait(3.0)
    return prep


def prep_wear(form: str):
    """Add the item and put it on (heavy armor); nothing drawn."""
    def prep(g: Game, a):
        g.console_checked([f"player.additem {form} 1", f"player.equipitem {form}"], wait_s=1.0)
        wait(2.0)
    return prep


def prep_minigun_strong(g: Game, a):
    """Minigun drawn with Strength 10 (Enhanced Movement's bStrengthRequirements blocks the sprint otherwise)."""
    g.console_checked(["player.setav strength 10"])
    prep_equip(MINIGUN, True)(g, a)


def prep_fight(g: Game, a):
    """F17: pistol drawn, god mode, F16's position, then one settler made hostile."""
    g.console_checked([f"player.additem {PISTOL} 1", f"player.equipitem {PISTOL}", "tgm"])
    wait(1.0)
    g.key(VK_R)
    wait(3.0)
    prep_f16(g, a)
    # "<ref>.command" does not parse under Improved Console (2026-11-25); select the person with prid
    g.console_checked([f"prid {FIGHT_REF}", "setav aggression 2", "setav confidence 4", "startcombat player"],
                      wait_s=1.0)


def prep_first(g: Game, a):
    g.key(VK_F, pause=2.5)


def last_row() -> dict:
    """The newest row of the frame log as a dict."""
    time.sleep(0.7)
    with open(FRAME_LOG, "rb") as fh:
        header = fh.readline().decode("utf-8", "replace").strip().split(",")
        fh.seek(max(0, FRAME_LOG.stat().st_size - 20000))
        lines = [ln for ln in fh.read().decode("utf-8", "replace").splitlines() if ln.strip()]
    for ln in reversed(lines):
        cells = ln.split(",")
        if len(cells) == len(header):
            return dict(zip(header, cells))
    sys.exit("no complete row in the frame log")


def face(g: Game, degrees: float):
    """Turn the view with the mouse until the body's heading is `degrees` (the body follows the view in
    the configurations without a free look; check the heading printed)."""
    import math
    for _ in range(6):
        r = last_row()
        d = (degrees - math.degrees(float(r["heading"])) + 180) % 360 - 180
        if abs(d) < 0.2:
            break
        per = 0.09931 if r["third"] == "1" else 0.08403
        g.turn(round(d / per), 0, max(0.3, abs(d) / 120.0))
        time.sleep(0.4)
    print(f"heading {math.degrees(float(last_row()['heading'])) % 360:.2f}", flush=True)


def prep_f16(g: Game, a):
    """Stand where people are in view (--f16-pos x y z heading)."""
    g.console_checked([f"player.setpos x {a.f16_pos[0]}", f"player.setpos y {a.f16_pos[1]}",
                       f"player.setpos z {a.f16_pos[2]}"], wait_s=1.5)
    wait(1.5)
    face(g, float(a.f16_pos[3]))
    wait(1.0)


# take: (seconds recorded or None, preparation after the load, script)
MOVE_TAKES = {
    "F03a": (17.0, prep_none, mv_walk_run),                     # holstered
    "F03b": (17.0, prep_equip(PISTOL, True), mv_walk_run),      # pistol drawn
    "F03c": (17.0, prep_equip(RIFLE, True), mv_walk_run),       # rifle drawn
    "F03s1": (10.0, prep_none, mv_sprint),
    "F03s2": (10.0, prep_none, mv_run_sprint),
    "F03s3": (10.0, prep_none, mv_sprint_run),
    "F03-1st": (None, prep_first, mv_walk_run),
    "F13": (29.0, prep_none, mv_f13),
    "F13d": (29.0, prep_none, mv_f13d),                         # about 25.5 s of script
    "F13dp": (42.0, prep_equip(PISTOL, True), mv_f13dp),        # about 39 s of script
    "F14": (None, prep_equip(PISTOL, False), mv_f14),
    "F15a": (None, prep_equip(PISTOL, True), mv_f15),
    "F15b": (None, prep_equip(RIFLE, True), mv_f15),
    "F05": (None, prep_equip(PISTOL, False), mv_f05),
    "F16": (32.0, prep_f16, mv_f16),
    "F17": (22.0, prep_fight, mv_stand_fight),                  # a fight, --f16-pos, --f16-seconds 20
    "F18a": (17.0, prep_equip(MINIGUN, True), mv_walk_run),     # minigun drawn: walk, run
    "F18s": (10.0, prep_equip(MINIGUN, True), mv_sprint),       # minigun drawn: sprint
    "F18t": (10.0, prep_minigun_strong, mv_sprint),             # minigun drawn, Strength 10: sprint
    "F19a": (17.0, prep_wear(METAL), mv_walk_run),               # heavy armor worn: walk, run
    "F19s": (10.0, prep_wear(METAL), mv_sprint),                 # heavy armor worn: sprint
    "M0x": (None, prep_none, mv_m0x),                           # probes P3, P4, P6 of the movement design
    "M0y": (None, prep_none, mv_m0y),                           # probe P6: movement keys while in the air
}


def frame_now() -> int:
    """The newest frame number in the frame log (the plugin writes it out every 0.5 s)."""
    time.sleep(0.7)
    with open(FRAME_LOG, "rb") as fh:
        fh.seek(max(0, FRAME_LOG.stat().st_size - 20000))
        lines = [ln for ln in fh.read().split(b"\n") if ln.strip()]
    return int(lines[-1].split(b",", 1)[0])


def slice_log(frame0: int, frame1: int, dest: Path) -> int:
    """Copy the rows frame0..frame1 of the frame log, with its header, to dest."""
    with open(FRAME_LOG, "rb") as fh:
        header = fh.readline()
        fh.seek(max(len(header), FRAME_LOG.stat().st_size - 80_000_000))
        lines = fh.read().split(b"\n")[1:]
    keep = []
    for ln in lines:
        head = ln.split(b",", 1)[0]
        if head.isdigit() and frame0 <= int(head) <= frame1:
            keep.append(ln)
    dest.write_bytes(header + b"\n".join(keep) + b"\n")
    return len(keep)


def cmd_move(a):
    seconds, prep, fn = MOVE_TAKES[a.take]
    if a.rec is not None:
        seconds = a.rec
    if a.take in ("F16", "F17"):
        seconds = a.f16_seconds + 2.0
    out = MOVE_OUT / a.config
    (out / "raw").mkdir(parents=True, exist_ok=True)
    base = str(out / "raw" / a.take)
    g = Game()
    g.load_save(SAVE4)
    wait(1.5)
    prep(g, a)
    g.d.focus()
    shot(str(out / f"{a.take}_pre.png"), exe="FalloutNV.exe", scale=0.5)
    f0 = frame_now()
    rec = None
    if seconds:
        rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", base, str(seconds),
                                "--exe", "FalloutNV.exe", "--wait", "10"],
                               stdout=subprocess.PIPE, text=True, encoding="utf-8")
        assert rec.stdout is not None
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
    fr = frame_now()
    st = Steps(g, a)
    st.note(f"take {a.take}, configuration {a.config}; the frame log was at frame {fr} about 0.7 s ago")
    fn(st)
    st.note("script done")
    if rec:
        for line in rec.stdout:
            print("rec:", line.rstrip(), flush=True)
        rec.wait()
    f1 = frame_now()
    g.close()
    n = slice_log(f0 - 60, f1, out / f"{a.take}-frames.csv")
    shutil.copy2(PLUGIN_LOG, out / f"{a.take}-NVCombat.log")
    head = [f"take {a.take}, configuration {a.config}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"script: {(fn.__doc__ or '').strip()}",
            f"frames {f0}..{f1} ({n} rows in {a.take}-frames.csv, from 60 frames before the first)",
            f"walk by {a.walk}, sprint key {a.sprint_key or 'none'}",
            "seconds from the start of the script, step:"]
    (out / f"{a.take}-actions.txt").write_text("\n".join(head + st.lines) + "\n", encoding="utf-8")
    print(f"frames {f0}..{f1}, {n} rows", flush=True)
    if rec:
        clip = str(out / f"{a.take}.mp4")
        a.out_base, a.clip = base, clip
        cmd_finish(a)
        subprocess.run([sys.executable, str(HERE / "clip_tools.py"), "sheet", clip,
                        str(out / f"{a.take}_sheet.png"), "--every", "0.5", "--cols", "8"], check=True)


def cmd_frames(a):
    """Rest framing check: load Save 3, third person (wheel fully out), screenshot unarmed, draw the pistol,
    screenshot again. Writes <prefix>_unarmed.png and <prefix>_pistol.png at full size."""
    g = Game()
    g.load_save3()
    prep_third(g, a)
    wait(1.0)
    shot(a.prefix + "_unarmed.png", exe="FalloutNV.exe")
    g.console([f"player.equipitem {PISTOL}"])
    wait(1.0)
    g.key(VK_R)
    wait(3.5)
    shot(a.prefix + "_pistol.png", exe="FalloutNV.exe")
    g.close()
    print(a.prefix + "_unarmed.png", a.prefix + "_pistol.png")


def cmd_finish(a):
    """Raw take -> constant 60 fps mp4 with the game-only audio (offset 0.3 s, uncalibrated: MODLOG step 8)."""
    base = a.out_base
    meta = json.loads(Path(base + ".json").read_text(encoding="utf-8"))
    subprocess.run([ffmpeg_win(), "-hide_banner", "-loglevel", "error", "-y", "-i", base + ".mkv",
                    "-f", meta.get("format", "f32le"), "-ar", str(meta.get("rate", 48000)),
                    "-ac", str(meta.get("channels", 2)), "-ss", f"{meta.get('audio_offset_s', 0.0):.3f}",
                    "-i", base + ".audio.raw", "-map", "0:v", "-map", "1:a", "-vf", "fps=60",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.clip], check=True)
    print(a.clip)


def cmd_start(a):
    """MO2 -p <profile> moshortcut://:<entry>, then wait for the game's window."""
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    busy = [p for p in ("modorganizer.exe", "falloutnv.exe") if f'"{p}"' in out]
    if busy:
        sys.exit(f"close these first: {busy}")
    if not (a.mo2 / "profiles" / a.profile).is_dir():
        sys.exit(f"no profile folder {a.mo2 / 'profiles' / a.profile}")
    exe = a.mo2 / "ModOrganizer.exe"
    subprocess.Popen([str(exe), "-p", a.profile, f"moshortcut://:{a.entry}"], cwd=str(a.mo2),
                     creationflags=NO_WINDOW)
    print(f"started {exe.name} -p \"{a.profile}\" moshortcut://:{a.entry}", flush=True)
    t0 = time.time()
    while time.time() - t0 < a.wait:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                            f"(Get-Process {PROC} -ErrorAction SilentlyContinue | "
                            "Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1).Id"],
                           capture_output=True, text=True, creationflags=NO_WINDOW)
        if r.stdout.strip():
            print(f"game window after {time.time() - t0:.0f} s, pid {r.stdout.strip()}", flush=True)
            return
        time.sleep(2.0)
    sys.exit(f"no game window after {a.wait} s")


def main():
    global VK_CONSOLE
    p = argparse.ArgumentParser()
    p.add_argument("--mo2", type=Path, help="the MO2 instance folder (holds ModOrganizer.ini); needed by "
                   "every command but finish")
    p.add_argument("--profile", help="the MO2 profile (start)")
    p.add_argument("--console-vk", default=VK_CONSOLE, help="virtual key that opens the console (default ` "
                   "0xC0; FNV Wild Card moves it to Right Ctrl, 0xA3, by Stewie's Tweaks iConsoleKey = 157)")
    sub = p.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start")
    st.add_argument("--entry", default="FNV Wild Card", help="the MO2 executable entry to run")
    st.add_argument("--wait", type=float, default=180.0, help="seconds to wait for the game's window")
    s = sub.add_parser("shot")
    s.add_argument("out")
    c = sub.add_parser("con")
    c.add_argument("commands", nargs="+")
    r = sub.add_parser("raw")
    r.add_argument("lines", nargs="+")
    t = sub.add_parser("take")
    t.add_argument("take", choices=sorted(SCRIPTS))
    t.add_argument("out_base")
    t.add_argument("--no-load", action="store_true", help="do not load Save 3 first")
    t.add_argument("--counts-per-turn", type=int, help="mouse counts for 360 degrees "
                   f"(default {COUNTS_FIRST} for F00, {COUNTS_THIRD} for the third person takes)")
    t.add_argument("--turn-seconds", type=float, default=7.0, help="F00: seconds of each of its two turns; the "
                   "recording is 6 s longer than both")
    t.add_argument("--pitch-counts", type=int, default=1200, help="mouse counts from level to past a pitch stop")
    t.add_argument("--level-counts", type=int, default=LEVEL_THIRD, help="mouse counts from the bottom stop to "
                   "level (89 degrees in vanilla third person)")
    t.add_argument("--zoom-out", type=int, default=30, help="wheel notches toward the far camera before the take")
    fr = sub.add_parser("frames")
    fr.add_argument("prefix")
    fr.add_argument("--zoom-out", type=int, default=30)
    f = sub.add_parser("finish")
    f.add_argument("out_base")
    f.add_argument("clip")
    m = sub.add_parser("move")
    m.add_argument("take", choices=sorted(MOVE_TAKES))
    m.add_argument("config", help="configuration name, the folder under reference/fnv/probe/move")
    m.add_argument("--sprint-key", help="virtual key of the configuration's sprint, e.g. 0xA0; none in vanilla")
    m.add_argument("--walk", choices=["shift", "caps"], default="shift")
    m.add_argument("--rec", type=float, metavar="SECONDS", help="record the take for this many seconds "
                   "(clip and contact sheet) even if the table does not record it, or for another length")
    m.add_argument("--f16-pos", nargs=4, default=["-69890", "2070", "8352", "60"], metavar=("X", "Y", "Z", "DEG"),
                   help="where F16 stands and the heading it looks along")
    m.add_argument("--f16-seconds", type=float, default=30.0, help="length of F16; record longer and cut "
                   "the 30 s in which a person walks, when people stand for long")
    a = p.parse_args()
    VK_CONSOLE = a.console_vk
    if a.cmd != "finish":
        if not a.mo2:
            sys.exit("--mo2 <instance dir> is needed before the command")
        use_instance(a.mo2)
    if a.cmd == "start":
        if not a.profile:
            sys.exit("start needs --profile <profile>")
        cmd_start(a)
    elif a.cmd == "shot":
        g = Game()
        g.close()
        shot(a.out, exe="FalloutNV.exe", scale=0.5)
        print(a.out)
    elif a.cmd == "con":
        g = Game()
        g.console(a.commands)
        g.close()
    elif a.cmd == "raw":
        g = Game()
        for line in a.lines:
            print(line, "->", g.c(line))
        g.close()
    elif a.cmd == "finish":
        cmd_finish(a)
    elif a.cmd == "frames":
        cmd_frames(a)
    elif a.cmd == "move":
        cmd_move(a)
    else:
        cmd_take(a)


if __name__ == "__main__":
    main()
