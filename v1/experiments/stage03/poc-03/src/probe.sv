module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 typedef logic signed [10:0] exp_t;
 typedef struct packed {logic s,z,inf,nan,sn;exp_t e;logic [23:0] m;} fp;
 typedef struct packed {logic bypass;logic [36:0] bits;logic [2:0] rm;logic s;exp_t e;} meta;
 typedef struct packed {meta h;logic [25:0] q;logic sticky;} raw;
 // Hierarchical priority encoding bounds the depth for tiny operands.
 function automatic [2:0] lzc8(input logic [7:0] a);
  casez(a)
   8'b1???????:lzc8=0;
   8'b01??????:lzc8=1;
   8'b001?????:lzc8=2;
   8'b0001????:lzc8=3;
   8'b00001???:lzc8=4;
   8'b000001??:lzc8=5;
   8'b0000001?:lzc8=6;
   default:lzc8=7;
  endcase
 endfunction
 function automatic [4:0] lzc32(input logic [31:0] a);
  if(|a[31:24]) lzc32={2'd0,lzc8(a[31:24])};
  else if(|a[23:16]) lzc32={2'd1,lzc8(a[23:16])};
  else if(|a[15:8]) lzc32={2'd2,lzc8(a[15:8])};
  else lzc32={2'd3,lzc8(a[7:0])};
 endfunction
 function automatic fp unpack(input logic [31:0] a);
  fp x;logic [4:0] l;
  begin
   x.s=a[31];x.z=a[30:0]==0;x.inf=a[30:0]==31'h7f800000;
   x.nan=a[30:0]>31'h7f800000;x.sn=x.nan&&!a[22];
   x.m={|a[30:23],a[22:0]};l=lzc32({x.m,8'b0});
   x.m=x.m<<l;x.e=exp_t'(a[30:23]==0?-126-int'(l):int'(a[30:23])-127);
   unpack=x;
  end
 endfunction
 function automatic logic inc(input logic s,input logic [2:0] rm,input logic l,g,t);
  case(rm)
   0:inc=g&&(l||t);
   2:inc=s&&(g||t);
   3:inc=!s&&(g||t);
   4:inc=g;
   default:inc=0;
  endcase
 endfunction
 function automatic [36:0] pack32(input raw u);
  logic [25:0] q;
  logic tail,signbit,tiny,nx,away,up;
  logic [4:0] k;
  logic [30:0] magnitude;
  exp_t e;
  begin
   signbit=u.h.s;e=$signed(u.h.e);
   k=e< -151?5'd26:e< -126?5'd2-e[4:0]:0;
   tiny=e< -127||(e== -127&&!((&u.q[25:2])&&inc(signbit,u.h.rm,1,u.q[1],u.q[0]|u.sticky)));
   tail=u.sticky||(|(u.q&~({26{1'b1}}<<k)));
   q=u.q>>k;
   nx=(|q[1:0])|tail;
   up=inc(signbit,u.h.rm,q[2],q[1],q[0]|tail);
   magnitude={(e< -126?8'b0:e[7:0]+8'd127),q[24:2]}+31'(up);
   away=u.h.rm==0||u.h.rm==4||(u.h.rm==2&&signbit)||(u.h.rm==3&&!signbit);
   if(u.h.bypass)pack32=u.h.bits;
   else if(e>127||(e==127&&(&u.q[25:2])&&up))pack32={5'd5,signbit,away?31'h7f800000:31'h7f7fffff};
   else pack32={3'b0,nx&&tiny,nx,signbit,magnitude};
  end
 endfunction
 wire [31:0] a=d[31:0],b=d[63:32],c=d[95:64];
 wire [4:0] op=V==10?3:V==11?(d[96]?7:8):V==12?5'd9+{2'b0,d[98:96]}:V==13?5'd9:d[100:96];
 wire [2:0] rm=d[106:104]==7?d[114:112]:d[106:104];
 fp x,z,w;
 wire add=op<=1,sqrtop=op==8,iter=op==7||sqrtop;
 wire cvt=op>=9;
 wire invert=op==5||op==6;
 wire negc=op==1||op==4||op==6;
 wire ps=x.s^z.s^invert,cs=op==2?ps:(w.s^negc);
 wire badprod=(x.inf&&z.z)||(x.z&&z.inf);
 wire pi=x.inf||z.inf;
 meta h;
 always_comb begin
  x=unpack(a);z=unpack(add||sqrtop?32'h3f800000:b);
  w=unpack(add?b:(op==2||iter?0:c));
  h='0;h.rm=rm;h.s=iter?(sqrtop?x.s:x.s^z.s):ps;
  h.bypass=1;h.bits={5'b0,32'h7fc00000};
  if(x.sn||z.sn||w.sn||(!iter&&badprod))h.bits[36]=1;
  else if(x.nan||z.nan||w.nan)h.bits[36]=0;
  else if(iter)begin
   if(sqrtop&&x.s&&!x.z||!sqrtop&&((x.z&&z.z)||(x.inf&&z.inf)))h.bits[36]=1;
   else if(x.inf||z.z)h.bits={1'b0,z.z&&!x.inf,3'b0,h.s,31'h7f800000};
   else if(x.z||z.inf)h.bits={5'b0,h.s,31'b0};
   else h.bypass=0;
  end else if(pi&&w.inf&&ps!=cs)h.bits[36]=1;
  else if(pi||w.inf)h.bits={5'b0,pi?ps:cs,31'h7f800000};
  else if((x.z||z.z)&&w.z)h.bits={5'b0,ps==cs?ps:rm==2,31'b0};
  else h.bypass=0;
 end
 // Integer conversions have their own three-stage lane. Round a magnitude
 // before restoring its sign. A negative value rounding to zero is valid for U32.
 typedef struct packed {
  logic [31:0] mag;logic [23:0] mant;logic [7:0] biased;
  logic signbit,uns,nonzero,nan,neg;
  logic [2:0] mode;logic [4:0] code;logic [36:0] other;
 } cv1;
 typedef struct packed {
  logic [31:0] mag;logic guardbit,tail,too_big,nan,neg,uns;
  logic [2:0] mode;logic [4:0] code;logic [36:0] other;
  logic [31:0] norm;logic [4:0] lz;logic signbit;
 } cv2;
 cv1 first;
 cv2 second;
 logic cv_a,cv_b;
 wire uns=op==10||op==12;
 wire negint=a[31]&&!uns;
 wire eq=a==b||(x.z&&b[30:0]==0);
 wire lt=!eq&&(a[31]!=b[31]?a[31]:a[31]?a>b:a<b);
 wire unordered=x.nan||b[30:0]>31'h7f800000;
 wire invalid_cmp=unordered&&(op!=13||x.sn||(b[30:0]>31'h7f800000&&!b[22]));
 wire [5:0] distance=6'd30-first.biased[5:0];
 wire [55:0] shifted={first.mant,32'b0}>>distance;
 wire [4:0] clz=lzc32(first.mag);
 always_ff @(posedge clk) if(!ov||ordy)begin
  first.code<=op;first.mode<=rm;first.signbit<=negint;
  first.mag<=negint?-a:a;
  first.uns<=uns;first.nonzero<=!x.z;first.biased<=a[30:23];
  first.nan<=x.nan;first.neg<=a[31];first.mant<={|a[30:23],a[22:0]};
  first.other<=op==16?{5'b0,a+b}:{invalid_cmp,35'b0,!unordered&&(op==13?eq:op==14?lt:lt||eq)};
  second.code<=first.code;second.other<=first.other;second.mode<=first.mode;
  second.mag<=first.biased<126?0:shifted[55:24];
  second.guardbit<=first.biased>=126&&shifted[23];
  second.tail<=first.biased<126?first.nonzero:|shifted[22:0];
  second.too_big<=first.biased>158;second.nan<=first.nan;
  second.neg<=first.neg;second.uns<=first.uns;
  second.lz<=clz;second.norm<=first.mag<<clz;second.signbit<=first.signbit;
 end
 function automatic [36:0] convert(input cv2 s);
  logic incr,roundint,invalid,down;
  logic [32:0] magnitude;
  logic [31:0] sat,restored;
  logic [7:0] expfield;
  begin
   incr=inc(s.signbit,s.mode,s.norm[8],s.norm[7],|s.norm[6:0]);
   expfield=(s.norm==0)?0:8'd158-{3'b0,s.lz};
   roundint=inc(s.neg,s.mode,s.mag[0],s.guardbit,s.tail);
   magnitude={1'b0,s.mag}+33'(roundint);
   restored=s.neg?((~s.mag)+32'(!roundint)):magnitude[31:0];
   invalid=s.too_big||magnitude[32]||(s.uns?(s.neg&&magnitude!=0):
           magnitude>(s.neg?33'h080000000:33'h07fffffff));
   down=s.neg&&!s.nan;
   sat=s.uns?{32{!down}}:{down,{31{!down}}};
   case(s.code)
    9,10:convert={4'b0,|s.norm[7:0],s.signbit,{expfield,s.norm[30:8]}+31'(incr)};
    11,12:convert=invalid?{5'd16,sat}:{4'b0,s.guardbit||s.tail,restored};
    default:convert=s.other;
   endcase
  end
 endfunction
 fp ax,az,aw;
 logic ac,bc;
 meta ha,hb,hc,hd;
 exp_t pe,we;
 logic [47:0] product,term;
 logic [75:0] bigv,smallv;
 logic sub,frac,tail;
 logic [75:0] sum;
 raw fin;
 logic [36:0] fused,converted;
 logic [5:0] valid;
 logic vc;
 // Exponent of the unshifted full product assumes its top bit has
 // weight 2**(ex+ez+1). Keeping this convention removes the product
 // magnitude comparison from the exponent-distance path.
 wire signed [10:0] delta=$signed(ax.e)+$signed(az.e)+11'sd1-$signed(aw.e);
 logic swap;
 logic [6:0] distance_q;
 wire [75:0] smaller={1'b0,swap?product:term,27'b0};
 wire [75:0] aligned=smaller>>distance_q;
 wire [75:0] discard_mask=~({76{1'b1}}<<distance_q);
 function automatic raw normalize(input meta hd0,input logic [75:0] s,input logic st);
  logic [6:0] lead;logic [75:0] moved;raw u;
  begin
   if(|s[75:44])lead={2'd0,lzc32(s[75:44])};
   else if(|s[43:12])lead={2'd1,lzc32(s[43:12])};
   else lead={2'd2,lzc32({s[11:0],20'b0})};
   moved=s<<lead;u.h=hd0;u.h.e=$signed(hd0.e)+11'sd1-exp_t'(lead);
   u.q=moved[75:50];u.sticky=st|(|moved[49:0]);
   if(!hd0.bypass&&s==0)begin u.h.bypass=1;u.h.bits={5'b0,hd0.rm==2,31'b0};end
   normalize=u;
  end
 endfunction
 // Iterative division / square root. The remainder and future radicand are exact.
 typedef struct packed {logic [25:0] q;logic [27:0] r;logic [51:0] rad;} qr;
 qr state,next,one,two;
 logic [23:0] den;
 logic [5:0] left;
 logic root,busy,done;
 meta hi;
 logic [36:0] divresult;
 logic [5:0] skipped;
 function automatic qr advance(input qr p,input logic rt,input logic [23:0] divisor);
  logic [29:0] t,trial;qr step;
  begin
   t=rt?{p.r,p.rad[51:50]}:{1'b0,p.r,1'b0};
   trial=rt?{2'b0,p.q,2'b01}:{6'b0,divisor};
   step.q={p.q[24:0],t>=trial};step.rad=p.rad<<2;
   step.r=28'(t<trial?t:t-trial);
   advance=step;
  end
 endfunction
 wire exact=(V==1||V==4)&&state.r==0&&(!root||state.rad==0);
 wire [33:0] t3={state.r,state.rad[51:46]};
 wire jump=left>=3&&(root?((V==3||V==4)&&t3<{4'b0,state.q,4'b1}):
                        ((V==2||V==4)&&{3'b0,state.r,3'b0}<{10'b0,den}));
 logic [5:0] stride;
 always_comb begin
  one=advance(state,root,den);two=advance(one,root,den);
  next=one;stride=1;
  if(exact)begin next.q=state.q<<left;next.r=0;stride=left;end
  else if(jump)begin
   next.q=state.q<<3;next.r=root?t3[27:0]:state.r<<3;next.rad=state.rad<<6;stride=3;
  end else if(V==5&&left>=2)begin next=two;stride=2;end
 end
 logic setup,prep_root;
 wire [24:0] scaled={1'b0,ax.m}<<(ax.m<az.m);
 wire [24:0] rad0={1'b0,ax.m}<<ax.e[0];
 raw iterend;
 always_comb begin
  iterend.h=hi;iterend.q=state.q;iterend.sticky=state.r!=0;
 end
 assign ov=!kill&&(valid[5]||vc||done);
 assign ir=!kill&&!rst&&!busy&&!setup&&!cv_a&&!cv_b&&(!ov||ordy)&&(!(iter||cvt)||valid==0);
 wire fire=iv&&ir;
 assign y={27'b0,done?divresult:vc?converted:fused};
 assign diag={state.q[17:0],skipped,done&&skipped!=0,done,vc,y[36:32]};
 always_ff @(posedge clk) begin
  if(rst||kill)begin busy<=0;setup<=0;cv_a<=0;cv_b<=0;valid<=0;done<=0;vc<=0;left<=0;skipped<=0;end
  else begin
   if(!ov||ordy)begin
    cv_a<=fire&&cvt;cv_b<=cv_a;vc<=cv_b;done<=0;
    converted<=convert(second);
    valid<={valid[4:0],fire&&!iter&&!cvt};
    ax<=x;az<=z;aw<=w;ha<=h;ac<=cs;
    product<=ax.m*az.m;term<={aw.m,24'b0};
    pe<=$signed(ax.e)+$signed(az.e)+11'sd1;we<=aw.e;bc<=ac;hb<=ha;
    swap<=ax.z||az.z||(!aw.z&&delta<0);
    distance_q<=ax.z||az.z||aw.z?0:delta>76||delta< -76?7'd76:
                 delta<0?-delta[6:0]:delta[6:0];
    bigv<={1'b0,swap?term:product,27'b0};
    smallv<=aligned;frac<=|(smaller&discard_mask);
    sub<=hb.s!=bc;hc<=hb;hc.s<=swap?bc:hb.s;hc.e<=swap?we:pe;
    hd<=hc;hd.s<=hc.s^(sub&&smallv>bigv);
    sum<=!sub?bigv+smallv:smallv>bigv?smallv-bigv:bigv-smallv-76'(frac);
    tail<=frac;
    fin<=normalize(hd,sum,tail);
    fused<=pack32(fin);
   end
   setup<=fire&&iter;
   if(fire&&iter)prep_root<=sqrtop;
   if(setup)begin
    busy<=1;root<=prep_root;hi<=ha;den<=az.m;skipped<=0;
    hi.e<=prep_root?($signed(ax.e)>>>1):$signed(ax.e)-$signed(az.e)-exp_t'(ax.m<az.m);
    state.q<=prep_root?0:1;state.r<=prep_root?0:{3'b0,scaled}-{4'b0,az.m};
    state.rad<={rad0,27'b0};left<=ha.bypass?0:prep_root?26:25;
   end else if(busy)begin
    if(left==0)begin divresult<=pack32(iterend);busy<=0;done<=1;end
    else begin left<=left-stride;state<=next;if(stride==3)skipped<=skipped+1;end
   end
  end
 end
`ifndef SYNTHESIS
 always_ff @(posedge clk)if(!rst&&!kill&&busy&&left!=0)begin
  assert(stride<=left);
  if(!root)assert(state.r<{4'b0,den});
  if(root)assert(state.r<({2'b0,state.q}<<1)+1);
 end
`endif
endmodule
