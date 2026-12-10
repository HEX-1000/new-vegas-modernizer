r"""Stub test of tools/wc_f5.py: every command it gives the light lane, run against a small simulation instead of
the game. No game, no window, no recording.

    python tools/test_wc_f5.py [--keep]

PYTHONPATH is set here (this folder and D:\Projects\universal-modder, which fnv_drive imports).

The simulation writes a frame log as NVCombat does (60 rows a second, flushed every 0.5 s, `t` = QueryPerformanceCounter
seconds since its own start, a fixed offset from perf_counter) and answers the driver's keys, mouse and console lines:
W, A, S, D move the player at 300 units/s along the view (the body turns to the travel at once, as M3 at rest); a
wall stands 1500 units south of the start; Q does nothing alone (Auto Move has no key in the copy since 2026-12-05)
unless `auto_on_q` is set, then it toggles Auto Move unless the right mouse button is held (B42 takes Q and E while
aiming); W and Q held with the weapon out run the quest script's timer (lines 151 to 222): PosX at 0.28 to 0.32 s,
PosX2 at 0.64 to 0.72 s, and with the position unchanged the cover, which moves fOverShoulderPosX by 4 a frame
toward -40 (with `idle_fails` the keys 30, 32, 257 and 33 are disabled and no cover starts; with `keys_seen` off,
as with a pad connected, nothing runs); S in cover leaves it (line 239) and the setting goes to 40; a left click with
the peek key held in cover fires (ammo falls unless god mode is on); C in cover crouches; first person with the aim
held leans by 5.9 degrees on Q and -5.9 on E; F, R and `tgm` toggle. The console answers in ConsoleOut's form, as
read in step 6's console files: "<cmd>" then "<cmd> >> <value>", "Spike is not restrained", " is not sneaking",
"GetController >> 0", "Mod Index: 2A", and ShowQuestVars' "<name> = <value>" lines.

What is checked: the answers' parsing; the pad gate (GetController 1: ref and cover end before any key); prep (god
on, kit up to its counts, carry weight raised, weapon drawn, third person, the start spot marked); the clock's
offset against the simulation's (within 30 ms); ref0 and ref1 (each run's heading within 10 degrees of travel, the
rest values, the roll of Q and E, Q alone under 5 units); covers at the wall with --peek --slide (Auto Move on Q
here, found and stopped after leaving), --crouch --lean, and --first (in cover, 3 rounds fired with god off and god
on again after, the slide moves the player, the leave by S, back to first person); the three no-cover lines (the
script did not see the keys; the entry reached and the keys enabled again; a pad connected after the gate) and the
line for compared values; report.md.
"""
import argparse
import json
import math
import shutil
import sys
import tempfile
import threading
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), r"D:\Projects\universal-modder"]


class FakeRec:
    """wc_p3_v16.Rec without capture_clip: notes only; finish records whether the script outran the length."""
    overruns: list[str] = []

    def __init__(self, out, name, seconds):
        self.name, self.seconds, self.t0 = name, seconds, time.perf_counter()
        self.lines, self.marks = [], {}
        print(f"[stub] recording {name}, {seconds:.0f} s", flush=True)

    def note(self, text, mark=None):
        t = time.perf_counter() - self.t0
        self.lines.append(f"{t:7.3f}  {text}")
        if mark:
            self.marks[mark] = t
        print(self.lines[-1], flush=True)

    def finish(self, meta):
        took = time.perf_counter() - self.t0
        print(f"[stub] {self.name}: script {took:.1f} s of a {self.seconds:.0f} s recording", flush=True)
        if took > self.seconds:
            FakeRec.overruns.append(f"{self.name}: {took:.1f} s > {self.seconds:.0f} s")


fake_rec = types.ModuleType("wc_p3_v16")
fake_rec.Rec = FakeRec
sys.modules["wc_p3_v16"] = fake_rec

import fnv_drive as fd  # noqa: E402
import wc_f5  # noqa: E402

COLS = (["frame", "t", "third", "weapon_out", "have_cam"] + [f"r{i}" for i in range(9)]
        + ["out_x", "out_y", "out_z", "pos_x", "pos_y", "pos_z", "heading", "mv_in", "gs_pos_x", "gs_pos_z",
           "cam_side", "cam_height", "cam_dist", "fov_out", "dyn_sneak"])
VK = {"0x57": "W", "0x41": "A", "0x53": "S", "0x44": "D", "0x51": "Q", "0x45": "E", "0x43": "C", "0x46": "F",
      "0x52": "R", "0xA4": "ALT", "0xA2": "LCTRL", "0xA3": "CONSOLE"}
SPEED, WALL_Y, DEG_PER_COUNT = 300.0, -1500.0, 0.1375


class Sim:
    def __init__(self, d: Path):
        self.log, self.plog, self.cout = d / "NVCombat_frames.csv", d / "NVCombat.log", d / "ConsoleOut.txt"
        self.log.write_text(",".join(COLS) + "\n", encoding="utf-8")
        self.plog.write_text("[    0.000] NVCombat version 33\n", encoding="utf-8")
        self.base = time.perf_counter() - 7.25   # t = perf_counter - base: the offset the clock must find
        self.lock = threading.Lock()
        self.keys: set[str] = set()
        self.mouse: set[str] = set()
        self.x, self.y, self.z, self.yaw, self.heading = 0.0, 0.0, 100.0, 180.0, 180.0
        self.third, self.drawn, self.cover, self.crouch, self.auto, self.god = True, False, False, False, False, False
        self.was_first = False
        self.gs_x, self.gs_target = 0.0, None
        self.timer, self.p1, self.s_hold = 0.0, None, 0.0
        self.roll = 0.0
        self.items = {"00004241": 120, "000E3778": 0, "0008ED03": 0, "0008ED0B": 0, "0008ECF5": 0, "0007EA24": 0,
                      "00004240": 0, "00015169": 3}
        self.carry, self.weight = 200.0, 195.0
        self.auto_on_q, self.keys_seen, self.idle_fails = False, True, False
        self.pad_answers: list[int] = []   # GetController's answers in turn; 0 when empty
        self.qv = {"PosX": 0.0, "PosY": 0.0, "PosX2": 0.0, "check": 0.0, "check1": 0.0}
        self.disabled: set[int] = set()
        self.enabled: list[int] = []
        self.frame, self.buf, self.stop = 0, [], False
        self.th = threading.Thread(target=self.loop, daemon=True)
        self.th.start()

    # -- the world
    def loop(self):
        last = time.perf_counter()
        flush = last
        while not self.stop:
            time.sleep(1 / 60)
            now = time.perf_counter()
            with self.lock:
                self.step(now - last)
                self.buf.append(self.row(now))
            last = now
            if now - flush >= 0.5:
                with open(self.log, "a", encoding="utf-8") as fh:
                    fh.write("".join(self.buf))
                self.buf, flush = [], now

    def step(self, dt: float):
        k = self.keys
        if self.cover:
            if "A" in k:
                self.x -= 80 * dt
            if "D" in k:
                self.x += 80 * dt
            self.s_hold = self.s_hold + dt if "S" in k else 0.0
            if self.s_hold >= 0.15:
                self.cover, self.crouch, self.gs_target = False, False, 40.0
                if self.was_first:
                    self.third, self.was_first = False, False
        else:
            f = (1 if ("W" in k or self.auto) else 0) - (1 if "S" in k else 0)
            s = (1 if "D" in k else 0) - (1 if "A" in k else 0)
            if f or s:
                tr = (self.yaw + math.degrees(math.atan2(s, f))) % 360
                nx = self.x + math.sin(math.radians(tr)) * SPEED * dt
                ny = max(WALL_Y, self.y + math.cos(math.radians(tr)) * SPEED * dt)
                self.x, self.y, self.heading = nx, ny, tr
            if "W" in k and "Q" in k and self.drawn and self.keys_seen:
                self.timer += dt
                if 0.28 <= self.timer <= 0.32 and self.p1 is None:
                    self.p1 = (self.x, self.y)
                    self.qv["PosX"] = self.x
                if 0.64 <= self.timer <= 0.72:
                    self.qv["PosX2"] = self.x
                if 0.64 <= self.timer <= 0.72 and self.p1 and math.hypot(self.x - self.p1[0], self.y - self.p1[1]) < 0.01:
                    self.qv["check"] = self.qv["check1"] = 1.0
                    if self.idle_fails:
                        self.disabled.update((30, 32, 257, 33))
                    else:
                        self.cover, self.gs_target, self.heading = True, -40.0, self.yaw
                        if not self.third:
                            self.third, self.was_first = True, True
                if self.timer >= 0.73:
                    self.timer, self.p1 = 0.0, None
            else:
                self.timer, self.p1 = 0.0, None
        if self.gs_target is not None and self.gs_x != self.gs_target:
            self.gs_x += max(-4.0, min(4.0, self.gs_target - self.gs_x))
        self.roll = 0.0
        if not self.third and "RMB" in self.mouse:
            self.roll = 5.9 if "Q" in k else (-5.9 if "E" in k else 0.0)

    def row(self, now: float) -> str:
        self.frame += 1
        y, r = math.radians(self.yaw), math.radians(self.roll)
        rot = [math.cos(y), math.sin(y), 0.0, -math.sin(y), math.cos(y), 0.0, math.sin(r), 0.0, 1.0]
        if self.third:
            side = self.gs_x + 20
            ox = self.x - 150 * math.sin(y) + side * math.cos(y)
            oy = self.y - 150 * math.cos(y) - side * math.sin(y)
        else:
            ox, oy = self.x, self.y
        fwd = "W" in self.keys or self.auto
        v = [self.frame, f"{now - self.base:.4f}", int(self.third), int(self.drawn), 1] + [f"{c:.5f}" for c in rot] \
            + [f"{ox:.2f}", f"{oy:.2f}", f"{self.z + 120:.2f}", f"{self.x:.2f}", f"{self.y:.2f}", f"{self.z:.2f}",
               f"{math.radians(self.heading):.5f}", hex(1 if fwd else 0), f"{self.gs_x:.1f}", "0.0", "55.0", "-22.0",
               "110.0", "90.0", int(self.crouch)]
        return ",".join(str(c) for c in v) + "\n"

    # -- input
    def press(self, name: str, down: bool):
        with self.lock:
            if down:
                if name in self.keys:
                    return
                self.keys.add(name)
                if name == "Q" and "RMB" not in self.mouse and self.auto_on_q:
                    self.auto = not self.auto   # whether S ends Auto Move in the game is not read; here it does not
                elif name == "F":
                    self.third = not self.third
                elif name == "R":
                    self.drawn = not self.drawn
                elif name == "C" and self.cover:
                    self.crouch = not self.crouch
            else:
                self.keys.discard(name)

    def click(self, button: str, down: bool):
        with self.lock:
            if down:
                self.mouse.add(button)
                if button == "LMB" and self.cover and ("ALT" in self.keys or "RMB" in self.mouse) and not self.god:
                    self.items["0008ED03"] -= 1
            else:
                self.mouse.discard(button)

    # -- console
    def console(self, out, name, g, cmds, label):
        lines = []
        for c in cmds:
            lines.append(f"[00:00:00] {c}")
            ans = self.answer(c)
            for a in ([ans] if isinstance(ans, str) else ans or []):
                lines.append(f"[00:00:00] {a}")
        with open(out / f"{name}-console.txt", "a", encoding="utf-8") as fh:
            fh.write(f"== {label}\n" + "\n".join(lines) + "\n")
        return lines

    def answer(self, c: str):
        p = c.split()
        low = c.lower()
        with self.lock:
            if low == "tgm":
                self.god = not self.god
                return f"God Mode {'enabled' if self.god else 'disabled'}."
            if low.startswith("player.getitemcount"):
                return f"{c} >> {self.items.get(p[1], 0):.2f}"
            if low.startswith("player.additem"):
                self.items[p[1]] = self.items.get(p[1], 0) + int(p[2])
                self.weight += 0.5
                return None
            if low == "player.getav carryweight":
                return f"{c} >> {self.carry:.2f}"
            if low == "player.getav inventoryweight":
                return f"{c} >> {self.weight:.2f}"
            if low.startswith("player.modav carryweight"):
                self.carry += float(p[2])
                return None
            if low == "player.getrestrained":
                return "Spike is not restrained"
            if low == "player.issneaking":
                return " is sneaking" if self.crouch else " is not sneaking"
            if low == "getcontroller":
                return f"GetController >> {self.pad_answers.pop(0) if self.pad_answers else 0}"
            if low == 'getmodindex "takecovermod.esp"':
                return "Mod Index: 2A"
            if low.startswith("setvariable "):
                if p[3].upper() == "2A000ADD":
                    self.qv[p[1].strip('"')] = float(p[2])
                return None
            if low == "showquestvars 2a000add":
                return [f"{n} = {v:0.4f}" for n, v in self.qv.items()]
            if low.startswith("enablekey "):
                self.disabled.discard(int(p[1]))
                self.enabled.append(int(p[1]))
                return None
            vals = {"player.isidleplaying": int(self.cover), "player.getpos x": self.x, "player.getpos y": self.y,
                    "player.getpos z": self.z, "player.getangle z": self.heading}
            if low in vals:
                return f"{c} >> {vals[low]:.2f}"
            if low.startswith("player.setpos"):
                setattr(self, p[1].lower(), float(p[2]))
                return None
            if low.startswith("player.setangle z"):
                self.heading = float(p[2])
                return None
        return None


class FakeGame:
    def __init__(self, sim: Sim):
        self.sim = sim
        self.d = types.SimpleNamespace(focus=lambda: True)
        self.sent = 0   # keys, buttons and turns sent to the game (the console's own keys are not counted)

    def c(self, line: str) -> str:
        self.sent += 1
        p = line.split()
        if p[0] == "key":
            self.sim.press(VK[p[1]], p[2] == "down")
        elif p[0] == "mdown":
            self.sim.click("RMB" if p[-1] == "right" else "LMB", True)
        elif p[0] == "mup":
            self.sim.click("RMB" if p[-1] == "right" else "LMB", False)
        else:
            raise AssertionError(f"unexpected driver line {line!r}")
        return "ok"

    def key(self, vk: str, pause=0.12):
        self.sent += 1
        self.sim.press(VK[vk], True)
        time.sleep(pause)
        self.sim.press(VK[vk], False)

    def change_keys(self, release, press):
        self.sent += 1
        for k in release:
            self.sim.press(VK[k], False)
        for k in press:
            self.sim.press(VK[k], True)

    def turn(self, dx, dy, seconds):
        self.sent += 1
        time.sleep(seconds)
        with self.sim.lock:
            self.sim.yaw = (self.sim.yaw + dx * DEG_PER_COUNT) % 360

    def console(self, cmds):
        for c in cmds:
            if c == "load F3Lab":
                def later():
                    time.sleep(1.5)
                    with open(self.sim.plog, "a", encoding="utf-8") as fh:
                        fh.write("[   10.000] a load: state reset\n")
                threading.Thread(target=later, daemon=True).start()
            else:
                self.sim.answer(c)

    def close(self):
        pass


def check(cond: bool, text: str, fails: list[str]):
    print(("PASS " if cond else "FAIL ") + text, flush=True)
    if not cond:
        fails.append(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true", help="keep the temporary folder")
    a = ap.parse_args()
    d = Path(tempfile.mkdtemp(prefix="wc_f5_stub_"))
    sim = Sim(d)
    fd.FRAME_LOG, fd.PLUGIN_LOG, fd.GAME_DIR = sim.log, sim.plog, d
    wc_f5.console = sim.console
    fd.shot = lambda path, exe=None, scale=1.0: Path(path).write_bytes(b"")
    g = FakeGame(sim)
    out = d / "out"
    ns = argparse.Namespace
    fails: list[str] = []
    time.sleep(1.5)
    t0 = time.perf_counter()

    # the answers as step 6's console files show them (wall1-console.txt), and the forms they stand for
    cmds = ["player.IsIdlePlaying", "player.GetRestrained", "player.IsSneaking", "GetController",
            'GetModIndex "TakeCoverMod.esp"', "ShowQuestVars 2A000ADD", "a.GetRestrained", "a.IsSneaking"]
    lines = ["[03:00:11.0823] player.IsIdlePlaying", "[03:00:11.0825] Is Idle Playing >> 0.00",
             "[03:00:12.0974] player.GetRestrained", "[03:00:12.0976] Spike is not restrained",
             "[03:00:14.0125] player.IsSneaking", "[03:00:14.0127]  is not sneaking",
             "[1] GetController", "[1] GetController >> 1", '[1] GetModIndex "TakeCoverMod.esp"', "[1] Mod Index: 2A",
             "[1] ShowQuestVars 2A000ADD", "[1] PosX = -32719.6000", "[1] 3 check = 1.00", "[1] check1 = 0",
             "[1] a.GetRestrained", "[1] Spike is restrained", "[1] a.IsSneaking", "[1] Spike is sneaking"]
    v = wc_f5.values(lines, cmds)
    want = {"player.IsIdlePlaying": 0.0, "player.GetRestrained": 0.0, "player.IsSneaking": 0.0, "GetController": 1.0,
            'GetModIndex "TakeCoverMod.esp"': 42.0, "ShowQuestVars 2A000ADD:posx": -32719.6,
            "ShowQuestVars 2A000ADD:check": 1.0, "ShowQuestVars 2A000ADD:check1": 0.0, "a.GetRestrained": 1.0,
            "a.IsSneaking": 1.0}
    check(all(v.get(k) == w for k, w in want.items()), f"answers parsed: {v}", fails)

    # the three lines and the rest, by the values alone
    C = wc_f5.CTRL
    nl = wc_f5.no_cover_line
    check(nl({C: 1.0, "PosX2": 0.0, "GetPosX": 100.0}, None) == "pad connected", "line: pad connected", fails)
    check(nl({C: 0.0, "PosX2": 0.0, "GetPosX": 100.0}, None) == "the script did not see the keys",
          "line: the script did not see the keys", fails)
    check(nl({C: 0.0, "PosX2": 102.0, "GetPosX": 100.0}, None) == "the entry was reached, the idle did not play",
          "line: the entry was reached", fails)
    check(nl({C: 0.0, "PosX2": 50.0, "GetPosX": 100.0}, {"PosX2": 50.0}) == "the script did not see the keys"
          and nl({C: 0.0, "PosX2": 99.0, "GetPosX": 100.0}, {"PosX2": 50.0}).startswith("the entry was reached")
          and nl({C: 0.0, "PosX2": 100.0, "GetPosX": 100.0}, {"PosX2": 100.0}).startswith("unknown")
          and nl({C: None, "PosX2": 0.0, "GetPosX": 100.0}, None).startswith("unknown"),
          "lines with the values before the push compared, and the unknown ones", fails)
    check(wc_f5.q_alone_verdict(485.2) == "Auto Move still on Q" and wc_f5.q_alone_verdict(0.4).startswith("ok")
          and wc_f5.q_alone_verdict(20.0).startswith("NOT"), "Q alone's verdicts", fails)

    # the pad gate: GetController 1 ends ref and cover before any key
    common = dict(kind="wall", peek=False, slide=False, crouch=False, lean=False, first=False, peek_key="alt",
                  push=1.6, tries=2, approach=6.0, keep_god=False)
    for label, fn, args in (("ref", wc_f5.cmd_ref, ns(out=out, name="padref")),
                            ("cover", wc_f5.cmd_cover, ns(out=out, name="padcover", **common))):
        sim.pad_answers = [1]
        sent0, msg = g.sent, ""
        try:
            fn(g, args)
        except SystemExit as e:
            msg = str(e)
        check(msg.startswith("a pad is connected") and g.sent == sent0,
              f"pad gate, {label}: ended before any key ({msg!r}, {g.sent - sent0} sent)", fails)
    for p in out.glob("pad*"):
        p.unlink()

    wc_f5.cmd_prep(g, ns(out=out))
    prep = json.loads((out / "prep.json").read_text(encoding="utf-8"))
    check(prep["tgm"] is True and sim.god, "prep: god mode on", fails)
    check(all((prep["kit"][lb] or 0) >= want for lb, _, want in wc_f5.KIT), f"prep: kit {prep['kit']}", fails)
    check(prep.get("carry_added", 0) > 0 and sim.carry > sim.weight + 10, "prep: carry weight raised", fails)
    check(prep["drawn"] and prep["third"], "prep: drawn, third person", fails)
    check("start" in json.loads((out / "spots.json").read_text(encoding="utf-8")), "prep: start spot marked", fails)

    c = wc_f5.Clock()
    off = c.sync()
    check(abs(off - sim.base) < 0.03, f"clock offset {off:.4f} against {sim.base:.4f}", fails)

    wc_f5.cmd_ref(g, ns(out=out, name="ref0"))
    r0 = json.loads((out / "ref0.json").read_text(encoding="utf-8"))
    for k in "WSAD":
        m = r0["runs"][k]["heading_vs_travel_median"]
        check(m is not None and m <= 10 and r0["runs"][k]["rows"] > 10, f"ref0 run {k}: {r0['runs'][k]}", fails)
    check(abs(r0["runs"]["S"]["travel_vs_view"]) > 170, "ref0: S travels against the view", fails)
    check(abs(r0["roll"]["Q"] - 5.9) < 0.2 and abs(r0["roll"]["E"] + 5.9) < 0.2 and abs(r0["roll"]["aim"]) < 0.2,
          f"ref0 roll {r0['roll']}", fails)
    am = r0["auto_move"]
    check(am["travel_2s"] < 5 and r0["q_alone"].startswith("ok") and am["travel_after_second_Q"] < 5,
          f"ref0 Q alone {am}, {r0['q_alone']}", fails)
    check(r0["rest"]["gs_x"] == 0.0 and r0["rest"]["off_back"] == 150.0 and r0["rest"]["off_side"] == 20.0,
          f"ref0 rest {r0['rest']}", fails)

    sim.auto_on_q = True   # as before 2026-12-05: the check after leaving must still find Auto Move
    wc_f5.cmd_cover(g, ns(out=out, name="wall1", **dict(common, peek=True, slide=True)))
    sim.auto_on_q = False
    w1 = json.loads((out / "wall1.json").read_text(encoding="utf-8"))
    an = w1["analysis"]
    check(w1["covered"] and len(w1["pushes"]) == 1, "wall1: in cover after one push", fails)
    check(w1["quest"] == "2A000ADD" and w1["set_variable_took"] is True, "wall1: quest found, SetVariable took",
          fails)
    check(w1["pushes"][0]["reads"]["GetRestrained"] == 0.0 and w1["pushes"][0]["reads"]["IsSneaking"] == 0.0
          and w1["pushes"][0]["reads"]["PosX2"] not in (None, 0.0), f"wall1: reads {w1['pushes'][0]['reads']}",
          fails)
    check(w1["pushes"][0]["approach"]["blocked"], "wall1: approach blocked at the wall", fails)
    check(an["push"]["to_camera_move"] is not None and 0.6 <= an["push"]["to_camera_move"] <= 1.6,
          f"wall1: camera moves {an['push']['to_camera_move']} s after Q", fails)
    check(an["in_cover"]["gs_x"] == -40.0, f"wall1: fOverShoulderPosX in cover {an['in_cover']['gs_x']}", fails)
    check(w1["ammo_before"] - w1["ammo_after"] == 3, f"wall1: rounds {w1['ammo_before']} -> {w1['ammo_after']}",
          fails)
    check(w1.get("god_back_on") is True and sim.god, "wall1: god mode on again after the peek", fails)
    check(an["slideA"]["moved"] > 60 and an["slideD"]["moved"] > 60, f"wall1: slide {an['slideA']}, {an['slideD']}",
          fails)
    check(w1["leave_tries"] == 1 and w1["reads_after_S"]["IsIdlePlaying"] == 0, "wall1: left by S", fails)
    check(w1["auto_move_after"] and w1["auto_move_after_Q"] is False,
          f"wall1: Auto Move after leaving found and stopped (drift {w1['drift_1s']})", fails)
    check(an["camera_after_vs_before"]["gs_x"] == 40.0, "wall1: the camera's setting differs after leaving", fails)

    wc_f5.cmd_cover(g, ns(out=out, name="wall2", **dict(common, crouch=True, lean=True)))
    w2 = json.loads((out / "wall2.json").read_text(encoding="utf-8"))
    check(w2["covered"] and w2["reads_crouch"]["IsSneaking"] == 1 and w2["reads_crouch2"]["IsSneaking"] == 0,
          "wall2: crouch and back", fails)
    check("leanQ" in w2["analysis"] and "leanE" in w2["analysis"], "wall2: lean read", fails)
    check(w2["auto_move_after"] is False or w2.get("auto_move_after_Q") is False, "wall2: no Auto Move left", fails)

    wc_f5.cmd_cover(g, ns(out=out, name="wallfp", **dict(common, first=True)))
    wf = json.loads((out / "wallfp.json").read_text(encoding="utf-8"))
    check(wf["covered"] and wf["third_after"] == "0" and "1" in wf["analysis"]["third_seen"],
          f"wallfp: third person in cover, first after ({wf['third_after']})", fails)

    # the three no-cover lines from the driver's own reads (one push each)
    one = dict(common, tries=1)
    sim.keys_seen = False
    wc_f5.cmd_cover(g, ns(out=out, name="nokeys", **one))
    sim.keys_seen = True
    nk = json.loads((out / "nokeys.json").read_text(encoding="utf-8"))
    check(not nk["covered"] and nk["pushes"][0].get("no_cover") == "the script did not see the keys"
          and "the script did not see the keys" in (out / "nokeys-summary.txt").read_text(encoding="utf-8"),
          f"nokeys: {nk['pushes'][0].get('no_cover')}", fails)
    sim.idle_fails = True
    wc_f5.cmd_cover(g, ns(out=out, name="noidle", **one))
    sim.idle_fails = False
    ni = json.loads((out / "noidle.json").read_text(encoding="utf-8"))
    check(not ni["covered"] and ni["pushes"][0].get("no_cover") == "the entry was reached, the idle did not play"
          and not sim.disabled and sim.enabled[-4:] == [30, 32, 257, 33],
          f"noidle: {ni['pushes'][0].get('no_cover')}, disabled {sim.disabled}, enabled {sim.enabled}", fails)
    sim.pad_answers, sim.keys_seen = [0, 1], False   # the gate 0, the reads after the push 1
    wc_f5.cmd_cover(g, ns(out=out, name="padlate", **one))
    sim.keys_seen = True
    pl = json.loads((out / "padlate.json").read_text(encoding="utf-8"))
    check(not pl["covered"] and pl["pushes"][0].get("no_cover") == "pad connected",
          f"padlate: {pl['pushes'][0].get('no_cover')}", fails)

    wc_f5.cmd_back(g, ns(out=out, spot="start"))
    check(abs(sim.y) < 1 and abs(sim.x) < 1, f"back to start ({sim.x:.1f}, {sim.y:.1f})", fails)
    wc_f5.cmd_ref(g, ns(out=out, name="ref1"))
    wc_f5.cmd_report(ns(out=out))
    rep = (out / "report.md").read_text(encoding="utf-8")
    check("| ref0 |" in rep and "| ref1 |" in rep and "| wall1 |" in rep and "| wallfp |" in rep, "report rows",
          fails)
    check("- gs_x: 0.0 -> 40.0" in rep, "report: ref1 shows the camera setting left at 40 by the mod", fails)
    check(not FakeRec.overruns, f"recordings long enough: {FakeRec.overruns}", fails)
    sim.stop = True
    print(f"\n{len(fails)} failed; {time.perf_counter() - t0:.0f} s; folder {d}", flush=True)
    if not a.keep and not fails:
        shutil.rmtree(d, ignore_errors=True)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
