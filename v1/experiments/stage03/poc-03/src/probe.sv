module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 typedef logic signed [10:0] exp_t;
 typedef struct packed {logic s,z,inf,nan,sn;exp_t e;logic [23:0] m;} fp;
 typedef struct packed {logic bypass;logic [36:0] bits;logic [2:0] rm;logic s;exp_t e;} meta;
 typedef struct packed {meta h;logic [25:0] q;logic sticky;} raw;
 function automatic fp unpack(input logic [31:0] a);
  fp x;int l;
  begin
   x.s=a[31];x.z=a[30:0]==0;x.inf=a[30:0]==31'h7f800000;
   x.nan=a[30:0]>31'h7f800000;x.sn=x.nan&&!a[22];
   x.m={|a[30:23],a[22:0]};l=0;
   for(int i=0;i<24;i++)if(x.m[i])l=23-i;
   x.m=x.m<<l;x.e=exp_t'(a[30:23]==0?-126-l:int'(a[30:23])-127);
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
  logic tail,signbit,tiny,nx,away;
  logic [24:0] rounded;
  int e,k;
  begin
   signbit=u.h.s;e=int'($signed(u.h.e));
   k=e< -126?-126-e:0;
   tiny=k>1||(k==1&&!( (&u.q[25:2]) &&inc(signbit,u.h.rm,1,u.q[1],u.q[0]|u.sticky)));
   tail=u.sticky|(k>=26?(|u.q):(|(u.q<<(26-k))));
   q=u.q>>k;
   nx=(|q[1:0])|tail;
   rounded={1'b0,q[25:2]}+25'(inc(signbit,u.h.rm,q[2],q[1],q[0]|tail));
   e=e+k+127+int'(rounded[24]);
   away=u.h.rm==0||u.h.rm==4||(u.h.rm==2&&signbit)||(u.h.rm==3&&!signbit);
   if(u.h.bypass)pack32=u.h.bits;
   else if(e>254)pack32={5'd5,signbit,away?31'h7f800000:31'h7f7fffff};
   else pack32={3'b0,nx&&tiny,nx,signbit,(|rounded[24:23])?e[7:0]:8'b0,rounded[22:0]};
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
 // Conversion and comparison lane. RISC-V integer saturation on invalid.
 function automatic [36:0] convert(input logic [31:0] u,t,input fp f,input logic [4:0] code,input logic [2:0] mode);
  raw r;logic [31:0] m;logic [32:0] mag;logic [63:0] tmp;
  logic sg,un,discard,invalid,eq,lt,nan;
  int k,ex;
  begin
   r='0;un=code==10||code==12;sg=u[31]&&!un;m=sg?-u:u;
   k=0;for(int i=0;i<32;i++)if(m[i])k=i;
   tmp={32'b0,m}<<(63-k);
   r.h.s=sg;r.h.rm=mode;r.h.e=exp_t'(k);r.q=tmp[63:38];r.sticky=|tmp[37:0];
   ex=int'($signed(f.e));
   tmp={f.m,40'b0}>>(31-ex);
   discard=|tmp[31:0]||ex< -1&&!f.z;
   mag={1'b0,tmp[63:32]}+33'(inc(f.s,mode,tmp[32],tmp[31],(|tmp[30:0])||ex< -1&&!f.z));
   invalid=f.inf||f.nan||ex>31||mag[32]||(un?(f.s&&mag!=0):mag>(f.s?33'h080000000:33'h07fffffff));
   nan=f.nan||t[30:0]>31'h7f800000;
   eq=u==t||f.z&&t[30:0]==0;
   lt=!eq&&(u[31]!=t[31]?u[31]:u[31]?u>t:u<t);
   case(code)
    9,10:convert=pack32(r);
    11,12:if(invalid)convert={5'd16,un?(f.s&&!f.nan?32'b0:32'hffffffff):(f.s&&!f.nan?32'h80000000:32'h7fffffff)};
          else convert={4'b0,discard,f.s?-mag[31:0]:mag[31:0]};
    13,14,15:convert={nan&&(code!=13||f.sn||(t[30:0]>31'h7f800000&&!t[22])),35'b0,!nan&&(code==13?eq:code==14?lt:lt||eq)};
    default:convert={5'b0,u+t};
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
 wire [47:0] norm=product[47]?product:product<<1;
 wire signed [10:0] ep=pe+exp_t'(product[47]);
 wire swap=(product==0)||(term!=0&&(we>ep||we==ep&&term>norm));
 wire [10:0] diff=product==0||term==0?0:swap?we-ep:ep-we;
 wire [75:0] smaller={1'b0,swap?norm:term,27'b0};
 function automatic raw normalize(input meta hd0,input logic [75:0] s,input logic st);
  int lead;logic [75:0] moved;raw u;
  begin
   lead=0;for(int i=0;i<76;i++)if(s[i])lead=i;
   moved=s<<(75-lead);u.h=hd0;u.h.e=$signed(hd0.e)+exp_t'(lead-74);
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
 wire [24:0] scaled={1'b0,x.m}<<(x.m<z.m);
 wire [24:0] rad0={1'b0,x.m}<<x.e[0];
 raw iterend;
 always_comb begin
  iterend.h=hi;iterend.q=state.q;iterend.sticky=state.r!=0;
 end
 assign ov=!kill&&(valid[5]||vc||done);
 assign ir=!kill&&!rst&&!busy&&(!ov||ordy)&&(!(iter||cvt)||valid==0);
 wire fire=iv&&ir;
 assign y={27'b0,done?divresult:vc?converted:fused};
 assign diag={state.q[17:0],skipped,done&&skipped!=0,done,vc,y[36:32]};
 always_ff @(posedge clk) begin
  if(rst||kill)begin busy<=0;valid<=0;done<=0;vc<=0;left<=0;skipped<=0;end
  else begin
   if(!ov||ordy)begin
    vc<=fire&&cvt;done<=0;
    converted<=convert(a,b,x,op,rm);
    valid<={valid[4:0],fire&&!iter&&!cvt};
    ax<=x;az<=z;aw<=w;ha<=h;ac<=cs;
    product<=ax.m*az.m;term<={aw.m,24'b0};
    pe<=$signed(ax.e)+$signed(az.e);we<=aw.e;bc<=ac;hb<=ha;
    bigv<={1'b0,swap?term:norm,27'b0};
    smallv<=smaller>>diff;
    frac<=diff>=76?(|smaller):(|(smaller<<(76-diff)));
    sub<=hb.s!=bc;hc<=hb;hc.s<=swap?bc:hb.s;hc.e<=swap?we:ep;
    hd<=hc;sum<=sub?bigv-smallv-76'(frac):bigv+smallv;tail<=frac;
    fin<=normalize(hd,sum,tail);
    fused<=pack32(fin);
   end
   if(fire&&iter)begin
    busy<=1;root<=sqrtop;hi<=h;den<=z.m;skipped<=0;
    hi.e<=sqrtop?($signed(x.e)>>>1):$signed(x.e)-$signed(z.e)-exp_t'(x.m<z.m);
    state.q<=sqrtop?0:1;state.r<=sqrtop?0:{3'b0,scaled}-{4'b0,z.m};
    state.rad<={rad0,27'b0};left<=h.bypass?0:sqrtop?26:25;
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
