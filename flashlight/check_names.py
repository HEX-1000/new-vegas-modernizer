"""MU Flashlight: every word of the two script files is a declared variable, a keyword, a function of the base
game listed here, or a command name found in one of the installed script extender DLLs; and no declared variable
has the name of such a command.

    python flashlight/check_names.py "C:\\Modlists\\FNV Wild Card\\mods"

It does not compile anything: the game's own compiler is the only one. It catches a misspelled or missing
function before a game session does, and prints which DLL has each name. Pattern: aim-assist/check_names.py.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
FILES = [HERE / "mod/NVSE/user_defined_functions/MUFlashlight/frame.txt",
         HERE / "mod/NVSE/plugins/scripts/gr_MUFlashlight.txt"]
DLLS = {"xNVSE": "[INI] New Vegas Script Extender (xNVSE)/Root/nvse_1_4.dll",
        "JIP LN": "JIP LN NVSE Plugin/nvse/plugins/jip_nvse.dll",
        "JohnnyGuitar": "[INI] JohnnyGuitar NVSE/NVSE/Plugins/johnnyguitar.dll"}
KEYWORDS = {"begin", "end", "function", "if", "elseif", "else", "endif", "while", "loop", "continue", "return",
            "int", "float", "ref", "array_var", "player", "playerref"}
# the base game's own script functions used here (not in any extender DLL)
VANILLA = {"menumode", "getsecondspassed"}


def main():
    mods = Path(sys.argv[1])
    names = {}
    for label, rel in DLLS.items():
        data = (mods / rel).read_bytes()
        for m in re.finditer(rb"[A-Za-z_][A-Za-z0-9_]{1,40}", data):
            names.setdefault(m.group().decode().lower(), label)
    bad = 0
    for path in FILES:
        text = path.read_text(encoding="utf-8")
        code = "\n".join(line.split(";")[0] for line in text.splitlines())
        code = re.sub(r'"[^"]*"', '""', code)
        declared = {m.group(2).lower() for m in re.finditer(r"^\s*(int|float|ref|array_var)\s+(\w+)", code, re.M)}
        words = sorted({w for w in re.findall(r"[A-Za-z_]\w*", code)}, key=str.lower)
        used = {}
        for w in words:
            lw = w.lower()
            if lw in KEYWORDS or lw in declared:
                continue
            if lw in VANILLA:
                used[w] = "base game"
            elif lw in names:
                used[w] = names[lw]
            else:
                used[w] = None
                bad += 1
        print(path.name)
        for w, src in used.items():
            print(f"  {w:38s} {src or 'NOT FOUND'}")
        clash = sorted(d for d in declared if d in names or d in VANILLA)
        if clash:
            print("  variables named like a command:", ", ".join(clash))
            bad += len(clash)
        dup = [d for d in declared if len(re.findall(rf"^\s*(?:int|float|ref|array_var)\s+{d}\b", code, re.M | re.I)) > 1]
        if dup:
            print("  declared twice:", ", ".join(dup))
            bad += len(dup)
        opens = len(re.findall(r"^\s*if\b", code, re.M | re.I))
        closes = len(re.findall(r"^\s*endif\b", code, re.M | re.I))
        print(f"  if {opens} / endif {closes}")
        if opens != closes:
            bad += 1
    print("names and blocks: " + ("all found" if bad == 0 else f"{bad} problem(s)"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
