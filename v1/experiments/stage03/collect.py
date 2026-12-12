"""Archive non-sensitive summaries from simulator/implementation logs. No synthetic results."""
import csv,hashlib,json,re,sys,math
from pathlib import Path
base=Path(__file__).resolve().parent
v=base.parents[1];art=v/'artifacts/stage03/r1';report=v/'reports/stage03/revision'
strict='--verify' in sys.argv
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def table(p,rows):
 if rows:
  with p.open('w',encoding='utf8',newline='') as f:
   w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
   w.writeheader();w.writerows(rows)
def text(p):return p.read_text(errors='replace')
def times(s,clk):
 if clk=='all':
  m=re.search(r'^\s*WNS\(ns\).*\n[ -]+\n([^\n]+)',s,re.M)
 else:m=re.search(r'^'+clk+r'\s+([-\d.]+\s+[-\d.]+\s+\d+\s+\d+\s+[-\d.]+.+)$',s,re.M)
 if not m:raise ValueError(clk)
 vals=m[1].split()
 return [float(vals[i]) for i in [0,1,4,5,8,9]]
def timing_paths(t):
 paths={}
 for part in re.split(r'(?m)^\s*Slack \(',t)[1:]:
  grp=re.search(r'Path Group:\s+(\S+)',part)
  delay=re.search(r'Data Path Delay:\s+([\d.]+)ns\s+\(logic ([\d.]+)ns \(([\d.]+)%\)\s+route ([\d.]+)ns \(([\d.]+)%\)',part)
  if not grp or not delay or grp[1] in paths or 'Path Type:              Setup' not in part:continue
  src=re.search(r'Source:\s+(\S+)',part)[1]
  dst=re.search(r'Destination:\s+(\S+)',part)[1]
  paths[grp[1]]=[src,dst,*delay.groups()]
 return paths
def resources(p):
 lanes={};lane=None
 for line in text(p).splitlines():
  row=[x.strip() for x in line.split('|')[1:-1]]
  if len(row)!=10:continue
  name=row[0]
  if name=='shell' or re.fullmatch(r'lane\d+',name):
   lane=int(name[4:]) if name!='shell' else -1
   lanes[lane]=[int(row[2]),int(row[6]),float(row[7])+int(row[8])/2,int(row[9]),0,0]
  if name=='dut' and lane is not None:lanes[lane][4:]=[int(row[2]),int(row[6])]
 return lanes
def physical(root,dst,number,need):
 rows=[];sweep=[];hashes=[];paths=[]
 for dcp in sorted(root.glob('**/routed.dcp')):
  d=dcp.parent
  if not (d/'drc.rpt').exists():continue
  tag=d.relative_to(root).parts[0]
  if tag not in ['impl1','impl2','bank1','bank2']:continue
  if not (root/tag/'done.txt').exists() and strict:raise ValueError(root/tag)
  s=text(d/'timing.rpt');r=text(d/'route.rpt');drc=text(d/'drc.rpt')
  err=int(re.search(r'nets with routing errors\.+\s*:\s*(\d+)',r)[1])
  issues=['%s=%s'%(k,val) for k,val in re.findall(r'checking (\w+) \((\d+)\)',s) if int(val)>0]
  rules=sorted(set(re.findall(r'^\| (\S+-\d+)\s+\| (?:Warning|Error|Critical Warning)',drc,re.M)))
  cdc=text(d/'cdc.rpt') if (d/'cdc.rpt').exists() else ''
  critical=sum(map(int,re.findall(r'^CDC-\d+\s+Critical\s+(\d+)',cdc,re.M)))
  path=timing_paths(s)
  files=[dcp,*sorted(d.glob('*.rpt'))]
  for f in files:hashes.append(dict(file=f.relative_to(root).as_posix(),sha256=digest(f)))
  for lane,res in resources(d/'hier.rpt').items():
   variant=int(d.parent.name[1:]) if lane<0 else lane
   key=dict(batch=tag,V=variant,strategy=d.name)
   clk='all' if lane<0 else 'c'+str(lane)
   data=times(s,clk)
   limits=list(zip(['WNS','TNS','WHS','THS','WPWS','TPWS'],data))
   resources1=dict(zip(['LUT','FF','RAMB36eq','DSP','dut_lut','dut_ff'],res))
   rows.append(dict(**key,**dict(limits),**resources1,route_errors=err,checks=' '.join(sorted(set(issues))),drc=' '.join(rules),cdc_critical=critical if cdc else ''))
   for group,vals in path.items():
    if lane<0 or group==clk:paths.append(dict(**key,clock=group,**dict(zip(['source','destination','delay_ns','logic_ns','logic_pct','route_ns','route_pct'],vals))))
   for f in sorted(d.glob('sweep-*.rpt')):
    t=times(text(f),clk);period=float(f.stem.split('-')[1])
    sweep.append(dict(**key,ns=period,**dict(zip(dict(limits),t))))
  if strict:
   assert err==0 and 'BATCH_DONE' in text(root/tag/'console.log')
   assert 'exit 0' in text(root/tag/'done.txt')
 table(dst/'physical.csv',rows);table(dst/'sweep.csv',sweep);table(dst/'paths.csv',paths);table(dst/'implementation_hashes.csv',hashes)
 actual=[x for x in rows if number!=8 or x['batch']=='impl2']
 if strict:
  assert len(actual)==2*need and len(paths)>=len(rows) and len(sweep)>=6*len(rows),(number,len(rows),len(paths),len(sweep))
 print(root.name,'routed',len(actual),len(paths),'paths',[(k,min(r['WNS'] for r in actual if r['V']==k),min(r['WHS'] for r in actual if r['V']==k)) for k in sorted(set(r['V'] for r in actual))])
def simulations(root,dst,number,need):
 runs=[];measures=[];files=[];lat=[]
 for f in sorted(art.glob('r*.log')):
  if f.name=='r5.log' and (art/'r5fix.log').is_file():continue
  for n,seed,runid in re.findall(r'(?m)^(\d\d) (\d+) .*?[\\/](\d{4}-\d{6}-\d+)\s*$',text(f)):
   if int(n)!=number or 'MATCH '+runid not in text(f):continue
   run=root/runid
   config=json.loads(text(run/'inputs.json'))
   assert config['args'][1]==seed and config['args'][5]=='0'
   for k,h in config['sources'].items():
    assert digest(v/k)==h,(k,h)
   cmd=json.loads(text(run/'commands.json'))
   for c in cmd:
    assert c['ok'] and (not strict or digest(run/c['dir']/c['log'])==c['sha'])
   for wd in sorted(run.glob('v[0-9]*')):
    variant=int(wd.name[1:])
    k=dict(seed=seed,V=variant,run=runid)
    vecsha=text(wd/'vectors.sha256')
    if strict:assert vecsha==digest(wd/'vectors.bin')
    if int(seed)==20300+number:
     xsim=text(wd/'xsim.log')
     assert re.search(r'XSIM_MATCH\s+256\b',xsim) and not re.search('^(?:Fatal|Error|ERROR):',xsim,re.M)
     assert 'MISMATCH' in text(wd/'negative.log')
     assert (wd/'sample.vcd').stat().st_size>100
    for c in cmd:
     if c['dir']==wd.name:files.append(dict(**k,log=c['log'],exit=c['code'],s=c['seconds'],sha256=c['sha']))
    for f1 in ['sample.vcd','transactions.csv','sample.txt']:
     if (wd/f1).exists():files.append(dict(**k,log=f1,exit='',s='',sha256=digest(wd/f1)))
    logs=list(wd.glob('run-*.log'))
    assert len(logs)==(6 if number==8 else 2)
    for lf in sorted(logs):
     s=text(lf)
     total=int(re.search(r'RTL_MATCH (\d+)',s)[1])
     m=0
     for line in s.splitlines():
      if not re.match(r'\d+ n=',line):continue
      parts=line.split()
      a=dict(b.split('=') for b in parts[1:])
      counts={int(i):int(j) for i,j in (c.split(':') for c in a['latency'].strip(',').split(','))}
      assert sum(counts.values())==int(a['n'])
      m+=int(a['n'])
      if int(seed)==20300+number:
       measures.append(dict(V=variant,mode=lf.stem[4:],group=parts[0],**{i:a[i] for i in ['n','cycles','last_accept','blocked','maxq']},Lmin=min(counts),Lmax=max(counts),Lavg=round(sum(i*j for i,j in counts.items())/int(a['n']),4),events=a['events'].strip(',')))
       if lf.stem=='run-0-1-1':lat.append(dict(V=variant,group=parts[0],hist=a['latency'].strip(',')))
     assert m==total
     runs.append(dict(**k,mode=lf.stem[4:],matched=total,cancel='CANCEL_MATCH 12' in s,vectors_sha256=vecsha))
 table(dst/'runs.csv',runs);table(dst/'results.csv',measures);table(dst/'latency.csv',lat);table(dst/'evidence.csv',files)
 if strict:
  assert len(runs)==need*3*(6 if number==8 else 2)
  if number!=5:
   for seed in set(r['seed'] for r in runs):assert len(set(r['vectors_sha256'] for r in runs if r['seed']==seed))==1
 print('replays',len(runs),'retirements',sum(r['matched'] for r in runs))
if __name__=='__main__':
 for number,need in enumerate([4,4,5,6,4,2,6,1],1):
  slug=f'poc-{number:02}'
  root=art/slug;dst=report/slug;dst.mkdir(exist_ok=True,parents=True)
  physical(root,dst,number,need)
  simulations(root,dst,number,need if number!=3 else 1)
