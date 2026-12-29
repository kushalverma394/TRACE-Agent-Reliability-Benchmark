#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dest="${1:-scratch/reproduction}"
mkdir -p "$dest"
python -m unittest discover -v
python -m tracebench.run --data "$dest/data" --out "$dest/main"
python -m tracebench.report "$dest/main"
python -m tracebench.stress "$dest/main" "$dest/data"
python -m tracebench.replicate "$dest/main" "$dest/data"
python -m tracebench.audit "$dest/main" "$dest/data"
python -m tracebench.figures "$dest/main"
python - "$dest" <<'PY'
from pathlib import Path
import json,gzip,sys
base=Path(sys.argv[1])
for split in ('train','test'):
    name='data/'+split+'.jsonl'
    assert (base/name).read_bytes()==Path(name).read_bytes()
def stable(line):
    row=json.loads(line)
    for field in ('ms','cpu_ms'):
        row.pop(field,None)
    return row
for stem in ('runs','stress','replication'):
    name=stem+'.jsonl.gz'
    with gzip.open(base/'main'/name) as a, gzip.open(Path('results/main')/name) as b:
        for i,(x,y) in enumerate(zip(a,b,strict=True)):
            if stable(x)!=stable(y):
                raise ValueError((name,i))
    print(name,'matches except timing')
for name in ('paired.csv','replication.csv'):
    assert (base/'main'/name).read_bytes()==(Path('results/main')/name).read_bytes()
PY
