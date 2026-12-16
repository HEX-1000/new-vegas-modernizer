r"""MU Probe: every word of the probe's script files is a declared variable, a keyword, a known reference or value
name, or a name found in the game's exe or in one of the installed script extender DLLs; and every variable carries
the MUPR prefix (short names made a function fail to compile without a message in this project before).

    python fixes/modern-settings/check_probe.py ["C:\Modlists\FNV Wild Card"]

Written 2026-12-13 for docs/modern-into-needs-on.md, Part 1b, in the manner of aim-assist/check_names.py, with the
game's exe added (the base game's command names, actor value names and axis letters are in its string table). It
does not compile anything: only the game does. A name found here can still take other arguments than the file gives.
Exit code 0 all found, 1 a problem.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE = HERE / "probe"
# the refresh of D26 (Part 1k item 3): built only with build.py --refresh, checked here as well
PROBE_REFRESH = HERE / "probe_refresh"
SOURCES = {"game": r"[NoDelete] Stock New Vegas\FalloutNV.exe",
           "xNVSE": r"mods\[INI] New Vegas Script Extender (xNVSE)\Root\nvse_1_4.dll",
           "JIP LN": r"mods\JIP LN NVSE Plugin\nvse\plugins\jip_nvse.dll"}
KEYWORDS = {"begin", "end", "function", "if", "elseif", "else", "endif", "while", "loop", "return", "int", "float",
            "ref", "player"}
# references by editor ID: PlayerRef is the game's; Goo1 is a persistent reference of FalloutNV.esm that B42 Recoil,
# B42 Inject and Quick Select keep their aux variables on (their script texts use it by this name)
REFS = {"playerref", "goo1"}
# quest variables by quest editor ID: JVS is JAM's sprint quest (JustAssortedMods.esp, script JVSScript, which
# declares iSprint); read only by trace_jvs.txt, which is compiled on its own (Part 1d)
QUEST_VARS = {"jvs", "isprint"}
# console commands xNVSE 6.3.10 makes script commands under "con_" at run time (CommandTable.cpp,
# ImportConsoleCommand), so the name is in no file; fact 69
CON_IMPORTS = {"con_loadgame"}
PREFIX = re.compile(r"^[ifr]MUPR[A-Z]")


def names(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for label, rel in SOURCES.items():
        data = (root / rel).read_bytes()
        for m in re.finditer(rb"[A-Za-z_][A-Za-z0-9_]{0,60}", data):
            out.setdefault(m.group().decode().lower(), label)
    return out


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Modlists\FNV Wild Card")
    known = names(root)
    bad = 0
    for path in sorted(PROBE.rglob("*.txt")) + sorted(PROBE_REFRESH.rglob("*.txt")):
        text = path.read_text(encoding="ascii")
        code = "\n".join(line.split(";")[0] for line in text.splitlines())
        code = re.sub(r'"[^"]*"', '""', code)
        declared = [m.group(2) for m in re.finditer(r"^\s*(int|float|ref)\s+(\w+)", code, re.M)]
        declared += re.findall(r"\{\s*(?:int|float|ref)\s+(\w+)\s*\}", code)
        low = {d.lower() for d in declared}
        print(path.relative_to(HERE))
        for d in declared:
            if not PREFIX.match(d):
                print(f"  variable without the MUPR prefix: {d}")
                bad += 1
        dup = sorted({d for d in low if [x.lower() for x in declared].count(d) > 1})
        if dup:
            print(f"  declared twice: {', '.join(dup)}")
            bad += len(dup)
        words = sorted({w for w in re.findall(r"[A-Za-z_]\w*", code)}, key=str.lower)
        for w in words:
            lw = w.lower()
            if lw in KEYWORDS or lw in low:
                continue
            src = "reference" if lw in REFS else "quest variable" if lw in QUEST_VARS else \
                "xNVSE con_ import" if lw in CON_IMPORTS else known.get(lw)
            if lw.startswith(("imupr", "fmupr", "rmupr")) and lw not in low:
                src = None
            print(f"  {w:34s} {src or 'NOT FOUND'}")
            bad += src is None
        blocks = {k: len(re.findall(rf"^\s*{k}\b", code, re.M | re.I)) for k in ("if", "endif", "while", "loop")}
        print(f"  if {blocks['if']} / endif {blocks['endif']}, while {blocks['while']} / loop {blocks['loop']}")
        if blocks["if"] != blocks["endif"] or blocks["while"] != blocks["loop"]:
            bad += 1
    print("names, prefixes and blocks: " + ("all found" if bad == 0 else f"{bad} problem(s)"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
