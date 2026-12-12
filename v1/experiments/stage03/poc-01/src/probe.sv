module probe #(parameter integer V=1)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 // A trace supplies useful-path packets. Hold them during misprediction recovery.
 localparam K=V==3?7:8;
 localparam B=V==3?5:6;
 logic [31:0] rf[0:31];
 logic [1:0] bht[0:(1<<K)-1];
 logic [30:0] btag[0:(1<<B)-1];
 logic [31:0] target[0:(1<<B)-1];
 logic [(1<<B)-1:0] valid;
 logic [31:0] written;
 logic [6:0] v;
 logic [2:0] recovery;
 logic [159:0] fetch;
 typedef struct packed {logic [31:0] pc,imm,pred;logic [24:0] ctl;} packet;
 packet f,dec,r,x;
 logic [31:0] pred,ra,rb,val,npc,qval,qpc;
 logic [4:0] qr,cr;
 logic qbranch;
 logic [31:0] qpred;
 wire qmiss=qbranch&&qpred!=qpc;
 logic [31:0] seqpc,relative;
 logic [31:0] rhs;
 logic [6:0] select_op;
 wire [31:0] pc=d[63:32];
 wire [B-1:0] idx=pc[B:1];
 wire [K-1:0] hi=pc[K:1];
 wire [4:0] rs=r.ctl[17:13],rt=r.ctl[22:18],xd=x.ctl[12:8];
 wire [7:0] op=x.ctl[7:0];
 wire [31:0] right=rhs;
 wire branch=op==4||op==5;
 wire taken=op==4?(ra==rb):op==5;
 wire [31:0] dest=op==5?((ra+x.imm)&32'hfffffffe):relative;

 wire [B-1:0] wi=x.pc[B:1];
 wire [K-1:0] wh=x.pc[K:1];
 always_comb begin
  val = ({32{select_op[0]}} & (ra+right))
      | ({32{select_op[1]}} & (ra-right))
      | ({32{select_op[2]}} & (ra<<right[4:0]))
      | ({32{select_op[3]}} & {31'b0,$signed(ra)<$signed(right)})
      | ({32{select_op[4]}} & {31'b0,taken})
      | ({32{select_op[5]}} & seqpc)
      | ({32{select_op[6]}} & (ra^right));
  npc=taken?dest:seqpc;

 end
 function automatic [31:0] read_reg(input logic [4:0] addr);
  if(addr==0)read_reg=0;
  else if(v[4]&&xd==addr)read_reg=val;
  else if(v[5]&&qr==addr)read_reg=qval;
  else if(v[6]&&cr==addr)read_reg=y[31:0];
  else read_reg=written[addr]?rf[addr]:0;
 endfunction
 wire raw=V==0 && v[3]&&v[4]&&xd!=0&&(rs==xd||rt==xd);
 wire step=!v[6]||ordy;
 // Qualify recovery at Q. Hold the useful-path X packet until redirect drains.
 wire redirect=v[5]&&qmiss;
 wire replay=redirect||recovery!=0;
 wire stop=raw||replay;
 assign ov=v[6]&&!kill;
 assign ir=step&&!stop&&!kill&&!rst;
 always_ff @(posedge clk) begin
  if(rst||kill) begin v<=0;recovery<=0;valid<='0;written<=0;end
  else if(step) begin
   if(v[6]&&cr!=0)begin rf[cr]<=y[31:0];written[cr]<=1;end
   v[6]<=v[5]; v[5]<=v[4]&&!replay;
   cr<=qr; y<={qpc,qval};diag<={30'b0,qbranch,qmiss};
   qr<=xd;qval<=val;qpc<=npc;qpred<=x.pred;qbranch<=branch;
   if(v[4]&&branch&&!replay)begin
    valid[wi]<=1; btag[wi]<=x.pc[31:1];target[wi]<=dest;
    if(!valid[wi]||btag[wi]!=x.pc[31:1])bht[wh]<=taken?2:1;
    else if(taken&&bht[wh]!=3)bht[wh]<=bht[wh]+1;
    else if(!taken&&bht[wh]!=0)bht[wh]<=bht[wh]-1;
   end
   if(redirect) recovery<=3;
   else if(recovery!=0) recovery<=recovery-1;
   if(!replay)v[4]<=!raw&&v[3];
   if(!stop)begin
    v[3:0]<={v[2:0],iv}; x<=r;ra<=read_reg(rs);rb<=read_reg(rt);
    rhs<=r.ctl[23]?r.imm:read_reg(rt);
    seqpc<=r.pc+(r.ctl[24]?2:4);
    relative<=r.pc+r.imm;
    for(int j=0;j<6;j++)select_op[j]<=r.ctl[7:0]==8'(j);
    select_op[6]<=r.ctl[7:0]>=6;
    r<=dec;dec<=f;
    f.pc<=fetch[63:32];f.ctl<=fetch[120:96];f.pred<=pred;
    f.imm<=fetch[33]?{fetch[143:128],fetch[95:80]}:fetch[95:64];
    fetch<=d[159:0];
    pred<=(V>=2 &&valid[idx]&&btag[idx]==pc[31:1]&&bht[hi][1])?target[idx]:
           ((V<2&&d[103:96]==4&&d[31])?pc+d[31:0]:pc+(d[120]?2:4));
   end
  end
 end
endmodule
