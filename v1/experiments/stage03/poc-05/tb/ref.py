import random,struct
rng=random.Random(seed)
mem=bytearray().join(struct.pack('<I',i^0xa5a51234) for i in range(8192))
line=4 if V==3 else 8
ways=2 if V>=2 else 1
sets=2048//ways//line
cache={}
def trace(g,n,delay):
 for i in range(n):
  a=i%8192;op=x=skew=0
  if g==1:a=i%8192
  if g==2:a=(i%2)*1024+i//256%128
  if g==3:a=(i%2)*2048+i//256%128
  if g==4:a=rng.randrange(8192)
  if g==5:a=i//2%128;op=15 if i%2 else 0
  if g==6:a=(i//2*8+7+i%2)%8192;op=128
  if g==7:a=i//5%32;op=0 if i%5==4 else 1<<(i%5)
  if g==8:a=i//4%128;op=[128,15,64,128][i%4]
  if g in (0,9):a=rng.randrange(512);op=[32,47,16,0,0,2,128,64][i%8];skew=rng.getrandbits(6)
  if g==10:a=[i//3%8192,(i//3%2)*2048+i//768%128,rng.randrange(8192)][i%3]
  if op&15:x=rng.getrandbits(32)
  block=a//line;bucket=cache.setdefault(block%sets,[])
  hit=False
  if op&64:cache.clear();v=0
  elif op&32:v=1<<33
  else:
   if V and not op&16:
    hit=block in bucket
    if hit:bucket.remove(block)
    if hit or not op&15:bucket.insert(0,block)
    del bucket[ways:]
   if op&15:
    for j in range(4):
     if op>>j&1:mem[4*a+j]=x>>(8*j)&255
    v=x
   else:v=struct.unpack_from('<I',mem,4*a)[0]
  yield a,x,delay,op,skew,0,v|(hit<<32)
group(0,256,trace(0,256,8))
for delay in [32,1,8,80]:
 rng.seed(seed)
 for g in range(1,11):
  n=count or 65536
  group(delay*100+g,n,trace(g,n,delay))
