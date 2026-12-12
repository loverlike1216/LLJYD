// Count useful X-stage handshakes directly on a fully ready sink.
module issue_tb;
  logic clk = 0, rst = 1, iv = 0;
  logic [191:0] d = 0;
  logic [63:0] expected [0:65535];
  wire ir, ov;
  wire [63:0] y;
  wire [31:0] diag;
  integer fd, n, sent, retired, executed, misses, gaps, longest, cycle, previous;
  always #5 clk = ~clk;
  probe #(.V(1)) dut(.clk(clk),.pclk(clk),.rst(rst),.kill(1'b0),.iv(iv),
                     .ordy(1'b1),.d(d),.ir(ir),.ov(ov),.y(y),.diag(diag));
  initial begin
    fd = $fopen("issue.txt","r");
    if (!fd) $fatal(1,"input");
    for (int seed=20301; seed<=20303; seed++) begin
      rst = 1;
      repeat (16) @(negedge clk);
      rst = 0;
      for (int g=0; g<=5; g++) begin
        n = g==0 ? 256 : 65536;
        sent=0; retired=0; executed=0; misses=0; gaps=0; longest=0;
        cycle=0; previous=-1;
        while (retired<n) begin
          if (!iv && sent<n) begin
            if ($fscanf(fd,"%h %h\n",d,expected[sent]) != 2) $fatal(1,"short input");
            iv=1;
          end
          @(posedge clk);
          if (iv && ir) sent++;
          if (dut.v[4] && dut.step && !dut.replay) begin
            executed++;
            if (previous>=0) begin
              gaps++;
              if (cycle-previous>longest) longest=cycle-previous;
              if (cycle-previous>6) $fatal(1,"recovery gap %d",cycle-previous);
              previous=-1;
            end
            if (dut.branch && dut.x.pred!=dut.npc) begin
              previous=cycle;
              misses++;
            end
          end
          if (ov) begin
            if (y!==expected[retired] || retired>=sent) $fatal(1,"retirement %d",retired);
            retired++;
          end
          cycle++;
          if (cycle>8*n+64) $fatal(1,"timeout");
          if (iv && ir) begin
            @(negedge clk);
            iv=0;
          end else @(negedge clk);
        end
        if (executed!=n || sent!=n || (g==3 && gaps==0)) $fatal(1,"incomplete");
        $display("ISSUE_GROUP %0d %0d %0d %0d %0d %0d %0d",seed,g,n,cycle,misses,gaps,longest);
      end
    end
    $display("ISSUE_MATCH");
    $finish;
  end
endmodule
