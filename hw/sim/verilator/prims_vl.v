// Simple 2-state models of the Xilinx 7-series primitives used by RISCV_TOP_netlist*.v (simulation only).
// 2-state, cycle-accurate; written for Verilator (also fine for iverilog).
module VCC(output P); assign P = 1'b1; endmodule
module GND(output G); assign G = 1'b0; endmodule
module IBUF(output O, input I); assign O = I; endmodule
module OBUF(output O, input I); assign O = I; endmodule
module BUFG(output O, input I); assign O = I; endmodule

module LUT1(output O, input I0);
  parameter [1:0] INIT = 0;  assign O = INIT[I0];
endmodule
module LUT2(output O, input I0, I1);
  parameter [3:0] INIT = 0;  assign O = INIT[{I1, I0}];
endmodule
module LUT3(output O, input I0, I1, I2);
  parameter [7:0] INIT = 0;  assign O = INIT[{I2, I1, I0}];
endmodule
module LUT4(output O, input I0, I1, I2, I3);
  parameter [15:0] INIT = 0; assign O = INIT[{I3, I2, I1, I0}];
endmodule
module LUT5(output O, input I0, I1, I2, I3, I4);
  parameter [31:0] INIT = 0; assign O = INIT[{I4, I3, I2, I1, I0}];
endmodule
module LUT6(output O, input I0, I1, I2, I3, I4, I5);
  parameter [63:0] INIT = 0; assign O = INIT[{I5, I4, I3, I2, I1, I0}];
endmodule

module FDRE(output reg Q, input C, CE, D, R);
  parameter [0:0] INIT = 1'b0;
  initial Q = INIT;
  always @(posedge C)
    if (R) Q <= 1'b0;
    else if (CE) Q <= D;
endmodule

module CARRY4(output [3:0] CO, output [3:0] O, input CI, input CYINIT, input [3:0] DI, input [3:0] S);
  wire c0 = CI | CYINIT;
  assign CO[0] = S[0] ? c0    : DI[0];
  assign CO[1] = S[1] ? CO[0] : DI[1];
  assign CO[2] = S[2] ? CO[1] : DI[2];
  assign CO[3] = S[3] ? CO[2] : DI[3];
  assign O = S ^ {CO[2:0], c0};
endmodule

module SRL16E(output Q, input A0, A1, A2, A3, CE, CLK, D);
  parameter [15:0] INIT = 16'h0000;
  reg [15:0] r;
  initial r = INIT;
  assign Q = r[{A3, A2, A1, A0}];
  always @(posedge CLK) if (CE) r <= {r[14:0], D};
endmodule
