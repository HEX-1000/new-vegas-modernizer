"""Release check of plugin/release/NVCombat.ini (docs/release-plan.md, step 1).

    python tools/release_ini_check.py <the copy's NVCombat.ini>

Reads the release INI and the INI the user played with by the rules of the plugin's reader (plugin/src/config.h,
cfg::Ini: ';' and '#' start a comment, names without case, at most 384 keys, lines of at most 255 characters,
values of at most 191). Prints:
- every key of the release INI that the plugin does not read (an unknown key), and the reader's limits it breaks;
- every key whose value differs from the copy's, or that only one of the two files has.
The keys that decision 3 of the plan turns off (OFF_KEYS), the keys the copy leaves to the code's start value
(START_VALUES) and the camera values the author has set since (OWN_CAMERA) are allowed; any other difference is printed as UNEXPECTED. Exit code 0 when there is no unknown key, no limit
broken and no UNEXPECTED line.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "plugin" / "release" / "NVCombat.ini"
SRC = ROOT / "plugin" / "src"

# Differences the plan allows. START_VALUES: the copy has no line, so the game ran with the code's start value; the
# release INI writes that value (read in plugin/src/camera_math.h DynCfg, move_math.h TurnCfg, config.h Settings).
START_VALUES = {
    ("dynamic", "fdrawnside"): "6", ("dynamic", "fdrawnheight"): "-3", ("dynamic", "fdrawndistance"): "-15",
    ("dynamic", "fdrawnfov"): "0", ("dynamic", "fdrawntime"): "0.6",
    ("dynamic", "fsneakside"): "4", ("dynamic", "fsneakheight"): "0", ("dynamic", "fsneakdistance"): "-15",
    ("dynamic", "fsneakfov"): "0", ("dynamic", "fsneaktime"): "0.6",
    ("dynamic", "fsprintside"): "0", ("dynamic", "fsprintheight"): "-2", ("dynamic", "fsprinttime"): "0.8",
    ("dynamic", "fsprintfrom"): "1.05", ("dynamic", "fsprintfull"): "1.30",
    ("dynamic", "ftrailbackward"): "6", ("dynamic", "ftrailside"): "6", ("dynamic", "ftrailtime"): "0.25",
    ("dynamic", "ftrailmaxside"): "10", ("dynamic", "ftrailmaxin"): "10",
    ("turn", "fturntaurun"): "0.29", ("turn", "fturntaustand"): "0.14", ("turn", "faimturntime"): "0.1",
    ("turn", "fpivotangle"): "135", ("turn", "fattackhold"): "1.0", ("turn", "istates"): "1", ("turn", "bstick"): "1",
    ("squad", "fnoticecooldown"): "20", ("squad", "snoticetext"): "They are moving to flank you.",
    # version 41 (plugin/src/f10_math.h, EscapeCfg): the copy has no line; 0.41.0's play check ran with these
    ("f10", "iescapestay"): "1", ("f10", "fcornernear"): "1000",
    # versions 42 to 50 (plugin/src/tactics_math.h Cfg, rival_math.h Cfg): needs-on has no line; both long plays ran with these
    ("tactics", "fmeleerush"): "1200", ("tactics", "fmeleeview"): "50", ("tactics", "fmeleelookaway"): "2",
    ("tactics", "fmeleeholdtime"): "40", ("tactics", "fmeleejoin"): "3000", ("tactics", "fmeleefirecover"): "2000",
    ("tactics", "fmeleecovermax"): "1500", ("tactics", "fholdsighttime"): "3", ("tactics", "fgroundmax"): "1500",
    ("tactics", "igroundsources"): "7", ("tactics", "igroundrays"): "24", ("tactics", "fgroundhead"): "75",
    ("tactics", "fhoprest"): "4", ("tactics", "fhopmax"): "900", ("tactics", "fhopgain"): "250",
    ("tactics", "fsidegain"): "15", ("tactics", "fwaitnear"): "2500", ("tactics", "fshortgun"): "1024",
    ("tactics", "flonggun"): "1500", ("tactics", "fhighmin"): "150", ("tactics", "fhighwalk"): "1500",
    ("tactics", "froletime"): "25", ("tactics", "frangeclose"): "2", ("tactics", "frangefire"): "4",
    ("rival", "iescortsfaction1"): "4", ("rival", "iescortsfaction2"): "5", ("rival", "iescortsfaction3"): "5",
}
# Decision 3: switches on in the copy that the release turns off, as (section, key): release value. Empty until
# 0.41.0. 0.50.0 (docs/feature-plan.md, F13, "After the second long play, decided", item 6): bHighGround, which found no
# place in two plays, and the logs, which needs-on keeps on.
OFF_KEYS = {("tactics", "bhighground"): "0", **{(s, "blog"): "0" for s in ("squad", "f10", "sight", "rival", "tactics")}}

# 0.51.0 (docs/player-presets-camera-health.md, Part 2, "Not to be touched"): the author's own camera and aim framing of
# 2026-12-28 and 29 are not the release's. (section, key): the release value, which stays 0.50.0's.
OWN_CAMERA = {
    ("camera", "frestfov"): "81", ("camera", "frestside"): "55", ("camera", "frestheight"): "-22",
    ("camera", "frestdistance"): "100",
    ("aim", "fside"): "38", ("aim", "fheight"): "-10", ("aim", "fheightpistol"): "-15", ("aim", "fheightrifle"): "-10",
    ("aim", "fsneakheightpistol"): "-15", ("aim", "fsneakheightrifle"): "-15",
    ("aim", "fzoompistol"): "1.823", ("aim", "fzoomrifle"): "2.320",
    ("dynamic", "fstrength"): "2", ("dynamic", "fdrawnside"): "6", ("dynamic", "fdrawnheight"): "-3",
    ("dynamic", "fdrawndistance"): "-15", ("dynamic", "fsneakside"): "4", ("dynamic", "fsneakdistance"): "-15",
}


def parse(path: Path):
    """Entries in file order as the plugin's reader keeps them, plus the reader's limits broken."""
    entries, problems = [], []
    section = ""
    for number, raw in enumerate(path.read_bytes().decode("utf-8").split("\n"), 1):
        if len(raw.rstrip("\r")) > 255:
            problems.append(f"line {number} is longer than 255 characters")
        line = re.split(r"[;#]", raw, maxsplit=1)[0].strip(" \t\r")
        if line.startswith("["):
            if "]" in line:
                section = line[1:line.index("]")].strip(" \t\r")
            continue
        if "=" not in line:
            continue
        key, value = (part.strip(" \t\r") for part in line.split("=", 1))
        if not key or not value:
            continue
        if len(value) > 191:
            problems.append(f"line {number}: the value of {key} is longer than 191 characters")
        entries.append((section.lower(), key.lower(), value))
    if len(entries) > 384:
        problems.append(f"{len(entries)} keys; the reader keeps 384")
    return entries, problems


def known_keys():
    """Every (section, key) the plugin's Load reads, from plugin/src/config.h and the key tables it loops over."""
    text = (SRC / "config.h").read_text(encoding="utf-8")
    keys = {(s.lower(), k.lower()) for s, k in re.findall(r'ini\.(?:Float|Bool|Int|Text)\("(\w+)", "(\w+)"', text)}
    load = text[text.index("inline Settings Load"):]
    for name in re.findall(r'"(f(?:Drawn|Sneak|Sprint)\w+)"', load):
        keys.add(("dynamic", name.lower()))
    for name in re.findall(r'"(fConf\d)"', load):
        keys.add(("f10", name.lower()))
    for name in re.findall(r'"(iEscorts(?:Faction)?\d)"', load):
        keys.add(("rival", name.lower()))
    rumble = (SRC / "rumble_math.h").read_text(encoding="utf-8")
    found = re.search(r"kKeys\[kKinds\] = \{([^}]*)\}", rumble)
    if not found:
        raise SystemExit("rumble_math.h: kKeys not found")
    block = found.group(1)
    for name in re.findall(r'"(\w+)"', block):
        keys.add(("rumble", name.lower()))
    return keys


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    copy_path = Path(sys.argv[1])
    release, problems = parse(RELEASE)
    copy, _ = parse(copy_path)
    known = known_keys()
    failures = 0
    for p in problems:
        print("LIMIT", p)
        failures += 1
    seen = {}
    for sec, key, value in release:
        if (sec, key) in seen:
            print(f"DUPLICATE [{sec}] {key}: the reader takes the first, {seen[(sec, key)]}")
            failures += 1
            continue
        seen[(sec, key)] = value
        if (sec, key) not in known:
            print(f"UNKNOWN [{sec}] {key} = {value}")
            failures += 1
    copied = {}
    for sec, key, value in copy:
        copied.setdefault((sec, key), value)
    print(f"release INI: {len(release)} keys, {len(known)} keys known to the plugin; the copy's INI: {len(copied)} keys")
    for k in sorted(set(seen) | set(copied)):
        r, c = seen.get(k), copied.get(k)
        if r is not None and c is not None and float_or_text(r) == float_or_text(c):
            continue
        name = f"[{k[0]}] {k[1]}: release {r if r is not None else '(no line)'}, copy {c if c is not None else '(no line)'}"
        if k in OFF_KEYS and r == OFF_KEYS[k] and c is not None:
            print("off (decision 3)    ", name)
        elif k in OWN_CAMERA and r == OWN_CAMERA[k] and c is not None:
            print("author's own camera ", name)
        elif c is None and k in START_VALUES and r == START_VALUES[k]:
            print("start value         ", name)
        else:
            print("UNEXPECTED          ", name)
            failures += 1
    print("release_ini_check:", "FAILED" if failures else "passed", f"({failures} problems)")
    return 1 if failures else 0


def float_or_text(v):
    try:
        return float(v)
    except ValueError:
        return v


if __name__ == "__main__":
    sys.exit(main())
