"""Replay stored actions and check every grade, independently of inference."""
import gzip
import json
import sys
from pathlib import Path
from . import data, grade
from .tools import Desk
from .stress import stretch


def audit(root, source):
    tasks = {(t['case'],t['variant']):t for t in data.load(source/'test.jsonl')}
    meta = json.loads((root/'manifest.json').read_text())
    for label in ('runs','stress','replication'):
        path = root/(label+'.jsonl.gz')
        if not path.exists() and label!='runs':
            continue
        seen = set()
        with gzip.open(path) as stream:
            for line in stream:
                r = json.loads(line)
                k = (r['case'],r.get('variant','draft'),r.get('fault',False),
                     r['policy'],r.get('factor',1))
                if k in seen:
                    raise ValueError(('duplicate',k))
                seen.add(k)
                if label=='replication':
                    t = list(data.room(40091,int(k[0].split('-')[1]),'replication'))[2]
                else:
                    t = tasks[k[:2]]
                t = stretch(t,k[-1])
                desk = Desk(t['docs'],t['cutoff'],t['target'] if k[2] else None)
                for op,arg,res in r['events']:
                    if desk.call(op,arg)!=res:
                        raise ValueError(('tool mismatch',k))
                for metric,value in grade.grade(t,desk,r['output']).items():
                    if r[metric]!=value:
                        raise ValueError((k,metric))
        n = min(meta['limit'] or meta['config']['test'],meta['config']['test'])
        expected = dict(runs=n*10*len(meta['policies']),stress=len(tasks)//5*16,
                        replication=4800)[label]
        if len(seen)!=expected:
            raise ValueError(('count',len(seen),expected))
        print(label,len(seen),'verified')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
