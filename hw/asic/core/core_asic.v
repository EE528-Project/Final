// X105 (ASIC only): the SoC's RV32IM core for the same-node baseline.
//   core logic   : RISCV_TOP_netlist_ce (flattened to plain logic by hw/sim/verilator/build.sh -> core_ce_flat.v;
//                  the float multiplier's 4 DSPs stubbed, as in the Verilator flow, since the firmware never uses them)
//   register file: REG_FILE 32 x 32 flops, write gated by CE, x0 reads 0 (as in RVCORE_TOP)
//   custom float register file (CRF): read as 0 (the firmware never uses it; its logic is removed in synthesis)
// RVCORE_TOP instantiates this module instead of core + rf + crf when ISP_ASIC_CORE is defined.
module core_asic (
    input  wire        CLK,
    input  wire        RSTn,
    input  wire        CE,
    output wire        I_MEM_CSN,
    input  wire [31:0] I_MEM_DOUT,
    output wire [31:0] I_MEM_ADDR,
    output wire        D_MEM_CSN,
    input  wire [31:0] D_MEM_DOUT,
    output wire [31:0] D_MEM_DI,
    output wire [31:0] D_MEM_ADDR,
    output wire        D_MEM_WEN,
    output wire [3:0]  D_MEM_BE
);
    wire        RF_WE;
    wire [4:0]  RF_RA1, RF_RA2, RF_WA;
    wire [31:0] RF_WD, RF_RD1, RF_RD2, rd1_temp, rd2_temp;
    wire        CRF_WE;
    wire [4:0]  CRF_RA1, CRF_RA2, CRF_WA;
    wire [31:0] CRF_WD;

    RISCV_TOP_netlist_ce u_core (
        .CLK(CLK), .RSTn(RSTn), .CE(CE),
        .I_MEM_CSN(I_MEM_CSN), .I_MEM_DOUT(I_MEM_DOUT), .I_MEM_ADDR(I_MEM_ADDR),
        .D_MEM_CSN(D_MEM_CSN), .D_MEM_DOUT(D_MEM_DOUT), .D_MEM_DI(D_MEM_DI), .D_MEM_ADDR(D_MEM_ADDR),
        .D_MEM_WEN(D_MEM_WEN), .D_MEM_BE(D_MEM_BE),
        .RF_WE(RF_WE), .RF_RA1(RF_RA1), .RF_RA2(RF_RA2), .RF_WA(RF_WA),
        .RF_RD1(RF_RD1), .RF_RD2(RF_RD2), .RF_WD(RF_WD),
        .CRF_WE(CRF_WE), .CRF_RA1(CRF_RA1), .CRF_RA2(CRF_RA2), .CRF_WA(CRF_WA),
        .CRF_RD1(32'd0), .CRF_RD2(32'd0), .CRF_WD(CRF_WD));

    REG_FILE #(.DWIDTH(32), .MDEPTH(32), .AWIDTH(5)) rf (
        .CLK(CLK), .WE(RF_WE & CE), .RST(~RSTn),
        .RA1(RF_RA1), .RA2(RF_RA2), .WA(RF_WA), .WD(RF_WD), .RD1(rd1_temp), .RD2(rd2_temp));
    assign RF_RD1 = (RF_RA1 == 5'b0) ? 32'b0 : rd1_temp;
    assign RF_RD2 = (RF_RA2 == 5'b0) ? 32'b0 : rd2_temp;
endmodule
