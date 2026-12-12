// Four live slots, tagged late M8 responses and the real A'/B commit interface.
// A cancelled DIV remains externally backpressured through epoch wrap.
// The replacement MUL must be the only result reaching retirement.
module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 localparam IDLE=0,FLUSH=1,REPLACE=2,WAIT_RESP=3,FINISH=4;
 logic [2:0] phase;
 logic [7:0] generation,old_tag,latest_tag,wait_count;
 logic [8:0] flushes;
 logic [1:0] slot;
 logic [31:0] a,b,result;
 logic old_cancelled,old_seen,queued,committed;
 logic [3:0] valid;
 logic [7:0] owner[0:3];
 wire oi,oo,ni,no,cqi,cqo;
 wire [63:0] oy,ny,cy;
 wire [31:0] od,nd,cd;
 wire send_old=iv&&ir;
 wire send_new=phase==REPLACE&&ni;
 wire take_old=phase==WAIT_RESP&&oo&&wait_count==0;
 wire grant_old=take_old&&!old_cancelled&&valid[slot]&&owner[slot]==old_tag;
 wire grant_new=phase==WAIT_RESP&&no&&valid[slot]&&owner[slot]==latest_tag;
 wire [191:0] old_in={64'b0,32'd5,d[95:0]};
 wire [191:0] new_in={128'b0,b,a};
 wire [31:0] chosen=grant_old?oy[31:0]:ny[31:0];
 wire [191:0] cq_in={64'b0,16'b0,4'd1,6'b0,4'b0001,slot,64'b0,chosen};
 wire valid_resp=grant_old||grant_new;
 wire retire_ok=phase==WAIT_RESP&&ordy;
 m8 #(.V(0)) stale_unit(clk,pclk,rst,kill,send_old,take_old,old_in,oi,oo,oy,od);
 m8 #(.V(0)) live_unit(clk,pclk,rst,kill,send_new,grant_new&&cqi,new_in,ni,no,ny,nd);
 commit_q #(.V(V)) q(clk,pclk,rst,kill||phase==FLUSH,valid_resp,retire_ok,cq_in,cqi,cqo,cy,cd);
 assign ir=phase==IDLE&&oi&&!kill&&!rst;
 assign ov=phase==FINISH&&!kill;
 assign diag={old_tag,latest_tag,generation,old_cancelled,old_seen,queued,committed,valid};
 assign y={16'b0,old_tag==latest_tag,old_seen,queued,committed,10'b0,slot,result};
 always_ff @(posedge clk) begin
  // The commit port compares destination tags even on its first idle cycle.
  if(rst||kill)begin phase<=IDLE;generation<=0;valid<=0;slot<=0;end
  else case(phase)
   IDLE:if(send_old)begin
    phase<=FLUSH;slot<=d[97:96];old_tag<=generation;valid[d[97:96]]<=1;
    owner[d[97:96]]<=generation;old_cancelled<=0;committed<=0;old_seen<=0;queued<=0;
    a<=d[31:0];b<=d[63:32];wait_count<=d[71:64];
    flushes<=d[98]?9'd256:9'd1;
   end
   FLUSH:begin
    valid<=0;old_cancelled<=1;generation<=generation+1'b1;
    flushes<=flushes-1'b1;if(flushes==1)phase<=REPLACE;
   end
   REPLACE:if(send_new)begin
    valid[slot]<=1;latest_tag<=generation;owner[slot]<=generation;phase<=WAIT_RESP;
   end
   WAIT_RESP:begin
    if(wait_count!=0)wait_count<=wait_count-1'b1;
    if(take_old)old_seen<=1;
    if(valid_resp&&cqi)begin queued<=1;valid[slot]<=0;end
    if(cqo&&retire_ok)begin result<=cy[31:0];committed<=1;end
    if(committed&&old_seen)phase<=FINISH;
   end
   FINISH:if(ordy)phase<=IDLE;
   default:phase<=IDLE;
  endcase
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk)if(!rst&&!kill&&phase==WAIT_RESP)begin
  assert(!grant_old);
  if(cqo)assert(queued&&!committed);
  if(valid_resp)assert(!queued);
  if(take_old)assert(!old_seen&&oy[31:0]==(b==0?32'hffffffff:a/b));
 end
`endif
endmodule
