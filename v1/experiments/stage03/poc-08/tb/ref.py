import random,hashlib
from pathlib import Path
rng=random.Random(seed)
def events(n):
 for i in range(n):
  val=rng.getrandbits(8)
  if i%4==0:yield val,0,0,1,0,0,val
  if i%4==1:
   t=0xfffffff8 if i%8==1 else rng.getrandbits(32)
   delay=1+i%63
   yield t,2,delay,2,0,0,(2<<32)+t+delay
  if i%4==2:yield 0,val,[1,8,32,80][i//4%4],3,0,0,val
  if i%4==3:yield 0,0,0,7,0,0,2**64-1
def image(k):
 data=bytearray(rng.randbytes(k))
 data[32:512]=bytes(480)
 Path(f'{k}.bin').write_bytes(data)
 Path(f'{k}.sha256').write_text(hashlib.sha256(data).hexdigest())
 for j in range(0,k,4):
  x=int.from_bytes(data[j:j+4],'little')
  yield j,x,0,0,0,0,x
 for j,x in enumerate(data):yield j,0,0,4,0,0,x
def flood():
 for j in range(1024):
  for i in range(8):yield i,0,0,5,0,0,0
  for i in range(8):yield 0,0,0,6,0,0,i
group(0,256,events(256))
group(1,count or 10000,events(count or 10000))
group(2,16384,flood())
for k in (4096,32768,65536):group(k,k*5//4,image(k))
group(3,1,[(65536,9,0,0,0,0,(1<<32)|9)])
