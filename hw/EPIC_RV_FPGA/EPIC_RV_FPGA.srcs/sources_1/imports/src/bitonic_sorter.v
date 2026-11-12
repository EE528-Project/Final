// ============================================================================
// bitonic_sorter.v  -  16 x 32-bit signed bitonic sorter (multi-cycle)
//
//  * The full 16-input bitonic network has 10 comparator layers:
//      stage k=2  : j=1                     (layer 0)
//      stage k=4  : j=2, 1                  (layer 1, 2)
//      stage k=8  : j=4, 2, 1               (layer 3, 4, 5)
//      stage k=16 : j=8, 4, 2, 1            (layer 6, 7, 8, 9)
//  * One layer is executed per clock -> critical path = ONE layer
//    (compare + swap) + a 10:1 select, not ten layers.
//    START -> DONE takes 11 cycles.
//  * Compare is SIGNED (the C code sorts int32_t; negatives come first).
//  * DONE stays 1 until the next START.  OUTx are valid while DONE = 1.
//
//  Course style: datapath with PipeReg (memory_models.v), FSM as a casex table.
// ============================================================================
module bitonic_sorter (
    input  wire        clk,
    input  wire        rst,
    input  wire        START,
    input  wire [31:0] IN0,  IN1,  IN2,  IN3,  IN4,  IN5,  IN6,  IN7,
    input  wire [31:0] IN8,  IN9,  IN10, IN11, IN12, IN13, IN14, IN15,
    output wire [31:0] OUT0, OUT1, OUT2, OUT3, OUT4, OUT5, OUT6, OUT7,
    output wire [31:0] OUT8, OUT9, OUT10, OUT11, OUT12, OUT13, OUT14, OUT15,
    output wire        DONE
);
    localparam ST_IDLE = 2'b00;
    localparam ST_SORT = 2'b01;
    localparam ST_DONE = 2'b10;
    localparam LAST_LAYER = 4'd9;

    // ------------------------------------------------------------------
    // FSM (control path)
    // ------------------------------------------------------------------
    wire [1:0] state_q, state_d;
    wire [3:0] layer_q, layer_d;
    wire       last_layer = (layer_q == LAST_LAYER);
    wire       load, step;

    wire [3:0] FSM_IN;
    reg  [3:0] FSM_OUT;

    assign FSM_IN = {state_q, START, last_layer};
    assign {state_d, load, step} = FSM_OUT;

    always @* begin
        casex (FSM_IN)
            //  state    START last          next     load  step
            {ST_IDLE, 1'b0, 1'bx}: FSM_OUT = {ST_IDLE, 1'b0, 1'b0};
            {ST_IDLE, 1'b1, 1'bx}: FSM_OUT = {ST_SORT, 1'b1, 1'b0};  // latch inputs
            {ST_SORT, 1'bx, 1'b0}: FSM_OUT = {ST_SORT, 1'b0, 1'b1};  // run one layer
            {ST_SORT, 1'bx, 1'b1}: FSM_OUT = {ST_DONE, 1'b0, 1'b1};  // last layer
            {ST_DONE, 1'b0, 1'bx}: FSM_OUT = {ST_DONE, 1'b0, 1'b0};  // hold result
            {ST_DONE, 1'b1, 1'bx}: FSM_OUT = {ST_SORT, 1'b1, 1'b0};  // restart
            default:               FSM_OUT = {ST_IDLE, 1'b0, 1'b0};
        endcase
    end

    PipeReg #(2) FF_STATE (.CLK(clk), .RST(rst), .EN(1'b1), .D(state_d), .Q(state_q));

    // ------------------------------------------------------------------
    // Datapath: 16 x 32-bit data register + layer counter
    // ------------------------------------------------------------------
    wire [511:0] data_q, data_d;
    wire [511:0] in_packed = {IN15, IN14, IN13, IN12, IN11, IN10, IN9, IN8,
                              IN7,  IN6,  IN5,  IN4,  IN3,  IN2,  IN1, IN0};

    // ------------------------------------------------------------------
    // The 10 comparator layers, each with FIXED wiring (pure combinational)
    //   layer L = stage k, distance j
    //   element i is paired with p = i ^ j (only the lower index builds a unit)
    //   direction: ascending when (i & k) == 0, descending otherwise
    //   all 10 layers are computed from data_q; layer_q picks one of them,
    //   so the register-to-register path is still ONE layer + a 10:1 mux.
    // ------------------------------------------------------------------
    wire [512*10-1:0] layer_out;     // layer L output = layer_out[512*L +: 512]

    genvar L, gi;
    generate
        for (L = 0; L < 10; L = L + 1) begin : G_LAYER
            localparam integer K = (L == 0) ? 2 : (L <= 2) ? 4 : (L <= 5) ? 8 : 16;
            localparam integer J = (L == 0 || L == 2 || L == 5 || L == 9) ? 1 :
                                   (L == 1 || L == 4 || L == 8)           ? 2 :
                                   (L == 3 || L == 7)                     ? 4 : 8;
            for (gi = 0; gi < 16; gi = gi + 1) begin : G_CAS
                if ((gi ^ J) > gi) begin : G_UNIT
                    localparam integer P  = gi ^ J;
                    localparam         UP = ((gi & K) == 0);
                    wire [31:0] a = data_q[32*gi +: 32];
                    wire [31:0] b = data_q[32*P  +: 32];
                    // swap when the pair is in the wrong order for this direction
                    wire swap = UP ? ($signed(a) > $signed(b)) : ($signed(a) < $signed(b));
                    assign layer_out[512*L + 32*gi +: 32] = swap ? b : a;
                    assign layer_out[512*L + 32*P  +: 32] = swap ? a : b;
                end
            end
        end
    endgenerate

    wire [511:0] layer_sel = layer_out[512*layer_q +: 512];   // 10:1 mux

    assign data_d  = load ? in_packed :
                     step ? layer_sel : data_q;
    assign layer_d = load ? 4'd0 :
                     step ? layer_q + 4'd1 : layer_q;

    PipeReg #(512) FF_DATA  (.CLK(clk), .RST(rst), .EN(1'b1), .D(data_d),  .Q(data_q));
    PipeReg #(4)   FF_LAYER (.CLK(clk), .RST(rst), .EN(1'b1), .D(layer_d), .Q(layer_q));

    // ------------------------------------------------------------------
    // Outputs
    // ------------------------------------------------------------------
    assign {OUT15, OUT14, OUT13, OUT12, OUT11, OUT10, OUT9, OUT8,
            OUT7,  OUT6,  OUT5,  OUT4,  OUT3,  OUT2,  OUT1, OUT0} = data_q;
    assign DONE = (state_q == ST_DONE);

endmodule
