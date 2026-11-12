module CLK_COUNTER(
    input	wire		clk,
	input	wire		reset,
	input	wire		HSEL,
	input	wire		HREADY,
	input	wire	[11:0]	HADDR,
	input	wire		HWRITE,
	input	wire	[2:0]	HSIZE,
	input	wire	[31:0]	HWDATA,

	output	wire		HREADYOUT,
	output	wire		HRESP,
	output	wire	[31:0]	HRDATA
);

	// AHB transaction

	wire	[1:0]	STATE_D, STATE_Q;

	PipeReg #(2) STATE (.CLK(clk), .RST(reset), .EN(1'b1), .D(STATE_D), .Q(STATE_Q));

	wire	[11:0]	ADDR_D, ADDR_Q;
	
	PipeReg #(12) ADDR (.CLK(clk), .RST(reset), .EN(1'b1), .D(ADDR_D), .Q(ADDR_Q));

	assign	ADDR_D	=	HADDR;


	wire	[2+1+1+1-1:0]	FSM_IN;
	reg	[1:0]	FSM_OUT;

	assign FSM_IN = {STATE_Q, HSEL, HWRITE, HREADY};
	assign STATE_D = FSM_OUT;

	always @*
    		casex(FSM_IN)
	        {2'bXX, 1'b0, 1'bX, 1'bX}:FSM_OUT = 2'b00;
	        {2'b00, 1'b1, 1'b0, 1'b1}:FSM_OUT = 2'b10;
	        {2'b00, 1'b1, 1'b1, 1'b1}:FSM_OUT = 2'b01;
	        {2'b01, 1'b1, 1'b0, 1'b0}:FSM_OUT = 2'b00;
	        {2'b01, 1'b1, 1'b0, 1'b1}:FSM_OUT = 2'b10;
	        {2'b01, 1'b1, 1'b1, 1'b1}:FSM_OUT = 2'b01;
	        {2'b10, 1'b1, 1'b0, 1'b0}:FSM_OUT = 2'b00;
	        {2'b10, 1'b1, 1'b0, 1'b1}:FSM_OUT = 2'b10;
        	{2'b10, 1'b1, 1'b1, 1'b1}:FSM_OUT = 2'b01;
	        default                  : FSM_OUT = 2'b00;
	endcase


	// 12'h014 | CNT_RST
	wire	[31:0]	FF_CSR_D, FF_CSR_Q;

	PipeReg #(32) FF_CSR (.CLK(clk), .RST(reset), .EN(1'b1), .D(FF_CSR_D), .Q(FF_CSR_Q));

	assign	FF_CSR_D	=	((STATE_Q == 2'b01) & (HREADY == 1'b1) & (ADDR_Q == 12'h014)) ? HWDATA : 32'b0;

	// 12'h010 | cycle counter
	wire	[31:0]	FF_CNT_D, FF_CNT_Q;

	PipeReg #(32) FF_CNT (.CLK(clk), .RST(reset), .EN(1'b1), .D(FF_CNT_D), .Q(FF_CNT_Q));

	assign	FF_CNT_D	=	(FF_CSR_Q[0]==1'b0) ? FF_CNT_Q + 32'd1 : 32'd0;


	// output signals
	assign	HRDATA		=	((STATE_Q == 2'b10) & (HREADY == 1'b1)) ?	
	                                       (ADDR_Q == 12'h010) ? FF_CNT_Q :
											32'h0 :
					32'h0;

	assign	HREADYOUT 	= 1'b1;
	assign	HRESP		= 1'b0;

endmodule

