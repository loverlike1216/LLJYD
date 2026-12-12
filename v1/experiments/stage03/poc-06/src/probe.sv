module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 // Single address space, full SFENCE. PTE inputs are the two external read responses.
 localparam K=V==1?3:2,N=1<<K;
 localparam IDLE=0,DIR=1,LEAF=2,CHECK=3,LOCK=4,UPDATE=5,FINISH=6,AMO=7,OUT=8,MATCH=9,READ_TAG=10;
 logic [3:0] phase;
 logic [31:0] va,l1,l0,ctl,pte,arg,mem,observed;
 logic [19:0] vpn[0:N-1];
 logic [31:0] entries[0:N-1];
 logic [N-1:0] live,huge;
 logic [K-1:0] victim,hitid,slot;
 logic [N-1:0] hits;
 logic largepage,cached,locked,need_d,need_a,reserved,interference;
 logic [1:0] prev,priv;
 logic ie,pie;
 logic [31:0] reservation;
 logic [2:0] fault;
 logic [33:0] pa;
 wire [1:0] mode=ctl[1:0],access_t=ctl[3:2];
 wire [3:0] op=ctl[15:12];
 wire store=access_t==1;
 wire delegate=mode!=3&&ctl[8];
 wire [33:0] address={pte[31:20],largepage?va[21:12]:pte[19:10],va[11:0]};
 wire privok=mode==0?pte[4]:!pte[4]||(ctl[4]&&access_t!=2);
 wire rights=store?pte[2]:access_t==2?pte[3]:pte[1]||(ctl[5]&&pte[3]);
 wire legal=pte[0]&&(|pte[3:1])&&(!pte[2]||pte[1])&&(!largepage||pte[19:10]==0);
 // Locked PMP test region [0, 2 GiB). External PTE port has separate fault injection.
 wire denied=ctl[6]&&(|address[33:31]);
 wire [31:0] atomic_next=op==3?mem+arg:op==4?mem^arg:op==5?mem|arg:
      op==6?mem&arg:op==7?($signed(mem)<$signed(arg)?mem:arg):
      op==8?($signed(mem)>$signed(arg)?mem:arg):op==9?(mem<arg?mem:arg):
      op==10?(mem>arg?mem:arg):arg;
 always_comb begin
  hitid=0;
  for(int i=0;i<N;i++) if(hits[i]) hitid=K'(i);
 end
 assign ir=phase==IDLE&&!kill&&!rst;
 assign ov=phase==OUT&&!kill;
 assign diag={pte[19:0],phase,op!=0,interference,need_d,need_a,largepage,cached,locked,fault!=0};
 always_ff @(posedge clk)begin
  if(rst||kill)begin
   phase<=IDLE;reserved<=0;live<=0;victim<=0;mem<=0;priv<=3;prev<=0;ie<=1;pie<=0;locked<=0;
  end else case(phase)
   IDLE:if(iv)begin
    va<=d[31:0];l1<=d[63:32];l0<=d[95:64];ctl<=d[127:96];arg<=d[159:128];
    interference<=d[105];cached<=0;largepage<=0;need_d<=0;need_a<=0;fault<=0;pa<=0;
    if(d[103])live<=0;
    for(int i=0;i<N;i++)
     hits[i]<=!d[103]&&live[i]&&vpn[i][19:10]==d[31:22]&&(huge[i]||vpn[i][9:0]==d[21:12]);
    if(d[107])reserved<=0;
    if(d[111:108]!=0)begin phase<=LOCK;end
    else if(d[97:96]==3)begin
     if(d[102]&&d[31])fault<=2;else pa<={2'b0,d[31:0]};
     phase<=FINISH;
    end else phase<=MATCH;
   end
   MATCH:begin
    slot<=hitid;
    phase<=(|hits)?READ_TAG:DIR;
   end
   READ_TAG:begin
    cached<=1;pte<=entries[slot];largepage<=huge[slot];phase<=CHECK;
   end
   DIR:begin
    if(ctl[10])begin fault<=2;phase<=FINISH;end
    else if(!l1[0])begin fault<=1;phase<=FINISH;end
    else if(|l1[3:1])begin pte<=l1;largepage<=1;phase<=CHECK;end
    else if(|(l1&32'hd0))begin fault<=1;phase<=FINISH;end
    else phase<=LEAF;
   end
   LEAF:begin pte<=l0;phase<=CHECK;end
   CHECK:begin
    if(!legal||!privok||!rights)begin fault<=1;phase<=FINISH;end
    else if(denied)begin fault<=2;phase<=FINISH;end
    else if(!pte[6]||(store&&!pte[7]))phase<=LOCK;
    else begin pa<=address;phase<=FINISH;end
   end
   LOCK:if(interference)interference<=0;
    else begin locked<=1;observed<=largepage?l1:l0;phase<=op!=0?AMO:UPDATE;end
   UPDATE:begin
    locked<=0;
    if(observed!=pte)begin live<=0;cached<=0;largepage<=0;phase<=DIR;end
    else begin
     pte<=pte|32'h40|(store?32'h80:0);need_a<=!pte[6];need_d<=store&&!pte[7];
     pa<=address;phase<=FINISH;
    end
   end
   FINISH:begin
    y<={24'b0,fault!=0&&delegate,need_d,need_a,fault,pa};
    if(fault!=0)begin priv<=delegate?1:3;prev<=mode;pie<=ie;ie<=0;reserved<=0;end
    else if(mode!=3)begin
     if(cached)entries[slot]<=pte;
     else begin
      vpn[victim]<=va[31:12];entries[victim]<=pte;huge[victim]<=largepage;live[victim]<=1;victim<=victim+1'b1;
     end
    end
    phase<=OUT;
   end
   AMO:begin
    locked<=0;phase<=OUT;reserved<=0;
    if(op==12)begin priv<=prev;ie<=pie;prev<=0;pie<=1;y<={59'b0,priv,pie,prev};end
    else if(op==1)begin reserved<=1;reservation<=va;y<={mem,mem};end
    else if(op==2)begin
     if(reserved&&reservation==va)begin mem<=arg;y<={arg,32'b0};end
     else y<={mem,32'd1};
    end else begin mem<=atomic_next;y<={atomic_next,mem};end
   end
   OUT:if(ordy)phase<=IDLE;
   default:phase<=IDLE;
  endcase
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk)if(!rst&&!kill)begin
  assert(locked==(phase==UPDATE||phase==AMO));
  if(phase==FINISH&&fault!=0)assert(!(need_a||need_d));
  if(phase==FINISH&&need_d)assert(store&&pte[7]);
 end
`endif
endmodule
