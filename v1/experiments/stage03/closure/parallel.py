"""Stage 03 diagnostic. Reuse the six-cycle cut with parallel result candidates."""
import shutil, sys
from build import art, base, here, fpu, cut, impl

def emit(d):
 src=d/'poc-09/src'
 src.mkdir(parents=True)
 t=fpu((base/'poc-03/src/probe.sv').read_text())
 t=cut(t,'function automatic [6:0] position','// The product can be', (here/'parallel.svh').read_text())
 t=cut(t,' function automatic [36:0] convert',' fp ax,az,aw;', (here/'parallel_convert.svh').read_text())
 t=t.replace('localparam DEEP=V==1','localparam DEEP=0')
 t=cut(t,'    plus<=addition;', '   end\n   setup<=', """    u<={hc,frac,right_amt(hc.e),cap_bit(hc.e),sub?subtract:addition};
    fin<=grouped(u);
    fused<=rounded(fin);
""")
 # Keep the explicit 76-bit borrow. The complemented-add form diverged
 # in XSIM for the near cancellation in sample 9.
 assert "bigv-smallv-{{75{1'b0}},frac}" in t
 t=t.replace('wire exact=(V==1||V==4)&&', 'wire exact=0&&')
 t=t.replace('wire jump=left>=3&&','wire jump=0&&left>=3&&')
 # Physical-only output slices retain the same logic as the unrestricted lane.
 t=cut(t,' wire [4:0] op=', ' wire [2:0] rm=', """ wire [4:0] op=V==1?(d[98:96]==7?5'd0:{2'b0,d[98:96]}):
  V==2?(d[96]?5'd7:5'd8):V==3?(5'd9+{2'b0,d[98:96]}):d[100:96];
""")
 t=t.replace('assign ov=!kill&&(valid[STAGES-1]||vc||done);',"""assign ov=!kill&&(V==1?valid[STAGES-1]:V==2?done:V==3?vc:(valid[STAGES-1]||vc||done));""")
 t=t.replace('&&(!(iter||cvt)||valid==0)','&&(V!=0||!(iter||cvt)||valid==0)')
 t=t.replace('done?divresult:vc?converted:fused','V==1?fused:V==2?divresult:V==3?converted:done?divresult:vc?converted:fused')
 t=t.replace('assign diag={state.q','assign diag=V!=0?0:{state.q')
 assert 'fin<=grouped(u)' in t and 'V==1?valid' in t and 'wire jump=0' in t
 (src/'probe.sv').write_text(t)
 shutil.copyfile(base/'shell.sv',d/'shell.sv')
if __name__=='__main__':
 {'emit':emit,'impl':impl}[sys.argv[1]](art/'parallel2')
