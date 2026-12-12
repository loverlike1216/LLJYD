"""Tie all extra attempts to inputs, raw output, RTL and timed paths without promoting failed trials."""
import csv, re, json, sys, math, tempfile
from collect import art, report, digest, times, timing_paths, text, table, resources, base
from pathlib import Path
from closure.build import emit
from statistics import geometric_mean

def rows(p):
 with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(name,items):
 assert items
 table(report/(name+'.csv'),items)
def paths(d):
 return sorted(x for x in d.iterdir() if x.is_file())
verified={}
def verify(p):
 value=digest(p)
 verified[p.relative_to(art).as_posix()]=value
 return value

# Complete each referenced run. Check source snapshots against both strategy reports.
for i in range(1,9):
 wd=art/f'poc-{i:02}'/('impl2' if i==8 else 'bank2')
 for line in text(wd/'sources.sha256').splitlines():
  h,file=line.split(' ',1)
  assert digest(base/file.replace(chr(92),'/'))==h.lower(),file
 verify(wd/'sources.sha256')
 for k in ['Default','Explore']:
  t=wd/('v0' if i==8 else '.')/k
  assert 'BATCH_DONE' in text(wd/'console.log') and (t/'routed.dcp').stat().st_size>0
  assert not re.search(r'^\|\s+\S+\s+\|\s+(Error|Critical Warning)\s*\|',text(t/'drc.rpt'),re.M),t

samples=[]
def commands(wd):
 for row in json.loads(text(wd/'commands.json')):
  p=wd/row['log']
  assert row['rc']==(3 if p.name=='negative.log' else 0) and row['sha']==digest(p),p
  if 'source' in row:assert row['source']==digest(art/'cut3/poc-09/src/probe.sv')
 verify(wd/'commands.json')
def simulation(wd,unit,var,seeds,total):
 commands(wd)
 for j,seed in enumerate(seeds):
  d=wd/str(seed)
  h=verify(d/'vectors.bin')
  if (d/'vectors.sha256').exists():assert h==text(d/'vectors.sha256')
  if not j:
   assert re.search(r'XSIM_MATCH\s+256',text(d/'xsim.log'))
   assert 'Fatal:' not in text(d/'xsim.log')
   verify(d/'xsim.log')
  if (d/'negative.log').exists():
   assert 'MISMATCH group=0 index=0' in text(d/'negative.log')
   verify(d/'negative.log')
  else:assert j>0 and unit=='cut'
  assert (d/'sample.vcd').stat().st_size>100
  verify(d/'sample.vcd')
  for mode in ([0] if j==3 else [0,1]):
   f=d/f'run{mode}.log'
   t=text(f)
   count=31747632 if j==3 else total
   assert t.rstrip().endswith('RTL_MATCH '+str(count))
   assert sum(map(int,re.findall(r'^\d+ n=(\d+)',t,re.M)))==count
   samples.append(dict(unit=unit,V=var,seed=seed if j!=3 else 'TestFloat',stress=mode,n=count,vectors=h,log=verify(f)))
for n,name,variants in [(4,'late',[0,1]),(8,'memory',[0])]:
 for variant in variants:
  wd=max((p for p in (art/f'poc-{n:02}').glob(name+'-*') if json.loads(text(p/'link.json'))['V']==variant),key=lambda p:p.name)
  assert verify(wd/'link.sv')==json.loads(text(wd/'link.json'))['sha']
  modules=[(2,'m8'),(4,'commit_q')] if n==4 else [(5,'cache'),(6,'translate'),(8,'bridge')]
  original=[text(base/f'poc-{i:02}/src/probe.sv').replace('module probe #','module '+unit+' #') for i,unit in modules]
  assert text(wd/'link.sv')=='\n'.join(original+[text(base/'links'/(name+'.sv'))])
  simulation(wd,name,variant,range(20300+n,20303+n),16640)

d=art/'cut3'
# Re-derive in a new local directory to guard against an outdated generator.
with tempfile.TemporaryDirectory(dir=art) as tmp:
 emit(Path(tmp))
 for name in ('poc-09/src/probe.sv','shell.sv'):
  assert digest(Path(tmp)/name)==verify(d/name)
for k,(n,var) in enumerate([(3,0),(3,0),(2,2),(1,1),(1,2)]):
 seeds=range(20300+n,20303+n+(n==3))
 simulation(d/f'v{k}','cut',k,seeds,[0,327936,970944,6643616][n])
 for seed in list(seeds)[:3]:
  h=next(r['vectors_sha256'] for r in rows(report/f'poc-{n:02}/runs.csv') if int(r['seed'])==seed and int(r['V'])==var)
  assert h==text(d/f'v{k}'/str(seed)/'vectors.sha256')
 if n==3:assert text(d/f'v{k}/20306/vectors.sha256')==text(next((art/'poc-03').glob('testfloat-*/vectors.sha256')))
write('SUPPLEMENT_SIM',samples)
physical=[];sweep=[]
assert 'exit 0' in text(d/'done.txt') and 'BATCH_DONE' in text(d/'console.log')
verify(d/'console.log');verify(d/'done.txt')
for strategy in ('Default','Explore'):
 wd=d/strategy
 assert re.search(r'nets with routing errors\.+\s*:\s*0\s*:',text(wd/'route.rpt'))
 verify(wd/'routed.dcp')
 for p in wd.glob('*.rpt'):verify(p)
 t=text(wd/'timing.rpt')
 assert not re.search(r'checking \w+ \([1-9]',t)
 info=timing_paths(t)
 for k,res in resources(wd/'hier.rpt').items():
  clk='c'+str(k)
  start,end,delay,logic,_,route,_=info[clk]
  for file in [wd/'timing.rpt',*sorted(wd.glob('sweep-*.rpt'))]:
   period='5' if file.name=='timing.rpt' else file.stem.split('-')[1]
   metrics=dict(zip(['WNS','TNS','WHS','THS','WPWS','TPWS'],times(text(file),clk)))
   sweep.append(dict(V=k,strategy=strategy,period=period,**metrics))
   if period=='5':
    physical.append(dict(V=k,strategy=strategy,**metrics,LUT=res[0],FF=res[1],DSP=res[3],start=start,end=end,delay=delay,logic=logic,route=route))
assert len(physical)==10
write('CUT_PHYSICAL',physical);write('CUT_SWEEP',sweep)
main=rows(report/'SUMMARY.csv')
prior=rows(report.parent/'SUMMARY.csv')
change=[]
for now in main:
 prev=next(x for x in prior if (x['poc'],x['V'])==(now['poc'],now['V']))
 record=dict(poc=now['poc'],V=now['V'],prior_WNS=prev['WNS'],new_WNS=now['WNS'],prior_WHS=prev['WHS'],new_WHS=now['WHS'])
 record.update(WNS_change=round(float(now['WNS'])-float(prev['WNS']),3),timing_met=all(float(now[x])>=0 for x in ['WNS','WHS','TNS','THS','WPWS','TPWS']))
 change.append(record)
write('CHANGE',change)
print('TIMING_MET',sum(x['timing_met'] for x in change),'of',len(change))
for test in ['1','2','3']:
 p=[x for x in rows(report/'PAIRS.csv') if x['poc']=='4' and x['base']=='0' and x['test']==test and x['groups'] in ('1','2','3')]
 assert len(p)==3
 tr=[float(x['time_ratio']) for x in p if x['time_ratio']]
 print('B/A',test,geometric_mean(float(x['cycle_ratio']) for x in p),tr,geometric_mean(tr) if len(tr)==3 else None)
# Prior failed revisions are recorded on this workstation and are not manufactured on replay.
for h in ['closure/v0/20303/run0.log','cut2/v0/20303/xsim.log','debug31/sim.log','debug32/sim.log']:
 if (art/h).exists():verify(art/h)
write('REVISION_HASHES',[dict(file=k,sha256=v) for k,v in sorted(verified.items())])
print('SUPPLEMENT',len(samples),sum(x['n'] for x in samples),'responses',len(verified),'file hashes')
