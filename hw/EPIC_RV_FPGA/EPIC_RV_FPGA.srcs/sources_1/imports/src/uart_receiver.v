module uart_receiver #(
    parameter CLOCK_FREQ = 125_000_000,
    parameter BAUD_RATE = 115_200)
(
    input clk,
    input reset,

    output [7:0] data_out,
    output data_out_valid,
    input data_out_ready,

    input serial_in
);
    // See diagram in the pdf
    // Don't touch input, output ports!
    // Write your code from here

    localparam SYMBOL_EDGE_TIME    = CLOCK_FREQ / BAUD_RATE;
    localparam SAMPLE_TIME         = SYMBOL_EDGE_TIME / 2;
    localparam CLOCK_COUNTER_WIDTH = $clog2(SYMBOL_EDGE_TIME);

    // ==================================================================
    // FSM TABLE  (Excel -> casex,  D02 style)
    //
    //  FSM_IN  = {STATE_Q[1:0], START_EDGE, SAMPLE_EDGE, SYMBOL_EDGE,
    //             SERIAL_IN, BIT_ZERO, VALID_Q, READY}          (9b)
    //  FSM_OUT = {STATE_D[1:0], CNT_CLR, BIT_LD, BIT_DEC,
    //             SHIFT_EN, OUT_LD, VALID_SET}                  (8b)
    //
    // ---------------------------------------------------------------------------------
    //          | STATE_Q | STR | SMP | SYM | SIN | BZ | VLD | RDY || STATE_D | CLR LD DEC SFT OUT SET
    // ---------------------------------------------------------------------------------
    //  IDLE    |  2'b00  |  0  |  x  |  x  |  x  | x  |  x  |  x  ||  IDLE   |  1   0   0   0   0   0
    //          |  2'b00  |  1  |  x  |  x  |  x  | x  |  x  |  x  ||  START  |  1   0   0   0   0   0
    //  START   |  2'b01  |  x  |  1  |  x  |  1  | x  |  x  |  x  ||  IDLE   |  1   0   0   0   0   0  (noise)
    //          |  2'b01  |  x  |  1  |  x  |  0  | x  |  x  |  x  ||  START  |  0   0   0   0   0   0  (confirmed)
    //          |  2'b01  |  x  |  x  |  1  |  x  | x  |  x  |  x  ||  DATA   |  1   1   0   0   0   0
    //          |  2'b01  |  x  |  0  |  0  |  x  | x  |  x  |  x  ||  START  |  0   0   0   0   0   0
    //  DATA    |  2'b10  |  x  |  1  |  x  |  x  | x  |  x  |  x  ||  DATA   |  0   0   0   1   0   0  (sample bit)
    //          |  2'b10  |  x  |  x  |  1  |  x  | 1  |  x  |  x  ||  STOP   |  1   0   0   0   0   0  (8 bits done)
    //          |  2'b10  |  x  |  x  |  1  |  x  | 0  |  x  |  x  ||  DATA   |  1   0   1   0   0   0
    //          |  2'b10  |  x  |  0  |  0  |  x  | x  |  x  |  x  ||  DATA   |  0   0   0   0   0   0
    //  STOP    |  2'b11  |  x  |  1  |  x  |  x  | x  |  0  |  x  ||  IDLE   |  1   0   0   0   1   1  (accept: out free)
    //          |  2'b11  |  x  |  1  |  x  |  x  | x  |  1  |  1  ||  IDLE   |  1   0   0   0   1   1  (accept: consumed now)
    //          |  2'b11  |  x  |  1  |  x  |  x  | x  |  1  |  0  ||  IDLE   |  1   0   0   0   0   0  (DROP: out busy)
    //          |  2'b11  |  x  |  x  |  1  |  x  | x  |  x  |  x  ||  IDLE   |  1   0   0   0   0   0  (not reached)
    //          |  2'b11  |  x  |  0  |  0  |  x  | x  |  x  |  x  ||  STOP   |  0   0   0   0   0   0
    //  default |         |     |     |     |     |    |     |     ||  IDLE   |  1   0   0   0   0   0
    // ---------------------------------------------------------------------------------
    //
    // [Final project, P4, 2026-11-13] STOP now returns to IDLE at the MIDDLE of the
    //   stop bit (right after it is sampled), no longer at its end. A PC whose UART
    //   is a hair faster than ours (board FTDI 115,385 baud vs FPGA 115,207) starts
    //   the next start bit before our stop bit ends; START_EDGE is only looked at in
    //   IDLE, so that edge was missed and the receiver locked onto a later 1->0 edge
    //   inside the byte (board, back-to-back PING a5 01 00 00 -> a5 40 00). From the
    //   middle of the stop bit on, the line is idle-high, so IDLE sees the next edge.
    //   Test: hw/tb/isp/tb_soc_isp.v +PCPPM=2000 (TB_BAUD 500000).
    //
    // NOTE on VALID_CLR: clearing data_out_valid (handshake completion) can happen in
    //   ANY state, so it is state-independent and is NOT part of this table. Putting it
    //   in would double every row. It is a single term: VALID_CLR = valid_q & ready.
    //   VALID_SET always wins over VALID_CLR (a newly accepted byte keeps valid high).
    // ==================================================================

    localparam ST_IDLE  = 2'b00;
    localparam ST_START = 2'b01;
    localparam ST_DATA  = 2'b10;
    localparam ST_STOP  = 2'b11;

    wire [1:0] state, state_d, state_q;
    wire       symbol_edge, sample_edge, bit_zero;
    wire       cnt_clr, bit_ld, bit_dec, shift_en, out_ld, valid_set;

    wire [CLOCK_COUNTER_WIDTH-1:0] clock_counter, clock_counter_d;
    wire [3:0] bit_counter_q, bit_counter_d;
    wire [7:0] data_shift, data_shift_d;
    wire [7:0] out_reg,    out_reg_d;
    wire       valid_q,    valid_d;

    // ------------------------------------------------------------------
    // Edge detection for serial_in
    // ------------------------------------------------------------------
    // DFF resets Q to 0, but an idle UART line is high, so the delayed copy
    // of serial_in must reset to 1. We store the INVERTED signal: on reset
    // Q=0, hence serial_in_q = ~0 = 1, matching the idle-line value.
    wire serial_in_q_n;

    DFF #(
        .BITWIDTH(1)
    ) FF_SERIAL_IN (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (~serial_in),
        .Q  (serial_in_q_n)
    );

    wire serial_in_q = ~serial_in_q_n;
    wire start_edge  = (serial_in_q == 1'b1 && serial_in == 1'b0);

    // ------------------------------------------------------------------
    // Timing flags / status flags (FSM inputs)
    // ------------------------------------------------------------------
    assign symbol_edge = (clock_counter == (SYMBOL_EDGE_TIME - 1));
    assign sample_edge = (clock_counter == (SAMPLE_TIME - 1));
    assign bit_zero    = (bit_counter_q == 4'd0);

    // ------------------------------------------------------------------
    // FSM : one casex table, exactly as tabulated above
    // ------------------------------------------------------------------
    wire [8:0] FSM_IN;
    reg  [7:0] FSM_OUT;

    assign FSM_IN = {state, start_edge, sample_edge, symbol_edge,
                     serial_in, bit_zero, valid_q, data_out_ready};

    assign {state_d, cnt_clr, bit_ld, bit_dec, shift_en, out_ld, valid_set} = FSM_OUT;

    always @ *
    begin
        casex (FSM_IN)
            // ---------------- IDLE ----------------
            {ST_IDLE , 1'b0, 1'bx, 1'bx, 1'bx, 1'bx, 1'bx, 1'bx}:
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_IDLE , 1'b1, 1'bx, 1'bx, 1'bx, 1'bx, 1'bx, 1'bx}:
                FSM_OUT <= {ST_START, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};

            // ---------------- START ---------------
            {ST_START, 1'bx, 1'b1, 1'bx, 1'b1, 1'bx, 1'bx, 1'bx}:   // noise -> abort
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_START, 1'bx, 1'b1, 1'bx, 1'b0, 1'bx, 1'bx, 1'bx}:   // real start bit
                FSM_OUT <= {ST_START, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_START, 1'bx, 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'bx}:   // -> DATA, load 7
                FSM_OUT <= {ST_DATA , 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_START, 1'bx, 1'b0, 1'b0, 1'bx, 1'bx, 1'bx, 1'bx}:
                FSM_OUT <= {ST_START, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};

            // ---------------- DATA ----------------
            {ST_DATA , 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'bx, 1'bx}:   // sample a bit
                FSM_OUT <= {ST_DATA , 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0};
            {ST_DATA , 1'bx, 1'bx, 1'b1, 1'bx, 1'b1, 1'bx, 1'bx}:   // 8 bits done
                FSM_OUT <= {ST_STOP , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_DATA , 1'bx, 1'bx, 1'b1, 1'bx, 1'b0, 1'bx, 1'bx}:   // next bit
                FSM_OUT <= {ST_DATA , 1'b1, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0};
            {ST_DATA , 1'bx, 1'b0, 1'b0, 1'bx, 1'bx, 1'bx, 1'bx}:
                FSM_OUT <= {ST_DATA , 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};

            // ---------------- STOP ----------------
            // stop bit sampled -> IDLE at once, ready for a start bit that comes early
            {ST_STOP , 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'b0, 1'bx}:   // accept (out free)
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b1, 1'b1};
            {ST_STOP , 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'b1, 1'b1}:   // accept (consumed now)
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b1, 1'b1};
            {ST_STOP , 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'b1, 1'b0}:   // DROP (out busy)
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_STOP , 1'bx, 1'bx, 1'b1, 1'bx, 1'bx, 1'bx, 1'bx}:   // frame end (not reached)
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
            {ST_STOP , 1'bx, 1'b0, 1'b0, 1'bx, 1'bx, 1'bx, 1'bx}:
                FSM_OUT <= {ST_STOP , 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};

            default:
                FSM_OUT <= {ST_IDLE , 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0};
        endcase
    end

    DFF #(
        .BITWIDTH(2)
    ) FF_STATE (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (state_d),
        .Q  (state_q)
    );
    assign state = state_q;

    // ------------------------------------------------------------------
    // Data path : every next-value is driven by the FSM control signals
    // ------------------------------------------------------------------
    DFF #(
        .BITWIDTH(CLOCK_COUNTER_WIDTH)
    ) FF_CLOCK_COUNTER (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (clock_counter_d),
        .Q  (clock_counter)
    );

    assign clock_counter_d = (cnt_clr) ? {CLOCK_COUNTER_WIDTH{1'b0}}
                                       : clock_counter + 1'b1;

    DFF #(
        .BITWIDTH(4)
    ) FF_BIT_COUNTER (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (bit_counter_d),
        .Q  (bit_counter_q)
    );

    assign bit_counter_d = (bit_ld)  ? 4'd7 :
                            (bit_dec) ? bit_counter_q - 4'd1 :
                                         bit_counter_q;

    // UART is LSB-first: shift each newly sampled bit into the MSB and shift
    // right, so after 8 samples the original bit order is restored.
    DFF #(
        .BITWIDTH(8)
    ) FF_DATA_SHIFT (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (data_shift_d),
        .Q  (data_shift)
    );

    assign data_shift_d = (shift_en) ? {serial_in, data_shift[7:1]} : data_shift;

    // ------------------------------------------------------------------
    // Output holding register (separated from the shift register)
    //   - loaded only when the FSM accepts a completed frame (OUT_LD)
    //   - therefore data_out stays STABLE for the whole valid/ready
    //     handshake, even while the next frame is being shifted in
    // ------------------------------------------------------------------
    DFF #(
        .BITWIDTH(8)
    ) FF_DATA_OUT (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (out_reg_d),
        .Q  (out_reg)
    );

    assign out_reg_d = (out_ld) ? data_shift : out_reg;

    // ------------------------------------------------------------------
    // data_out_valid : set by the FSM, cleared by the handshake
    // ------------------------------------------------------------------
    DFF #(
        .BITWIDTH(1)
    ) FF_VALID (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (valid_d),
        .Q  (valid_q)
    );

    assign valid_d = (valid_set)                ? 1'b1 :   // set wins
                      (valid_q & data_out_ready) ? 1'b0 :   // handshake done
                                                    valid_q;

    assign data_out_valid = valid_q;
    assign data_out       = out_reg;

endmodule
