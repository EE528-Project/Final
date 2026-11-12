// POSITIVE EDGE-TRIGGERED FLIPFLOP (RST, WE)
module DFF #(parameter BITWIDTH = 1) (
  input  wire                   CLK,
  input  wire                   RST,
  input  wire                   EN,
  input  wire [BITWIDTH-1 : 0]  D,
  output reg  [BITWIDTH-1 : 0]  Q
);

  always @ (posedge CLK)
  begin
    if (RST)      Q <= {BITWIDTH{1'b0}};
    else if (EN)  Q <= D;
  end

endmodule
