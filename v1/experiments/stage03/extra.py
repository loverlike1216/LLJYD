"""Supplementary test-only variants use the same shell, C++ scoreboard and XSIM bench."""
import sys,os,struct,datetime,subprocess,runpy,json,hashlib,time,shlex
from pathlib import Path
base=Path(__file__).resolve().parent;v=base.parents[1];local=v/'env/.local'
ms=local/'msys64';viv=Path(os.environ['LLJYD_VIVADO_BIN'])
kind=sys.argv[1]
links={'04/late':[(2,'m8'),(4,'commit_q')],'08/memory':[(5,'cache'),(6,'translate'),(8,'bridge')]}
links['04/drain_late']=links['04/late']
assert kind in ['05/wb','04/guard',*links]
name=kind.split('/')[1]
variant=int(sys.argv[2]) if len(sys.argv)>2 else 0
assert variant==0 or (kind in ('04/late','04/drain_late') and variant==1)
src=base/('poc-'+kind)
root=v/'artifacts/stage03/r1'/('poc-'+kind.split('/')[0])/(kind.split('/')[1]+'-'+datetime.datetime.now().strftime('%H%M%S-%f'))
root.mkdir();os.chdir(root);print(root,flush=True)
os.environ.update(TEMP=str(root),TMP=str(root),MSYSTEM='UCRT64',CHERE_INVOKING='1')
calls=[]
def call(k,argv,marker='',code=0):
 p=Path(k+'.log');start=time.monotonic()
 with p.open('wb') as f:r=subprocess.run(list(map(str,argv)),stdout=f,stderr=f)
 s=p.read_text(errors='replace')
 calls.append(dict(cmd=list(map(str,argv)),rc=r.returncode,sec=time.monotonic()-start,sha=hashlib.sha256(p.read_bytes()).hexdigest(),log=str(p.resolve().relative_to(root))))
 Path('commands.json').write_text(json.dumps(calls,indent=2))
 if r.returncode!=code or marker not in s:raise RuntimeError(s[-1200:])
 if k=='xsim' and any(line.startswith(('Error:','ERROR:','Fatal:')) for line in s.splitlines()):
  raise RuntimeError(s[-1200:])
 print(k,r.returncode,flush=True)
def unix(p):
 s=p.as_posix()
 return shlex.quote('/'+s[0].lower()+s[2:])
design=src/'src/probe.sv'
if kind in links:
 # Namespace the existing probes without editing their interfaces or data paths.
 design=root/'link.sv'
 units=[]
 for n,unit in links[kind]:
  rtl=base/f'poc-{n:02}/src/probe.sv'
  if name=='drain_late' and n==4:
   rtl=v/'artifacts/stage03/r1/drain/poc-09/src/probe.sv'
  t=rtl.read_text()
  assert t.count('module probe #')==1
  units.append(t.replace('module probe #','module '+unit+' #'))
 harness='late' if name=='drain_late' else name
 design.write_text('\n'.join(units+[(base/'links'/(harness+'.sv')).read_text()]))
 Path('link.json').write_text(json.dumps(dict(name=name,V=variant,sha=hashlib.sha256(design.read_bytes()).hexdigest())))
sv=unix(design)+' '+unix(base/'bench.sv')
flags=f'--assert --top-module bench -GV={variant} --timescale 1ns/1ps -Wno-fatal {sv}'
call('lint',[ms/'usr/bin/bash.exe','-lc','verilator --lint-only '+flags])
call('build',[ms/'usr/bin/bash.exe','-lc',f'verilator --cc --exe --build -j 3 --trace-vcd {flags} -CFLAGS "-std=c++17 -DVL_TIME_CONTEXT" -MAKEFLAGS PYTHON3={shlex.quote(Path(sys.executable).as_posix())} {unix(base/"driver.cpp")}'])
exe=root/'obj_dir/Vbench.exe'
os.environ['PATH']=str(ms/'ucrt64/bin')+';'+os.environ['PATH']
for i in range(3):
 seed=20300+int(kind[:2])+i
 sub=root/str(seed);sub.mkdir();os.chdir(sub)
 with open('vectors.bin','wb') as vec,open('sample.txt','w') as xs:
  def group(g,n,records):
   vec.write(struct.pack('<II',g,n));j=0
   for record in records:
    b=struct.pack('<6IQ',*record);vec.write(b)
    if g==0 and j<256:xs.write(b[:24][::-1].hex()+' '+b[24:][::-1].hex()+'\n')
    j+=1
   assert j==n
  runpy.run_path(str(base/'links/ref.py' if kind in links else src/'tb/ref.py'),init_globals=dict(seed=seed,group=group,name=name))
 call('negative',[exe,1,0,seed,1,1],'MISMATCH',3)
 for stress in (0,1):call(f'run{stress}',[exe,0,stress,seed,1,1],'RTL_MATCH')
 if i==0:
  Path('xtb.sv').write_text((base/'xsim.sv').read_text().replace(chr(96)+'VARIANT',str(variant)))
  call('xvlog',[viv/'xvlog.bat','-sv',design,'xtb.sv'])
  call('xelab',[viv/'xelab.bat','xtb','-s','snapshot'])
  call('xsim',[viv/'xsim.bat','snapshot','-runall'],'XSIM_MATCH')
if kind in links:
 print('LINK_SIM_COMPLETE',name,variant)
 sys.exit(0)
os.chdir(root)
os.environ['PATH']=os.environ['PATH'].split(';',1)[1]
call('console',[viv/'vivado.bat','-mode','batch','-source',base/'route.tcl','-tclargs',base.as_posix(),kind,'xc7z020clg400-2','5','0'],'BATCH_DONE')
for st in ['Default','Explore']:assert (root/'v0'/st/'routed.dcp').exists()
print('EXTRA_COMPLETE')
