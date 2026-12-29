"""Independent verifier. Never imported by acting policies."""
from .data import FIELDS


def key(task):
    answer = {}
    for d in task['docs']:
        k = d['field']
        if d['status']=='signed' and d['day']<=task['cutoff']:
            if k not in answer or answer[k]['day'] < d['day']:
                answer[k] = d
    return answer


def oracle(task):
    gold = key(task)
    v = {k:d['value'] for k,d in gold.items()}
    net = v['debt'] - v['cash']
    slack = v['limit'] * v['ebitda'] - 100 * net
    return v, net, slack, 'clear' if slack >= 0 else 'breach'


def grade(task, desk, output):
    gold = key(task)
    v, net, slack, action = oracle(task)
    out = output if isinstance(output, dict) else {}
    def mapping(name):
        return out[name] if isinstance(out.get(name), dict) else {}
    claims, refs = mapping('values'), mapping('refs')
    retrieved = sum(d['id'] in desk.seen for d in gold.values())
    wrong, ungrounded, missing, mismatch = [], [], [], []
    docs = {d['id']:d for d in task['docs']}
    for k in FIELDS:
        if k not in claims:
            missing.append(k)
            continue
        ref = refs.get(k)
        if (type(ref)!=str or ref not in desk.seen or docs[ref]['field']!=k
                or type(claims[k])!=int or docs[ref]['value']!=claims[k]):
            ungrounded.append(k)
        if ref != gold[k]['id']:
            wrong.append(k)
        if type(claims[k])!=int or claims[k]!=v[k]:
            mismatch.append(k)
    complete = not missing and all(type(claims[k])==int for k in FIELDS)
    def match(k, x):
        return type(out.get(k))==int and out[k]==x
    consistent = False
    if complete:
        n = claims['debt']-claims['cash']
        s = claims['limit']*claims['ebitda']-100*n
        consistent = (match('net', n) and match('slack', s)
                      and out.get('decision')==('clear' if s>=0 else 'breach'))
    shape = (set(out)=={'values','refs','net','slack','decision'}
             and set(claims)==set(refs)==set(FIELDS))
    decision = out.get('decision')==action
    strict = bool(shape and consistent and not (ungrounded or wrong or mismatch))
    errors = [res['error'] for _,_,res in desk.events if isinstance(res,dict) and 'error' in res]
    flags = [name for name,bad in (
        ('tool',errors),('missing',missing),('citation',ungrounded),
        ('authority',wrong),('input',mismatch),('schema',not shape),
        ('reasoning',complete and not consistent),('decision',not decision)) if bad]
    return dict(strict=int(strict), decision=int(decision), retrieval=retrieved/4,
                claims=4-len(missing), unsupported=len(set(ungrounded+wrong)),
                ungrounded=len(ungrounded), errors=len(errors), calls=len(desk.events),
                arithmetic_error=int(complete and not consistent), full=int(complete),
                bad_input=int(complete and bool(mismatch)),
                propagated=int(complete and bool(mismatch) and consistent and not decision),
                source_ok=int(not (missing or wrong or ungrounded)),
                masked=int(decision and not strict), net_ok=int(match('net', net)),
                slack_ok=int(match('slack',slack)), flags=flags)
