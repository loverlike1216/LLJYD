"""Boundary checks for the proposed skip rule, independent of the RTL comparator."""
from pathlib import Path
import json,random
rng=random.Random(20307)
def forward(q,r,b,d,root):
 for j in [4,2,0]:
  r=4*r+((b>>j)&3) if root else 2*r
  a=4*q+1 if root else d
  bit=int(r>=a)
  r-=bit*a;q=2*q+bit
 return q,r
stats={}
for side in [-1,0,1]:
 # Test d just below, equal to, or above 8*r.
 for i in range(65536):
  r=rng.randrange(2**20+1,2**21-1);d=8*r+side;q=rng.randrange(1,2**23)
  result=forward(q,r,0,d,False)
  assert (result==(q*8,8*r))==(side>0)
 stats['den_minus_8r_'+str(side)]=65536
 # Construct exact next input pairs around the square difference.
 for i in range(65536):
  q=rng.randrange(1,2**23)
  t=16*q+1+side;r,b=divmod(t,64)
  assert r<=2*q
  result=forward(q,r,b,0,True)
  assert (result==(q*8,t))==(side<0)
 stats['t_minus_16q_plus_1_'+str(side)]=65536
out=Path(__file__).resolve().parents[2]/'reports/stage03/revision/poc-07'
out.mkdir(parents=True,exist_ok=True)
(out/'bounds.json').write_text(json.dumps(dict(seed=20307,python_only=stats),indent=2)+'\n')
print('BOUNDARY_CHECKED',sum(stats.values()))
