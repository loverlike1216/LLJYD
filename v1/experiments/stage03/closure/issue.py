"""Replay the three original issue streams through XSIM, preserving group drains."""
import hashlib
import json
import os
import struct
import subprocess
import time
from pathlib import Path
from build import art, base, here

viv = Path(os.environ['LLJYD_VIVADO_BIN'])
wd = art/'issue_recovery'
wd.mkdir()
sources = [Path(line.split(' ',2)[2])/'v1' for line in (art/'r21.log').read_text().splitlines()
           if line.startswith('01 ')]
assert len(sources)==3
with (wd/'issue.txt').open('w') as output:
    for source in sources:
        raw = (source/'vectors.bin').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==(source/'vectors.sha256').read_text()
        offset = 0
        for group in range(6):
            tag, count = struct.unpack_from('<II',raw,offset)
            assert tag==group and count==(65536 if group else 256)
            offset += 8
            for _ in range(count):
                row = raw[offset:offset+32]
                output.write(row[:24][::-1].hex()+' '+row[24:][::-1].hex()+'\n')
                offset += 32
        assert offset==len(raw)
calls = []
for tool, args in [('xvlog',['-sv',base/'poc-01/src/probe.sv',here/'issue_tb.sv']),
                   ('xelab',['issue_tb','-s','snapshot']), ('xsim',['snapshot','-runall'])]:
    argv = [str(viv/(tool+'.bat')),*map(str,args)]
    start = time.monotonic()
    proc = subprocess.run(argv,cwd=wd,env=dict(os.environ,TEMP=str(wd),TMP=str(wd)),
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (wd/(tool+'-out.log')).write_bytes(proc.stdout)
    calls.append(dict(argv=argv,rc=proc.returncode,seconds=time.monotonic()-start))
    (wd/'calls.json').write_text(json.dumps(calls,indent=2))
    if proc.returncode or (tool=='xsim' and b'ISSUE_MATCH' not in proc.stdout):
        raise RuntimeError(proc.stdout[-900:])
    print(tool,proc.returncode,flush=True)
