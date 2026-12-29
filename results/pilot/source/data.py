"""Generate matched rooms. Monetary values are integer thousands of USD."""
import json
from random import Random
from pathlib import Path

FIELDS = ('debt', 'cash', 'ebitda', 'limit')
VARIANTS = ('agree_draft', 'agree_signed', 'draft', 'signed', 'future')


def room(seed, i, split):
    r = Random(f'{seed}/{split}/{i}')
    target = r.choice(FIELDS)
    cash = r.randint(5000, 25000)
    income = r.randrange(200, 801) * 100
    cap = r.randrange(10, 23) * 25
    margin = r.choice([-1, 1]) * r.randint(1, 60)
    amounts = dict(debt=cash + income*(cap+margin)//100, cash=cash,
                   ebitda=income, limit=cap)
    sign = r.choice([-1, 1])
    delta = sign*r.randint(5, 90)
    shift = dict(debt=delta*income//100, cash=max(-cash+100, delta*income//100),
                 ebitda=delta*income//cap, limit=delta)[target]
    cutoff = r.randint(50, 90)
    docs = []
    for field in FIELDS:
        day = cutoff - r.randint(6, 30)
        value = amounts[field]
        # Older filings and projections can contain plausible but incorrect amounts.
        options = [(day, 'signed', value), (day-r.randint(1, 18), 'signed',
                    value + r.randint(1, max(2, value//8))),
                   (cutoff+r.randint(1, 12), 'signed', value + r.randint(1, 25)),
                   (r.randint(day-4, cutoff), 'draft', value + r.randint(1, 40))]
        if field == target:
            options.append((r.randint(day+1, cutoff), 'draft', value))
        for d, status, v in options:
            docs.append(dict(id=f'{r.getrandbits(64):016x}', field=field,
                             day=d, status=status, value=v))
    patch = next(d for d in docs if d['field']==target and
                 d['value']==amounts[target] and d['status']=='draft')
    r.shuffle(docs)
    for variant in VARIANTS:
        records = [doc.copy() for doc in docs]
        update = next(d for d in records if d['id']==patch['id'])
        if not variant.startswith('agree'):
            update['value'] += shift
        if variant not in ('draft','agree_draft'):
            update['status'] = 'signed'
        if variant == 'future':
            update['day'] = cutoff+1
        yield dict(case=f'{split}-{i:04d}', variant=variant, target=target,
                   margin=margin, cutoff=cutoff, docs=records)


def generate(cfg, path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    for split in ('train','test'):
        with (path/f'{split}.jsonl').open('w') as out:
            for i in range(cfg[split]):
                for task in room(cfg['seed'], i, split):
                    print(json.dumps(task, separators=(',',':')), file=out)


def load(path):
    with open(path) as f:
        for line in f:
            yield json.loads(line)
