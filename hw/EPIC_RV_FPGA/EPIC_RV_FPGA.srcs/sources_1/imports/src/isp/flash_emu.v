// P2 Flash Emulator (SPEC/parts/P2, interfaces I4, I6).
// 256 KB true dual-port block RAM + page-open latency (tR).
//   port A: AHB slave (core, I6), open page register open_page_ahb
//   port B: DMA port (DMAC, I4),  open page register open_page_dma
// Writes never open a page and never wait for tR.
`include "isp_defs.vh"

module flash_emu #(
    parameter TR_CYCLES = `ISP_TR_CYCLES     // page open latency in clocks (>= 1)
)(
    input  wire        clk,
    input  wire        rst,                   // active-high, synchronous
    // AHB slave (I6)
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
    // DMA port (I4)
    input  wire                          dma_en,
    input  wire [3:0]                    dma_wbe,
    input  wire [`ISP_FLASH_WORD_AW-1:0] dma_addr,   // word address
    input  wire [31:0]                   dma_din,
    output wire [31:0]                   dma_dout,
    output wire                          dma_rdy,
    // control
    input  wire        close_pages            // 1-clock pulse: both ports -> no open page
);

    // ceil(log2(v)) for v >= 1 (Verilog-2001 constant function)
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

    localparam AW    = `ISP_FLASH_WORD_AW;            // word address width (16)
    localparam DEPTH = `ISP_FLASH_BYTES / 4;          // words (65536)
    localparam PGW   = clog2(`ISP_PAGE_WORDS);        // word-in-page bits (10)
    localparam PW    = AW - PGW;                      // page number bits (6)
    localparam CW    = clog2(TR_CYCLES + 1);          // tR counter width
    localparam [CW-1:0] TR_N  = TR_CYCLES;
    localparam [CW-1:0] TR_N1 = TR_CYCLES - 1;
    localparam [CW-1:0] ONE   = 1;

    // ------------------------------------------------------------------
    // Memory: 64K x 32, byte write enables, NO_CHANGE read mode on both
    // ports (UG901 "bytewrite_tdp_ram_nc" template) -> RAMB36 inference.
    // NO_CHANGE: a write does not disturb the port's output register, so
    // dma_dout holds until the next accepted read (I4).
    // ------------------------------------------------------------------
    (* ram_style = "block" *) reg [31:0] mem [0:DEPTH-1];

    integer k;
    initial begin                 // BRAM powers up as 0 (no INIT); same in simulation
        for (k = 0; k < DEPTH; k = k + 1)
            mem[k] = 32'd0;
    end

    wire          a_en;
    wire [3:0]    a_we;
    wire [AW-1:0] a_addr;
    reg  [31:0]   a_q;

    wire          b_en;
    wire [3:0]    b_we;
    reg  [31:0]   b_q;

    genvar g;
    generate
        for (g = 0; g < 4; g = g + 1) begin : g_col
            always @(posedge clk) begin
                if (a_en && a_we[g])
                    mem[a_addr][g*8 +: 8] <= HWDATA[g*8 +: 8];
            end
            always @(posedge clk) begin
                if (b_en && b_we[g])
                    mem[dma_addr][g*8 +: 8] <= dma_din[g*8 +: 8];
            end
        end
    endgenerate

    always @(posedge clk) begin
        if (a_en && (a_we == 4'b0000))
            a_q <= mem[a_addr];
    end

    always @(posedge clk) begin
        if (b_en && (b_we == 4'b0000))
            b_q <= mem[dma_addr];
    end

    // ------------------------------------------------------------------
    // AHB port (I6, 01-conventions section 5)
    // ------------------------------------------------------------------
    // transfer qualification
    wire ahb_rd = HSEL && HREADY && HTRANS[1] && !HWRITE;   // reads filtered by HTRANS
    wire ahb_wr = HSEL && HREADY && HWRITE;                 // writes ignore HTRANS (P03 core)

    wire [AW-1:0] ahb_word = HADDR[AW+1:2];
    wire [PW-1:0] ahb_page = HADDR[AW+1:PGW+2];

    // byte enables: same rule as P03 AHB_slave_wrapper
    wire [3:0] ahb_wbe;
    assign ahb_wbe[3] = (HSIZE == 3'b010 && HADDR[1:0] == 2'b00)
                     || (HSIZE == 3'b001 && HADDR[1:0] == 2'b10)
                     || (HSIZE == 3'b000 && HADDR[1:0] == 2'b11);
    assign ahb_wbe[2] = (HSIZE == 3'b010 && HADDR[1:0] == 2'b00)
                     || (HADDR[1:0] == 2'b10);
    assign ahb_wbe[1] = ((HSIZE == 3'b010 || HSIZE == 3'b001) && HADDR[1:0] == 2'b00)
                     || (HADDR[1:0] == 2'b01);
    assign ahb_wbe[0] = (HADDR[1:0] == 2'b00);

    reg           ahb_open_v;     // open_page_ahb valid ("none" when 0)
    reg [PW-1:0]  ahb_open_pg;    // open_page_ahb
    wire          ahb_hit = ahb_open_v && (ahb_open_pg == ahb_page);

    reg           wr_pend;        // write data phase this clock
    reg [AW-1:0]  wr_addr;
    reg [3:0]     wr_be;

    reg [CW-1:0]  ahb_wait;       // wait clocks left in the read data phase
    reg           rd_miss;        // pending read opens a new page
    reg [AW-1:0]  rd_addr;

    wire ahb_last = (ahb_wait == ONE);   // last wait clock: BRAM read now

    always @(posedge clk) begin
        if (rst) begin
            wr_pend     <= 1'b0;
            wr_addr     <= {AW{1'b0}};
            wr_be       <= 4'b0000;
            ahb_wait    <= {CW{1'b0}};
            rd_miss     <= 1'b0;
            rd_addr     <= {AW{1'b0}};
            ahb_open_v  <= 1'b0;
            ahb_open_pg <= {PW{1'b0}};
        end else begin
            // write: address phase -> data phase
            wr_pend <= ahb_wr;
            if (ahb_wr) begin
                wr_addr <= ahb_word;
                wr_be   <= ahb_wbe;
            end

            // read: new page -> TR_CYCLES waits; same page during a write
            // data phase -> 1 wait (BRAM port A busy with the write)
            if (ahb_rd) begin
                rd_addr <= ahb_word;
                rd_miss <= !ahb_hit;
                if (!ahb_hit)
                    ahb_wait <= TR_N;
                else if (wr_pend)
                    ahb_wait <= ONE;
                else
                    ahb_wait <= {CW{1'b0}};
            end else if (ahb_wait != {CW{1'b0}}) begin
                ahb_wait <= ahb_wait - ONE;
            end

            // page becomes open at the end of tR
            if (ahb_last && rd_miss) begin
                ahb_open_v  <= 1'b1;
                ahb_open_pg <= rd_addr[AW-1:PGW];
            end
            if (close_pages)
                ahb_open_v <= 1'b0;
        end
    end

    // port A: the write data phase has priority; a read is done in its
    // address phase (no wait) or in the last wait clock.
    wire a_rd_now = (ahb_rd && ahb_hit && !wr_pend) || ahb_last;
    assign a_en   = wr_pend || a_rd_now;
    assign a_we   = wr_pend ? wr_be : 4'b0000;
    assign a_addr = wr_pend  ? wr_addr :
                    ahb_last ? rd_addr : ahb_word;

    assign HREADYOUT = (ahb_wait == {CW{1'b0}});
    assign HRESP     = 1'b0;
    assign HRDATA    = a_q;

    // ------------------------------------------------------------------
    // DMA port (I4)
    // ------------------------------------------------------------------
    reg           dma_open_v;     // open_page_dma valid
    reg [PW-1:0]  dma_open_pg;    // open_page_dma
    reg [PW-1:0]  dma_pend_pg;    // page being opened
    reg [CW-1:0]  dma_cnt;        // busy clocks left (busy = dma_cnt != 0)

    wire          d_rd    = (dma_wbe == 4'b0000);
    wire [PW-1:0] d_page  = dma_addr[AW-1:PGW];
    wire          d_hit   = dma_open_v && (dma_open_pg == d_page);
    wire          d_busy  = (dma_cnt != {CW{1'b0}});
    wire          d_start = dma_en && d_rd && !d_busy && !d_hit;   // first request clock

    assign dma_rdy = !d_busy && (!d_rd || d_hit);

    always @(posedge clk) begin
        if (rst) begin
            dma_open_v  <= 1'b0;
            dma_open_pg <= {PW{1'b0}};
            dma_pend_pg <= {PW{1'b0}};
            dma_cnt     <= {CW{1'b0}};
        end else begin
            // rdy = 0 for the first request clock + (TR_CYCLES - 1) busy clocks
            if (d_start) begin
                dma_cnt     <= TR_N1;
                dma_pend_pg <= d_page;
            end else if (d_busy) begin
                dma_cnt <= dma_cnt - ONE;
            end

            if (d_busy && dma_cnt == ONE) begin
                dma_open_v  <= 1'b1;
                dma_open_pg <= dma_pend_pg;
            end else if (d_start && TR_N1 == {CW{1'b0}}) begin   // TR_CYCLES == 1
                dma_open_v  <= 1'b1;
                dma_open_pg <= d_page;
            end
            if (close_pages)
                dma_open_v <= 1'b0;
        end
    end

    assign b_en     = dma_en && dma_rdy;
    assign b_we     = dma_wbe;
    assign dma_dout = b_q;

    // unused: high address bits (decoded by the interconnect), HTRANS[0]
    wire unused_ok = &{1'b0, HADDR[31:AW+2], HTRANS[0]};

endmodule
