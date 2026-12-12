import random
rng=random.Random(seed)
mask=2**32-1
def signed(a):return a-2**32 if a>>31 else a
def op(a,b,i):
 x=signed(a) if i in (1,2,4,6) else a
 z=signed(b) if i in (1,4,6) else b
 if i<4:return ((x*z)>>(32 if i else 0))&mask
 if z==0:return mask if i<6 else a
 q=abs(x)//abs(z)
 if (x<0) != (z<0):q=-q
 return (q if i<6 else x-z*q)&mask
def row(a,b,i):return a,b,0,i,0,0,op(a,b,i)
edge=sorted({0,mask,0x80000000,0x7fffffff}|{((1<<k)+w)&mask for k in range(32) for w in [-1,0,1]})
group(0,256,(row(rng.getrandbits(32),rng.choice(edge),k%8) for k in range(256)))
group(1,len(edge)**2*8,(row(a,b,i) for i in range(8) for a in edge for b in edge))
N=count or 100000
for i in range(8):
 group(i+2,N,(row(rng.getrandbits(32),rng.getrandbits(32),i) for _ in range(N)))
group(10,N,(row(rng.getrandbits(32),rng.getrandbits(32) if j%4 else rng.choice([0,1,2,4,mask]),4+(j//4)%4) for j in range(N)))
