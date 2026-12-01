// QSPI flash read port (SPEC/interfaces/I9, v4 2026-12-01, E2): an I4 responder that reads a QSPI NOR flash with
// Quad Output Fast Read (0x6B, 24-bit address, 8 dummy clocks), SCK = clk / 2 (mode 0), sequential prefetch of one word.
// Read only (writes are never accepted: board flash is written with Vivado program_hw_cfgmem).
`include "isp_defs.vh"

module qspi_flash_port #(
    parameter [23:0] BASE_WORD = 24'd0        // first flash word of the image (I9: after the bitstream)
)(
    input  wire        clk,
    input  wire        rst,                   // active-high, synchronous
    // I4 (flash side names)
    input  wire                          dma_en,
    input  wire [3:0]                    dma_wbe,
    input  wire [`ISP_FLASH_WORD_AW-1:0] dma_addr,   // word address
    input  wire [31:0]                   dma_din,     // unused (read only)
    output reg  [31:0]                   dma_dout,
    output wire                          dma_rdy,
    // QSPI pins
    output reg         qspi_cs_n,
    output wire        qspi_sck,
    output reg  [3:0]  qspi_dq_o,
    output reg  [3:0]  qspi_dq_oe,
    input  wire [3:0]  qspi_dq_i
);
    localparam AW = `ISP_FLASH_WORD_AW;
    localparam [2:0] S_IDLE = 3'd0, S_CSH = 3'd1, S_CMD = 3'd2, S_DUM = 3'd3, S_DAT = 3'd4;

    reg  [2:0]    st;
    reg           ph;                          // SCK level (1 = high)
    reg  [5:0]    bc;                          // SCK periods done in the current phase
    reg  [31:0]   sh_o;                        // {cmd, addr} MSB first
    reg  [AW-1:0] rx_addr;                     // word being received
    reg  [2:0]    nib;                         // nibble index within the word (0..7)
    reg  [31:0]   rx;                          // word being assembled (little-endian bytes, high nibble first)
    reg           have;                        // prefetched word valid
    reg  [AW-1:0] pre_addr;
    reg  [31:0]   pre;

    assign qspi_sck = ph;
    wire rd_req  = dma_en && (dma_wbe == 4'd0);
    assign dma_rdy = rd_req && have && (dma_addr == pre_addr);
    wire accept  = dma_rdy;
    // restart unless the request is the prefetched word or the word now streaming in
    wire want_new = rd_req && !(have && dma_addr == pre_addr) &&
                    !((st == S_DAT || st == S_DUM || st == S_CMD) && !have && dma_addr == rx_addr);
    // the next word would complete while the prefetched one is still untaken: hold SCK low before its last nibble
    wire stall   = (st == S_DAT) && !ph && (nib == 3'd7) && have && !accept;

    wire [23:0] baddr = (BASE_WORD + {{(24-AW){1'b0}}, dma_addr}) << 2;

    always @(posedge clk) begin
        if (accept) dma_dout <= pre;
    end

    always @(posedge clk) begin
        if (rst) begin
            st <= S_IDLE; ph <= 1'b0; bc <= 6'd0; qspi_cs_n <= 1'b1; qspi_dq_o <= 4'd0; qspi_dq_oe <= 4'd0;
            have <= 1'b0; nib <= 3'd0; rx <= 32'd0; rx_addr <= {AW{1'b0}}; pre_addr <= {AW{1'b0}}; pre <= 32'd0;
            sh_o <= 32'd0;
        end else begin
            if (accept) have <= 1'b0;
            if (want_new && st != S_CSH) begin                  // (re)start: CS high for 2 SCK, then command
                st <= S_CSH; qspi_cs_n <= 1'b1; ph <= 1'b0; bc <= 6'd0; qspi_dq_oe <= 4'd0;
                have <= 1'b0; nib <= 3'd0; rx_addr <= dma_addr;
                sh_o <= {8'h6B, baddr};
            end else begin
                case (st)
                S_IDLE: ;
                S_CSH: begin                                    // 4 clocks with CS high
                    bc <= bc + 6'd1;
                    if (bc == 6'd3) begin
                        st <= S_CMD; qspi_cs_n <= 1'b0; bc <= 6'd0; ph <= 1'b0;
                        qspi_dq_oe <= 4'b0001; qspi_dq_o <= {3'b000, sh_o[31]};
                    end
                end
                S_CMD: begin                                    // 32 bits on DQ0: data set while SCK low
                    if (!ph) ph <= 1'b1;                        // rising edge: flash samples
                    else begin
                        ph <= 1'b0;                             // falling edge: next bit
                        sh_o <= {sh_o[30:0], 1'b0};
                        qspi_dq_o <= {3'b000, sh_o[30]};
                        bc <= bc + 6'd1;
                        if (bc == 6'd31) begin st <= S_DUM; bc <= 6'd0; qspi_dq_oe <= 4'd0; end
                    end
                end
                S_DUM: begin                                    // 8 dummy clocks
                    if (!ph) ph <= 1'b1;
                    else begin
                        ph <= 1'b0; bc <= bc + 6'd1;
                        if (bc == 6'd7) begin st <= S_DAT; bc <= 6'd0; nib <= 3'd0; end
                    end
                end
                S_DAT: begin                                    // a nibble per SCK, sampled at the rising edge
                    if (!stall) begin
                        if (!ph) begin
                            ph <= 1'b1;
                            case (nib)
                            3'd0: rx[7:4]   <= qspi_dq_i;  3'd1: rx[3:0]   <= qspi_dq_i;
                            3'd2: rx[15:12] <= qspi_dq_i;  3'd3: rx[11:8]  <= qspi_dq_i;
                            3'd4: rx[23:20] <= qspi_dq_i;  3'd5: rx[19:16] <= qspi_dq_i;
                            3'd6: rx[31:28] <= qspi_dq_i;
                            default: ;
                            endcase
                            if (nib == 3'd7) begin              // word complete
                                pre <= {rx[31:28], qspi_dq_i, rx[23:0]};
                                pre_addr <= rx_addr; have <= 1'b1; rx_addr <= rx_addr + 1'b1;
                            end
                            nib <= nib + 3'd1;
                        end else
                            ph <= 1'b0;
                    end
                end
                default: st <= S_IDLE;
                endcase
            end
        end
    end
endmodule
