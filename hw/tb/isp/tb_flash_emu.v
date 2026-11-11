// tb_flash_emu: P2 "Done when" checks (SPEC/parts/P2, I4, I6).
// Runs with the real TR_CYCLES (`ISP_TR_CYCLES).
// AHB master mimics the P03 core: store address phase has HWRITE=1 and
// HTRANS=IDLE, write data one clock later; load address phase has HTRANS=NONSEQ.
// Run from the repo root (reads vectors/STAT/samples.memh) via run_tb_flash_emu.sh.
`timescale 1ns/1ps
`include "isp_defs.vh"

module tb_flash_emu;

    localparam TR    = `ISP_TR_CYCLES;
    localparam AW    = `ISP_FLASH_WORD_AW;
    localparam DEPTH = `ISP_FLASH_BYTES / 4;
    localparam PWORD = `ISP_PAGE_WORDS;
    localparam PBYTE = `ISP_PAGE_BYTES;
    localparam NPAGE = `ISP_FLASH_PAGES;
    localparam [31:0] BASE = `ISP_ADDR_FLASH;

    localparam [1:0] IDLE = 2'b00, NONSEQ = 2'b10;
    localparam [2:0] SZ_B = 3'b000, SZ_H = 3'b001, SZ_W = 3'b010;

    reg clk = 1'b0;
    reg rst = 1'b1;
    always #10 clk = ~clk;   // 50 MHz

    // AHB
    reg         HSEL = 1'b0, HWRITE = 1'b0;
    reg  [31:0] HADDR = 32'd0, HWDATA = 32'd0;
    reg  [1:0]  HTRANS = IDLE;
    reg  [2:0]  HSIZE = SZ_W;
    wire        HREADYOUT, HRESP;
    wire [31:0] HRDATA;
    wire        HREADY = HREADYOUT;   // only slave on this bus

    // DMA
    reg           dma_en = 1'b0;
    reg  [3:0]    dma_wbe = 4'b0;
    reg  [AW-1:0] dma_addr = {AW{1'b0}};
    reg  [31:0]   dma_din = 32'd0;
    wire [31:0]   dma_dout;
    wire          dma_rdy;

    reg close_pages = 1'b0;

    flash_emu dut (
        .clk(clk), .rst(rst),
        .HSEL(HSEL), .HREADY(HREADY), .HWRITE(HWRITE), .HADDR(HADDR), .HWDATA(HWDATA),
        .HTRANS(HTRANS), .HSIZE(HSIZE), .HREADYOUT(HREADYOUT), .HRESP(HRESP), .HRDATA(HRDATA),
        .dma_en(dma_en), .dma_wbe(dma_wbe), .dma_addr(dma_addr), .dma_din(dma_din),
        .dma_dout(dma_dout), .dma_rdy(dma_rdy),
        .close_pages(close_pages)
    );

    // expected memory image
    reg [31:0] img [0:DEPTH-1];
    reg [31:0] smp [0:DEPTH-1];

    // ------------------------------------------------------------------
    // check bookkeeping
    // ------------------------------------------------------------------
    integer n_fail_total = 0;
    integer cur_fail = 0;
    integer n_checks = 0;

    task begin_check; begin cur_fail = 0; end endtask
    task end_check(input [8*100-1:0] name);
        begin
            n_checks = n_checks + 1;
            if (cur_fail == 0) $display("PASS  %0s", name);
            else begin
                $display("FAIL  %0s  (%0d errors)", name, cur_fail);
                n_fail_total = n_fail_total + 1;
            end
        end
    endtask
    task err(input [8*96-1:0] msg, input [31:0] a, input [31:0] got, input [31:0] exp);
        begin
            if (cur_fail < 8) $display("   ERR %0s a=%h got=%h exp=%h", msg, a, got, exp);
            cur_fail = cur_fail + 1;
        end
    endtask

    // HRESP must always be OKAY
    integer hresp_bad = 0;
    always @(posedge clk) if (!rst && HRESP !== 1'b0) hresp_bad = hresp_bad + 1;

    // ------------------------------------------------------------------
    // AHB master (one "beat" = one address phase)
    // After beat k returns, the data phase of beat k-1 has finished:
    //   last_rdata = HRDATA of beat k-1, last_wait = HREADYOUT=0 clocks in it.
    // ------------------------------------------------------------------
    reg  [31:0] pend_wdata = 32'd0;   // goes on HWDATA in the next beat (P03: registered)
    reg  [31:0] last_rdata;
    integer     last_wait;

    task beat(input sel, input wr, input [1:0] trans, input [31:0] addr,
              input [2:0] size, input [31:0] wdata);
        reg done;
        begin
            HSEL = sel; HWRITE = wr; HTRANS = trans; HADDR = addr; HSIZE = size;
            HWDATA = pend_wdata;
            pend_wdata = wdata;
            last_wait = 0;
            done = 1'b0;
            while (!done) begin
                @(negedge clk);
                if (HREADY) begin
                    last_rdata = HRDATA;
                    done = 1'b1;
                end else begin
                    last_wait = last_wait + 1;
                end
                @(posedge clk); #1;
            end
        end
    endtask

    // core-like store / load / idle / ALU-address beats
    task ahb_sw(input [31:0] off, input [31:0] d);
        beat(1'b1, 1'b1, IDLE, BASE + off, SZ_W, d);
    endtask
    task ahb_sh(input [31:0] off, input [15:0] d);
        beat(1'b1, 1'b1, IDLE, BASE + off, SZ_H, {d, d});   // lane-aligned data
    endtask
    task ahb_sb(input [31:0] off, input [7:0] d);
        beat(1'b1, 1'b1, IDLE, BASE + off, SZ_B, {d, d, d, d});
    endtask
    task ahb_lw(input [31:0] off);
        beat(1'b1, 1'b0, NONSEQ, BASE + off, SZ_W, 32'd0);
    endtask
    task ahb_alu(input [31:0] off);     // core puts an ALU result on HADDR, no transfer
        beat(1'b1, 1'b0, IDLE, BASE + off, SZ_W, 32'd0);
    endtask
    task ahb_idle;                       // address outside flash
        beat(1'b0, 1'b0, IDLE, 32'h1000_0000, SZ_W, 32'd0);
    endtask

    // single load with its data phase: returns data and wait count
    reg  [31:0] rd_val;
    integer     rd_wait;
    task ahb_read1(input [31:0] off);
        begin
            ahb_lw(off);
            ahb_idle;
            rd_val = last_rdata;
            rd_wait = last_wait;
        end
    endtask

    // ------------------------------------------------------------------
    // DMA requester (I4 rules: hold address until accepted)
    // ------------------------------------------------------------------
    integer d_wait_first;   // rdy=0 clocks before the first accept
    integer d_wait_after;   // rdy=0 clocks after the first accept
    integer d_clocks;

    // read n words from word address a; check data at c+1
    task dma_read(input [AW-1:0] a, input integer n);
        integer i;
        reg acc, got_first;
        reg [AW-1:0] ac;
        begin
            dma_en = 1'b1; dma_wbe = 4'b0; dma_addr = a;
            i = 0; d_wait_first = 0; d_wait_after = 0; d_clocks = 0; got_first = 1'b0;
            while (i < n) begin
                @(negedge clk);
                acc = dma_rdy;
                ac  = dma_addr;
                d_clocks = d_clocks + 1;
                if (!acc) begin
                    if (got_first) d_wait_after = d_wait_after + 1;
                    else           d_wait_first = d_wait_first + 1;
                end
                @(posedge clk); #1;
                if (acc) begin
                    got_first = 1'b1;
                    if (dma_dout !== img[ac]) err("dma read data", {16'd0, ac}, dma_dout, img[ac]);
                    i = i + 1;
                    dma_addr = dma_addr + 1'b1;
                end
            end
            dma_en = 1'b0;
        end
    endtask

    // one write; returns rdy seen in the request clock (1 = accepted immediately)
    reg d_wr_rdy0;
    integer d_wr_wait;
    task dma_write(input [AW-1:0] a, input [3:0] be, input [31:0] d);
        reg acc;
        integer b;
        begin
            dma_en = 1'b1; dma_wbe = be; dma_addr = a; dma_din = d;
            acc = 1'b0; d_wr_wait = 0;
            @(negedge clk);
            d_wr_rdy0 = dma_rdy;
            while (!acc) begin
                if (dma_rdy) acc = 1'b1; else d_wr_wait = d_wr_wait + 1;
                @(posedge clk); #1;
                if (!acc) @(negedge clk);
            end
            for (b = 0; b < 4; b = b + 1)
                if (be[b]) img[a][b*8 +: 8] = d[b*8 +: 8];
            dma_en = 1'b0; dma_wbe = 4'b0;
        end
    endtask

    task pulse_close;
        begin
            close_pages = 1'b1;
            @(posedge clk); #1;
            close_pages = 1'b0;
        end
    endtask

    function [31:0] poff(input integer page, input integer word);   // byte offset
        poff = page * PBYTE + word * 4;
    endfunction
    function [AW-1:0] pw(input integer page, input integer word);   // DMA word address
        pw = page * PWORD + word;
    endfunction

    // ------------------------------------------------------------------
    reg [8*512-1:0] memh_path;
    integer i, p, w, cnt, cnt2, errs_before;
    reg [31:0] v;

    initial begin
        if (!$value$plusargs("MEMH=%s", memh_path)) memh_path = "vectors/STAT/samples.memh";
        $readmemh(memh_path, smp);
        for (i = 0; i < DEPTH; i = i + 1) img[i] = 32'd0;

        repeat (3) @(posedge clk);
        #1 rst = 1'b0;
        @(posedge clk); #1;

        // ---- reset state
        begin_check;
        if (HREADYOUT !== 1'b1) err("HREADYOUT after reset", 0, HREADYOUT, 1);
        dma_addr = 0; dma_wbe = 4'b0; #1;
        if (dma_rdy !== 1'b0) err("dma_rdy read, no open page", 0, dma_rdy, 0);
        dma_wbe = 4'hF; #1;
        if (dma_rdy !== 1'b1) err("dma_rdy write, no open page", 0, dma_rdy, 1);
        dma_wbe = 4'h0;
        end_check("reset: HREADYOUT=1, DMA read not ready (no open page), DMA write ready");

        // ---- load all of samples.memh through AHB (back-to-back sw, no wait)
        begin_check;
        cnt = 0;
        for (i = 0; i < DEPTH; i = i + 1) begin
            ahb_sw(i * 4, smp[i]);
            img[i] = smp[i];
            if (i > 0 && last_wait != 0) cnt = cnt + 1;
        end
        ahb_idle;   // data phase of the last sw
        if (last_wait != 0) cnt = cnt + 1;
        if (cnt != 0) err("AHB write waits", 0, cnt, 0);
        end_check("AHB load 65536 words (sw, HTRANS=IDLE in address phase), 0 wait");

        // ---- AHB read-back: first word of a page waits exactly TR, rest 0
        begin_check;
        cnt = 0; cnt2 = 0;
        ahb_lw(0);
        for (i = 1; i <= DEPTH; i = i + 1) begin
            if (i < DEPTH) ahb_lw(i * 4); else ahb_idle;
            if (last_rdata !== img[i-1]) err("AHB read data", (i-1)*4, last_rdata, img[i-1]);
            if (((i-1) % PWORD) == 0) begin
                if (last_wait != TR) begin err("AHB tR wait", (i-1)*4, last_wait, TR); cnt = cnt + 1; end
            end else if (last_wait != 0) begin
                err("AHB same-page wait", (i-1)*4, last_wait, 0); cnt2 = cnt2 + 1;
            end
        end
        end_check("AHB read-back all 65536 words match samples.memh");
        begin_check;
        if (cnt != 0) err("pages with wrong tR", 0, cnt, 0);
        end_check("AHB new page: HREADYOUT=0 for exactly TR_CYCLES clocks (all 64 pages)");
        begin_check;
        if (cnt2 != 0) err("same-page reads with wait", 0, cnt2, 0);
        end_check("AHB same-page back-to-back reads: 0 wait");

        // ---- DMA read-back (AHB reads above opened no DMA page)
        begin_check; cnt = 0; cnt2 = 0;
        errs_before = 0;
        for (p = 0; p < NPAGE; p = p + 1) begin
            dma_read(pw(p, 0), PWORD);
            if (d_wait_first != TR) begin cnt = cnt + 1; err("DMA tR", p, d_wait_first, TR); end
            if (d_wait_after != 0 || d_clocks != TR + PWORD) begin
                cnt2 = cnt2 + 1; err("DMA stream clocks", p, d_clocks, TR + PWORD);
            end
        end
        end_check("DMA read-back all 65536 words match samples.memh (data at c+1)");
        begin_check;
        if (cnt != 0) err("pages with wrong DMA tR", 0, cnt, 0);
        end_check("DMA new page: dma_rdy=0 for exactly TR_CYCLES clocks incl. first request clock");
        begin_check;
        if (cnt2 != 0) err("pages not streamed at 1 word/clock", 0, cnt2, 0);
        end_check("DMA same-page back-to-back reads: 1 word/clock (1024 words in 1024 clocks)");

        // ---- DMA reload: write a new pattern via DMA (no page open needed), read via both ports
        begin_check;
        pulse_close;
        cnt = 0;
        for (i = 0; i < DEPTH; i = i + 1) begin
            dma_write(i, 4'hF, ~smp[i] ^ (i * 32'h9E37_79B9));
            if (!d_wr_rdy0) cnt = cnt + 1;
        end
        if (cnt != 0) err("DMA writes not accepted at once", 0, cnt, 0);
        // AHB check of the whole image
        ahb_lw(0);
        for (i = 1; i <= DEPTH; i = i + 1) begin
            if (i < DEPTH) ahb_lw(i * 4); else ahb_idle;
            if (last_rdata !== img[i-1]) err("AHB read after DMA reload", (i-1)*4, last_rdata, img[i-1]);
        end
        for (p = 0; p < NPAGE; p = p + 1) dma_read(pw(p, 0), PWORD);
        end_check("DMA reload 65536 words (rdy=1, no tR) then AHB and DMA read-back match");

        // ---- AHB reload with samples again (restores image), spot-check both ports
        begin_check;
        for (i = 0; i < DEPTH; i = i + 1) begin ahb_sw(i * 4, smp[i]); img[i] = smp[i]; end
        ahb_idle;
        for (p = 0; p < NPAGE; p = p + 7) dma_read(pw(p, 0), PWORD);
        for (p = 0; p < NPAGE; p = p + 5) for (w = 0; w < PWORD; w = w + 97) begin
            ahb_read1(poff(p, w));
            if (rd_val !== img[pw(p, w)]) err("AHB spot", poff(p, w), rd_val, img[pw(p, w)]);
        end
        end_check("AHB reload samples.memh, re-read through DMA and AHB");

        // ---- per-port independence
        begin_check;
        pulse_close;
        ahb_read1(poff(3, 0));                       // AHB opens 3
        if (rd_wait != TR) err("AHB open 3", 3, rd_wait, TR);
        dma_read(pw(3, 0), 4);                       // DMA must still pay tR for 3
        if (d_wait_first != TR) err("DMA page 3 opened by AHB?", 3, d_wait_first, TR);
        dma_read(pw(5, 0), 4);                       // DMA opens 5
        if (d_wait_first != TR) err("DMA open 5", 5, d_wait_first, TR);
        ahb_read1(poff(3, 10));                      // AHB still has 3
        if (rd_wait != 0) err("AHB page 3 closed by DMA?", 3, rd_wait, 0);
        ahb_read1(poff(5, 1));                       // AHB does not get DMA's 5
        if (rd_wait != TR) err("AHB page 5 opened by DMA?", 5, rd_wait, TR);
        dma_read(pw(5, 100), 8);                     // DMA still has 5 after AHB moved to 5
        if (d_wait_first != 0) err("DMA page 5 lost", 5, d_wait_first, 0);
        ahb_read1(poff(9, 0));                       // AHB moves to 9
        dma_read(pw(5, 200), 8);
        if (d_wait_first != 0) err("DMA page 5 lost after AHB moved", 5, d_wait_first, 0);
        dma_read(pw(7, 0), 2);                       // DMA moves to 7
        ahb_read1(poff(9, 5));
        if (rd_wait != 0) err("AHB page 9 lost after DMA moved", 9, rd_wait, 0);
        end_check("per-port open page: one port opening a page leaves the other port's page");

        // ---- close_pages closes both
        begin_check;
        ahb_read1(poff(9, 6));
        if (rd_wait != 0) err("AHB 9 not open before close", 9, rd_wait, 0);
        dma_read(pw(7, 1), 2);
        if (d_wait_first != 0) err("DMA 7 not open before close", 7, d_wait_first, 0);
        pulse_close;
        ahb_read1(poff(9, 6));
        if (rd_wait != TR) err("AHB 9 after close", 9, rd_wait, TR);
        dma_read(pw(7, 1), 2);
        if (d_wait_first != TR) err("DMA 7 after close", 7, d_wait_first, TR);
        end_check("close_pages: same page read again on both ports pays tR again");

        // ---- writes do not change the open page
        begin_check;
        ahb_read1(poff(9, 0));                               // AHB has 9
        if (rd_wait != 0) err("AHB 9 open", 9, rd_wait, 0);
        ahb_sw(poff(20, 3), 32'hA5A5_0001); img[pw(20, 3)] = 32'hA5A5_0001;
        ahb_sh(poff(21, 1) + 2, 16'hBEEF); img[pw(21, 1)][31:16] = 16'hBEEF;
        ahb_sb(poff(22, 2) + 1, 8'h3C);    img[pw(22, 2)][15:8]  = 8'h3C;
        if (last_wait != 0) err("AHB write wait", 0, last_wait, 0);
        ahb_idle;
        if (last_wait != 0) err("AHB write wait", 0, last_wait, 0);
        ahb_read1(poff(9, 1));
        if (rd_wait != 0) err("AHB page changed by AHB write", 9, rd_wait, 0);
        ahb_read1(poff(20, 3));
        if (rd_wait != TR) err("AHB written page not opened by read", 20, rd_wait, TR);
        if (rd_val !== img[pw(20, 3)]) err("AHB written value", poff(20, 3), rd_val, img[pw(20, 3)]);
        // DMA side
        dma_read(pw(7, 2), 2);                               // DMA has 7
        dma_write(pw(30, 4), 4'hF, 32'h1234_5678);
        if (!d_wr_rdy0) err("DMA write to closed page not ready", 30, d_wr_rdy0, 1);
        dma_read(pw(7, 3), 2);
        if (d_wait_first != 0) err("DMA page changed by DMA write", 7, d_wait_first, 0);
        dma_read(pw(30, 4), 1);
        if (d_wait_first != TR) err("DMA written page not opened by read", 30, d_wait_first, TR);
        // AHB write to the DMA's open page / DMA write does not touch AHB page
        ahb_read1(poff(20, 4));
        if (rd_wait != 0) err("AHB page changed by DMA write", 20, rd_wait, 0);
        end_check("writes (AHB sw/sh/sb, DMA) do not change either open page, no wait");

        // ---- DMA busy: writes are not accepted during tR, dout held over a write
        begin_check;
        dma_read(pw(30, 5), 1);
        v = dma_dout;
        dma_write(pw(30, 6), 4'hF, 32'hCAFE_0006);           // accepted write, no read
        if (dma_dout !== v) err("dma_dout changed by write", 30, dma_dout, v);
        // start tR on page 40, then present a write during busy
        dma_en = 1'b1; dma_wbe = 4'b0; dma_addr = pw(40, 0);
        @(posedge clk); #1;                                   // first request clock (not accepted)
        dma_wbe = 4'hF; dma_addr = pw(41, 0); dma_din = 32'h0BAD_0BAD;
        cnt = 0;
        while (!dma_rdy) begin @(posedge clk); #1; cnt = cnt + 1; end
        if (cnt != TR - 1) err("busy clocks", 40, cnt, TR - 1);
        if (dma_dout !== v) err("dma_dout changed during tR", 40, dma_dout, v);
        dma_en = 1'b0; dma_wbe = 4'b0;                        // drop the write
        dma_read(pw(40, 0), 4);                               // 40 is now open
        if (d_wait_first != 0) err("DMA page 40 not open after tR", 40, d_wait_first, 0);
        dma_read(pw(41, 0), 1);                               // write was never accepted
        if (dma_dout !== img[pw(41, 0)]) err("write during busy leaked", 41, dma_dout, img[pw(41, 0)]);
        end_check("DMA busy: rdy=0 for writes too, TR-1 busy clocks, dout holds until next read");

        // ---- sw then lw (core back-to-back) returns the new value
        begin_check;
        ahb_read1(poff(9, 0));                                // AHB page 9 open
        // same word
        ahb_sw(poff(9, 10), 32'h1111_2222); img[pw(9, 10)] = 32'h1111_2222;
        ahb_lw(poff(9, 10));
        ahb_idle;
        if (last_rdata !== img[pw(9, 10)]) err("sw;lw same word", poff(9, 10), last_rdata, img[pw(9, 10)]);
        if (last_wait > 1) err("sw;lw same word wait", 0, last_wait, 1);
        // different word, same page
        ahb_sw(poff(9, 11), 32'h3333_4444); img[pw(9, 11)] = 32'h3333_4444;
        ahb_lw(poff(9, 12));
        ahb_idle;
        if (last_rdata !== img[pw(9, 12)]) err("sw;lw other word", poff(9, 12), last_rdata, img[pw(9, 12)]);
        if (last_wait > 1) err("sw;lw other word wait", 0, last_wait, 1);
        ahb_read1(poff(9, 11));
        if (rd_val !== img[pw(9, 11)]) err("sw value kept", poff(9, 11), rd_val, img[pw(9, 11)]);
        // sw;lw;lw;sw;lw chain in an open page
        ahb_sw(poff(9, 13), 32'h5555_6666); img[pw(9, 13)] = 32'h5555_6666;
        ahb_lw(poff(9, 13));
        ahb_lw(poff(9, 10));
        if (last_rdata !== img[pw(9, 13)]) err("chain lw1", poff(9, 13), last_rdata, img[pw(9, 13)]);
        ahb_sw(poff(9, 14), 32'h7777_8888);
        if (last_rdata !== img[pw(9, 10)]) err("chain lw2", poff(9, 10), last_rdata, img[pw(9, 10)]);
        img[pw(9, 14)] = 32'h7777_8888;
        ahb_lw(poff(9, 14));
        ahb_idle;
        if (last_rdata !== img[pw(9, 14)]) err("chain lw3", poff(9, 14), last_rdata, img[pw(9, 14)]);
        // sb / sh then lw same word
        ahb_sb(poff(9, 15) + 3, 8'h9A); img[pw(9, 15)][31:24] = 8'h9A;
        ahb_lw(poff(9, 15));
        ahb_idle;
        if (last_rdata !== img[pw(9, 15)]) err("sb;lw", poff(9, 15), last_rdata, img[pw(9, 15)]);
        ahb_sh(poff(9, 15), 16'h55AA); img[pw(9, 15)][15:0] = 16'h55AA;
        ahb_lw(poff(9, 15));
        ahb_idle;
        if (last_rdata !== img[pw(9, 15)]) err("sh;lw", poff(9, 15), last_rdata, img[pw(9, 15)]);
        // sw then lw to a page that is not open: exactly TR wait, new value
        ahb_sw(poff(50, 0), 32'hDEAD_BEEF); img[pw(50, 0)] = 32'hDEAD_BEEF;
        ahb_lw(poff(50, 0));
        ahb_idle;
        if (last_rdata !== img[pw(50, 0)]) err("sw;lw new page", poff(50, 0), last_rdata, img[pw(50, 0)]);
        if (last_wait != TR) err("sw;lw new page wait", 50, last_wait, TR);
        end_check("sw then lw (same word, other word, sb/sh, new page) returns written value");

        // ---- reads with HTRANS=IDLE (core ALU addresses) do not open pages or stall
        begin_check;
        pulse_close;
        cnt = 0;
        for (i = 0; i < 200; i = i + 1) begin
            ahb_alu(poff(i % NPAGE, i));
            if (last_wait != 0) cnt = cnt + 1;
        end
        ahb_idle;
        if (last_wait != 0) cnt = cnt + 1;
        if (cnt != 0) err("stalls on IDLE addresses", 0, cnt, 0);
        ahb_read1(poff(1, 1));
        if (rd_wait != TR) err("page opened by IDLE address", 1, rd_wait, TR);
        ahb_alu(poff(2, 0));                       // IDLE in page 2 while 1 is open
        ahb_read1(poff(1, 2));
        if (rd_wait != 0) err("open page lost after IDLE address", 1, rd_wait, 0);
        // HSEL=0 write must not write
        beat(1'b0, 1'b1, IDLE, BASE + poff(1, 3), SZ_W, 32'hFFFF_FFFF);
        ahb_idle;
        ahb_read1(poff(1, 3));
        if (rd_val !== img[pw(1, 3)]) err("write with HSEL=0 landed", poff(1, 3), rd_val, img[pw(1, 3)]);
        end_check("HTRANS=IDLE read addresses: no page open, no stall; HSEL=0 write ignored");

        // ---- byte / halfword writes follow WBE (AHB HSIZE and DMA dma_wbe)
        begin_check;
        ahb_sw(poff(60, 0), 32'h0000_0000); img[pw(60, 0)] = 0;
        ahb_sb(poff(60, 0) + 0, 8'h11); img[pw(60, 0)][7:0]   = 8'h11;
        ahb_sb(poff(60, 0) + 1, 8'h22); img[pw(60, 0)][15:8]  = 8'h22;
        ahb_sb(poff(60, 0) + 2, 8'h33); img[pw(60, 0)][23:16] = 8'h33;
        ahb_sb(poff(60, 0) + 3, 8'h44); img[pw(60, 0)][31:24] = 8'h44;
        ahb_sw(poff(60, 1), 32'hFFFF_FFFF); img[pw(60, 1)] = 32'hFFFF_FFFF;
        ahb_sh(poff(60, 1) + 0, 16'h0102); img[pw(60, 1)][15:0]  = 16'h0102;
        ahb_sw(poff(60, 2), 32'hFFFF_FFFF); img[pw(60, 2)] = 32'hFFFF_FFFF;
        ahb_sh(poff(60, 2) + 2, 16'h0304); img[pw(60, 2)][31:16] = 16'h0304;
        ahb_idle;
        for (w = 0; w < 3; w = w + 1) begin
            ahb_read1(poff(60, w));
            if (rd_val !== img[pw(60, w)]) err("AHB sub-word write", poff(60, w), rd_val, img[pw(60, w)]);
        end
        dma_write(pw(61, 0), 4'hF, 32'h0000_0000);
        dma_write(pw(61, 0), 4'b0001, 32'hAAAA_AA5A);
        dma_write(pw(61, 0), 4'b0100, 32'hAA6B_AAAA);
        dma_write(pw(61, 1), 4'hF, 32'h0000_0000);
        dma_write(pw(61, 1), 4'b1100, 32'hC0DE_FFFF);
        dma_write(pw(61, 2), 4'hF, 32'h0000_0000);
        dma_write(pw(61, 2), 4'b0010, 32'hFFFF_7EFF);
        dma_write(pw(61, 2), 4'b1000, 32'h81FF_FFFF);
        dma_read(pw(61, 0), 3);
        for (w = 0; w < 3; w = w + 1) begin
            ahb_read1(poff(61, w));
            if (rd_val !== img[pw(61, w)]) err("DMA sub-word write via AHB", poff(61, w), rd_val, img[pw(61, w)]);
        end
        end_check("byte / halfword writes follow WBE (AHB HSIZE, DMA dma_wbe), checked on both ports");

        // ---- HRESP
        begin_check;
        if (hresp_bad != 0) err("HRESP != 0 clocks", 0, hresp_bad, 0);
        end_check("HRESP = 0 (OKAY) on every clock");

        $display("----");
        if (n_fail_total == 0) $display("ALL %0d CHECKS PASSED (TR_CYCLES=%0d)", n_checks, TR);
        else                   $display("%0d of %0d CHECKS FAILED", n_fail_total, n_checks);
        $finish;
    end

    // safety timeout
    initial begin
        #(64'd20 * 64'd4_000_000);
        $display("FAIL  timeout");
        $finish;
    end

endmodule
