"""Clips for the review video of port step S4 (docs/wildcard-port.md S4 item 7) in the FNV Wild Card copy.

    python tools/wc_s4_clips.py --mo2 <instance dir> <clip> <out dir> [--seconds N] [--open-s N]

PYTHONPATH must contain D:\\Projects\\universal-modder and this folder. The game runs the copy profile with
the handheld set and the Holo Panel (`HandHeldSupport=1`), a save is loaded, the player stands in the world
with the Pip-Boy closed. Each clip is one recording by tools/capture_clip.py rec (desktop duplication of the
game window), played by the steps below; the console steps of a clip are cut away in the edit.

clips (first person unless named):
  open      the device opened and closed twice, in the outfit on the player
  clock     the device held open for --open-s seconds, so that the minute drum rolls
  leather   Leather Armor (00020423) put on before the recording; the device opened and closed once
  forearms  third person with a free camera set up before (tfc); for Leather Armor, Vault 21 Jumpsuit, Metal
            Armor: put on by console, then still
  pa        T-45d (00014E13; Power Armor Training 00058FDF added before) by console, the Pip-Boy opened (the
            holo panel) and closed; Vault 21 Jumpsuit by console, the Pip-Boy opened (the device) and closed
  pa2       pa, then the T-45d's GetEquipped read, the T-45d unequipped by console, the Pip-Boy opened again
            (added 2026-11-27: in pa the jumpsuit by console left the T-45d equipped)
  light     the light: Tab held with the device closed (on), again (off)
  paA       way A (Holo Panel off): T-45d, the device opened in the gauntlet, the light on and off with reads,
            then the jumpsuit and the device again (added 2026-11-27)

Output in <out dir>: raw/<clip>.* (the recorder's files), <clip>.mp4 (60 fps, game audio),
<clip>-actions.txt (seconds from "recording started" for each step).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import fnv_drive as fd
from fnv_drive import Game, wait

HERE = Path(__file__).resolve().parent
VK_TAB = "0x09"
ARMOR = {"leather": "00020423", "vault21": "00104184", "metal": "0003307F", "t45d": "00014E13",
         "t45dh": "00014C08"}   # t45dh: ArmorPowerT45dHelmet (FalloutNV.esm, found by EDID 2026-11-27)
SECONDS = {"open": 22, "clock": 20, "leather": 14, "forearms": 32, "pa": 46, "pa2": 66, "light": 16, "paA": 85,
           "paH": 95}


class Clip:
    def __init__(self, a, name: str):
        self.a, self.name = a, name
        self.g = Game()
        self.lines: list[str] = []
        self.t0 = time.perf_counter()
        (a.out / "raw").mkdir(parents=True, exist_ok=True)
        self.base = str(a.out / "raw" / name)
        self.rec = None

    def note(self, text: str):
        self.lines.append(f"{time.perf_counter() - self.t0:7.2f}  {text}")
        print(self.lines[-1], flush=True)

    def start(self, seconds: float):
        self.rec = subprocess.Popen([sys.executable, str(HERE / "capture_clip.py"), "rec", self.base, str(seconds),
                                     "--exe", "FalloutNV.exe", "--wait", "10"],
                                    stdout=subprocess.PIPE, text=True, encoding="utf-8", creationflags=fd.NO_WINDOW)
        assert self.rec.stdout is not None
        for line in self.rec.stdout:
            print("rec:", line.rstrip(), flush=True)
            if line.startswith("recording started"):
                break
        else:
            sys.exit("recorder ended before it started")
        self.t0 = time.perf_counter()
        self.note("recording started")

    def tab(self, label: str, settle: float):
        self.g.key(VK_TAB, pause=0.1)
        self.note(f"Tab ({label})")
        wait(settle)

    def hold_tab(self, ms: int, label: str, settle: float):
        self.g.c(f"hold {VK_TAB} {ms}")
        self.note(f"Tab held {ms} ms ({label})")
        wait(settle)

    def wear(self, armor: str, settle: float):
        fid = ARMOR[armor]
        self.note(f"console: {armor} {fid}")
        self.g.console_checked([f"player.additem {fid} 1 1", f"player.equipitem {fid} 0 1"], wait_s=0.8)
        self.note(f"console closed ({armor} on)")
        wait(settle)

    def finish(self):
        self.note("script done")
        assert self.rec is not None and self.rec.stdout is not None
        for line in self.rec.stdout:
            print("rec:", line.rstrip(), flush=True)
        self.rec.wait()
        clip = self.a.out / f"{self.name}.mp4"
        fd.cmd_finish(argparse.Namespace(out_base=self.base, clip=str(clip)))
        head = [f"wc_s4_clips.py {self.name}, {time.strftime('%Y-%m-%d %H:%M:%S')}",
                "seconds from 'recording started', step:"]
        (self.a.out / f"{self.name}-actions.txt").write_text("\n".join(head + self.lines) + "\n", encoding="utf-8")
        self.g.close()


def clip_open(c: Clip):
    wait(1.5)
    for i in (1, 2):
        c.tab(f"open {i}", 4.5)
        c.tab(f"close {i}", 2.5)


def clip_clock(c: Clip):
    wait(1.5)
    c.tab("open", c.a.open_s)
    c.tab("close", 2.0)


def clip_leather(c: Clip):
    wait(1.5)
    c.tab("open", 5.0)
    c.tab("close", 2.5)


def clip_forearms(c: Clip):
    wait(3.0)
    c.wear("vault21", 3.0)
    c.wear("metal", 3.0)


def clip_pa(c: Clip):
    wait(1.0)
    c.wear("t45d", 2.5)
    c.tab("open, holo panel", 5.0)
    c.tab("close", 2.5)
    c.wear("vault21", 2.5)
    c.tab("open, device", 5.0)
    c.tab("close", 2.5)


def clip_pa2(c: Clip):
    """pa, then GetEquipped of the T-45d after the jumpsuit (logged), the Pip-Boy opened; then the T-45d
    unequipped by console and the Pip-Boy opened again."""
    clip_pa(c)
    c.note("console: getequipped t45d, unequip t45d")
    c.g.console_checked([f"player.getequipped {ARMOR['t45d']}", f"player.unequipitem {ARMOR['t45d']} 0 1",
                         f"player.getequipped {ARMOR['t45d']}"], wait_s=0.8)
    c.note("console closed (t45d unequipped)")
    wait(2.5)
    c.tab("open, device after unequip", 5.0)
    c.tab("close", 2.5)


def clip_light(c: Clip):
    wait(2.0)
    c.hold_tab(c.a.hold_ms, "light on", 4.0)
    c.hold_tab(c.a.hold_ms, "light off", 3.0)


def read_light(c: Clip, label: str):
    """TogglePipBoyLight with no argument prints the light's state; the game folder's ConsoleOut.txt keeps it."""
    c.note(f"console: TogglePipBoyLight ({label})")
    c.g.console_checked(["TogglePipBoyLight"], wait_s=0.8)
    c.note("console closed")
    wait(1.5)


def clip_paA(c: Clip):
    """Way A (Holo Panel off, fPipboy1stPersonFOV=47 in the copy's falloutcustom.ini, 2026-11-27): T-45d on,
    the device opened in the gauntlet and closed, the light held on and off with a read after each hold, then
    Vault 21 Jumpsuit on, GetEquipped of the T-45d read, the device opened and closed."""
    wait(1.0)
    c.wear("t45d", 2.5)
    c.tab("open in T-45d", 5.0)
    c.tab("close", 2.5)
    c.hold_tab(c.a.hold_ms, "light on in T-45d", 3.0)
    read_light(c, "after the first hold")
    c.hold_tab(c.a.hold_ms, "light off in T-45d", 3.0)
    read_light(c, "after the second hold")
    c.wear("vault21", 2.0)
    c.note("console: getequipped t45d")
    c.g.console_checked([f"player.getequipped {ARMOR['t45d']}"], wait_s=0.8)
    c.note("console closed")
    wait(1.5)
    c.tab("open, jumpsuit", 5.0)
    c.tab("close", 2.5)


def clip_paH(c: Clip):
    """The light with the power helmet (added 2026-11-27 at the user's question before S6): T-45d and its helmet
    on, the light held on and off with a read after each hold, then the device opened and closed."""
    wait(1.0)
    c.wear("t45d", 2.0)
    c.wear("t45dh", 2.5)
    c.note("console: getequipped helmet")
    c.g.console_checked([f"player.getequipped {ARMOR['t45dh']}"], wait_s=0.8)
    c.note("console closed")
    wait(1.5)
    c.hold_tab(c.a.hold_ms, "light on, T-45d with helmet", 3.0)
    read_light(c, "after the first hold")
    c.hold_tab(c.a.hold_ms, "light off, T-45d with helmet", 3.0)
    read_light(c, "after the second hold")
    c.tab("open, helmet on", 5.0)
    c.tab("close", 2.5)


CLIPS = {"open": clip_open, "clock": clip_clock, "leather": clip_leather, "forearms": clip_forearms,
         "pa": clip_pa, "pa2": clip_pa2, "light": clip_light, "paA": clip_paA, "paH": clip_paH}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--console-vk", default="0xA3", help="the list's console key (Right Ctrl)")
    p.add_argument("clip", choices=list(CLIPS))
    p.add_argument("out", type=Path)
    p.add_argument("--seconds", type=float, help="recording length (default per clip)")
    p.add_argument("--open-s", type=float, default=12.0, help="clock: seconds the device stays open")
    p.add_argument("--hold-ms", type=int, default=1200, help="light: how long Tab is held")
    a = p.parse_args()
    fd.VK_CONSOLE = a.console_vk
    fd.use_instance(a.mo2)
    c = Clip(a, a.clip)
    c.start(a.seconds or SECONDS[a.clip])
    CLIPS[a.clip](c)
    c.finish()


if __name__ == "__main__":
    main()
