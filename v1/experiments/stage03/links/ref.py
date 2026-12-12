import random
rng=random.Random(seed)
def late(n):
 for i in range(n):
  a,b=rng.getrandbits(32),rng.getrandbits(32) if i%19 else 0
  collide=int(i%8>=4)
  slot=i%4
  delay=i//8%40
  yield a,b,delay,slot+(collide<<2),0,0,((7+collide*8)<<44)|(slot<<32)|((a*b)&0xffffffff)
def memory(n):
 for j in range(n//4):
  word=rng.randrange(8192)
  pa=4*word
  addr=pa|0x400000
  pte=((pa>>12)<<10)|0xd7
  data=rng.getrandbits(32)
  # U mode, U page. Force SFENCE on replacement. Read again via alias.
  expected=(pa<<32)|data
  yield addr,data,pte,132,0,0,expected
  yield addr,0,pte,0,0,0,expected
  yield addr^0x800000,~data&0xffffffff,pte&~4,132,0,0,1<<34
  yield addr^0x800000,0,pte,128,0,0,expected
make=memory if name=='memory' else late
group(0,256,make(256))
group(1,16384,make(16384))
