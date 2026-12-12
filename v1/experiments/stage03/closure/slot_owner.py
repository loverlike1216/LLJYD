"""Compare the same retirement memory stage with slot-indexed register ownership."""
import sys
from build import art, impl
from queue_bank import emit as stage_memory

def emit(d):
 stage_memory(d)
 p=d/'poc-09/src/probe.sv'
 t=p.read_text().replace('logic [63:0] busy,written;','logic [63:0] written;')
 t=t.replace(' logic [W-1:0] owner[0:63];',""" // Each live slot owns its nonzero destination until retirement or kill.
 logic [N-1:0] src_busy,dst_busy;
 `ifndef SYNTHESIS
 // Independent register-indexed scoreboard from the matched experiment.
 logic [63:0] busy;
 logic [W-1:0] owner[0:63];
 `endif""")
 t=t.replace(' wire raw=busy[src],waw=busy[dst];',""" for(genvar k=0;k<N;k++)begin : scoreboard
  assign src_busy[k]=live[k]&&rd[k]!=0&&rd[k]==src;
  assign dst_busy[k]=live[k]&&rd[k]!=0&&rd[k]==dst;
 end
 wire raw=|src_busy,waw=|dst_busy;""")
 t=t.replace('complete<=0;busy<=0;pending','complete<=0;pending')
 t=t.replace('    if(dst!=0)begin busy[dst]<=1;owner[dst]<=tail;end','')
 start=t.index('    if(rd[head]!=0&&owner')
 end=t.index('    if(trap)begin',start)
 t=t[:start]+t[end:]
 t=t.replace('  wb_valid<=0;',"""  // Unconditional capture decouples write data from the grant fanout.
  // Only the qualified valid bit can update the architectural state.
  wb_dst<=rd[head];wb_data<=result;
  wb_valid<=!rst&&retire&&!trap&&rd[head]!=0;""")
 t=t.replace('  assert(used<=N',"""  assert(raw==busy[src]&&waw==busy[dst]);
  assert($onehot0(src_busy)&&$onehot0(dst_busy));
  assert(used<=N""")
 t=t.replace('`ifndef SYNTHESIS\n always_ff @(posedge clk) if(!rst&&!kill)begin',"""`ifndef SYNTHESIS
 always_ff @(posedge clk)begin
  if(rst||kill)busy<=0;
  else begin
   if(issue&&dst!=0)begin busy[dst]<=1;owner[dst]<=tail;end
   if(retire&&rd[head]!=0&&owner[rd[head]]==head)busy[rd[head]]<=0;
  end
 end
 always_ff @(posedge clk) if(!rst&&!kill)begin""")
 assert 'busy<=0;' in t and 'assert(raw==' in t and 'wb_valid<=!rst' in t
 p.write_text(t)
if __name__=='__main__':
 {'emit':emit,'impl':impl}[sys.argv[1]](art/'slot')
