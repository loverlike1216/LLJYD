// A nibble mask selects the high 29 data bits. All copies are unrounded.
// Selectors see the exponent cap. The cap is never ORed into payload data.
function automatic raw grouped(input shift_in source);
 logic [75:0] capped,lane;
 logic [28:0] window;
 logic [3:0] first;
 logic [4:0] index;
 logic [1:0] offset;
 logic [25:0] shifted_right;
 logic [28:0] shifted_left;
 logic sticky,chosen;
 raw a0;
 begin
  capped=source.bits|source.cap;
  window=0;sticky=source.st;first=0;index=0;
  for(int j=0;j<19;j++)begin
   lane=source.bits<<(4*j);
   chosen=(|(capped[75-4*j-:4]))&&!(|(capped>>(76-4*j)));
   window|=lane[75:47]&{29{chosen}};
   sticky|=chosen&&(|lane[46:0]);
   first|=capped[75-4*j-:4]&{4{chosen}};
   index|=5'(j)&{5{chosen}};
  end
  offset={!(|first[3:2]),!first[3]&&(first[2]||!first[1])};
  shifted_left=window<<offset;
  shifted_right=source.bits[75:50]>>source.right_amt;
  a0.h=source.h;
  a0.h.e=$signed(source.h.e)+11'sd1-exp_t'({index,offset});
  a0.q=source.right_amt==0?shifted_left[28:3]:shifted_right;
  a0.sticky=sticky||(|shifted_left[2:0])||
            (|(source.bits[75:50]&~({26{1'b1}}<<source.right_amt)));
  if(!source.h.bypass&&source.bits==0)begin
   a0.h.bypass=1;a0.h.bits={5'b0,source.h.rm==2,31'b0};
  end
  grouped=a0;
 end
endfunction

// Increment candidates in parallel with the GRS decision.
// The exponent carry depends only on the retained fraction and round-up.
function automatic [36:0] rounded(input raw t);
 logic nx,up,away,tiny,carry,overflow;
 logic [22:0] frac_inc;
 logic [7:0] biased,next_exp;
 exp_t e;
 begin
  e=$signed(t.h.e);
  nx=|t.q[1:0]||t.sticky;
  up=inc(t.h.s,t.h.rm,t.q[2],t.q[1],t.q[0]||t.sticky);
  away=t.h.rm==0||t.h.rm==4||(t.h.rm==2&&t.h.s)||(t.h.rm==3&&!t.h.s);
  tiny=!t.q[25]&&!((&t.q[24:1])&&inc(t.h.s,t.h.rm,1,t.q[0],t.sticky));
  biased=t.q[25]?e[7:0]+8'd127:8'd0;
  next_exp=t.q[25]?{!e[7],e[6:0]}:8'd1;
  frac_inc=t.q[24:2]+1'b1;
  carry=(&t.q[24:2])&&up;
  overflow=e>127||(e==127&&t.q[25]&&carry);
  if(t.h.bypass)rounded=t.h.bits;
  else if(overflow)rounded={5'd5,t.h.s,away?31'h7f800000:31'h7f7fffff};
  else rounded={3'b0,nx&&tiny,nx,t.h.s,carry?next_exp:biased,up?frac_inc:t.q[24:2]};
 end
endfunction
