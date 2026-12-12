"""Use the actual POC-08 SRAM RTL to replay PT_LOAD segments in independent windows.
This validates byte order and loader arithmetic only. No paging hardware or execution.
"""
from collect import art, report, table, text, digest, v
import csv, os, struct, hashlib, subprocess, json, datetime, time
from pathlib import Path

root=art/'poc-08'
records=list(csv.DictReader((report/'poc-08/software.csv').open()))
assert len(records)==9
run=Path(next(line.split(' ',2)[2] for line in text(art/'r768.log').splitlines() if line.startswith('08 20308 ')))
exe=run/'v0/obj_dir/Vbench.exe'
assert exe.exists() and run.parent.resolve()==root.resolve()
wd=root/('image-'+datetime.datetime.now().strftime('%H%M%S-%f'))
wd.mkdir()
window=65536
rows=[]
def unpack(b):
 assert b[:7]==b'\x7fELF\x01\x01\x01'
 machine=struct.unpack_from('<H',b,18)[0]
 entry,phoff,_,flags,_,stride,count=struct.unpack_from('<IIIIHHH',b,24)
 assert machine==243 and flags&6==2 and stride==32
 segments=[]
 for k in range(count):
  typ,offset,va,pa,flen,mlen,prot,align=struct.unpack_from('<8I',b,phoff+stride*k)
  if typ!=1:continue
  assert va==pa and mlen>=flen and offset+flen<=len(b)
  assert align<=1 or (va-offset)%align==0
  segments.append((pa,mlen,b[offset:offset+flen],prot))
 assert any(prot&1 and addr<=entry<addr+len(data) for addr,_,data,prot in segments)
 return entry,sorted(segments)
def load(segments,start,cap):
 mem=bytearray(cap)
 prev=0
 for addr,size,data,prot in segments:
  rel=addr-start
  if rel<prev or size>cap-rel:raise OverflowError(addr)
  mem[rel:rel+len(data)]=data
  assert not any(mem[rel+len(data):rel+size])
  prev=rel+size
 return mem
def drive(image,stream):
 # Write each word first, then read back all bytes via the hardware byte select.
 for offset in range(0,len(image),window):
  data=image[offset:offset+window]
  while len(data)%4:data.append(0)
  stream.write(struct.pack('<II',offset//window+1,len(data)*5//4))
  for j in range(0,len(data),4):
   val=int.from_bytes(data[j:j+4],'little')
   stream.write(struct.pack('<6IQ',j,val,0,0,0,0,val))
  for j,val in enumerate(data):stream.write(struct.pack('<6IQ',j,0,0,4,0,0,val))
 stream.write(struct.pack('<II6IQ',999,1,window,0x31415926,0,0,0,0,0x131415926))
env=dict(os.environ,TEMP=str(wd),TMP=str(wd))
env['PATH']=str(v/'env/.local/msys64/ucrt64/bin')+';'+env['PATH']
for r in records:
 name=r['name'];folder=root/r['source']/name
 binary=folder/'bin'/(name+'.exe')
 assert digest(binary)==r['elf_hash']
 entry,segments=unpack(binary.read_bytes())
 start=segments[0][0]
 size=segments[-1][0]+segments[-1][1]-start
 assert entry==int(r['entry'],0) and start==int(r['start'],0) and size==int(r['span'])
 assert sum(len(seg[2]) for seg in segments)==int(r['elf_file_bytes'])
 try:load(segments,start,window)
 except OverflowError:pass
 else:raise AssertionError('expected oversized image')
 image=load(segments,start,size)
 p=wd/name;p.mkdir()
 with (p/'vectors.bin').open('wb') as f:drive(image,f)
 argv=[str(exe),'0','0','20308','1','1','8']
 started=time.monotonic()
 with (p/'readback.log').open('wb') as f:
  rc=subprocess.run(argv,cwd=p,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
 elapsed=round(time.monotonic()-started,3)
 n=((size+3)//4)*5+1
 assert rc==0 and text(p/'readback.log').rstrip().endswith('RTL_MATCH '+str(n)),name
 (p/'commands.json').write_text(json.dumps(dict(argv=argv,rc=rc,seconds=elapsed,simulator=digest(exe))))
 rows.append(dict(name=name,entry=hex(entry),span=size,windows=(size+window-1)//window,
  file_bytes=sum(len(data) for _,_,data,_ in segments),zero_fill=sum(m-len(data) for _,m,data,_ in segments),
  one_window_fits=False,run=wd.name,matched=n,rc=rc,seconds=elapsed,
  image_sha256=hashlib.sha256(image).hexdigest(),vectors=digest(p/'vectors.bin'),log=digest(p/'readback.log')))
 print(name,size,n,'WINDOWS_READ_BACK',flush=True)
table(report/'poc-08/windowed.csv',rows)
