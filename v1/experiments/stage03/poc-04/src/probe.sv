module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 localparam W=V==2?1:V==3?3:2, N=1<<W;
 logic [W-1:0] head,tail,rr,grant;
 // One registered operand stage and one writeback buffer. Block younger
 // packets at injected trap boundaries. An external kill drains prior commits.
 logic trap_pending,add_valid,wb_valid;
 logic [W-1:0] add_slot;
 logic [5:0] wb_dst;
 logic [31:0] add_operand,add_src,wb_data;
 logic [N-1:0] rapid;

 logic [W:0] used;
 logic [N-1:0] live,complete,waiting,sel;
 logic [5:0] rd[0:N-1];
 logic [3:0] delay_q[0:N-1],kind[0:N-1];
 logic [4:0] flags[0:N-1],fflags;
 logic [31:0] val[0:N-1];
 (* ram_style="distributed" *) logic [31:0] regs[0:63];
 logic [63:0] busy,written;
 logic [W-1:0] owner[0:63];
 logic [7:0] addr[0:N-1],mem[0:255];
 logic [255:0] dirty;
 logic [7:0] effect;
 logic [4:0] pending;
 logic [3:0] stale;
 logic [7:0] epoch,old;
 wire [5:0] dst=d[101:96],src=d[107:102];
 wire [3:0] latency=d[111:108],op=d[115:112];
 wire [3:0] h=kind[head];
 wire trap=h==3||h==5;
 wire io=h==1||h==2||h==6||h==7;
 wire store=h==1||h==7;
 wire [31:0] result=(h==2||h==6)?{24'b0,dirty[addr[head]]?mem[addr[head]]:8'b0}:val[head];
 wire [4:0] newff=trap?fflags:h==4?val[head][4:0]:fflags|flags[head];
 wire [7:0] effect_next=effect+{7'b0,io};
 wire raw=busy[src],waw=busy[dst];
 assign ov=used!=0&&complete[head]&&!kill;
 wire retire=ov&&ordy;
 assign ir=!rst&&!kill&&!trap_pending&&used<N&&!raw&&!waw&&((V!=0)||pending==0);
 wire issue=iv&&ir;
 assign y={effect_next,1'b0,h,addr[head],rd[head],newff,result};
 assign diag={16'b0,epoch,used==N,waw,raw,stale==1,trap,io,waiting[head]&&!sel[head],|(waiting&~sel)};
 always_comb begin
  for(int j=0;j<N;j++) waiting[j]=live[j]&&!rapid[j]&&!complete[j]&&delay_q[j]==0;
  grant=rr;
  for(int j=N-1;j>=0;j--)if(waiting[rr+W'(j)])grant=rr+W'(j);
  if(V==4&&waiting[head])grant=head;
  sel='0;
  if(|waiting)begin
   sel[grant]=1;
   if(V==5)for(int j=0;j<N;j++)if(waiting[j]&&grant!=W'(j))sel=(1<<grant)|(1<<j);
  end
 end
 always_ff @(posedge clk)begin
  if(!rst&&wb_valid)begin
   written[wb_dst]<=1;
   regs[wb_dst]<=wb_data;
  end
  wb_valid<=0;
  if(rst||kill)begin
   trap_pending<=0;add_valid<=0;rapid<=0;
   head<=0;tail<=0;rr<=0;used<=0;live<=0;complete<=0;busy<=0;pending<=0;
   if(rst)begin written<=0;dirty<=0;effect<=0;fflags<=0;epoch<=0;stale<=0;old<=0;end
   else begin old<=epoch;epoch<=epoch+1;stale<=7;end
  end else begin
   if(stale!=0)stale<=stale-1;
   if(|waiting)rr<=grant+1'b1;
   for(int j=0;j<N;j++)begin
    if(live[j]&&delay_q[j]!=0)delay_q[j]<=delay_q[j]-1;
    if(sel[j])complete[j]<=1;
   end
   add_valid<=issue;
   if(add_valid)begin
    val[add_slot]<=add_operand+add_src;
    if(rapid[add_slot])complete[add_slot]<=1;
   end
   if(issue)begin
    tail<=tail+1'b1;live[tail]<=1;complete[tail]<=0;rapid[tail]<=latency<=1;
    if(op==3||op==5)trap_pending<=1;
    delay_q[tail]<=latency>1?latency-2:0;
    kind[tail]<=op;addr[tail]<=d[39:32];rd[tail]<=dst;flags[tail]<=d[68:64];
    add_slot<=tail;add_operand<=d[31:0];
    add_src<=wb_valid&&wb_dst==src?wb_data:(written[src]?regs[src]:0);
    if(dst!=0)begin busy[dst]<=1;owner[dst]<=tail;end
   end
   if(retire)begin
    head<=head+1'b1;live[head]<=0;effect<=effect_next;fflags<=newff;
    if(store)begin dirty[addr[head]]<=1;mem[addr[head]]<=result[7:0];end
    if(rd[head]!=0&&owner[rd[head]]==head)begin
     busy[rd[head]]<=0;
     if(!trap)begin wb_dst<=rd[head];wb_data<=result;wb_valid<=1;end
    end
    if(trap)begin trap_pending<=0;old<=epoch;epoch<=epoch+1;stale<=7;end
   end
   used<=used+issue-retire;
   pending<=pending+(issue&&latency>1)-$countones(sel);
  end
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk) if(!rst&&!kill)begin
  assert(used<=N&&used==$countones(live));
  assert(!retire||live[head]);
  assert(!issue||!live[tail]);
  assert(!(stale==1&&old==epoch));
  if(retire&&trap)assert(used==1&&!issue);
  if(add_valid)assert(live[add_slot]&&!complete[add_slot]);
  if(retire&&rd[head]!=0)assert(owner[rd[head]]==head);
 end
`endif
endmodule
