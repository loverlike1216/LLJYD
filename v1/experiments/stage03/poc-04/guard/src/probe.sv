// Standalone hostile completion fixture for the proposed four-slot recovery policy.
// One old outstanding operation, one replacement epoch. Not an integrated CQ.
module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 logic [1:0] head,slot,gen,retired_gen;
 logic [3:0] live,done,old_left,new_left;
 logic [1:0] owner[0:3];
 logic [31:0] value[0:3],previous,correct,committed;
 logic [7:0] externally_visible;
 logic [2:0] reason;
 logic replaced,old_pending,new_pending,dropped,granted;
 logic [2:0] phase;
 wire old_resp=old_pending&&old_left==0;
 wire new_resp=new_pending&&new_left==0;
 wire flush=phase==1||kill;
 wire authorized=phase==3&&live[head]&&done[head]&&!flush;
 wire take_old=old_resp&&!flush&&owner[slot]==retired_gen&&live[slot];
 wire take_new=new_resp&&!flush&&owner[slot]==gen&&live[slot];
 assign ov=phase==4&&!kill;
 assign ir=!rst&&!kill&&phase==0;
 assign diag={24'b0,granted,dropped,replaced,reason,slot};
 assign y={externally_visible,15'b0,slot,reason,dropped,granted,2'b0,committed};
 always_ff @(posedge clk)begin
  if(rst||kill)begin
   live<=0;done<=0;gen<=0;phase<=0;old_pending<=0;new_pending<=0;externally_visible<=0;
  end else begin
   if(old_pending)begin
    if(old_resp)begin
     old_pending<=0;
     if(take_old)begin done[slot]<=1;value[slot]<=previous;end
     else dropped<=1;
    end else old_left<=old_left-1;
   end
   if(new_pending)begin
    if(new_resp)begin
     new_pending<=0;
     if(take_new)begin value[slot]<=correct;done[slot]<=1;end
    end else new_left<=new_left-1;
   end
   case(phase)
    0:if(iv)begin
     slot<=d[97:96];head<=d[97:96]-1'b1;
     reason<=d[100:98];previous<=d[31:0];correct<=d[63:32];
     live<='1;done<=0;owner[d[97:96]]<=gen;retired_gen<=gen;
     old_pending<=1;old_left<=d[67:64];new_left<=d[71:68];
     replaced<=0;dropped<=0;granted<=0;phase<=1;
    end
    1:begin
     live<=0;done<=0;gen<=gen+1'b1;phase<=2;
    end
    2:begin
     head<=slot;live[slot]<=1;owner[slot]<=gen;
     new_pending<=1;replaced<=1;phase<=3;
    end
    3:begin
     if(authorized)begin
      live[head]<=0;committed<=value[head];granted<=1;externally_visible<=externally_visible+1;
     end
     if(!old_pending&&!new_pending&&granted)phase<=4;
    end
    4:if(ordy)phase<=0;
    default:phase<=0;
   endcase
  end
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk)if(!rst&&!kill)begin
  if(old_resp)assert(!take_old);
  if(authorized)assert(!granted&&value[head]==correct);
  if(ov)assert(granted&&dropped);
  if(new_resp)assert(take_new);
 end
`endif
endmodule
