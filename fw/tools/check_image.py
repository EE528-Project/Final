#!/usr/bin/env python3
"""Check a firmware ELF for code the P03 core cannot run correctly.

  1. no divide / remainder (the core has no divider) and no FPU instruction
     (this firmware never needs one): div, divu, rem, remu, OP-FP, FLW/FSW, FMA
     and no mulh / mulhsu / mulhu: the P03 core returns a wrong upper half
     (measured 2026-11-13: 143, 285, 355 wrong of 381 operand pairs; mul is
     right).  gcc emits them for 64-bit products and for division by a constant.
  2. no "multiply shadow": a branch / jal / jalr at address A whose word at A+4
     the core decodes as a multiply, with the opcode ignored (see
     fix_mul_shadow.py):  bits[31:25] = 0000001 and bits[14:12] in {000, 001}.
     A+4 may be the first word of the next function or of .rodata: the core
     decodes it in the shadow of the jump either way.

usage: check_image.py prog.elf      (exit 1 on any finding)
"""
import struct
import sys

SHF_ALLOC, SHF_EXECINSTR = 0x2, 0x4
SHT_PROGBITS = 1


def sections(data):
    if data[:4] != b"\x7fELF" or data[4] != 1:
        sys.exit("not an ELF32 file")
    e_shoff, = struct.unpack_from("<I", data, 0x20)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x2E)
    secs = []
    for i in range(e_shnum):
        name, typ, flags, addr, off, size = struct.unpack_from("<IIIIII", data, e_shoff + i * e_shentsize)
        secs.append(dict(name=name, type=typ, flags=flags, addr=addr, off=off, size=size))
    stroff = secs[e_shstrndx]["off"]
    for s in secs:
        end = data.index(b"\0", stroff + s["name"])
        s["name"] = data[stroff + s["name"]:end].decode()
    return secs


def hazard_next(w):
    # measured on the core: any opcode (mul, addi, beq/bne, lb/lh, sb/sh, jalr,
    # lui/auipc ...) with these bits drops a taken jump in front of it
    return (w >> 25) == 1 and ((w >> 12) & 7) in (0, 1)


def bad_insn(w):
    op, f3, f7 = w & 0x7F, (w >> 12) & 7, w >> 25
    if op == 0x33 and f7 == 1 and f3 >= 4:
        return "div/rem"
    if op == 0x33 and f7 == 1 and f3 in (1, 2, 3):
        return "mulh/mulhsu/mulhu"
    if op in (0x53, 0x07, 0x27, 0x43, 0x47, 0x4B, 0x4F):
        return "floating point"
    return None


def main():
    data = open(sys.argv[1], "rb").read()
    secs = sections(data)
    mem = {}
    for s in secs:
        if s["flags"] & SHF_ALLOC and s["type"] == SHT_PROGBITS:
            for a in range(0, s["size"] - 3, 4):
                mem[s["addr"] + a] = struct.unpack_from("<I", data, s["off"] + a)[0]
    errors = 0
    ntext = 0
    for s in secs:
        if not (s["flags"] & SHF_EXECINSTR):
            continue
        for a in range(s["addr"], s["addr"] + s["size"], 4):
            w = mem.get(a)
            if w is None:
                continue
            ntext += 1
            why = bad_insn(w)
            if why:
                print(f"ERROR {a:08x}: {w:08x} uses {why} (not supported by the core)")
                errors += 1
            if (w & 0x7F) in (0x63, 0x6F, 0x67):
                nxt = mem.get(a + 4, 0)
                if hazard_next(nxt):
                    print(f"ERROR {a:08x}: jump {w:08x} followed by multiply-class {nxt:08x} "
                          f"(core drops the jump; rebuild through fix_mul_shadow.py)")
                    errors += 1
    if errors:
        sys.exit(1)
    print(f"check_image OK: {sys.argv[1]} ({ntext} instructions, no div/rem/mulh/FP, no multiply shadow)")


if __name__ == "__main__":
    main()
