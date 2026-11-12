module uart_transmitter #(
    parameter CLOCK_FREQ = 125_000_000,
    parameter BAUD_RATE  = 115_200
) (
    input clk,
    input reset,

    input  [7:0] data_in,
    input        data_in_valid,
    output       data_in_ready,

    output serial_out
);
    // See diagram in the pdf
    localparam SYMBOL_EDGE_TIME = CLOCK_FREQ / BAUD_RATE;
    localparam CLOCK_COUNTER_WIDTH = $clog2(SYMBOL_EDGE_TIME);

    wire symbol_edge, start;
    reg [9:0] data_shift;

    // counters
    wire [3:0] bit_counter, bit_counter_d, bit_counter_q;
    reg [CLOCK_COUNTER_WIDTH-1:0] clock_counter;

    DFF #(
        .BITWIDTH(4)
    ) FF_BIT_COUNTER (
        .CLK(clk),
        .RST(reset),
        .EN (1'b1),
        .D  (bit_counter_d),
        .Q  (bit_counter_q)
    );
    assign bit_counter   = bit_counter_q;
    assign bit_counter_d = !data_in_ready && symbol_edge ? bit_counter_q - 4'd1 :
                            start                        ? 4'd10                : bit_counter_q;

    // outputs
    assign data_in_ready = bit_counter == 0;
    assign serial_out    = (!data_in_ready) ? data_shift[0] : 1'b1;

    // goes high when symbol edge detected
    assign symbol_edge   = clock_counter == (SYMBOL_EDGE_TIME - 1);

    // goes high when ready to record data_in and trigger transmission 
    assign start         = data_in_ready && data_in_valid;

    always @(posedge clk) begin
        // keep track of past cycles before SYMBOL_EDGE_TIME
        clock_counter <= (reset || start || symbol_edge) ? 0 : clock_counter + 1;
        // record LSB of data to be output on serial line

        if (reset) begin
            data_shift <= 9'd0;  // prevent undefined values
        end  // if transmitting in progress and symbol edge time constraint met
        else if (!data_in_ready && symbol_edge) begin
            data_shift <= data_shift >> 1;  // output next bit
        end  // record data_in and trigger transmission
        else if (start) begin
            data_shift <= {1'b1, data_in, 1'b0};  // include start & stop bit in data to be shifted out
        end
        else begin
            data_shift <= data_shift;
        end
    end

endmodule

