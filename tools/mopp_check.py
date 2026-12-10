r"""Check the MOPP trees of NIF collision against their packed triangle data, as FalloutNV.exe reads them.

    uv run tools/mopp_check.py bsa <out.csv> <archive.bsa>...   every .nif in v104 archives
    uv run tools/mopp_check.py nif <file.nif>...                loose files, one line each
    uv run tools/mopp_check.py mo2 <out.csv> <MO2 folder> <profile>
                                                every enabled mod of a profile: its archives and loose .nif files
                                                under meshes\; the csv's "mod" column says whose (the stock
                                                game's archives: the bsa command)

A MOPP tree's leaves name shape keys. For an hkPackedNiTriStripsShape the engine's triangle getter (0xCA3C40)
masks the key with 0xFFFFFF and returns 0 when it is not below the data's triangle count; the callers in the
tree query (0xD31110, 0xD312F0) and the ray query (0xDD1F30) read that 0 untested and the game crashes. So a key
at or above the count is a crash waiting for a query to reach that leaf.

The opcode table is the engine's own: the ray virtual machine at 0xDD1F30 (hkpMoppLongRayVirtualMachine) jumps
through a byte table at 0xDD2D70 and a handler table at 0xDD2CE4, read in the exe's image of 2026-11-25
(`docs/feature-plan.md`, F3, "Step 7, crash 1, read"). Each handler's length, branches and changes to the key
offset are coded below as that machine does them; a leaf ends its path.
"""
import csv
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nif_nodes import read_header  # noqa: E402

CHUNK_OPS = (0x0C, 0x70)


def mopp_keys(code):
    """Every shape key the tree can name, and the problems met on the way."""
    keys = set()
    problems = []
    stack = [(0, 0)]
    seen = set()
    n = len(code)

    def b(k):
        if k >= n:
            raise IndexError
        return code[k]

    while stack:
        i, off = stack.pop()
        try:
            while True:
                if (i, off) in seen:
                    break
                seen.add((i, off))
                c = b(i)
                if c == 0x00:                      # return
                    break
                if 0x01 <= c <= 0x04:              # rescale; the key offset unchanged
                    i += 4
                elif c == 0x05:                    # jump, 8 bit
                    i += 2 + b(i + 1)
                elif c == 0x06:                    # jump, 16 bit
                    i += 3 + (b(i + 1) << 8 | b(i + 2))
                elif c == 0x07:                    # jump, 24 bit
                    i += 4 + (b(i + 1) << 16 | b(i + 2) << 8 | b(i + 3))
                elif c == 0x09:                    # key offset += 8 bit
                    off += b(i + 1)
                    i += 2
                elif c == 0x0A:                    # key offset += 16 bit
                    off += b(i + 1) << 8 | b(i + 2)
                    i += 3
                elif c == 0x0B:                    # key offset = 32 bit
                    off = b(i + 1) << 24 | b(i + 2) << 16 | b(i + 3) << 8 | b(i + 4)
                    i += 5
                elif c in CHUNK_OPS:               # a jump into another chunk of a chunked tree
                    problems.append(f"chunk op {c:#04x} at {i}")
                    break
                elif c == 0x0D:
                    i += 5
                elif 0x10 <= c <= 0x1C:            # split: two planes, 8 bit jump to the second child
                    stack.append((i + 4 + b(i + 3), off))
                    i += 4
                elif 0x20 <= c <= 0x22:            # split: one plane, 8 bit jump to the second child
                    stack.append((i + 3 + b(i + 2), off))
                    i += 3
                elif 0x23 <= c <= 0x25:            # split: two 16 bit jumps
                    j1 = b(i + 3) << 8 | b(i + 4)
                    j2 = b(i + 5) << 8 | b(i + 6)
                    stack.append((i + 7 + j2, off))
                    i += 7 + j1
                elif 0x26 <= c <= 0x28:            # bounds on one axis, 8 bit
                    i += 3
                elif 0x29 <= c <= 0x2B:            # bounds on one axis, 24 bit
                    i += 7
                elif 0x30 <= c <= 0x4F:            # leaf
                    keys.add(off + c - 0x30)
                    break
                elif c == 0x50:
                    keys.add(off + b(i + 1))
                    break
                elif c == 0x51:
                    keys.add(off + (b(i + 1) << 8 | b(i + 2)))
                    break
                elif c == 0x52:
                    keys.add(off + (b(i + 1) << 16 | b(i + 2) << 8 | b(i + 3)))
                    break
                elif c == 0x53:
                    keys.add(off + (b(i + 1) << 24 | b(i + 2) << 16 | b(i + 3) << 8 | b(i + 4)))
                    break
                elif 0x60 <= c <= 0x63:            # primitive property, 8 bit
                    i += 2
                elif 0x64 <= c <= 0x67:            # primitive property, 16 bit
                    i += 3
                elif 0x68 <= c <= 0x6B:            # primitive property, 32 bit
                    i += 5
                else:                              # the engine asserts and does not move on
                    problems.append(f"bad opcode {c:#04x} at {i}")
                    break
        except IndexError:
            problems.append(f"ran off the end from {i}")
    return keys, problems


def packed_data(buf, p):
    ntri = struct.unpack_from("<I", buf, p)[0]
    q = p + 4
    max_vi = -1
    for k in range(ntri):
        a, b_, c = struct.unpack_from("<3H", buf, q + 8 * k)
        max_vi = max(max_vi, a, b_, c)
    q += 8 * ntri
    nvert = struct.unpack_from("<I", buf, q)[0]
    return ntri, nvert, max_vi


def mopp_block(buf, p, size):
    shape_ref = struct.unpack_from("<i", buf, p)[0]
    msize = struct.unpack_from("<I", buf, p + 20)[0]
    start = p + 40
    if start + msize != p + size:
        start += 1  # the build type byte
    if start + msize != p + size:
        raise ValueError("MOPP size does not fit its block")
    return shape_ref, buf[start:start + msize]


def check_nif(buf):
    """One dict per MOPP tree in the file."""
    h = read_header(buf)
    pos = h["data"]
    blocks = []
    for k, size in enumerate(h["sizes"]):
        blocks.append((h["types"][h["type_index"][k] & 0x7FFF], pos, size))
        pos += size
    out = []
    for t, p, size in blocks:
        if t != "bhkMoppBvTreeShape":
            continue
        shape_ref, code = mopp_block(buf, p, size)
        row = dict(shape="", ntri="", nvert="", max_vi="", keys=0, max_key="", over=0, over_list="",
                   missing="", problems="")
        if not 0 <= shape_ref < len(blocks):
            row["problems"] = f"shape ref {shape_ref}"
            out.append(row)
            continue
        st, sp, ssize = blocks[shape_ref]
        row["shape"] = st
        keys, problems = mopp_keys(code)
        row["keys"] = len(keys)
        row["max_key"] = max(keys) if keys else -1
        if st == "bhkPackedNiTriStripsShape":
            data_ref = struct.unpack_from("<i", buf, sp + ssize - 4)[0]
            if 0 <= data_ref < len(blocks) and blocks[data_ref][0] == "hkPackedNiTriStripsData":
                ntri, nvert, max_vi = packed_data(buf, blocks[data_ref][1])
                masked = {k & 0xFFFFFF for k in keys}
                over = sorted(k for k in masked if k >= ntri)
                row.update(ntri=ntri, nvert=nvert, max_vi=max_vi, over=len(over),
                           over_list=" ".join(map(str, over[:12])), missing=ntri - len(masked & set(range(ntri))))
                if max_vi >= nvert:
                    problems.append(f"vertex index {max_vi} of {nvert}")
            else:
                problems.append(f"data ref {data_ref}")
        row["problems"] = "; ".join(problems)
        out.append(row)
    return out


def bsa_nifs(path):
    """(name, bytes) for every .nif in a v104 archive."""
    with open(path, "rb") as f:
        head = f.read(36)
        if head[:4] != b"BSA\0":
            raise ValueError(f"not a BSA: {path}")
        version, offset, flags, nfold, nfile, _lf, lfn, _ff = struct.unpack_from("<8I", head, 4)
        if version not in (103, 104):
            raise ValueError(f"BSA version {version}: {path}")
        if version == 103:
            flags &= ~0x100  # no name before the data in Oblivion's format
        f.seek(offset)
        counts = [struct.unpack("<QII", f.read(16))[1] for _ in range(nfold)]
        recs = []
        for c in counts:
            folder = ""
            if flags & 1:
                n = f.read(1)[0]
                folder = f.read(n).rstrip(b"\0").decode("cp1252")
            for _ in range(c):
                _h, size, off = struct.unpack("<QII", f.read(16))
                recs.append([folder, size, off, ""])
        names = f.read(lfn).split(b"\0")
        for r, nm in zip(recs, names):
            r[3] = nm.decode("cp1252")
        recs.sort(key=lambda r: r[2])
        for folder, size, off, name in recs:
            full = (folder + "\\" + name).lower()
            if not full.endswith(".nif"):
                continue
            compressed = bool(flags & 4) ^ bool(size & 0x40000000)
            size &= 0x3FFFFFFF
            f.seek(off)
            if flags & 0x100:
                k = f.read(1)[0]
                f.read(k)
                size -= k + 1
            data = f.read(size)
            if compressed:
                data = zlib.decompress(data[4:])
            yield full, data


FIELDS = ["mod", "archive", "path", "tree", "shape", "ntri", "nvert", "max_vi", "keys", "max_key", "over",
          "over_list", "missing", "problems"]


class Sink:
    def __init__(self, out_csv):
        self.fo = open(out_csv, "w", newline="", encoding="utf-8")
        self.w = csv.DictWriter(self.fo, FIELDS)
        self.w.writeheader()
        self.totals = dict(nifs=0, trees=0, packed=0, over=0, problems=0, errors=0)

    def add(self, mod, archive, name, data):
        self.totals["nifs"] += 1
        if b"bhkMoppBvTreeShape" not in data:
            return
        try:
            rows = check_nif(data)
        except Exception as e:  # noqa: BLE001
            self.totals["errors"] += 1
            self.w.writerow(dict(mod=mod, archive=archive, path=name, problems=f"parse error: {e}"))
            return
        for t, row in enumerate(rows):
            self.totals["trees"] += 1
            self.totals["packed"] += row["shape"] == "bhkPackedNiTriStripsShape"
            self.totals["over"] += bool(row["over"])
            self.totals["problems"] += bool(row["problems"])
            self.w.writerow(dict(row, mod=mod, archive=archive, path=name, tree=t))

    def close(self):
        self.fo.close()
        print(" ".join(f"{k} {v}" for k, v in self.totals.items()))


def scan_archive(sink, mod, a):
    n = 0
    try:
        for name, data in bsa_nifs(a):
            n += 1
            sink.add(mod, Path(a).name, name, data)
    except ValueError as e:
        print(f"skipped {a}: {e}", flush=True)
    return n


def cmd_bsa(out_csv, archives):
    sink = Sink(out_csv)
    for a in archives:
        print(f"{Path(a).name}: {scan_archive(sink, '', a)} nifs", flush=True)
    sink.close()


def enabled_mods(mo2, profile):
    """Enabled mods, lowest priority first (modlist.txt lists the highest first)."""
    lines = (Path(mo2) / "profiles" / profile / "modlist.txt").read_text(encoding="utf-8").splitlines()
    return [ln[1:] for ln in reversed(lines) if ln.startswith("+")]


def cmd_mo2(out_csv, mo2, profile):
    sink = Sink(out_csv)
    mods = enabled_mods(mo2, profile)
    for mod in mods:
        root = Path(mo2) / "mods" / mod
        if not root.is_dir():
            continue
        n_bsa = n_loose = 0
        for a in sorted(root.glob("*.bsa")):
            n_bsa += scan_archive(sink, mod, a)
        meshes = root / "meshes"
        if meshes.is_dir():
            for p in meshes.rglob("*.nif"):
                n_loose += 1
                sink.add(mod, "", str(p.relative_to(root)).lower(), p.read_bytes())
        if n_bsa or n_loose:
            print(f"{mod}: {n_bsa} in archives, {n_loose} loose", flush=True)
    sink.close()


def main():
    args = sys.argv[1:]
    if len(args) >= 3 and args[0] == "bsa":
        cmd_bsa(args[1], args[2:])
    elif len(args) == 4 and args[0] == "mo2":
        cmd_mo2(*args[1:])
    elif len(args) >= 2 and args[0] == "nif":
        for p in args[1:]:
            print(p, check_nif(Path(p).read_bytes()))
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
