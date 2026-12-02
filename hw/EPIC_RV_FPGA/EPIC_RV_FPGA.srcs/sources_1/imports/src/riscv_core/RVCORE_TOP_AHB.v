/*
  Author: Jung Gyu Min.
  Affiliation: EPIC Lab
  Description: SoC-level Top module, instancing RISCV_TOP, Memories, Bus, peripherals.

  [P4] Team 16 final project (In-Storage Detection SoC). Changes from P03:
    * M8 DMEM removed (ENABLE_M8 = 0): unmapped addresses go to M0 (HREADYOUT 1, HRDATA 0)
    * M2 = ISP accelerator CSR  (isp_accel, ADDR_ACCEL, WIDTH_M2)      SPEC I2
    * M9 = flash emulator AHB   (flash_emu, ADDR_FLASH, WIDTH_M9)      SPEC I6
    * DMAC: AWIDTH 16, memory port = flash DMA port (I4, rdy),
            IO_PORT0 = sorter (register index [5:0]), IO_PORT1 = accel stream (I5),
            FLASH_CTRL -> flash close_pages (I3)
    * AHB wait-state support (T4.1): the P03 core has no stall input and the
      master bridge ignored HREADY, so a slave with HREADYOUT = 0 did NOT stop
      the core (it kept running and read garbage).  core_ce = HREADY now
      freezes everything that holds core pipeline state for that clock:
        - every flop of the core (RISCV_TOP_netlist_ce, port CE)
        - the register files (write enable)
        - the instruction fetch path (main memory port 1, BIOS port A, FF_IMEM)
        - the master bridge HWDATA register
      so a wait state looks to the core exactly like a missing clock edge.
    * MEM_HEX: optional main memory image for simulation ("" = all zero, FPGA)
*/
`include "isp_defs.vh"

module RVCORE_TOP #(
    parameter CPU_CLOCK_FREQ = 50_000_000,
    parameter RESET_PC = 32'h4000_0000,
    parameter BAUD_RATE = 115200,
    parameter AWIDTH = 10,
    parameter MEM_HEX = "",                     // [P4] simulation only
    parameter CORE_STALL = 1,                   // [P4] 1: core waits while HREADY = 0
    parameter TR_CYCLES = `ISP_TR_CYCLES        // [P4] flash page-open latency
)(
    input wire clk,
    input wire rst,
    input wire TEST_BIOS,
    input wire FPGA_SERIAL_RX,
    output wire FPGA_SERIAL_TX
);
    //-----------------------------------------------------------------------------
    // Local Parameters
    //-----------------------------------------------------------------------------
    localparam BASEADDR_MEM            = `ISP_ADDR_MEM;      // 0x1000_0000
    localparam BASEADDR_BIOS           = 32'h4000_0000;
    localparam BASEADDR_CLK_COUNTER    = `ISP_ADDR_CNT;      // 0x8000_0010
    localparam BASEADDR_UART           = `ISP_ADDR_UART;     // 0x8000_0000
    localparam BASEADDR_BITONIC        = `ISP_ADDR_SORTER;   // 0x8000_0100
    localparam BASEADDR_DMA            = `ISP_ADDR_DMA;      // 0x8000_0200  [P03] DMA CSR
    localparam BASEADDR_ACCEL          = `ISP_ADDR_ACCEL;    // 0x8000_0300  [P4]  accel CSR (M2)
    localparam BASEADDR_FLASH          = `ISP_ADDR_FLASH;    // 0x2000_0000  [P4]  flash     (M9)
    localparam DMA_AW                  = `ISP_FLASH_WORD_AW; // [P4] DMAC AWIDTH 16

    wire [31:0] imem_doutb;
    wire [31:0] IMEM_ADDR;
    wire [31:0] IMEM_DOUT;
    wire [31:0] imem_addr_Q;

    wire [31:0] bios_douta;

    wire RF_WE;
    wire [4:0] RF_RA1, RF_RA2, RF_WA;
    wire [31:0] RF_WD;
    wire [31:0] RF_RD1, RF_RD2;

    wire CRF_WE;
    wire [4:0] CRF_RA1, CRF_RA2, CRF_WA;
    wire [31:0] CRF_WD;
    wire [31:0] CRF_RD1, CRF_RD2;

    wire [31:0] rd1_temp, rd2_temp;
    wire [31:0] crd1_temp, crd2_temp;


    wire [31:0] DMEM_DIN;
    wire [3:0] DMEM_WEA;
    wire DMEM_EN;
    wire [31:0] DMEM_ADDR;
    wire [31:0] DMEM_DOUT;

    //MEM PORT 0
    wire [31:0] PORT0_DIN;
    wire [3:0] PORT0_WEA;
    wire PORT0_EN;
    wire [AWIDTH-3:0] PORT0_ADDR;
    wire [31:0] PORT0_DOUT;

    //MEM PORT 2
    wire [31:0] PORT2_DIN;
    wire [3:0] PORT2_WEA;
    wire PORT2_EN;
    wire [AWIDTH-3:0] PORT2_ADDR;
    wire [31:0] PORT2_DOUT;


    // AHB wires
    // Core AHB
    wire [31:0]      DMEM_HADDR;
    wire             DMEM_HWRITE;
    wire [31:0]      DMEM_HWDATA;
    wire [1:0]       DMEM_HTRANS;
    wire [2:0]       DMEM_HSIZE;
    wire [31:0]      DMEM_HRDATA;
    wire             DMEM_HREADY;
    wire             DMEM_HRESP;

    // MEM PORT 0 (M1, main memory)
    wire             PORT0_HSEL;
    wire             PORT0_HREADYOUT;
    wire [31:0]      PORT0_HRDATA;
    wire             PORT0_HRESP;
    // MEM PORT 2 (M3, BIOS)
    wire             PORT2_HSEL;
    wire             PORT2_HREADYOUT;
    wire [31:0]      PORT2_HRDATA;
    wire             PORT2_HRESP;

    // MEM PORT 3 (M4, counter)
    wire            PORT3_HSEL;
    wire            PORT3_HREADYOUT;
    wire [31:0]     PORT3_HRDATA;
    wire            PORT3_HRESP;

    // MEM PORT 4 (M5, UART)
    wire            PORT4_HSEL;
    wire            PORT4_HREADYOUT;
    wire [31:0]     PORT4_HRDATA;
    wire            PORT4_HRESP;

    // MEM PORT 5 (M6, sorter)
    wire            PORT5_HSEL;
    wire            PORT5_HREADYOUT;
    wire [31:0]     PORT5_HRDATA;
    wire            PORT5_HRESP;

    // [P03] MEM PORT 6 : DMA controller CSR (M7)
    wire            PORT6_HSEL;
    wire            PORT6_HREADYOUT;
    wire [31:0]     PORT6_HRDATA;
    wire            PORT6_HRESP;
    wire [31:0]     PORT6_DIN;
    wire [3:0]      PORT6_WEA;
    wire            PORT6_EN;
    wire [5:0]      PORT6_ADDR;      // word index inside 0x8000_0200 ~ 0x8000_02FF
    wire [31:0]     PORT6_DOUT;

    // [P4] M2 : ISP accelerator CSR
    wire            ACCEL_HSEL;
    wire            ACCEL_HREADYOUT;
    wire [31:0]     ACCEL_HRDATA;
    wire            ACCEL_HRESP;

    // [P4] M9 : flash emulator AHB port
    wire            FLASH_HSEL;
    wire            FLASH_HREADYOUT;
    wire [31:0]     FLASH_HRDATA;
    wire            FLASH_HRESP;

    // DMA direct ports
    wire              DMA_ACTIVE;
    //   DMA <-> flash DMA port (I4)
    wire [31:0]       FL_DMA_DOUT;     // flash -> DMA
    wire              FL_DMA_RDY;
    wire [31:0]       FL_DMA_DIN;      // DMA   -> flash
    wire [3:0]        FL_DMA_WBE;
    wire              FL_DMA_EN;
    wire [DMA_AW-1:0] FL_DMA_ADDR;     // flash word address
    wire              FL_CLOSE_PAGES;  // FLASH_CTRL.CLOSE_PAGES pulse
    //   DMA <-> bitonic sorter (IO_PORT0)
    wire [31:0]       DMA_SORT_DIN;    // DMA    -> sorter (input registers)
    wire [3:0]        DMA_SORT_WEA;
    wire              DMA_SORT_EN;
    wire [DMA_AW-1:0] DMA_SORT_ADDR;   // only [5:0] is used (register word index)
    wire [31:0]       DMA_SORT_DOUT;   // sorter -> DMA    (sorted outputs)
    //   DMA -> ISP accelerator stream (IO_PORT1, I5)
    wire [31:0]       DMA_ACC_DIN;
    wire [3:0]        DMA_ACC_WEA;
    wire              DMA_ACC_EN;
    wire [DMA_AW-1:0] DMA_ACC_ADDR;    // ignored by the accelerator
    wire [31:0]       DMA_ACC_DOUT;    // always 0

    wire [31:0] bios_douta_syn,bios_douta_tb;
    wire [31:0] PORT2_DOUT_syn,PORT2_DOUT_tb;

    // [P4] core clock enable = bus HREADY (AHB wait states stop the core)
    wire core_ce = (CORE_STALL != 0) ? DMEM_HREADY : 1'b1;


////////////////FIVE STAGE CORE


    wire    [3:0]   D_MEM_BE;
    wire            D_MEM_CSN;
	wire            D_MEM_WEN;

`ifdef ISP_ASIC_CORE
    // [X105] ASIC baseline: core logic + integer register file in one block (hw/asic/core/core_asic.v)
    core_asic riscv_top1 (
        .CLK(clk), .RSTn(~rst), .CE(core_ce),
        .I_MEM_CSN(), .I_MEM_DOUT(IMEM_DOUT), .I_MEM_ADDR(IMEM_ADDR),
        .D_MEM_CSN(D_MEM_CSN), .D_MEM_DOUT(DMEM_DOUT), .D_MEM_DI(DMEM_DIN), .D_MEM_ADDR(DMEM_ADDR),
        .D_MEM_WEN(D_MEM_WEN), .D_MEM_BE(D_MEM_BE));
`else
    RISCV_TOP_netlist_ce
     riscv_top1 (
		//General Signals
		.CLK          (clk),
		.RSTn         (~rst),
		.CE           (core_ce),        // [P4]
		//I-Memory Signals
		.I_MEM_CSN    (),
		.I_MEM_DOUT   (IMEM_DOUT),
		.I_MEM_ADDR   (IMEM_ADDR),
		//D-Memory Signals
		.D_MEM_CSN    (D_MEM_CSN),
		.D_MEM_DOUT     (DMEM_DOUT),
		.D_MEM_DI   (DMEM_DIN),
		.D_MEM_ADDR   (DMEM_ADDR),
		.D_MEM_WEN    (D_MEM_WEN),
		.D_MEM_BE     (D_MEM_BE),
		//RegFile Signals
		.RF_WE        (RF_WE),
		.RF_RA1       (RF_RA1),
		.RF_RA2       (RF_RA2),
		.RF_WA       (RF_WA),
		.RF_RD1       (RF_RD1),
		.RF_RD2       (RF_RD2),
		.RF_WD       (RF_WD),
        //RegFile Signals
		.CRF_WE        (CRF_WE),
		.CRF_RA1       (CRF_RA1),
		.CRF_RA2       (CRF_RA2),
		.CRF_WA       (CRF_WA),
		.CRF_RD1       (CRF_RD1),
		.CRF_RD2       (CRF_RD2),
		.CRF_WD       (CRF_WD)
	);
`endif


    assign DMEM_EN = ~D_MEM_CSN;
    assign DMEM_WEA[3] = D_MEM_BE[3] & ~D_MEM_WEN;
    assign DMEM_WEA[2] = D_MEM_BE[2] & ~D_MEM_WEN;
    assign DMEM_WEA[1] = D_MEM_BE[1] & ~D_MEM_WEN;
    assign DMEM_WEA[0] = D_MEM_BE[0] & ~D_MEM_WEN;

///////////////////////////////////////

    AHB_master_wrapper AHB_Master_Bridge(
        .clk(clk),
        .reset(rst),
        // AHB BUS
        .HADDR(DMEM_HADDR),
        .HWRITE(DMEM_HWRITE),
        .HWDATA(DMEM_HWDATA),
        .HTRANS(DMEM_HTRANS),
        .HSIZE(DMEM_HSIZE),
        .HREADY(core_ce),               // [P4] HWDATA held during wait states
        .HRESP(DMEM_HRESP),
        .HRDATA(DMEM_HRDATA),
        // Core
        .CORE_DIN(DMEM_DIN),
        .CORE_WEA(DMEM_WEA),
        .CORE_ADDR(DMEM_ADDR),
        .CORE_EN(DMEM_EN),
        .CORE_DOUT(DMEM_DOUT)
    );

    execution_tb_ahb_interconnect #(
    .DWIDTH               (32),
    .BASE_M1              (BASEADDR_MEM),
    .WIDTH_M1             (28),
    .ENABLE_M1            (1),

    // [P4] ISP accelerator CSR
    .BASE_M2              (BASEADDR_ACCEL),
    .WIDTH_M2             (`ISP_WIDTH_M2),     // 2^8 = 256B -> 0x8000_0300~0x8000_03FF
    .ENABLE_M2            (1),

    .BASE_M3              (BASEADDR_BIOS),
    .WIDTH_M3             (28),
    .ENABLE_M3            (1),

    .BASE_M4              (BASEADDR_CLK_COUNTER),
    .WIDTH_M4             (4),
    .ENABLE_M4            (1),

    .BASE_M5   (BASEADDR_UART),
    .WIDTH_M5  (4),              // 2^4 = 16B → 0x8000_0000~0x8000_000F
    .ENABLE_M5 (1),

    .BASE_M6   (BASEADDR_BITONIC),
    .WIDTH_M6  (8),              // 2^8 = 256B → 0x8000_0100~0x8000_01FF
    .ENABLE_M6 (1),

    // [P03] DMA controller CSR
    .BASE_M7   (BASEADDR_DMA),
    .WIDTH_M7  (8),              // 2^8 = 256B → 0x8000_0200~0x8000_02FF
    .ENABLE_M7 (1),

    // [P4] DMEM removed. HSELM8 was the "nothing else selected" slave in P03;
    //      with ENABLE_M8 = 0 unmapped addresses go to M0 (default slave).
    .ENABLE_M8 (0),

    // [P4] flash emulator AHB port
    .BASE_M9   (BASEADDR_FLASH),
    .WIDTH_M9  (`ISP_WIDTH_M9),  // 2^18 = 256KB → 0x2000_0000~0x2003_FFFF
    .ENABLE_M9 (1)

  ) u_ahb_interconnect (
    // Outputs
    .HREADYS              (DMEM_HREADY),
    .HRESPS               (DMEM_HRESP),
    .HRDATAS              (DMEM_HRDATA),
    .HSELM0               (),
    .HSELM1               (PORT0_HSEL),
    .HSELM2               (ACCEL_HSEL),     // [P4]
    .HSELM3               (PORT2_HSEL),
    .HSELM4               (PORT3_HSEL),
    .HSELM5               (PORT4_HSEL),
    .HSELM6               (PORT5_HSEL),
    .HSELM7               (PORT6_HSEL),     // [P03] DMA CSR
    .HSELM8               (),               // [P4] DMEM removed
    .HSELM9               (FLASH_HSEL),     // [P4]
    // Inputs
    .HCLK                 (clk),
    .HRESETn              (~rst),
    .HADDRS               (DMEM_HADDR),
    .HRDATAM0             (32'h0),
    .HRDATAM1             (PORT0_HRDATA),
    .HRDATAM2             (ACCEL_HRDATA),   // [P4] (was 0)
    .HRDATAM3             (PORT2_HRDATA),
    .HRDATAM4             (PORT3_HRDATA),
    .HRDATAM5             (PORT4_HRDATA),
    .HRDATAM6             (PORT5_HRDATA),
    .HRDATAM7             (PORT6_HRDATA),   // [P03]
    .HRDATAM8             (32'h0),          // [P4] DMEM removed
    .HRDATAM9             (FLASH_HRDATA),   // [P4] (was 0)
    .HREADYOUTM0          (1'b1),
    .HREADYOUTM1          (PORT0_HREADYOUT),
    .HREADYOUTM2          (ACCEL_HREADYOUT),// [P4] (was 1'b0: would hang the bus)
    .HREADYOUTM3          (PORT2_HREADYOUT),
    .HREADYOUTM4          (PORT3_HREADYOUT),
    .HREADYOUTM5          (PORT4_HREADYOUT),
    .HREADYOUTM6          (PORT5_HREADYOUT),
    .HREADYOUTM7          (PORT6_HREADYOUT),// [P03]
    .HREADYOUTM8          (1'b1),           // [P4] DMEM removed (never selected)
    .HREADYOUTM9          (FLASH_HREADYOUT),// [P4] (was 1'b0: would hang the bus)
    .HRESPM0              (1'b0),
    .HRESPM1              (PORT0_HRESP),
    .HRESPM2              (ACCEL_HRESP),    // [P4]
    .HRESPM3              (PORT2_HRESP),
    .HRESPM4              (PORT3_HRESP),
    .HRESPM5              (PORT4_HRESP),
    .HRESPM6              (PORT5_HRESP),
    .HRESPM7              (PORT6_HRESP),    // [P03]
    .HRESPM8              (1'b0),           // [P4] DMEM removed
    .HRESPM9              (FLASH_HRESP)     // [P4]
 );


    // AHB slave wrappers
    AHB_slave_wrapper #(
        .AWIDTH(AWIDTH),
        .pending_cycle(0)
    ) PORT0_AHB_slave_bridge(
        .clk(clk),
        .reset(rst),
        // AHB
        .HSEL(PORT0_HSEL),
        .HREADY(DMEM_HREADY),
        .HADDR(DMEM_HADDR),
        .HWRITE(DMEM_HWRITE),
        .HWDATA(DMEM_HWDATA),
        .HSIZE(DMEM_HSIZE),
        .HREADYOUT(PORT0_HREADYOUT),
        .HRESP(PORT0_HRESP),
        .HRDATA(PORT0_HRDATA),
        // MMIO
        .MMIO_DIN(PORT0_DIN),
        .MMIO_WEA(PORT0_WEA),
        .MMIO_ADDR(PORT0_ADDR),
        .MMIO_EN(PORT0_EN),
        .MMIO_DOUT(PORT0_DOUT)
    );


    AHB_slave_wrapper #(
        .AWIDTH(AWIDTH),
        .pending_cycle(0)
    ) PORT2_AHB_slave_bridge(
        .clk(clk),
        .reset(rst),
        // AHB
        .HSEL(PORT2_HSEL),
        .HREADY(DMEM_HREADY),
        .HADDR(DMEM_HADDR),
        .HWRITE(DMEM_HWRITE),
        .HWDATA(DMEM_HWDATA),
        .HSIZE(DMEM_HSIZE),
        .HREADYOUT(PORT2_HREADYOUT),
        .HRESP(PORT2_HRESP),
        .HRDATA(PORT2_HRDATA),
        // MMIO
        .MMIO_DIN(PORT2_DIN),
        .MMIO_WEA(PORT2_WEA),
        .MMIO_ADDR(PORT2_ADDR),
        .MMIO_EN(PORT2_EN),
        .MMIO_DOUT(PORT2_DOUT)
    );


`ifndef ISP_ASIC_CORE   // [X105] in core_asic
    REG_FILE #(
    .DWIDTH(32),
    .MDEPTH(32),
    .AWIDTH(5)
    ) rf (
    .CLK(clk),
    .WE(RF_WE & core_ce),               // [P4] no write while the core waits
	.RST(rst),
    .RA1(RF_RA1),
    .RA2(RF_RA2),
    .WA(RF_WA),
    .WD(RF_WD),
    .RD1(rd1_temp),
    .RD2(rd2_temp)
    );

    assign RF_RD1 = (RF_RA1 == 5'b0) ? 32'b0 : rd1_temp;
    assign RF_RD2 = (RF_RA2 == 5'b0) ? 32'b0 : rd2_temp;


    REG_FILE #(
    .DWIDTH(32),
    .MDEPTH(32),
    .AWIDTH(5)
    ) crf (
    .CLK(clk),
    .WE(CRF_WE & core_ce),              // [P4]
	.RST(rst),
    .RA1(CRF_RA1),
    .RA2(CRF_RA2),
    .WA(CRF_WA),
    .WD(CRF_WD),
    .RD1(crd1_temp),
    .RD2(crd2_temp)
    );

    assign CRF_RD1 = (CRF_RA1 == 5'b0) ? 32'b0 : crd1_temp;
    assign CRF_RD2 = (CRF_RA2 == 5'b0) ? 32'b0 : crd2_temp;
`endif


    SYNC_RAM_DP_WBE #(
        .AWIDTH(AWIDTH-2),
        .DWIDTH(32),
        .MIF_HEX(MEM_HEX)              // [P4] "" on the FPGA (program comes over UART)
    ) mem (
        // dmem
        .q0(PORT0_DOUT),    // output
        .d0(PORT0_DIN),     // input
        .addr0(PORT0_ADDR), // input
        .wbe0(PORT0_WEA),    // input
        .en0(PORT0_EN),

        // imem (read-only)
        .q1(imem_doutb),    // output
        .d1(32'd0),     // input
        .addr1(IMEM_ADDR[AWIDTH-1:2]), // input
        .wbe1(4'b0),    // input
        .en1(core_ce),                  // [P4] fetch register frozen during a wait

        .clk(clk)
    );



    bios_mem_print bios_syn ( //for synth
        //INSTRUCTION PORT (READ ONLY)
        .ena(IMEM_ADDR[30] & core_ce),  // [P4]
        .rst(rst),
        .addra(IMEM_ADDR[12:2]),
        .douta(bios_douta_syn),

        //DATA PORT (READ ONLY)
        .enb(PORT2_EN),
        .addrb(PORT2_ADDR[10:0]),
        .doutb(PORT2_DOUT_syn),

        .clk(clk)
    );


    bios_mem_test bios_tb ( //for TB
        //INSTRUCTION PORT (READ ONLY)
        .ena(IMEM_ADDR[30] & core_ce),  // [P4]
        .rst(rst),
        .addra(IMEM_ADDR[12:2]),
        .douta(bios_douta_tb),

        //DATA PORT (READ ONLY)
        .enb(PORT2_EN),
        .addrb(PORT2_ADDR[10:0]),
        .doutb(PORT2_DOUT_tb),

        .clk(clk)
    );

    assign bios_douta = TEST_BIOS ? bios_douta_tb : bios_douta_syn;
    assign PORT2_DOUT = TEST_BIOS ? PORT2_DOUT_tb : PORT2_DOUT_syn;

	PipeReg #(32) FF_IMEM(.CLK(clk), .RST(1'b0), .EN(core_ce), .D(IMEM_ADDR), .Q(imem_addr_Q));  // [P4] EN
	assign IMEM_DOUT = imem_addr_Q[30] ? bios_douta : imem_doutb ;


    CLK_COUNTER u_counter (
        .clk(clk),
        .reset(rst),
        .HSEL(PORT3_HSEL),
        .HREADY(DMEM_HREADY),
        .HADDR(DMEM_HADDR[11:0]),
        .HWRITE(DMEM_HWRITE),
        .HSIZE(DMEM_HSIZE),
        .HWDATA(DMEM_HWDATA),

        .HREADYOUT(PORT3_HREADYOUT),
        .HRESP(PORT3_HRESP),
        .HRDATA(PORT3_HRDATA)
    );


uart_mmio_wrapper #(
    .CLOCK_FREQ (CPU_CLOCK_FREQ),   // 반드시 명시
    .BAUD_RATE  (BAUD_RATE),        // 반드시 명시
    .AWIDTH     (12)
) u_uart (
    .clk        (clk),
    .reset      (rst),
    .HSEL       (PORT4_HSEL),
    .HREADY     (DMEM_HREADY),
    .HADDR      (DMEM_HADDR[11:0]), // 32비트 전체 아님
    .HTRANS     (DMEM_HTRANS),      // [P4] reads only on real loads
    .HWRITE     (DMEM_HWRITE),
    .HSIZE      (DMEM_HSIZE),
    .HWDATA     (DMEM_HWDATA),

    .HREADYOUT  (PORT4_HREADYOUT),
    .HRESP      (PORT4_HRESP),
    .HRDATA     (PORT4_HRDATA),

    .serial_in  (FPGA_SERIAL_RX),
    .serial_out (FPGA_SERIAL_TX)
);

// [D08] bitonic sorter on M6 / PORT5  (0x8000_0100 ~ 0x8000_01FF)
// [P03] + DMA direct port (I/O PORT0 of the DMA controller)
bitonic_sorter_ahb u_sorter (
    .clk        (clk),
    .reset      (rst),
    .HSEL       (PORT5_HSEL),
    .HREADY     (DMEM_HREADY),
    .HADDR      (DMEM_HADDR[7:0]),   // offset inside the 256-byte window
    .HWRITE     (DMEM_HWRITE),
    .HSIZE      (DMEM_HSIZE),
    .HWDATA     (DMEM_HWDATA),

    .HREADYOUT  (PORT5_HREADYOUT),
    .HRESP      (PORT5_HRESP),
    .HRDATA     (PORT5_HRDATA),

    // DMA port: [P4] register word index (DST 0x8000_0108 -> 2 = REG2 = element 0)
    .I_DMA_EN   (DMA_SORT_EN),
    .I_DMA_WEA  (DMA_SORT_WEA),
    .I_DMA_ADDR (DMA_SORT_ADDR[5:0]),
    .I_DMA_DIN  (DMA_SORT_DIN),
    .O_DMA_DOUT (DMA_SORT_DOUT)
);


// ============================================================================
// DMA controller on M7 / PORT6  (CSR 0x8000_0200 ~ 0x8000_02FF), SPEC I3
//   0x00 REG0 {PSEL, DIR, EN/BUSY}  0x04 LEN  0x08 SRC (byte addr, flash side)
//   0x0C DST (byte addr, peripheral side)    0x10 FLASH_CTRL (CLOSE_PAGES)
// ============================================================================
    AHB_slave_wrapper #(
        .AWIDTH(8),                  // 256-byte window -> MMIO_ADDR = HADDR[7:2]
        .pending_cycle(0)
    ) PORT6_AHB_wrapper(
        .clk(clk),
        .reset(rst),
        // AHB
        .HSEL(PORT6_HSEL),
        .HREADY(DMEM_HREADY),
        .HADDR(DMEM_HADDR),
        .HWRITE(DMEM_HWRITE),
        .HWDATA(DMEM_HWDATA),
        .HSIZE(DMEM_HSIZE),
        .HREADYOUT(PORT6_HREADYOUT),
        .HRESP(PORT6_HRESP),
        .HRDATA(PORT6_HRDATA),
        // MMIO
        .MMIO_DIN(PORT6_DIN),
        .MMIO_WEA(PORT6_WEA),
        .MMIO_ADDR(PORT6_ADDR),
        .MMIO_EN(PORT6_EN),
        .MMIO_DOUT(PORT6_DOUT)
    );

    DMAC #(
        .AWIDTH(DMA_AW)                                 // [P4] 8 -> 16
    ) u_dma (
        .clk            (clk),
        .rst            (rst),
        .O_DMA_ACTIVE   (DMA_ACTIVE),
        // CSR bus (from the AHB slave wrapper)
        .I_BUS_DIN      (PORT6_DIN),
        .I_BUS_WEA      (PORT6_WEA),
        .I_BUS_EN       (PORT6_EN),
        .I_BUS_ADDR     ({{(DMA_AW-6){1'b0}}, PORT6_ADDR}), // [P4] zero-extended word index
        .O_BUS_DOUT     (PORT6_DOUT),
        // memory port = flash DMA port (I4)
        .I_DMEM_DOUT    (FL_DMA_DOUT),
        .I_DMEM_RDY     (FL_DMA_RDY),
        .O_DMEM_DIN     (FL_DMA_DIN),
        .O_DMEM_WEA     (FL_DMA_WBE),
        .O_DMEM_EN      (FL_DMA_EN),
        .O_DMEM_ADDR    (FL_DMA_ADDR),
        // I/O PORT0 : bitonic sorter
        .O_IO_PORT0_DIN (DMA_SORT_DIN),
        .O_IO_PORT0_WEA (DMA_SORT_WEA),
        .O_IO_PORT0_EN  (DMA_SORT_EN),
        .O_IO_PORT0_ADDR(DMA_SORT_ADDR),
        .I_IO_PORT0_DOUT(DMA_SORT_DOUT),
        // I/O PORT1 : ISP accelerator stream (I5)
        .O_IO_PORT1_DIN (DMA_ACC_DIN),
        .O_IO_PORT1_WEA (DMA_ACC_WEA),
        .O_IO_PORT1_EN  (DMA_ACC_EN),
        .O_IO_PORT1_ADDR(DMA_ACC_ADDR),
        .I_IO_PORT1_DOUT(DMA_ACC_DOUT),
        // FLASH_CTRL
        .O_FLASH_CLOSE  (FL_CLOSE_PAGES)
    );


// ============================================================================
// [P4] Flash emulator on M9 (0x2000_0000 ~ 0x2003_FFFF), SPEC I4 / I6, P2 RTL
//   AHB port  : core (WRITE/READ, HOST and SW_ISP page reads, tR via HREADYOUT)
//   DMA port  : DMAC memory port (HW_ISP, P03 sorter test)
// ============================================================================
    flash_emu #(
        .TR_CYCLES(TR_CYCLES)
    ) u_flash (
        .clk        (clk),
        .rst        (rst),
        // AHB slave (I6)
        .HSEL       (FLASH_HSEL),
        .HREADY     (DMEM_HREADY),
        .HWRITE     (DMEM_HWRITE),
        .HADDR      (DMEM_HADDR),
        .HWDATA     (DMEM_HWDATA),
        .HTRANS     (DMEM_HTRANS),
        .HSIZE      (DMEM_HSIZE),
        .HREADYOUT  (FLASH_HREADYOUT),
        .HRESP      (FLASH_HRESP),
        .HRDATA     (FLASH_HRDATA),
        // DMA port (I4)
        .dma_en     (FL_DMA_EN),
        .dma_wbe    (FL_DMA_WBE),
        .dma_addr   (FL_DMA_ADDR),
        .dma_din    (FL_DMA_DIN),
        .dma_dout   (FL_DMA_DOUT),
        .dma_rdy    (FL_DMA_RDY),
        // control
        .close_pages(FL_CLOSE_PAGES)
    );


// ============================================================================
// [P4] ISP accelerator on M2 (CSR 0x8000_0300 ~ 0x8000_03FF), SPEC I2 / I5, P3 RTL
// ============================================================================
    isp_accel u_accel (
        .clk        (clk),
        .rst        (rst),
        // AHB slave (I2)
        .HSEL       (ACCEL_HSEL),
        .HREADY     (DMEM_HREADY),
        .HWRITE     (DMEM_HWRITE),
        .HADDR      (DMEM_HADDR),
        .HWDATA     (DMEM_HWDATA),
        .HTRANS     (DMEM_HTRANS),
        .HSIZE      (DMEM_HSIZE),
        .HREADYOUT  (ACCEL_HREADYOUT),
        .HRESP      (ACCEL_HRESP),
        .HRDATA     (ACCEL_HRDATA),
        // stream from the DMAC IO_PORT1 (I5)
        .s_en       (DMA_ACC_EN),
        .s_wea      (DMA_ACC_WEA),
        .s_addr     (DMA_ACC_ADDR),
        .s_din      (DMA_ACC_DIN),
        .s_dout     (DMA_ACC_DOUT)
    );

endmodule
