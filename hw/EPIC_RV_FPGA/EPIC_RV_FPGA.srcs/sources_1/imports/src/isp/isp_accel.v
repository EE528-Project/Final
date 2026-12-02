//==============================================================================
// isp_accel — ISP Accelerator (P3)
//
//   SPEC/02-algorithm.md  : filter, SUM, event open/update/close, FIFO limit
//   SPEC/interfaces/I2    : CSR map, CTRL commands, pass behavior
//   SPEC/interfaces/I5    : stream input (1 word = 2 samples per clock)
//   SPEC/01-conventions 5 : AHB slave rules (write without HTRANS,
//                           sw-then-lw returns the written value)
//
// Datapath (one word per clock, no stall):
//
//   s_din --> S0 window regs (17 samples) + working history update
//         --> S1 32 products h[i]*x  (2 lanes x 16 taps, DSP48)
//         --> S2 partial sums (groups of 4)
//         --> S3 acc -> y = acc >>> 15  (both lanes)
//         --> R1..R4 (v3 RUNNING, 02-algorithm 3.6; a plain delay for the other modes):
//               R1 baseline update (y0 then y1), R2 residual d and |d|,
//               R3 scale update, R4 tau[n] = (K * (Sd >> 8)) >> 16 (X28b: 8 fraction bits)
//         --> S4 SUM += |y0|+|y1| ; DETECT: compare/merge (y0 then y1), FIFO
//
//   DONE is set at the S4 edge of the 1024th word: 8 clocks after the edge
//   that takes it (I2 limit: 32).
//
// ROBUST mode (V9, 02-algorithm 3.5; I2 BSUM / LSUM / LOC_*), every pass:
//   S3 also registers the word's block b (= word index >> 6) and the four
//      table locations L_1..L_4[b] (+ L_LOC_SEL[b], 0 when LOC_SEL = 0)
//   S4 BSUM[b] = sum of y over the block (written at the block's last word)
//      LSUM[c] += |y0 - L_c[b]| + |y1 - L_c[b]|, c = 1..4 (LSUM[0] is SUM)
//      DETECT compares / merges d = y - L_LOC_SEL[b] (= y when LOC_SEL = 0),
//      so the event peak is d. The table is written by the firmware
//      (LOC_IDX, LOC_DATA); the candidate rules live only in the firmware.
//
// CSR timing: address phase is registered; HRDATA is a combinational mux of
// the current state in the data phase, so a read right after a write (its
// address phase overlaps the write's data phase) sees the written value.
//==============================================================================
`timescale 1ns / 1ps
`include "isp_defs.vh"

module isp_accel (
    input  wire        clk,
    input  wire        rst,
    // AHB slave (I2)
    input  wire        HSEL,
    input  wire        HREADY,
    input  wire        HWRITE,
    input  wire [31:0] HADDR,
    input  wire [31:0] HWDATA,
    input  wire [1:0]  HTRANS,
    input  wire [2:0]  HSIZE,
    output wire        HREADYOUT,
    output wire        HRESP,
    output wire [31:0] HRDATA,
    // stream (I5)
    input  wire        s_en,
    input  wire [3:0]  s_wea,
    input  wire [15:0] s_addr,
    input  wire [31:0] s_din,
    output wire [31:0] s_dout
);

    function integer clog2;
        input integer v;
        integer t;
        begin
            t = v - 1;
            clog2 = 0;
            while (t > 0) begin
                clog2 = clog2 + 1;
                t = t >> 1;
            end
        end
    endfunction

    localparam NT   = `ISP_NTAPS;             // taps
    localparam NH   = `ISP_NTAPS - 1;         // history samples
    localparam NWIN = `ISP_NTAPS + 1;         // window: x1, x0, hist[0..14]
    localparam NG   = `ISP_NTAPS / 4;         // adder groups of 4
    localparam NW   = `ISP_PAGE_WORDS;        // words per pass
    localparam FD   = `ISP_FIFO_DEPTH;        // FIFO entries
    localparam AW   = `ISP_WIDTH_M2;          // CSR address width
    localparam WCW  = clog2(NW) + 1;          // word counter (0..NW)
    localparam FPW  = clog2(FD);              // FIFO pointer
    localparam FCW  = clog2(FD) + 1;          // FIFO count (0..FD)
    localparam CIW  = clog2(NT);              // COEF index
    localparam YW   = 17;                     // y width (|y| <= 32768)
    localparam SHIFT = 15;                    // y = acc >>> 15 (02-algorithm 2)
    // ROBUST (V9)
    localparam NB   = `ISP_V9_NBLK;           // blocks per page (16)
    localparam NBW  = clog2(NB);              // block index width
    localparam BWL  = `ISP_V9_BLK_LOG2 - clog2(`ISP_SAMPLES_PER_WORD);  // log2 words/block (6)
    localparam NC   = `ISP_V9_NCAND;          // candidates c = 0..4
    localparam NL   = NC - 1;                 // stored candidates c = 1..4
    localparam NLW  = clog2(NL);              // stored candidate index width
    localparam NTAB = `ISP_V9_NTAB;           // LOC table entries (NL * NB)
    localparam TIW  = clog2(NTAB);            // LOC_IDX width
    localparam CSW  = clog2(NC);              // LOC_SEL width
    localparam LW   = YW;                     // location width (|L| <= 32768, a block mean)
    localparam DW   = YW + 1;                 // d = y - L width (|d| <= 65535)
    // RUNNING (v3, 02-algorithm 3.6)
    localparam RF   = `ISP_RM_FRAC_BITS;      // state fraction bits (16)
    localparam RXW  = 34;                     // intermediate width ((y << 16) - Bm, (|d| << 16) - Sd)

    localparam [WCW-1:0] WC_LAST = NW - 1;
    localparam [WCW-1:0] WC_FULL = NW;
    localparam [FCW-1:0] FC_FULL = FD;
    localparam [31:0]    COEF_END = `ISP_ACCEL_COEF0 + 4 * `ISP_NTAPS;
    localparam [31:0]    HIST_END = `ISP_ACCEL_HIST0 + 4 * `ISP_ACCEL_HIST_WORDS;   // v3: filter history CSRs
    localparam [31:0]    BSUM_END = `ISP_ACCEL_BSUM0 + 4 * NB;
    localparam [31:0]    LSUM_END = `ISP_ACCEL_LSUM0 + 4 * NC;
    localparam [31:0]    N_STEP   = `ISP_SAMPLES_PER_WORD;

    //--------------------------------------------------------------------------
    // State
    //--------------------------------------------------------------------------
    reg signed [15:0] coef [0:NT-1];
    reg        [31:0] tau;
    reg        [31:0] sum;
    reg        [31:0] drop;
    reg               busy, done, is_detect;
    reg         [2:0] f_tail;                 // 02 3.6.5: clocks left for the slots after the OUT pass's commit
    reg     [WCW-1:0] wcnt;                   // words taken in this pass

    // committed state (I2 3)
    reg signed [15:0] c_hist [0:NH-1];        // c_hist[0] = latest sample
    reg               c_open;
    reg        [31:0] c_pos;
    reg  signed [DW-1:0] c_peak;
    reg        [31:0] c_nsamp;
    // working state
    reg signed [15:0] w_hist [0:NH-1];
    reg               w_open;
    reg        [31:0] w_pos;
    reg  signed [DW-1:0] w_peak;
    reg        [31:0] w_nsamp;

    // event FIFO
    reg        [31:0] f_pos  [0:FD-1];
    reg  signed [DW-1:0] f_peak [0:FD-1];

    // ROBUST (V9): location table, candidate select, block / candidate sums
    reg  signed [LW-1:0] loc [0:NL-1][0:NB-1]; // loc[c-1][b] = L_c[b], c = 1..4 (LOC_IDX = NB*(c-1) + b)
    reg     [TIW-1:0] loc_idx;                // LOC_IDX
    reg     [CSW-1:0] loc_sel;                // LOC_SEL (0..4)
    reg signed [31:0] bsum [0:NB-1];          // BSUM[b]
    reg signed [31:0] bacc;                   // running sum of the current block
    reg        [31:0] lsum [0:NL-1];          // LSUM[c], c = 1..4 (LSUM[0] = sum)
    // RUNNING (v3): control and start values (RESET 0, written only while not BUSY), state
    localparam NS   = `ISP_RM_SLOTS;          // state slots (staggered lookback, 02-algorithm 3.6.2)
`ifdef ISP_RM_FOLD
    localparam FOLD = 1;                      // 02 3.6.5: one R1-R3 unit time-shared by the slots
`else
    localparam FOLD = 0;
`endif
    reg        [21:0] rm_ctl;                 // bit0 EN, bit1 KEEP, [7:4] sb, [11:8] ss, [13:12] LOAD, [15:14] OUT, 16 MULTI, 17 REV, [21:18] sa (v4)
    reg        [15:0] rm_k;
    reg        [31:0] rm_b0, rm_s0;
    reg signed [31:0] rm_b [0:NS-1];          // Bm per slot (int32, Q.16)
    reg        [31:0] rm_s [0:NS-1];          // Sd per slot (uint32, Q.16)
    reg        [31:0] rm_a [0:NS-1];          // As per slot (uint32, Q.16): STA short average (02 3.7, v4)
    reg     [FPW-1:0] f_rd, f_wr;
    reg     [FCW-1:0] f_cnt;

    integer i;

    //--------------------------------------------------------------------------
    // AHB: address phase registered, data phase applied
    //--------------------------------------------------------------------------
    wire rd_req = HSEL && HREADY && HTRANS[1] && !HWRITE;
    wire wr_req = HSEL && HREADY && HWRITE;            // no HTRANS (01-conv 5)

    reg          rd_v, wr_v;
    reg [AW-1:0] rd_a, wr_a;
    always @(posedge clk) begin
        if (rst) begin
            rd_v <= 1'b0;
            wr_v <= 1'b0;
            rd_a <= {AW{1'b0}};
            wr_a <= {AW{1'b0}};
        end else begin
            rd_v <= rd_req;
            wr_v <= wr_req;
            if (rd_req) rd_a <= {HADDR[AW-1:2], 2'b00};
            if (wr_req) wr_a <= {HADDR[AW-1:2], 2'b00};
        end
    end

    wire [31:0] rd_off = {{(32-AW){1'b0}}, rd_a};
    wire [31:0] wr_off = {{(32-AW){1'b0}}, wr_a};

    // write data phase
    wire wr_ctrl = wr_v && (wr_off == `ISP_ACCEL_CTRL);
    wire wr_tau  = wr_v && (wr_off == `ISP_ACCEL_TAU) && !busy;
    wire wr_coef = wr_v && (wr_off >= `ISP_ACCEL_COEF0) && (wr_off < COEF_END) && !busy;
    wire [31:0]    wr_cdif = wr_off - `ISP_ACCEL_COEF0;
    wire [CIW-1:0] wr_cidx = wr_cdif[CIW+1:2];
    // ROBUST table writes: ignored while BUSY; LOC_SEL only takes 0..4
    wire wr_lidx = wr_v && (wr_off == `ISP_ACCEL_LOC_IDX)  && !busy;
    wire wr_ldat = wr_v && (wr_off == `ISP_ACCEL_LOC_DATA) && !busy;
    wire wr_lsel = wr_v && (wr_off == `ISP_ACCEL_LOC_SEL)  && !busy && (HWDATA < NC);
    // RUNNING (v3) registers: ignored while BUSY, cleared by RESET
    wire wr_rmc  = wr_v && (wr_off == `ISP_ACCEL_RM_CTL) && !busy;
    wire wr_rmk  = wr_v && (wr_off == `ISP_ACCEL_RM_K)   && !busy;
    wire wr_rmb  = wr_v && (wr_off == `ISP_ACCEL_RM_B0)  && !busy;
    wire wr_rms  = wr_v && (wr_off == `ISP_ACCEL_RM_S0)  && !busy;
    // v3 filter history: word i = {hist[2i+1], hist[2i]}; written after RESET so that a request starting at page j
    // filters from the 15 samples before it (exact one-page answers); ignored while BUSY
    wire        wr_hist = wr_v && (wr_off >= `ISP_ACCEL_HIST0) && (wr_off < HIST_END) && !busy;
    wire [31:0] wr_hdif = wr_off - `ISP_ACCEL_HIST0;
    wire [31:0] wr_hidx = {2'b00, wr_hdif[31:2]};

    // CTRL: act only when exactly one defined bit is written (I2 2)
    wire cmd_reset  = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_RESET);
    wire cmd_stats  = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_ARM_STATS)  && !busy;
    wire cmd_detect = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_ARM_DETECT) && !busy && (f_cnt == 0);
    wire cmd_flush  = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_FLUSH)      && !busy && (f_cnt == 0);
    wire cmd_pop    = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_POP)        && !busy && (f_cnt != 0);
    // v3 page buffer: the same passes, fed from the page captured by the last DMA-fed pass
    wire cmd_rstats  = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_REPLAY_STATS)  && !busy;
    wire cmd_rdetect = wr_ctrl && (HWDATA == `ISP_ACCEL_CTRL_REPLAY_DETECT) && !busy && (f_cnt == 0);
    wire cmd_arm    = cmd_stats || cmd_detect || cmd_rstats || cmd_rdetect;

    always @(posedge clk) begin
        if (rst) begin
            tau <= 32'd0;
            for (i = 0; i < NT; i = i + 1) coef[i] <= 16'sd0;
        end else begin
            if (wr_tau)  tau <= HWDATA;
            if (wr_coef) coef[wr_cidx] <= HWDATA[15:0];
        end
    end

    // LOC table: kept by CTRL RESET like COEF (the firmware rewrites it every page)
    integer k;
    always @(posedge clk) begin
        if (rst) begin
            for (i = 0; i < NL; i = i + 1)
                for (k = 0; k < NB; k = k + 1) loc[i][k] <= {LW{1'b0}};
        end else if (wr_ldat) begin
            loc[loc_idx[TIW-1:NBW]][loc_idx[NBW-1:0]] <= HWDATA[LW-1:0];
        end
    end

    // LOC_IDX (auto-increment after LOC_DATA), LOC_SEL: cleared by RESET, so FIXED /
    // ADAPTIVE requests always run with L = 0
    always @(posedge clk) begin
        if (rst || cmd_reset) begin
            loc_idx <= {TIW{1'b0}};
            loc_sel <= {CSW{1'b0}};
        end else begin
            if (wr_lidx)      loc_idx <= HWDATA[TIW-1:0];
            else if (wr_ldat) loc_idx <= loc_idx + 1'b1;
            if (wr_lsel)      loc_sel <= HWDATA[CSW-1:0];
        end
    end

    always @(posedge clk) begin
        if (rst || cmd_reset) begin
            rm_ctl <= 22'd0;
            rm_k   <= 16'd0;
            rm_b0  <= 32'd0;
            rm_s0  <= 32'd0;
        end else begin
            if (wr_rmc) rm_ctl <= HWDATA[21:0];
            if (wr_rmk) rm_k   <= HWDATA[15:0];
            if (wr_rmb) rm_b0  <= HWDATA;
            if (wr_rms) rm_s0  <= HWDATA;
        end
    end
    wire       rm_en = rm_ctl[0];
    wire [31:0] rm_ctl_w = {10'd0, rm_ctl};
    wire       rm_keep = |(rm_ctl_w & `ISP_ACCEL_RM_KEEP);
    wire       rm_multi = |(rm_ctl_w & `ISP_ACCEL_RM_MULTI);
    wire       rm_rev   = |(rm_ctl_w & `ISP_ACCEL_RM_REV);   // 02 3.6.3: next REPLAY_DETECT runs the buffer backward
    wire [1:0] rm_ld   = rm_ctl_w[`ISP_ACCEL_RM_LOAD_LSB +: 2];
    wire [1:0] rm_os   = rm_ctl_w[`ISP_ACCEL_RM_OUT_LSB +: 2];
    wire [1:0] load_slot = (rm_multi && rm_ld < NS) ? rm_ld : 2'd0;   // single mode: slot 0 only
    wire       load_any  = rm_multi ? (rm_ld < NS) : !rm_keep;            // v4 (02 3.6.4): MULTI with LOAD >= NS loads no slot
    wire [1:0] out_slot  = (rm_multi && rm_os < NS) ? rm_os : 2'd0;
    wire       arm_det   = cmd_detect || cmd_rdetect;                  // the state loads only at a DETECT ARM
    wire [3:0] rm_sb = rm_ctl[`ISP_ACCEL_RM_SB_LSB +: 4];
    wire [3:0] rm_ss = rm_ctl[`ISP_ACCEL_RM_SS_LSB +: 4];
    wire [3:0] rm_sa = rm_ctl_w[`ISP_ACCEL_RM_SA_LSB +: 4];   // 02 3.7: recursive STA/LTA when non-zero
    wire       sta_en = (rm_sa != 4'd0);

    //--------------------------------------------------------------------------
    // S0: take a word, build the 17-sample window, advance working history
    //--------------------------------------------------------------------------
    // v3: words come from the stream (DMA) or, in a REPLAY pass, from the page buffer.
    // Every stream word taken is also written to the buffer (1 RAMB36 for 1,024 x 32).
    reg               replay;                 // this pass replays the buffer
    reg               rev;                    // 02 3.6.3: this REPLAY_DETECT reads the buffer backward, emits and commits nothing
    reg     [WCW-1:0] rptr;                   // next buffer word to read
    reg               r_v;                    // r_din valid this clock
    reg        [31:0] r_din;
    reg        [31:0] pbuf [0:NW-1];
    wire take_ext = busy && !replay && s_en && (s_wea != 4'd0) && (wcnt != WC_FULL);
    wire take_int = busy &&  replay && r_v && (wcnt != WC_FULL);
    wire take     = take_ext || take_int;
    // 02 3.6.5 (FOLD build): a MULTI REPLAY_DETECT pass reads one word every NS clocks; the slots use the gaps
    wire fold_en  = (FOLD != 0) && rm_en && rm_multi && is_detect && replay && (NS > 1);
    reg  [1:0] fold_cnt;
    wire rd_en    = busy && replay && (rptr != WC_FULL) && (!fold_en || fold_cnt == 2'd0);
    wire [31:0] din = replay ? r_din : s_din;
    wire signed [15:0] x0 = rev ? din[31:16] : din[15:0];   // smaller n (REV: of the reversed stream)
    wire signed [15:0] x1 = rev ? din[15:0]  : din[31:16];

`ifdef ISP_ASIC_SRAM
    // X89 (ASIC only): pbuf on one OpenRAM macro, 256 rows x 128 bit (4 words per row, byte write mask).
    // Port 0 writes lane wcnt[1:0] of row wcnt[9:2]; port 1 reads a row, the lane is selected one clock later.
    // r_din keeps its value between reads, as the register in the default build does.
    wire [WCW-2:0] a_w = wcnt[WCW-2:0];
    wire [WCW-2:0] a_r = rev ? ~rptr[WCW-2:0] : rptr[WCW-2:0];
    wire [127:0]   sram_dout;
    reg  [1:0]     r_lane;
    reg            r_new;
    reg  [31:0]    r_hold;
`ifdef ISP_ASIC_CG
    // X103 (ASIC only): each macro port's clock is gated by its own select, so the macro is clocked only on access.
    wire sram_clk0, sram_clk1;
    sky130_fd_sc_hd__dlclkp_1 u_icg0 (.CLK(clk), .GATE(take_ext), .GCLK(sram_clk0));
    sky130_fd_sc_hd__dlclkp_1 u_icg1 (.CLK(clk), .GATE(rd_en),    .GCLK(sram_clk1));
`else
    wire sram_clk0 = clk, sram_clk1 = clk;
`endif
    sky130_sram_1rw1r_128x256_8 u_pbuf (
        .clk0(sram_clk0), .csb0(!take_ext), .web0(1'b0), .wmask0(16'hF << (4 * a_w[1:0])),
        .addr0(a_w[WCW-2:2]), .din0({4{s_din}}), .dout0(),
        .clk1(sram_clk1), .csb1(!rd_en), .addr1(a_r[WCW-2:2]), .dout1(sram_dout));
    always @(posedge clk) begin
        r_new <= rd_en;
        if (rd_en) r_lane <= a_r[1:0];
        r_hold <= r_din;
    end
    always @(*) r_din = r_new ? sram_dout[32 * r_lane +: 32] : r_hold;
`else
    always @(posedge clk) begin               // buffer write port (no reset: BRAM)
        if (take_ext) pbuf[wcnt[WCW-2:0]] <= s_din;
    end
    always @(posedge clk) begin               // buffer read port (no reset: BRAM)
        if (rd_en) r_din <= pbuf[rev ? ~rptr[WCW-2:0] : rptr[WCW-2:0]];   // REV: last word first
    end
`endif
    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            rptr <= {WCW{1'b0}};
            r_v  <= 1'b0;
            fold_cnt <= 2'd0;
        end else begin
            r_v <= rd_en;
            if (rd_en) rptr <= rptr + 1'b1;
            if (fold_en && busy) fold_cnt <= (fold_cnt == NS - 1) ? 2'd0 : fold_cnt + 2'd1;
        end
    end

    reg               a_v, a_last;
    reg signed [15:0] win [0:NWIN-1];         // win[0]=x1, win[1]=x0, win[2+k]=hist[k]

    always @(posedge clk) begin
        if (rst || cmd_reset) begin
            for (i = 0; i < NH; i = i + 1) w_hist[i] <= 16'sd0;
        end else if (cmd_arm) begin                // REV: the backward pass starts the filter from zeros
            for (i = 0; i < NH; i = i + 1) w_hist[i] <= (cmd_rdetect && rm_rev) ? 16'sd0 : c_hist[i];
        end else if (take) begin
            w_hist[0] <= x1;
            w_hist[1] <= x0;
            for (i = 2; i < NH; i = i + 1) w_hist[i] <= w_hist[i-2];
        end
    end

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            a_v    <= 1'b0;
            a_last <= 1'b0;
        end else begin
            a_v    <= take;
            a_last <= take && (wcnt == WC_LAST);
        end
        if (take) begin
            win[0] <= x1;
            win[1] <= x0;
            for (i = 0; i < NH; i = i + 1) win[i+2] <= w_hist[i];
        end
    end

    //--------------------------------------------------------------------------
    // S1: products.  y0 = sum h[i]*win[i+1],  y1 = sum h[i]*win[i]
    //--------------------------------------------------------------------------
    reg               b_v, b_last;
    reg signed [31:0] p0 [0:NT-1];
    reg signed [31:0] p1 [0:NT-1];

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            b_v    <= 1'b0;
            b_last <= 1'b0;
        end else begin
            b_v    <= a_v;
            b_last <= a_last;
        end
        for (i = 0; i < NT; i = i + 1) begin
            p0[i] <= coef[i] * win[i+1];
            p1[i] <= coef[i] * win[i];
        end
    end

    //--------------------------------------------------------------------------
    // S2: partial sums (no overflow: any subset sum < 2^30)
    //--------------------------------------------------------------------------
    reg               c_v, c_last;
    reg signed [31:0] q0 [0:NG-1];
    reg signed [31:0] q1 [0:NG-1];

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            c_v    <= 1'b0;
            c_last <= 1'b0;
        end else begin
            c_v    <= b_v;
            c_last <= b_last;
        end
        for (i = 0; i < NG; i = i + 1) begin
            q0[i] <= p0[4*i] + p0[4*i+1] + p0[4*i+2] + p0[4*i+3];
            q1[i] <= p1[4*i] + p1[4*i+1] + p1[4*i+2] + p1[4*i+3];
        end
    end

    //--------------------------------------------------------------------------
    // S3: acc and y = acc >>> 15 (arithmetic, floor)
    //--------------------------------------------------------------------------
    reg signed [31:0] acc0, acc1;
    always @* begin
        acc0 = 32'sd0;
        acc1 = 32'sd0;
        for (i = 0; i < NG; i = i + 1) begin
            acc0 = acc0 + q0[i];
            acc1 = acc1 + q1[i];
        end
    end
    wire signed [31:0] sh0 = acc0 >>> SHIFT;
    wire signed [31:0] sh1 = acc1 >>> SHIFT;

    reg                  t_v, t_last;         // S3 outputs (before R1..R4)
    reg signed [YW-1:0]  t_y0, t_y1;

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            t_v    <= 1'b0;
            t_last <= 1'b0;
        end else begin
            t_v    <= c_v;
            t_last <= c_last;
        end
        t_y0 <= sh0[YW-1:0];
        t_y1 <= sh1[YW-1:0];
    end

    // ROBUST: block of the word entering S4 and its table locations (registered here,
    // so S4 only subtracts). s3_wc = words that entered S4 in this pass.
    reg  [BWL+NBW-1:0]   s3_wc;
    wire [NBW-1:0]       s3_blk = s3_wc[BWL+NBW-1:BWL];
    reg  [NBW-1:0]       t_blk;
    reg                  t_blast;             // last word of its block
    reg  signed [LW-1:0] t_l [0:NL-1];        // L_c[b], c = 1..4
    reg  signed [LW-1:0] t_ls;                // L_LOC_SEL[b] (0 for LOC_SEL = 0)
    wire [CSW-1:0]       sel_m1 = loc_sel - 1'b1;     // LOC_SEL 1..4 -> bank 0..3

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) s3_wc <= {(BWL+NBW){1'b0}};
        else if (c_v)                    s3_wc <= s3_wc + 1'b1;
        t_blk   <= s3_blk;
        t_blast <= &s3_wc[BWL-1:0];
        for (i = 0; i < NL; i = i + 1) t_l[i] <= loc[i][s3_blk];
        t_ls    <= (loc_sel == 0) ? {LW{1'b0}} : loc[sel_m1[NLW-1:0]][s3_blk];
    end

    // 02 3.6.5 pass sequencer: a new word (t_v) is slot 0's pass; in FOLD the next NS - 1 clocks replay the held
    // word for slots 1 .. NS - 1 (the replay throttle guarantees no new word meanwhile). Without FOLD: p_* = t_*.
    reg  [1:0]           f_k;                 // slot of the next held pass (0: none)
    reg  signed [YW-1:0] h_y0, h_y1;
    reg                  h_last, h_blast;
    reg  [NBW-1:0]       h_blk;
    reg  signed [LW-1:0] h_l [0:NL-1];
    reg  signed [LW-1:0] h_ls;
    wire                 p_held = (FOLD != 0) && !t_v && (f_k != 2'd0);
    wire                 p_v    = t_v || p_held;
    wire [1:0]           p_sl   = p_held ? f_k : 2'd0;
    wire signed [YW-1:0] p_y0   = p_held ? h_y0 : t_y0;
    wire signed [YW-1:0] p_y1   = p_held ? h_y1 : t_y1;
    wire                 p_last = p_held ? h_last : t_last;
    wire                 p_blast = p_held ? h_blast : t_blast;
    wire [NBW-1:0]       p_blk  = p_held ? h_blk : t_blk;
    wire signed [LW-1:0] p_ls   = p_held ? h_ls : t_ls;
    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) f_k <= 2'd0;
        else if (t_v && fold_en)          f_k <= (NS > 1) ? 2'd1 : 2'd0;
        else if (p_held)                  f_k <= (f_k == NS - 1) ? 2'd0 : f_k + 2'd1;
        if (t_v) begin
            h_y0 <= t_y0; h_y1 <= t_y1; h_last <= t_last; h_blast <= t_blast; h_blk <= t_blk; h_ls <= t_ls;
            for (i = 0; i < NL; i = i + 1) h_l[i] <= t_l[i];
        end
    end

    //--------------------------------------------------------------------------
    // R1..R4: RUNNING (v3, 02-algorithm 3.6). The other signals pass through
    // four registers unchanged, so every mode sees the same S4 inputs as before.
    //   R1  Bm = Bm + (((y << 16) - Bm) >>> sb), y0 then y1   (loop: Bm)
    //   R2  d = y - (Bm >>> 16) with the Bm after that sample ; |d|
    //   R3  Sd = Sd + (((|d| << 16) - Sd) >>> ss), d0 then d1  (loop: Sd)
    //   R4  tau[n] = (K * (Sd >> 8)) >> 16 with the Sd after that sample (the scale keeps 8 fraction
    //       bits: data whose noise is about one count still get a fine threshold, X28b)
    // Bm <- RM_B0 and Sd <- RM_S0 at a DETECT ARM unless KEEP (lookback, 02-algorithm 3.6.1); the state advances only
    // during DETECT passes and only when EN (STATS passes leave it unchanged). MULTI (staggered lookback, 3.6.2): RM_SLOTS
    // copies of the state run on the same samples; a DETECT ARM loads only slot LOAD, and slot OUT drives d[n], tau[n].
    //--------------------------------------------------------------------------
    genvar gs;
    // R1 (every slot; FOLD: one unit for slot p_sl)
    wire signed [RXW-1:0] r1_y0s = {{(RXW-YW-RF){p_y0[YW-1]}}, p_y0, {RF{1'b0}}};
    wire signed [RXW-1:0] r1_y1s = {{(RXW-YW-RF){p_y1[YW-1]}}, p_y1, {RF{1'b0}}};
    wire signed [RXW-1:0] r1_b2a [0:NS-1];
    wire signed [15:0]    r1_h1a [0:NS-1];    // Bm >>> 16 after y0
    wire signed [15:0]    r1_h2a [0:NS-1];    // Bm >>> 16 after y1
    generate if (FOLD == 0) begin : g_r1p
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r1
            wire signed [RXW-1:0] bx = {{(RXW-32){rm_b[gs][31]}}, rm_b[gs]};
            wire signed [RXW-1:0] e0 = r1_y0s - bx;
            wire signed [RXW-1:0] b1 = bx + (e0 >>> rm_sb);
            wire signed [RXW-1:0] e1 = r1_y1s - b1;
            wire signed [RXW-1:0] b2 = b1 + (e1 >>> rm_sb);
            assign r1_b2a[gs] = b2;
            assign r1_h1a[gs] = b1[31:16];
            assign r1_h2a[gs] = b2[31:16];
        end
    end else begin : g_r1f
        wire signed [31:0]    bsel = rm_b[p_sl];
        wire signed [RXW-1:0] bx = {{(RXW-32){bsel[31]}}, bsel};
        wire signed [RXW-1:0] e0 = r1_y0s - bx;
        wire signed [RXW-1:0] b1 = bx + (e0 >>> rm_sb);
        wire signed [RXW-1:0] e1 = r1_y1s - b1;
        wire signed [RXW-1:0] b2 = b1 + (e1 >>> rm_sb);
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r1o
            assign r1_b2a[gs] = b2;
            assign r1_h1a[gs] = b1[31:16];
            assign r1_h2a[gs] = b2[31:16];
        end
    end endgenerate
    reg                   x_v, x_last, x_blast;
    reg  signed [YW-1:0]  x_y0, x_y1;
    reg  [NBW-1:0]        x_blk;
    reg  signed [LW-1:0]  x_l [0:NL-1];
    reg  signed [LW-1:0]  x_ls;
    reg  signed [15:0]    x_b1 [0:NS-1];      // per slot: Bm >>> 16 after y0, after y1 (|Bm| < 2^31)
    reg  signed [15:0]    x_b2 [0:NS-1];
    reg  [1:0]            x_sl, u_sl, v_sl; // 02 3.6.5: slot of the pass in each stage (0 without FOLD)
    always @(posedge clk) begin
        for (i = 0; i < NS; i = i + 1) begin
            if (rst || cmd_reset)                rm_b[i] <= 32'sd0;
            else if (arm_det)                    rm_b[i] <= (i == load_slot && load_any) ? rm_b0 : rm_b[i];
            else if (p_v && rm_en && is_detect && (FOLD == 0 || i == p_sl)) rm_b[i] <= r1_b2a[i][31:0];
        end
        if (rst || cmd_reset || cmd_arm) begin
            x_v <= 1'b0; x_last <= 1'b0;
        end else begin
            x_v <= p_v;  x_last <= p_last;
        end
        x_y0 <= p_y0; x_y1 <= p_y1; x_blk <= p_blk; x_blast <= p_blast; x_ls <= p_ls; x_sl <= p_sl;
        for (i = 0; i < NL; i = i + 1) x_l[i] <= p_held ? h_l[i] : t_l[i];
        for (i = 0; i < NS; i = i + 1) begin
            x_b1[i] <= r1_h1a[i];
            x_b2[i] <= r1_h2a[i];
        end
    end
    // R2 (every slot's |d|; the OUT slot's d goes on to the event logic; FOLD: slot x_sl only)
    wire signed [DW-1:0]  r2_d0a [0:NS-1];
    wire signed [DW-1:0]  r2_d1a [0:NS-1];
    generate if (FOLD == 0) begin : g_r2p
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r2
            assign r2_d0a[gs] = {x_y0[YW-1], x_y0} - {{(DW-16){x_b1[gs][15]}}, x_b1[gs]};
            assign r2_d1a[gs] = {x_y1[YW-1], x_y1} - {{(DW-16){x_b2[gs][15]}}, x_b2[gs]};
        end
    end else begin : g_r2f
        wire signed [DW-1:0] d0 = {x_y0[YW-1], x_y0} - {{(DW-16){x_b1[0][15]}}, x_b1[0]};
        wire signed [DW-1:0] d1 = {x_y1[YW-1], x_y1} - {{(DW-16){x_b2[0][15]}}, x_b2[0]};
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r2o
            assign r2_d0a[gs] = d0;
            assign r2_d1a[gs] = d1;
        end
    end endgenerate
    reg                   u_v, u_last, u_blast;
    reg  signed [YW-1:0]  u_y0, u_y1;
    reg  [NBW-1:0]        u_blk;
    reg  signed [LW-1:0]  u_l [0:NL-1];
    reg  signed [LW-1:0]  u_ls;
    reg  signed [DW-1:0]  u_d0, u_d1;         // the OUT slot's residual
    reg         [DW-2:0]  u_a0 [0:NS-1];      // per slot |d| <= 65535
    reg         [DW-2:0]  u_a1 [0:NS-1];
    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            u_v <= 1'b0; u_last <= 1'b0;
        end else begin
            u_v <= x_v;  u_last <= x_last;
        end
        u_y0 <= x_y0; u_y1 <= x_y1; u_blk <= x_blk; u_blast <= x_blast; u_ls <= x_ls;
        for (i = 0; i < NL; i = i + 1) u_l[i] <= x_l[i];
        u_d0 <= r2_d0a[(FOLD != 0) ? 2'd0 : out_slot];   // FOLD: this pass's slot (gated to OUT at R4)
        u_d1 <= r2_d1a[(FOLD != 0) ? 2'd0 : out_slot];
        u_sl <= x_sl;
        for (i = 0; i < NS; i = i + 1) begin
            u_a0[i] <= r2_d0a[i][DW-1] ? -r2_d0a[i][DW-2:0] : r2_d0a[i][DW-2:0];
            u_a1[i] <= r2_d1a[i][DW-1] ? -r2_d1a[i][DW-2:0] : r2_d1a[i][DW-2:0];
        end
    end
    // R3 (every slot; the OUT slot's Sd goes on to the threshold; FOLD: slot u_sl only)
    wire signed [RXW-1:0] r3_s2a [0:NS-1];
    wire        [23:0]    r3_h1a [0:NS-1];    // Sd >> 8 after d0
    wire        [23:0]    r3_h2a [0:NS-1];    // Sd >> 8 after d1
    wire signed [RXW-1:0] r3_a2a [0:NS-1];    // 02 3.7: As after d1
    wire        [15:0]    r3_v1a [0:NS-1];    // As >> 16 after d0
    wire        [15:0]    r3_v2a [0:NS-1];    // As >> 16 after d1
    generate if (FOLD == 0) begin : g_r3p
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r3
            wire signed [RXW-1:0] sx  = {{(RXW-32){1'b0}}, rm_s[gs]};
            wire signed [RXW-1:0] a0s = {{(RXW-(DW-1)-RF){1'b0}}, u_a0[gs], {RF{1'b0}}};
            wire signed [RXW-1:0] a1s = {{(RXW-(DW-1)-RF){1'b0}}, u_a1[gs], {RF{1'b0}}};
            wire signed [RXW-1:0] e0  = a0s - sx;
            wire signed [RXW-1:0] s1  = sx + (e0 >>> rm_ss);
            wire signed [RXW-1:0] e1  = a1s - s1;
            wire signed [RXW-1:0] s2  = s1 + (e1 >>> rm_ss);
            assign r3_s2a[gs] = s2;
            assign r3_h1a[gs] = s1[31:8];
            assign r3_h2a[gs] = s2[31:8];
            // 02 3.7: As = As + (((|d| << 16) - As) >>> sa), d0 then d1; v = As >> 16
            wire signed [RXW-1:0] ax  = {{(RXW-32){1'b0}}, rm_a[gs]};
            wire signed [RXW-1:0] f0  = a0s - ax;
            wire signed [RXW-1:0] q1  = ax + (f0 >>> rm_sa);
            wire signed [RXW-1:0] f1  = a1s - q1;
            wire signed [RXW-1:0] q2  = q1 + (f1 >>> rm_sa);
            assign r3_a2a[gs] = q2;
            assign r3_v1a[gs] = q1[31:16];
            assign r3_v2a[gs] = q2[31:16];
        end
    end else begin : g_r3f
        wire        [31:0]    ssel = rm_s[u_sl];
        wire signed [RXW-1:0] sx  = {{(RXW-32){1'b0}}, ssel};
        wire signed [RXW-1:0] a0s = {{(RXW-(DW-1)-RF){1'b0}}, u_a0[0], {RF{1'b0}}};
        wire signed [RXW-1:0] a1s = {{(RXW-(DW-1)-RF){1'b0}}, u_a1[0], {RF{1'b0}}};
        wire signed [RXW-1:0] e0  = a0s - sx;
        wire signed [RXW-1:0] s1  = sx + (e0 >>> rm_ss);
        wire signed [RXW-1:0] e1  = a1s - s1;
        wire signed [RXW-1:0] s2  = s1 + (e1 >>> rm_ss);
        wire        [31:0]    asel = rm_a[u_sl];
        wire signed [RXW-1:0] ax  = {{(RXW-32){1'b0}}, asel};
        wire signed [RXW-1:0] f0  = a0s - ax;
        wire signed [RXW-1:0] q1  = ax + (f0 >>> rm_sa);
        wire signed [RXW-1:0] f1  = a1s - q1;
        wire signed [RXW-1:0] q2  = q1 + (f1 >>> rm_sa);
        for (gs = 0; gs < NS; gs = gs + 1) begin : g_r3o
            assign r3_s2a[gs] = s2;
            assign r3_h1a[gs] = s1[31:8];
            assign r3_h2a[gs] = s2[31:8];
            assign r3_a2a[gs] = q2;
            assign r3_v1a[gs] = q1[31:16];
            assign r3_v2a[gs] = q2[31:16];
        end
    end endgenerate
    reg                   v_v, v_last, v_blast;
    reg  signed [YW-1:0]  v_y0, v_y1;
    reg  [NBW-1:0]        v_blk;
    reg  signed [LW-1:0]  v_l [0:NL-1];
    reg  signed [LW-1:0]  v_ls;
    reg  signed [DW-1:0]  v_d0, v_d1;
    reg         [23:0]    v_s1, v_s2;         // the OUT slot's Sd >> 8 after d0, after d1 (Sd < 2^32)
    always @(posedge clk) begin
        for (i = 0; i < NS; i = i + 1) begin
            if (rst || cmd_reset)                rm_s[i] <= 32'd0;
            else if (arm_det)                    rm_s[i] <= (i == load_slot && load_any) ? rm_s0 : rm_s[i];
            else if (u_v && rm_en && is_detect && (FOLD == 0 || i == u_sl)) rm_s[i] <= r3_s2a[i][31:0];
            // 02 3.7: As loads RM_S0 with Sd and advances with it while sa != 0
            if (rst || cmd_reset)                rm_a[i] <= 32'd0;
            else if (arm_det)                    rm_a[i] <= (i == load_slot && load_any) ? rm_s0 : rm_a[i];
            else if (u_v && rm_en && is_detect && sta_en && (FOLD == 0 || i == u_sl)) rm_a[i] <= r3_a2a[i][31:0];
        end
        if (rst || cmd_reset || cmd_arm) begin
            v_v <= 1'b0; v_last <= 1'b0;
        end else begin
            v_v <= u_v;  v_last <= u_last;
        end
        v_y0 <= u_y0; v_y1 <= u_y1; v_blk <= u_blk; v_blast <= u_blast; v_ls <= u_ls;
        for (i = 0; i < NL; i = i + 1) v_l[i] <= u_l[i];
        v_d0 <= sta_en ? {{(DW-16){1'b0}}, r3_v1a[(FOLD != 0) ? 2'd0 : out_slot]} : u_d0;   // 02 3.7: v = As >> 16
        v_d1 <= sta_en ? {{(DW-16){1'b0}}, r3_v2a[(FOLD != 0) ? 2'd0 : out_slot]} : u_d1;
        v_s1 <= r3_h1a[(FOLD != 0) ? 2'd0 : out_slot];
        v_s2 <= r3_h2a[(FOLD != 0) ? 2'd0 : out_slot];
        v_sl <= u_sl;
    end
    // R4 -> S4 inputs
    wire [39:0]           r4_m0 = rm_k * v_s1;        // < 2^40 (16 x 24 bit: one DSP48)
    wire [39:0]           r4_m1 = rm_k * v_s2;
    reg                   d_v, d_last, d_blast;
    reg  signed [YW-1:0]  y0, y1;
    reg  [NBW-1:0]        d_blk;
    reg  signed [LW-1:0]  d_l [0:NL-1];
    reg  signed [LW-1:0]  d_ls;
    reg  signed [DW-1:0]  rm_d0, rm_d1;
    reg         [23:0]    rm_t0, rm_t1;
    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            d_v <= 1'b0; d_last <= 1'b0;
        end else begin
            d_v <= v_v && (!fold_en || v_sl == out_slot);  d_last <= v_last;   // FOLD: one pass per word (OUT)
        end
        y0 <= v_y0; y1 <= v_y1; d_blk <= v_blk; d_blast <= v_blast; d_ls <= v_ls;
        for (i = 0; i < NL; i = i + 1) d_l[i] <= v_l[i];
        rm_d0 <= v_d0;
        rm_d1 <= v_d1;
        rm_t0 <= r4_m0[39:16];
        rm_t1 <= r4_m1[39:16];
    end

    //--------------------------------------------------------------------------
    // S4: SUM and event merge, sample y0 (n) then y1 (n+1)
    //--------------------------------------------------------------------------
    wire signed [31:0] y0x  = {{(32-YW){y0[YW-1]}}, y0};
    wire signed [31:0] y1x  = {{(32-YW){y1[YW-1]}}, y1};
    wire signed [31:0] taus = tau;
    wire [YW-1:0] ay0 = y0[YW-1] ? -y0 : y0;  // |y| <= 32768 fits YW bits
    wire [YW-1:0] ay1 = y1[YW-1] ? -y1 : y1;
    wire [31:0]   n0  = w_nsamp;
    wire [31:0]   n1  = w_nsamp + 32'd1;

    // detection input d = y - L_LOC_SEL[b] (02-algorithm 3.5; = y when LOC_SEL = 0),
    // or the RUNNING residual with its per-sample threshold (3.6, RM_CTL.EN)
    wire signed [DW-1:0] e0  = rm_en ? rm_d0 : ({y0[YW-1], y0} - {d_ls[LW-1], d_ls});
    wire signed [DW-1:0] e1  = rm_en ? rm_d1 : ({y1[YW-1], y1} - {d_ls[LW-1], d_ls});
    wire signed [31:0]   t0x = rm_en ? {8'd0, rm_t0} : taus;
    wire signed [31:0]   t1x = rm_en ? {8'd0, rm_t1} : taus;
    wire signed [31:0]   e0x = {{(32-DW){e0[DW-1]}}, e0};
    wire signed [31:0]   e1x = {{(32-DW){e1[DW-1]}}, e1};

    reg                 m_open;
    reg [31:0]          m_pos;
    reg signed [DW-1:0] m_peak;
    reg                 m_close;
    reg [31:0]          m_cpos;
    reg signed [DW-1:0] m_cpeak;

    always @* begin
        m_open  = w_open;
        m_pos   = w_pos;
        m_peak  = w_peak;
        m_close = 1'b0;
        m_cpos  = 32'd0;
        m_cpeak = {DW{1'b0}};
        // sample n0
        if (e0x > t0x) begin
            if (!m_open) begin
                m_open = 1'b1; m_pos = n0; m_peak = e0;
            end else if (e0 > m_peak) begin
                m_pos = n0; m_peak = e0;
            end
        end else if (m_open) begin
            m_close = 1'b1; m_cpos = m_pos; m_cpeak = m_peak; m_open = 1'b0;
        end
        // sample n1 (at most one close per word: a close needs d0 <= tau,
        // so the event is not open again before d1)
        if (e1x > t1x) begin
            if (!m_open) begin
                m_open = 1'b1; m_pos = n1; m_peak = e1;
            end else if (e1 > m_peak) begin
                m_pos = n1; m_peak = e1;
            end
        end else if (m_open) begin
            m_close = 1'b1; m_cpos = m_pos; m_cpeak = m_peak; m_open = 1'b0;
        end
    end

    //--------------------------------------------------------------------------
    // S4 (ROBUST, every pass): BSUM per block, LSUM per stored candidate
    //--------------------------------------------------------------------------
    wire signed [31:0] bnext = bacc + y0x + y1x;

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            bacc <= 32'sd0;
            for (i = 0; i < NB; i = i + 1) bsum[i] <= 32'sd0;
        end else if (d_v) begin
            if (d_blast) begin
                bsum[d_blk] <= bnext;
                bacc        <= 32'sd0;
            end else begin
                bacc        <= bnext;
            end
        end
    end

    // per stored candidate c: |y0 - L_c[b]| + |y1 - L_c[b]|  (each |d| <= 65535)
    wire [NL*DW-1:0] lsum_add;
    genvar gc;
    generate
        for (gc = 0; gc < NL; gc = gc + 1) begin : g_lsum
            wire signed [DW-1:0] r0  = {y0[YW-1], y0} - {d_l[gc][LW-1], d_l[gc]};
            wire signed [DW-1:0] r1  = {y1[YW-1], y1} - {d_l[gc][LW-1], d_l[gc]};
            wire        [DW-2:0] ar0 = r0[DW-1] ? -r0[DW-2:0] : r0[DW-2:0];
            wire        [DW-2:0] ar1 = r1[DW-1] ? -r1[DW-2:0] : r1[DW-2:0];
            assign lsum_add[gc*DW +: DW] = {1'b0, ar0} + {1'b0, ar1};
        end
    endgenerate

    always @(posedge clk) begin
        if (rst || cmd_reset || cmd_arm) begin
            for (i = 0; i < NL; i = i + 1) lsum[i] <= 32'd0;
        end else if (d_v) begin
            for (i = 0; i < NL; i = i + 1)
                lsum[i] <= lsum[i] + {{(32-DW){1'b0}}, lsum_add[i*DW +: DW]};
        end
    end

    wire ev_close = d_v && is_detect && m_close && !rev;    // REV: no events, no drops
    // FIFO is empty at ARM_DETECT and POP is ignored while BUSY,
    // so "FIFO full" == "closed_count > FIFO_DEPTH" (I2 3)
    wire ev_push  = ev_close && (f_cnt != FC_FULL);
    wire ev_drop  = ev_close && (f_cnt == FC_FULL);
    wire fl_push  = cmd_flush && c_open;
    wire pass_end = d_v && d_last;

    //--------------------------------------------------------------------------
    // Pass control, committed / working state
    //--------------------------------------------------------------------------
    always @(posedge clk) begin
        if (rst || cmd_reset) begin
            busy      <= 1'b0;
            done      <= 1'b0;
            f_tail    <= 3'd0;
            is_detect <= 1'b0;
            replay    <= 1'b0;
            rev       <= 1'b0;
            wcnt      <= {WCW{1'b0}};
            sum       <= 32'd0;
            drop      <= 32'd0;
            c_open    <= 1'b0;
            c_pos     <= 32'd0;
            c_peak    <= {DW{1'b0}};
            c_nsamp   <= 32'd0;
            w_open    <= 1'b0;
            w_pos     <= 32'd0;
            w_peak    <= {DW{1'b0}};
            w_nsamp   <= 32'd0;
            for (i = 0; i < NH; i = i + 1) c_hist[i] <= 16'sd0;
        end else if (cmd_arm) begin
            busy      <= 1'b1;
            done      <= 1'b0;
            f_tail    <= 3'd0;
            is_detect <= cmd_detect || cmd_rdetect;
            replay    <= cmd_rstats || cmd_rdetect;
            rev       <= cmd_rdetect && rm_rev;
            wcnt      <= {WCW{1'b0}};
            sum       <= 32'd0;
            w_open    <= c_open;
            w_pos     <= c_pos;
            w_peak    <= c_peak;
            w_nsamp   <= c_nsamp;
        end else begin
            if (take) wcnt <= wcnt + 1'b1;
            if (d_v) begin
                sum     <= sum + {{(32-YW){1'b0}}, ay0} + {{(32-YW){1'b0}}, ay1};
                w_nsamp <= w_nsamp + N_STEP;
                if (is_detect) begin
                    w_open <= m_open;
                    w_pos  <= m_pos;
                    w_peak <= m_peak;
                end
            end
            if (ev_drop) drop <= drop + 32'd1;
            if (pass_end) begin
                if (fold_en) f_tail <= NS;            // FOLD: DONE after the remaining slots' passes
                else begin busy <= 1'b0; done <= 1'b1; end
                if (is_detect && !rev) begin         // commit (I2 3); REV commits nothing (Bm, Sd only)
                    c_open  <= m_open;
                    c_pos   <= m_pos;
                    c_peak  <= m_peak;
                    c_nsamp <= w_nsamp + N_STEP;
                    for (i = 0; i < NH; i = i + 1) c_hist[i] <= w_hist[i];
                end
            end else if (f_tail != 3'd0) begin
                f_tail <= f_tail - 3'd1;
                if (f_tail == 3'd1) begin busy <= 1'b0; done <= 1'b1; end
            end
            if (fl_push) c_open <= 1'b0;
            for (i = 0; i < NH; i = i + 1)               // history CSR write (never BUSY, so never with pass_end)
                if (wr_hist && (i / 2) == wr_hidx)
                    c_hist[i] <= (i % 2) ? HWDATA[31:16] : HWDATA[15:0];
        end
    end

    //--------------------------------------------------------------------------
    // Event FIFO (push from S4 or FLUSH, pop from CSR; never at the same time:
    // S4 pushes only while BUSY, FLUSH/POP only when not BUSY)
    //--------------------------------------------------------------------------
    wire                push   = ev_push || fl_push;
    wire [31:0]         push_p = fl_push ? c_pos  : m_cpos;
    wire signed [DW-1:0] push_k = fl_push ? c_peak : m_cpeak;

    always @(posedge clk) begin
        if (push) begin                              // RAM, no reset needed
            f_pos[f_wr]  <= push_p;
            f_peak[f_wr] <= push_k;
        end
    end

    always @(posedge clk) begin
        if (rst || cmd_reset) begin
            f_rd  <= {FPW{1'b0}};
            f_wr  <= {FPW{1'b0}};
            f_cnt <= {FCW{1'b0}};
        end else begin
            if (push)    f_wr <= f_wr + 1'b1;
            if (cmd_pop) f_rd <= f_rd + 1'b1;
            if (push && !cmd_pop)      f_cnt <= f_cnt + 1'b1;
            else if (cmd_pop && !push) f_cnt <= f_cnt - 1'b1;
        end
    end

    //--------------------------------------------------------------------------
    // Read mux (data phase, current state)
    //--------------------------------------------------------------------------
    wire        f_empty = (f_cnt == 0);
    wire [31:0] head_pos  = f_empty ? 32'd0 : f_pos[f_rd];
    wire [31:0] head_peak = f_empty ? 32'd0 : {{(32-DW){f_peak[f_rd][DW-1]}}, f_peak[f_rd]};
    wire [31:0] status = (busy        ? `ISP_ACCEL_ST_BUSY    : 32'd0)
                       | (done        ? `ISP_ACCEL_ST_DONE    : 32'd0)
                       | ((drop != 0) ? `ISP_ACCEL_ST_DROPPED : 32'd0)
                       | (c_open      ? `ISP_ACCEL_ST_OPEN    : 32'd0);
    wire [31:0]    rd_cdif = rd_off - `ISP_ACCEL_COEF0;
    wire [CIW-1:0] rd_cidx = rd_cdif[CIW+1:2];
    wire           rd_coef = (rd_off >= `ISP_ACCEL_COEF0) && (rd_off < COEF_END);
    wire [31:0]    rd_bdif = rd_off - `ISP_ACCEL_BSUM0;
    wire [NBW-1:0] rd_bidx = rd_bdif[NBW+1:2];
    wire           rd_bsum = (rd_off >= `ISP_ACCEL_BSUM0) && (rd_off < BSUM_END);
    wire [31:0]    rd_ldif = rd_off - `ISP_ACCEL_LSUM0;
    wire [CSW-1:0] rd_lidx = rd_ldif[CSW+1:2];
    wire [CSW-1:0] rd_lm1  = rd_lidx - 1'b1;                 // LSUM[1..4] -> lsum[0..3]
    wire           rd_lsum = (rd_off >= `ISP_ACCEL_LSUM0) && (rd_off < LSUM_END);
    wire           rd_hist = (rd_off >= `ISP_ACCEL_HIST0) && (rd_off < HIST_END);
    wire [31:0]    rd_hdif = rd_off - `ISP_ACCEL_HIST0;
    wire [31:0]    rd_hidx = {2'b00, rd_hdif[31:2]};
    reg  [31:0]    hist_word;
    integer        hi;                                      // own loop variable (combinational block)
    always @* begin
        hist_word = 32'd0;
        for (hi = 0; hi < NH; hi = hi + 1)
            if ((hi / 2) == rd_hidx) begin
                if (hi % 2) hist_word[31:16] = c_hist[hi];
                else        hist_word[15:0]  = c_hist[hi];
            end
    end

    reg [31:0] rmux;
    always @* begin
        rmux = 32'd0;
        if (rd_coef) begin
            rmux = {{16{coef[rd_cidx][15]}}, coef[rd_cidx]};
        end else if (rd_bsum) begin
            rmux = bsum[rd_bidx];
        end else if (rd_lsum) begin
            rmux = (rd_lidx == 0) ? sum : lsum[rd_lm1[NLW-1:0]];  // LSUM[0] = SUM
        end else if (rd_hist) begin
            rmux = hist_word;
        end else begin
            case (rd_off)
                `ISP_ACCEL_STATUS:  rmux = status;
                `ISP_ACCEL_TAU:     rmux = tau;
                `ISP_ACCEL_SUM:     rmux = sum;
                `ISP_ACCEL_EVCNT:   rmux = {{(32-FCW){1'b0}}, f_cnt};
                `ISP_ACCEL_EV_POS:  rmux = head_pos;
                `ISP_ACCEL_EV_PEAK: rmux = head_peak;
                `ISP_ACCEL_DROP:    rmux = drop;
                `ISP_ACCEL_NSAMP:   rmux = c_nsamp;
                `ISP_ACCEL_RM_CTL:  rmux = {14'd0, rm_ctl};
                `ISP_ACCEL_RM_K:    rmux = {16'd0, rm_k};
                `ISP_ACCEL_RM_B0:   rmux = rm_b0;
                `ISP_ACCEL_RM_S0:   rmux = rm_s0;
                `ISP_ACCEL_LOC_IDX: rmux = {{(32-TIW){1'b0}}, loc_idx};
                `ISP_ACCEL_LOC_SEL: rmux = {{(32-CSW){1'b0}}, loc_sel};
                default:            rmux = 32'd0;   // CTRL, LOC_DATA read 0
            endcase
        end
    end

    assign HRDATA    = rd_v ? rmux : 32'd0;
    assign HREADYOUT = 1'b1;
    assign HRESP     = 1'b0;
    assign s_dout    = 32'd0;

    // ports not used by design (I2: word access only; I5: s_addr ignored)
    /* verilator lint_off UNUSEDSIGNAL */
    wire unused_ok = &{1'b0, HTRANS[0], HSIZE, s_addr, HADDR[31:AW], HADDR[1:0],
                       wr_cdif, rd_cdif, rd_bdif, rd_ldif, sel_m1, rd_lm1, sh0, sh1,
                       r1_b2a[0][RXW-1:32], r3_s2a[0][RXW-1:32], r4_m0[15:0], r4_m1[15:0]};
    /* verilator lint_on UNUSEDSIGNAL */

endmodule
