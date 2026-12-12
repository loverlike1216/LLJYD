"""Verify the unrestricted six-cycle FPU lane after physical optimization in XSIM."""
import argparse
import json
import os
import struct
import subprocess
import time
from pathlib import Path

from build import art, here


def select_samples(binary):
    with binary.open('rb') as stream:
        while header := stream.read(8):
            group, size = struct.unpack('<II',header)
            start = stream.tell()
            indices = range(size) if group == 0 else [(size-1)*i//7 for i in range(8)]
            for index in indices:
                stream.seek(start+32*index)
                row = stream.read(32)
                assert len(row) == 32
                yield row[:24][::-1].hex() + ' ' + row[24:][::-1].hex()
            stream.seek(start+32*size)


def test(strategy, samples):
    wd = art/'parallel2'/strategy/'functional'
    checkpoint = wd.parent/'routed.dcp'
    assert checkpoint.is_file()
    wd.mkdir()
    (wd/'stimulus.txt').write_text('\n'.join(samples)+'\n')
    viv = Path(os.environ['LLJYD_VIVADO_BIN'])
    calls = []
    for name, args in [
        ('vivado',['-mode','batch','-source',here/'export.tcl']),
        ('xvlog',['bank.v',viv.parent/'data/verilog/src/glbl.v']),
        ('xvlog',['-sv',here/'netlist_tb.sv']),
        ('xelab',['netlist_tb','glbl','-L','unisims_ver','-L','unimacro_ver','-L','secureip','-s','snapshot']),
        ('xsim',['snapshot','-runall']),
    ]:
        argv = [str(viv/(name+'.bat')), *map(str,args)]
        start = time.monotonic()
        output = wd/f'{len(calls)}-{name}.log'
        with output.open('wb') as log:
            proc = subprocess.run(argv, cwd=wd, env=dict(os.environ,TEMP=str(wd),TMP=str(wd)), stdout=log,stderr=log)
        calls.append(dict(argv=argv,rc=proc.returncode,seconds=time.monotonic()-start,log=output.name))
        (wd/'commands.json').write_text(json.dumps(calls,indent=2))
        content = output.read_text(errors='replace')
        if proc.returncode or 'Fatal:' in content or (name=='xsim' and f'NETLIST_MATCH {len(samples)}' not in content):
            raise RuntimeError((strategy, name, content[-900:]))
        print(strategy, name, proc.returncode,flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--strategy',choices=('Default','Explore'))
    options = parser.parse_args()
    vectors = art/'parallel2/v0'
    samples = [sample for seed in (20303,20306) for sample in select_samples(vectors/str(seed)/'vectors.bin')]
    assert len(samples) == 1448
    for strategy in ([options.strategy] if options.strategy else ('Default','Explore')):
        test(strategy, samples)
