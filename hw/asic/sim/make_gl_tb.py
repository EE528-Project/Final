"""X90: gate-level testbench and RTL reference, generated from the P3 testbench (which is not modified).

    python3 -I hw/asic/sim/make_gl_tb.py <out dir>
writes tb_isp_accel_gl.v (dut = routed netlist, ref = RTL renamed isp_accel_ref, every output compared each clock,
internal signals the bench reads taken from ref, VCD of dut with +VCD=<file>) and isp_accel_ref.v.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
TB = ROOT / "hw/tb/isp/tb_isp_accel.v"
RTL = ROOT / "hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/isp/isp_accel.v"
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

t = TB.read_text()
t = t.replace("module tb_isp_accel", "module tb_isp_accel_gl", 1)
for sig in ("take_int", "push", "f_rd"):
    t = t.replace(f"dut.{sig}", f"ref.{sig}")
assert "dut." not in t, "bench still reads dut internals"
inst = re.search(r"    isp_accel dut \((.*?)\);\n", t, re.S)
ref = inst.group(0).replace("isp_accel dut", "isp_accel_ref ref")
for o in ("HREADYOUT", "HRESP", "HRDATA", "s_dout"):
    ref = ref.replace(f".{o}({o})", f".{o}(r_{o})")
extra = '''
    // X90: RTL reference in lockstep; every output compared at each falling edge (bits X in the reference skipped)
    wire        r_HREADYOUT, r_HRESP;
    wire [31:0] r_HRDATA, r_s_dout;
''' + ref + '''
    integer gl_mism = 0, gl_cmp = 0;
    function differ;   // 1 if some bit known in the reference differs in the netlist
        input [65:0] r, g;
        integer i;
        begin
            differ = 1'b0;
            for (i = 0; i < 66; i = i + 1)
                if (r[i] !== 1'bx && r[i] !== 1'bz && r[i] !== g[i]) differ = 1'b1;
        end
    endfunction
    always @(negedge clk) if (!rst) begin
        gl_cmp = gl_cmp + 1;
        if (differ({r_HREADYOUT, r_HRESP, r_HRDATA, r_s_dout}, {HREADYOUT, HRESP, HRDATA, s_dout})) begin
            gl_mism = gl_mism + 1;
            if (gl_mism <= 5) $display("GLMISMATCH t=%0t ref %b %b %h %h gate %b %b %h %h", $time,
                r_HREADYOUT, r_HRESP, r_HRDATA, r_s_dout, HREADYOUT, HRESP, HRDATA, s_dout);
        end
    end
    reg [8*256:1] vcdf;
    initial if ($value$plusargs("VCD=%s", vcdf)) begin $dumpfile(vcdf); $dumpvars(0, dut); end
    // X103: busy window of the reference (first rise, last fall) for read_vcd -begin_time / -end_time
    reg gl_busy_q = 1'b0;
    always @(posedge clk) begin
        if (ref.busy && !gl_busy_q) $display("GLBUSY rise %0.0f ps", $realtime * 1000.0);
        if (!ref.busy && gl_busy_q) $display("GLBUSY fall %0.0f ps", $realtime * 1000.0);
        gl_busy_q <= ref.busy;
    end
    final_report: begin end
'''
extra = extra.replace("    final_report: begin end\n", "")
t = t[:inst.end()] + extra + t[inst.end():]
# report lockstep result next to every PASS / FAIL line
key = '        $display("%s %0s/%0s gap=%0d misc=%0d'
assert t.count(key) == 1
t = t.replace(key, '        $display("GLCHECK compared %0d clocks, %0d mismatches", gl_cmp, gl_mism);\n' + key)
(out / "tb_isp_accel_gl.v").write_text(t)
r = RTL.read_text().replace("module isp_accel", "module isp_accel_ref", 1)
(out / "isp_accel_ref.v").write_text(r)
print("ok", out)
