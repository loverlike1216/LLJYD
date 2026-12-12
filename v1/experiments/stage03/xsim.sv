module xtb;
 logic clk=0,pclk=0,rst=1,kill=0,iv=0,ordy=1;
 logic [191:0] d;
 wire ir,ov;wire [63:0] y;wire [31:0] diag;
 logic [63:0] gold;
 integer fd,n=0,rc;
 always #5 clk=~clk;
 always #8 pclk=~pclk;
 probe #(.V(`VARIANT)) dut(.*);
 initial begin
  fd=$fopen("sample.txt","r");
  repeat(16) @(negedge clk);
  rst=0;
  while(!$feof(fd)) begin
   rc=$fscanf(fd,"%h %h\n",d,gold);
   if(rc==2) begin
    iv=1;
    @(posedge clk); while(!ir) @(posedge clk);
    @(negedge clk);iv=0;
    @(posedge clk);while(!ov) @(posedge clk);
    if(y!==gold) $fatal(1,"Mismatch %d %h %h",n,y,gold);
    n=n+1; @(negedge clk);
   end
  end
  if(n==0)$fatal;
  $display("XSIM_MATCH %d",n);$finish;
 end
 initial #20000000 $fatal;
endmodule
