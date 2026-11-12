// ============================================================================
// DMAController.v  -  DMA controller (P03, extended for the final project P4)
//
//  SPEC: SPEC/interfaces/I3 (CSR), I4 (memory port = flash DMA port),
//        I5 (IO_PORT1 = ISP accelerator stream), SPEC/parts/P4.
//
//  Changes from P03 (LJH P03 version):
//    * AWIDTH 8 -> 16 (flash = 64K words). I_BUS_ADDR is the zero-extended
//      CSR word index (AHB_slave_wrapper MMIO_ADDR).
//    * SRC / DST hold BYTE addresses (I3): the DMAC uses bits [AWIDTH+1:2]
//      as the word address (SRC = ADDR_FLASH + offset, DST = 0x8000_0108
//      for the sorter -> word 0x0042 -> sorter register index 2 = REG2).
//    * REG0 bit2 PSEL: 0 = IO_PORT0 (sorter), 1 = IO_PORT1 (accelerator).
//      The port that is not selected keeps EN = 0 (I3 2).
//    * memory port ready I_DMEM_RDY (I4): a request that is not accepted
//      is repeated with the same address; the peripheral write follows the
//      clock in which the read was ACCEPTED; 1 word / clock while rdy = 1.
//    * FLASH_CTRL (0x10) bit0 CLOSE_PAGES: one-clock pulse on
//      O_FLASH_CLOSE (flash close_pages). Ignored while BUSY.
//
//  CSR map (word index on I_BUS_ADDR = byte offset >> 2, base ADDR_DMA)
//    0x00 REG0   W: [0] EN (1 = start) [1] DIR [2] PSEL
//                R: [0] BUSY           [1] DIR [2] PSEL
//    0x04 LEN    [15:0] words to move (LEN = 0 finishes at once, P03)
//    0x08 SRC    memory side byte address   (bits [AWIDTH+1:2] used)
//    0x0C DST    peripheral side byte address (bits [AWIDTH+1:2] used)
//    0x10 FLASH_CTRL  W: [0] CLOSE_PAGES     R: 0
//  While BUSY, writes to REG0 / LEN / SRC / DST / FLASH_CTRL are ignored.
//
//  Transfer engine
//    DIR = 0 (memory -> peripheral):
//      clock c : read memory[SRC + rd]   (repeated until I_DMEM_RDY = 1)
//      clock c+1 after acceptance: write peripheral[DST + wr] with I_DMEM_DOUT
//    DIR = 1 (peripheral -> memory):
//      clock c : read peripheral[DST + rd]  (always accepted, data at c+1)
//      clock c+1: write memory[SRC + wr]    (repeated until I_DMEM_RDY = 1;
//                 no new peripheral read while a write waits, so the
//                 peripheral read data is held)
//    BUSY drops at the clock edge that performs the last write (I3 3).
// ============================================================================
`include "isp_defs.vh"

module DMAC #(
    parameter AWIDTH = 16
)(
    input wire clk,
    input wire rst,
    output wire O_DMA_ACTIVE,   // 1: DMA is active
    //DMEM Bus Port (CSR, from AHB_slave_wrapper)
    input wire  [31:0]       I_BUS_DIN,
    input wire  [3:0]        I_BUS_WEA,
    input wire               I_BUS_EN,
    input wire  [AWIDTH-1:0] I_BUS_ADDR,
    output wire [31:0]       O_BUS_DOUT,
    //Memory Port (I4, flash DMA port)
    input wire  [31:0]       I_DMEM_DOUT,
    input wire               I_DMEM_RDY,      // [P4] I4 dma_rdy
    output wire [31:0]       O_DMEM_DIN,
    output wire [3:0]        O_DMEM_WEA,
    output wire              O_DMEM_EN,
    output wire [AWIDTH-1:0] O_DMEM_ADDR,     // word address
    //I/O Port0 (bitonic sorter)
    output wire [31:0]       O_IO_PORT0_DIN,
    output wire [3:0]        O_IO_PORT0_WEA,
    output wire              O_IO_PORT0_EN,
    output wire [AWIDTH-1:0] O_IO_PORT0_ADDR,
    input wire  [31:0]       I_IO_PORT0_DOUT,
    //I/O Port1 (ISP accelerator stream, I5)
    output wire [31:0]       O_IO_PORT1_DIN,
    output wire [3:0]        O_IO_PORT1_WEA,
    output wire              O_IO_PORT1_EN,
    output wire [AWIDTH-1:0] O_IO_PORT1_ADDR,
    input wire  [31:0]       I_IO_PORT1_DOUT,
    // flash control (I3 FLASH_CTRL)
    output wire              O_FLASH_CLOSE    // [P4] 1-clock pulse -> flash close_pages
);

    // ------------------------------------------------------------------
    // CSR word index (byte offset >> 2), I3 1
    // ------------------------------------------------------------------
    localparam [AWIDTH-1:0] REG_CTRL  = `ISP_DMA_REG0       >> 2;
    localparam [AWIDTH-1:0] REG_LEN   = `ISP_DMA_LEN        >> 2;
    localparam [AWIDTH-1:0] REG_SRC   = `ISP_DMA_SRC        >> 2;
    localparam [AWIDTH-1:0] REG_DST   = `ISP_DMA_DST        >> 2;
    localparam [AWIDTH-1:0] REG_FLASH = `ISP_DMA_FLASH_CTRL >> 2;

    // REG0 bit positions (one-hot masks in isp_defs.vh)
    localparam BIT_EN    = 0;    // `ISP_DMA_EN    = 0x1
    localparam BIT_DIR   = 1;    // `ISP_DMA_DIR   = 0x2
    localparam BIT_PSEL  = 2;    // `ISP_DMA_PSEL  = 0x4
    localparam BIT_CLOSE = 0;    // `ISP_DMA_CLOSE_PAGES = 0x1

    // ------------------------------------------------------------------
    // CSR registers
    // ------------------------------------------------------------------
    wire        busy_q, dir_q, psel_q;
    wire        busy_d, dir_d, psel_d;
    wire [15:0] len_q, len_d;
    wire [31:0] src_q, src_d, dst_q, dst_d;

    D_FF #(1)  FF_BUSY (.CLK(clk), .RST(rst), .EN(1'b1), .D(busy_d), .Q(busy_q));
    D_FF #(1)  FF_DIR  (.CLK(clk), .RST(rst), .EN(1'b1), .D(dir_d),  .Q(dir_q));
    D_FF #(1)  FF_PSEL (.CLK(clk), .RST(rst), .EN(1'b1), .D(psel_d), .Q(psel_q));
    D_FF #(16) FF_LEN  (.CLK(clk), .RST(rst), .EN(1'b1), .D(len_d),  .Q(len_q));
    D_FF #(32) FF_SRC  (.CLK(clk), .RST(rst), .EN(1'b1), .D(src_d),  .Q(src_q));
    D_FF #(32) FF_DST  (.CLK(clk), .RST(rst), .EN(1'b1), .D(dst_d),  .Q(dst_q));

    // CSR access from the AHB slave wrapper (MMIO interface)
    //   write : I_BUS_EN & (I_BUS_WEA != 0)   (data phase of a sw)
    //   read  : I_BUS_EN & (I_BUS_WEA == 0)   (address phase; data next clock)
    wire bus_wr  = I_BUS_EN &  (|I_BUS_WEA);
    wire bus_rd  = I_BUS_EN & ~(|I_BUS_WEA);
    wire sel_ctl = (I_BUS_ADDR == REG_CTRL);
    wire sel_len = (I_BUS_ADDR == REG_LEN);
    wire sel_src = (I_BUS_ADDR == REG_SRC);
    wire sel_dst = (I_BUS_ADDR == REG_DST);
    wire sel_fl  = (I_BUS_ADDR == REG_FLASH);

    // configuration registers only change while the DMA is idle (P03)
    wire cfg_wr = bus_wr & ~busy_q;
    wire start  = cfg_wr & sel_ctl & I_BUS_DIN[BIT_EN];

    // FLASH_CTRL.CLOSE_PAGES: the MMIO write strobe is exactly one clock
    // (data phase), so it is the pulse. Not registered on purpose: a flash
    // read issued right after this sw must already see "no open page".
    assign O_FLASH_CLOSE = cfg_wr & sel_fl & I_BUS_DIN[BIT_CLOSE];

    // ------------------------------------------------------------------
    // Transfer engine
    // ------------------------------------------------------------------
    wire [15:0] rd_cnt_q, rd_cnt_d;     // reads accepted so far
    wire [15:0] wr_cnt_q, wr_cnt_d;     // writes done so far
    wire        pend_q,   pend_d;       // data of an accepted read waits to be written

    D_FF #(16) FF_RD_CNT (.CLK(clk), .RST(rst), .EN(1'b1), .D(rd_cnt_d), .Q(rd_cnt_q));
    D_FF #(16) FF_WR_CNT (.CLK(clk), .RST(rst), .EN(1'b1), .D(wr_cnt_d), .Q(wr_cnt_q));
    D_FF #(1)  FF_PEND   (.CLK(clk), .RST(rst), .EN(1'b1), .D(pend_d),   .Q(pend_q));

    wire rd_left = (rd_cnt_q < len_q);

    //   DIR = 0 : source = memory (needs rdy), destination = peripheral
    //   DIR = 1 : source = peripheral,         destination = memory (needs rdy)
    wire mem_rd_req = busy_q & ~dir_q & rd_left;                     // DIR 0 read
    wire mem_wr_req = busy_q &  dir_q & pend_q;                      // DIR 1 write
    wire mem_acc    = (mem_rd_req | mem_wr_req) & I_DMEM_RDY;

    wire wr_acc     = dir_q ? mem_acc : (busy_q & pend_q);           // write done now
    wire io_rd_req  = busy_q & dir_q & rd_left & (~pend_q | wr_acc); // DIR 1 read
    wire rd_acc     = dir_q ? io_rd_req : mem_acc;                   // read accepted now

    wire finish = busy_q & ((len_q == 16'd0) |
                            (wr_acc & (wr_cnt_q + 16'd1 == len_q)));

    assign rd_cnt_d = start ? 16'd0 : rd_acc ? rd_cnt_q + 16'd1 : rd_cnt_q;
    assign wr_cnt_d = start ? 16'd0 : wr_acc ? wr_cnt_q + 16'd1 : wr_cnt_q;
    assign pend_d   = start ? 1'b0  : (rd_acc | (pend_q & ~wr_acc));

    // ------------------------------------------------------------------
    // CSR next state
    // ------------------------------------------------------------------
    assign busy_d = start ? 1'b1 : finish ? 1'b0 : busy_q;
    assign dir_d  = (cfg_wr & sel_ctl) ? I_BUS_DIN[BIT_DIR]  : dir_q;
    assign psel_d = (cfg_wr & sel_ctl) ? I_BUS_DIN[BIT_PSEL] : psel_q;
    assign len_d  = (cfg_wr & sel_len) ? I_BUS_DIN[15:0]     : len_q;
    assign src_d  = (cfg_wr & sel_src) ? I_BUS_DIN           : src_q;
    assign dst_d  = (cfg_wr & sel_dst) ? I_BUS_DIN           : dst_q;

    // CSR read data: registered (AHB_slave_wrapper presents the read address
    // in the address phase and samples MMIO_DOUT in the data phase)
    wire [31:0] rdata_d = sel_ctl ? {29'b0, psel_q, dir_q, busy_q} :
                          sel_len ? {16'b0, len_q} :
                          sel_src ? src_q :
                          sel_dst ? dst_q : 32'h0;          // FLASH_CTRL reads 0
    wire [31:0] rdata_q;
    D_FF #(32) FF_RDATA (.CLK(clk), .RST(rst), .EN(bus_rd), .D(rdata_d), .Q(rdata_q));
    assign O_BUS_DOUT   = rdata_q;
    assign O_DMA_ACTIVE = busy_q;

    // ------------------------------------------------------------------
    // Addresses: memory side uses SRC, peripheral side uses DST (word addr)
    // ------------------------------------------------------------------
    wire [AWIDTH-1:0] src_w = src_q[AWIDTH+1:2];
    wire [AWIDTH-1:0] dst_w = dst_q[AWIDTH+1:2];
    wire [AWIDTH-1:0] mem_addr = src_w + (dir_q ? wr_cnt_q[AWIDTH-1:0] : rd_cnt_q[AWIDTH-1:0]);
    wire [AWIDTH-1:0] io_addr  = dst_w + (dir_q ? rd_cnt_q[AWIDTH-1:0] : wr_cnt_q[AWIDTH-1:0]);

    // memory port (I4)
    wire [31:0] io_rdata = psel_q ? I_IO_PORT1_DOUT : I_IO_PORT0_DOUT;
    assign O_DMEM_EN   = mem_rd_req | mem_wr_req;
    assign O_DMEM_WEA  = mem_wr_req ? 4'hF : 4'h0;
    assign O_DMEM_ADDR = mem_addr;
    assign O_DMEM_DIN  = io_rdata;

    // peripheral side: write (DIR 0) or read (DIR 1)
    wire io_wr = busy_q & ~dir_q & pend_q;
    wire io_en = io_wr | io_rd_req;

    assign O_IO_PORT0_EN   = io_en & ~psel_q;
    assign O_IO_PORT0_WEA  = (io_wr & ~psel_q) ? 4'hF : 4'h0;
    assign O_IO_PORT0_ADDR = io_addr;
    assign O_IO_PORT0_DIN  = I_DMEM_DOUT;

    assign O_IO_PORT1_EN   = io_en & psel_q;
    assign O_IO_PORT1_WEA  = (io_wr & psel_q) ? 4'hF : 4'h0;
    assign O_IO_PORT1_ADDR = io_addr;
    assign O_IO_PORT1_DIN  = I_DMEM_DOUT;

endmodule



module D_FF #(parameter BITWIDTH = 1) (
    input  wire                  CLK,
    input  wire                  RST,
    input  wire                  EN,
    input  wire [BITWIDTH-1 : 0] D,
    output reg  [BITWIDTH-1 : 0] Q
);
    always @ (posedge CLK) begin
        if (RST)
            Q <= {BITWIDTH{1'b0}};
        else if (EN)
            Q <= D;
    end
endmodule
