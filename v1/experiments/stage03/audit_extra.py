"""Check actual supplementary evidence and retain only paths relative to local artifact root."""
import json,sys,hashlib,re,math,csv
from pathlib import Path
from collect import art,report,text,digest,times,resources,table
records=[];phys=[];statuses=[]
def add(f):
 records.append(dict(file=f.relative_to(art).as_posix(),sha256=digest(f)))
def routed(d):
 for st in ['Default','Explore']:
  wd=d/st
  res=resources(wd/'hier.rpt')
  assert 'routing errors' in text(wd/'route.rpt') and re.search(r'routing errors\.+\s*:\s*0\s*:',text(wd/'route.rpt'))
  for lane,usage in res.items():
   val=times(text(wd/'timing.rpt'),'all' if lane<0 else 'c'+str(lane))
   phys.append(dict(run=d.relative_to(art).as_posix(),strategy=st,lane=lane,**dict(zip(['WNS','TNS','WHS','THS','WPWS','TPWS','LUT','FF','RAMB36eq','DSP','dut_lut','dut_ff'],val+usage))))
  for f in [wd/'routed.dcp',*sorted(wd.glob('*.rpt'))]:add(f)
def local(n):return art/f'poc-{n:02}'
def latest(n,pattern):return max(local(n).glob(pattern),key=lambda x:x.stat().st_mtime_ns)
for n,slug in [(4,'guard'),(5,'wb')]:
 d=latest(n,slug+'-*')
 assert 'BATCH_DONE' in text(d/'console.log')
 for j in range(3):
  run=d/str(20300+n+j)
  for k in [0,1]:
   p=run/f'run{k}.log'
   assert 'RTL_MATCH' in text(p);add(p)
  assert 'MISMATCH' in text(run/'negative.log')
  add(run/'vectors.bin');add(run/'negative.log');add(run/'sample.vcd')
  if not j:
   assert re.search(r'XSIM_MATCH\s+256',text(run/'xsim.log'))
   add(run/'xsim.log')
 add(d/'console.log');add(d/'commands.json')
 routed(d/'v0')
if (local(3)/'slices/done.txt').exists():
 routed(local(3)/'slices')
 add(local(3)/'slices/poc-03/src/probe.sv')
elif '--verify' in sys.argv:raise RuntimeError('isolated cones not finished')
d=latest(3,'testfloat-*')
assert 'RTL_MATCH 31747632' in text(d/'run.log')
assert digest(d/'vectors.bin')==text(d/'vectors.sha256')
add(d/'run.log');add(d/'commands.json');add(d/'vectors.sha256')
slow=[]
for f in sorted(d.glob('slow*.log')):
 num=int(re.search(r'In (\d+) tests, no errors found',text(f))[1])
 assert num>=4096
 slow.append(dict(op=f.stem[4:],tested=num,sha256=digest(f)))
assert len(slow)==13
table(report/'poc-03/slow.csv',slow)
summaries=[]
for line in text(d/'run.log').splitlines():
 if not re.match(r'^1\d{3} n=',line):continue
 r=dict(x.split('=') for x in line.split()[1:])
 group=int(line.split()[0])-1000
 summaries.append(dict(op=group//10,rm=group%10,n=r['n'],cycles=r['cycles'],latency=r['latency']))
assert len(summaries)==53 and sum(int(r['n']) for r in summaries)==31747632
table(report/'poc-03/testfloat.csv',summaries)
for n,slug in [(2,'spike'),(6,'atomic')]:
 d=latest(n,slug+'-*')
 assert not any(c['rc'] for c in json.loads(text(d/'commands.json')))
 addr=re.search(r'(?m)^([0-9a-f]+)\s+\S\s+tohost$',text(d/'nm.log'))[1]
 trace=text(d/'check.trace')
 assert f'mem 0x{addr} 0x00000001' in trace
 if n==2:
  for op in 'mul mulh mulhsu mulhu div divu rem remu'.split():
   assert len(re.findall(r'\) '+op+r'\s+',trace))==1024
 else:
  assert len(re.findall(r'\) amo\w+\.w\s+',trace))==1024
  print('Spike LR/SC retries',len(re.findall(r'\) sc\.w\s+',trace))-2048)
 for f in ['commands.json','check.trace','check.S','check.elf']:add(d/f)
d=latest(8,'endian-*')
assert 'MISMATCH group=0 index=1024' in text(d/'endian.log');add(d/'endian.log')
for line in text(art/'edges.log').splitlines():
 n,name,source,var,mode,count,h1,h2=line.split()
 d=local(int(n))/name
 assert digest(d/'vectors.bin')==h1
 f=d/f'v{var}-{mode}.log'
 assert digest(f)==h2 and 'RTL_MATCH '+count in text(f);add(f)
add(art/'edges.log')
for n,batch in enumerate(['impl1','impl2','bank1','bank2','bank2','bank1','bank1','impl2'],1):
 root=local(n)/batch
 if not (root/'done.txt').exists() and '--verify' not in sys.argv:continue
 assert 'exit 0' in text(root/'done.txt') and 'BATCH_DONE' in text(root/'console.log')
 for p in ['done.txt','console.log']:add(root/p)
 if n==8:
  for st in ['Default','Explore']:
   wd=root/'v0'/st
   assert not re.search('^CDC-\\d+ +Critical',text(wd/'cdc.rpt'),re.M)
   assert 'Slack (MET)' in text(wd/'skew.rpt') and 'Slack (VIOLATED)' not in text(wd/'skew.rpt')
for tag in ['r5.log','r5fix.log','r7268.log','r341.log','software.log','refine2/console.log']:
 if (art/tag).exists():add(art/tag)
def series(f):
 return [local(5)/s.split('\\')[-1] for s in text(f).splitlines() if s.startswith('05 ')]
if (art/'r5.log').is_file() and (art/'r5fix.log').is_file() and '--verify' in sys.argv:
 old=series(art/'r5.log');new=series(art/'r5fix.log')
 assert len(old)==len(new)==3
 for p,q in zip(old,new):
  for j in range(4):
   for file in ['vectors.sha256','run-0-1-1.log','run-1-1-1.log']:
    assert digest(p/f'v{j}'/file)==digest(q/f'v{j}'/file)
 print('05 unchanged full stream and cycles for 3 seeds x 4 variants x 2 ready modes')
table(report/'EXTRA_HASHES.csv',records);table(report/'EXTRA_PHYSICAL.csv',phys)
print('verified extra records',len(records),'physical rows',len(phys))
