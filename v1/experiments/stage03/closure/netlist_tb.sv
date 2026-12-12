`timescale 1ns/1ps
// Functional netlist check. No SDF. Keep three diagnostic clocks inactive.
module netlist_tb;
  logic clk = 0;
  logic [195:0] pins = {1'b1,195'b0};
  logic [191:0] data_word;
  logic [63:0] expected;
  wire [97:0] observed;
  integer fd, count = 0;
  always #2.5 clk = ~clk;
  bank dut(.clk0(clk), .pins0(pins), .sampled0(observed),
           .clk1(1'b0), .pins1(196'b0), .sampled1(),
           .clk2(1'b0), .pins2(196'b0), .sampled2(),
           .clk3(1'b0), .pins3(196'b0), .sampled3());
  initial begin
    fd = $fopen("stimulus.txt","r");
    if (!fd) $fatal(1,"Missing stimulus");
    repeat (40) @(negedge clk);
    pins = {4'b0001,192'b0};
    repeat (4) @(negedge clk);
    while ($fscanf(fd,"%h %h\n",data_word,expected) == 2) begin
      pins = {4'b0011,data_word};
      @(negedge clk);
      pins = {4'b0001,data_word};
      @(negedge clk);
      if (observed[97] !== 1'b1) $fatal(1,"Input not accepted %d", count);
      repeat (40) begin
        @(negedge clk);
        if (observed[96] === 1'b1) break;
      end
      if (observed[96] !== 1'b1 || observed[63:0] !== expected)
        $fatal(1,"Mismatch %d data=%h observed=%h expected=%h",count,data_word,observed,expected);
      count++;
    end
    $display("NETLIST_MATCH %0d",count);
    $finish;
  end
endmodule
