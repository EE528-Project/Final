#!/usr/bin/env python3
"""Put a `nop` after every control transfer (P03 core "multiply shadow" bug).

Core bug (found in P4/P5 simulation of the real RISCV_TOP_netlist; it is also
there on the unmodified P03 SoC): the word right after a TAKEN branch / jal /
jalr (its "shadow", fetched before the jump resolves) is decoded by the core's
multiply unit with the OPCODE IGNORED:

    shadow word with bits[31:25] = 0000001 and bits[14:12] = 000 or 001
      -> the core starts a multi-cycle "multiply" stall and DROPS the jump
         (execution falls through to the shadow and continues there).

Words like that are not only mul / mulh: addi rd,rs,32..63, beq/bne with a
+32..+62 offset, lb/lh/sb/sh with offset 32..63, jalr 32..63(rs), lui/auipc
with some immediates. Most of these immediates (branch offsets, %lo(), %pcrel)
are fixed only at link time, so the safe rule is simple: after every branch,
jump, call, tail and ret, emit a `nop` (0x00000013, never multiply-class).
Cost: one cycle on a not-taken branch, nothing on a taken one.
Straight-line code is not affected (those words execute correctly there).

usage: fix_mul_shadow.py in.s out.s
The final image is checked by check_image.py (no hazardous pair may remain).
"""
import re
import sys

CTRL = {"beq", "bne", "blt", "bge", "bltu", "bgeu", "beqz", "bnez", "blez", "bgez",
        "bltz", "bgtz", "bgt", "ble", "bgtu", "bleu", "j", "jal", "jr", "jalr", "ret",
        "call", "tail"}
LABEL = re.compile(r"^\s*[A-Za-z_.$][\w.$]*:")


def split(line):
    """(mnemonic, operands) of an instruction line, or None."""
    code = line.split("#", 1)[0].strip()
    while LABEL.match(code):                      # "label: insn" on one line
        code = code.split(":", 1)[1].strip()
    if not code or code.startswith("."):
        return None
    parts = code.split(None, 1)
    return parts[0], (parts[1] if len(parts) > 1 else "")


def section_of(code, cur):
    c = code.strip()
    if c in (".text", ".data", ".bss", ".rodata"):
        return c
    m = re.match(r"\.section\s+([^\s,]+)", c)
    return m.group(1) if m else cur


def is_text(sec):
    return sec.startswith(".text") or sec.startswith(".start") or sec.startswith(".init")


def next_insn(lines, i, sec):
    """next instruction after line i in the same section (or None)."""
    s2 = sec
    for k in range(i + 1, len(lines)):
        s2 = section_of(lines[k].split("#", 1)[0], s2)
        if s2 != sec:
            return None
        ins = split(lines[k])
        if ins:
            return ins
    return None


def fix(lines):
    out, sec, inserted = [], ".text", 0
    for i, line in enumerate(lines):
        out.append(line)
        sec = section_of(line.split("#", 1)[0], sec)
        ins = split(line) if is_text(sec) else None
        if not ins or ins[0] not in CTRL:
            continue
        nxt = next_insn(lines, i, sec)
        if nxt and nxt[0] == "nop":
            continue
        out.append("\tnop\t# fix_mul_shadow: P03 core drops a jump whose shadow decodes as a multiply\n")
        inserted += 1
    return out, inserted


def main():
    src, dst = sys.argv[1], sys.argv[2]
    lines = open(src).read().splitlines(keepends=True)
    out, k = fix(lines)
    open(dst, "w").write("".join(out))
    print(f"fix_mul_shadow: {src}: {k} nop(s)")


if __name__ == "__main__":
    main()
