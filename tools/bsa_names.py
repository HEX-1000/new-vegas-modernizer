"""List the file paths inside a Fallout 3 / New Vegas BSA archive (version 104).

Usage:
    python tools/bsa_names.py <archive.bsa> [text a path must contain]

Reads the archive's header, folder records and name block only; no file data. As a module: bsa_names(path)
returns the paths in lower case with backslashes, each starting with its data folder (meshes, textures and so
on). A plugin's record names a model or texture without that first folder.
"""
import struct
import sys


def bsa_names(path):
    out = []
    with open(path, "rb") as f:
        head = f.read(36)
        if head[:4] != b"BSA\0":
            raise ValueError("not a BSA: %s" % path)
        version, offset, _flags, folders, _files, _lfolders, lfiles, _fflags = struct.unpack_from("<8I", head, 4)
        if version != 104:
            raise ValueError("BSA version %d, not 104: %s" % (version, path))
        f.seek(offset)
        counts = [struct.unpack("<QII", f.read(16))[1] for _ in range(folders)]
        names = []
        for count in counts:
            n = f.read(1)[0]
            names.append(f.read(n)[:-1].decode("cp1252", "replace").lower())
            f.seek(16 * count, 1)
        blob = f.read(lfiles).split(b"\0")
        i = 0
        for name, count in zip(names, counts):
            for _ in range(count):
                out.append(name + "\\" + blob[i].decode("cp1252", "replace").lower())
                i += 1
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    want = sys.argv[2].lower() if len(sys.argv) > 2 else ""
    for name in bsa_names(sys.argv[1]):
        if want in name:
            print(name)


if __name__ == "__main__":
    main()
