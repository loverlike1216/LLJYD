import random
r=random.Random(seed)
state=0
def packets(n):
 global state
 for j in range(n):
  old=r.getrandbits(32)
  new=old^0xdeadbeef
  slot=j%4;reason=j//4%8
  state=(state+1)%256
  # All pairs of old/new response cycles at every slot and metadata value.
  dt=j//32%256
  yield old,new,dt,slot+4*reason,0,0,(state<<56)|(slot<<39)|(reason<<36)|(3<<34)|new
group(0,256,packets(256))
group(1,100000,packets(100000))
