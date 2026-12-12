"""Physical cutpoints for the arithmetic cones. No alteration to sampled main POC."""
import os,sys,subprocess,hashlib,time,shutil
from pathlib import Path
b=Path(__file__).resolve().parent
a=b.parents[1]/'artifacts/stage03/r1/poc-03'
d=a/'slices'
d.mkdir()
os.chdir(d)
src=d/'poc-03/src'
src.mkdir(parents=True)
s=(b/'poc-03/src/probe.sv').read_text()
start=s.index(' wire [4:0] op=')
end=s.index(' wire [2:0] rm=',start)
s=s[:start]+""" wire [4:0] op=V==10?(d[98:96]==7?5'd0:{2'b0,d[98:96]}):
                       V==11?(d[96]?7:8):V==12?5'd9+{2'b0,d[98:96]}:5'd0;
"""+s[end:]
start=s.index(' assign y=')
end=s.index(' always_ff @(posedge clk)',start)
s=s[:start]+""" // Observe only the selected cone. V13 has its own capture flop.
 raw unary;
 logic [36:0] unpack_round;
 always_comb begin
  unary='0;unary.h.s=x.s;unary.h.rm=rm;unary.h.e=x.e;
  unary.q={x.m,d[33:32]};unary.sticky=d[34];
 end
 raw unary_q;
 always_ff @(posedge clk)begin unary_q<=unary;unpack_round<=pack32(unary_q);end
 assign y={27'b0,V==10?fused:V==11?divresult:V==12?converted:unpack_round};
 assign diag=0;
"""+s[end:]
# Do not let the unused FMA response feed back into the iterator-only ready path.
s=s.replace('assign ov=!kill&&(valid[5]||vc||done);','assign ov=!kill&&(V==10?valid[5]:V==11?done:V==12?vc:iv);')
s=s.replace('&&(!(iter||cvt)||valid==0)','')
(src/'probe.sv').write_bytes(s.encode())
shutil.copyfile(b/'shell.sv',d/'shell.sv')
os.environ.update(TEMP=str(d),TMP=str(d))
cmd=[str(Path(os.environ['LLJYD_VIVADO_BIN'])/'vivado.bat'),'-mode','batch','-source',str(b/'bank.tcl'),'-tclargs',d.as_posix(),'03','xc7z020clg400-2','5','10','11','12','13']
start=time.monotonic()
with open('console.log','wb') as f: rc=subprocess.run(cmd,stdout=f,stderr=f).returncode
Path('done.txt').write_text(f'exit {rc} elapsed {time.monotonic()-start:.2f}')
assert rc==0 and all((d/st/'routed.dcp').exists() for st in ('Default','Explore'))
print('CUTPOINTS_DONE')
