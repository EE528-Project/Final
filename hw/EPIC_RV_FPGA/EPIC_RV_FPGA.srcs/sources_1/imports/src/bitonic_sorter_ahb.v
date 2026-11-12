// ============================================================================
// bitonic_sorter_ahb.v  -  AHB subordinate wrapper for bitonic_sorter
//                          [P03] + a direct port for the DMA controller
//
//  Base address 0x8000_0100 (interconnect M6, WIDTH_M6 = 8 -> 256-byte window)
//  Register map (offset = HADDR[7:0]):
//    0x000  REG0      W  sorter_start   : write bit0 = 1 -> 1-cycle START pulse
//    0x004  REG1      R  sorter_done    : {31'b0, DONE}
//    0x008  REG2      W  input  0       |  R  output 0  (sorted, smallest)
//     ...    ...                         |
//    0x044  REG17     W  input 15       |  R  output 15 (largest)
//    others           reads 0, writes ignored
//  REG2~REG17 share one address range: a WRITE goes to the input registers,
//  a READ returns the sorter output (valid after DONE).
//
//  AHB timing is the same as the UART wrapper:
//    address phase : HSEL & HREADY -> latch HADDR / HWRITE
//    data phase    : write with HWDATA / drive HRDATA, zero wait states
//  HTRANS is not used on purpose: this core's store address phase comes with
//  HTRANS = IDLE (D_MEM_CSN = 1), so qualifying with HTRANS would drop writes.
//
//  [P03] DMA port (behaves like one port of a synchronous SRAM)
//    [P4] I_DMA_ADDR = register WORD index inside the 256-byte window,
//         i.e. the same numbering as the AHB side (SPEC P4, I3: the DMAC
//         DST is the byte address 0x8000_0108 -> word 0x0042 -> [5:0] = 2).
//         REG2..REG17 (index 2..17) = element 0..15; other indexes are
//         ignored (writes dropped, reads return 0).
//    write : I_DMA_EN & (I_DMA_WEA != 0)  -> input register [idx-2] <= I_DMA_DIN
//    read  : I_DMA_EN & (I_DMA_WEA == 0)  -> O_DMA_DOUT = output[idx-2]
//                                            on the NEXT clock (1-cycle latency)
//    A DMA write has priority over an AHB write to the same register
//    (software never does both at once).
// ============================================================================
module bitonic_sorter_ahb (
    input  wire        clk,
    input  wire        reset,
    // AHB
    input  wire        HSEL,
    input  wire        HREADY,
    input  wire [7:0]  HADDR,
    input  wire        HWRITE,
    input  wire [2:0]  HSIZE,      // not used (word accesses only)
    input  wire [31:0] HWDATA,
    output wire        HREADYOUT,
    output wire        HRESP,
    output wire [31:0] HRDATA,
    // [P03] DMA direct port
    input  wire        I_DMA_EN,
    input  wire [3:0]  I_DMA_WEA,
    input  wire [5:0]  I_DMA_ADDR,     // [P4] register word index (2..17 = data)
    input  wire [31:0] I_DMA_DIN,
    output wire [31:0] O_DMA_DOUT
);
    // ------------------------------------------------------------------
    // Address phase capture
    // ------------------------------------------------------------------
    wire       addr_phase = HSEL & HREADY;
    wire       trans_q, write_q;
    wire [7:0] addr_q;

    PipeReg #(1) FF_TRANS (.CLK(clk), .RST(reset), .EN(1'b1),       .D(addr_phase), .Q(trans_q));
    PipeReg #(8) FF_ADDR  (.CLK(clk), .RST(reset), .EN(addr_phase), .D(HADDR),      .Q(addr_q));
    PipeReg #(1) FF_WRITE (.CLK(clk), .RST(reset), .EN(addr_phase), .D(HWRITE),     .Q(write_q));

    // ------------------------------------------------------------------
    // Data phase decode
    // ------------------------------------------------------------------
    wire [5:0] idx      = addr_q[7:2];          // word index 0..63
    wire       write_en = trans_q &  write_q;
    wire       read_en  = trans_q & ~write_q;
    wire       is_data  = (idx >= 6'd2) && (idx <= 6'd17);
    wire [3:0] data_sel = idx - 6'd2;           // 0..15 when is_data

    // REG0 : START pulse (self-clearing, like the counter's CNT_RST)
    wire start_pulse = write_en & (idx == 6'd0) & HWDATA[0];

    // [P03] DMA access decode
    // [P4] the DMA addresses the data registers by their word index
    wire       dma_is_data = (I_DMA_ADDR >= 6'd2) && (I_DMA_ADDR <= 6'd17);
    wire [3:0] dma_sel     = I_DMA_ADDR - 6'd2;     // element 0..15 when dma_is_data
    wire dma_wr = I_DMA_EN &  (|I_DMA_WEA) & dma_is_data;
    wire dma_rd = I_DMA_EN & ~(|I_DMA_WEA);

    // REG2~17 (write side) : 16 input registers, written by AHB or by the DMA
    wire [31:0] in_q [0:15];
    genvar g;
    generate
        for (g = 0; g < 16; g = g + 1) begin : G_IN
            wire ahb_hit = write_en & is_data & (data_sel == g);
            wire dma_hit = dma_wr & (dma_sel == g);
            PipeReg #(32) FF_IN (
                .CLK(clk), .RST(reset),
                .EN (ahb_hit | dma_hit),
                .D  (dma_hit ? I_DMA_DIN : HWDATA),
                .Q  (in_q[g])
            );
        end
    endgenerate

    // ------------------------------------------------------------------
    // Sorter
    // ------------------------------------------------------------------
    wire [31:0] out_w [0:15];
    wire        sorter_done;

    bitonic_sorter u_sorter (
        .clk(clk), .rst(reset), .START(start_pulse),
        .IN0 (in_q[0]),  .IN1 (in_q[1]),  .IN2 (in_q[2]),  .IN3 (in_q[3]),
        .IN4 (in_q[4]),  .IN5 (in_q[5]),  .IN6 (in_q[6]),  .IN7 (in_q[7]),
        .IN8 (in_q[8]),  .IN9 (in_q[9]),  .IN10(in_q[10]), .IN11(in_q[11]),
        .IN12(in_q[12]), .IN13(in_q[13]), .IN14(in_q[14]), .IN15(in_q[15]),
        .OUT0 (out_w[0]),  .OUT1 (out_w[1]),  .OUT2 (out_w[2]),  .OUT3 (out_w[3]),
        .OUT4 (out_w[4]),  .OUT5 (out_w[5]),  .OUT6 (out_w[6]),  .OUT7 (out_w[7]),
        .OUT8 (out_w[8]),  .OUT9 (out_w[9]),  .OUT10(out_w[10]), .OUT11(out_w[11]),
        .OUT12(out_w[12]), .OUT13(out_w[13]), .OUT14(out_w[14]), .OUT15(out_w[15]),
        .DONE(sorter_done)
    );

    // ------------------------------------------------------------------
    // Read data (data phase)
    // ------------------------------------------------------------------
    assign HRDATA = ~read_en          ? 32'h0 :
                    (idx == 6'd1)     ? {31'b0, sorter_done} :
                    is_data           ? out_w[data_sel] :
                                        32'h0;

    assign HREADYOUT = 1'b1;   // zero wait states
    assign HRESP     = 1'b0;   // OKAY

    // ------------------------------------------------------------------
    // [P03] DMA read data: registered, so the DMA sees the same 1-cycle
    // read latency as the SRAM on its other side
    // ------------------------------------------------------------------
    PipeReg #(32) FF_DMA_DOUT (.CLK(clk), .RST(reset), .EN(dma_rd),
                               .D(dma_is_data ? out_w[dma_sel] : 32'h0), .Q(O_DMA_DOUT));

endmodule
