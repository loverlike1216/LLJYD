import random
rng=random.Random(seed)
mem=bytearray(32768)
ways=[[] for k in range(128)]
dirty=set()
def record(a,x,delay,be,err=0):
 line=a//8
 bucket=ways[line%128]
 hit=line in bucket
 wb=not hit and len(bucket)==2 and bucket[0] in dirty
 if err:
  assert wb
  return a,x,delay,16|be,0,0,1<<63
 if hit:bucket.remove(line)
 elif len(bucket)==2:dirty.discard(bucket.pop(0))
 bucket.append(line)
 old=int.from_bytes(mem[a*4:a*4+4],'little')
 if be:dirty.add(line)
 for i in range(4):
  if be&(1<<i):mem[a*4+i]=(x>>(8*i))&255
 return a,x,delay,be,0,0,old|(hit<<32)|(wb<<33)
def samples():
 yield record(0,0xfeed,1,15)
 yield record(1024,3,1,15)
 yield record(2048,0,1,0,1)
 yield record(0,0,1,0)
 for i in range(252):yield record(1024*(i%8),i,1,i%16)
group(0,256,samples())
for delay in (1,8,32,80):
 group(delay,65536,(record(rng.randrange(8192),rng.getrandbits(32),delay,rng.randrange(16) if i%2 else 0) for i in range(65536)))
