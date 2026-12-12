"""Read-only public report consistency check. No local EDA installation required."""
import csv,math,hashlib,re,sys
from pathlib import Path
v=Path(__file__).resolve().parents[2];r=v/'reports/stage03/revision'
def read(p):
 with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
t=0;negative=0;positive=0;traces=0
rows=read(r/'SUMMARY.csv')
assert len(rows)==32
for i,n in enumerate([4,4,1,6,4,2,6,1],1):
 d=r/f'poc-{i:02}'
 runs=read(d/'runs.csv')
 assert len(runs)==n*3*(6 if i==8 else 2)
 assert set(int(x['seed']) for x in runs)==set(range(20300+i,20303+i))
 t+=sum(int(x['matched']) for x in runs)
 data=read(d/'results.csv')
 for x in data:assert 0<int(x['n'])<=int(x['cycles']) and int(x['Lmin'])>=1
 for h in read(d/'latency.csv'):
  group=next(x for x in data if h['V']==x['V'] and h['group']==x['group'] and x['mode']=='0-1-1')
  assert sum(int(t.split(':')[1]) for t in h['hist'].split(','))==int(group['n'])
 events=read(d/'evidence.csv')
 negative+=sum(x['log']=='negative.log' and x['exit']=='3' for x in events)
 positive+=sum(x['log']=='xsim.log' and x['exit']=='0' for x in events)
 traces+=sum(x['log']=='sample.vcd' for x in events)
 for x in events+read(d/'implementation_hashes.csv'):assert re.fullmatch(r'[a-f0-9]{64}',x['sha256'])
 physical=read(d/'physical.csv')
 for x in [x for x in rows if int(x['poc'])==i]:
  relevant=[p for p in physical if p['V']==x['V'] and (i!=8 or p['batch']=='impl2')]
  assert len(relevant)==2 and all(p['route_errors']=='0' and not p['checks'] for p in relevant)
  assert {p['strategy'] for p in relevant}=={'Default','Explore'}
  for name in ['WNS','TNS','WHS','THS','WPWS','TPWS']:
   assert float(x[name])==min(float(p[name]) for p in relevant)
  for name in ['LUT','FF','RAMB36eq','DSP']:assert float(x[name])==max(float(p[name]) for p in relevant)
  if float(x['WHS'])<0:assert not x['met_ns']
assert t==163274034 and negative==positive==28 and traces>=28
recovery=read(r/'poc-01/recovery.csv')
assert len(recovery)==18 and sum(int(x['count']) for x in recovery)==3*327936
assert max(int(x['max_gap']) for x in recovery)<=6
assert sum(int(x['n']) for x in read(r/'poc-03/testfloat.csv'))==31747632
assert len(read(r/'poc-08/software.csv'))==9
for x in read(r/'PAIRS.csv'):
 factor=int(x['test_cycles'])/int(x['base_cycles'])
 assert math.isclose(factor,float(x['cycle_ratio']))
 if x['time_ratio']:assert math.isclose(factor*float(x['test_ns'])/float(x['base_ns']),float(x['time_ratio']))
 else:assert not(x['test_ns'] and x['base_ns'])
for x in read(r/'poc-05/stimulus.csv'):
 assert all(y['input_sha256']==x['input_sha256'] for y in read(r/'poc-05/stimulus.csv') if x['seed']==y['seed'])
for p in r.rglob('*.md'):
 for ref in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
  if '://' not in ref:assert (p.parent/ref.split('#')[0]).exists(),(p,ref)
print('REPORTS_CONSISTENT',t,'responses',negative,'negative tests',positive,'XSIM samplesets',len(rows),'physical variants')
extra=read(r/'SUPPLEMENT_SIM.csv')
assert len(extra)==141 and len(read(r/'CUT_PHYSICAL.csv'))==10
assert len(read(r/'CHANGE.csv'))==32 and len(read(r/'QUEUE_PHYSICAL.csv'))==8
assert all(x['n']=='16640' for x in extra if x['unit'] in ('late','memory'))
assert sum(int(x['n']) for x in extra if x['unit'] in ('late','memory'))==299520
for unit in ('late','drain_late'):
 linked=[(x['V'],x['seed'],x['stress'],x['n'],x['vectors']) for x in extra if x['unit']==unit]
 assert len(linked)==12
 if unit=='late':reference=linked
 else:assert linked==reference
assert sum(x['seed']=='TestFloat' for x in extra)==3
for bank in ['CUT','PARALLEL','QUEUE','SLOT','DRAIN']:
 variants=5 if bank=='CUT' else 4
 physical=read(r/(bank+'_PHYSICAL.csv'))
 assert len(physical)==variants*2
 for i in range(variants):
  assert {p['strategy'] for p in physical if int(p['V'])==i}=={'Default','Explore'}
 if bank in ('QUEUE','SLOT','DRAIN'):
  pairs=read(r/(bank+'_PAIRS.csv'))
  assert len(pairs)==15
  for row in pairs:
   ratio=int(row['test_cycles'])/int(row['base_cycles'])
   assert math.isclose(ratio,float(row['cycle_ratio']))
   if row['time_ratio']:
    assert math.isclose(ratio*float(row['test_ns'])/float(row['base_ns']),float(row['time_ratio']))
   else:assert not(row['test_ns'] and row['base_ns'])
assert sum(int(x['n']) for x in read(r/'AUX_RESULTS.csv'))==2175936
assert len(read(r/'EXTRA_PHYSICAL.csv'))==12
netlists=read(r/'FPU_NETLIST.csv')
assert len(netlists)==2 and {x['strategy'] for x in netlists}=={'Default','Explore'}
assert {x['samples'] for x in netlists}=={'1448'} and len({x['stimulus'] for x in netlists})==1
faults=read(r/'CANCEL_FAULTS.csv')
assert {x['V'] for x in faults}=={'0','1'} and all(x['index']=='4' and x['actual']!=x['expected'] for x in faults)
if '--local' in sys.argv:
 # A host with raw logs can additionally check every published SHA against its file.
 art=v/'artifacts/stage03/r1'
 def raw(p,h):
  a=hashlib.sha256()
  with p.open('rb') as f:
   for z in iter(lambda:f.read(1048576),b''):a.update(z)
  assert a.hexdigest()==h,p
 count=0
 for i in range(1,9):
  d=r/f'poc-{i:02}'
  for x in read(d/'evidence.csv'):
   raw(art/d.name/x['run']/('v'+x['V'])/x['log'],x['sha256']);count+=1
  for x in read(d/'implementation_hashes.csv'):
   raw(art/d.name/x['file'],x['sha256']);count+=1
 for x in read(r/'EXTRA_HASHES.csv')+read(r/'REVISION_HASHES.csv'):
  raw(art/x['file'],x['sha256']);count+=1
 print('LOCAL_HASHES_MATCH',count)
