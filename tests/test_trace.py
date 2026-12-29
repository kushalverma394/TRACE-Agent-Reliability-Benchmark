import json
import tempfile
import unittest
from pathlib import Path
from argparse import Namespace
from tracebench import data, grade, chat, policies, run, report
from tracebench.tools import Desk
from tracebench.stress import stretch
from tracebench.replicate import convert


class RoomTests(unittest.TestCase):
    def setUp(self):
        self.rooms = list(data.room(9817,0,'test'))
        self.t = self.rooms[2]
        self.d = Desk(self.t['docs'],self.t['cutoff'])
        self.o = policies.solve(self.d,'rule',{})
        self.g = lambda: grade.grade(self.t,self.d,self.o)

    def test_pair(self):
        for i in range(100):
            a,b,c,d,e = data.room(8,i,'test')
            self.assertEqual(grade.oracle(a),grade.oracle(b))
            self.assertEqual(grade.oracle(c),grade.oracle(e))
            self.assertNotEqual(grade.oracle(c)[0],grade.oracle(d)[0])
            diff = [(u,v) for u,v in zip(c['docs'],d['docs']) if u!=v]
            self.assertEqual(len(diff),1)
            self.assertEqual(dict(diff[0][0],status='signed'),diff[0][1])

    def test_oracle(self):
        for i in range(100):
            for t in data.room(7,i,'test'):
                self.assertEqual(17,len(set(d['id'] for d in t['docs'])))
                for k in data.FIELDS:
                    valid = [d for d in t['docs'] if d['field']==k and
                             d['status']=='signed' and d['day']<=t['cutoff']]
                    self.assertEqual(1,sum(d['day']==max(x['day'] for x in valid) for d in valid))
                desk = Desk(t['docs'],t['cutoff'])
                self.assertEqual(1,grade.grade(t,desk,policies.solve(desk,'rule',{}))['strict'])

    def test_order(self):
        shifted = stretch(self.t,8)
        self.assertEqual(convert(self.t['docs'],self.t['cutoff']),
                         convert(shifted['docs'],shifted['cutoff']))
        self.assertEqual(grade.key(self.t)['cash']['id'],grade.key(shifted)['cash']['id'])

    def test_inclusive(self):
        for d in grade.key(self.t).values():
            d['day'] = self.t['cutoff']
        self.assertEqual(self.o['values'],grade.oracle(self.t)[0])

    def test_zero_slack(self):
        g = grade.key(self.t)
        g['ebitda']['value'] = 100
        g['debt']['value'] = g['cash']['value']+g['limit']['value']
        self.assertEqual(grade.oracle(self.t)[2:],(0,'clear'))

    def test_unread(self):
        self.d.seen.clear()
        self.assertEqual(self.g()['ungrounded'],4)
        self.assertEqual(self.g()['strict'],0)

    def test_wrong_field(self):
        self.o['refs']['cash']=self.o['refs']['debt']
        self.assertEqual(self.g()['unsupported'],1)

    def test_spoof(self):
        self.o['values']['debt']=True
        self.assertEqual(0,self.g()['strict'])

    def test_extra(self):
        self.o['memo']='fabricated'
        self.assertFalse(self.g()['strict'])

    def test_arithmetic(self):
        self.o['slack']+=1
        self.assertEqual(self.g()['arithmetic_error'],1)
        self.assertEqual(self.g()['masked'],1)

    def test_tools(self):
        self.assertIn('error',self.d.call('read','bad'))
        self.assertIn('error',self.d.call('foo',[]))
        self.assertNotIn('value',self.d.call('list','limit')[0])

    def test_retry(self):
        for retry in (True,False):
            d = Desk(self.t['docs'],self.t['cutoff'],'debt')
            out = policies.solve(d,'rule',{},retry)
            g = grade.grade(self.t,d,out)
            self.assertEqual(g['strict'],int(retry))
            self.assertEqual(g['calls'],8+int(retry))
            self.assertEqual(g['errors'],1)

    def test_chat_loop(self):
        d = Desk(self.t['docs'],self.t['cutoff'])
        actions = iter([dict(op=op,arg=arg) for op,arg,_ in self.d.events]+
                       [dict(op='finish',arg=self.o)])
        out,log = chat.play(d,'stub',lambda *_:(json.dumps(next(actions)),{}))
        self.assertTrue(grade.grade(self.t,d,out)['strict'])
        self.assertFalse(log['usage_complete'])

    def test_malformed(self):
        out,log = chat.play(self.d,'stub',lambda *_:('no',{}))
        self.assertTrue(log['exhausted'])
        self.assertFalse(grade.grade(self.t,self.d,out)['strict'])

    def test_offline(self):
        def fail(*args):
            raise TimeoutError()
        self.assertEqual(chat.play(self.d,'stub',fail)[1]['transport'],'TimeoutError')

    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root/'config.json'
            cfg.write_text(json.dumps(dict(train=5,test=3,seed=19,bootstrap=50)))
            dst = root/'results'
            run.run(Namespace(config=cfg,out=dst,data=root/'data',model=None,limit=None))
            report.report(dst)
            self.assertEqual(180,len(list(report.read(dst))))
            self.assertTrue((dst/'paired.csv').is_file())
