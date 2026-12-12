module bench #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 probe #(.V(V)) dut(.*);
 assert property (@(posedge clk) disable iff(rst || kill) ov && !ordy |=> ov && $stable(y));
 assert property (@(posedge clk) disable iff(rst || kill) iv && !ir |=> iv && $stable(d));
endmodule
