"""Rebuild, replay the identical three seeds and alternate simulator for each new lane."""
import os, time, sys, subprocess, hashlib, shutil, json
from pathlib import Path
from build import art, base
v=base.parents[1];local=v/'env/.local';ms=local/'msys64'
viv=Path(os.environ['LLJYD_VIVADO_BIN'])
def unix(p):
 s=p.as_posix()
 return "'/"+s[0].lower()+s[2:]+"'"
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
queue=sys.argv[1] in ('queue','slot','drain')
parallel=sys.argv[1]=='parallel2'
root=art/(sys.argv[1] if parallel or queue else 'cut3')
design=root/'poc-09/src/probe.sv'
os.environ.update(MSYSTEM='UCRT64',CHERE_INVOKING='1')
env=dict(os.environ)
env['PATH']=str(ms/'ucrt64/bin')+';'+env['PATH']
for lane in map(int,sys.argv[2 if queue or parallel else 1:]):
 n,original=(4,lane) if queue else [(3,0),(3,0),(2,2),(1,1),(1,2)][lane]
 sources=(art/('r45.log' if queue else 'r3.log' if n==3 else 'r21.log')).read_text()
 paths=[Path(s.split(' ',2)[2])/f'v{original}' for s in sources.splitlines() if s.startswith(f'{n:02} ')]
 assert len(paths)==3
 wd=root/f'v{lane}';wd.mkdir();os.chdir(wd)
 commands=[]
 def run(k,args,mark='',code=0,usepath=False):
  p=Path(k+'.log');start=time.monotonic()
  with p.open('wb') as f:
   r=subprocess.run(list(map(str,args)),stdout=f,stderr=f,env=dict(env if usepath else os.environ,TEMP=str(wd),TMP=str(wd)))
  commands.append(dict(source=sha(design),log=str(p.resolve().relative_to(wd)),rc=r.returncode,seconds=round(time.monotonic()-start,3),sha=sha(p),args=list(map(str,args))))
  (wd/'commands.json').write_text(json.dumps(commands,indent=2))
  t=p.read_text(errors='replace')
  if r.returncode!=code or mark not in t:raise RuntimeError((p,r.returncode,t[-1200:]))
  if k=='xsim' and any(line.startswith(('Error:','ERROR:','Fatal:')) for line in t.splitlines()):
   raise RuntimeError((p,t[-1200:]))
  print(lane,k,r.returncode,flush=True)
 flags=f"--assert --top-module bench -GV={lane} --timescale 1ns/1ps -Wno-fatal {unix(design)} {unix(base/'bench.sv')}"
 run('lint',[ms/'usr/bin/bash.exe','-lc','verilator --lint-only '+flags])
 run('build',[ms/'usr/bin/bash.exe','-lc',f"""verilator --cc --exe --build -j 3 --trace-vcd {flags} -CFLAGS "-std=c++17 -DVL_TIME_CONTEXT" -MAKEFLAGS 'PYTHON3={Path(sys.executable).as_posix()}' {unix(base/'driver.cpp')}"""])
 exe=wd/'obj_dir/Vbench.exe'
 if n==3:paths.append(next((art/'poc-03').glob('testfloat-*')))
 for i,src in enumerate(paths):
  seed=20300+n+i;rd=wd/str(seed);rd.mkdir();os.chdir(rd)
  shutil.copyfile(src/'vectors.bin','vectors.bin')
  digest=sha(Path('vectors.bin'))
  assert digest==(src/'vectors.sha256').read_text()
  Path('vectors.sha256').write_text(digest)
  if i==0:run('negative',[exe,1,0,seed,1,1,n],'MISMATCH',3,True)
  for stress in ([0,1] if i<3 else [0]):
   total=31747632 if i==3 else [0,327936,970944,6643616,500256][n]
   run(f'run{stress}',[exe,0,stress,seed,1,1,n],f'RTL_MATCH {total}',usepath=True)
  if i==0:
   shutil.copyfile(src/'sample.txt','sample.txt')
   Path('xtb.sv').write_text((base/'xsim.sv').read_text().replace(chr(96)+'VARIANT',str(lane)))
   run('xvlog',[viv/'xvlog.bat','-sv',design,'xtb.sv'])
   run('xelab',[viv/'xelab.bat','xtb','-s','snapshot'])
   run('xsim',[viv/'xsim.bat','snapshot','-runall'],'XSIM_MATCH')
 print('LANE_REPLAY_DONE',lane,flush=True)
