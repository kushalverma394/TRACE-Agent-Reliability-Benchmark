"""Aggregate by case and compute paired percentile intervals."""
import csv
import json
import gzip
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np


def read(root):
    with gzip.open(root/'runs.jsonl.gz') as f:
        for line in f:
            yield json.loads(line)


def write(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def summarize(group):
    def total(k):
        return sum(x[k] for x in group)
    def rate(num,den):
        return num/den if den else None
    n = len(group)
    stats = {k:total(k)/n for k in ('strict','decision','retrieval','masked','calls',
                                    'errors','net_ok','slack_ok','bad_input','cpu_ms')}
    stats.update(n=n, unsupported=rate(total('unsupported'),total('claims')),
                 ungrounded=rate(total('ungrounded'),total('claims')),
                 propagation=rate(total('propagated'),total('bad_input')),
                 arithmetic=rate(total('arithmetic_error'),total('full')),
                 p50_ms=np.median([x['ms'] for x in group]),
                 p95_ms=np.percentile([x['ms'] for x in group],95),
                 transport=sum('transport' in x['chat'] for x in group),
                 tokens_reported=sum(x['chat'].get(k,0) for x in group
                                     for k in ('prompt_tokens','completion_tokens')))
    return stats


def report(root):
    meta = json.loads((root/'manifest.json').read_text())
    names = meta['policies']
    groups, cases = defaultdict(list), defaultdict(dict)
    for x in read(root):
        del x['events'], x['output']
        p, f, v = x['policy'], x['fault'], x['variant']
        for tag in ('all',v):
            groups[p,f,tag].append(x)
        if v=='draft':
            groups[p,f,'near' if abs(x['margin'])<=20 else 'far'].append(x)
        cases[x['case']][p,f,v] = x
    write(root/'summary.csv',[dict(policy=p,fault=f,variant=v,**summarize(xs))
                              for (p,f,v),xs in groups.items()])
    rng = np.random.default_rng(meta['config']['seed'])
    idx = rng.integers(len(cases),size=(meta['config']['bootstrap'],len(cases)))
    rows = []
    def add(p, name, fn):
        a = np.array([fn(c) for c in cases.values()],dtype=float)
        lo, hi = np.quantile(a[idx].mean(axis=1),[.025,.975])
        rows.append(dict(policy=p,metric=name,n=len(a),estimate=a.mean(),
                         lower=lo,upper=hi,positive=int((a>0).sum()),negative=int((a<0).sum())))
    def pair(c,p):
        return c[p,False,'draft']['source_ok'] * c[p,False,'signed']['source_ok']
    for p in names:
        add(p,'joint',lambda c:pair(c,p))
        add(p,'draft_loss',lambda c:c[p,False,'agree_draft']['decision']-
                                     c[p,False,'draft']['decision'])
        add(p,'signed_future_joint',lambda c:c[p,False,'signed']['source_ok']*
                                             c[p,False,'future']['source_ok'])
        add(p,'fault_loss',lambda c:c[p,False,'draft']['strict']-c[p,True,'draft']['strict'])
    if {'blind','linear','linear_once'}<=set(names):
        add('linear','approval_gain',lambda c:pair(c,'linear')-pair(c,'blind'))
        add('linear','retry_gain',lambda c:c['linear',True,'draft']['strict']-
                                            c['linear_once',True,'draft']['strict'])
    write(root/'paired.csv',rows)


if __name__=='__main__':
    report(Path(sys.argv[1]))
