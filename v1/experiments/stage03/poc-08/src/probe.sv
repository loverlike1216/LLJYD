module bridge_fifo #(parameter W=8)(
 input logic wc,rc,wrst,rrst,push,pop,input logic [W-1:0] din,
 output logic [W-1:0] dout,output logic full,empty);
 logic [W-1:0] mem[0:3];
 logic [2:0] wp,rp,wgray,rgray;
 (* ASYNC_REG="TRUE",SHREG_EXTRACT="NO" *) logic [2:0] r1,r2,w1,w2;
 wire [2:0] wn=wp+3'(push&&!full),rn=rp+3'(pop&&!empty);
 assign full=wgray=={~r2[2:1],r2[0]};
 assign empty=rgray==w2;
 assign dout=mem[rp[1:0]];
 always_ff @(posedge wc)begin
  if(wrst)begin wp<=0;wgray<=0;r1<=0;r2<=0;end
  else begin
   wp<=wn;wgray<=wn^(wn>>1);r1<=rgray;r2<=r1;
   if(push&&!full)mem[wp[1:0]]<=din;
  end
 end
 always_ff @(posedge rc)begin
  if(rrst)begin rp<=0;rgray<=0;w1<=0;w2<=0;end
  else begin rp<=rn;rgray<=rn^(rn>>1);w1<=wgray;w2<=w1;end
 end
`ifdef VERILATOR
 assert property (@(posedge wc) disable iff(wrst) !$past(wrst) |-> $onehot0(wgray^$past(wgray)));
 assert property (@(posedge rc) disable iff(rrst) !$past(rrst) |-> $onehot0(rgray^$past(rgray)));
 assert property (@(posedge wc) disable iff(wrst) push |-> !full);
 assert property (@(posedge rc) disable iff(rrst) pop |-> !empty);
`endif
endmodule
module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 (* ram_style="block" *) logic [31:0] sram[0:16383];
 logic [31:0] q,word;
 logic [7:0] delay_q;
 logic [3:0] state;
 logic [1:0] offset;
 logic txfull,txempty,rxfull,rxempty;
 wire [79:0] bus_word;
 (* keep="true" *) logic [79:0] staged;
 wire [79:0] cmd=V==9?bus_word:staged;
 logic [63:0] response,payload;
 logic [7:0] seq;
 (* ASYNC_REG="TRUE" *) logic [1:0] rst_p;
 always_ff @(posedge pclk)rst_p<={rst_p[0],rst};
 wire resetp=rst_p[1];
 wire [3:0] op=d[99:96];
 wire [3:0] code=cmd[75:72];
 wire launch=iv&&ir;
 wire enqueue=launch&&(op==1||op==2||op==5)&&!txfull;
 wire consume=state==3&&!rxempty;
 logic [2:0] peripheral;
 logic sending,irq,serial;
 wire readcmd=peripheral==0&&!txempty;
 wire sendresp=peripheral==3&&!rxfull;
 bridge_fifo #(80) tx(clk,pclk,rst,resetp,enqueue,readcmd,{4'b0,op,d[71:64],d[63:0]},bus_word,txfull,txempty);
 bridge_fifo #(64) rx(pclk,clk,resetp,rst,sendresp,consume,payload,response,rxfull,rxempty);
 logic [63:0] mtime,cmp;
 logic [9:0] frame;
 logic [5:0] baud;
 logic [7:0] decoded;
 logic [5:0] sample_count;
 logic receiving,frame_ok;
 // TX and RX each have their own start detection and bit sampling.
 always_ff @(posedge pclk) begin
  if(resetp)begin receiving<=0;frame_ok<=0;sample_count<=0;decoded<=0;end
  else if(!receiving)begin
   if(!serial)begin receiving<=1;sample_count<=0;frame_ok<=0;end
  end else begin
   sample_count<=sample_count+1;
   if(sample_count>=4&&sample_count<=32&&sample_count[1:0]==0)decoded<={serial,decoded[7:1]};
   if(sample_count==36)begin receiving<=0;frame_ok<=serial;end
  end
 end
 assign serial=sending?frame[0]:1'b1;
 always_ff @(posedge pclk)begin
  if(resetp) begin peripheral<=0;irq<=0;sending<=0;mtime<=0;baud<=0;end
  else begin
   mtime<=mtime+1;irq<=0;
   case(peripheral)
    0,4:if(peripheral==0&&readcmd&&V!=9)begin
     staged<=bus_word;peripheral<=4;
    end else if(peripheral==4||readcmd)begin
     if(code==2)begin
      mtime<=cmd[63:0];cmp<=cmd[63:0]+{56'b0,cmd[71:64]};peripheral<=2;
     end else if(code==5)begin payload<={56'b0,cmd[7:0]};peripheral<=3;end
     else begin frame<={1'b1,cmd[7:0],1'b0};baud<=0;sending<=1;peripheral<=1;end
    end
    1:begin
     baud<=baud+1;
     if(baud[1:0]==3)frame<={1'b1,frame[9:1]};
     if(baud==39)begin sending<=0;payload<={55'b0,!frame_ok,decoded};peripheral<=3;end
    end
    2:if(mtime==cmp)begin irq<=1;payload<=mtime;peripheral<=3;end
    3:if(sendresp)peripheral<=0;
    default:peripheral<=0;
   endcase
  end
 end
 always_ff @(posedge clk)begin
  if(launch&&op==0&&!d[16])sram[d[15:2]]<=d[63:32];
  q<=sram[d[15:2]];
 end
 assign ir=!rst&&!kill&&state==0&&(!(op==1||op==2||op==5)||!txfull);
 assign ov=state==4;
 assign diag={20'b0,seq,rxempty,txfull,state==3,state==2};
 always_ff @(posedge clk)begin
  if(rst||kill)begin state<=0;seq<=0;end
  else case(state)
   0:if(launch)begin
    offset<=d[1:0];delay_q<=d[71:64];word<=d[63:32];
    case(op)
     0:begin state<=4;y<={31'b0,d[16],d[63:32]};end
     1,2,6:state<=3;
     3:state<=2;
     4:state<=1;
     5:begin state<=4;y<=0;end
     default:begin state<=4;y<=64'hffffffffffffffff;end
    endcase
   end
   1:begin y<={56'b0,q[8*offset+:8]};state<=4;end
   2:if(delay_q<=1)begin state<=4;y<={32'b0,word};end else delay_q<=delay_q-1;
   3:if(consume)begin y<=response;seq<=seq+1;state<=4;end
   4:if(ordy)state<=0;
   default:state<=0;
  endcase
 end
`ifndef SYNTHESIS
 assert property (@(posedge pclk) disable iff(resetp) irq |=> !irq);
 assert property (@(posedge pclk) disable iff(resetp) peripheral==2&&mtime==cmp |=> irq);
 assert property (@(posedge clk) disable iff(rst) enqueue |-> !txfull);
`endif
endmodule
