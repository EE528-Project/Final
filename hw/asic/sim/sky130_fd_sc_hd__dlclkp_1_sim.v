// X103: behavioural model of the sky130 HD integrated clock gate (liberty statetable of sky130_fd_sc_hd__dlclkp_1):
// the latch is transparent while CLK is low and holds GATE while CLK is high; GCLK = CLK & latch.
`timescale 1ns/1ps
module sky130_fd_sc_hd__dlclkp_1 (input CLK, input GATE, output GCLK);
    reg m = 1'b0;
    always @(*) if (!CLK) m = GATE;
    assign GCLK = CLK & m;
endmodule
