`timescale 1ns / 1ps
// ============================================================================
// tb_soc_console.v  -  run a program on the full SoC and print its UART output
//
//   RVCORE_TOP (real core netlist) + test BIOS (jumps to 0x1000_0000).
//   The program image is loaded into the main memory at time 0.
//   Stops at the end of the line that starts with "RESULT:" (hw/sw tests),
//   or after +MAXCYC cycles. Exit message: "CONSOLE PASS" when the program
//   printed "RESULT: PASS".
//
//   +HEX=hw/sw/build/soc_selftest.hex   program image (one 32-bit word per line)
//   +MAXCYC=20000000                    cycle limit
//   define TB_BAUD (default 5 Mbaud: the programs do not depend on the baud)
// ============================================================================
`include "isp_defs.vh"
`ifndef TB_BAUD
`define TB_BAUD 5_000_000
`endif

module tb_soc_console;
    reg clk = 1'b0, rst = 1'b1;
    always #10 clk = ~clk;
    integer cyc = 0;
    always @(posedge clk) cyc <= cyc + 1;

    wire soc_rx, soc_tx;
    RVCORE_TOP #(
        .CPU_CLOCK_FREQ(`ISP_CPU_HZ), .BAUD_RATE(`TB_BAUD), .AWIDTH(16)
    ) dut (
        .clk(clk), .rst(rst), .TEST_BIOS(1'b1),
        .FPGA_SERIAL_RX(soc_rx), .FPGA_SERIAL_TX(soc_tx)
    );

    wire [7:0] h_dout;
    wire       h_dout_valid;
    uart #(.CLOCK_FREQ(`ISP_CPU_HZ), .BAUD_RATE(`TB_BAUD)) host (
        .clk(clk), .reset(rst),
        .data_in(8'h0), .data_in_valid(1'b0), .data_in_ready(),
        .data_out(h_dout), .data_out_valid(h_dout_valid), .data_out_ready(1'b1),
        .serial_in(soc_tx), .serial_out(soc_rx)
    );

    reg [8*256:1] hexfile;

    reg [8*512-1:0] flashfile;                 // +FLASH=<memh>: flash image preloaded through the backdoor (2026-11-30)
    integer maxcyc, ri;
    reg [8*8:1] last8 = 0;          // last 8 characters
    reg         in_result = 0, pass = 0;

    always @(posedge clk) if (h_dout_valid) begin
        $write("%c", h_dout);
        last8 = {last8[8*7:1], h_dout};
        if (last8[8*7:1] == "RESULT:") in_result = 1;
        if (in_result && last8[8*4:1] == "PASS") pass = 1;
        if (in_result && h_dout == 8'h0a) begin
            $display("%0s after %0d cycles", pass ? "CONSOLE PASS" : "CONSOLE FAIL", cyc);
            $finish;
        end
    end

    initial begin
        if (!$value$plusargs("HEX=%s", hexfile)) hexfile = "hw/sw/build/soc_selftest.hex";
        if (!$value$plusargs("MAXCYC=%d", maxcyc)) maxcyc = 20_000_000;
        #1;                                          // after the RTL initial blocks
        $readmemh(hexfile, dut.mem.mem);
        if ($value$plusargs("FLASH=%s", flashfile)) $readmemh(flashfile, dut.u_flash.mem);
        dut.FF_IMEM.Q = 32'h0;
        dut.mem.read_data0_reg = 32'h0;  dut.mem.read_data1_reg = 32'h0;
        dut.bios_tb.douta = 32'h0;  dut.bios_tb.doutb = 32'h0;
        dut.bios_syn.douta = 32'h0; dut.bios_syn.doutb = 32'h0;
        for (ri = 0; ri < 32; ri = ri + 1) begin dut.rf.RF[ri] = 32'h0; dut.crf.RF[ri] = 32'h0; end
        repeat (12) @(negedge clk);                  // > 100 ns: xsim glbl GSR holds the core FDREs
        rst = 1'b0;
        repeat (maxcyc) @(negedge clk);
        $display("\nCONSOLE TIMEOUT after %0d cycles", maxcyc);
        $finish;
    end
endmodule
