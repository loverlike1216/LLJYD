// A single normalization shift capped at the subnormal boundary. The cap
// participates only in the encoder, never in the significand or its sticky bit.
localparam STAGES=DEEP?9:6;
typedef struct packed {meta h;logic st;logic [4:0] right_amt;logic [75:0] cap,bits;} shift_in;
shift_in u,stage_q;
meta hc_pipe;
logic [75:0] plus,minus,cap0;
logic sub0,sticky0;
logic [4:0] amt0;
function automatic [75:0] cap_bit(input exp_t e);
 if(e< -127)cap_bit=76'd1<<75;
 else if(e> -52)cap_bit=0;
 else cap_bit=(76'd1<<75)>>(e[6:0]-1'b1);
endfunction
function automatic [4:0] right_amt(input exp_t e);
 right_amt=e< -152?5'd26:e< -127?5'd1-e[4:0]:0;
endfunction
function automatic [6:0] position(input logic [75:0] s);
 if(|s[75:44])position={2'd0,lzc32(s[75:44])};
 else if(|s[43:12])position={2'd1,lzc32(s[43:12])};
 else position={2'd2,lzc32({s[11:0],20'b0})};
endfunction
function automatic raw align_result(input shift_in d0,input logic [6:0] count);
 logic [75:0] moved;
 raw t;
 begin
  moved=(d0.bits<<count);
  t.h=d0.h;t.h.e=$signed(d0.h.e)+11'sd1-exp_t'(count);
  t.q=d0.right_amt!=0?(d0.bits[75:50]>>d0.right_amt):moved[75:50];
  t.sticky=d0.st|(|moved[49:0])|(|(d0.bits[75:50]&~({26{1'b1}}<<d0.right_amt)));
  if(!d0.h.bypass&&d0.bits==0)begin t.h.bypass=1;t.h.bits={5'b0,d0.h.rm==2,31'b0};end
  align_result=t;
 end
endfunction
function automatic [36:0] rounded(input raw t);
 logic nx,up,away,tiny;
 logic [30:0] truncated;
 exp_t e;
 begin
  e=$signed(t.h.e);
  nx=|t.q[1:0]||t.sticky;
  up=inc(t.h.s,t.h.rm,t.q[2],t.q[1],t.q[0]||t.sticky);
  away=t.h.rm==0||t.h.rm==4||(t.h.rm==2&&t.h.s)||(t.h.rm==3&&!t.h.s);
  tiny=!t.q[25]&&!((&t.q[24:1])&&inc(t.h.s,t.h.rm,1,t.q[0],t.sticky));
  truncated={t.q[25]?e[7:0]+8'd127:8'b0,t.q[24:2]};
  if(t.h.bypass)rounded=t.h.bits;
  else if(e>127||(e==127&&(&t.q[25:2])&&up))
    rounded={5'd5,t.h.s,away?31'h7f800000:31'h7f7fffff};
  else rounded={3'b0,nx&&tiny,nx,t.h.s,up?truncated+1'b1:truncated};
 end
endfunction
wire [6:0] count_comb=position(u.bits|u.cap);
logic [6:0] count_q;
raw finish_q;
// The product can be as small as 0.5 of the chosen reference unit.
// Also compare an addend one exponent below. This shift is exact.
wire flip=!swap&&((distance_q==0&&term>product)||
                   (distance_q==1&&(term>>1)>product));
wire [75:0] subtract=bigv-smallv-{{75{1'b0}},frac};
wire [75:0] addition=bigv+smallv;
logic finishing;
raw div_aligned;
wire [4:0] div_shift=$signed(hi.e)< -151?5'd26:$signed(hi.e)< -126?5'd2-hi.e[4:0]:0;
