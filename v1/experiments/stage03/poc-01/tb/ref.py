import random
r=random.Random(seed)
rf=[0]*32
mask=0xffffffff
def sig(x):return x if x<1<<31 else x-(1<<32)
def records(g,n):
 pc=0x1002
 for i in range(n):
  rd=i%30+1
  rs=r.randrange(32);rt=r.randrange(32)
  op=r.randrange(4);imm=r.getrandbits(32);reg=False;short=False
  if g==1: rs=0; rt=0
  if g==2: rs=(i-1)%30+1;rt=0;op=0
  if g in (3,4):
   op=4;rd=0;rs=0;rt=0;reg=True
   if g==3: rt=31 if i%2 else 0;imm=8
   else:
    rt=31 if i%12==11 else 0;imm=0
    if i%12==0:pc=0x400
    if i%12==11:imm=4
   if i==0: op=0;reg=False;rd=31;imm=1
  if g in (0,5):
   short=bool(i%3==1);reg=bool(i%2)
   if i%11==4:op=5
   if i%11==8:op=4;rd=0;reg=True;imm &= 0xfffffffe
  a=rf[rs];b=rf[rt] if reg else imm
  seq=(pc+(2 if short else 4))&mask
  val=[a+b,a-b,a<<(b&31),int(sig(a)<sig(b)),int(a==b),seq][op]&mask
  npc=((a+imm)&0xfffffffe if op==5 else (pc+imm)&mask if op==4 and val else seq)
  if rd:rf[rd]=val
  ctl=op|(rd<<8)|(rs<<13)|(rt<<18)|(int(not reg)<<23)|(int(short)<<24)
  # Deliberately unrelated bytes in the unused halfwords.
  lo=imm if not pc&2 else ((imm<<16)&mask)|0xdead
  yield imm,pc,lo,ctl,imm>>16,0,val|(npc<<32)
  pc=npc
for g in range(6):
 size=256 if not g else count or 65536
 group(g,size,records(g,size))
