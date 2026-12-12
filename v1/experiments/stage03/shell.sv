// Out-of-context boundary. Only the registered test shell is added to the measurement.
module shell #(parameter integer V=0)(input clk,pclk,input [195:0] pins,output logic [97:0] sampled);
 (* keep="true" *) logic [195:0] launch;
 wire ir,ov; wire [63:0] y; wire [31:0] diag;
 // Physical delay on OOC input nets. Keep the same input min/max budget.
 wire [195:0] buffered;
 for(genvar i=0;i<196;i++) begin : pads
  (* DONT_TOUCH="TRUE" *) LUT1 #(.INIT(2'h2)) delay_cell(.I0(pins[i]),.O(buffered[i]));
 end
 always_ff @(posedge clk) begin
  launch<=buffered;
  sampled<={ir,ov,diag,y};
 end
 (* keep_hierarchy="yes" *) probe #(.V(V)) dut(clk,pclk,launch[195],launch[194],launch[193],launch[192],launch[191:0],ir,ov,y,diag);
endmodule
