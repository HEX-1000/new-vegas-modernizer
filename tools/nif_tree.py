"""Print the node tree of a FO3/FNV NIF (parent -> children), compactly.

Usage: python tools/nif_tree.py <file.nif> [--path NAME]...
Without --path: every named node as "depth name". With --path: the chain of
parents of each named node.
"""
import struct
import sys

from nif_nodes import read_header, AV_TYPES  # noqa: E402

NODE_TYPES = AV_TYPES - {"NiTriStrips", "NiTriShape", "NiBSBoneLODController"}


def tree(buf):
    h = read_header(buf)
    pos = h["data"]
    names, children, types = {}, {}, {}
    for i, size in enumerate(h["sizes"]):
        tname = h["types"][h["type_index"][i] & 0x7FFF]
        types[i] = tname
        if tname in AV_TYPES:
            p = pos
            name_idx, num_extra = struct.unpack_from("<iI", buf, p)
            p += 8 + 4 * num_extra + 4 + 4 + 52
            (num_props,) = struct.unpack_from("<I", buf, p)
            p += 4 + 4 * num_props + 4
            names[i] = h["strings"][name_idx] if 0 <= name_idx < len(h["strings"]) else ""
            if tname in NODE_TYPES:
                (n,) = struct.unpack_from("<I", buf, p)
                children[i] = [c for c in struct.unpack_from(f"<{n}i", buf, p + 4) if c >= 0]
        pos += size
    return names, children, types


def main():
    args = sys.argv[1:]
    paths = []
    while "--path" in args:
        k = args.index("--path")
        paths.append(args[k + 1])
        del args[k:k + 2]
    with open(args[0], "rb") as f:
        buf = f.read()
    names, children, types = tree(buf)
    parent = {}
    for p, cs in children.items():
        for c in cs:
            parent[c] = p
    if paths:
        for want in paths:
            hits = [i for i, n in names.items() if n == want]
            if not hits:
                print(f"{want}: not in the file")
            for i in hits:
                chain = []
                while i is not None:
                    chain.append(names.get(i) or types[i])
                    i = parent.get(i)
                print(" < ".join(chain))
        return
    roots = [i for i in names if i not in parent]

    def walk(i, d):
        print(f"{d} {names[i] or types[i]}")
        for c in children.get(i, []):
            if c in names:
                walk(c, d + 1)

    for r in roots:
        walk(r, 0)


if __name__ == "__main__":
    main()
