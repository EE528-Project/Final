//==============================================================================
// tb_isp_accel — P3 testbench (Done when of SPEC/parts/P3)
//
// Plays the firmware (I2 4) page by page and compares with Golden vectors (I8).
//
// plusargs:
//   +VDIR=vectors   vector root (relative to the run directory)
//   +SET=STAT       data set (STAT / NONSTAT)
//   +MODE=1         ISP_MODE_ADAPTIVE (1) or ISP_MODE_FIXED (0)
//   +P=1283         K (ADAPTIVE) or tau (FIXED)
//   +NPAGES=64      pages from start_page 0
//   +GAP=0          1: random idle clocks between I5 words
//   +SEED=1         random seed
//   +MISC=1         extra directed checks (reset values, ignored commands,
//                   writes during BUSY, RESET mid-pass, POP during BUSY)
//
// Bus model = P03 core: store address phase has HWRITE=1 and HTRANS=00,
// HWDATA comes one clock later; load has HTRANS=10. Between transfers the
// bus shows random addresses inside the accel window with HTRANS=00.
//==============================================================================
`timescale 1ns / 1ps
`include "isp_defs.vh"

module tb_isp_accel;

    localparam NW    = `ISP_PAGE_WORDS;
    localparam NS    = `ISP_PAGE_SAMPLES;
    localparam NT    = `ISP_NTAPS;
    localparam MAXEV = 8192;
    localparam MAXPG = `ISP_FLASH_PAGES;

    //--------------------------------------------------------------------------
    // clock, DUT
    //--------------------------------------------------------------------------
    reg clk = 1'b0;
    reg rst = 1'b1;
    always #10 clk = ~clk;                      // 50 MHz

    reg         HSEL = 1'b0, HWRITE = 1'b0;
    reg  [1:0]  HTRANS = 2'b00;
    reg  [2:0]  HSIZE = 3'b010;
    reg  [31:0] HADDR = 32'd0, HWDATA = 32'd0;
    wire        HREADYOUT, HRESP;
    wire [31:0] HRDATA;
    wire        HREADY = HREADYOUT;             // only slave on this bus

    reg         s_en = 1'b0;
    reg  [3:0]  s_wea = 4'd0;
    reg  [15:0] s_addr = 16'd0;
    reg  [31:0] s_din = 32'd0;
    wire [31:0] s_dout;

    isp_accel dut (
        .clk(clk), .rst(rst),
        .HSEL(HSEL), .HREADY(HREADY), .HWRITE(HWRITE), .HADDR(HADDR),
        .HWDATA(HWDATA), .HTRANS(HTRANS), .HSIZE(HSIZE),
        .HREADYOUT(HREADYOUT), .HRESP(HRESP), .HRDATA(HRDATA),
        .s_en(s_en), .s_wea(s_wea), .s_addr(s_addr), .s_din(s_din), .s_dout(s_dout)
    );

    integer cyc = 0;
    always @(posedge clk) cyc <= cyc + 1;

    //--------------------------------------------------------------------------
    // settings, vectors
    //--------------------------------------------------------------------------
    reg [8*256:1] vdir, set_name, stem, fname, line;
    integer mode, pval, npages, gap, seed, misc;

    reg  [31:0] mem [0:65535];
    integer     coefv [0:NT-1];
    integer     exp_pg [0:MAXEV-1];
    integer     exp_pos [0:MAXEV-1];
    integer     exp_pk [0:MAXEV-1];
    integer     n_exp;
    integer     exp_sum [0:MAXPG-1];
    integer     exp_tau [0:MAXPG-1];
    integer     exp_nev [0:MAXPG-1];
    integer     exp_drop [0:MAXPG-1];
    integer     got_nev [0:MAXPG-1];

    integer errors = 0;
    integer ei = 0;                             // next expected event
    integer lastcyc = 0;                        // posedge that took the last word
    integer max_lat = 0;

    task fail;
        input [8*48:1] what;
        input [31:0]   got;
        input [31:0]   expv;
        begin
            errors = errors + 1;
            if (errors <= 20)
                $display("  MISMATCH %0s: got %0d (0x%h) exp %0d (0x%h) @cyc %0d",
                         what, got, got, expv, expv, cyc);
        end
    endtask

    task check;
        input [31:0]   got;
        input [31:0]   expv;
        input [8*48:1] what;
        begin
            if (got !== expv) fail(what, got, expv);
        end
    endtask

    task load_vectors;
        integer fd, r, a, b, c, d, e, k;
        begin
            $sformat(fname, "%0s/%0s/samples.memh", vdir, set_name);
            $readmemh(fname, mem);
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
            r = $fgets(line, fd);               // header
            n_exp = 0;
            while ($fscanf(fd, "%d,%d,%d\n", a, b, c) == 3) begin
                exp_pg[n_exp] = a; exp_pos[n_exp] = b; exp_pk[n_exp] = c;
                n_exp = n_exp + 1;
            end
            $fclose(fd);

            $sformat(fname, "%0s/%0s/%0s_pages.csv", vdir, set_name, stem);
            fd = $fopen(fname, "r");
            if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
            r = $fgets(line, fd);
            k = 0;
            while ($fscanf(fd, "%d,%d,%d,%d,%d\n", a, b, c, d, e) == 5) begin
                exp_sum[a] = b; exp_tau[a] = c; exp_nev[a] = d; exp_drop[a] = e;
                k = k + 1;
            end
            $fclose(fd);
            if (k != npages) begin $display("FATAL: %0d page rows", k); $finish; end
        end
    endtask

    //--------------------------------------------------------------------------
    // AHB tasks (P03 core behavior)
    //--------------------------------------------------------------------------
    task bus_idle;                              // core puts ALU results on HADDR
        reg [31:0] r;
        begin
            r      = $random(seed);
            HSEL   = r[0];
            HADDR  = `ISP_ADDR_ACCEL | {24'd0, r[7:2], 2'b00};
            HWRITE = 1'b0;
            HTRANS = 2'b00;
        end
    endtask

    task bus_write;                             // sw
        input [31:0] off;
        input [31:0] d;
        begin
            @(negedge clk);
            HSEL = 1'b1; HADDR = `ISP_ADDR_ACCEL | off; HWRITE = 1'b1; HTRANS = 2'b00;
            @(negedge clk);
            HWDATA = d;
            bus_idle;
        end
    endtask

    task bus_read;                              // lw
        input  [31:0] off;
        output [31:0] d;
        begin
            @(negedge clk);
            HSEL = 1'b1; HADDR = `ISP_ADDR_ACCEL | off; HWRITE = 1'b0; HTRANS = 2'b10;
            @(negedge clk);
            d = HRDATA;
            bus_idle;
        end
    endtask

    task bus_wr_rd;                             // sw immediately followed by lw
        input  [31:0] woff;
        input  [31:0] wd;
        input  [31:0] roff;
        output [31:0] d;
        begin
            @(negedge clk);
            HSEL = 1'b1; HADDR = `ISP_ADDR_ACCEL | woff; HWRITE = 1'b1; HTRANS = 2'b00;
            @(negedge clk);
            HWDATA = wd;
            HSEL = 1'b1; HADDR = `ISP_ADDR_ACCEL | roff; HWRITE = 1'b0; HTRANS = 2'b10;
            @(negedge clk);
            d = HRDATA;
            bus_idle;
        end
    endtask

    task program_coef;
        integer k;
        reg [31:0] v;
        begin
            for (k = 0; k < NT; k = k + 1)
                bus_write(`ISP_ACCEL_COEF0 + 4 * k, coefv[k]);
            for (k = 0; k < NT; k = k + 1) begin
                bus_read(`ISP_ACCEL_COEF0 + 4 * k, v);
                check(v, coefv[k], "COEF readback");
            end
        end
    endtask

    //--------------------------------------------------------------------------
    // I5 stream (DMAC role)
    //--------------------------------------------------------------------------
    task stream_idle;                           // a clock that is not a word
        reg [31:0] r;
        begin
            r      = $random(seed);
            s_din  = $random(seed);
            s_addr = r[31:16];
            if (r[0]) begin s_en = 1'b0; s_wea = r[4:1]; end
            else      begin s_en = 1'b1; s_wea = 4'd0;   end
        end
    endtask

    // words [page*NW + w0, page*NW + w0 + nw)
    task stream_words;
        input integer page;
        input integer w0;
        input integer nw;
        integer w, g;
        reg [31:0] r;
        begin
            for (w = 0; w < nw; w = w + 1) begin
                if (gap) begin
                    r = $random(seed);
                    g = (r[2:0] > 3'd3) ? 0 : r[2:0];   // 0..3 idle clocks
                    repeat (g) begin @(negedge clk); stream_idle; end
                end
                @(negedge clk);
                r = $random(seed);
                s_en = 1'b1; s_wea = r[3:0] | 4'h1; s_addr = r[31:16];
                s_din = mem[page * NW + w0 + w];
                lastcyc = cyc + 1;
            end
            @(negedge clk);
            s_en = 1'b0; s_wea = 4'd0;
        end
    endtask

    // read STATUS every clock until DONE; latency = clocks after the last word
    task poll_done;
        integer t, lat;
        reg [31:0] st;
        begin
            t = 0;
            st = 32'd0;
            @(negedge clk);
            HSEL = 1'b1; HADDR = `ISP_ADDR_ACCEL | `ISP_ACCEL_STATUS; HWRITE = 1'b0; HTRANS = 2'b10;
            while (((st & `ISP_ACCEL_ST_DONE) == 0) && t < 5000) begin
                @(negedge clk);
                st = HRDATA;
                t = t + 1;
            end
            bus_idle;
            lat = cyc - lastcyc;
            if (t >= 5000) fail("DONE timeout", st, `ISP_ACCEL_ST_DONE);
            if (st & `ISP_ACCEL_ST_BUSY) fail("BUSY with DONE", st, 0);
            if (lat > max_lat) max_lat = lat;
            if (lat > `ISP_ACCEL_DONE_LATENCY) fail("DONE latency", lat, `ISP_ACCEL_DONE_LATENCY);
        end
    endtask

    //--------------------------------------------------------------------------
    // firmware role
    //--------------------------------------------------------------------------
    task pop_all;
        input integer j;
        reg [31:0] n, n2, pos, pk;
        integer c;
        begin
            c = 0;
            bus_read(`ISP_ACCEL_EVCNT, n);
            while (n != 0 && c <= `ISP_FIFO_DEPTH) begin
                bus_read(`ISP_ACCEL_EV_POS, pos);
                bus_read(`ISP_ACCEL_EV_PEAK, pk);
                if (ei >= n_exp) fail("extra event pos", pos, 0);
                else begin
                    check(j, exp_pg[ei], "event page");
                    check(pos, exp_pos[ei], "event pos");
                    check(pk, exp_pk[ei], "event peak");
                end
                ei = ei + 1;
                c = c + 1;
                bus_wr_rd(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_POP, `ISP_ACCEL_EVCNT, n2);
                check(n2, n - 1, "EVCNT right after POP");
                n = n2;
            end
            got_nev[j] = got_nev[j] + c;
            bus_read(`ISP_ACCEL_EV_POS, pos);
            check(pos, 0, "EV_POS when empty");
            bus_read(`ISP_ACCEL_EV_PEAK, pk);
            check(pk, 0, "EV_PEAK when empty");
        end
    endtask

    // directed writes while BUSY (all must be ignored)
    task busy_pokes;
        input integer is_stats;
        reg [31:0] v, tau0, c0, n0, st;
        begin
            repeat (200) @(negedge clk);
            bus_read(`ISP_ACCEL_STATUS, st);
            check(st & `ISP_ACCEL_ST_BUSY, `ISP_ACCEL_ST_BUSY, "BUSY during pass");
            bus_read(`ISP_ACCEL_TAU, tau0);
            bus_wr_rd(`ISP_ACCEL_TAU, tau0 ^ 32'h0000_5A5A, `ISP_ACCEL_TAU, v);
            check(v, tau0, "TAU write during BUSY");
            bus_read(`ISP_ACCEL_COEF0, c0);
            bus_wr_rd(`ISP_ACCEL_COEF0, 32'h0000_7777, `ISP_ACCEL_COEF0, v);
            check(v, c0, "COEF write during BUSY");
            bus_read(`ISP_ACCEL_EVCNT, n0);
            bus_wr_rd(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_POP, `ISP_ACCEL_EVCNT, v);
            check(v, n0, "POP during BUSY");
            // re-ARM while BUSY must not restart the pass
            bus_write(`ISP_ACCEL_CTRL, is_stats ? `ISP_ACCEL_CTRL_ARM_DETECT : `ISP_ACCEL_CTRL_ARM_STATS);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
        end
    endtask

    task run_request;
        integer j, tau, lastj, dcum, deferred;
        reg [31:0] v, ns0, st0, st, n;
        begin
            lastj = npages - 1;
            dcum = 0;
            deferred = -1;
            for (j = 0; j < npages; j = j + 1) got_nev[j] = 0;
            for (j = 0; j < npages; j = j + 1) begin
                // ---- pass 1 (ADAPTIVE)
                if (mode == `ISP_MODE_ADAPTIVE) begin
                    bus_read(`ISP_ACCEL_NSAMP, ns0);
                    bus_read(`ISP_ACCEL_STATUS, st0);
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_STATS);
                    if (misc) fork stream_words(j, 0, NW); busy_pokes(1); join
                    else stream_words(j, 0, NW);
                    poll_done;
                    bus_read(`ISP_ACCEL_NSAMP, v);
                    check(v, ns0, "NSAMP changed by STATS");
                    bus_read(`ISP_ACCEL_STATUS, st);
                    check(st & `ISP_ACCEL_ST_OPEN, st0 & `ISP_ACCEL_ST_OPEN, "OPEN changed by STATS");
                    bus_read(`ISP_ACCEL_SUM, v);
                    check(v, exp_sum[j], "SUM pass 1");
                    tau = (pval * (v >> `ISP_PAGE_SAMPLES_LOG2)) >> `ISP_K_FRAC_BITS;
                    if (deferred >= 0) begin pop_all(deferred); deferred = -1; end
                end else begin
                    tau = pval;
                end
                check(tau, exp_tau[j], "tau");

                // ---- pass 2
                bus_write(`ISP_ACCEL_TAU, tau);
                bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
                if (misc) fork stream_words(j, 0, NW); busy_pokes(0); join
                else stream_words(j, 0, NW);
                poll_done;
                bus_read(`ISP_ACCEL_SUM, v);
                check(v, exp_sum[j], "SUM pass 2");
                bus_read(`ISP_ACCEL_NSAMP, v);
                check(v, (j + 1) * NS, "NSAMP after DETECT");

                if (misc) begin
                    bus_read(`ISP_ACCEL_EVCNT, n);
                    if (n != 0) begin
                        bus_read(`ISP_ACCEL_STATUS, st0);
                        bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
                        bus_read(`ISP_ACCEL_STATUS, st);
                        check(st, st0, "ARM_DETECT with EVCNT!=0");
                        bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
                        bus_read(`ISP_ACCEL_EVCNT, v);
                        check(v, n, "FLUSH with EVCNT!=0");
                        bus_read(`ISP_ACCEL_STATUS, st);
                        check(st, st0, "STATUS after ignored FLUSH");
                    end
                end

                // misc + ADAPTIVE: pop after the next page's STATS pass (POP during BUSY)
                if (misc && mode == `ISP_MODE_ADAPTIVE && j != lastj) deferred = j;
                else pop_all(j);

                if (j == lastj) begin
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
                    pop_all(j);
                    bus_read(`ISP_ACCEL_STATUS, st);
                    check(st & `ISP_ACCEL_ST_OPEN, 0, "OPEN after FLUSH");
                end
                dcum = dcum + exp_drop[j];
                bus_read(`ISP_ACCEL_DROP, v);
                if (deferred < 0) check(v, dcum, "DROP");
            end
            for (j = 0; j < npages; j = j + 1)
                check(got_nev[j], exp_nev[j], "events per page");
            check(ei, n_exp, "total events");
            bus_read(`ISP_ACCEL_DROP, v);
            check(v, dcum, "DROP total");
            bus_read(`ISP_ACCEL_STATUS, st);
            check(st, `ISP_ACCEL_ST_DONE | ((dcum != 0) ? `ISP_ACCEL_ST_DROPPED : 0), "final STATUS");
        end
    endtask

    //--------------------------------------------------------------------------
    // misc directed checks before the request
    //--------------------------------------------------------------------------
    task misc_pre;
        integer k;
        reg [31:0] v, st;
        begin
            // reset values
            for (k = 0; k <= `ISP_ACCEL_NSAMP; k = k + 4) begin
                bus_read(k, v);
                check(v, 0, "reset value");
            end
            for (k = 0; k < NT; k = k + 1) begin
                bus_read(`ISP_ACCEL_COEF0 + 4 * k, v);
                check(v, 0, "reset COEF");
            end
            // sw then lw, sign extension, CTRL reads 0
            bus_wr_rd(`ISP_ACCEL_TAU, 32'hDEADBEEF, `ISP_ACCEL_TAU, v);
            check(v, 32'hDEADBEEF, "TAU sw->lw");
            bus_wr_rd(`ISP_ACCEL_COEF0 + 20, 32'h0001_8001, `ISP_ACCEL_COEF0 + 20, v);
            check(v, 32'hFFFF_8001, "COEF sign-extend sw->lw");
            bus_wr_rd(`ISP_ACCEL_CTRL, 32'h0000_0020, `ISP_ACCEL_CTRL, v);
            check(v, 0, "CTRL reads 0");
            program_coef;

            // words while not BUSY are ignored
            stream_words(5, 0, 100);
            // two bits -> nothing
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_STATS | `ISP_ACCEL_CTRL_ARM_DETECT);
            bus_read(`ISP_ACCEL_STATUS, st);
            check(st, 0, "CTRL two bits (ARM)");
            stream_words(5, 0, 50);

            // fill FIFO beyond 64: TAU = 0, try pages until one overflows
            bus_write(`ISP_ACCEL_TAU, 0);
            v = 0;
            for (k = 0; k < 8 && v != `ISP_FIFO_DEPTH; k = k + 1) begin
                bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
                bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
                stream_words(k, 0, NW);
                poll_done;
                bus_read(`ISP_ACCEL_EVCNT, v);
            end
            check(v, `ISP_FIFO_DEPTH, "EVCNT full");
            bus_read(`ISP_ACCEL_STATUS, st);
            check(st & (`ISP_ACCEL_ST_DROPPED | `ISP_ACCEL_ST_DONE),
                  `ISP_ACCEL_ST_DROPPED | `ISP_ACCEL_ST_DONE, "DROPPED set");
            bus_read(`ISP_ACCEL_DROP, v);
            if (v == 0) fail("DROP zero after overflow", v, 1);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET | `ISP_ACCEL_CTRL_POP);
            bus_read(`ISP_ACCEL_EVCNT, v);
            check(v, `ISP_FIFO_DEPTH, "CTRL two bits (RESET|POP)");
            bus_wr_rd(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_POP, `ISP_ACCEL_EVCNT, v);
            check(v, `ISP_FIFO_DEPTH - 1, "EVCNT right after POP");

            // RESET clears state, keeps TAU / COEF
            bus_write(`ISP_ACCEL_TAU, 777);
            bus_wr_rd(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET, `ISP_ACCEL_EVCNT, v);
            check(v, 0, "EVCNT right after RESET");
            for (k = `ISP_ACCEL_STATUS; k <= `ISP_ACCEL_NSAMP; k = k + 4) begin
                bus_read(k, v);
                if (k == `ISP_ACCEL_TAU) check(v, 777, "TAU kept by RESET");
                else check(v, 0, "cleared by RESET");
            end
            bus_read(`ISP_ACCEL_COEF0 + 4 * (NT - 1), v);
            check(v, coefv[NT - 1], "COEF kept by RESET");

            // RESET in the middle of a DETECT pass; the rest of the words are ignored
            bus_write(`ISP_ACCEL_TAU, 0);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
            fork
                stream_words(0, 0, NW);
                begin
                    repeat (600) @(negedge clk);
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
                end
            join
            repeat (40) @(negedge clk);
            for (k = `ISP_ACCEL_STATUS; k <= `ISP_ACCEL_NSAMP; k = k + 4) begin
                bus_read(k, v);
                if (k != `ISP_ACCEL_TAU) check(v, 0, "cleared by RESET mid-pass");
            end
            // same for a STATS pass
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_STATS);
            fork
                stream_words(3, 0, 300);
                begin
                    repeat (100) @(negedge clk);
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
                end
            join
            for (k = `ISP_ACCEL_STATUS; k <= `ISP_ACCEL_NSAMP; k = k + 4) begin
                bus_read(k, v);
                if (k != `ISP_ACCEL_TAU) check(v, 0, "cleared by RESET mid-STATS");
            end
        end
    endtask

    //--------------------------------------------------------------------------
    // main
    //--------------------------------------------------------------------------
    initial begin
        vdir = "vectors"; set_name = "STAT";
        mode = `ISP_MODE_ADAPTIVE; pval = 1283; npages = 64; gap = 0; seed = 1; misc = 0;
        if ($value$plusargs("VDIR=%s", vdir)) ;
        if ($value$plusargs("SET=%s", set_name)) ;
        if ($value$plusargs("MODE=%d", mode)) ;
        if ($value$plusargs("P=%d", pval)) ;
        if ($value$plusargs("NPAGES=%d", npages)) ;
        if ($value$plusargs("GAP=%d", gap)) ;
        if ($value$plusargs("SEED=%d", seed)) ;
        if ($value$plusargs("MISC=%d", misc)) ;
        load_vectors;

        repeat (5) @(negedge clk);
        rst = 1'b0;
        repeat (2) @(negedge clk);

        if (misc) misc_pre;
        else program_coef;
        bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);   // request start
        run_request;

        $display("%s %0s/%0s gap=%0d misc=%0d : %0d events, max DONE latency %0d, errors %0d",
                 (errors == 0) ? "PASS" : "FAIL", set_name, stem, gap, misc, ei, max_lat, errors);
        $finish;
    end

endmodule
