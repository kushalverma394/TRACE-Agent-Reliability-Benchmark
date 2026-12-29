"""Exploratory metamorphic evaluation without refitting on stretched rooms."""
import json
import gzip
import time
from pathlib import Path
import sys
from . import data, grade, policies
from .tools import Desk
from .report import write, summarize


def stretch(task, factor):
    t = task['cutoff']
    docs = [dict(d,day=d['day']*factor if d['day']<=t else
                 t*factor + d['day']-t) for d in task['docs']]
    return dict(task,cutoff=t*factor,docs=docs)


def run(root, source):
    cfg = json.loads((root/'manifest.json').read_text())['config']
    models = policies.train(((t,grade.key(t)) for t in data.load(source/'train.jsonl')),
                            cfg['seed'])
    summary = []
    with gzip.open(root/'stress.jsonl.gz','wt') as f:
        for factor in [1,2,4,8]:
            for policy in ['linear','forest','rule','latest']:
                group = []
                for t in data.load(source/'test.jsonl'):
                    if t['variant']!='draft':
                        continue
                    task = stretch(t,factor)
                    assert grade.oracle(t)==grade.oracle(task)
                    desk = Desk(task['docs'],task['cutoff'])
                    tick, cpu = time.perf_counter_ns(), time.process_time_ns()
                    out = policies.solve(desk,policy,models)
                    ms = (time.perf_counter_ns()-tick)/1e6
                    cpu_ms = (time.process_time_ns()-cpu)/1e6
                    row = dict(case=t['case'],factor=factor,policy=policy,ms=ms,
                               cpu_ms=cpu_ms,chat={},**grade.grade(task,desk,out))
                    group.append(row)
                    print(json.dumps(dict(row,events=desk.events,output=out)),file=f)
                summary.append(dict(factor=factor,policy=policy,**summarize(group)))
    write(root/'stress.csv',summary)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
