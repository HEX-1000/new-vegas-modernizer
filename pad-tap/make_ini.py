"""MU Pad Tap: build the mod's two INI copies from the list's own files, changing only the named values.

    python pad-tap/make_ini.py "C:\\Modlists\\FNV Wild Card\\mods"

The sources are two files of the Fallout 4 Controller Scheme, which is never edited. Every other byte of a
source is kept, so the copy can be compared with it line by line. The script stops if a source is not the
file that was read for the design (SHA-256) or if a value is not the one the design expects.
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SCHEME = "[O] [INI] Fallout 4 Controller Scheme"
JOBS = [
    {
        "src": f"{SCHEME}/config/Dynamic_Controller_Mod.ini",
        "sha256": "9df5ff7d5422242a93cbaa44fb624a7854cc9babe630bdb34284007dda3529e8",
        "dst": "mod/Config/Dynamic_Controller_Mod.ini",
        # key, the scheme's value, ours
        "changes": [
            ("Button_Timer", "10", "13"),   # frames of a held button before it counts as a hold
            ("bRB", "1", "2"),              # RB let go before that: 1 taps a control, 2 taps a key
            ("bRBk", "62", "100"),          # the key: 100 is F13, on no keyboard and bound to nothing here
            ("dRB", "1", "0"),              # 0: the same RB with the weapon holstered (1 made it the grab)
        ],
    },
    {
        "src": f"{SCHEME}/NVSE/Plugins/Controller Support.ini",
        "sha256": "add22259d6a1d82e6fdd57206215fe7cb1b0f52317a7996275e841245c5d7be6",
        "dst": "mod/NVSE/plugins/Controller Support.ini",
        "changes": [
            ("SHIFT_RIGHT_SHOULDER", "47", "0"),   # LB+RB no longer presses V: RB alone is bullet time now
            ("SHIFT_DPAD_UP", "0", "44"),          # LB+D-pad up holds Z: Realtime Weapon Modding System's menu
            ("SHIFT_DPAD_DOWN", "0", "37"),        # LB+D-pad down presses K: B42 FireMode's fire mode key
        ],
    },
]


def main():
    mods = Path(sys.argv[1])
    for job in JOBS:
        data = (mods / job["src"]).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != job["sha256"]:
            sys.exit(f"{job['src']}: SHA-256 {digest}, not the file read for the design")
        for key, old, new in job["changes"]:
            pattern = re.compile(rb"^(" + re.escape(key.encode()) + rb"[ \t]*=[ \t]*)" + re.escape(old.encode())
                                 + rb"([ \t]*\r?)$", re.M)
            data, count = pattern.subn(lambda m: m.group(1) + new.encode() + m.group(2), data)
            if count != 1:
                sys.exit(f"{job['src']}: {key}={old} found {count} times, expected 1")
        out = HERE / job["dst"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        print(f"{job['dst']}: {len(job['changes'])} value(s) changed, {len(data)} bytes, "
              f"SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
