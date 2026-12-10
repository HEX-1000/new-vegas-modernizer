"""Print the 32-bit words at virtual addresses of a PE file on disk.

    python tools/pe_u32.py <file> <va> [<va> ...]

FalloutNV.exe's code is encrypted on disk, its `.rdata` is not: a vtable entry read here is the game's
own, also where the memory image (tools/fnv_mem.py) shows a mod's function in that entry.
"""
import struct
import sys


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    d = open(sys.argv[1], "rb").read()
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    optsz = struct.unpack_from("<H", d, pe + 20)[0]
    opt = pe + 24
    base = struct.unpack_from("<I", d, opt + 28)[0]
    secs = []
    for i in range(nsec):
        o = opt + optsz + 40 * i
        name = d[o:o + 8].rstrip(b"\0").decode(errors="replace")
        vsz, va, rsz, raw = struct.unpack_from("<IIII", d, o + 8)
        secs.append((name, va, vsz, raw, rsz))
    print("base %08X" % base)
    for a in sys.argv[2:]:
        va = int(a, 16)
        rva = va - base
        for name, sva, vsz, raw, rsz in secs:
            if sva <= rva < sva + rsz:
                print("%08X (%s) = %08X" % (va, name, struct.unpack_from("<I", d, raw + rva - sva)[0]))
                break
        else:
            print("%08X: not in the file" % va)
    return 0


if __name__ == "__main__":
    sys.exit(main())
