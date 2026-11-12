`timescale 1ns / 1ps
// ============================================================================
// tb_DMA_AHB.v  -  AHB-level P03 regression (step 2), updated for P4
//
//   AHB master BFM (P03 core timing, honours HREADY like the P4 core)
//        -> execution_tb_ahb_interconnect
//        M6 : bitonic_sorter_ahb (ADDR_SORTER)      <-- DMA IO_PORT0
//        M7 : AHB_slave_wrapper + DMAC (ADDR_DMA)
//        M9 : flash_emu (ADDR_FLASH)                <-- DMA memory port (I4)
//   (P03 used the DMEM at 0x8000_1000 as the DMA memory; SPEC P4: flash now)
//
//  BFM = the core's bus behaviour (see RVCORE_TOP_AHB.v):
//    lw : address phase HTRANS = NONSEQ, data sampled when HREADY = 1
//    sw : clock 1 HWRITE = 1, HTRANS = IDLE (address phase)
//         clock 2 HWDATA valid + a dummy read (HTRANS = NONSEQ) of the same
//         address, whose data phase may wait (flash: tR or 1 clock)
//    every phase is held while HREADY = 0 (P4 core clock enable)
//
//  Test = the P03 C flow (slide 11) for several data sets, now on the flash:
//    write 16 ints to flash -> DMA flash->sorter (DST = 0x8000_0108) -> START
//    -> poll DONE -> DMA sorter->flash -> read flash, compare with a reference sort
// ============================================================================
`include "isp_defs.vh"

module tb_DMA_AHB;
    reg clk = 0, rst = 1;
    always #10 clk = ~clk;

    // ---------------- AHB master side ----------------
    reg  [31:0] HADDR  = 32'h10;
    reg         HWRITE = 0;
    reg  [1:0]  HTRANS = 2'b00;
    reg  [31:0] HWDATA = 0;
    wire [2:0]  HSIZE  = 3'b010;
    wire [31:0] HRDATA;
    wire        HREADY, HRESP;

    wire PORT5_HSEL, PORT6_HSEL, FLASH_HSEL;
    wire PORT5_HREADYOUT, PORT6_HREADYOUT, FLASH_HREADYOUT;
    wire PORT5_HRESP, PORT6_HRESP, FLASH_HRESP;
    wire [31:0] PORT5_HRDATA, PORT6_HRDATA, FLASH_HRDATA;

    execution_tb_ahb_interconnect #(
        .DWIDTH(32),
        .BASE_M6(`ISP_ADDR_SORTER), .WIDTH_M6(8),  .ENABLE_M6(1),
        .BASE_M7(`ISP_ADDR_DMA),    .WIDTH_M7(8),  .ENABLE_M7(1),
        .ENABLE_M8(0),
        .BASE_M9(`ISP_ADDR_FLASH),  .WIDTH_M9(`ISP_WIDTH_M9), .ENABLE_M9(1),
        .ENABLE_M1(0)
    ) u_ic (
        .HREADYS(HREADY), .HRESPS(HRESP), .HRDATAS(HRDATA),
        .HSELM0(), .HSELM1(), .HSELM2(), .HSELM3(), .HSELM4(), .HSELM5(),
        .HSELM6(PORT5_HSEL), .HSELM7(PORT6_HSEL), .HSELM8(), .HSELM9(FLASH_HSEL),
        .HCLK(clk), .HRESETn(~rst), .HADDRS(HADDR),
        .HRDATAM0(32'h0), .HRDATAM1(32'h0), .HRDATAM2(32'h0), .HRDATAM3(32'h0),
        .HRDATAM4(32'h0), .HRDATAM5(32'h0), .HRDATAM6(PORT5_HRDATA),
        .HRDATAM7(PORT6_HRDATA), .HRDATAM8(32'h0), .HRDATAM9(FLASH_HRDATA),
        .HREADYOUTM0(1'b1), .HREADYOUTM1(1'b0), .HREADYOUTM2(1'b0), .HREADYOUTM3(1'b0),
        .HREADYOUTM4(1'b0), .HREADYOUTM5(1'b0), .HREADYOUTM6(PORT5_HREADYOUT),
        .HREADYOUTM7(PORT6_HREADYOUT), .HREADYOUTM8(1'b1), .HREADYOUTM9(FLASH_HREADYOUT),
        .HRESPM0(1'b0), .HRESPM1(1'b0), .HRESPM2(1'b0), .HRESPM3(1'b0), .HRESPM4(1'b0),
        .HRESPM5(1'b0), .HRESPM6(PORT5_HRESP), .HRESPM7(PORT6_HRESP),
        .HRESPM8(1'b0), .HRESPM9(FLASH_HRESP)
    );

    // ---------------- DUT : same wiring as RVCORE_TOP_AHB.v ----------------
    localparam AW = `ISP_FLASH_WORD_AW;
    wire [31:0]   PORT6_DIN, PORT6_DOUT;
    wire [3:0]    PORT6_WEA;
    wire          PORT6_EN;
    wire [5:0]    PORT6_ADDR;
    wire          DMA_ACTIVE;
    wire [31:0]   FL_DOUT, FL_DIN;
    wire          FL_RDY, FL_EN, FL_CLOSE;
    wire [3:0]    FL_WBE;
    wire [AW-1:0] FL_ADDR;
    wire [31:0]   DMA_SORT_DIN, DMA_SORT_DOUT;
    wire [3:0]    DMA_SORT_WEA;
    wire          DMA_SORT_EN;
    wire [AW-1:0] DMA_SORT_ADDR;

    bitonic_sorter_ahb u_sorter (
        .clk(clk), .reset(rst),
        .HSEL(PORT5_HSEL), .HREADY(HREADY), .HADDR(HADDR[7:0]), .HWRITE(HWRITE),
        .HSIZE(HSIZE), .HWDATA(HWDATA),
        .HREADYOUT(PORT5_HREADYOUT), .HRESP(PORT5_HRESP), .HRDATA(PORT5_HRDATA),
        .I_DMA_EN(DMA_SORT_EN), .I_DMA_WEA(DMA_SORT_WEA), .I_DMA_ADDR(DMA_SORT_ADDR[5:0]),
        .I_DMA_DIN(DMA_SORT_DIN), .O_DMA_DOUT(DMA_SORT_DOUT)
    );

    AHB_slave_wrapper #(.AWIDTH(8), .pending_cycle(0)) PORT6_AHB_wrapper (
        .clk(clk), .reset(rst),
        .HSEL(PORT6_HSEL), .HREADY(HREADY), .HADDR(HADDR), .HWRITE(HWRITE),
        .HWDATA(HWDATA), .HSIZE(HSIZE),
        .HREADYOUT(PORT6_HREADYOUT), .HRESP(PORT6_HRESP), .HRDATA(PORT6_HRDATA),
        .MMIO_DIN(PORT6_DIN), .MMIO_WEA(PORT6_WEA), .MMIO_ADDR(PORT6_ADDR),
        .MMIO_EN(PORT6_EN), .MMIO_DOUT(PORT6_DOUT)
    );

    DMAC #(.AWIDTH(AW)) u_dma (
        .clk(clk), .rst(rst), .O_DMA_ACTIVE(DMA_ACTIVE),
        .I_BUS_DIN(PORT6_DIN), .I_BUS_WEA(PORT6_WEA), .I_BUS_EN(PORT6_EN),
        .I_BUS_ADDR({{(AW-6){1'b0}}, PORT6_ADDR}), .O_BUS_DOUT(PORT6_DOUT),
        .I_DMEM_DOUT(FL_DOUT), .I_DMEM_RDY(FL_RDY), .O_DMEM_DIN(FL_DIN), .O_DMEM_WEA(FL_WBE),
        .O_DMEM_EN(FL_EN), .O_DMEM_ADDR(FL_ADDR),
        .O_IO_PORT0_DIN(DMA_SORT_DIN), .O_IO_PORT0_WEA(DMA_SORT_WEA),
        .O_IO_PORT0_EN(DMA_SORT_EN), .O_IO_PORT0_ADDR(DMA_SORT_ADDR),
        .I_IO_PORT0_DOUT(DMA_SORT_DOUT),
        .O_IO_PORT1_DIN(), .O_IO_PORT1_WEA(), .O_IO_PORT1_EN(), .O_IO_PORT1_ADDR(),
        .I_IO_PORT1_DOUT(32'h0), .O_FLASH_CLOSE(FL_CLOSE)
    );

    flash_emu u_flash (
        .clk(clk), .rst(rst),
        .HSEL(FLASH_HSEL), .HREADY(HREADY), .HWRITE(HWRITE), .HADDR(HADDR), .HWDATA(HWDATA),
        .HTRANS(HTRANS), .HSIZE(HSIZE), .HREADYOUT(FLASH_HREADYOUT), .HRESP(FLASH_HRESP),
        .HRDATA(FLASH_HRDATA),
        .dma_en(FL_EN), .dma_wbe(FL_WBE), .dma_addr(FL_ADDR), .dma_din(FL_DIN),
        .dma_dout(FL_DOUT), .dma_rdy(FL_RDY), .close_pages(FL_CLOSE)
    );

    // ---------------- BFM (core timing, honours HREADY) ----------------
    // Called at a negedge with a phase presented: returns at the negedge after
    // the clock edge that completed it (HREADY = 1 in that clock).
    task tick;
        begin
            while (HREADY !== 1'b1) @(negedge clk);
            @(negedge clk);
        end
    endtask
    task ahb_write(input [31:0] a, input [31:0] d);
        begin
            HADDR = a; HWRITE = 1; HTRANS = 2'b00; tick;     // address phase (IDLE!)
            HWDATA = d; HWRITE = 0; HTRANS = 2'b10; tick;    // data phase + dummy read
            HADDR = 32'h0000_0010; HTRANS = 2'b00; tick;     // dummy read data phase
        end
    endtask
    task ahb_read(input [31:0] a, output [31:0] d);
        begin
            HADDR = a; HWRITE = 0; HTRANS = 2'b10; tick;     // address phase
            HADDR = 32'h0000_0010; HTRANS = 2'b00;           // data phase (waits on HREADY)
            while (HREADY !== 1'b1) @(negedge clk);
            d = HRDATA;
            @(negedge clk);
        end
    endtask

    // ---------------- C-like driver ----------------
    localparam [31:0] DMA_CTRL = `ISP_ADDR_DMA + `ISP_DMA_REG0,
                      DMA_LEN  = `ISP_ADDR_DMA + `ISP_DMA_LEN,
                      DMA_SRC  = `ISP_ADDR_DMA + `ISP_DMA_SRC,
                      DMA_DST  = `ISP_ADDR_DMA + `ISP_DMA_DST,
                      DMA_FL   = `ISP_ADDR_DMA + `ISP_DMA_FLASH_CTRL,
                      FLASH    = `ISP_ADDR_FLASH,
                      S_START  = `ISP_ADDR_SORTER + 32'h0,
                      S_DONE   = `ISP_ADDR_SORTER + 32'h4,
                      S_DST    = `ISP_SORTER_DMA_DST;
    localparam [31:0] OUT_OFF  = `ISP_PAGE_BYTES;                  // results in page 1

    integer errors = 0, t, i, j, cyc0, dma_cycles, wait_cycles;
    reg [31:0] rd, tmp;
    reg signed [31:0] data [0:15], ref_s [0:15];

    task dma_run(input dir, input [31:0] src, input [31:0] dst, input [15:0] len);
        begin
            ahb_write(DMA_LEN, len);
            ahb_write(DMA_SRC, src);
            ahb_write(DMA_DST, dst);
            ahb_write(DMA_CTRL, dir ? (`ISP_DMA_DIR | `ISP_DMA_EN) : `ISP_DMA_EN);
            rd = 1;
            while (rd[0]) ahb_read(DMA_CTRL, rd);                 // BUSY
        end
    endtask

    integer cycle = 0;
    always @(posedge clk) cycle = cycle + 1;
    always @(posedge clk) if (!HREADY) wait_cycles = wait_cycles + 1;

    initial begin
        repeat (3) @(negedge clk); rst = 0;
        @(negedge clk);

        for (t = 0; t < 6; t = t + 1) begin
            for (i = 0; i < 16; i = i + 1)
                data[i] = (t == 0) ? ((i * 7919) % 41) - 20 : $random;
            if (t == 0) begin data[3] = 32'h8000_0000; data[9] = 32'h7FFF_FFFF; end

            // every set starts with closed pages (like a DETECT request)
            ahb_write(DMA_FL, `ISP_DMA_CLOSE_PAGES);

            // 1. software writes the inputs to flash page 0
            wait_cycles = 0;
            for (i = 0; i < 16; i = i + 1) ahb_write(FLASH + 4*(16*t + i), data[i]);

            // 2. DMA flash -> sorter, start, poll DONE, DMA sorter -> flash page 1
            cyc0 = cycle;
            dma_run(1'b0, FLASH + 4*(16*t), S_DST, 16);
            ahb_write(S_START, 1);
            rd = 0;
            while (!rd[0]) ahb_read(S_DONE, rd);
            dma_run(1'b1, FLASH + OUT_OFF + 4*(16*t), S_DST, 16);
            dma_cycles = cycle - cyc0;

            // 3. reference sort (signed)
            for (i = 0; i < 16; i = i + 1) ref_s[i] = data[i];
            for (i = 0; i < 15; i = i + 1)
                for (j = 0; j < 15 - i; j = j + 1)
                    if (ref_s[j] > ref_s[j+1]) begin tmp = ref_s[j]; ref_s[j] = ref_s[j+1]; ref_s[j+1] = tmp; end

            // 4. read back over AHB (page 1 is new for the AHB port: tR wait)
            for (i = 0; i < 16; i = i + 1) begin
                ahb_read(FLASH + OUT_OFF + 4*(16*t + i), rd);
                if (rd !== ref_s[i]) begin
                    $display("FAIL set %0d [%0d] got %h exp %h", t, i, rd, ref_s[i]);
                    errors = errors + 1;
                end
            end
            ahb_read(FLASH + 4*(16*t + 5), rd);
            if (rd !== data[5]) begin $display("FAIL input area overwritten"); errors = errors + 1; end

            $display("set %0d : sorted OK=%0d  min=%0d max=%0d  (DMA+sort+DMA = %0d cycles incl. one DMA tR, HREADY low %0d)",
                     t, (errors == 0), ref_s[0], ref_s[15], dma_cycles, wait_cycles);
        end

        // CSR read-back through AHB
        ahb_read(DMA_LEN, rd);  if (rd !== 16)    begin $display("FAIL LEN readback"); errors = errors + 1; end
        ahb_read(DMA_DST, rd);  if (rd !== S_DST) begin $display("FAIL DST readback"); errors = errors + 1; end
        ahb_read(DMA_CTRL, rd); if (rd !== `ISP_DMA_DIR) begin $display("FAIL CTRL readback %h", rd); errors = errors + 1; end

        if (errors == 0) $display("ALL DMA AHB TESTS PASSED");
        else             $display("DMA AHB TESTS FAILED: %0d errors", errors);
        $finish;
    end

    initial begin
        #20_000_000;   // 1M cycles
        $display("TIMEOUT"); $finish;
    end
endmodule
