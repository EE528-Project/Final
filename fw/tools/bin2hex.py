#!/usr/bin/env python3
"""Raw binary -> hex image for the BIOS loader / $readmemh: one 32-bit
little-endian word per line, 8 lowercase hex digits (P03 format).

    python3 bin2hex.py prog.bin prog.hex
"""
import sys

def main():
    src, dst = sys.argv[1], sys.argv[2]
    b = open(src, "rb").read()
    b += b"\0" * ((-len(b)) % 4)
    with open(dst, "w") as f:
        for i in range(0, len(b), 4):
            f.write("%08x\n" % int.from_bytes(b[i:i + 4], "little"))
    print(f"{dst}: {len(b) // 4} words ({len(b)} bytes)")

if __name__ == "__main__":
    main()
