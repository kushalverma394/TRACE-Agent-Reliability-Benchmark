"""Run complete paired blocks, keeping model access separate from scoring."""
import argparse
import gzip
import hashlib
import json
import platform
import time
from pathlib import Path
import sklearn
import numpy
from . import data, grade, policies, chat
from .tools import Desk

POLICIES = ['latest','blind','linear','forest','linear_once','rule']


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(args):
    cfg = json.loads(Path(args.config).read_text())
    dst = Path(args.out)
    dst.mkdir(parents=True, exist_ok=False)
    source = Path(args.data)
    data.generate(cfg, source)
    start = time.perf_counter()
    names = [args.model] if args.model else POLICIES
    if not args.model:
        training = ((t,grade.key(t)) for t in data.load(source/'train.jsonl'))
        models = policies.train(training, cfg['seed'])
    meta = dict(config=cfg, policies=names, python=platform.python_version(),
                sklearn=sklearn.__version__, numpy=numpy.__version__,
                system=platform.system(), machine=platform.machine(),
                fit_seconds=time.perf_counter()-start, limit=args.limit,
                hashes={str(p):digest(p) for p in [*source.glob('*.jsonl'),
                                                    *Path('tracebench').glob('*.py')]})
    with gzip.open(dst/'runs.jsonl.gz','wt',compresslevel=4) as f:
        for i, task in enumerate(data.load(source/'test.jsonl')):
            if args.limit and i>=args.limit*len(data.VARIANTS):
                break
            for fault in (False, True):
                for name in names:
                    desk = Desk(task['docs'],task['cutoff'],task['target'] if fault else None)
                    log = {}
                    tick, cpu = time.perf_counter_ns(), time.process_time_ns()
                    if args.model:
                        out, log = chat.play(desk,name)
                    else:
                        out = policies.solve(desk,name.removesuffix('_once'),models,
                                             not name.endswith('_once'))
                    ms = (time.perf_counter_ns()-tick)/1e6
                    cpu_ms = (time.process_time_ns()-cpu)/1e6
                    row = {k:task[k] for k in ('case','variant','target','margin')}
                    row.update(policy=name, fault=fault, ms=ms, cpu_ms=cpu_ms,
                               output=out, events=desk.events, chat=log,
                               **grade.grade(task,desk,out))
                    print(json.dumps(row,separators=(',',':')),file=f)
    meta['seconds'] = time.perf_counter()-start
    (dst/'manifest.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--config',default='config.json')
    p.add_argument('--data',default='data')
    p.add_argument('--out',required=True)
    p.add_argument('--model',help='invoke the configured chat endpoint instead of local policies')
    p.add_argument('--limit',type=int,help='whole test cases')
    args = p.parse_args()
    if args.limit is not None and args.limit<1:
        p.error('limit must be positive')
    if args.model and not args.limit:
        p.error('set --limit explicitly for endpoint runs')
    run(args)
