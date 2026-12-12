module xsim_tb;
    timeunit 1ns;
    timeprecision 1ps;
    logic clk = 0, reset = 0, enable = 0;
    logic [3:0] step = 0;
    logic [3:0] count;
    logic carry;
    env_counter #(.WIDTH(4)) dut (.*);

    task automatic tick(input bit rst, en, input logic [3:0] amount,
                       input logic [3:0] expected, input bit overflow);
        clk = 0;
        {reset, enable, step} = {rst, en, amount};
        #5 clk = 1;
        #1;
        if ({carry, count} !== {overflow, expected})
            $fatal(1, "counter mismatch: got %h expected %h", {carry, count}, {overflow, expected});
        #4;
    endtask

    initial begin
        $dumpfile("xsim_counter.vcd");
        $dumpvars(0, xsim_tb);
        tick(1, 0, 0, 0, 0);
        tick(0, 1, 15, 15, 0);
        tick(0, 1, 1, 0, 1);
        tick(0, 0, 9, 0, 1);
        tick(0, 1, 5, 5, 0);
        tick(1, 1, 15, 0, 0);
        $display("LLJYD_XSIM_SMOKE_PASS");
        $finish;
    end
endmodule
