//==============================================================================
// tb_soc_isp - P4 T4.6 end-to-end testbench (SPEC/parts/P4 "Done when")
//
//   RVCORE_TOP (real P03 core netlist + P4 SoC) running the P5 firmware
//   (fw/isp_fw/build/isp_fw.hex), host side of I1 played over the UART.
//
//   Done when items: HW_ISP DETECT (FIXED, ADAPTIVE, ROBUST), EVENTS / END ==
//   Golden expected files, npages = 1 and 4.   Extra (+FULL=1): SW_ISP (all
//   three modes), HOST RAW, WRITE / READ, every ERR code (I1 5, order of Q5).
//
// plusargs
//   +VDIR=vectors      vector root (run from the repo root)
//   +SET=STAT          data set for the DETECT checks
//   +TAUF=1109         FIXED tau = meta.json tau_fixed of the set
//   +FULL=1            also SW_ISP / HOST / WRITE / READ / errors (slower)
//   +HEX=<file>        firmware image (default fw/isp_fw/build/isp_fw.hex)
//   +BASELINE=1        T5.0 firmware (fw/baseline_sw, built-in STAT pages 0..7):
//                      SW_ISP npages 8 (MS1 setting), HOST, its error answers
//   +V9=1              also SW_ISP ROBUST (V9, 02-algorithm 3.5) and the HW_ISP
//                      ROBUST drop case in a quick run (+FULL=1 includes them;
//                      HW_ISP ROBUST k = 2 / 4 is always run)
//   +PCPPM=<ppm>       PC side sends with a bit time <ppm> shorter than the FPGA's
//                      (negative = longer), bytes strictly back to back, like the
//                      board's USB UART (FTDI 115,385 vs FPGA 115,207 baud: 0.15 %
//                      fast). Use with TB_BAUD 500000 (100 clk/bit), e.g. +PCPPM=2000
// defines
//   TB_BAUD  UART baud for this simulation (default 5 Mbaud = 10 clk/bit;
//            the firmware does not depend on the baud)
//==============================================================================
`timescale 1ns / 1ps
`include "isp_defs.vh"

`ifndef TB_BAUD
`define TB_BAUD 5_000_000
`endif

module tb_soc_isp;
    localparam CLK_HZ = `ISP_CPU_HZ;
    localparam MAXEV  = 4096;
    localparam NT     = `ISP_NTAPS;

    reg clk = 1'b0, rst = 1'b1;
    always #10 clk = ~clk;                         // 50 MHz
    integer cyc = 0;
    always @(posedge clk) cyc <= cyc + 1;

    wire soc_rx, soc_tx;
    RVCORE_TOP #(
        .CPU_CLOCK_FREQ(CLK_HZ), .BAUD_RATE(`TB_BAUD), .AWIDTH(16)
    ) dut (
        .clk(clk), .rst(rst), .TEST_BIOS(1'b1),     // test BIOS jumps to 0x1000_0000
        .FPGA_SERIAL_RX(soc_rx), .FPGA_SERIAL_TX(soc_tx)
    );

    // firmware image (+HEX) and the FPGA power-up state of the flops / BRAM
    // registers that have no reset
    integer ri;
    reg [8*256:1] hexfile;
    initial begin
        if (!$value$plusargs("HEX=%s", hexfile)) hexfile = "fw/isp_fw/build/isp_fw.hex";
        #1;                                        // after the RTL initial blocks
        $readmemh(hexfile, dut.mem.mem);
        dut.FF_IMEM.Q = 32'h0;
        dut.mem.read_data0_reg = 32'h0;  dut.mem.read_data1_reg = 32'h0;
        dut.bios_tb.douta = 32'h0;  dut.bios_tb.doutb = 32'h0;
        dut.bios_syn.douta = 32'h0; dut.bios_syn.doutb = 32'h0;
        for (ri = 0; ri < 32; ri = ri + 1) begin dut.rf.RF[ri] = 32'h0; dut.crf.RF[ri] = 32'h0; end
    end

    //--------------------------------------------------------------------------
    // host UART (same course module), RX bytes into a FIFO
    //--------------------------------------------------------------------------
    reg  [7:0] h_din = 8'h0;
    reg        h_din_valid = 1'b0;
    wire       h_din_ready;
    wire [7:0] h_dout;
    wire       h_dout_valid;
    wire       host_tx;
    uart #(.CLOCK_FREQ(CLK_HZ), .BAUD_RATE(`TB_BAUD)) host (
        .clk(clk), .reset(rst),
        .data_in(h_din), .data_in_valid(h_din_valid), .data_in_ready(h_din_ready),
        .data_out(h_dout), .data_out_valid(h_dout_valid), .data_out_ready(1'b1),
        .serial_in(soc_tx), .serial_out(host_tx)
    );

    // PC transmit line: the course UART above (exactly TB_BAUD, a clock or two of
    // idle between bytes), or with +PCPPM a bit-banged line that is <ppm> faster
    // and sends bytes strictly back to back. The second is what the board sees:
    // the P03 receiver missed a start bit that came right after the stop bit.
    integer pc_ppm = 0, pc_d;
    real    pc_bit_ns, pc_t = 0.0;
    reg     pc_line = 1'b1;
    assign  soc_rx = (pc_ppm != 0) ? pc_line : host_tx;
    initial begin
        if (!$value$plusargs("PCPPM=%d", pc_ppm)) pc_ppm = 0;
        pc_bit_ns = 1.0e9 / `TB_BAUD * (1.0 - pc_ppm / 1.0e6);
        if (pc_ppm != 0)
            $display("PC UART %0d ppm: bit %0.3f ns (FPGA %0.3f ns), bytes back to back",
                     pc_ppm, pc_bit_ns, 1.0e9 / `TB_BAUD);
    end
    task pc_bit(input v);                          // one bit, on an absolute time grid
        begin
            pc_line = v;
            pc_t = pc_t + pc_bit_ns;
            pc_d = $rtoi(pc_t - $realtime + 0.5);
            if (pc_d > 0) #(pc_d);
        end
    endtask

    // +DBG=1: print every byte on the link
    integer dbg = 0;
    initial if (!$value$plusargs("DBG=%d", dbg)) dbg = 0;
    always @(posedge clk) if (dbg) begin
        if (h_din_valid && h_din_ready) $display("[%0d] host -> dev 0x%02h", cyc, h_din);
        if (h_dout_valid)               $display("[%0d] dev -> host 0x%02h", cyc, h_dout);
        if (dut.u_uart.data_out_valid && dut.u_uart.data_out_ready)
            $display("[%0d] firmware took 0x%02h", cyc, dut.u_uart.data_out);
        if (dbg > 1 && dut.u_uart.write_reg2)
            $display("[%0d] firmware wrote REG2 0x%02h (pending %b)", cyc, dut.DMEM_HWDATA[7:0], dut.u_uart.din_valid_q);
    end

    // +TRACE=<first cycle> +TRACEN=<cycles>: core fetch address and data bus per cycle
    integer tr_from = -1, tr_n = 0;
    initial begin
        if (!$value$plusargs("TRACE=%d", tr_from)) tr_from = -1;
        if (!$value$plusargs("TRACEN=%d", tr_n))   tr_n = 200;
    end
    always @(posedge clk) if (tr_from >= 0 && cyc >= tr_from && cyc < tr_from + tr_n)
        $display("[%0d] PC %h ir %h ce %b | HADDR %h csn %b wea %h HWDATA %h HRDATA %h | RF we %b wa %0d wd %h | rs %0d=%h %0d=%h",
                 cyc, dut.IMEM_ADDR, dut.IMEM_DOUT, dut.core_ce, dut.DMEM_HADDR, dut.D_MEM_CSN, dut.DMEM_WEA,
                 dut.DMEM_HWDATA, dut.DMEM_HRDATA, dut.RF_WE, dut.RF_WA, dut.RF_WD,
                 dut.RF_RA1, dut.RF_RD1, dut.RF_RA2, dut.RF_RD2);

    reg [7:0] rxq [0:16383];
    integer   rx_wr = 0, rx_rd = 0;
    always @(posedge clk) if (h_dout_valid) begin
        rxq[rx_wr % 16384] = h_dout;
        rx_wr = rx_wr + 1;
    end

    integer errors = 0, checks = 0;
    task fail(input [8*72:1] what, input integer got, input integer expv);
        begin
            errors = errors + 1;
            if (errors <= 30)
                $display("  MISMATCH %0s: got %0d (0x%h) exp %0d (0x%h) @cyc %0d",
                         what, got, got, expv, expv, cyc);
        end
    endtask
    task check(input integer got, input integer expv, input [8*72:1] what);
        begin
            checks = checks + 1;
            if (got !== expv) fail(what, got, expv);
        end
    endtask

    task send_byte(input [7:0] b);
        integer bi;
        begin
            if (pc_ppm != 0) begin
                if (pc_t < $realtime - 1.0) pc_t = $realtime;   // the line was idle
                pc_bit(1'b0);                                   // start
                for (bi = 0; bi < 8; bi = bi + 1) pc_bit(b[bi]);
                pc_bit(1'b1);                                   // stop; next start at once
            end else begin
                @(negedge clk);
                while (!h_din_ready) @(negedge clk);
                h_din = b; h_din_valid = 1'b1;
                @(negedge clk);
                h_din_valid = 1'b0;
            end
        end
    endtask

    // bytes of the next request payload
    reg [7:0] txp [0:4199];
    task send_frame(input [7:0] op, input integer len);
        integer i;
        begin
            send_byte(`ISP_SYNC_REQ);
            send_byte(op);
            send_byte(len[7:0]);
            send_byte(len[15:8]);
            for (i = 0; i < len; i = i + 1) send_byte(txp[i]);
        end
    endtask

    integer timeout_cyc;
    task recv_byte(output [7:0] b);
        integer t0;
        begin
            t0 = cyc;
            while (rx_rd >= rx_wr) begin
                @(posedge clk);
                if (cyc - t0 > timeout_cyc) begin
                    $display("FATAL: no byte from the device for %0d cycles (rx %0d bytes)",
                             timeout_cyc, rx_wr);
                    $display("FAIL tb_soc_isp: %0d errors before the timeout", errors);
                    $finish;
                end
            end
            b = rxq[rx_rd % 16384];
            rx_rd = rx_rd + 1;
        end
    endtask

    reg [7:0]  rtype;
    integer    rlen;
    reg [7:0]  rxp [0:4199];
    task recv_frame;
        reg [7:0] b, l0, l1;
        integer i;
        begin
            recv_byte(b);
            while (b !== `ISP_SYNC_RSP) recv_byte(b);
            recv_byte(rtype);
            recv_byte(l0); recv_byte(l1);
            rlen = {l1, l0};
            for (i = 0; i < rlen; i = i + 1) recv_byte(rxp[i]);
        end
    endtask

    function integer u16(input integer i); u16 = {rxp[i+1], rxp[i]}; endfunction
    function integer u32(input integer i); u32 = {rxp[i+3], rxp[i+2], rxp[i+1], rxp[i]}; endfunction

    task put16(input integer i, input integer v); begin txp[i] = v[7:0]; txp[i+1] = v[15:8]; end endtask
    task put32(input integer i, input integer v);
        begin txp[i] = v[7:0]; txp[i+1] = v[15:8]; txp[i+2] = v[23:16]; txp[i+3] = v[31:24]; end
    endtask

    // expect one frame of a given type (ACK / DATA / ERR)
    task expect_frame(input [7:0] typ, input integer len, input [8*48:1] what);
        begin
            recv_frame;
            check(rtype, typ, what);
            if (len >= 0) check(rlen, len, what);
        end
    endtask
    task expect_err(input [7:0] code, input [7:0] op, input [8*48:1] what);
        begin
            recv_frame;
            check(rtype, `ISP_TYPE_ERR, what);
            check(rlen, 2, what);
            check(rxp[0], code, what);
            check(rxp[1], op, what);
        end
    endtask

    //--------------------------------------------------------------------------
    // vectors
    //--------------------------------------------------------------------------
    reg [8*256:1] vdir, set_name, fname, line, stem;
    reg  [31:0] smem [0:65535];
    integer coefv [0:NT-1];
    integer tau_fixed;
    integer exp_pg [0:MAXEV-1], exp_pos [0:MAXEV-1], exp_pk [0:MAXEV-1];
    integer n_exp, exp_drop;

    task load_set;
        integer fd, r, k;
        begin
            $sformat(fname, "%0s/%0s/samples.memh", vdir, set_name);
            $readmemh(fname, smem);
            for (k = 0; k < 65536; k = k + 1) dut.u_flash.mem[k] = smem[k];   // flash backdoor
            $sformat(fname, "%0s/%0s/coef.txt", vdir, set_name);
            fd = $fopen(fname, "r");
            if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            for (k = 0; k < NT; k = k + 1) r = $fscanf(fd, "%d", coefv[k]);
            $fclose(fd);
            // tau_fixed of meta.json (02-algorithm 8.1): +TAUF=<int> (the run script reads it)
            if (!$value$plusargs("TAUF=%d", tau_fixed)) tau_fixed = -1;
            if (tau_fixed < 0) begin $display("FATAL: tau_fixed not found"); $finish; end
        end
    endtask

    integer lf_fd, lf_a, lf_b, lf_c, lf_d, lf_e, lf_f; // module scope: $fscanf outputs
    task load_expected(input integer mode, input integer p, input integer npages);
        begin
            if (mode == `ISP_MODE_ADAPTIVE)
                $sformat(stem, "expected_ADAPTIVE_K%0d_0_%0d", p, npages);
            else if (mode == `ISP_MODE_ROBUST)
                $sformat(stem, "expected_ROBUST_K%0d_0_%0d", p, npages);
            else
                $sformat(stem, "expected_FIXED_T%0d_0_%0d", p, npages);
            $sformat(fname, "%0s/%0s/%0s.csv", vdir, set_name, stem);
            lf_fd = $fopen(fname, "r");
            if (lf_fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            if ($fgets(line, lf_fd) == 0) begin $display("FATAL: empty file %0s", fname); $finish; end
            n_exp = 0;
            while ($fscanf(lf_fd, "%d,%d,%d\n", lf_a, lf_b, lf_c) == 3) begin
                exp_pg[n_exp] = lf_a; exp_pos[n_exp] = lf_b; exp_pk[n_exp] = lf_c;
                n_exp = n_exp + 1;
            end
            $fclose(lf_fd);
            $sformat(fname, "%0s/%0s/%0s_pages.csv", vdir, set_name, stem);
            lf_fd = $fopen(fname, "r");
            if (lf_fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            if ($fgets(line, lf_fd) == 0) begin $display("FATAL: empty file %0s", fname); $finish; end
            exp_drop = 0;
            if (mode == `ISP_MODE_ROBUST)          // page,sum,tau,n_events,drop,cand,s0..s4
                while ($fscanf(lf_fd, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n", lf_a, lf_b, lf_c, lf_d,
                               lf_e, lf_f, lf_f, lf_f, lf_f, lf_f, lf_f) == 11) exp_drop = exp_drop + lf_e;
            else
                while ($fscanf(lf_fd, "%d,%d,%d,%d,%d\n", lf_a, lf_b, lf_c, lf_d, lf_e) == 5) exp_drop = exp_drop + lf_e;
            $fclose(lf_fd);
            if (dbg) $display("expected %0s: %0d events, drop %0d", stem, n_exp, exp_drop);
        end
    endtask

    //--------------------------------------------------------------------------
    // one DETECT: send, collect EVENTS until END, compare with the Golden
    //--------------------------------------------------------------------------
    integer last_tdev, last_ttx;
    task detect(input integer ex, input integer mode, input integer p, input integer npages);
        integer ei, j, n, k, prev_j, nframes, e_err, t0;
        begin
            load_expected(mode, p, npages);
            txp[0] = ex; txp[1] = mode;
            put16(2, (mode != `ISP_MODE_FIXED) ? p : 0);       // K: ADAPTIVE, ROBUST
            put32(4, (mode == `ISP_MODE_FIXED) ? p : 0);
            put16(8, 0); put16(10, npages);
            e_err = errors;
            send_frame(`ISP_OP_DETECT, `ISP_DETECT_PAYLOAD_BYTES);
            t0 = cyc;
            ei = 0; prev_j = -1; nframes = 0;
            recv_frame;
            while (rtype == `ISP_TYPE_EVENTS) begin
                j = u16(0); n = u16(2);
                nframes = nframes + 1;
                check(rlen, 4 + 8 * n, "EVENTS LEN");
                if (n < 1) fail("EVENTS with n = 0", n, 1);
                if (j <= prev_j) fail("EVENTS page order", j, prev_j + 1);
                prev_j = j;
                for (k = 0; k < n; k = k + 1) begin
                    if (ei < n_exp) begin
                        check(j, exp_pg[ei], "event page");
                        check(u32(4 + 8 * k), exp_pos[ei], "event pos");
                        check(u32(8 + 8 * k), exp_pk[ei], "event peak");
                    end else fail("extra event", u32(4 + 8 * k), -1);
                    ei = ei + 1;
                end
                recv_frame;
            end
            check(rtype, `ISP_TYPE_END, "END type");
            check(rlen, `ISP_END_PAYLOAD_BYTES, "END LEN");
            check(ei, n_exp, "events received");
            check(u32(0), n_exp, "END n_events");
            check(u32(12), exp_drop, "END drop");
            check(u16(16), npages, "END npages_done");
            check(u16(18), exp_drop ? `ISP_END_FLAG_DROP : 0, "END flags");
            last_tdev = u32(4); last_ttx = u32(8);
            if (u32(8) > u32(4)) fail("END t_tx > t_dev", u32(8), u32(4));
            $display("%0s %0s %0s/%0s : %0d events in %0d EVENTS frames, drop %0d, t_dev %0d, t_tx %0d, t_proc %0d cycles",
                     (errors == e_err) ? "PASS" : "FAIL",
                     ex == `ISP_EXEC_HW_ISP ? "HW_ISP" : ex == `ISP_EXEC_SW_ISP ? "SW_ISP" : "HOST",
                     set_name, stem, ei, nframes, u32(12), u32(4), u32(8), u32(4) - u32(8));
        end
    endtask

    // HOST mode: RAW pages must equal the flash content
    task detect_host(input integer start, input integer npages);
        integer j, i, e_err;
        begin
            txp[0] = `ISP_EXEC_HOST; txp[1] = 8'hEE;        // mode/K/tau ignored (I1 3)
            put16(2, 0); put32(4, -5);
            put16(8, start); put16(10, npages);
            e_err = errors;
            send_frame(`ISP_OP_DETECT, `ISP_DETECT_PAYLOAD_BYTES);
            for (j = 0; j < npages; j = j + 1) begin
                recv_frame;
                check(rtype, `ISP_TYPE_RAW, "RAW type");
                check(rlen, 4 + `ISP_PAGE_BYTES, "RAW LEN");
                check(u16(0), j, "RAW page j");
                check(u16(2), 0, "RAW reserved");
                for (i = 0; i < `ISP_PAGE_WORDS; i = i + 1)
                    check(u32(4 + 4 * i), smem[(start + j) * `ISP_PAGE_WORDS + i], "RAW data");
            end
            recv_frame;
            check(rtype, `ISP_TYPE_END, "HOST END");
            check(u32(0), 0, "HOST END n_events");
            check(u16(16), npages, "HOST END npages_done");
            $display("%0s HOST start %0d npages %0d : RAW == samples, t_dev %0d, t_tx %0d",
                     (errors == e_err) ? "PASS" : "FAIL", start, npages, u32(4), u32(8));
        end
    endtask

    //--------------------------------------------------------------------------
    integer full, baseline, v9, k, i, e0;
    initial begin
        if (!$value$plusargs("VDIR=%s", vdir))     vdir = "vectors";
        if (!$value$plusargs("SET=%s", set_name))  set_name = "STAT";
        if (!$value$plusargs("FULL=%d", full))     full = 0;
        if (!$value$plusargs("BASELINE=%d", baseline)) baseline = 0;
        if (!$value$plusargs("V9=%d", v9))         v9 = 0;
        timeout_cyc = 4_000_000;
        repeat (2) @(negedge clk);            // after the RTL initial blocks (flash = 0)
        load_set;
        repeat (10) @(negedge clk); rst = 1'b0;      // > 100 ns: xsim glbl GSR holds the core FDREs
        // wait until the firmware polls the UART status (start.s clears .bss
        // first): the receiver holds one byte only, like the real link
        k = 0;
        while (!(dut.PORT4_HSEL && !dut.D_MEM_CSN && dut.DMEM_HADDR[3:0] == 4'h0) && k < 1000000) begin
            @(negedge clk); k = k + 1;
        end
        $display("firmware ready after %0d cycles", k);

        // ---- PING ----
        send_frame(`ISP_OP_PING, 0);
        expect_frame(`ISP_TYPE_ACK, 4, "PING ACK");
        check(u32(0), `ISP_PROTO_VERSION, "PING version");

        if (baseline) begin
            // T5.0 firmware on P03 hardware: coefficients built in, 8 pages
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_ADAPTIVE, 1283, 8);    // MS1 / E1 setting
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_FIXED, tau_fixed, 1);
            detect_host(0, 2);
            e0 = errors;
            put32(0, 0); put32(4, 4);
            send_frame(`ISP_OP_READ, 8);     expect_err(`ISP_ERR_BAD_OP, `ISP_OP_READ, "baseline READ");
            txp[0] = `ISP_EXEC_HW_ISP; txp[1] = 1; put16(2, 1283); put32(4, 0); put16(8, 0); put16(10, 1);
            send_frame(`ISP_OP_DETECT, 12);  expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "baseline HW_ISP");
            txp[0] = `ISP_EXEC_SW_ISP; put16(8, 7); put16(10, 2);
            send_frame(`ISP_OP_DETECT, 12);  expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_DETECT, "baseline pages 7..8");
            $display("%0s baseline error answers", (errors == e0) ? "PASS" : "FAIL");
            if (errors == 0) $display("ALL tb_soc_isp CHECKS PASSED (%0d checks, %0d cycles)", checks, cyc);
            else             $display("FAIL tb_soc_isp: %0d errors in %0d checks", errors, checks);
            $finish;
        end

        if (full) begin
            // ---- errors before SETCOEF (I1 5, order Q5) ----
            e0 = errors;
            txp[0] = `ISP_EXEC_HW_ISP; txp[1] = `ISP_MODE_ADAPTIVE; put16(2, 1283); put32(4, 0);
            put16(8, 0); put16(10, 1);
            send_frame(`ISP_OP_DETECT, 12);  expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "DETECT before SETCOEF");
            send_frame(8'h55, 3);            expect_err(`ISP_ERR_BAD_OP, 8'h55, "unknown OP");
            send_frame(`ISP_OP_PING, 1);     expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_PING, "PING with payload");
            send_byte(`ISP_SYNC_REQ); send_byte(`ISP_OP_WRITE); send_byte(8'h88); send_byte(8'h13);   // LEN 5000
            expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_WRITE, "LEN > LEN_MAX");
            put32(0, 0);
            send_frame(`ISP_OP_WRITE, 6);    expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_WRITE, "WRITE LEN 6");
            put32(0, 2); put32(4, 0);
            send_frame(`ISP_OP_WRITE, 8);    expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_WRITE, "WRITE offset 2");
            put32(0, `ISP_FLASH_BYTES - 4); put32(4, 8);
            send_frame(`ISP_OP_READ, 8);     expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_READ, "READ past the end");
            send_frame(`ISP_OP_READ, 4);     expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_READ, "READ LEN 4");
            put32(0, 0); put32(4, 0);
            send_frame(`ISP_OP_READ, 8);     expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_READ, "READ nbytes 0");
            for (k = 0; k < NT; k = k + 1) put16(2 * k, 16'h4000);           // L1 = 16 * 16384
            send_frame(`ISP_OP_SETCOEF, 32); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_SETCOEF, "SETCOEF L1 > 32767");
            send_frame(`ISP_OP_SETCOEF, 30); expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_SETCOEF, "SETCOEF LEN 30");
            $display("%0s error codes before SETCOEF", (errors == e0) ? "PASS" : "FAIL");
        end

        // ---- SETCOEF (Golden coefficients) ----
        for (k = 0; k < NT; k = k + 1) put16(2 * k, coefv[k]);
        send_frame(`ISP_OP_SETCOEF, 32);
        expect_frame(`ISP_TYPE_ACK, 0, "SETCOEF ACK");
        for (k = 0; k < NT; k = k + 1)
            check(dut.u_accel.coef[k], coefv[k], "accel COEF register");

        // ---- P4 Done when: HW_ISP, npages 1 and 4 ----
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ADAPTIVE, 1283, 1);
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ADAPTIVE, 1283, 4);
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ADAPTIVE, 642, 1);
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ADAPTIVE, 642, 4);
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_FIXED, tau_fixed, 4);
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_FIXED, 0, 1);              // page limit -> drop
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ROBUST, 642, 1);           // V9 (02-algorithm 3.5)
        detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ROBUST, 1283, 4);

        if (full) begin
            // ---- DETECT parameter errors after SETCOEF ----
            e0 = errors;
            txp[0] = 3; txp[1] = 1; put16(2, 1283); put32(4, 0); put16(8, 0); put16(10, 1);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "exec 3");
            txp[0] = 3; put16(8, 63); put16(10, 2);                     // exec checked first
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "exec before range");
            txp[0] = 2; put16(8, 63); put16(10, 2);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_DETECT, "start 63 npages 2");
            put16(8, 0); put16(10, 0);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_RANGE, `ISP_OP_DETECT, "npages 0");
            txp[1] = 3; put16(10, 1);                                   // 2 = ROBUST
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "mode 3");
            txp[1] = `ISP_MODE_ROBUST; put16(2, 0);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "ROBUST K 0");
            put16(2, 1283);
            txp[1] = 1; put16(2, 0);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "K 0");
            txp[1] = 0; put32(4, -1);
            send_frame(`ISP_OP_DETECT, 12); expect_err(`ISP_ERR_BAD_PARAM, `ISP_OP_DETECT, "tau -1");
            send_frame(`ISP_OP_DETECT, 11); expect_err(`ISP_ERR_BAD_LEN, `ISP_OP_DETECT, "DETECT LEN 11");
            $display("%0s DETECT parameter errors", (errors == e0) ? "PASS" : "FAIL");

            // ---- WRITE / READ through the protocol (page 63, end of flash) ----
            e0 = errors;
            put32(0, `ISP_FLASH_BYTES - 256);
            for (i = 0; i < 256; i = i + 1) txp[4 + i] = (i * 37 + 11) & 8'hFF;
            send_frame(`ISP_OP_WRITE, 4 + 256);
            expect_frame(`ISP_TYPE_ACK, 0, "WRITE ACK");
            put32(0, `ISP_FLASH_BYTES - 256); put32(4, 256);
            send_frame(`ISP_OP_READ, 8);
            expect_frame(`ISP_TYPE_DATA, 256, "READ DATA");
            for (i = 0; i < 256; i = i + 1) check(rxp[i], (i * 37 + 11) & 8'hFF, "READ data");
            put32(0, 4096 * 5 + 64); put32(4, 64);                     // backdoor-loaded data
            send_frame(`ISP_OP_READ, 8);
            expect_frame(`ISP_TYPE_DATA, 64, "READ DATA page 5");
            for (i = 0; i < 16; i = i + 1) check(u32(4 * i), smem[1024 * 5 + 16 + i], "READ samples");
            // restore page 63 tail for later requests
            for (i = 0; i < 64; i = i + 1) dut.u_flash.mem[65536 - 64 + i] = smem[65536 - 64 + i];
            $display("%0s WRITE / READ", (errors == e0) ? "PASS" : "FAIL");

            // ---- SW_ISP (bit-exact firmware path) ----
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_ADAPTIVE, 642, 1);
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_FIXED, 0, 1);
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_ADAPTIVE, 1283, 4);

            // ---- HOST ----
            detect_host(0, 1);
            detect_host(62, 2);
        end

        // ---- ROBUST (V9): SW_ISP, and the HW_ISP drop path (long UART answer) ----
        if (full || v9) begin
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_ROBUST, 642, 1);
            detect(`ISP_EXEC_SW_ISP, `ISP_MODE_ROBUST, 1283, 4);
            detect(`ISP_EXEC_HW_ISP, `ISP_MODE_ROBUST, 1, 4);         // page limit -> drop
        end

        if (errors == 0) $display("ALL tb_soc_isp CHECKS PASSED (%0d checks, %0d cycles)", checks, cyc);
        else             $display("FAIL tb_soc_isp: %0d errors in %0d checks", errors, checks);
        $finish;
    end
endmodule
