"""New-seed replication with a within-field ordinal feature intervention."""
import gzip
import json
import sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from . import data, grade, policies
from .tools import Desk
from .stress import stretch
from .report import write


def ordinal(x):
    ranks = sorted(set(x))
    return [ranks.index(val) for val in x]


def convert(docs, cutoff):
    """Preserve date order, ties and future status, dropping calendar gaps."""
    out = []
    for k in data.FIELDS:
        group = [d for d in docs if d['field']==k]
        days = [d['day'] for d in group]
        ranks = ordinal(days+[cutoff])
        out.extend(dict(d,day=20*(r-ranks[-1])) for d,r in zip(group,ranks))
    return out


class OrdinalDesk:
    cutoff = 0

    def __init__(self, desk):
        self.desk = desk

    def call(self, op, arg):
        res = self.desk.call(op,arg)
        return convert(res,self.desk.cutoff) if op=='list' else res


def run(root, source):
    cfg = json.loads((root/'manifest.json').read_text())['config']
    train = list(data.load(source/'train.jsonl'))
    models = policies.train(((t,grade.key(t)) for t in train),cfg['seed'])
    x,y = [],[]
    for task in train:
        labels = grade.key(task)
        for d in convert(task['docs'],task['cutoff']):
            x.append(policies.features(d,0))
            y.append(d['id']==labels[d['field']]['id'])
    model = LogisticRegression(max_iter=500,tol=1e-8).fit(x,y)
    seed = 40091
    results = []
    rng = np.random.default_rng(seed)
    with gzip.open(root/'replication.jsonl.gz','wt') as log:
        for factor in (1,2,4,8):
            block = []
            for i in range(600):
                base = list(data.room(seed,i,'replication'))[2]
                t = stretch(base,factor)
                assert grade.oracle(base)==grade.oracle(t)
                row = {}
                for name in ('linear','ordinal'):
                    desk = Desk(t['docs'],t['cutoff'])
                    out = (policies.solve(desk,'linear',models) if name=='linear' else
                           policies.solve(OrdinalDesk(desk),'linear',{'linear':model}))
                    scores = grade.grade(t,desk,out)
                    future = sum(e[2]['day']>t['cutoff'] for e in desk.events if e[0]=='read')
                    row.update({name:scores['strict'],name+'_decision':scores['decision'],
                                name+'_future':int(future>0)})
                    print(json.dumps(dict(case=t['case'],policy=name,factor=factor,
                                          events=desk.events,output=out,**scores)),file=log)
                block.append(row)
            diff = np.array([r['ordinal']-r['linear'] for r in block])
            lo,hi = np.quantile(rng.choice(diff,(4000,len(diff))).mean(axis=1),[.025,.975])
            results.append(dict(seed=seed,factor=factor,n=len(block),
                                **{k:np.mean([r[k] for r in block]) for k in block[0]},
                                gain=diff.mean(),lower=lo,upper=hi))
    write(root/'replication.csv',results)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
