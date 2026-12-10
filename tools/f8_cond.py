"""F8 measurement helper: set a condition by console, wait, record the sight CSV's time window.
usage: f8_cond.py <name> <settle_s> <hold_s> [console commands...]   (console must be closed at start)"""
import sys, time, json, csv, subprocess, os
from pathlib import Path
CSV = Path(r"C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\NVCombat_sight.csv")
OUT = Path(r"D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\f8\conditions.json")
SCR = Path(os.environ["F8_SCRATCH"]) / "conshot.py"
def last_t():
    with open(CSV, "rb") as f:
        f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 4000))
        lines = f.read().decode().splitlines()
    return float(lines[-1].split(",")[0])
name, settle, hold = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cmds = sys.argv[4:]
env = dict(os.environ); env.pop("SKIPOPEN", None)
if cmds:
    subprocess.run([sys.executable, str(SCR), "-", "close"] + cmds, env=env, check=True)
time.sleep(settle)
t0 = last_t(); time.sleep(hold); t1 = last_t()
d = json.loads(OUT.read_text()) if OUT.exists() else {}
d[name] = {"t0": t0, "t1": t1, "cmds": cmds}
OUT.write_text(json.dumps(d, indent=1))
print(name, t0, t1)
