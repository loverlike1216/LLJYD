import random
rng=random.Random(seed)
regs=[0]*64
mem=bytearray(256)
ff=io=0
def generate(g,n):
 global ff,io
 for j in range(n):
  x=rng.getrandbits(32);addr=rng.randrange(256)
  src=0;dst=1+j%31;lat=1;op=flags=0
  if g==1:src=1;dst=1;lat=12 if j%4==0 else 1
  if g==2:lat=12 if j%4==0 else 1
  if g==3:
   t=(j*7)%20
   if 8<=t<12:op=1+t%2;lat=3;addr=j//20%256
   if 12<=t<15:dst=0
   if 15<=t<18:lat=3
   if t>=18:lat=6;dst+=32;flags=x&31
  if g in (0,4):
   src=rng.randrange(64);dst=rng.randrange(64)
   op=(j//9+j)%8;lat=rng.randrange(1,15);flags=rng.randrange(32);addr=rng.randrange(16)
  if g==5:lat=12-j%4
  if op in (1,7):dst=0
  res=(x+regs[src])&0xffffffff
  if op in (2,6):res=mem[addr]
  if op in (1,7):mem[addr]=res&255
  if op in (1,2,6,7):io=(io+1)%256
  if op not in (3,5):
   ff=res&31 if op==4 else ff|flags
   if dst:regs[dst]=res
  ctl=dst+(src<<6)+(lat<<12)+(op<<16)
  yield x,addr,flags,ctl,0,0,res|ff<<32|dst<<37|addr<<43|op<<51|io<<56
for g in range(6):
 n=256 if g==0 else count or 100000
 group(g,n,generate(g,n))
