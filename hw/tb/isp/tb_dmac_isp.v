//==============================================================================
// tb_dmac_isp - P4 T4.5 testbench (SPEC/parts/P4 "Done when", first item)
//
//   DMAC (I3)  --memory port (I4)-->  flash_emu (P2)
//              --IO_PORT1 (I5)---->   isp_accel (P3)
//
// The testbench plays the HW_ISP firmware (I2 4, I3 2, 03-architecture 4):
//   flash <- samples.memh ; DMA FLASH_CTRL.CLOSE_PAGES ; ACCEL RESET, COEF
//   per page j: [ADAPTIVE] ARM_STATS, DMA page (PSEL=1), wait DMA idle + DONE,
//               SUM -> tau = tau_from_sum(SUM, K)   (same formula as firmware)
//               TAU, ARM_DETECT, DMA page again, wait, pop all events
//   last page:  FLUSH, pop
// and checks
//   * the first transfer of every page starts exactly TR_CYCLES late
//     (first I5 word TR_CYCLES + 1 clocks after the start, I4 2)
//   * the second transfer of the same page has no wait and moves
//     1 word / clock (1024 I5 words on 1024 consecutive clocks)
//   * SUM / tau per page = _pages.csv, events (page, pos, peak) = expected csv,
//     DROP = sum of drop
//   * DMA BUSY = 0 at the clock of the last I5 word (I3 3)
//
// plusargs: +VDIR=vectors +SET=STAT +MODE=1 +P=1283 +NPAGES=64
//==============================================================================
`timescale 1ns / 1ps
`include "isp_defs.vh"

module tb_dmac_isp;

    localparam NW    = `ISP_PAGE_WORDS;
    localparam NT    = `ISP_NTAPS;
    localparam AW    = `ISP_FLASH_WORD_AW;
    localparam TR    = `ISP_TR_CYCLES;
    localparam MAXEV = 8192;
    localparam MAXPG = `ISP_FLASH_PAGES;

    reg clk = 1'b0, rst = 1'b1;
    always #10 clk = ~clk;                       // 50 MHz
    integer cyc = 0;
    always @(posedge clk) cyc <= cyc + 1;

    //--------------------------------------------------------------------------
    // DMAC CSR bus (MMIO side of AHB_slave_wrapper)
    //--------------------------------------------------------------------------
    reg  [31:0]   bus_din = 0;
    reg  [3:0]    bus_wea = 0;
    reg           bus_en = 0;
    reg  [AW-1:0] bus_addr = 0;
    wire [31:0]   bus_dout;
    wire          dma_active;

    wire [31:0]   fl_dout, fl_din;
    wire          fl_rdy, fl_en, fl_close;
    wire [3:0]    fl_wbe;
    wire [AW-1:0] fl_addr;
    wire [31:0]   s_din, s_dout;
    wire [3:0]    s_wea;
    wire          s_en;
    wire [AW-1:0] s_addr;
    wire          p0_en;

    DMAC #(.AWIDTH(AW)) u_dma (
        .clk(clk), .rst(rst), .O_DMA_ACTIVE(dma_active),
        .I_BUS_DIN(bus_din), .I_BUS_WEA(bus_wea), .I_BUS_EN(bus_en),
        .I_BUS_ADDR(bus_addr), .O_BUS_DOUT(bus_dout),
        .I_DMEM_DOUT(fl_dout), .I_DMEM_RDY(fl_rdy), .O_DMEM_DIN(fl_din), .O_DMEM_WEA(fl_wbe),
        .O_DMEM_EN(fl_en), .O_DMEM_ADDR(fl_addr),
        .O_IO_PORT0_DIN(), .O_IO_PORT0_WEA(), .O_IO_PORT0_EN(p0_en),
        .O_IO_PORT0_ADDR(), .I_IO_PORT0_DOUT(32'h0),
        .O_IO_PORT1_DIN(s_din), .O_IO_PORT1_WEA(s_wea), .O_IO_PORT1_EN(s_en),
        .O_IO_PORT1_ADDR(s_addr), .I_IO_PORT1_DOUT(s_dout),
        .O_FLASH_CLOSE(fl_close)
    );

    wire [31:0] f_hrdata;
    wire        f_hready, f_hresp;
    flash_emu u_flash (
        .clk(clk), .rst(rst),
        .HSEL(1'b0), .HREADY(1'b1), .HWRITE(1'b0), .HADDR(32'h0), .HWDATA(32'h0),
        .HTRANS(2'b00), .HSIZE(3'b010), .HREADYOUT(f_hready), .HRESP(f_hresp), .HRDATA(f_hrdata),
        .dma_en(fl_en), .dma_wbe(fl_wbe), .dma_addr(fl_addr), .dma_din(fl_din),
        .dma_dout(fl_dout), .dma_rdy(fl_rdy), .close_pages(fl_close)
    );

    //--------------------------------------------------------------------------
    // accelerator (AHB slave on its own bus, P03 core bus timing)
    //--------------------------------------------------------------------------
    reg         HSEL = 1'b0, HWRITE = 1'b0;
    reg  [1:0]  HTRANS = 2'b00;
    reg  [31:0] HADDR = 32'h0, HWDATA = 32'h0;
    wire        HREADYOUT, HRESP;
    wire [31:0] HRDATA;

    isp_accel u_acc (
        .clk(clk), .rst(rst),
        .HSEL(HSEL), .HREADY(HREADYOUT), .HWRITE(HWRITE), .HADDR(HADDR),
        .HWDATA(HWDATA), .HTRANS(HTRANS), .HSIZE(3'b010),
        .HREADYOUT(HREADYOUT), .HRESP(HRESP), .HRDATA(HRDATA),
        .s_en(s_en), .s_wea(s_wea), .s_addr(s_addr[15:0]), .s_din(s_din), .s_dout(s_dout)
    );

    //--------------------------------------------------------------------------
    // bus tasks
    //--------------------------------------------------------------------------
    localparam [AW-1:0] R_CTRL = `ISP_DMA_REG0 >> 2, R_LEN = `ISP_DMA_LEN >> 2,
                        R_SRC  = `ISP_DMA_SRC  >> 2, R_DST = `ISP_DMA_DST >> 2,
                        R_FL   = `ISP_DMA_FLASH_CTRL >> 2;

    task dma_wr(input [AW-1:0] a, input [31:0] d);
        begin
            @(negedge clk); bus_en = 1; bus_wea = 4'hF; bus_addr = a; bus_din = d;
            @(negedge clk); bus_en = 0; bus_wea = 0;
        end
    endtask
    task dma_rd(input [AW-1:0] a, output [31:0] d);
        begin
            @(negedge clk); bus_en = 1; bus_wea = 0; bus_addr = a;
            @(negedge clk); bus_en = 0; d = bus_dout;
        end
    endtask

    // core-like store: address phase HTRANS=IDLE, data next clock
    task acc_wr(input [31:0] off, input [31:0] d);
        begin
            @(negedge clk); HSEL = 1; HWRITE = 1; HTRANS = 2'b00; HADDR = `ISP_ADDR_ACCEL + off;
            @(negedge clk); HWDATA = d; HWRITE = 0; HSEL = 0; HTRANS = 2'b00;
        end
    endtask
    task acc_rd(input [31:0] off, output [31:0] d);
        begin
            @(negedge clk); HSEL = 1; HWRITE = 0; HTRANS = 2'b10; HADDR = `ISP_ADDR_ACCEL + off;
            @(negedge clk); HSEL = 0; HTRANS = 2'b00; d = HRDATA;
        end
    endtask

    //--------------------------------------------------------------------------
    // vectors
    //--------------------------------------------------------------------------
    reg [8*256:1] vdir, set_name, stem, fname, line;
    integer mode, pval, npages;
    integer coefv [0:NT-1];
    integer exp_pg [0:MAXEV-1], exp_pos [0:MAXEV-1], exp_pk [0:MAXEV-1];
    integer n_exp;
    integer exp_sum [0:MAXPG-1], exp_tau [0:MAXPG-1], exp_nev [0:MAXPG-1], exp_drop [0:MAXPG-1];
    integer errors = 0, ei = 0;

    task fail(input [8*48:1] what, input [31:0] got, input [31:0] expv);
        begin
            errors = errors + 1;
            if (errors <= 20)
                $display("  MISMATCH %0s: got %0d (0x%h) exp %0d (0x%h) @cyc %0d",
                         what, got, got, expv, expv, cyc);
        end
    endtask
    task check(input [31:0] got, input [31:0] expv, input [8*48:1] what);
        begin
            if (got !== expv) fail(what, got, expv);
        end
    endtask

    task load_vectors;
        integer fd, r, a, b, c, d, e, k;
        begin
            $sformat(fname, "%0s/%0s/samples.memh", vdir, set_name);
            $readmemh(fname, u_flash.mem);                      // flash <- samples.memh
            $sformat(fname, "%0s/%0s/coef.txt", vdir, set_name);
            fd = $fopen(fname, "r");
            if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            for (k = 0; k < NT; k = k + 1) r = $fscanf(fd, "%d", coefv[k]);
            $fclose(fd);
            if (mode == `ISP_MODE_ADAPTIVE)
                $sformat(stem, "expected_ADAPTIVE_K%0d_0_%0d", pval, npages);
            else
                $sformat(stem, "expected_FIXED_T%0d_0_%0d", pval, npages);
            $sformat(fname, "%0s/%0s/%0s.csv", vdir, set_name, stem);
            fd = $fopen(fname, "r");
            if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            if ($fgets(line, fd) == 0) begin $display("FATAL: empty file %0s", fname); $finish; end
            n_exp = 0;
            while ($fscanf(fd, "%d,%d,%d\n", a, b, c) == 3) begin
                exp_pg[n_exp] = a; exp_pos[n_exp] = b; exp_pk[n_exp] = c;
                n_exp = n_exp + 1;
            end
            $fclose(fd);
            $sformat(fname, "%0s/%0s/%0s_pages.csv", vdir, set_name, stem);
            fd = $fopen(fname, "r");
            if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            if ($fgets(line, fd) == 0) begin $display("FATAL: empty file %0s", fname); $finish; end
            k = 0;
            while ($fscanf(fd, "%d,%d,%d,%d,%d\n", a, b, c, d, e) == 5) begin
                exp_sum[a] = b; exp_tau[a] = c; exp_nev[a] = d; exp_drop[a] = e;
                k = k + 1;
            end
            $fclose(fd);
            if (k != npages) begin $display("FATAL: %0s has %0d pages", fname, k); $finish; end
        end
    endtask

    // 02-algorithm 3.3 (same formula as fw tau_from_sum)
    function [31:0] tau_from_sum(input [31:0] sum, input [15:0] K);
        reg [31:0] m;
        begin
            m = sum >> `ISP_PAGE_SAMPLES_LOG2;
            tau_from_sum = (K * m) >> `ISP_K_FRAC_BITS;
        end
    endfunction

    //--------------------------------------------------------------------------
    // I5 stream monitor: words, first-word delay, consecutive clocks
    //--------------------------------------------------------------------------
    integer t_start, t_first, nwords, run, max_run, last_wcyc;
    reg     armed_mon = 0;
    always @(posedge clk) if (armed_mon) begin
        if (s_en && s_wea != 0) begin
            if (nwords == 0) t_first = cyc;
            run = (nwords > 0 && last_wcyc == cyc - 1) ? run + 1 : 1;
            if (run > max_run) max_run = run;
            last_wcyc = cyc;
            nwords = nwords + 1;
        end
        if (p0_en) begin
            errors = errors + 1;
            $display("  MISMATCH IO_PORT0 EN while PSEL = 1 @cyc %0d", cyc);
        end
        // I3 3: BUSY = 0 from the clock edge that writes the last word
        if (nwords == NW && last_wcyc == cyc - 1 && dma_active) begin
            errors = errors + 1;
            $display("  MISMATCH DMA BUSY still 1 after the last I5 word @cyc %0d", cyc);
        end
        if (nwords > 0 && nwords < NW && !dma_active) begin
            errors = errors + 1;
            $display("  MISMATCH DMA BUSY = 0 before the last word @cyc %0d", cyc);
        end
    end

    // DMA one page to the accelerator, PSEL = 1 (I3 2). Returns the delay of
    // the first word and the longest 1 word/clock run.
    task dma_page(input integer page, output integer delay, output integer longest);
        reg [31:0] rd;
        integer t_end;
        begin
            nwords = 0; run = 0; max_run = 0; armed_mon = 1;
            dma_wr(R_LEN, NW);
            dma_wr(R_SRC, `ISP_ADDR_FLASH + page * `ISP_PAGE_BYTES);
            dma_wr(R_DST, 0);
            @(negedge clk); bus_en = 1; bus_wea = 4'hF; bus_addr = R_CTRL;
            bus_din = `ISP_DMA_EN | `ISP_DMA_PSEL;
            t_start = cyc;                                   // posedge that writes EN
            @(negedge clk); bus_en = 0; bus_wea = 0;
            rd = 1;
            while (rd[0]) dma_rd(R_CTRL, rd);
            armed_mon = 0;
            check(nwords, NW, "I5 words per transfer");
            delay = t_first - t_start;
            longest = max_run;
        end
    endtask

    task wait_done;
        reg [31:0] st;
        integer n;
        begin
            st = 0; n = 0;
            while (!(st & `ISP_ACCEL_ST_DONE)) begin
                acc_rd(`ISP_ACCEL_STATUS, st);
                n = n + 1;
                if (n > 1000) begin $display("FATAL: accel DONE timeout"); $finish; end
            end
        end
    endtask

    task pop_all(input integer j);
        reg [31:0] cnt, pos, pk;
        begin
            acc_rd(`ISP_ACCEL_EVCNT, cnt);
            while (cnt != 0) begin
                acc_rd(`ISP_ACCEL_EV_POS, pos);
                acc_rd(`ISP_ACCEL_EV_PEAK, pk);
                acc_wr(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_POP);
                if (ei < n_exp) begin
                    check(j, exp_pg[ei], "event page");
                    check(pos, exp_pos[ei], "event pos");
                    check(pk, exp_pk[ei], "event peak");
                end else
                    fail("extra event pos", pos, 0);
                ei = ei + 1;
                acc_rd(`ISP_ACCEL_EVCNT, cnt);
            end
        end
    endtask

    integer j, k, d1, r1, d2, r2, ndrop, max_d1, min_r2;
    reg [31:0] sum, tau, rdv;

    initial begin
        if (!$value$plusargs("VDIR=%s", vdir))     vdir = "vectors";
        if (!$value$plusargs("SET=%s", set_name))  set_name = "STAT";
        if (!$value$plusargs("MODE=%d", mode))     mode = `ISP_MODE_ADAPTIVE;
        if (!$value$plusargs("P=%d", pval))        pval = 1283;
        if (!$value$plusargs("NPAGES=%d", npages)) npages = 4;
        load_vectors;

        repeat (4) @(negedge clk); rst = 0;
        repeat (2) @(negedge clk);

        // request start (03-architecture 4)
        dma_wr(R_FL, `ISP_DMA_CLOSE_PAGES);
        acc_wr(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
        for (k = 0; k < NT; k = k + 1) acc_wr(`ISP_ACCEL_COEF0 + 4 * k, coefv[k]);

        max_d1 = 0; min_r2 = NW;
        for (j = 0; j < npages; j = j + 1) begin
            if (mode == `ISP_MODE_ADAPTIVE) begin
                acc_wr(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_STATS);
                dma_page(j, d1, r1);
                wait_done;
                acc_rd(`ISP_ACCEL_SUM, sum);
                check(sum, exp_sum[j], "page SUM (pass 1)");
                tau = tau_from_sum(sum, pval);
            end else begin
                tau = pval;
            end
            check(tau, exp_tau[j], "page tau");
            acc_wr(`ISP_ACCEL_TAU, tau);
            acc_wr(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
            if (mode == `ISP_MODE_ADAPTIVE) begin
                dma_page(j, d2, r2);                            // same page: open
            end else begin
                dma_page(j, d1, r1);                            // FIXED: first and only pass
                d2 = -1; r2 = NW;
            end
            wait_done;
            if (mode != `ISP_MODE_ADAPTIVE) begin
                acc_rd(`ISP_ACCEL_SUM, sum);
                check(sum, exp_sum[j], "page SUM (FIXED pass)");
            end
            // tR on the first transfer of the page: first word TR + 1 clocks
            // after the EN write (write edge -> first request clock -> TR clocks)
            check(d1, TR + 2, "first word delay (new page)");
            if (d1 > max_d1) max_d1 = d1;
            if (mode == `ISP_MODE_ADAPTIVE) begin
                check(d2, 2, "first word delay (open page)");
                check(r2, NW, "second pass: 1 word / clock");
                if (r2 < min_r2) min_r2 = r2;
            end
            pop_all(j);
            if (j == npages - 1) begin
                acc_wr(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
                pop_all(j);
            end
        end
        check(ei, n_exp, "event count");
        acc_rd(`ISP_ACCEL_DROP, rdv);
        ndrop = 0;
        for (j = 0; j < npages; j = j + 1) ndrop = ndrop + exp_drop[j];
        check(rdv, ndrop, "DROP");

        if (errors == 0 && mode == `ISP_MODE_ADAPTIVE)
            $display("PASS %0s/%0s : %0d pages, %0d events, drop %0d, first word +%0d clk (new page), second pass %0d words in a row",
                     set_name, stem, npages, ei, ndrop, max_d1, min_r2);
        else if (errors == 0)
            $display("PASS %0s/%0s : %0d pages, %0d events, drop %0d, first word +%0d clk (new page)",
                     set_name, stem, npages, ei, ndrop, max_d1);
        else
            $display("FAIL %0s/%0s : %0d errors", set_name, stem, errors);
        $finish;
    end
endmodule
