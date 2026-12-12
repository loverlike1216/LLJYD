"""Pair runs at identical cycles and at strictly met routed STA grid points."""
import csv,re,hashlib,statistics,json,math,sys
from pathlib import Path
v=Path(__file__).resolve().parents[2];art=v/'artifacts/stage03/r1';reports=v/'reports/stage03/revision'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def dump(p,data):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
def csvrows(p):return list(csv.DictReader(p.open()))
extra=[];trip=[]
for p in sorted((art/'refine2').glob('*.rpt')):
 s=p.read_text(errors='replace')
 if p.name.startswith('cq-'):
  _,strategy,ns=p.stem.split('-')
  for lane in range(6):
   vals=re.search('^c'+str(lane)+r'\s+([-\d.]+\s+[-\d.]+\s+\d+\s+\d+\s+[-\d.]+.+)$',s,re.M)[1].split()
   extra.append(dict(V=lane,ns=ns,strategy=strategy,**dict(zip(['WNS','TNS','WHS','THS','WPWS','TPWS'],[vals[i] for i in [0,1,4,5,8,9]])),sha256=sha(p)))
 else:
  trip.append(dict(path=p.name,slack=re.search(r'Slack \(\w+\)\s*:\s*([-\d.]+)ns',s)[1],source=re.search(r'Source:\s+(\S+)',s)[1],destination=re.search(r'Destination:\s+(\S+)',s)[1],sha256=sha(p)))
assert len(extra)==84 and len(trip)==6
dump(reports/'poc-04/refine.csv',extra);dump(reports/'poc-01/critical.csv',trip)
total=0;records=[];times={}
for i in range(1,9):
 d=reports/f'poc-{i:02}'
 def read(name):
  return [r for r in csvrows(d/(name+'.csv')) if i!=8 or r.get('batch','impl2')=='impl2']
 total+=sum(int(r['matched']) for r in read('runs'))
 if not (d/'physical.csv').exists():continue
 phys=read('physical')
 sweeps=read('sweep')+([dict(x,V=str(x['V'])) for x in extra] if i==4 else [])
 for variant in sorted(set(r['V'] for r in phys),key=int):
  pair=[r for r in phys if r['V']==variant]
  def fits(row):return all(float(row[k])>=0 for k in ('WNS','TNS','WHS','THS','WPWS','TPWS'))
  def clock_set(strategy):
   return {float(r.get('ns','5')) for r in sweeps+pair if r['strategy']==strategy and r['V']==variant and fits(r)}
  met=clock_set('Default')&clock_set('Explore')
  best=min(met) if met else None
  times[i,int(variant)]=best
  records.append(dict(poc=i,V=variant,strategies=len(pair),**{k:min(float(r[k]) for r in pair) for k in ['WNS','TNS','WHS','THS','WPWS','TPWS']},**{k:max(float(r[k]) for r in pair) for k in ['LUT','FF','RAMB36eq','DSP']},met_ns=best))
dump(reports/'SUMMARY.csv',records)
print('Retirements',total)
for r in records:
 print(r['poc'],r['V'],r['WNS'],r['WHS'],r['met_ns'],r['LUT'])
def group(i,a,g):
 return next(r for r in csvrows(reports/f'poc-{i:02}/results.csv') if int(r['V'])==a and r['mode']=='0-1-1' and int(r['group'])==g)
def cycles(i,a,gs):return sum(int(group(i,a,g)['cycles']) for g in gs)
def pair(i,a,b,gs):
 c=cycles(i,a,gs);d=cycles(i,b,gs);x=times.get((i,a));y=times.get((i,b))
 return dict(poc=i,base=a,test=b,groups='+'.join(map(str,gs)),base_cycles=c,test_cycles=d,cycle_ratio=d/c,base_ns=x,test_ns=y,time_ratio=d*y/(c*x) if x and y else None)
pairs=[]
for i,a,vs,groups in [(1,1,[0,2,3],[[1],[2],[3],[4],[5]]),(2,0,[1,2,3],[[2],[6,7,8,9],[10]]),(4,0,[1,2,3],[[1],[2],[3],[4]]),(4,1,[4,5],[[4],[5],[4,5]]),(5,1,[0,2,3],[[k*100+10] for k in [1,8,32,80]]),(7,0,[1,2,3,4,5],[[7],[8],[7,8],[30]])]:
 for b in vs:
  for gs in groups:pairs.append(pair(i,a,b,gs))
dump(reports/'PAIRS.csv',pairs)
for b in [1,2,3]:
 r=[pair(4,0,b,[g]) for g in (1,2,3)]
 print(b,statistics.geometric_mean([x['cycle_ratio'] for x in r]),[x['time_ratio'] for x in r])
 if all(x['time_ratio'] for x in r):print('time GM',statistics.geometric_mean([x['time_ratio'] for x in r]))
# Only the six stimulus words are common between cache runs. Remove the hit oracle.
cache=reports/'poc-05'
rows=[]
for r in csvrows(cache/'runs.csv'):
 if r['mode']!='0-1-1':continue
 p=art/'poc-05'/r['run']/('v'+r['V'])/'vectors.bin'
 import struct
 h=hashlib.sha256()
 with p.open('rb') as f:
  while hdr:=f.read(8):
   h.update(hdr)
   g,n=struct.unpack('<II',hdr)
   buf=f.read(n*32)
   assert len(buf)==n*32
   for j in range(24):h.update(buf[j::32])
 rows.append(dict(seed=r['seed'],V=r['V'],input_sha256=h.hexdigest()))
for seed in set(r['seed'] for r in rows):assert len(set(r['input_sha256'] for r in rows if r['seed']==seed))==1
dump(cache/'stimulus.csv',rows)
