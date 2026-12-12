'''Build an isolated timing bank from the first revision. Only path-specific deltas differ.
Lane 0 = F six stages, 1 = deep diagnostic, 2 = staged early-out M, 3/4 = static/trained issue.'''
from pathlib import Path
import shutil,os,sys,subprocess,time
here=Path(__file__).resolve().parent
base=here.parent
art=base.parents[1]/'artifacts/stage03/r1'
def cut(s,start,stop,payload):
 a=s.index(start);b=s.index(stop,a)
 return s[:a]+payload+s[b:]
def fpu(s):
 s=cut(s,' function automatic [36:0] pack32',' wire [31:0] a=','')
 s=cut(s,' function automatic raw normalize',' // Iterative','')
 s=s.replace(' logic [5:0] valid;', ' localparam DEEP=V==1;\n logic [(DEEP?9:6)-1:0] valid;')
 s=s.replace(' wire [24:0] scaled=',(here/'round.svh').read_text()+' wire [24:0] scaled=')
 s=cut(s,'    bigv<=','   end\n   setup<=',(here/'pipeline.svh').read_text())
 s=s.replace('valid[5]','valid[STAGES-1]').replace('valid[4:0]','valid[STAGES-2:0]')
 s=s.replace('!busy&&!setup','!busy&&!finishing&&!setup').replace('busy<=0;setup<=0;', 'finishing<=0;busy<=0;setup<=0;')
 s=s.replace('   if(setup)begin','''   finishing<=busy&&left==0;
   if(finishing)begin divresult<=rounded(div_aligned);done<=1;end
   if(setup)begin''')
 s=s.replace('if(left==0)begin divresult<=pack32(iterend);busy<=0;done<=1;end','''if(left==0)begin
     div_aligned.h<=hi;
     div_aligned.q<=state.q>>div_shift;
     div_aligned.sticky<=(state.r!=0)||(|(state.q&~({26{1'b1}}<<div_shift)));
     busy<=0;
    end''')
 return s
def m8(s):
 # Predecode +/- powers from the original bits. Zero is included.
 s=s.replace('wire power2=(den&(den-1\'b1))==0;', '''logic power2;
 wire [31:0] below=b-1'b1;''')
 s=s.replace('db<=1; left<=32;', '''db<=1; left<=32;
    power2<=signop&&b[31]?(&(b|below)):!(|(b&below));''')
 # Keep the early-out result off the remainder recurrence.
 s=s.replace('logic high,h2','logic [31:0] shortcut;logic early;logic high,h2')
 s=s.replace('res<=fastval;quo<=fastval;left<=0;', 'shortcut<=fastval;early<=1;left<=0;')
 s=s.replace('db<=1; left<=32;','db<=1;early<=0;left<=32;')
 s=s.replace('answer<=remop?(negr?-res:res):(negq?-quo:quo);', '''answer<=early?((remop?negr:negq)?-shortcut:shortcut):
                          (remop?(negr?-res:res):(negq?-quo:quo));''')
 return s
def issue(s):
 # Register the predictor training port. Use early comparisons of predicted
 # next PC to limit fanout of the late 32-bit comparator.
 s=s.replace(' logic [31:0] qpred;', ''' logic [31:0] qpred;
 logic [31:0] train_pc,train_dest;
 logic train_go,train_taken;''')
 s=s.replace('wi=x.pc','wi=train_pc').replace('wh=x.pc','wh=train_pc')
 a=s.index('   if(v[4]&&branch&&!replay)')
 z=s.index('   if(redirect)',a)
 s=s[:a]+'''   train_go<=v[4]&&branch&&!replay;
   train_pc<=x.pc;train_dest<=dest;train_taken<=taken;
   if(train_go)begin
    valid[wi]<=1;btag[wi]<=train_pc[31:1];target[wi]<=train_dest;
    if(!valid[wi]||btag[wi]!=train_pc[31:1])bht[wh]<=train_taken?2:1;
    else if(train_taken&&bht[wh]!=3)bht[wh]<=bht[wh]+1;
    else if(!train_taken&&bht[wh]!=0)bht[wh]<=bht[wh]-1;
   end
'''+s[z:]
 s=s.replace('v<=0;recovery<=0;', 'v<=0;train_go<=0;recovery<=0;')
 # Precompute the conditional branch candidates and compare JALR in X.
 s=s.replace('wire qmiss=qbranch&&qpred!=qpc;', 'logic qmiss,wrong_seq,wrong_dest;')
 s=s.replace('qpred<=x.pred;', '''qpred<=x.pred;
   qmiss<=op==5?x.pred!=dest:op==4&&(taken?wrong_dest:wrong_seq);''')
 s=s.replace('relative<=r.pc+r.imm;', '''relative<=r.pc+r.imm;
    wrong_dest<=r.pred!=r.pc+r.imm;
    wrong_seq<=r.pred!=r.pc+(r.ctl[24]?2:4);''')
 return s
def emit(d):
 src=d/'poc-09/src'
 src.mkdir(parents=True,exist_ok=True)
 if any(src.iterdir()):raise FileExistsError(src)
 modules=[]
 for n,fn in enumerate([issue,m8,fpu],1):
  original=(base/f'poc-{n:02}/src/probe.sv').read_text()
  modules.append(fn(original).replace('module probe #',f'module lane{n} #'))
 modules.append('''module probe #(parameter integer V=0)(
 input logic clk,pclk,rst,kill,iv,ordy,input logic [191:0] d,
 output logic ir,ov,output logic [63:0] y,output logic [31:0] diag);
 if(V<=1)lane3 #(.V(V)) f(.*);
 else if(V==2)lane2 #(.V(2)) m(.*);
 else lane1 #(.V(V-2)) issue_probe(.*);
endmodule''')
 (src/'probe.sv').write_text('\n'.join(modules))
 shutil.copyfile(base/'shell.sv',d/'shell.sv')

def impl(directory, count=4):
    """Implement the bank with both directives and protect earlier runs."""
    log = directory/'console.log'
    if any((directory/name).exists() for name in ['optimized.dcp','Default','Explore','done.txt']):
        raise FileExistsError(directory)
    vivado = Path(os.environ['LLJYD_VIVADO_BIN'])/'vivado.bat'
    cmd = [str(vivado), '-mode', 'batch', '-source', str(base/'bank.tcl'),
           '-tclargs', directory.as_posix(), '09', 'xc7z020clg400-2', '5', *map(str,range(count))]
    env = dict(os.environ, TEMP=str(directory), TMP=str(directory))
    start = time.monotonic()
    with log.open('xb') as output:
        rc = subprocess.run(cmd, cwd=directory, stdout=output, stderr=output, env=env).returncode
    (directory/'done.txt').write_text(f'exit {rc} elapsed {time.monotonic()-start:.2f}')
    if rc or 'BATCH_DONE' not in log.read_text(errors='replace').splitlines():
        raise RuntimeError(log)

if __name__=='__main__':
 d=art/'cut3'
 if sys.argv[1]=='emit':emit(d)
 elif sys.argv[1]=='impl':impl(d, count=5)
 else:raise ValueError(sys.argv)
