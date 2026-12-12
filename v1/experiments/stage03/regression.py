"""Full main and two additional seeds, with binary reuse only for identical source digests."""
from pathlib import Path
import json, os, subprocess, sys
base=Path(__file__).resolve().parent
out=base.parents[1]/'artifacts/stage03/r1'
for index in map(int,sys.argv[1:]):
 n=f'{index:02}'
 variants=[str(i) for i in range([0,4,4,1,6,4,2,6,1][index])]
 env=os.environ.copy()
 for j in range(3):
  key=20300+index+j
  cmd=[sys.executable,'-B',str(base/'run.py'),n,str(key),'xc7z020clg400-2','5','sim' if not j else 'fast','0',*variants]
  sub=subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True,env=env)
  run=Path(sub.stdout.readline().strip())
  print(n,key,run,flush=True)
  for line in sub.stdout:
   if 'False' in line:print(line,flush=True)
  if sub.wait()!=0:raise SystemExit(f'failed {run}')
  if not j:env['LLJYD_REUSE']=str(run)
  assert all(c['ok'] for c in json.loads((run/'commands.json').read_text()))
  print('MATCH',run.name,flush=True)
