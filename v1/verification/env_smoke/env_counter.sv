module env_counter #(
    parameter int WIDTH = counter_types::DEFAULT_WIDTH
)(
    input logic clk, reset, enable,
    input logic [WIDTH-1:0] step,
    output logic [WIDTH-1:0] count,
    output logic carry
);
    timeunit 1ns;
    timeprecision 1ps;
    always_ff @(posedge clk) begin
        if (reset) begin
            count <= '0;
            carry <= 1'b0;
        end else if (enable) begin
            {carry, count} <= {1'b0, count} + {1'b0, step};
        end
    end
endmodule
