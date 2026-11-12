`timescale 1ns / 1ps
// ============================================================================
// tb_soc_bios.v  -  the board path in simulation: real BIOS (TEST_BIOS = 0)
//
//   The host side replays the byte stream of fw/tools/load_hex.py --dump
//   (one 9-bit value per line; 0x100 = wait for "epic> " and then for a quiet
//   line, like the script does on a real port; 0x101 = word gap of +GAP
//   clocks, from --word-gap-ms). Other bytes go out back to back at TB_BIOS_BAUD,
//   like the PC UART. Checks:
//     1. after "file ...", the main memory holds the image (+HEX) word for word
//     2. after "j 10000000", the program prints "RESULT: PASS"
//   The BIOS echoes every character at the line rate, so it falls behind on a
//   continuous stream at any baud: without word gaps (load_hex.py
//   --word-gap-ms 0) this test fails at 115200, 230400, 460800 and 921600;
//   with one character time of gap after each word it passes (checked at
//   921600, the default here, and 115200). The board loader pauses 0.5 ms.
//
//   +STREAM=<dump>  +HEX=<the same .hex>  +MAXCYC=<cycle limit>  +GAP=<clocks>
//   +SHOWALL=1  also print the BIOS output and its echo (debug)
// ============================================================================
`include "isp_defs.vh"
`ifndef TB_BIOS_BAUD
`define TB_BIOS_BAUD 921600
`endif

module tb_soc_bios;
    localparam integer CPB   = `ISP_CPU_HZ / `TB_BIOS_BAUD;    // clocks per bit
    localparam integer QUIET = 30 * 10 * CPB;               // 30 character times

    reg clk = 1'b0, rst = 1'b1;
    always #10 clk = ~clk;
    integer cyc = 0;
    always @(posedge clk) cyc <= cyc + 1;

    wire soc_rx, soc_tx;
    RVCORE_TOP #(
        .CPU_CLOCK_FREQ(`ISP_CPU_HZ), .BAUD_RATE(`TB_BIOS_BAUD), .AWIDTH(16)
    ) dut (
        .clk(clk), .rst(rst), .TEST_BIOS(1'b0),             // the real BIOS, as on the board
        .FPGA_SERIAL_RX(soc_rx), .FPGA_SERIAL_TX(soc_tx)
    );

    reg  [7:0] h_din = 8'h0;
    reg        h_din_valid = 1'b0;
    wire       h_din_ready;
    wire [7:0] h_dout;
    wire       h_dout_valid;
    uart #(.CLOCK_FREQ(`ISP_CPU_HZ), .BAUD_RATE(`TB_BIOS_BAUD)) host (
        .clk(clk), .reset(rst),
        .data_in(h_din), .data_in_valid(h_din_valid), .data_in_ready(h_din_ready),
        .data_out(h_dout), .data_out_valid(h_dout_valid), .data_out_ready(1'b1),
        .serial_in(soc_tx), .serial_out(soc_rx)
    );

    // ---------------------------------------------------------------- receive
    integer prompts = 0, last_rx = 0;
    reg [8*6:1] last6 = 0;
    reg [8*8:1] last8 = 0;
    reg show = 1'b0, in_result = 1'b0, pass = 1'b0;
    always @(posedge clk) if (h_dout_valid) begin
        last_rx = cyc;
        last6 = {last6[8*5:1], h_dout};
        last8 = {last8[8*7:1], h_dout};
        if (last6 == "epic> ") prompts = prompts + 1;
        if (show) $write("%c", h_dout);
        if (show && last8[8*7:1] == "RESULT:") in_result = 1'b1;
        if (in_result && last8[8*4:1] == "PASS") pass = 1'b1;
        if (in_result && h_dout == 8'h0a) begin
            $display("%0s after %0d cycles", pass ? "BIOS LOAD + RUN PASS" : "BIOS LOAD + RUN FAIL", cyc);
            $finish;
        end
    end

    // ---------------------------------------------------------------- send
    task send_byte(input [7:0] b);
        begin
            @(negedge clk);
            while (!h_din_ready) @(negedge clk);
            h_din = b; h_din_valid = 1'b1;
            @(negedge clk);
            h_din_valid = 1'b0;
        end
    endtask

    reg  [8:0]  strm [0:262143];
    reg  [31:0] img  [0:16383];
    reg  [8*256:1] sfile, hfile;
    integer maxcyc, i, k, p0, seg, cr_seen, ndata, nwords, bad, first_bad, showall, gap;

    initial begin
        if (!$value$plusargs("STREAM=%s", sfile)) sfile = "hw/sim/verilator/bios_stream.memh";
        if (!$value$plusargs("HEX=%s", hfile))    hfile = "hw/sw/build/p03_dmasort.hex";
        if (!$value$plusargs("MAXCYC=%d", maxcyc)) maxcyc = 60_000_000;
        if (!$value$plusargs("SHOWALL=%d", showall)) showall = 0;
        if (!$value$plusargs("GAP=%d", gap)) gap = 10 * CPB;          // one character time
        show = (showall != 0);
        for (i = 0; i < 262144; i = i + 1) strm[i] = 9'h1ff;          // end marker
        $readmemh(sfile, strm);
        $readmemh(hfile, img);
        #1;                                          // after the RTL initial blocks
        dut.FF_IMEM.Q = 32'h0;                       // registers without reset (X in 4-state sims)
        dut.mem.read_data0_reg = 32'h0;  dut.mem.read_data1_reg = 32'h0;
        dut.bios_tb.douta = 32'h0;  dut.bios_tb.doutb = 32'h0;
        dut.bios_syn.douta = 32'h0; dut.bios_syn.doutb = 32'h0;
        for (i = 0; i < 32; i = i + 1) begin dut.rf.RF[i] = 32'h0; dut.crf.RF[i] = 32'h0; end
        repeat (12) @(negedge clk);                  // > 100 ns: xsim glbl GSR holds the core FDREs
        rst = 1'b0;

        k = 0; seg = 0; cr_seen = 0; ndata = 0;
        while (strm[k] != 9'h1ff) begin
            if (strm[k] == 9'h100) begin
                p0 = prompts;
                while (!(prompts > p0 && cyc - last_rx > QUIET)) begin
                    @(negedge clk);
                    if (prompts == p0 && cyc - last_rx > 20 * QUIET) begin
                        $display("[%0d] no prompt: the BIOS is still waiting for data (%0d data characters sent)",
                                 cyc, ndata);
                        $display("LOAD FAIL: characters were lost (the BIOS did not keep up)");
                        $display("BIOS LOAD + RUN FAIL");
                        $finish;
                    end
                end
                seg = seg + 1;
                $display("[%0d] prompt %0d reached (%0d bytes sent)", cyc, seg, k);
                if (seg == 2) begin                  // back at the prompt after "file"
                    nwords = ndata / 8;
                    bad = 0; first_bad = -1;
                    for (i = 0; i < nwords; i = i + 1)
                        if (dut.mem.mem[i] !== img[i]) begin
                            bad = bad + 1;
                            if (first_bad < 0) first_bad = i;
                        end
                    if (bad == 0)
                        $display("LOAD OK: %0d words at 0x10000000 match the image (cycle %0d)", nwords, cyc);
                    else begin
                        $display("LOAD FAIL: %0d of %0d words differ, first at word %0d (0x%08h, expected 0x%08h)",
                                 bad, nwords, first_bad, dut.mem.mem[first_bad], img[first_bad]);
                        $display("BIOS LOAD + RUN FAIL");
                        $finish;
                    end
                end
            end else if (strm[k] == 9'h101) begin
                @(negedge clk);
                while (!h_din_ready) @(negedge clk);   // the last byte has left
                repeat (gap) @(negedge clk);
            end else begin
                if (seg == 1) begin                  // "file <addr> <bytes>\r" then the data
                    if (cr_seen) ndata = ndata + 1;
                    if (strm[k][7:0] == 8'h0d) cr_seen = 1;
                end
                if (seg == 2 && !show) show = 1'b1;  // print what comes after the jump
                send_byte(strm[k][7:0]);
            end
            k = k + 1;
        end
    end

    initial begin
        #2;
        repeat (maxcyc) @(negedge clk);
        $display("\nBIOS TIMEOUT after %0d cycles (prompts seen: %0d)", maxcyc, prompts);
        $finish;
    end
endmodule
