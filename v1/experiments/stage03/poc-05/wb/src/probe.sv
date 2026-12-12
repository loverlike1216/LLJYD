// Separate write-back experiment. Line-wide test RAM, serialized 8-beat cost.
module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 localparam IDLE=0,LOOK=1,EVICT=2,FILL=3,REPLY=4,MERGE=5;
 logic [2:0] state;
 logic [255:0] cache[0:1][0:127],ext[0:1023],line[0:1],extq;
 logic [2:0] tag[0:1][0:127];
 logic [127:0] lru,valid[0:1],dirty[0:1];
 logic [1:0] hit;
 logic [12:0] addr;
 logic [31:0] data;
 logic [3:0] bytes;
 logic [7:0] remaining,cost;
 logic error,writeback;
 wire [6:0] idx=addr[9:3];
 wire way=(|hit)?hit[1]:lru[idx];
 // Isolate wide way selection from the 8:1 word mux and byte writes.
 logic [255:0] origin;
 logic selected;
 wire capture=(state==LOOK&&(|hit))||(state==FILL&&remaining==1);
 wire [31:0] old=origin[addr[2:0]*32+:32];
 wire [31:0] mask={{8{bytes[3]}},{8{bytes[2]}},{8{bytes[1]}},{8{bytes[0]}}};
 logic [255:0] merged;
 always_comb begin
  merged=origin;
  merged[addr[2:0]*32+:32]=(old&~mask)|(data&mask);
 end
 assign ov=state==REPLY;
 assign ir=state==IDLE&&!rst&&!kill;
 assign diag={29'b0,error,writeback,|hit};
 wire install=state==MERGE&&!kill&&!rst;
 initial for(int i=0;i<1024;i++)ext[i]=0;
 always_ff @(posedge clk)begin
  extq<=ext[addr[12:3]];
  if(capture) begin origin<=(|hit)?line[way]:extq;selected<=way;end
  if(state==EVICT&&remaining==1&&!error&&!kill&&!rst)ext[{tag[way][idx],idx}]<=line[way];
  for(int k=0;k<2;k++)begin
   if(ir&&iv)line[k]<=cache[k][d[9:3]];
   if(install&&selected==k[0])cache[k][idx]<=merged;
  end
 end
 always_ff @(posedge clk)begin
  if(rst||kill)begin
   state<=IDLE;lru<=0;valid[0]<=0;valid[1]<=0;dirty[0]<=0;dirty[1]<=0;
  end else if(capture)state<=MERGE;
  else if(install)begin
   dirty[selected][idx]<=(|bytes)||((|hit)&&dirty[selected][idx]);
   valid[selected][idx]<=1;tag[selected][idx]<=addr[12:10];lru[idx]<=!selected;
   y<={30'b0,writeback,|hit,old};state<=REPLY;
  end else case(state)
   IDLE:if(iv) begin
    addr<=d[12:0];data<=d[63:32];bytes<=d[99:96];error<=d[100];cost<=d[71:64]+8;
    for(int k=0;k<2;k++)hit[k]<=valid[k][d[9:3]]&&tag[k][d[9:3]]==d[12:10];
    state<=LOOK;writeback<=0;
   end
   LOOK:begin
    remaining<=cost;
    if(valid[way][idx]&&dirty[way][idx])begin state<=EVICT;writeback<=1;end
    else state<=FILL;
   end
   EVICT:if(remaining==1)begin
    if(error)begin state<=REPLY;y<=64'h8000000000000000;end
    else begin state<=FILL;remaining<=cost;end
   end else remaining<=remaining-1;
   FILL:remaining<=remaining-1;
   REPLY:if(ordy)state<=IDLE;
   default:state<=IDLE;
  endcase
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk)if(!rst&&!kill&&state!=IDLE)begin
  assert($onehot0(hit));
  if(state==EVICT)assert(dirty[way][idx]&&valid[way][idx]);
  if(install)assert(!error);
 end
`endif
endmodule
