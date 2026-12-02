"""X90: functional Verilog models of sky130_fd_sc_hd cells from the liberty file (function, ff, latch groups).

Zero-delay models for gate-level simulation of the routed netlist: combinational outputs as continuous assigns,
flip-flops as nonblocking updates on the clock edge (initial value 0), latches as level-sensitive blocking updates.
Cells without logic (fill, tap, decap, diode) become modules with their input pins only.

    python3 -I hw/asic/sim/lib2v.py <liberty> <out.v> [cell-type list file]
"""
import re
import sys



def parse(text):
    """Return {cell: {"pins": {name: {"dir", "func"}}, "ff": {...}, "latch": {...}}} (brace-counting group parser)."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = text.replace("\\\n", " ")
    cells, stack = {}, []          # stack entries: (kind, name)
    cur = pin = grp = None
    for tok in re.finditer(r'(\w+)\s*\(([^(){}]*)\)\s*\{|(\w+)\s*:\s*"?([^";{}]*)"?\s*;|(\})', text):
        if tok.group(1):
            kind, name = tok.group(1), tok.group(2).strip().strip('"')
            stack.append(kind)
            if kind == "cell" and len(stack) == 2:
                cur = cells.setdefault(name, {"pins": {}, "ff": None, "latch": None})
            elif kind == "pin" and cur is not None and len(stack) == 3:
                pin = cur["pins"].setdefault(name, {"dir": None, "func": None})
            elif kind in ("ff", "latch") and cur is not None and len(stack) == 3:
                iq, iqn = [x.strip().strip('"') for x in name.split(",")]
                grp = {"kind": kind, "iq": iq, "iqn": iqn}
        elif tok.group(3):
            k, v = tok.group(3), tok.group(4).strip()
            if pin is not None and len(stack) == 3 and stack[-1] == "pin":
                if k == "direction":
                    pin["dir"] = v
                elif k == "function":
                    pin["func"] = v
            elif grp is not None and len(stack) == 3:
                grp[k] = v
        else:
            k = stack.pop() if stack else None
            if k in ("ff", "latch") and grp is not None and len(stack) == 2:
                cur[k] = grp
                grp = None
            elif k == "pin" and len(stack) == 2:
                pin = None
            elif k == "cell" and len(stack) == 1:
                cur = None
    return cells


def expr(f):
    """Liberty boolean function -> Verilog expression."""
    f = f.replace("+", "|").replace("*", "&").replace("!", "~")
    f = re.sub(r"(\w+)'", r"(~\1)", f)
    f = re.sub(r"\(([^()]*)\)'", r"(~(\1))", f)
    # implicit AND between operands separated by whitespace
    f = re.sub(r"([\w)])\s+(?=[\w(~])", r"\1 & ", f)
    f = re.sub(r"\b1\b", "1'b1", f)
    f = re.sub(r"\b0\b", "1'b0", f)
    return f


def module(name, c):
    pins = {p: d for p, d in c["pins"].items() if d["dir"] in ("input", "output", "inout")}
    ins = [p for p, d in pins.items() if d["dir"] == "input"]
    outs = [p for p, d in pins.items() if d["dir"] in ("output", "inout") and d["func"]]
    ports = ins + outs
    L = [f"module {name} ({', '.join(ports)});"]
    L += [f"  input {p};" for p in ins]
    L += [f"  output {p};" for p in outs]
    for g in ("ff", "latch"):
        s = c[g]
        if s:
            L.append(f"  reg {s['iq']} = 1'b0;")
            L.append(f"  wire {s['iqn']} = ~{s['iq']};")
            if g == "ff":
                L.append(f"  always @(posedge {expr(s['clocked_on'])}) {s['iq']} <= {expr(s['next_state'])};"
                         if not s["clocked_on"].startswith("!") else
                         f"  always @(negedge {s['clocked_on'][1:]}) {s['iq']} <= {expr(s['next_state'])};")
            else:
                L.append(f"  always @* if ({expr(s['enable'])}) {s['iq']} = {expr(s['data_in'])};")
    for p in outs:
        L.append(f"  assign {p} = {expr(pins[p]['func'])};")
    L.append("endmodule")
    return "\n".join(L)


def icg(name):
    """X103: integrated clock gate (statetable cell, not covered by the groups above): latch open while CLK is low."""
    return (f"module {name} (CLK, GATE, GCLK);\n  input CLK;\n  input GATE;\n  output GCLK;\n"
            f"  reg m = 1'b0;\n  always @* if (!CLK) m = GATE;\n  assign GCLK = CLK & m;\nendmodule")


def main():
    lib, out = sys.argv[1], sys.argv[2]
    want = set(open(sys.argv[3]).read().split()) if len(sys.argv) > 3 else None
    cells = parse(open(lib).read())
    mods = [icg(n) if n.startswith("sky130_fd_sc_hd__dlclkp_") else module(n, c)
            for n, c in sorted(cells.items()) if want is None or n in want]
    with open(out, "w") as fh:
        fh.write("// X90: functional sky130_fd_sc_hd models generated from the liberty by hw/asic/sim/lib2v.py (zero delay)\n")
        fh.write("`timescale 1ns/1ps\n")
        fh.write("\n\n".join(mods) + "\n")
    print(f"{len(mods)} cells -> {out}")


if __name__ == "__main__":
    main()
