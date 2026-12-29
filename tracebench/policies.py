"""Learn a document policy from training labels, then act only via Desk."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from .data import FIELDS


def features(doc, cutoff):
    age = (cutoff-doc['day'])/20
    return [age, abs(age), int(age<0), int(doc['status']=='signed')]


def train(examples, seed):
    x, y = [], []
    for task, labels in examples:
        for d in task['docs']:
            x.append(features(d,task['cutoff']))
            y.append(d['id']==labels[d['field']]['id'])
    x = np.array(x)
    models = {}
    for name, width in [('linear',4), ('blind',3), ('forest',4)]:
        model = (RandomForestClassifier(n_estimators=64, random_state=seed, n_jobs=1)
                 if name=='forest' else LogisticRegression(max_iter=500, tol=1e-8))
        models[name] = model.fit(x[:,:width], y)
    return models


def select(index, cutoff, policy, models):
    ranked = {}
    if policy in ('latest','rule'):
        for k, options in index.items():
            candidates = [d for d in options if d['day']<=cutoff
                          and (policy=='latest' or d['status']=='signed')]
            ranked[k] = max(candidates, key=lambda d:d['day'])
    else:
        model = models[policy]
        rows = sum(index.values(), [])
        x = [features(d,cutoff)[:model.n_features_in_] for d in rows]
        scores = dict(zip([d['id'] for d in rows], model.predict_proba(x)[:,1]))
        for k, options in index.items():
            ranked[k] = max(options,key=lambda d:scores[d['id']])
    return ranked


def solve(desk, policy, models, retry=True):
    index = {k:desk.call('list',k) for k in FIELDS}
    chosen = select(index, desk.cutoff, policy, models)
    vals, refs = {}, {}
    for k, d in chosen.items():
        result = desk.call('read',d['id'])
        if result.get('error')=='temporary' and retry:
            result = desk.call('read',d['id'])
        if 'value' in result:
            vals[k], refs[k] = result['value'], d['id']
    out = dict(values=vals, refs=refs)
    if len(vals)==4:
        net = vals['debt'] - vals['cash']
        headroom = vals['ebitda']*vals['limit'] - net*100
        out.update(net=net, slack=headroom,
                   decision='breach' if net*100 > vals['ebitda']*vals['limit'] else 'clear')
    return out
