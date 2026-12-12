// Cycle-accurate protocol link. One translated word is outstanding at a time.
// The alias pair must reach the same physical index through the PTE.
module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 localparam IDLE=0,TRANSLATE=1,CACHE=2,WAIT_CACHE=3,BRIDGE=4,WAIT_SRAM=5,DONE=6;
 logic [2:0] phase;
 logic [31:0] data,from_cache,physical;
 logic write_req;
 logic [1:0] index_q;
 wire ti,to,ci,co,si,so;
 wire [63:0] ty,cy,sy;
 wire [31:0] td,cd,sd;
 wire [191:0] t={64'b0,d[127:96],d[95:64],32'd1,d[31:0]};
 wire [191:0] c={64'b0,28'b0,{4{write_req}},32'd8,data,2'b0,physical[31:2]};
 wire [191:0] s={64'b0,write_req?32'd0:32'd4,32'b0,from_cache,physical[31:2],index_q};
 translate #(.V(0)) walker(clk,pclk,rst,kill,iv&&ir,phase==TRANSLATE,t,ti,to,ty,td);
 cache #(.V(2)) bank(clk,pclk,rst,kill,phase==CACHE,phase==WAIT_CACHE,c,ci,co,cy,cd);
 bridge #(.V(0)) ioport(clk,pclk,rst,kill,phase==BRIDGE,phase==WAIT_SRAM,s,si,so,sy,sd);
 assign ir=phase==IDLE&&ti&&!kill&&!rst;
 assign ov=phase==DONE&&!kill;
 assign diag={td[7:0],cd[7:0],sd[7:0],phase,index_q,write_req,so,co};
 always_ff @(posedge clk)begin
  if(rst||kill)phase<=IDLE;
  else case(phase)
   IDLE:if(iv&&ir)begin
    data<=d[63:32];write_req<=d[98];phase<=TRANSLATE;index_q<=0;
   end
   TRANSLATE:if(to)begin
    if(ty[36:34]!=0)begin y<={27'b0,ty[36:34],34'b0};phase<=DONE;end
    else if(ty[33:15]!=0||ty[1:0]!=0)begin y<=64'h8000000000000000;phase<=DONE;end
    else begin physical<=ty[31:0];phase<=CACHE;end
   end
   CACHE:if(ci)phase<=WAIT_CACHE;
   WAIT_CACHE:if(co)begin from_cache<=cy[31:0];phase<=BRIDGE;end
   BRIDGE:if(si)phase<=WAIT_SRAM;
   WAIT_SRAM:if(so)begin
    if(write_req||index_q==3)begin phase<=DONE;y<={physical,from_cache};end
    else begin index_q<=index_q+1'b1;phase<=BRIDGE;end
   end
   DONE:if(ordy)phase<=IDLE;
   default:phase<=IDLE;
  endcase
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk) if(!rst&&!kill)begin
  if(phase==WAIT_SRAM&&so)begin
   if(write_req)begin assert(sy=={32'b0,data});end
   else assert(sy[7:0]==from_cache[8*index_q+:8]);
  end
  if(phase==TRANSLATE&&to&&ty[36:34]!=0)assert(!co&&!so);
 end
`endif
endmodule
