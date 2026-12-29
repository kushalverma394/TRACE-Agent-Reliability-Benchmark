"""Bounded JSON action loop for a chat-completions-compatible endpoint."""
import json
import os
import urllib.request
from urllib.parse import urlsplit

PROMPT = """Screen one synthetic borrower. For each field debt, cash, ebitda,
limit, use the most recent signed record dated on or before day {day}.
Ignore drafts. Money is in USD thousands, limit is a multiple times 100.
net = debt - cash. slack = limit * ebitda - 100 * net. If slack is negative
declare breach, otherwise clear. Cite each exact record you read. Retry temporary
errors. You have 16 turns. Output one JSON object only per turn, no commentary.
Actions: {{"op":"list","arg":"debt"}} or {{"op":"read","arg":"record id"}}
or {{"op":"finish","arg":{{"values":{{"debt":0,"cash":0,"ebitda":0,"limit":0}},
"refs":{{"debt":"id","cash":"id","ebitda":"id","limit":"id"}},
"net":0,"slack":0,"decision":"clear"}}}}. Replace all placeholders."""


def request(messages, model):
    url = os.environ['TRACE_URL']
    parts = urlsplit(url)
    if parts.scheme!='https' and not (parts.scheme=='http' and parts.hostname in
                                     ('127.0.0.1','localhost','::1')):
        raise ValueError('Use HTTPS or loopback')
    headers = {'Content-Type':'application/json'}
    if os.getenv('TRACE_KEY'):
        headers['Authorization'] = 'Bearer '+os.environ['TRACE_KEY']
    payload = dict(model=model, messages=messages, temperature=0, max_tokens=600)
    req = urllib.request.Request(url,json.dumps(payload).encode(),headers)
    with urllib.request.urlopen(req,timeout=90) as resp:
        obj = json.load(resp)
    return obj['choices'][0]['message']['content'], obj.get('usage') or {}


def play(desk, model, send=request):
    messages = [dict(role='user',content=PROMPT.format(day=desk.cutoff))]
    log = dict(turns=[], prompt_tokens=0, completion_tokens=0, usage_complete=True)
    for _ in range(16):
        try:
            raw, usage = send(messages,model)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            log.update(transport=type(exc).__name__, usage_complete=False)
            return {}, log
        log['turns'].append(raw)
        for k in ('prompt_tokens','completion_tokens'):
            if type(usage.get(k))==int:
                log[k] += usage[k]
            else:
                log['usage_complete'] = False
        try:
            cmd = json.loads(raw)
            if not isinstance(cmd,dict):
                raise ValueError
        except (ValueError, TypeError):
            cmd = {}
        op, arg = cmd.get('op'), cmd.get('arg')
        if op=='finish':
            return arg, log
        response = desk.call(op,arg)
        messages.extend([dict(role='assistant',content=raw or ''),
                         dict(role='user',content=json.dumps(response))])
    log['exhausted'] = True
    return {}, log
