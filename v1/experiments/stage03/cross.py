"""Independent simulator cross-checks. Arguments are an action and a completed run ID."""
import os,sys,struct,hashlib,json,subprocess,time,datetime,re
from pathlib import Path
base=Path(__file__).resolve().parent
v=base.parents[1];local=v/'env/.local';ms=local/'msys64'
action,runid=sys.argv[1:]
n={'testfloat':'03','spike':'02','atomic':'06','endian':'08'}[action]
p=v/f'artifacts/stage03/r1/poc-{n}'
run=(p/runid).resolve()
assert run.parent==p and run.is_dir()
work=p/(action+'-'+datetime.datetime.now().strftime('%H%M%S-%f'))
work.mkdir();os.chdir(work);print(work,flush=True)
env=dict(os.environ,TEMP=str(work),TMP=str(work),MSYSTEM='UCRT64',CHERE_INVOKING='1')
env['PATH']=os.pathsep.join(map(str,[ms/'ucrt64/bin',ms/'usr/bin',local/'xpack-riscv-none-elf-gcc-15.2.0-1/bin',env['PATH']]))
os.environ['PATH']=env['PATH']
logs=[]
def call(k,argv,stdin=None,stdout=None,expect=0,timeout=180):
 start=time.monotonic()
 path=Path(k+'.log')
 with path.open('wb') as f:
  rc=subprocess.run(list(map(str,argv)),env=env,stdin=stdin,stdout=stdout or f,stderr=f,timeout=timeout).returncode
 logs.append(dict(step=k,argv=list(map(str,argv)),rc=rc,seconds=round(time.monotonic()-start,3),sha=hashlib.file_digest(path.open('rb'),'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(path.read_bytes()).hexdigest()))
 Path('commands.json').write_text(json.dumps(logs,indent=2))
 if rc!=expect:raise RuntimeError((k,rc,path.read_text(errors='replace')[-500:]))
 return path.read_text(errors='replace')
def unix(path):
 s=path.as_posix();return '/'+s[0].lower()+s[2:]
if action=='testfloat':
 tf=local/'berkeley-testfloat-3/build/Win64-MinGW-w64'
 call('build',['g++.exe','-O3',base/'tfpack.cpp','-o','packer.exe'])
 Path('vectors.bin').touch()
 ops=['f32_add','f32_sub','f32_mul','f32_mulAdd',None,None,None,'f32_div','f32_sqrt','i32_to_f32','ui32_to_f32','f32_to_i32','f32_to_ui32','f32_eq','f32_lt','f32_le']
 for op,name in enumerate(ops):
  if not name:continue
  for mode,rounding in enumerate(['rnear_even','rminMag','rmin','rmax','rnear_maxMag']):
   if op>=13 and mode:break
   id=1000+op*10+mode
   flags=['-level','1','-seed','20303','-'+rounding,'-tininessafter']
   if op in (11,12):flags+=['-exact']
   flags+=[name]
   tmp=Path('cases.txt')
   with tmp.open('wb') as fp:call('gen'+str(id),[tf/'testfloat_gen.exe',*flags],stdout=fp)
   with tmp.open('rb') as fp:print(name,call('pack'+str(id),[work/'packer.exe',op,mode,id],stdin=fp).strip(),flush=True)
   if not mode:
    if op in (8,9,10,11,12):flags[1]='2'
    slow=call('slow'+str(id),[tf/'testsoftfloat.exe',*flags])
    assert 'no errors found' in slow.lower(),slow[-180:]
 h=hashlib.sha256()
 with open('vectors.bin','rb') as f:
  for buf in iter(lambda:f.read(1048576),b''):h.update(buf)
 Path('vectors.sha256').write_text(h.hexdigest())
 result=call('run',[run/'v0/obj_dir/Vbench.exe',0,0,20303,1,1,3],timeout=600)
 assert 'RTL_MATCH' in result
 print(result.splitlines()[-1])
 sys.exit()
def read(g):
 with open(run/'v0/vectors.bin','rb') as f:
  while True:
   k,size=struct.unpack('<II',f.read(8))
   if g==k:return list(struct.iter_unpack('<6IQ',f.read(size*32)))
   f.seek(size*32,1)
if action=='endian':
 rows=read(4096)
 with open('vectors.bin','wb') as f:
  f.write(struct.pack('<II',0,len(rows)))
  for a,b,c,op,e,f0,y in rows:
   if op==4:y=rows[1024+(a^3)][6]
   f.write(struct.pack('<6IQ',a,b,c,op,e,f0,y))
 assert 'MISMATCH' in call('endian',[run/'v0/obj_dir/Vbench.exe',0,0,20308,1,1,8],expect=3)
 print('WRONG_ENDIAN_DETECTED')
 sys.exit()
program=['.section .text.init',' .globl _start','_start:','la s0, inputs','la s1, cell']
data=[]
if action=='spike':
 for i,op in enumerate('mul mulh mulhsu mulhu div divu rem remu'.split()):
  for a,b,_,_,_,_,y in read(i+2)[:1024]:data+=[a,b,y]
  program+=['li t0,1024',f'loop{i}:','lw a0,0(s0)','lw a1,4(s0)','lw a2,8(s0)',op+' a3,a0,a1','bne a3,a2,fail','addi s0,s0,12','addi t0,t0,-1',f'bnez t0,loop{i}']
else:
 names=['','','','add','xor','or','and','min','max','minu','maxu','swap']
 for a,b,c,ctl,x,f,y in read(3)[:1024*6]:
  op=(ctl>>12)&15
  if op==12:continue
  program+=['li a0,'+str(x),'li a2,'+str(y&0xffffffff)]
  if op==1:program+=['lr.w a3,(s1)']
  elif op==2:
   if ctl&2048:program+=['addi s2,s1,4','sc.w a3,a0,(s2)']
   else:program+=['li t2,16','sc.w a3,a0,(s1)','beqz a3,3f','2:','addi t2,t2,-1','beqz t2,4f','lr.w a3,(s1)','sc.w a3,a0,(s1)','bnez a3,2b','j 3f','4:','j fail','3:']
  else:program+=['amo'+names[op]+'.w a3,a0,(s1)']
  program+=['beq a2,a3,1f','j fail','1:','lw a3,0(s1)','li a2,'+str(y>>32),'beq a2,a3,1f','j fail','1:']
program+=['li t0,1','j finish','fail:','li t0,3','finish:','la t1,tohost','sw t0,0(t1)','j finish','.section .tohost,"aw",@progbits','.balign 64','.globl tohost','tohost: .dword 0','.globl fromhost','fromhost: .dword 0','cell: .dword 0','inputs:']+['.word '+str(i) for i in data]
Path('check.S').write_text('\n'.join(program)+'\n')
call('gcc',['riscv-none-elf-gcc.exe','-march=rv32ima_zicsr_zifencei','-mabi=ilp32','-nostdlib','-nostartfiles','-T',v/'verification/env_smoke/smoke.ld','check.S','-o','check.elf'])
call('spike',[ms/'usr/bin/bash.exe','-lc',f'"{unix(local)}/spike-build-cxx23/spike" --isa=rv32ima_zicsr_zifencei -m0x80000000:0x100000 -l --log-commits --log=check.trace check.elf'])
trace=Path('check.trace').read_text()
endpoint=re.search(r'(?m)^([0-9a-f]+)\s+\S\s+tohost$',call('nm',['riscv-none-elf-nm.exe','check.elf']))[1]
assert f'mem 0x{endpoint} 0x00000001' in trace
print('SPIKE_MATCH',action,hashlib.sha256(trace.encode()).hexdigest())
