"""Dump every script source a profile loads into one folder tree, for searching.

Usage:
    python tools/script_dump.py <mo2 instance> <folder with modlist.txt and plugins.txt> <out dir>

    <out dir>/esp/<plugin>/<EditorID>.txt   the SCTX text of every SCPT record of every active plugin
    <out dir>/txt/<mod>/nvse/...            script runner texts (nvse/plugins/scripts, nvse/user_defined_functions)

A plugin is taken from the highest enabled mod that holds it (modlist.txt, top line wins), else from the stock
game's Data folder. A script runner text is the winner of its relative path. Reads only; needs no packages.
Written 2026-12-13 by the heavy lane for the read of start A2's movement lock (docs/modern-into-needs-on.md, D17);
no stub test. The trial profile of that day gave 239 plugins, 6,302 plugin scripts and 342 texts.
"""
import sys
from pathlib import Path

if len(sys.argv) != 4:
    sys.exit(__doc__)
inst, lists, out = map(Path, sys.argv[1:4])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_scripts as es

mods = [l[1:].strip() for l in (lists / "modlist.txt").read_text("utf-8", "replace").splitlines()
        if l.startswith("+")]
plugins = [l.strip().lstrip("*") for l in (lists / "plugins.txt").read_text("utf-8", "replace").splitlines()
           if l.strip() and not l.startswith("#")]
stock = inst / "[NoDelete] Stock New Vegas" / "Data"

# index of root files per mod (lower-case name -> path), top of modlist wins
root_index = {}
text_index = {}
for m in mods:
    d = inst / "mods" / m
    if not d.is_dir():
        continue
    for f in d.iterdir():
        if f.is_file() and f.suffix.lower() in (".esp", ".esm"):
            root_index.setdefault(f.name.lower(), f)
    for sub in d.iterdir():
        if sub.is_dir() and sub.name.lower() == "nvse":
            for f in sub.rglob("*.txt"):
                rel = f.relative_to(d).as_posix().lower()
                if "/scripts/" in rel or "user_defined_functions" in rel:
                    text_index.setdefault(rel, (m, f))

out.mkdir(parents=True, exist_ok=True)
n_scripts = 0
missing = []
for p in plugins:
    f = root_index.get(p.lower()) or (stock / p if (stock / p).is_file() else None)
    if f is None:
        missing.append(p)
        continue
    data = f.read_bytes()
    pdir = out / "esp" / p
    for rtype, _fl, form_id, body in es.records(data):
        if rtype != b"SCPT":
            continue
        edid, source = "", ""
        for stype, sdata in es.subrecords(body):
            if stype == b"EDID":
                edid = es.text(sdata)
            elif stype == b"SCTX":
                source = sdata.decode("cp1252", "replace")
        if not source:
            continue
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / f"{edid or f'{form_id:08X}'}.txt").write_text(source, encoding="utf-8", newline="\n")
        n_scripts += 1
n_text = 0
for rel, (m, f) in text_index.items():
    safe = m.replace("/", "_")
    dst = out / "txt" / safe / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(f.read_bytes())
    n_text += 1
print(f"{len(plugins)} active plugins, {len(missing)} not found: {missing[:10]}")
print(f"{n_scripts} plugin scripts, {n_text} script runner texts written to {out}")
