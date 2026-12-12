module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 // V0=split, V1=inferred, V2=split+fast, V3=two bits+fast
 wire [31:0] a=d[31:0],b=d[63:32]; wire [2:0] op=d[98:96];
 logic [31:0] ll,lh,hl,hh,cor,lo2,hi2,prod,fastval;
 logic [32:0] mid;
 logic [63:0] direct,pipe_direct;
 logic [2:0] mv;
 logic high,h2,db,rv,negq,negr,remop;
 logic [5:0] left;
 logic [31:0] den,quo,res,answer;
 wire signop=!op[0];
 wire [31:0] aa=(signop&&a[31]) ? -a:a,bb=(signop&&b[31]) ? -b:b;
 // Compute early-out on the registered magnitudes in parallel with step 1.
 // Delay sign restoration to the last cycle, common to both exits.
 wire power2=(den&(den-1'b1))==0;
 wire quick=(V>=2)&&left==32&&(power2||quo<den);
 logic [4:0] shift;
 always_comb begin
  shift=0;
  for(int i=0;i<32;i++) shift |= den[i]?i[4:0]:5'b0;
  if(den==0) fastval=remop?quo:32'hffffffff;
  else if(quo<den) fastval=remop?quo:0;
  else fastval=remop?(quo&(den-1'b1)):(quo>>shift);
 end
 function automatic [63:0] step(input logic [31:0] r,q,z);
  logic [32:0] t;
  begin
   t={r,q[31]}-{1'b0,z};
   step={t[32]?{r[30:0],q[31]}:t[31:0],q[30:0],~t[32]};
  end
 endfunction
 wire [63:0] s1=step(res,quo,den);
 wire [63:0] s2=step(s1[63:32],s1[31:0],den);
 wire [63:0] split={hi2,lo2}+{15'd0,mid,16'd0};
 wire [63:0] mul=(V==1)?pipe_direct:split;
 assign ir=!rst&&!kill&&!db&&(!rv||ordy)&&(!mv[2]||ordy)&&(!op[2]||mv==0);
 assign ov=(rv||mv[2])&&!kill;
 assign y={32'b0,rv?answer:prod};
 assign diag={24'b0,db,rv,left};
 always_ff @(posedge clk) begin
  if(rst||kill) begin mv<=0; db<=0; rv<=0; left<=0; end
  else begin
   if(rv&&ordy) rv<=0;
   if(!mv[2]||ordy) begin
    mv<={mv[1:0],iv&&ir&&!op[2]};
    ll<=a[15:0]*b[15:0]; hl<=a[31:16]*b[15:0];
    lh<=a[15:0]*b[31:16]; hh<=a[31:16]*b[31:16];
    direct<=a*b;
    cor<=((op==1||op==2)&&a[31]?b:0)+(op==1&&b[31]?a:0);
    high<=op!=0; h2<=high;
    lo2<=ll; hi2<=hh-cor; mid<={1'b0,hl}+{1'b0,lh};
    pipe_direct<={direct[63:32]-cor,direct[31:0]};
    prod<=h2?mul[63:32]:mul[31:0];
   end
   if(iv&&ir&&op[2]) begin
    db<=1; left<=32;
    quo<=aa; den<=bb; res<=0; remop<=op[1];
    negq<=signop&&(a[31]^b[31])&&(b!=0); negr<=signop&&a[31];
   end else if(db) begin
    if(quick)begin
     res<=fastval;quo<=fastval;left<=0;
    end else if(left!=0) begin
     {res,quo}<=(V==3)?s2:s1;
     left<=left-((V==3)?2:1);
    end else begin
     db<=0; rv<=1;
     answer<=remop?(negr?-res:res):(negq?-quo:quo);
    end
   end
  end
 end
endmodule
