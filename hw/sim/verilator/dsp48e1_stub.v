// stub: DSP48E1 only appears in custom_alu/fp32_mult (float multiply), unused by the test programs
module DSP48E1 (
    output [29:0] ACOUT,
    output [17:0] BCOUT,
    output  CARRYCASCOUT,
    output [3:0] CARRYOUT,
    output  MULTSIGNOUT,
    output  OVERFLOW,
    output [47:0] P,
    output  PATTERNBDETECT,
    output  PATTERNDETECT,
    output [47:0] PCOUT,
    output  UNDERFLOW,
    input [29:0] A,
    input [29:0] ACIN,
    input [3:0] ALUMODE,
    input [17:0] B,
    input [17:0] BCIN,
    input [47:0] C,
    input  CARRYCASCIN,
    input  CARRYIN,
    input [2:0] CARRYINSEL,
    input  CEA1,
    input  CEA2,
    input  CEAD,
    input  CEALUMODE,
    input  CEB1,
    input  CEB2,
    input  CEC,
    input  CECARRYIN,
    input  CECTRL,
    input  CED,
    input  CEINMODE,
    input  CEM,
    input  CEP,
    input  CLK,
    input [24:0] D,
    input [4:0] INMODE,
    input  MULTSIGNIN,
    input [6:0] OPMODE,
    input [47:0] PCIN,
    input  RSTA,
    input  RSTALLCARRYIN,
    input  RSTALUMODE,
    input  RSTB,
    input  RSTC,
    input  RSTCTRL,
    input  RSTD,
    input  RSTINMODE,
    input  RSTM,
    input  RSTP
);
    parameter ACASCREG = 0;
    parameter ADREG = 0;
    parameter ALUMODEREG = 0;
    parameter AREG = 0;
    parameter AUTORESET_PATDET = 0;
    parameter A_INPUT = 0;
    parameter BCASCREG = 0;
    parameter BREG = 0;
    parameter B_INPUT = 0;
    parameter CARRYINREG = 0;
    parameter CARRYINSELREG = 0;
    parameter CREG = 0;
    parameter DREG = 0;
    parameter INMODEREG = 0;
    parameter MASK = 0;
    parameter MREG = 0;
    parameter OPMODEREG = 0;
    parameter PATTERN = 0;
    parameter PREG = 0;
    parameter SEL_MASK = 0;
    parameter SEL_PATTERN = 0;
    parameter USE_DPORT = 0;
    parameter USE_MULT = 0;
    parameter USE_PATTERN_DETECT = 0;
    parameter USE_SIMD = 0;
    assign ACOUT = 0;
    assign BCOUT = 0;
    assign CARRYCASCOUT = 0;
    assign CARRYOUT = 0;
    assign MULTSIGNOUT = 0;
    assign OVERFLOW = 0;
    assign P = 0;
    assign PATTERNBDETECT = 0;
    assign PATTERNDETECT = 0;
    assign PCOUT = 0;
    assign UNDERFLOW = 0;
endmodule
