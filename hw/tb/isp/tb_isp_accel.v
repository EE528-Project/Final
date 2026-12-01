//==============================================================================
// tb_isp_accel — P3 testbench (Done when of SPEC/parts/P3)
//
// Plays the firmware (I2 4) page by page and compares with Golden vectors (I8).
//
// plusargs:
//   +VDIR=vectors   vector root (relative to the run directory)
//   +SET=STAT       data set (STAT / NONSTAT)
//   +MODE=1         ISP_MODE_ADAPTIVE (1), ISP_MODE_FIXED (0) or ISP_MODE_ROBUST (2)
//   +P=1283         K (ADAPTIVE, ROBUST, RUNNING) or tau (FIXED)
//   +RMF=2823       RUNNING (MODE=3, v3): tau field sb | ss << 8 (02-algorithm 3.6); with L << 12 (3.6.1, L >= NPAGES-1):
//                   one KEEP run from page 0 (page 0 as RUNNING, pages 1.. with RM_CTL.KEEP and no STATS pass)
//                   with RM_TAU_REV (3.6.3): every page adds a backward REPLAY_DETECT (RM_CTL.REV) before the
//                   forward one (RM_CTL.KEEP); the backward pass must leave EVCNT, NSAMP, OPEN and DROP unchanged
//   +NPAGES=64      pages from start_page 0
//   +GAP=0          1: random idle clocks between I5 words
//   +SEED=1         random seed
//   +MISC=1         extra directed checks (reset values, ignored commands,
//                   writes during BUSY, RESET mid-pass, POP during BUSY,
//                   LOC_IDX / LOC_DATA / LOC_SEL rules)
//
// ROBUST (02-algorithm 3.5, I2 4) per page: ARM_STATS -> BSUM[16] (= _blocks.csv)
// -> the testbench computes the location table with the 3.5 rules (its own
// Verilog copy) -> LOC_IDX = 0, 64 x LOC_DATA -> ARM_STATS -> LSUM[5]
// (= s0..s4 of _pages.csv) -> c* (= cand) -> tau_from_sum(S_c*, K) -> LOC_SEL,
// TAU -> ARM_DETECT -> events (peak = d = y - L) as for the other modes.
// RUNNING (v3, 02-algorithm 3.6, I2 4) per page: ARM_STATS -> BSUM (sum = rm_sy)
// -> LOC_IDX = 0, 16 x LOC_DATA = m -> REPLAY_STATS -> LSUM[1] (= rm_s1) ->
// RM_B0, RM_S0, RM_K, RM_CTL -> REPLAY_DETECT -> events (peak = d).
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
    integer mode, pval, npages, gap, seed, misc, rmf, rmm;
    integer     exp_rsy [0:MAXPG-1];            // RUNNING: rm_sy, rm_s1 of _pages.csv
    integer     exp_rs1 [0:MAXPG-1];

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
    // ROBUST (_pages.csv extra columns, _blocks.csv)
    localparam NB = `ISP_V9_NBLK;
    localparam NC = `ISP_V9_NCAND;
    integer     exp_cand [0:MAXPG-1];
    integer     exp_s [0:MAXPG*NC-1];           // exp_s[NC*j + c] = S_c of page j
    integer     exp_blk [0:MAXPG*NB-1];         // exp_blk[NB*j + b] = B[b] of page j
    integer     Bv [0:NB-1];                    // BSUM read back
    integer     Lt [0:NC*NB-1];                 // Lt[NB*c + b] = L_c[b]
    integer     Sv [0:NC-1];                    // LSUM read back

    integer errors = 0;
    integer ei = 0;                             // next expected event
    integer lastcyc = 0;                        // posedge that took the last word
    // v3 page buffer: in a REPLAY pass the words come from inside the DUT
    always @(posedge clk) if (dut.take_int) lastcyc <= cyc + 1;
    integer max_lat = 0;
    integer npush = 0;                          // FIFO pushes (S4 or FLUSH), for exact EVCNT accounting
    always @(posedge clk) if (dut.push) npush <= npush + 1;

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
        integer fd, r, a, b, c, d, e, k, cc, s0, s1, s2, s3, s4;
        integer bb [0:15];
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
            else if (mode == `ISP_MODE_ROBUST)
                $sformat(stem, "expected_ROBUST_K%0d_0_%0d", pval, npages);
            else if (mode == `ISP_MODE_RUNNING)
                if (rmm) $sformat(stem, "expected_RUNNING_K%0dS%0dH_0_%0d", pval, rmf, npages);   // 3.6.2: history
                else     $sformat(stem, "expected_RUNNING_K%0dS%0d_0_%0d", pval, rmf, npages);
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
            if (mode == `ISP_MODE_ROBUST) begin     // page,sum,tau,n_events,drop,cand,s0..s4
                while ($fscanf(fd, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
                               a, b, c, d, e, cc, s0, s1, s2, s3, s4) == 11) begin
                    exp_sum[a] = b; exp_tau[a] = c; exp_nev[a] = d; exp_drop[a] = e;
                    exp_cand[a] = cc;
                    exp_s[NC*a] = s0; exp_s[NC*a+1] = s1; exp_s[NC*a+2] = s2;
                    exp_s[NC*a+3] = s3; exp_s[NC*a+4] = s4;
                    k = k + 1;
                end
            end else if (mode == `ISP_MODE_RUNNING) begin   // page,sum,tau,n_events,drop,rm_sy,rm_s1
                while ($fscanf(fd, "%d,%d,%d,%d,%d,%d,%d\n", a, b, c, d, e, s0, s1) == 7) begin
                    exp_sum[a] = b; exp_tau[a] = c; exp_nev[a] = d; exp_drop[a] = e;
                    exp_rsy[a] = s0; exp_rs1[a] = s1;
                    k = k + 1;
                end
            end else begin
                while ($fscanf(fd, "%d,%d,%d,%d,%d\n", a, b, c, d, e) == 5) begin
                    exp_sum[a] = b; exp_tau[a] = c; exp_nev[a] = d; exp_drop[a] = e;
                    exp_s[NC*a] = b;                // SUM read from the accelerator
                    k = k + 1;
                end
            end
            $fclose(fd);
            if (k != npages) begin $display("FATAL: %0d page rows", k); $finish; end

            if (mode == `ISP_MODE_ROBUST) begin     // page,b0..b15
                $sformat(fname, "%0s/%0s/%0s_blocks.csv", vdir, set_name, stem);
                fd = $fopen(fname, "r");
                if (fd == 0) begin $display("FATAL: cannot open %0s", fname); $finish; end
                r = $fgets(line, fd);
                k = 0;
                while ($fscanf(fd, "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n", a,
                               bb[0], bb[1], bb[2], bb[3], bb[4], bb[5], bb[6], bb[7], bb[8],
                               bb[9], bb[10], bb[11], bb[12], bb[13], bb[14], bb[15]) == 17) begin
                    for (b = 0; b < NB; b = b + 1) exp_blk[NB*a + b] = bb[b];
                    k = k + 1;
                end
                $fclose(fd);
                if (k != npages) begin $display("FATAL: %0d block rows", k); $finish; end
            end
        end
    endtask

    //--------------------------------------------------------------------------
    // ROBUST location candidates (02-algorithm 3.5), testbench copy of the rules
    //   M_r[i]   = (B[r*i] + .. + B[r*i+r-1]) >>> (7 + log2 r), r = 4, 2, 1
    //   loc_r[i] = med( M_r[i+d], d = -2, -1, +1, +2 inside the page )
    //   P = med(M_1[0..15]); L_0 = 0, L_1 = P, L_2 = loc_4[b>>2], L_3 = loc_2[b>>1],
    //   L_4 = loc_1[b]; med: odd -> middle, even -> (two middle summed) >>> 1
    //--------------------------------------------------------------------------
    integer sv [0:15];                          // median scratch
    integer sn;
    integer Mv [0:15];
    integer lv [0:15];

    task med_sv;                                // median of sv[0 .. sn-1]
        output integer m;
        integer a, b, t;
        begin
            for (a = 1; a < sn; a = a + 1)
                for (b = a; b > 0; b = b - 1)
                    if (sv[b-1] > sv[b]) begin t = sv[b]; sv[b] = sv[b-1]; sv[b-1] = t; end
            if (sn % 2) m = sv[sn / 2];
            else        m = (sv[sn / 2 - 1] + sv[sn / 2]) >>> 1;
        end
    endtask

    task scale_locs;                            // Mv[0..n-1] -> lv[0..n-1] (guard medians)
        input integer n;
        integer i, d, m;
        begin
            for (i = 0; i < n; i = i + 1) begin
                sn = 0;
                for (d = -2; d <= 2; d = d + 1)
                    if (d != 0 && i + d >= 0 && i + d < n) begin sv[sn] = Mv[i + d]; sn = sn + 1; end
                med_sv(m);
                lv[i] = m;
            end
        end
    endtask

    task v9_tables;                             // Bv[0..15] -> Lt
        integer b, i, r, q, n, m, s;
        begin
            for (b = 0; b < NB; b = b + 1) Lt[b] = 0;            // c = 0
            for (q = 2; q >= 0; q = q - 1) begin                  // r = 4, 2, 1
                r = 1 << q;
                n = NB / r;
                for (i = 0; i < n; i = i + 1) begin
                    s = 0;
                    for (b = r * i; b < r * i + r; b = b + 1) s = s + Bv[b];
                    Mv[i] = s >>> (`ISP_V9_BLK_LOG2 + q);
                end
                scale_locs(n);
                for (b = 0; b < NB; b = b + 1) Lt[NB * (4 - q) + b] = lv[b >> q];  // c = 2, 3, 4
                if (q == 0) begin                                 // page: med of M_1
                    sn = NB;
                    for (i = 0; i < NB; i = i + 1) sv[i] = Mv[i];
                    med_sv(m);
                    for (b = 0; b < NB; b = b + 1) Lt[NB + b] = m;   // c = 1
                end
            end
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
        integer p0, r0;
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
            // POP while BUSY must do nothing: the FIFO read pointer (moved only by POP) stays put. A DETECT pass may
            // push events meanwhile, so EVCNT can only grow, by at most the pushes counted around the two reads.
            p0 = npush;
            r0 = dut.f_rd;
            bus_read(`ISP_ACCEL_EVCNT, n0);
            bus_wr_rd(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_POP, `ISP_ACCEL_EVCNT, v);
            check(dut.f_rd, r0, "POP during BUSY (read pointer)");
            if (v < n0 || v > n0 + (npush - p0)) fail("EVCNT around POP during BUSY", v, n0);
            // LOC_* writes during BUSY are ignored (the table is what LSUM / DETECT use)
            bus_read(`ISP_ACCEL_LOC_IDX, c0);
            bus_wr_rd(`ISP_ACCEL_LOC_IDX, c0 ^ 32'h15, `ISP_ACCEL_LOC_IDX, v);
            check(v, c0, "LOC_IDX write during BUSY");
            bus_wr_rd(`ISP_ACCEL_LOC_DATA, 32'h0000_1234, `ISP_ACCEL_LOC_IDX, v);
            check(v, c0, "LOC_DATA write during BUSY");
            bus_read(`ISP_ACCEL_LOC_SEL, c0);
            bus_wr_rd(`ISP_ACCEL_LOC_SEL, (c0 == 1) ? 2 : 1, `ISP_ACCEL_LOC_SEL, v);
            check(v, c0, "LOC_SEL write during BUSY");
            // v3 RUNNING registers: writes during BUSY are ignored
            bus_read(`ISP_ACCEL_RM_CTL, c0);
            bus_wr_rd(`ISP_ACCEL_RM_CTL, c0 ^ 32'h0000_0F01, `ISP_ACCEL_RM_CTL, v);
            check(v, c0, "RM_CTL write during BUSY");
            bus_read(`ISP_ACCEL_RM_S0, c0);
            bus_wr_rd(`ISP_ACCEL_RM_S0, c0 ^ 32'h0001_0000, `ISP_ACCEL_RM_S0, v);
            check(v, c0, "RM_S0 write during BUSY");
            // re-ARM while BUSY must not restart the pass
            bus_write(`ISP_ACCEL_CTRL, is_stats ? `ISP_ACCEL_CTRL_ARM_DETECT : `ISP_ACCEL_CTRL_ARM_STATS);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
        end
    endtask

    // ROBUST pass 2 setup and readout: LOC table from BSUM, ARM_STATS, LSUM, c*, tau
    task robust_mid;
        input  integer j;
        output integer tau;
        integer b, c, cs;
        reg [31:0] v, ns0, st0, st;
        begin
            for (b = 0; b < NB; b = b + 1) begin
                bus_read(`ISP_ACCEL_BSUM0 + 4 * b, v);
                check(v, exp_blk[NB*j + b], "BSUM pass 1");
                Bv[b] = $signed(v);
            end
            v9_tables;
            bus_write(`ISP_ACCEL_LOC_IDX, 0);
            for (c = 1; c < NC; c = c + 1)
                for (b = 0; b < NB; b = b + 1)
                    bus_write(`ISP_ACCEL_LOC_DATA, Lt[NB*c + b]);
            bus_read(`ISP_ACCEL_LOC_IDX, v);
            check(v, 0, "LOC_IDX after 64 writes (wraps)");
            bus_read(`ISP_ACCEL_NSAMP, ns0);
            bus_read(`ISP_ACCEL_STATUS, st0);
            if (`ISP_PAGE_BUFFER) begin                       // v3: pass 2 replays the page buffer
                bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_REPLAY_STATS);
                if (misc) busy_pokes(1);
            end else begin
                bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_STATS);
                if (misc) fork stream_words(j, 0, NW); busy_pokes(1); join
                else stream_words(j, 0, NW);
            end
            poll_done;
            bus_read(`ISP_ACCEL_NSAMP, v);
            check(v, ns0, "NSAMP changed by STATS 2");
            bus_read(`ISP_ACCEL_STATUS, st);
            check(st & `ISP_ACCEL_ST_OPEN, st0 & `ISP_ACCEL_ST_OPEN, "OPEN changed by STATS 2");
            cs = 0;
            for (c = 0; c < NC; c = c + 1) begin
                bus_read(`ISP_ACCEL_LSUM0 + 4 * c, v);
                check(v, exp_s[NC*j + c], "LSUM");
                Sv[c] = v;
                if (Sv[c] < Sv[cs]) cs = c;                       // smallest c on ties
            end
            check(cs, exp_cand[j], "candidate c*");
            tau = (pval * (Sv[cs] >> `ISP_PAGE_SAMPLES_LOG2)) >> `ISP_K_FRAC_BITS;
            bus_wr_rd(`ISP_ACCEL_LOC_SEL, cs, `ISP_ACCEL_LOC_SEL, v);
            check(v, cs, "LOC_SEL sw->lw");
        end
    endtask

    // RUNNING (v3) pass 2 setup: Sy from BSUM, LOC table L_1 = m, REPLAY_STATS, S1 = LSUM[1], RM_* registers
    task running_mid;
        input integer j;
        input integer chk;
        integer b, sy, m, s1;
        reg [31:0] v;
        begin
            sy = 0;
            for (b = 0; b < NB; b = b + 1) begin
                bus_read(`ISP_ACCEL_BSUM0 + 4 * b, v);
                sy = sy + $signed(v);
            end
            if (chk) check(sy, exp_rsy[j], "RUNNING page sum (BSUM)");
            m = sy >>> `ISP_PAGE_SAMPLES_LOG2;
            bus_write(`ISP_ACCEL_LOC_IDX, 0);
            for (b = 0; b < NB; b = b + 1) bus_write(`ISP_ACCEL_LOC_DATA, m);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_REPLAY_STATS);
            poll_done;
            bus_read(`ISP_ACCEL_LSUM0 + 4, v);
            s1 = v;
            if (chk) check(s1, exp_rs1[j], "RUNNING S1 (LSUM[1])");
            bus_write(`ISP_ACCEL_RM_B0, sy << (`ISP_RM_FRAC_BITS - `ISP_PAGE_SAMPLES_LOG2));
            bus_write(`ISP_ACCEL_RM_S0, s1 << (`ISP_RM_FRAC_BITS - `ISP_PAGE_SAMPLES_LOG2));
            bus_write(`ISP_ACCEL_RM_K, pval);
            bus_wr_rd(`ISP_ACCEL_RM_CTL, `ISP_ACCEL_RM_EN | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                      | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB), `ISP_ACCEL_RM_CTL, v);
            check(v, `ISP_ACCEL_RM_EN | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB) | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB),
                  "RM_CTL sw->lw");
        end
    endtask

    task rev_pass;                              // 02 3.6.3: backward pass, then KEEP for the forward DETECT
        input integer j;
        reg [31:0] v, w, ns0, st0, d0;
        begin
            w = `ISP_ACCEL_RM_EN | `ISP_ACCEL_RM_REV | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB);
            bus_wr_rd(`ISP_ACCEL_RM_CTL, w, `ISP_ACCEL_RM_CTL, v);
            check(v, w, "RM_CTL REV sw->lw");
            bus_read(`ISP_ACCEL_NSAMP, ns0);
            bus_read(`ISP_ACCEL_STATUS, st0);
            bus_read(`ISP_ACCEL_DROP, d0);
            bus_write(`ISP_ACCEL_TAU, 0);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_REPLAY_DETECT);
            poll_done;
            bus_read(`ISP_ACCEL_EVCNT, v);
            check(v, 0, "REV pass: no events");
            bus_read(`ISP_ACCEL_NSAMP, v);
            check(v, ns0, "REV pass: NSAMP not committed");
            bus_read(`ISP_ACCEL_STATUS, v);
            check(v & `ISP_ACCEL_ST_OPEN, st0 & `ISP_ACCEL_ST_OPEN, "REV pass: OPEN not committed");
            bus_read(`ISP_ACCEL_DROP, v);
            check(v, d0, "REV pass: no drops");
            w = `ISP_ACCEL_RM_EN | `ISP_ACCEL_RM_KEEP | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB);
            bus_wr_rd(`ISP_ACCEL_RM_CTL, w, `ISP_ACCEL_RM_CTL, v);
            check(v, w, "RM_CTL KEEP after REV sw->lw");
        end
    endtask

    task run_request;
        integer j, tau, lastj, dcum, deferred, b, c, rml, lb, keepj;
        reg [31:0] v, ns0, st0, st, n;
        begin
            lastj = npages - 1;
            dcum = 0;
            deferred = -1;
            rml = (rmf >> `ISP_RM_TAU_L_LSB) & `ISP_RM_L_MAX;              // v3 lookback (02-algorithm 3.6.1)
            lb = (mode == `ISP_MODE_RUNNING) && (rml != 0) && !rmm;        // rmm: staggered slots (3.6.2) instead
            if (rmm && rml >= `ISP_RM_SLOTS) begin
                $display("FATAL staggered lookback needs L < RM_SLOTS");
                $finish;
            end
            if (lb && rml < npages - 1) begin
                $display("FATAL lookback in this tb needs L >= NPAGES - 1 (one KEEP run from page 0)");
                $finish;
            end
            for (j = 0; j < npages; j = j + 1) got_nev[j] = 0;
            for (j = 0; j < npages; j = j + 1) begin
                keepj = lb && (j > 0);
                // ---- pass 1 (ADAPTIVE, ROBUST; RUNNING except KEEP pages)
                if (mode != `ISP_MODE_FIXED && !keepj) begin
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
                    if (mode != `ISP_MODE_RUNNING) check(v, exp_s[NC*j], "SUM pass 1");
                    if (mode == `ISP_MODE_ROBUST) robust_mid(j, tau);         // passes 1b, 2
                    else if (mode == `ISP_MODE_RUNNING) begin                  // v3: passes 1b, 2
                        running_mid(j, !rmm);                                      // rmm: page records hold page s's stats
                        if (rmm) begin                                             // 3.6.2: load slot j mod 3, output slot max(0, j - L) mod 3
                            v = `ISP_ACCEL_RM_EN | `ISP_ACCEL_RM_MULTI | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                                | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB) | ((j % `ISP_RM_SLOTS) << `ISP_ACCEL_RM_LOAD_LSB)
                                | ((((j > rml) ? j - rml : 0) % `ISP_RM_SLOTS) << `ISP_ACCEL_RM_OUT_LSB);
                            bus_wr_rd(`ISP_ACCEL_RM_CTL, v, `ISP_ACCEL_RM_CTL, st);
                            check(st, v, "RM_CTL MULTI sw->lw");
                        end
                        tau = exp_tau[j];                                      // record only (RM_CTL.EN)
                    end
                    else tau = (pval * (v >> `ISP_PAGE_SAMPLES_LOG2)) >> `ISP_K_FRAC_BITS;
                    if (deferred >= 0) begin
                        pop_all(deferred);
                        if (`ISP_PAGE_SCOPED_EVENTS) begin
                            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_FLUSH);
                            pop_all(deferred);
                        end
                        deferred = -1;
                    end
                    if (mode == `ISP_MODE_RUNNING && (rmf & `ISP_RM_TAU_REV)) rev_pass(j);   // 3.6.3 (FIFO empty here)
                end else if (keepj) begin                                        // v3 lookback: KEEP, no STATS
                    bus_wr_rd(`ISP_ACCEL_RM_CTL, `ISP_ACCEL_RM_EN | `ISP_ACCEL_RM_KEEP | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                              | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB), `ISP_ACCEL_RM_CTL, v);
                    check(v, `ISP_ACCEL_RM_EN | `ISP_ACCEL_RM_KEEP | ((rmf & 15) << `ISP_ACCEL_RM_SB_LSB)
                          | (((rmf >> 8) & 15) << `ISP_ACCEL_RM_SS_LSB) | (((rmf >> `ISP_RM_TAU_SA_LSB) & 15) << `ISP_ACCEL_RM_SA_LSB), "RM_CTL KEEP sw->lw");
                    tau = exp_tau[j];                                          // record only (RM_CTL.EN)
                end else begin
                    tau = pval;
                end
                check(tau, exp_tau[j], "tau");

                // ---- pass 2
                bus_write(`ISP_ACCEL_TAU, tau);
                if (`ISP_PAGE_BUFFER && mode != `ISP_MODE_FIXED && !keepj) begin   // v3: detect replays the buffer
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_REPLAY_DETECT);
                    if (misc) busy_pokes(0);
                end else begin
                    bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_ARM_DETECT);
                    if (misc) fork stream_words(j, 0, NW); busy_pokes(0); join
                    else stream_words(j, 0, NW);
                end
                poll_done;
                bus_read(`ISP_ACCEL_SUM, v);
                if (mode != `ISP_MODE_RUNNING) check(v, exp_s[NC*j], "SUM pass 2");
                bus_read(`ISP_ACCEL_NSAMP, v);
                check(v, (j + 1) * NS, "NSAMP after DETECT");
                if (mode == `ISP_MODE_ROBUST) begin          // every pass: BSUM, LSUM
                    for (b = 0; b < NB; b = b + 1) begin
                        bus_read(`ISP_ACCEL_BSUM0 + 4 * b, v);
                        check(v, exp_blk[NB*j + b], "BSUM after DETECT");
                    end
                    for (c = 0; c < NC; c = c + 1) begin
                        bus_read(`ISP_ACCEL_LSUM0 + 4 * c, v);
                        check(v, exp_s[NC*j + c], "LSUM after DETECT");
                    end
                end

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

                // misc + ADAPTIVE / ROBUST: pop after the next page's STATS pass
                // (POP during BUSY)
                if (misc && mode != `ISP_MODE_FIXED && !lb && j != lastj) deferred = j;
                else pop_all(j);

                if (deferred != j && (j == lastj || `ISP_PAGE_SCOPED_EVENTS)) begin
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
            for (k = `ISP_ACCEL_BSUM0; k <= `ISP_ACCEL_LOC_SEL; k = k + 4) begin
                bus_read(k, v);
                check(v, 0, "reset value (V9 registers)");
            end
            // v3 filter history CSRs: reset 0, write / read back (hist[14] = low half of the last word only),
            // cleared by RESET (the request start sets them to 0 unless the firmware writes them afterwards)
            for (k = 0; k < `ISP_ACCEL_HIST_WORDS; k = k + 1) begin
                bus_read(`ISP_ACCEL_HIST0 + 4 * k, v);
                check(v, 0, "reset HIST");
            end
            for (k = 0; k < `ISP_ACCEL_HIST_WORDS; k = k + 1)
                bus_write(`ISP_ACCEL_HIST0 + 4 * k, 32'h8001_0001 + 32'h0002_0002 * k);
            for (k = 0; k < `ISP_ACCEL_HIST_WORDS; k = k + 1) begin
                bus_read(`ISP_ACCEL_HIST0 + 4 * k, v);
                check(v, (k == `ISP_ACCEL_HIST_WORDS - 1) ? ((32'h8001_0001 + 32'h0002_0002 * k) & 32'h0000_FFFF)
                                                        : (32'h8001_0001 + 32'h0002_0002 * k), "HIST write / read");
            end
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
            for (k = 0; k < `ISP_ACCEL_HIST_WORDS; k = k + 1) begin
                bus_read(`ISP_ACCEL_HIST0 + 4 * k, v);
                check(v, 0, "HIST cleared by RESET");
            end
            // v3 RUNNING CSRs: reset 0, write / read back (RM_CTL up to REV = 18 bits since Q31, RM_K 16 bits), cleared by RESET
            for (k = `ISP_ACCEL_RM_CTL; k <= `ISP_ACCEL_RM_S0; k = k + 4) begin
                bus_read(k, v);
                check(v, 0, "reset RM_*");
            end
            bus_wr_rd(`ISP_ACCEL_RM_CTL, 32'hFFFF_FFFF, `ISP_ACCEL_RM_CTL, v);
            check(v, (1 << (`ISP_ACCEL_RM_SA_LSB + 4)) - 1, "RM_CTL bits");   // v4: implemented bits up to SA [21:18] (I2)
            bus_wr_rd(`ISP_ACCEL_RM_K, 32'hFFFF_1234, `ISP_ACCEL_RM_K, v);
            check(v, 32'h0000_1234, "RM_K 16 bits");
            bus_wr_rd(`ISP_ACCEL_RM_B0, 32'h8765_4321, `ISP_ACCEL_RM_B0, v);
            check(v, 32'h8765_4321, "RM_B0 sw->lw");
            bus_wr_rd(`ISP_ACCEL_RM_S0, 32'hFEDC_BA98, `ISP_ACCEL_RM_S0, v);
            check(v, 32'hFEDC_BA98, "RM_S0 sw->lw");
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
            for (k = `ISP_ACCEL_RM_CTL; k <= `ISP_ACCEL_RM_S0; k = k + 4) begin
                bus_read(k, v);
                check(v, 0, "RM_* cleared by RESET");
            end
            // LOC_IDX: 6 bits, +1 after each LOC_DATA (seen by the next lw), wraps;
            // LOC_DATA reads 0; LOC_SEL takes 0..4 only
            bus_wr_rd(`ISP_ACCEL_LOC_IDX, 70, `ISP_ACCEL_LOC_IDX, v);
            check(v, 70 % `ISP_V9_NTAB, "LOC_IDX sw->lw (6 bits)");
            bus_wr_rd(`ISP_ACCEL_LOC_DATA, 123, `ISP_ACCEL_LOC_IDX, v);
            check(v, 70 % `ISP_V9_NTAB + 1, "LOC_IDX +1 right after LOC_DATA");
            bus_wr_rd(`ISP_ACCEL_LOC_DATA, 5, `ISP_ACCEL_LOC_DATA, v);
            check(v, 0, "LOC_DATA reads 0");
            bus_write(`ISP_ACCEL_LOC_IDX, `ISP_V9_NTAB - 1);
            bus_wr_rd(`ISP_ACCEL_LOC_DATA, 9, `ISP_ACCEL_LOC_IDX, v);
            check(v, 0, "LOC_IDX wraps");
            bus_wr_rd(`ISP_ACCEL_LOC_SEL, 4, `ISP_ACCEL_LOC_SEL, v);
            check(v, 4, "LOC_SEL sw->lw");
            bus_wr_rd(`ISP_ACCEL_LOC_SEL, 5, `ISP_ACCEL_LOC_SEL, v);
            check(v, 4, "LOC_SEL 5 ignored");
            bus_wr_rd(`ISP_ACCEL_LOC_SEL, 32'h8000_0001, `ISP_ACCEL_LOC_SEL, v);
            check(v, 4, "LOC_SEL big value ignored");
            bus_write(`ISP_ACCEL_LOC_IDX, 33);
            bus_write(`ISP_ACCEL_CTRL, `ISP_ACCEL_CTRL_RESET);
            bus_read(`ISP_ACCEL_LOC_SEL, v);
            check(v, 0, "LOC_SEL cleared by RESET");
            bus_read(`ISP_ACCEL_LOC_IDX, v);
            check(v, 0, "LOC_IDX cleared by RESET");
            // sw then lw, sign extension, CTRL reads 0
            bus_wr_rd(`ISP_ACCEL_TAU, 32'hDEADBEEF, `ISP_ACCEL_TAU, v);
            check(v, 32'hDEADBEEF, "TAU sw->lw");
            bus_wr_rd(`ISP_ACCEL_COEF0 + 20, 32'h0001_8001, `ISP_ACCEL_COEF0 + 20, v);
            check(v, 32'hFFFF_8001, "COEF sign-extend sw->lw");
            bus_wr_rd(`ISP_ACCEL_CTRL, 32'h0000_0080, `ISP_ACCEL_CTRL, v);   // undefined bit (0x20 / 0x40 = REPLAY in v3)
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
            for (k = `ISP_ACCEL_BSUM0; k <= `ISP_ACCEL_LOC_SEL; k = k + 4) begin
                bus_read(k, v);
                check(v, 0, "V9 registers cleared by RESET mid-pass");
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
        mode = `ISP_MODE_ADAPTIVE; pval = 1283; npages = 64; gap = 0; seed = 1; misc = 0; rmf = 2823;
        if ($value$plusargs("VDIR=%s", vdir)) ;
        if ($value$plusargs("SET=%s", set_name)) ;
        if ($value$plusargs("MODE=%d", mode)) ;
        if ($value$plusargs("P=%d", pval)) ;
        if ($value$plusargs("NPAGES=%d", npages)) ;
        if ($value$plusargs("GAP=%d", gap)) ;
        if ($value$plusargs("SEED=%d", seed)) ;
        if ($value$plusargs("MISC=%d", misc)) ;
        if ($value$plusargs("RMF=%d", rmf)) ;
        rmm = 0;
        if ($value$plusargs("RMM=%d", rmm)) ;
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
