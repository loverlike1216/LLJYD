// Shared synthesizable datapath is compiled from poc-03/src/probe.sv by both runners.
// Verify the jump using three ordinary steps in the RTL simulator.
`ifdef VERILATOR
module verify_stride(input logic clk,rst,kill,busy,jump,exact,input logic [25:0] q,input logic [5:0] left,
 input logic [105:0] fast,slow);
 always @(posedge clk) if(!rst&&!kill&&busy&&left!=0&&exact)begin
  assert(fast[105:52]=={(q<<left),28'b0});
 end else if(!rst&&!kill&&busy&&jump&&left>=3)begin
  assert(fast[105:52]==slow[105:52]);
 end
endmodule
bind probe verify_stride checker07(clk,rst,kill,busy,jump,exact,state.q,left,next,advance(two,root,den));
`endif
