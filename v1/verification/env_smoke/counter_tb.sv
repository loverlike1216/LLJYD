module counter_tb (
    input logic clk, reset, enable, inject_error,
    input logic [3:0] step,
    output logic [3:0] count,
    output logic carry
);
    env_counter #(.WIDTH(4)) dut (.*);
    // Checked before the next rising edge after reset or a hold.
    assert property (@(posedge clk) reset |=> count == 0 && carry == 0);
    assert property (@(posedge clk) !enable && !reset |=> $stable({carry, count}));
    assert property (@(posedge clk) !inject_error)
        else $fatal(1, "LLJYD_EXPECTED_ASSERTION");
endmodule
