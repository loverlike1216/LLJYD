import random,ctypes,re,math
from pathlib import Path
sf=local/'berkeley-softfloat-3'
cmd('softfloat',[local/'msys64/ucrt64/bin/gcc.exe','-O2','-shared','-I',sf/'source/include',base/'poc-03/tb/gold.c',sf/'build/Win64-MinGW-w64/softfloat.a','-o','gold.dll'],linux=True)
calc=ctypes.CDLL(str(Path('gold.dll').resolve())).calc
calc.restype=ctypes.c_uint64
rng=random.Random(seed)
def normal():return (rng.randrange(1,255)<<23)|rng.getrandbits(23)
def finite():
 while True:
  x=rng.getrandbits(32)
  if x&0x7f800000!=0x7f800000:return x
def row(i,m,a,b,c,dyn=False):
 return a,b,c,i+((7 if dyn else m)<<8)+(m<<16),0,0,calc(i,m,a,b,c)
edge=[0,1,2,3,0x7fffff,0x800000,0x800001,0x3f7fffff,0x3f800000,0x3f800001,0x40000000,0x7f7fffff,0x7f800000,0x7fc00000,0x7f800001,0x7fffffff]
edge+=[x+2**31 for x in edge]
def sample():
 src=(base.parents[1]/'verification/env_smoke/float_probe.c').read_text()
 for op,rm0,vals in re.findall(r'\{(ADD|MUL|DIV|FMA), (\d), ([^}]+)\}',src):
  a,b,c,v,f=[int(x,0) for x in vals.split(',')]
  t=row({'ADD':0,'MUL':2,'DIV':7,'FMA':3}[op],int(rm0),a,b,c)
  assert t[-1]==v+f*2**32
  yield t
 for j in range(241):yield row(j%16,j%5,*rng.choices(edge,k=3),True)
group(0,256,sample())
if globals().get('innovation'):
 def chain():
  a=0x3f800001
  for j in range(count or 4096):
   for i in [7,8,3,3,3,3]+[16]*10:
    t=row(i,0,a if i<16 else finite(),0x3f400000+rng.randrange(0x600000),0x3d800000)
    if i<16:a=t[-1]&0xffffffff
    yield t
 def pairs(i,n):
  for j in range(n):
   a,b=normal(),normal()
   ma=(a&0x7fffff)|0x800000;mb=(b&0x7fffff)|0x800000
   x=ma<<(27+((a>>23^1)&1))
   if i==7:
    q,r=divmod(ma<<(25+(ma<mb)),mb)
    e=(a>>23)-(b>>23)-(ma<mb)
   else:
    q=math.isqrt(x);r=x-q*q;e=((a>>23)-127)//2
   t=row(i,j%5,a,b,0)
   if -126<=e<=126:
    m=j%5
    up=(m==0 and (q&2) and (q&5 or r)) or (m==3 and (q&3 or r)) or (m==4 and q&2)
    assert t[-1]==((e+126)<<23)+(q>>2)+bool(up)+(bool(q&3 or r)<<32)
   yield t
 for i in (7,8):
  size=count or 65536
  group(i,size,pairs(i,size))
  group(i+10,32**2*5,(row(i,m,a,b,0) for a in edge for b in edge for m in range(5)))
 group(30,16*(count or 4096),chain())
else:
 for i in range(16):
  group(i+1,32**2*5,(row(i,m,a,b,edge[(j+k+m)%32],True) for j,a in enumerate(edge) for k,b in enumerate(edge) for m in range(5)))
  for m in range(5):
   size=count or (100000 if i<=12 else 4096)
   group(100+i*5+m,size,(row(i,m,finite()&(0x7fffffff if i==8 else 0xffffffff),finite(),finite(),bool(j&1)) for j in range(size)))
