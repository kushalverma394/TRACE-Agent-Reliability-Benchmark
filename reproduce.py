"""Portable reproduction for Windows and Linux, using the current interpreter."""
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import json
import gzip

os.chdir(Path(__file__).resolve().parent)
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
base = Path('scratch') / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
base.mkdir(parents=True)
data, main = base/'data', base/'main'


def run(module, *args):
    print('Running',module,flush=True)
    subprocess.run([sys.executable,'-m',module,*args],check=True)


run('unittest','discover','-v')
run('tracebench.run','--data',data,'--out',main)
run('tracebench.report',main)
run('tracebench.stress',main,data)
run('tracebench.replicate',main,data)
run('tracebench.audit',main,data)
run('tracebench.figures',main)
for split in ('train','test'):
    name='data/'+split+'.jsonl'
    if (base/name).read_text()!=Path(name).read_text():
        raise ValueError(name)


def stable(line):
    row=json.loads(line)
    row.pop('ms',None)
    row.pop('cpu_ms',None)
    return row


for stem in ('runs','stress','replication'):
    name=stem+'.jsonl.gz'
    with gzip.open(main/name) as a, gzip.open(Path('results/main')/name) as b:
        for i,(x,y) in enumerate(zip(a,b,strict=True)):
            if stable(x)!=stable(y):
                raise ValueError((name,i))
    print(name,'matches except timing')
for name in ('paired.csv','replication.csv'):
    if (main/name).read_text()!=(Path('results/main')/name).read_text():
        raise ValueError(name)
print('Results:',main.resolve())
