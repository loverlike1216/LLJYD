"""Additional bounded counterexamples and stale-map tests on actual Verilated objects."""
from pathlib import Path
import struct,subprocess,json,os,hashlib,datetime
v=Path(__file__).resolve().parents[2]
art=v/'artifacts/stage03/r1'
dest=v/'reports/stage03/revision'
log=(art/'r768.log').read_text()
def run(n,items):
 root=art/f'poc-{n:02}'
 runid=next(x[1].split('\\')[-1] for x in (s.split(' ',1) for s in log.splitlines()) if x[0]==f'{n:02}' and x[1].startswith(str(20300+n)))
 out=root/('edges-'+datetime.datetime.now().strftime('%H%M%S-%f'))
 out.mkdir()
 raw=struct.pack('<II',98,len(items))+b''.join(struct.pack('<6IQ',*x) for x in items)
 (out/'vectors.bin').write_bytes(raw)
 env=dict(os.environ,TEMP=str(out),TMP=str(out))
 env['PATH']=str(v/'env/.local/msys64/ucrt64/bin')+';'+env['PATH']
 for var in [0,1] if n==6 else [0]:
  for mode in [0,1]:
   exe=root/runid/f'v{var}/obj_dir/Vbench.exe'
   argv=[str(exe),'0',str(mode),'20306' if n==6 else '20308','1','1',str(n)]
   r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=out,env=env)
   (out/f'v{var}-{mode}.log').write_bytes(r.stdout)
   assert r.returncode==0 and b'RTL_MATCH' in r.stdout,r.stdout[-350:]
   print(n,out.name,runid,var,mode,len(items),hashlib.sha256(raw).hexdigest(),hashlib.sha256(r.stdout).hexdigest())
# A clean mapping cached with D=0 changes underneath an S/U store.
# Recheck must first observe a mismatch, then reload the replacement PTE.
seq=[]
for i in range(4096):
 va=(i<<12)|0x3c
 a=1+i%400
 b=a+512
 seq.append((va,1,(a<<10)|0x57,128,0,0,(a<<12)|0x3c))
 if i%2:
  seq.append((va,1,(b<<10)|0x53,516,0,0,1<<34))
 else:
  seq.append((va,1,(b<<10)|0x57,516,0,0,(b<<12)|0x3c|(1<<38)))
 seq.append((va,1,(a<<10)|0x57,128,0,0,(a<<12)|0x3c))
run(6,seq)
# All UART byte codes. Repeated writes over the low word boundary with snapshots.
seq=[]
for k in range(2048):
 x=k%256;dt=k%255+1
 seq.append((x,0,0,1,0,0,x))
 t=(k<<32)+0xfffffff0
 seq.append((t&0xffffffff,k,dt,2,0,0,t+dt))
run(8,seq)
