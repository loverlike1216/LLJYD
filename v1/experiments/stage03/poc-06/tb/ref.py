import itertools,random
rng=random.Random(seed)
mem=0;res=None;priv=3;ie=1;pie=prev=0
def walk(va,hi,lo,ctl):
 global priv,prev,ie,pie,res
 m=ctl&3;acc=(ctl>>2)&3
 sup=bool(hi&14);p=hi if sup else lo
 err=0;ad=0
 pa=((p>>10)<<12)+(va&4095)
 if sup:pa|=va&0x3ff000
 if ctl&2048:res=None
 if m==3:pa=va
 elif ctl&1024:err=2
 elif not hi&1 or (not sup and hi&208):err=1
 elif not p&1 or p&6==4 or sup and p&0xffc00:err=1
 elif m==0 and not p&16 or m==1 and p&16 and (not ctl&16 or acc==2):err=1
 elif not ((p&2 or p&8 and ctl&32) if acc==0 else p&(1<<(acc+1))):err=1
 if not err and ctl&64 and pa>=2**31:err=2
 if not err and m!=3:ad=(not p&64)+2*(acc==1 and not p&128)
 deleg=bool(err and m!=3 and ctl&256)
 if err:priv=1 if deleg else 3;prev=m;pie=ie;ie=0;res=None
 return va,hi,lo,ctl,0,0,(0 if err else pa)|(err<<34)|(ad<<37)|(deleg<<39)
def signed(x):return x-(1<<32) if x>>31 else x
def atomic(op,x=0,inv=0,va=4096):
 global mem,res,priv,prev,pie,ie
 old=mem
 if inv:res=None
 if op==12:
  y=priv*8+pie*4+prev;priv,ie,prev,pie=prev,pie,0,1
 else:
  if op==2:
   old=int(res!=va)
   if not old:mem=x
  elif op>2:
   mem=[mem+x,mem^x,mem|x,mem&x,min(mem,x,key=signed),max(mem,x,key=signed),min(mem,x),max(mem,x),x][op-3]&0xffffffff
  y=old|(mem<<32)
 res=va if op==1 else None
 return va,0,0,(op<<12)|(inv<<11)|512,x,0,y
def randwalk(n):
 for i in range(n):
  a=rng.getrandbits(32)
  hi=rng.choice([1,1,1,1,rng.getrandbits(32)])
  yield walk(a,hi,rng.getrandbits(32),128|rng.choice([0,1,3])|(rng.randrange(3)<<2)|(rng.getrandbits(7)<<4))
def exhaustive():
 for m,acc,perm,u,s,mxr,ad,huge,base in itertools.product([0,1,3],range(3),range(8),range(2),range(2),range(2),range(4),range(2),[0x7fc00000,0x80000000]):
  p=(base>>2)|1|perm<<1|u<<4|ad<<6
  yield walk(base|0x3ffffc,p if huge else 1,p,m|acc<<2|s<<4|mxr<<5|448)
def sequence(n):
 for j in range(n):
  yield atomic(1);yield atomic(2,j+3,1)
  yield atomic(1);yield atomic(2,j+4)
  yield atomic(3+j%9,rng.getrandbits(32))
  yield atomic(12)
def flush():
 for j in range(1024):
  a=(j<<12)|64
  yield walk(a,1,0x417,128)
  yield walk(a,1,0x457,0)
  yield walk(a,1,0x457,4)
  yield walk(a,1,0x8d7,128)
  yield walk(a,1,0x8d7,4)
group(0,256,randwalk(256))
group(1,9216,exhaustive())
group(2,count or 50000,randwalk(count or 50000))
group(3,4096*6,sequence(4096))
group(4,5120,flush())
