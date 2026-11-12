`timescale 1ns / 1ps
// ============================================================================
// tb_DMAC.v  -  unit test of the DMA controller (P03 step 1, updated for P4)
//
//  P03 checks kept (data both ways, 1 word / clock, LEN = 0, busy protection,
//  CSR read-back) plus the P4 extensions (SPEC I3, I4, I5):
//    * memory port = flash emulator DMA port (real flash_emu, small TR_CYCLES)
//      - first read of a page waits exactly TR_CYCLES (rdy = 0), then 1 word/clk
//      - second transfer of the same page: no wait
//      - FLASH_CTRL.CLOSE_PAGES -> tR again; ignored while BUSY
//    * SRC / DST are byte addresses (SRC = ADDR_FLASH + offset,
//      DST = ADDR_SORTER_DMA_DST -> IO_PORT0_ADDR[5:0] = 2)
//    * PSEL: 0 = IO_PORT0, 1 = IO_PORT1; the other port's EN stays 0
//    * REG0 read = {PSEL, DIR, BUSY}; "sw REG0 then lw REG0" sees BUSY = 1
//    * random-ready memory model: a request that is not accepted is repeated
//      with the same address, data stays correct for any rdy pattern
//
//  The CSR bus is driven like AHB_slave_wrapper drives it:
//      write : EN=1, WEA=4'hF, ADDR=word index, DIN=data   (1 clock)
//      read  : EN=1, WEA=0,    ADDR=word index; data on O_BUS_DOUT next clock
// ============================================================================
`include "isp_defs.vh"

module tb_DMAC;
    localparam TR  = 20;                     // short tR for this unit test
    localparam AW  = `ISP_FLASH_WORD_AW;     // 16
    reg clk = 0, rst = 1;
    always #10 clk = ~clk;                   // 50 MHz

    // CSR bus
    reg  [31:0]   bus_din  = 0;
    reg  [3:0]    bus_wea  = 0;
    reg           bus_en   = 0;
    reg  [AW-1:0] bus_addr = 0;
    wire [31:0]   bus_dout;
    wire          active;

    // memory port (to flash or to the random-ready model)
    wire [31:0]   m_dout, m_din;
    wire          m_rdy;
    wire [3:0]    m_wea;
    wire          m_en;
    wire [AW-1:0] m_addr;
    wire          close_pages;

    // IO ports
    wire [31:0]   io0_din, io1_din;
    wire [3:0]    io0_wea, io1_wea;
    wire          io0_en,  io1_en;
    wire [AW-1:0] io0_addr, io1_addr;
    reg  [31:0]   io0_dout = 0, io1_dout = 0;

    DMAC #(.AWIDTH(AW)) dut (
        .clk(clk), .rst(rst), .O_DMA_ACTIVE(active),
        .I_BUS_DIN(bus_din), .I_BUS_WEA(bus_wea), .I_BUS_EN(bus_en),
        .I_BUS_ADDR(bus_addr), .O_BUS_DOUT(bus_dout),
        .I_DMEM_DOUT(m_dout), .I_DMEM_RDY(m_rdy), .O_DMEM_DIN(m_din), .O_DMEM_WEA(m_wea),
        .O_DMEM_EN(m_en), .O_DMEM_ADDR(m_addr),
        .O_IO_PORT0_DIN(io0_din), .O_IO_PORT0_WEA(io0_wea), .O_IO_PORT0_EN(io0_en),
        .O_IO_PORT0_ADDR(io0_addr), .I_IO_PORT0_DOUT(io0_dout),
        .O_IO_PORT1_DIN(io1_din), .O_IO_PORT1_WEA(io1_wea), .O_IO_PORT1_EN(io1_en),
        .O_IO_PORT1_ADDR(io1_addr), .I_IO_PORT1_DOUT(io1_dout),
        .O_FLASH_CLOSE(close_pages)
    );

    // ---------------- flash emulator (DMA port only; AHB port idle) ----------------
    reg         use_model = 0;               // 0: flash_emu, 1: random-ready model
    wire [31:0] f_dout, f_hrdata;
    wire        f_rdy, f_hready, f_hresp;
    flash_emu #(.TR_CYCLES(TR)) u_flash (
        .clk(clk), .rst(rst),
        .HSEL(1'b0), .HREADY(1'b1), .HWRITE(1'b0), .HADDR(32'h0), .HWDATA(32'h0),
        .HTRANS(2'b00), .HSIZE(3'b010), .HREADYOUT(f_hready), .HRESP(f_hresp), .HRDATA(f_hrdata),
        .dma_en(m_en & ~use_model), .dma_wbe(m_wea), .dma_addr(m_addr), .dma_din(m_din),
        .dma_dout(f_dout), .dma_rdy(f_rdy), .close_pages(close_pages)
    );

    // ---------------- random-ready memory model (I4 rules) ----------------
    reg  [31:0] rm_mem [0:255];
    reg  [31:0] rm_q = 0;
    reg         rm_rdy = 1;
    integer     rm_seed = 7;
    always @(negedge clk) rm_rdy <= ($random(rm_seed) & 3) != 0;     // ~25 % not ready
    always @(posedge clk) if (use_model && m_en && rm_rdy) begin
        if (|m_wea) rm_mem[m_addr[7:0]] <= m_din;
        else        rm_q <= rm_mem[m_addr[7:0]];
    end
    assign m_rdy  = use_model ? rm_rdy : f_rdy;
    assign m_dout = use_model ? rm_q   : f_dout;

    // ---------------- IO port models: 64-word synchronous RAMs ----------------
    reg [31:0] io0_mem [0:63];
    reg [31:0] io1_mem [0:63];
    always @(posedge clk) begin
        if (io0_en) begin
            if (|io0_wea) io0_mem[io0_addr[5:0]] <= io0_din;
            else          io0_dout <= io0_mem[io0_addr[5:0]];
        end
        if (io1_en) begin
            if (|io1_wea) io1_mem[io1_addr[5:0]] <= io1_din;
            else          io1_dout <= io1_mem[io1_addr[5:0]];
        end
    end

    // ------------------------------------------------------------------
    localparam [AW-1:0] R_CTRL = `ISP_DMA_REG0 >> 2, R_LEN = `ISP_DMA_LEN >> 2,
                        R_SRC = `ISP_DMA_SRC >> 2,   R_DST = `ISP_DMA_DST >> 2,
                        R_FL  = `ISP_DMA_FLASH_CTRL >> 2;
    localparam [31:0] EN = `ISP_DMA_EN, DIR = `ISP_DMA_DIR, PSEL = `ISP_DMA_PSEL;
    localparam [31:0] FL = `ISP_ADDR_FLASH;
    localparam [31:0] SDST = `ISP_SORTER_DMA_DST;      // 0x8000_0108 -> index 2

    integer errors = 0, i, act_cycles, beats, rdy_low, p0_en_cnt, p1_en_cnt, close_cnt;
    reg [31:0] rd;

    task csr_write(input [AW-1:0] a, input [31:0] d);
        begin
            @(negedge clk); bus_en = 1; bus_wea = 4'hF; bus_addr = a; bus_din = d;
            @(negedge clk); bus_en = 0; bus_wea = 0;
        end
    endtask
    task csr_read(input [AW-1:0] a, output [31:0] d);
        begin
            @(negedge clk); bus_en = 1; bus_wea = 0; bus_addr = a;
            @(negedge clk); bus_en = 0; d = bus_dout;
        end
    endtask
    task wait_done;
        begin
            rd = 1;
            while (rd[0]) csr_read(R_CTRL, rd);
        end
    endtask
    task check(input cond, input [8*64-1:0] msg);
        begin
            if (!cond) begin $display("FAIL %0s", msg); errors = errors + 1; end
        end
    endtask

    always @(posedge clk) begin
        if (active) act_cycles = act_cycles + 1;
        if ((m_en & |m_wea & m_rdy) | (io0_en & |io0_wea) | (io1_en & |io1_wea)) beats = beats + 1;
        if (m_en & ~m_rdy) rdy_low = rdy_low + 1;
        if (io0_en) p0_en_cnt = p0_en_cnt + 1;
        if (io1_en) p1_en_cnt = p1_en_cnt + 1;
        if (close_pages) close_cnt = close_cnt + 1;
    end

    task clr_counts;
        begin act_cycles = 0; beats = 0; rdy_low = 0; p0_en_cnt = 0; p1_en_cnt = 0; close_cnt = 0; end
    endtask

    initial begin
        for (i = 0; i < 64; i = i + 1) begin io0_mem[i] = 32'hBBBB_0000 + i; io1_mem[i] = 32'hCCCC_0000 + i; end
        for (i = 0; i < 4096; i = i + 1) u_flash.mem[i] = 32'hDEAD_0000 + i;
        for (i = 0; i < 256; i = i + 1) rm_mem[i] = 32'h5A5A_0000 + i;
        repeat (3) @(negedge clk); rst = 0;

        // ---------- CSR read-back, reset values ----------
        csr_read(R_CTRL, rd); check(rd === 0, "CTRL after reset");
        csr_write(R_LEN, 16); csr_write(R_SRC, FL + 32'h40); csr_write(R_DST, SDST);
        csr_read(R_LEN, rd); check(rd === 16, "LEN readback");
        csr_read(R_SRC, rd); check(rd === FL + 32'h40, "SRC readback");
        csr_read(R_DST, rd); check(rd === SDST, "DST readback");
        csr_read(R_FL, rd);  check(rd === 0, "FLASH_CTRL reads 0");

        // ---------- T1: flash[0x10..0x1F] -> sorter regs 2..17 (DIR 0, PSEL 0), new page ----------
        clr_counts;
        csr_write(R_CTRL, EN);
        csr_read(R_CTRL, rd); check(rd === 32'h1, "BUSY right after EN");
        wait_done;
        for (i = 0; i < 16; i = i + 1)
            check(io0_mem[2 + i] === 32'hDEAD_0010 + i, "T1 data at io0[2+i]");
        check(io0_mem[1] === 32'hBBBB_0001 && io0_mem[18] === 32'hBBBB_0012, "T1 outside window");
        check(rdy_low == TR, "T1 tR: rdy low exactly TR_CYCLES");
        check(act_cycles == TR + 17, "T1 BUSY = TR + LEN + 1");
        check(beats == 16 && p1_en_cnt == 0, "T1 beats / PSEL=0 keeps port1 quiet");
        $display("T1 flash->IO0 new page : busy %0d cycles (TR %0d + 17), rdy low %0d", act_cycles, TR, rdy_low);

        // ---------- T2: same page again -> no tR, 1 word / clock ----------
        clr_counts;
        csr_write(R_SRC, FL + 32'h100); csr_write(R_DST, SDST); csr_write(R_LEN, 16);
        csr_write(R_CTRL, EN);
        wait_done;
        for (i = 0; i < 16; i = i + 1)
            check(io0_mem[2 + i] === 32'hDEAD_0040 + i, "T2 data");
        check(rdy_low == 0 && act_cycles == 17, "T2 open page: no wait, LEN+1 cycles");
        $display("T2 flash->IO0 open page: busy %0d cycles, rdy low %0d", act_cycles, rdy_low);

        // ---------- T3: IO0 -> flash (DIR 1) ----------
        for (i = 0; i < 16; i = i + 1) io0_mem[2 + i] = 32'hCAFE_0000 + 3 * i;
        clr_counts;
        csr_write(R_SRC, FL + 32'h800); csr_write(R_DST, SDST); csr_write(R_LEN, 16);
        csr_write(R_CTRL, EN | DIR);
        wait_done;
        for (i = 0; i < 16; i = i + 1)
            check(u_flash.mem[32'h200 + i] === 32'hCAFE_0000 + 3 * i, "T3 flash data");
        check(u_flash.mem[32'h1FF] === 32'hDEAD_01FF && u_flash.mem[32'h210] === 32'hDEAD_0210, "T3 outside window");
        check(act_cycles == 17, "T3 DIR 1 busy LEN+1");
        csr_read(R_CTRL, rd); check(rd === DIR, "T3 CTRL after done = DIR");
        $display("T3 IO0->flash          : busy %0d cycles", act_cycles);

        // ---------- T4: FLASH_CTRL.CLOSE_PAGES -> tR again ----------
        clr_counts;
        csr_write(R_FL, `ISP_DMA_CLOSE_PAGES);
        check(close_cnt == 1, "T4 one close pulse");
        csr_write(R_SRC, FL + 32'h10); csr_write(R_LEN, 4);
        csr_write(R_CTRL, EN);
        wait_done;
        check(rdy_low == TR, "T4 tR again after CLOSE_PAGES");
        $display("T4 close_pages -> tR    : rdy low %0d", rdy_low);

        // ---------- T5: PSEL = 1 -> IO_PORT1 (accel stream), port0 quiet ----------
        clr_counts;
        csr_write(R_SRC, FL + 32'h1000);            // page 1 (byte 0x1000): new page
        csr_write(R_DST, 0); csr_write(R_LEN, 32);
        csr_write(R_CTRL, EN | PSEL);
        csr_read(R_CTRL, rd); check(rd === (PSEL | EN), "T5 REG0 = PSEL|BUSY");
        // CLOSE_PAGES while busy is ignored
        csr_write(R_FL, `ISP_DMA_CLOSE_PAGES);
        wait_done;
        for (i = 0; i < 32; i = i + 1)
            check(io1_mem[i] === 32'hDEAD_0400 + i, "T5 io1 data");
        check(p0_en_cnt == 0, "T5 PSEL=1 keeps port0 EN = 0");
        check(close_cnt == 0, "T5 CLOSE_PAGES ignored while busy");
        check(rdy_low == TR && act_cycles == TR + 33, "T5 timing");
        $display("T5 flash->IO1 (PSEL=1) : busy %0d cycles, port0 EN %0d", act_cycles, p0_en_cnt);

        // ---------- T6: LEN = 0 ----------
        clr_counts;
        csr_write(R_LEN, 0); csr_write(R_CTRL, EN);
        wait_done;
        check(beats == 0, "T6 LEN=0 moved data");

        // ---------- T7: CSR writes ignored while busy ----------
        csr_write(R_FL, `ISP_DMA_CLOSE_PAGES);
        csr_write(R_SRC, FL + 32'h40); csr_write(R_DST, SDST); csr_write(R_LEN, 16);
        csr_write(R_CTRL, EN);
        csr_write(R_LEN, 3); csr_write(R_SRC, 0); csr_write(R_CTRL, EN | DIR | PSEL);
        wait_done;
        csr_read(R_LEN, rd); check(rd === 16, "T7 LEN changed while busy");
        csr_read(R_SRC, rd); check(rd === FL + 32'h40, "T7 SRC changed while busy");
        csr_read(R_CTRL, rd); check(rd === 0, "T7 CTRL changed while busy");

        // ---------- T8: random rdy model, both directions ----------
        use_model = 1;
        csr_write(R_SRC, 32'h0000_0080);           // model word 0x20
        csr_write(R_DST, 0); csr_write(R_LEN, 40);
        clr_counts;
        csr_write(R_CTRL, EN | PSEL);               // model -> IO1
        wait_done;
        for (i = 0; i < 40; i = i + 1)
            check(io1_mem[i] === 32'h5A5A_0020 + i, "T8 random rdy DIR 0 data");
        check(rdy_low > 0, "T8 model really stalled");
        $display("T8 random rdy DIR 0    : busy %0d cycles, rdy low %0d", act_cycles, rdy_low);
        for (i = 0; i < 40; i = i + 1) io0_mem[i] = 32'h7700_0000 + 5 * i;
        clr_counts;
        csr_write(R_SRC, 32'h0000_0200);           // model word 0x80
        csr_write(R_CTRL, EN | DIR);                // IO0 -> model (PSEL=1,DIR=1 is undefined, I3)
        wait_done;
        for (i = 0; i < 40; i = i + 1)
            check(rm_mem[8'h80 + i] === 32'h7700_0000 + 5 * i, "T8 random rdy DIR 1 data");
        check(rm_mem[8'h7F] === 32'h5A5A_007F && rm_mem[8'hA8] === 32'h5A5A_00A8, "T8 outside window");
        $display("T8 random rdy DIR 1    : busy %0d cycles, rdy low %0d", act_cycles, rdy_low);
        use_model = 0;

        if (errors == 0) $display("ALL DMAC TESTS PASSED");
        else             $display("DMAC TESTS FAILED: %0d errors", errors);
        $finish;
    end

    initial begin
        #4_000_000; $display("TIMEOUT"); $finish;
    end
endmodule
