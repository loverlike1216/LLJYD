"""Counterfactual test. Inject a missing cancel check only into a private test copy."""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from build import art

viv = Path(os.environ['LLJYD_VIVADO_BIN'])
for variant in (0, 1):
    runs = [p for p in (art/'poc-04').glob('drain_late-*')
            if json.loads((p/'link.json').read_text())['V'] == variant]
    run = max(runs, key=lambda p: (p/'link.json').stat().st_mtime_ns)
    original = run/'20304'
    golden = (original/'xsim.log').read_text(errors='replace')
    assert re.search(r'XSIM_MATCH\s+256',golden) and not re.search('^(?:Error|ERROR|Fatal):',golden,re.M)
    wd = run/'cancel_fault'
    wd.mkdir()
    rtl = (run/'link.sv').read_text()
    gate = 'take_old&&!old_cancelled&&valid[slot]'
    assert rtl.count(gate) == 1
    (wd/'fault.sv').write_text(rtl.replace(gate,'take_old&&valid[slot]'))
    for name in ('xtb.sv','sample.txt'):
        shutil.copyfile(original/name,wd/name)
    calls = []
    for tool, args in [('xvlog',['-sv','fault.sv','xtb.sv']),
                       ('xelab',['xtb','-s','snapshot']), ('xsim',['snapshot','-runall'])]:
        argv = [str(viv/(tool+'.bat')), *args]
        start = time.monotonic()
        proc = subprocess.run(argv, cwd=wd, env=dict(os.environ,TEMP=str(wd),TMP=str(wd)),
                              stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (wd/(tool+'-out.log')).write_bytes(proc.stdout)
        calls.append(dict(argv=argv,rc=proc.returncode,seconds=time.monotonic()-start))
        (wd/'calls.json').write_text(json.dumps(calls,indent=2))
        if tool != 'xsim' and proc.returncode:
            raise RuntimeError(proc.stdout[-900:])
    match = re.search(rb'Fatal: Mismatch\s+(\d+)\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)',proc.stdout)
    assert match and match[1] == b'4' and match[2] != match[3] and b'XSIM_MATCH' not in proc.stdout,proc.stdout[-900:]
    print('CANCEL_FAULT_DETECTED', variant, proc.returncode, match[0].decode())
