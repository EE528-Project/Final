// X88: qspi_flash_port (I9) against a behavioural QSPI NOR model (0x6B only), requests issued as the DMAC does (I4).
//   iverilog -g2005 -I <isp src> -o tb.vvp tb_qspi_flash.v qspi_flash_port.v && vvp tb.vvp
`timescale 1ns/1ps
`include "isp_defs.vh"

module tb_qspi_flash;
    reg clk = 0, rst = 1;
    always #10 clk = ~clk;                    // 50 MHz

    reg         dma_en = 0;
    reg  [15:0] dma_addr = 0;
    wire [31:0] dma_dout;
    wire        dma_rdy;
    wire        cs_n, sck;
    wire [3:0]  dq_o, dq_oe;
    reg  [3:0]  dq_m;                          // flash model output nibble

    qspi_flash_port dut (.clk(clk), .rst(rst), .dma_en(dma_en), .dma_wbe(4'd0), .dma_addr(dma_addr), .dma_din(32'd0),
                         .dma_dout(dma_dout), .dma_rdy(dma_rdy), .qspi_cs_n(cs_n), .qspi_sck(sck), .qspi_dq_o(dq_o),
                         .qspi_dq_oe(dq_oe), .qspi_dq_i(dq_m));

    // ---------------- flash model: 256 KB, 0x6B, 24-bit address, 8 dummy clocks ----------------
    reg [7:0]  mem [0:262143];
    integer    edges;
    reg [31:0] sin;
    integer    k, seed;
    initial begin
        seed = 7; for (k = 0; k < 262144; k = k + 1) mem[k] = $random(seed) ^ (k * 37);
        edges = 0; dq_m = 4'd0;
    end
    always @(negedge cs_n) begin edges = 0; sin = 0; end
    always @(posedge sck) if (!cs_n) begin
        edges = edges + 1;
        if (edges <= 32) sin = {sin[30:0], dq_o[0]};
        if (edges == 8 && sin[7:0] != 8'h6B) begin $display("FAIL: command %h", sin[7:0]); $finish; end
    end
    always @(negedge sck) if (!cs_n && edges >= 40) begin : drive
        integer n; reg [7:0] b;
        n = edges - 40;
        b = mem[(sin[23:0] + n / 2) & 24'h3FFFF];
        #1 dq_m = (n % 2 == 0) ? b[7:4] : b[3:0];
    end

    function [31:0] word_at; input [15:0] w;
        word_at = {mem[4*w+3], mem[4*w+2], mem[4*w+1], mem[4*w]};
    endfunction

    // ---------------- requester (I4: hold the address until accepted; data at the next clock) ----------------
    integer errors = 0, nread = 0;
    task read_word; input [15:0] w;
        begin
            @(negedge clk); dma_en = 1; dma_addr = w;
            @(posedge clk); while (!dma_rdy) @(posedge clk);
            @(negedge clk); dma_en = 0;
            if (dma_dout !== word_at(w)) begin
                errors = errors + 1;
                if (errors < 5) $display("  MISMATCH word %0d: %h vs %h", w, dma_dout, word_at(w));
            end
            nread = nread + 1;
        end
    endtask
    // back-to-back reads (DMAC keeps dma_en high and advances on acceptance)
    task read_page; input [5:0] pg; output integer cyc;
        integer t0, i; reg [15:0] w;
        begin
            w = {pg, 10'd0};
            @(negedge clk); dma_en = 1; dma_addr = w; t0 = $time;
            i = 0;
            while (i < 1024) begin
                @(posedge clk);
                if (dma_rdy) begin
                    #1;
                    // accepted at this edge -> data in the next clock (I4), i.e. right after this edge
                    if (dma_dout !== word_at(w)) begin
                        errors = errors + 1;
                        if (errors < 5) $display("  MISMATCH word %0d: %h vs %h", w, dma_dout, word_at(w));
                    end
                    i = i + 1; w = w + 1; dma_addr = w; nread = nread + 1;
                end
            end
            dma_en = 0;
            cyc = ($time - t0) / 20;
        end
    endtask

    integer c, p, cyc0;
    initial begin
        repeat (4) @(posedge clk); rst = 0;
        cyc0 = 0;
        for (p = 0; p < 8; p = p + 1) begin
            read_page(p[5:0], c);
            if (p == 0) cyc0 = c;
            if (p > 0) @(negedge clk);
        end
        $display("SEQ pages 8, cycles for page 0 = %0d (I9 design 16464)", cyc0);
        for (p = 0; p < 256; p = p + 1) read_word($random(seed) & 16'hFFFF);
        $display("RANDOM reads 256");
        if (errors == 0) $display("PASS qspi_flash_port: %0d reads, 0 errors", nread);
        else             $display("FAIL qspi_flash_port: %0d errors", errors);
        $finish;
    end
    initial begin #400000000; $display("FAIL: timeout"); $finish; end
endmodule
