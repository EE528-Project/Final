module uart_mmio_wrapper #(
    parameter CLOCK_FREQ = 125_000_000,
    parameter BAUD_RATE = 115_200,
    parameter AWIDTH = 16
) (
    input wire clk,
    input wire reset,
//MMIO
    input  wire              HSEL,
    input  wire              HREADY,
    input  wire [AWIDTH-1:0] HADDR,
    input  wire [1:0]        HTRANS,      // [P4] read qualification (01-conventions 5)
    input  wire              HWRITE,
    input  wire [31:0]       HWDATA,
    input  wire [2:0]        HSIZE,
    output wire              HREADYOUT,
    output wire              HRESP,
    output wire [31:0]       HRDATA,
//MODULE IO
    input  wire              serial_in,
    output wire              serial_out
);

    wire       data_in_ready, data_out_valid, data_in_valid, data_out_ready;
    wire [7:0] data_in, data_out;

   // Write code for AHB
    // ==================================================================
    // Register map (word aligned, see lab manual p.5)
    //   REG0 @ 0x000 : {30'b0, data_out_valid, data_in_ready}  (read-only status)
    //   REG1 @ 0x004 : {24'b0, data_out[7:0]}  received byte  (read -> consume)
    //   REG2 @ 0x008 : {24'b0, data_in [7:0]}  byte to send   (write -> transmit)
    // ==================================================================
    localparam [AWIDTH-1:0] ADDR_REG0 = 'h000;
    localparam [AWIDTH-1:0] ADDR_REG1 = 'h004;
    localparam [AWIDTH-1:0] ADDR_REG2 = 'h008;

    localparam [2:0] SIZE_WORD = 3'b010;   // 32-bit transfer only

    // ------------------------------------------------------------------
    // AHB address phase capture
    //   AHB is pipelined: HSEL/HADDR/HWRITE are valid one cycle BEFORE
    //   HWDATA/HRDATA. So the address phase is latched here and the
    //   latched copies drive the whole data phase.
    // ------------------------------------------------------------------
    wire              addr_phase;
    wire              trans_q;                 // data phase in progress
    wire [AWIDTH-1:0] addr_q;
    wire              write_q;

    // [P4] A READ is taken only when the core really loads (HTRANS = NONSEQ).
    //      The core puts the ALU result of every instruction on HADDR; without
    //      this an ALU value equal to 0x8000_0004 would "read" REG1 and drop a
    //      received byte in the middle of a protocol frame. Writes are not
    //      qualified: the core's store address phase comes with HTRANS = IDLE.
    assign addr_phase = HSEL & HREADY & (HSIZE == SIZE_WORD) & (HWRITE | HTRANS[1]);

    DFF #(.BITWIDTH(1)) FF_TRANS (
        .CLK(clk), .RST(reset), .EN(1'b1),
        .D  (addr_phase), .Q(trans_q)
    );

    DFF #(.BITWIDTH(AWIDTH)) FF_ADDR (
        .CLK(clk), .RST(reset), .EN(addr_phase),
        .D  (HADDR), .Q(addr_q)
    );

    DFF #(.BITWIDTH(1)) FF_WRITE (
        .CLK(clk), .RST(reset), .EN(addr_phase),
        .D  (HWRITE), .Q(write_q)
    );

    // ------------------------------------------------------------------
    // Data phase decode  (control path)
    // ------------------------------------------------------------------
    wire hit_reg0, hit_reg1, hit_reg2;
    wire write_en, read_en;
    wire write_reg2, read_reg1;

    assign hit_reg0 = (addr_q == ADDR_REG0);
    assign hit_reg1 = (addr_q == ADDR_REG1);
    assign hit_reg2 = (addr_q == ADDR_REG2);

    assign write_en = trans_q &  write_q;
    assign read_en  = trans_q & ~write_q;

    assign write_reg2 = write_en & hit_reg2;   // manager sends a byte
    assign read_reg1  = read_en  & hit_reg1;   // manager takes a byte

    // ------------------------------------------------------------------
    // REG2 : transmit data  (AHB -> UART transmitter)
    // ------------------------------------------------------------------
    wire [7:0] reg2_q, reg2_d;

    DFF #(.BITWIDTH(8)) FF_REG2 (
        .CLK(clk), .RST(reset), .EN(1'b1),
        .D  (reg2_d), .Q(reg2_q)
    );

    assign reg2_d  = (write_reg2) ? HWDATA[7:0] : reg2_q;
    assign data_in = reg2_q;

    // data_in_valid : raised by the REG2 write, cleared once the
    // transmitter has accepted the byte (valid & ready handshake)
    wire din_valid_q, din_valid_d;

    DFF #(.BITWIDTH(1)) FF_DIN_VALID (
        .CLK(clk), .RST(reset), .EN(1'b1),
        .D  (din_valid_d), .Q(din_valid_q)
    );

    assign din_valid_d = (write_reg2)                  ? 1'b1 :
                         (din_valid_q & data_in_ready) ? 1'b0 :
                                                          din_valid_q;
    assign data_in_valid = din_valid_q;

    // ------------------------------------------------------------------
    // REG1 : received data  (UART receiver -> AHB)
    //   captures data_out while the receiver holds it valid
    // ------------------------------------------------------------------
    wire [7:0] reg1_q, reg1_d;

    DFF #(.BITWIDTH(8)) FF_REG1 (
        .CLK(clk), .RST(reset), .EN(1'b1),
        .D  (reg1_d), .Q(reg1_q)
    );

    assign reg1_d = (data_out_valid) ? data_out : reg1_q;

    // data_out_ready : 1-cycle pulse during the data phase of a REG1 read,
    // which completes the receiver handshake and frees it for the next byte
    assign data_out_ready = read_reg1;

    // ------------------------------------------------------------------
    // REG0 : status  (control signals coming from the UART module)
    // ------------------------------------------------------------------
    wire [1:0] reg0_q;

    // bit1 is captured as the value data_out_valid WILL have after this
    // cycle: if a REG1 read is completing right now (data_out_ready=1),
    // the byte is already consumed, so do not report it as still pending.
    // Without this, a status read issued in the very next cycle sees a
    // stale '1' and the CPU re-reads the same byte.
    DFF #(.BITWIDTH(2)) FF_REG0 (
        .CLK(clk), .RST(reset), .EN(1'b1),
        .D  ({data_out_valid & ~data_out_ready, data_in_ready}), .Q(reg0_q)
    );

    // ------------------------------------------------------------------
    // Read data path : one-hot 3-to-1 mux, 0 for unmapped addresses
    // ------------------------------------------------------------------
    wire [2:0] rd_sel;

    assign rd_sel = {read_en & hit_reg2, read_en & hit_reg1, read_en & hit_reg0};

    MUX3to1 #(.BITWIDTH(32)) MX_HRDATA (
        .DI0({30'b0, reg0_q}),
        .DI1({24'b0, reg1_q}),
        .DI2({24'b0, reg2_q}),
        .SEL(rd_sel),
        .DO (HRDATA)
    );

    // Zero wait states : every access completes in a single cycle
    assign HREADYOUT = 1'b1;

    uart #(
        .CLOCK_FREQ(CLOCK_FREQ),
        .BAUD_RATE(BAUD_RATE)
    ) on_chip_uart (
        .clk(clk),
        .reset(reset),
        .data_in(data_in),
        .data_in_valid(data_in_valid),
        .data_out_ready(data_out_ready),
        .serial_in(serial_in),

        .data_in_ready(data_in_ready),
        .data_out(data_out),
        .data_out_valid(data_out_valid),
        .serial_out(serial_out)
    );

    assign HRESP = 1'b0; // OKAY response

endmodule



// [P4] module DFF moved to DFF.v (it was defined twice: here and in DFF.v,
//      which Vivado reports as a duplicate module).


module MUX2to1 #(parameter BITWIDTH = 32)    (
    input    wire    [BITWIDTH-1:0]        DI0,
    input    wire    [BITWIDTH-1:0]        DI1,
    input    wire    [1:0]                 SEL,
    output   wire    [BITWIDTH-1:0]        DO
);
    
    assign DO =     ({ BITWIDTH {SEL[0]}} & DI0) |
            ({ BITWIDTH {SEL[1]}} & DI1);
endmodule

module MUX3to1 #(parameter BITWIDTH = 32)    (
    input    wire    [BITWIDTH-1:0]        DI0,
    input    wire    [BITWIDTH-1:0]        DI1,
    input    wire    [BITWIDTH-1:0]        DI2,
    input    wire    [2:0]            SEL,
    output    wire    [BITWIDTH-1:0]        DO
);
    
    assign DO =     ({ BITWIDTH {SEL[0]}} & DI0) |
            ({ BITWIDTH {SEL[1]}} & DI1) |
            ({ BITWIDTH {SEL[2]}} & DI2);
endmodule
