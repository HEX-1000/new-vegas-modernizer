"""Look up every model and texture path of a plugin's records in an MO2 profile's files (D1, part 4, item 4).

Usage:
    python tools/d1_paths.py --mo2 <instance dir> --profile <name> --plugin <file.esp> --out <report.txt>
        [--provider-prefix "[NoDelete] MU Dragbody"]

Paths come from every record of the plugin: MODL, MOD2, MOD3, MOD4 (models, under meshes\\), ICON, MICO, ICO2,
MIC2 (textures, under textures\\) and a creature's NIFZ list (file names in the folder of its MODL). Each path is
looked up in the loose files of the profile's enabled mods, overwrite and the game's Data folder, and in the
BSAs the game loads: the INI's SArchiveList and the BSAs named after an active plugin ("X.bsa", "X - *.bsa").

For every model found as a loose file in a mod whose name starts with --provider-prefix, the texture paths of
its BSShaderTextureSet blocks are looked up too (a missing one shows purple in the game). Head models of HDPT
and RACE records (a file name with "head", not vacuus.nif) are also checked for the .egm beside them.

Reads files only. A missing model is a red triangle in the game.
"""
import argparse
import os
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bsa_names import bsa_names  # noqa: E402
from esp_records import active_plugins, edid, mod_order, records, subrecords, text  # noqa: E402
from nif_nodes import read_header  # noqa: E402

MODEL_FIELDS = {b"MODL", b"MOD2", b"MOD3", b"MOD4"}
TEXTURE_FIELDS = {b"ICON", b"MICO", b"ICO2", b"MIC2"}


def norm(path, top):
    p = path.replace("/", "\\").strip().strip("\\").lower()
    if p.startswith("data\\"):
        p = p[5:]
    if not p.startswith(top + "\\"):
        p = top + "\\" + p
    return p


def loose_index(mo2, profile):
    """lower relative path -> source name, the winner first (mods top-down, overwrite above all)."""
    index = {}
    roots = [("overwrite", Path(mo2) / "overwrite")]
    roots += [(m, Path(mo2) / "mods" / m) for m in mod_order(mo2, profile)]
    roots.append(("Data", Path(mo2) / "[NoDelete] Stock New Vegas" / "Data"))
    for name, root in roots:
        if not root.is_dir():
            continue
        for dirpath, _dirs, files in os.walk(root):
            rel = os.path.relpath(dirpath, root)
            rel = "" if rel == "." else rel.lower() + "\\"
            if not (rel.startswith("meshes\\") or rel.startswith("textures\\") or rel == ""):
                continue
            for f in files:
                index.setdefault(rel + f.lower(), name)
    return index


def loaded_bsas(mo2, profile, index):
    # The game's INI is not strict INI (free text at the end), so the one key is read by line.
    names = []
    ini = (Path(mo2) / "profiles" / profile / "fallout.ini").read_text("utf-8", "replace")
    for line in ini.splitlines():
        if line.lower().startswith("sarchivelist="):
            names = [n.strip().lower() for n in line.split("=", 1)[1].split(",") if n.strip()]
    stems = [Path(p).stem.lower() for p in active_plugins(mo2, profile)]
    found = []
    for rel, source in index.items():
        if "\\" in rel or not rel.endswith(".bsa"):
            continue
        stem = rel[:-4]
        if rel in names or any(stem == s or stem.startswith(s + " - ") for s in stems):
            found.append((rel, source))
    out = {}
    for rel, source in found:
        path = (Path(mo2) / "overwrite" if source == "overwrite" else
                Path(mo2) / "[NoDelete] Stock New Vegas" / "Data" if source == "Data" else
                Path(mo2) / "mods" / source) / rel
        try:
            for n in bsa_names(path):
                out.setdefault(n, rel)
        except ValueError as e:
            print(f"skipped {e}", file=sys.stderr)
    return out, [r for r, _ in found]


def plugin_paths(data):
    """Yield (record type, form ID, editor ID, field, path under meshes\\ or textures\\)."""
    for rtype, _flags, fid, body in records(data):
        if rtype in (b"TES4",):
            continue
        rt = rtype.decode()
        ed = edid(body)
        model = None
        for stype, value in subrecords(body):
            if stype in MODEL_FIELDS:
                p = text(value)
                if p:
                    if stype == b"MODL":
                        model = p
                    yield rt, fid, ed, stype.decode(), norm(p, "meshes")
            elif stype in TEXTURE_FIELDS:
                p = text(value)
                if p:
                    yield rt, fid, ed, stype.decode(), norm(p, "textures")
            elif stype == b"NIFZ" and rtype == b"CREA":
                folder = norm(model, "meshes").rsplit("\\", 1)[0] if model else "meshes"
                for n in value.split(b"\0"):
                    if n:
                        yield rt, fid, ed, "NIFZ", folder + "\\" + n.decode("cp1252").lower()


def nif_textures(path):
    buf = Path(path).read_bytes()
    h = read_header(buf)
    pos = h["data"]
    out, other = [], set()
    for i, size in enumerate(h["sizes"]):
        tname = h["types"][h["type_index"][i] & 0x7FFF]
        if tname == "BSShaderTextureSet":
            (n,) = struct.unpack_from("<i", buf, pos)
            q = pos + 4
            for _ in range(n):
                (ln,) = struct.unpack_from("<I", buf, q)
                q += 4
                t = buf[q:q + ln].decode("cp1252", "replace")
                q += ln
                if t:
                    out.append(t)
        elif tname in ("NiSourceTexture", "BSShaderNoLightingProperty"):
            other.add(tname)
        pos += size
    return out, other


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mo2", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--plugin", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--provider-prefix", default="[NoDelete] MU Dragbody")
    a = ap.parse_args()

    index = loose_index(a.mo2, a.profile)
    bsa, bsa_list = loaded_bsas(a.mo2, a.profile, index)
    data = Path(a.plugin).read_bytes()

    def where(p):
        if p in index:
            return index[p]
        if p in bsa:
            return "BSA " + bsa[p]
        return None

    rows = list(plugin_paths(data))
    missing, by_source, seen = [], Counter(), {}
    for rt, fid, ed, field, p in rows:
        w = where(p)
        seen.setdefault(p, w)
        if w is None:
            missing.append((rt, fid, ed, field, p))
        else:
            by_source["Dragbody" if w.startswith(a.provider_prefix) else
                      "BSA" if w.startswith("BSA ") else "other mod or Data"] += 1

    # .egm beside head-part models
    egm_missing = []
    for rt, fid, ed, field, p in rows:
        name = p.rsplit("\\", 1)[-1]
        if (rt in ("HDPT", "RACE") and name.endswith(".nif") and "head" in name and "vacuus" not in name
                and seen.get(p)):
            egm = p[:-4] + ".egm"
            if where(egm) is None:
                egm_missing.append((rt, fid, ed, p))

    # textures inside the provider's models
    tex_missing, unread, nifs_read = defaultdict(list), Counter(), 0
    for p, w in sorted(seen.items()):
        if not (w and w.startswith(a.provider_prefix) and p.endswith(".nif")):
            continue
        f = Path(a.mo2) / "mods" / w / p
        try:
            texs, other = nif_textures(f)
        except (SystemExit, Exception) as e:  # noqa: BLE001
            unread[f"{type(e).__name__}: {e}"[:80]] += 1
            continue
        nifs_read += 1
        for t in other:
            unread["has " + t] += 1
        for t in texs:
            tp = norm(t, "textures")
            if where(tp) is None:
                tex_missing[tp].append(p)

    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"Plugin {a.plugin}\nProfile {a.profile}; loaded BSAs: {len(bsa_list)}; loose paths indexed: "
                f"{len(index)}\n")
        f.write(f"Path fields read: {len(rows)} ({len(seen)} distinct); found: {dict(by_source)}; missing: "
                f"{len(missing)} ({len({m[4] for m in missing})} distinct)\n")
        kinds = Counter(m[0] + " " + m[3] for m in missing)
        f.write("Missing by record type and field: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) + "\n")
        f.write(f"Models of the provider read for textures: {nifs_read}; textures they name that are missing: "
                f"{len(tex_missing)}; not read: {dict(unread)}\n")
        f.write(f"Head-part models without an .egm beside them: {len(egm_missing)}\n\n")
        f.write("== Missing paths (record type, form ID, editor ID, field, path)\n")
        for rt, fid, ed, field, p in sorted(missing, key=lambda m: (m[0], m[3], m[4])):
            f.write(f"{rt}\t{fid:08X}\t{ed}\t{field}\t{p}\n")
        f.write("\n== Textures named in the provider's models that are missing (texture: models)\n")
        for tp, ms in sorted(tex_missing.items()):
            f.write(f"{tp}\t{len(ms)}\t{'; '.join(sorted(set(ms))[:4])}\n")
        f.write("\n== Head-part models without .egm\n")
        for rt, fid, ed, p in egm_missing:
            f.write(f"{rt}\t{fid:08X}\t{ed}\t{p}\n")
    print(open(a.out, encoding="utf-8").read().split("\n\n")[0])


if __name__ == "__main__":
    main()
