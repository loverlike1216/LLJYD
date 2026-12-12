module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 // Word address. One outstanding transaction. Backing memory is test equipment.
 localparam L=V==3?2:3, W=V>=2?2:1, I=W==2?10:11, S=I-L, SETS=1<<S;
 localparam IDLE=0,LOOK=1,ADDRESS=2,WAIT_DATA=3,REFILL=4,RESP=5;
 (* ram_style="block" *) logic [31:0] ram[0:8191];

 logic [12:I] tags[0:W-1][0:SETS-1];
 logic [SETS-1:0] valid[0:W-1],lru;
 logic [31:0] cached[0:W-1],data,memq;
 logic [12:0] a,rd;
 logic [3:0] we;
 logic [6:0] delay_q,wait_q;
 logic [2:0] phase;
 logic [L-1:0] beat;
 logic [W-1:0] match_q;
 logic device,fault,fence,way,ifetch,found;
 logic [2:0] aw_skew,w_skew;
 logic aw,w;
 wire [S-1:0] idx=a[I-1:L];
 wire hit=|match_q;
 wire hit_way=W==2&&!match_q[0];
 wire victim=W==2&&lru[idx];
 wire [31:0] old=cached[hit_way];
 wire [31:0] mask={{8{we[3]}},{8{we[2]}},{8{we[1]}},{8{we[0]}}};
 wire [31:0] merged=(old&~mask)|(data&mask);
 wire bypass=V==0||device||fault||we!=0;
 wire [L-1:0] next=beat+1'b1;
 wire [12:0] fetch_addr=bypass?a:{a[12:L],phase==REFILL?next:L'(0)};
 wire writebus=phase==WAIT_DATA&&wait_q==1&&!fault&&we!=0;
 assign ir=phase==IDLE&&!rst&&!kill;
 assign ov=phase==RESP&&!kill;
 assign diag={21'b0,3'(beat),1'b0,fence,fault,device,we!=0,ifetch,!found&&!fence&&!device,found};
 initial for(int i=0;i<8192;i++)ram[i]=32'(i)^32'ha5a51234;
 always_ff @(posedge clk)begin
  memq<=ram[fetch_addr];
  for(int j=0;j<4;j++)if(writebus&&we[j])ram[a][8*j+:8]<=data[8*j+:8];
 end
 // A single explicit write address for both refill and write-through.
 for(genvar k=0;k<W;k++)begin: banks
  (* ram_style="block" *) logic [31:0] words[0:(1<<I)-1];
  wire refill=phase==REFILL&&way==k[0];
  wire [I-1:0] waddr=refill?{idx,beat}:a[I-1:0];
  always_ff @(posedge clk) begin
   cached[k]<=words[d[I-1:0]];
   if(refill||(writebus&&match_q[k]))words[waddr]<=refill?memq:merged;
  end
 end
 always_ff @(posedge clk)begin
  if(rst||kill)begin
   phase<=IDLE;lru<=0;
   for(int k=0;k<W;k++)valid[k]<='0;
  end else case(phase)
   IDLE:if(iv)begin
    a<=d[12:0];data<=d[63:32];we<=d[99:96];device<=d[100];fault<=d[101];fence<=d[102];ifetch<=d[103];
    delay_q<=d[70:64];aw_skew<=d[130:128];w_skew<=d[133:131];
    for(int k=0;k<W;k++)match_q[k]<=V!=0&&!d[100]&&!d[101]&&!d[102]&&valid[k][d[I-1:L]]&&tags[k][d[I-1:L]]==d[12:I];
    phase<=LOOK;
   end
   LOOK:begin
    found<=hit;way<=victim;beat<=0;aw<=0;w<=0;
    if(fence)begin
     for(int k=0;k<W;k++)valid[k]<='0;
     lru<=0;phase<=RESP;y<=0;
    end else if(hit&&we==0)begin y<={32'd1,old};phase<=RESP;end
    else phase<=ADDRESS;
    if(hit)lru[idx]<=!hit_way;
   end
   ADDRESS:begin
    if(aw_skew==0)aw<=1;else aw_skew<=aw_skew-1;
    if(w_skew==0)w<=1;else w_skew<=w_skew-1;
    if((aw||aw_skew==0)&&(we==0||w||w_skew==0))begin phase<=WAIT_DATA;wait_q<=delay_q;end
   end
   WAIT_DATA:begin
    wait_q<=wait_q-1;
    if(wait_q==1)begin
     if(bypass)begin phase<=RESP;y<={30'b0,fault,found,fault?32'b0:we!=0?data:memq};end
     else phase<=REFILL;
    end
   end
   REFILL:begin
    if(beat==a[L-1:0])y<={32'b0,memq};
    beat<=next;
    if(&beat)begin
     valid[way][idx]<=1;tags[way][idx]<=a[12:I];lru[idx]<=!way;phase<=RESP;
    end
   end
   RESP:if(ordy)phase<=IDLE;
   default:phase<=IDLE;
  endcase
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk) if(!rst&&!kill)begin
  if(writebus)assert(!fault&&aw&&w);
  if(phase==REFILL)assert(!bypass&&aw);
  if(phase==LOOK)assert($onehot0(match_q));
 end
`endif
endmodule
