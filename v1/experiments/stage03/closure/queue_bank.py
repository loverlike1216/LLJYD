"""Second matched experiment. Preserve store order while removing head -> LUTRAM WE."""
import shutil, sys
from build import art, base, impl

def emit(d):
 src=d/'poc-09/src'
 src.mkdir(parents=True)
 p=src/'probe.sv'
 if p.exists():raise FileExistsError(p)
 t=(base/'poc-04/src/probe.sv').read_text()
 a=t.index(' wire [31:0] result=')
 b=t.index(' wire [4:0] newff=',a)
 t=t[:a]+""" // Writes are irrevocably authorized at retirement. Drain even on a later kill.
 // Stage the head's load address and forward from the last authorized byte.
 logic store_q,read_q;
 logic [7:0] store_addr,store_byte,load_addr;
 wire load=h==2||h==6;
 wire bypass=store_q&&store_addr==load_addr;
 wire [7:0] load_data=bypass?store_byte:(dirty[load_addr]?mem[load_addr]:8'b0);
 wire [31:0] result=load?{24'b0,load_data}:val[head];
"""+t[b:]
 t=t.replace('complete[head]&&!kill','complete[head]&&(!load||read_q)&&!kill')
 t=t.replace('  if(!rst&&wb_valid)begin',"""
  if(!rst&&store_q)begin dirty[store_addr]<=1;mem[store_addr]<=store_byte;end
  store_q<=0;
  if(rst||kill||retire)read_q<=0;
  else if(live[head]&&load)begin load_addr<=addr[head];read_q<=1;end
  if(!rst&&wb_valid)begin""")
 t=t.replace('dirty[addr[head]]<=1;mem[addr[head]]<=result[7:0];','store_q<=1;store_addr<=addr[head];store_byte<=val[head][7:0];')
 t=t.replace('  assert(!retire||live[head]);','  assert(!retire||live[head]);\n  if(retire&&load)assert(read_q&&load_addr==addr[head]);')
 assert 'store_addr<=addr' in t and 'read_q<=1' in t
 p.write_text(t)
 shutil.copyfile(base/'shell.sv',d/'shell.sv')

if __name__=='__main__':
 {'emit':emit,'impl':impl}[sys.argv[1]](art/'queue')
