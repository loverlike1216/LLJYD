"""Tie all extra attempts to inputs, raw output, RTL and timed paths without promoting failed trials."""
import csv, re, json, sys, tempfile
from collect import art, report, digest, times, timing_paths, text, table, resources, base
from pathlib import Path
from statistics import geometric_mean
sys.path.insert(0,str(base/'closure'))
from build import emit as emit_cut
from queue_bank import emit as emit_queue
from slot_owner import emit as emit_slot
from drain import emit as emit_drain
from parallel import emit as emit_parallel
from netlist import select_samples

def rows(p):
 with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(name,items):
 assert items
 table(report/(name+'.csv'),items)
verified={}
for i in range(1,9):
 def stimuli(root):
  return {(r['seed'],r['mode'],r['V']):(r['vectors_sha256'],r['matched']) for r in rows(root/f'poc-{i:02}/runs.csv')}
 assert stimuli(report.parent)==stimuli(report),i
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
  log=text(wd/'console.log').splitlines()
  assert 'BATCH_DONE' in log and (t/'routed.dcp').stat().st_size>0
  assert any(line.startswith(f'ROUTED {i:02} ') and line.endswith(' '+k) for line in log)
  assert not any(line.startswith('ROUTE_ERROR') for line in log)
  assert not re.search(r'^\|\s+\S+\s+\|\s+(Error|Critical Warning)\s*\|',text(t/'drc.rpt'),re.M),t

for f in sorted((art/'refine2').glob('*.rpt')):verify(f)
issue=art/'issue_recovery'
for file in ['calls.json','issue.txt','xvlog-out.log','xelab-out.log','xsim-out.log']:
 verify(issue/file)
assert all(c['rc']==0 for c in json.loads(text(issue/'calls.json')))
output=text(issue/'xsim-out.log')
assert 'ISSUE_MATCH' in output and not re.search('^(?:Error|ERROR|Fatal):',output,re.M)
recovery=[]
for line in output.splitlines():
 if not line.startswith('ISSUE_GROUP '):continue
 seed,group,count,cycles,misses,pairs,longest=map(int,line.split()[1:])
 assert 0<=misses-pairs<=1 and longest<=6
 if group==3:assert pairs>0
 run=next(x for x in rows(report/'poc-01/runs.csv')
          if int(x['seed'])==seed and x['V']=='1' and x['mode']=='0-1-1')
 trace=art/'poc-01'/run['run']/'v1/run-0-1-1.log'
 record=next(line for line in text(trace).splitlines() if line.startswith(f'{group} n='))
 assert record.startswith(f'{group} n={count} cycles={cycles} ')
 assert int(record.split('events=')[1].split(',')[0])==misses
 recovery.append(dict(seed=seed,group=group,count=count,cycles=cycles,misses=misses,
                      paired=pairs,max_gap=longest,vectors=run['vectors_sha256']))
assert {(x['seed'],x['group']) for x in recovery}=={(i,j) for i in range(20301,20304) for j in range(6)}
table(report/'poc-01/recovery.csv',recovery)
images=rows(report/'poc-08/windowed.csv')
assert len(images)==9
for im in images:
 wd=art/'poc-08'/im['run']/im['name']
 assert verify(wd/'vectors.bin')==im['vectors'] and verify(wd/'readback.log')==im['log']
 assert json.loads(text(wd/'commands.json'))['rc']==0
 verify(wd/'commands.json')
samples=[]
cancel_faults=[]
def commands(wd):
 manifest=wd/'commands.json'
 sub=sorted(wd.glob('20*/commands.json'))
 if sub:
  assert len(sub)==3
  manifest=sub[-1]
  for f in sub:verify(f)
 for row in json.loads(text(manifest)):
  p=wd/row['log']
  if not p.is_file() and 'source' not in row:
   # The original supplementary runner records the seed in the C++ argv.
   if p.name in ('negative.log','run0.log','run1.log'):
    p=wd/str(row['cmd'][3])/p.name
   else:
    (p,)=wd.glob('20*/'+p.name)
  assert row['rc']==(3 if p.name=='negative.log' else 0) and row['sha']==digest(p),p
  if 'source' in row:assert row['source']==digest(wd.parent/'poc-09/src/probe.sv')
 verify(wd/'commands.json')
def simulation(wd,unit,var,seeds,total):
 commands(wd)
 for j,seed in enumerate(seeds):
  d=wd/str(seed)
  h=verify(d/'vectors.bin')
  if (d/'vectors.sha256').exists():assert h==text(d/'vectors.sha256')
  if not j:
   assert re.search(r'XSIM_MATCH\s+256',text(d/'xsim.log'))
   assert not re.search('^(?:Fatal|Error|ERROR):',text(d/'xsim.log'),re.M)
   verify(d/'xsim.log')
  if (d/'negative.log').exists():
   assert 'MISMATCH group=0 index=0' in text(d/'negative.log')
   verify(d/'negative.log')
  else:assert j>0 and unit in banks
  assert (d/'sample.vcd').stat().st_size>100
  verify(d/'sample.vcd')
  for mode in ([0] if j==3 else [0,1]):
   f=d/f'run{mode}.log'
   t=text(f)
   count=31747632 if j==3 else total
   assert t.rstrip().endswith('RTL_MATCH '+str(count))
   assert sum(map(int,re.findall(r'^\d+ n=(\d+)',t,re.M)))==count
   samples.append(dict(unit=unit,V=var,seed=seed if j!=3 else 'TestFloat',stress=mode,n=count,vectors=h,log=verify(f)))
for n,name,variants in [(4,'late',[0,1]),(4,'drain_late',[0,1]),(8,'memory',[0])]:
 for variant in variants:
  runs=[p for p in (art/f'poc-{n:02}').glob(name+'-*') if json.loads(text(p/'link.json'))['V']==variant]
  wd=max(runs,key=lambda p:(p/'link.json').stat().st_mtime_ns)
  for previous in runs:
   if previous!=wd and (previous/'20304/xsim.log').exists():
    verify(previous/'20304/xsim.log')
    verify(previous/'link.sv')
  assert verify(wd/'link.sv')==json.loads(text(wd/'link.json'))['sha']
  modules=[(2,'m8'),(4,'commit_q')] if n==4 else [(5,'cache'),(6,'translate'),(8,'bridge')]
  original=[]
  for i,unit in modules:
   source=base/f'poc-{i:02}/src/probe.sv'
   if name=='drain_late' and i==4:
    source=art/'drain/poc-09/src/probe.sv'
   original.append(text(source).replace('module probe #','module '+unit+' #'))
  harness='late' if name=='drain_late' else name
  assert text(wd/'link.sv')=='\n'.join(original+[text(base/'links'/(harness+'.sv'))])
  simulation(wd,name,variant,range(20300+n,20303+n),16640)
  if name=='drain_late':
   fault=wd/'cancel_fault'
   gate='take_old&&!old_cancelled&&valid[slot]'
   assert text(fault/'fault.sv')==text(wd/'link.sv').replace(gate,'take_old&&valid[slot]')
   for file in ('sample.txt','xtb.sv'):
    assert verify(fault/file)==verify(wd/'20304'/file)
   for file in ('fault.sv','calls.json','xvlog-out.log','xelab-out.log'):
    verify(fault/file)
   output=fault/'xsim-out.log'
   match=re.search(r'Fatal: Mismatch\s+4\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)',text(output))
   assert match and match[1]!=match[2] and 'XSIM_MATCH' not in text(output)
   cancel_faults.append(dict(V=variant,index=4,actual=match[1],expected=match[2],
                             exit=json.loads(text(fault/'calls.json'))[-1]['rc'],sha256=verify(output)))
write('CANCEL_FAULTS',cancel_faults)

# Only the full parallel FPU is a behavioral candidate. Its three trimmed
# timing cones have no general-purpose input handshake.
queues = [(4, k) for k in range(4)]
banks = {
    'cut3': (emit_cut, [(3,0),(3,0),(2,2),(1,1),(1,2)], 5, 'CUT'),
    'parallel2': (emit_parallel, [(3,0)], 4, 'PARALLEL'),
    'queue': (emit_queue, queues, 4, 'QUEUE'),
    'slot': (emit_slot, queues, 4, 'SLOT'),
    'drain': (emit_drain, queues, 4, 'DRAIN'),
}
for bank, (generate, lanes, _, _) in banks.items():
    folder = art / bank
    with tempfile.TemporaryDirectory(dir=art) as tmp:
        generate(Path(tmp))
        for name in ('poc-09/src/probe.sv','shell.sv'):
            assert digest(Path(tmp)/name) == verify(folder/name)
    for k, (n, var) in enumerate(lanes):
        lane = folder / f'v{k}'
        seeds = range(20300+n,20303+n+(n==3))
        simulation(lane,bank,k,seeds,[0,327936,970944,6643616,500256][n])
        main_runs = rows(report/f'poc-{n:02}/runs.csv')
        for seed in list(seeds)[:3]:
            expected = next(x['vectors_sha256'] for x in main_runs if int(x['seed'])==seed and int(x['V'])==var)
            assert text(lane/str(seed)/'vectors.sha256') == expected
        if n == 3:
            reference = next((art/'poc-03').glob('testfloat-*/vectors.sha256'))
            assert text(lane/'20306/vectors.sha256') == text(reference)
write('SUPPLEMENT_SIM',samples)
stages=[]
checks=[]
stimulus=[sample for seed in (20303,20306)
          for sample in select_samples(art/f'parallel2/v0/{seed}/vectors.bin')]
assert len(stimulus)==1448
for strategy in ('Default','Explore'):
    wd=art/'parallel2'/strategy/'functional'
    assert text(wd/'stimulus.txt').splitlines()==stimulus
    calls=json.loads(text(wd/'commands.json'))
    assert len(calls)==5
    for event in calls:
        assert event['rc']==0
        verify(wd/event['log'])
    log=wd/'4-xsim.log'
    assert 'NETLIST_MATCH 1448' in text(log) and not re.search('^(?:Fatal|Error|ERROR):',text(log),re.M)
    checks.append(dict(strategy=strategy,samples=len(stimulus),stimulus=verify(wd/'stimulus.txt'),
                       dcp=verify(wd.parent/'routed.dcp'),verilog=verify(wd/'bank.v'),
                       commands=verify(wd/'commands.json'),xsim=verify(log)))
    for f in sorted(wd.glob('*.rpt')):
        data=text(f)
        slack=re.search(r'Slack \(\w+\)\s*:\s*([-\d.]+)ns',data)[1]
        start,end,delay,logic,_,route,percent=timing_paths(data)['c0']
        stages.append(dict(strategy=strategy,sink=f.stem,slack_ns=slack,source=start,destination=end,
                           delay_ns=delay,logic_ns=logic,route_ns=route,route_pct=percent,sha256=verify(f)))
    assert {'fin','u','fused','converted','divresult'} <= {x['sink'] for x in stages if x['strategy']==strategy}
write('FPU_NETLIST',checks)
write('FPU_PATHS',stages)
def analyze_bank(d,label,count):
 physical=[];sweep=[]
 assert 'exit 0' in text(d/'done.txt') and 'BATCH_DONE' in text(d/'console.log')
 verify(d/'console.log');verify(d/'done.txt')
 for strategy in ('Default','Explore'):
  wd=d/strategy
  expected='ROUTED 09 '+' '.join(map(str,range(count)))+' '+strategy
  assert expected in text(d/'console.log').splitlines()
  assert len(list(wd.glob('sweep-*.rpt')))==17
  assert re.search(r'nets with routing errors\.+\s*:\s*0\s*:',text(wd/'route.rpt'))
  assert not re.search(r'^\|\s+\S+\s+\|\s+(Error|Critical Warning)\s*\|',text(wd/'drc.rpt'),re.M),wd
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
     physical.append(dict(V=k,strategy=strategy,**metrics,LUT=res[0],FF=res[1],RAMB36eq=res[2],DSP=res[3],dut_lut=res[4],dut_ff=res[5],start=start,end=end,delay=delay,logic=logic,route=route))
 assert len(physical)==2*count
 write(label+'_PHYSICAL',physical);write(label+'_SWEEP',sweep)
 clocks={}
 for k in range(count):
  def valid(r):return all(r[key]>=0 for key in ['WNS','TNS','WHS','THS','WPWS','TPWS'])
  sets=[set(float(r['period']) for r in sweep if r['V']==k and r['strategy']==st and valid(r)) for st in ('Default','Explore')]
  clocks[k]=min(sets[0]&sets[1],default=None)
 return clocks
traces=[]
for bank, (_, lanes, count, label) in banks.items():
 folder=art/bank
 clocks=analyze_bank(folder,label,count)
 for k,(n,_) in enumerate(lanes):
  t=text(folder/f'v{k}'/str(20300+n)/'run0.log')
  for line in t.splitlines():
   if not re.match(r'^\d+ n=',line):continue
   stats=dict(item.split('=',1) for item in line.split()[1:])
   cycles=int(stats['cycles'])
   traces.append(dict(bank=folder.name,V=k,poc=n,group=int(line.split()[0]),n=int(stats['n']),cycles=cycles,
    last_accept=int(stats['last_accept']),latency=stats['latency'],met_ns=clocks[k],time_ns=cycles*clocks[k] if clocks[k] else None))
write('SUPPLEMENT_RESULTS',traces)
for bank in ('queue', 'slot', 'drain'):
    def run(k,g):
        return next(t for t in traces if t['bank']==bank and t['V']==k and t['group']==g)
    ratios=[]
    for k in (1,2,3):
        for g in (1,2,3,4,5):
            x,y=run(0,g),run(k,g)
            ratios.append(dict(test=k,group=g,base_cycles=x['cycles'],test_cycles=y['cycles'],cycle_ratio=y['cycles']/x['cycles'],
                               base_ns=x['met_ns'],test_ns=y['met_ns'],time_ratio=y['time_ns']/x['time_ns'] if y['time_ns'] and x['time_ns'] else None))
    write(bank.upper()+'_PAIRS',ratios)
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
for batch in ('poc-07/bank2','poc-08/impl2','cut3','queue'):
    wd=art/batch
    if (wd/'explore-resume.log').exists():
        work=wd/'v0' if '08' in batch else wd
        resume=text(wd/'explore-resume.log')
        assert text(wd/'console.log').endswith(resume)
        assert re.search(r'^ROUTED .* Explore$',resume,re.M) and 'BATCH_DONE' in resume
        assert verify(work/'optimized.dcp') in text(wd/'done.txt')
        verify(work/'resume_explore.tcl')
        verify(wd/'explore-resume.log')
for h in ['parallel/v0/20303/xsim.log','parallel/poc-09/src/probe.sv','diag_sub/xsim-out.log','diag_sub/probe.sv','closure/v0/20303/run0.log','cut2/v0/20303/xsim.log','debug31/sim.log','debug32/sim.log']:
 if (art/h).exists():verify(art/h)
write('REVISION_HASHES',[dict(file=k,sha256=v) for k,v in sorted(verified.items())])
print('SUPPLEMENT',len(samples),sum(x['n'] for x in samples),'responses',len(verified),'file hashes')
