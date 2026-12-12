"""Audit the isolated nine compiler runs and their static load/stack constraints."""
import csv,hashlib,runpy,re,sys
from pathlib import Path
v=Path(__file__).resolve().parents[2]
profile=runpy.run_path(str(v/'scripts/planning/profile.py'))
work=v/'artifacts/stage03/r1/poc-08'/sys.argv[1]
assert work.resolve().parent==v/'artifacts/stage03/r1/poc-08'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def lines(p):return p.read_text(errors='replace').splitlines()
out=v/'reports/stage03/revision/poc-08';out.mkdir(exist_ok=True,parents=True)
rows=[]
for name in profile['GROUPS']:
 d=work/name
 stats=profile['measure'](d,name)
 flags=[x for x in lines(d/'build.log') if ' -c ' in x and 'riscv-none-elf-gcc' in x]
 assert flags and all('-mabi=ilp32f' in x and '-march=rv32imafc_zicsr_zifencei' in x for x in flags)
 sp=name.endswith('-sp')
 for pattern in (['linpack/linpack.c','linpack/ref/inputs_f32.c'] if name.startswith('linear') else ['loops/loops.c','loops/ref-sp/10k.c'] if name.startswith('loops') else []):
  assert any(pattern in x and '-DUSE_FP32' in x for x in flags),pattern
 libs=sorted(set(re.findall(r'\b(lib\w+\.a)\(', (d/'link.map').read_text(errors='replace'))))
 su=[x.split('\t') for f in d.rglob('*.su') for x in lines(f) if '\t' in x]
 biggest=max(int(x[1]) for x in su)
 loads=[[int(x,16) for x in s.split()[2:6]] for s in lines(d/'elf.txt') if s.strip().startswith('LOAD')]
 assert loads and all(vaddr==paddr and mem>=size for vaddr,paddr,size,mem in loads)
 entry=int(next(s for s in lines(d/'elf.txt') if 'Entry point address' in s).split()[-1],16)
 assert any(addr<=entry<addr+size for addr,_,size,_ in loads)
 start=min(x[0] for x in loads);end=max(x[0]+x[3] for x in loads)
 assert all(x[0]+x[3]<=y[0] for x,y in zip(loads,loads[1:]))
 rows.append(dict(name=name,source=work.name,entry=hex(entry),start=hex(start),end_exclusive=hex(end),span=end-start,elf_file_bytes=sum(x[2] for x in loads),largest_frame=biggest,frames=len(su),dynamic=sum('dynamic' in x[2] for x in su),libraries=' '.join(libs),sp_flag_tus=sum('-DUSE_FP32' in s for s in flags),compiled_tus=len(flags),static_fp=stats.get('fp',0),soft_df=stats.get('soft_df_sites',0),warnings=sum('warning:' in x for x in lines(d/'build.log')),map_hash=sha(d/'link.map'),elf_hash=stats['elf_sha256'],log_hash=sha(d/'build.log')))
 print(name,end-start,biggest,rows[-1]['static_fp'],rows[-1]['soft_df'],len(flags))
with (out/'software.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
assert len(rows)==9
for f in (work/'rtthread-gd32vf103.elf',work/'rtthread-gd32vf103.map'):
 print(f.name,sha(f))
