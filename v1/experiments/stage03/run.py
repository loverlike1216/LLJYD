"""Stage 03 laboratory runner. Inputs and output directories are local to this version."""
import hashlib,json,os,runpy,subprocess,sys,time,shlex,struct,datetime
from pathlib import Path
base=Path(__file__).resolve().parent
v=base.parents[1]
local=v/'env/.local'
ms=local/'msys64'
viv=Path(os.environ['LLJYD_VIVADO_BIN'])
n,seed,part,period,mode,count,*variants=sys.argv[1:]
assert n in [f'{i:02}' for i in range(1,9)]
poc=base/f'poc-{n}'
art=v/'artifacts/stage03/r1'
key=datetime.datetime.now().strftime('%m%d-%H%M%S-%f')
root=art/poc.name/key
if not root.resolve().is_relative_to(v):raise RuntimeError(root)
root.mkdir(parents=True)
os.chdir(root)
print(root,flush=True)
env=dict(os.environ,TEMP=str(root),TMP=str(root),MSYSTEM='UCRT64',CHERE_INVOKING='1',MSYS2_PATH_TYPE='inherit')
env['PATH']=os.pathsep.join(map(str,[ms/'ucrt64/bin',ms/'usr/bin',local/'xpack-riscv-none-elf-gcc-15.2.0-1/bin',env['PATH']]))
commands=[]
def sha(p):
 with open(p,'rb') as f:
  h=hashlib.sha256()
  for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
 return h.hexdigest()
def cmd(k,args,mark='',neg=False,linux=False):
 args=list(map(str,args))
 st=time.monotonic()
 path=Path(k+'.log')
 with path.open('wb') as f:
  r=subprocess.run(args,env=env if linux else dict(os.environ,TEMP=str(root),TMP=str(root)),stdout=f,stderr=subprocess.STDOUT)
 out=path.read_text(errors='replace')
 ok=r.returncode==(3 if neg else 0) and mark in out and 'ROUTE_ERROR ' not in '\n'.join(x for x in out.splitlines() if not x.startswith('#'))
 commands.append(dict(dir=str(Path.cwd().relative_to(root)),cmd=args,code=r.returncode,marker=mark,seconds=round(time.monotonic()-st,3),log=path.name,sha=sha(path),ok=ok))
 (root/'commands.json').write_text(json.dumps(commands,indent=2))
 print(k,r.returncode,ok,flush=True)
 if not ok:raise RuntimeError(out[-1700:])
def bash(k,line):
 cmd(k,[ms/'usr/bin/bash.exe','-lc',line],linux=True)
def unix(p):
 s=Path(p).resolve().as_posix()
 return '/'+s[0].lower()+s[2:]
src=sorted((poc/'src').glob('*.sv'))
if n=='07':src+=sorted((base/'poc-03/src').glob('*.sv'))
sources=src+[base/f for f in ['run.py','route.tcl','shell.sv','bench.sv','driver.cpp','xsim.sv']]+list((poc/'tb').glob('*.*'))
if n=='07': sources+=list((base/'poc-03/tb').glob('*.*'))
meta={'args':sys.argv[1:],'sources':{str(x.relative_to(v)):sha(x) for x in sources if x.is_file()}}
(root/'inputs.json').write_text(json.dumps(meta,indent=2))
if mode in ('sim','all','vectors','fast'):
 sys.path.insert(0,str(base))
 for variant in variants:
  wd=root/('v'+variant)
  wd.mkdir();os.chdir(wd)
  with open('vectors.bin','wb') as vec,open('sample.txt','w') as subset:
   def group(g,total,records):
    vec.write(struct.pack('<II',g,total));i=0
    for a,b,c,op,e,f,y in records:
     pack=struct.pack('<6IQ',a,b,c,op,e,f,y)
     vec.write(pack)
     if g==0 and i<256:subset.write(pack[:24][::-1].hex()+' '+pack[24:][::-1].hex()+'\n')
     i+=1
    if i!=total:raise ValueError((g,i,total))
   runpy.run_path(str(poc/'tb/ref.py'),init_globals=dict(group=group,V=int(variant),seed=int(seed),count=int(count),local=local,base=base,cmd=cmd,bash=bash,unix=unix))
  (wd/'vectors.sha256').write_text(sha('vectors.bin'))
  if mode=='vectors':continue
  if mode=='fast' and os.environ.get('LLJYD_REUSE'):
   prev=Path(os.environ['LLJYD_REUSE']).resolve()
   assert prev.is_relative_to(art/poc.name) and json.loads((prev/'inputs.json').read_text())['sources']==meta['sources']
   exe=prev/wd.name/'obj_dir/Vbench.exe'
   assert exe.is_file()
   for stress in (0,1):
    for h,j in ([(1,1),(3,2),(2,5)] if n=='08' else [(1,1)]):
     cmd(f'run-{stress}-{h}-{j}',[exe,0,stress,seed,h,j,n],'RTL_MATCH',linux=True)
   continue
  sv=' '.join(shlex.quote(unix(s)) for s in src+[base/'bench.sv'])
  opt=f'--assert --top-module bench -GV={variant} --timescale 1ns/1ps -Wno-fatal'
  bash('lint',f'verilator --lint-only {opt} {sv}')
  py=shlex.quote('PYTHON3='+Path(sys.executable).as_posix())
  bash('build',f'verilator --cc --exe --build -j 4 --trace-vcd {opt} -CFLAGS "-std=c++17 -DVL_TIME_CONTEXT" -MAKEFLAGS {py} {sv} {shlex.quote(unix(base/"driver.cpp"))}')
  exe=wd/'obj_dir/Vbench.exe'
  if not exe.exists():exe=exe.with_suffix('')
  cmd('negative',[exe,1,0,seed,1,1],'MISMATCH',True,True)
  for stress in (0,1):
   for h,j in ([(1,1),(3,2),(2,5)] if n=='08' else [(1,1)]):
    cmd(f'run-{stress}-{h}-{j}',[exe,0,stress,seed,h,j,n],'RTL_MATCH',linux=True)
  if mode=='fast':continue
  Path('xtb.sv').write_text((base/'xsim.sv').read_text().replace(chr(96)+'VARIANT',variant))
  cmd('xvlog',[viv/'xvlog.bat','-sv',*src,'xtb.sv'])
  cmd('xelab',[viv/'xelab.bat','xtb','-debug','typical','-s','snapshot'])
  cmd('xsim',[viv/'xsim.bat','snapshot','-runall'],'XSIM_MATCH')
  os.chdir(root)
if mode in ('route','all'):
 cmd('console',[viv/'vivado.bat','-mode','batch','-source',base/'route.tcl','-tclargs',base.as_posix(),n,part,period,*variants],'BATCH_DONE')
 for variant in variants:
  for strategy in ('Default','Explore'):
   assert (root/('v'+variant)/strategy/'routed.dcp').is_file()
