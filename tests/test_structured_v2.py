"""Negative and positive controls. No Hub, secrets, held-out data or pretrained weights."""
import json
import unittest
from copy import deepcopy
from types import SimpleNamespace

import numpy as np
from src.common import PRO
from src.route63 import diagnose
from src.structured_v2 import GreedyGuard, State


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(',',':')).encode()


class Grammar(unittest.TestCase):
    def setUp(self):
        self.src = json.loads((PRO/'demo.document.json').read_text())
        self.demo = json.loads((PRO/'demo.response.json').read_text())
        self.raw = dump(self.demo)
        self.s = State(self.src)

    def test_tokens_cross_boundaries(self):
        for width in (1,2,7,41,1024):
            state = self.s
            for i in range(0,len(self.raw),width):
                state = state.feed(self.raw[i:i+width])
            self.assertEqual(state.action,'complete')
            self.assertIsNone(state.feed(b' text'))
        self.assertNotEqual(self.s.feed(self.raw[:-1]).action,'complete')
        self.assertEqual(self.s.action,'record')

    def test_fences_and_wrong_shape(self):
        for token in [b'```json', b'{', b'[{}]', b'Here is ', b' []',
                      b'[{"dimension":"C"', b'[{"dimension":"M","grade":2']:
            self.assertIsNone(self.s.feed(token))
        for a,b in [(b'"grade":"2"',b'"grade":2'),(b'"C"',b'"M"'),
                    (b'"missing_fact":null',b'"missing_fact":""'),
                    (b'"episodes":[{',b'"episodes":[]{'),
                    (b'"S002"',b'"S009"'),(b'BTC closed',b'BTC opened'),
                    (b'BTC closed',b'btc closed'),(b'"actor":',b'"grade":')]:
            self.assertIn(a,self.raw)
            self.assertIsNone(self.s.feed(self.raw.replace(a,b,1)))

    def test_branch_and_grade_ceiling(self):
        ep = self.demo[0]['episodes'][0]
        for label in ['0','1','2','3']:
            self.demo[0]['grade']=ep['grade']=label
            self.assertEqual(self.s.feed(dump(self.demo)).action,'complete')
        ep['grade']='0'
        self.assertIsNone(self.s.feed(dump(self.demo)))
        self.demo[0]['episodes'].append(dict(ep,grade='3'))
        self.assertEqual(self.s.feed(dump(self.demo)).action,'complete')
        self.demo[0]['grade']='2'
        self.assertIsNone(self.s.feed(dump(self.demo)))

    def test_order_and_parallelism(self):
        ep = self.demo[0]['episodes'][0]
        ep['sentence_ids'] = ['S001','S002']
        self.assertIsNone(self.s.feed(dump(self.demo)))
        ep['quotes'] = ['Atlas','BTC']
        self.assertEqual(self.s.feed(dump(self.demo)).action,'complete')
        ep['quotes'].append('BTC')
        self.assertIsNone(self.s.feed(dump(self.demo)))
        ep['quotes'] = ['BTC','BTC']
        for ids in [['S002','S001'],['S001','S001']]:
            ep['sentence_ids']=ids
            self.assertIsNone(self.s.feed(dump(self.demo)))
        ep['sentence_ids'],ep['quotes']=['S002'],['BTC']
        self.demo[0]['episodes'].append(dict(ep,sentence_ids=['S001']))
        self.assertIsNone(self.s.feed(dump(self.demo)))

    def test_byte_fallback_and_escaped_quotes(self):
        text = 'BTC “A” 🪙, "dólar"\n0.1% \\ test'
        ep = self.demo[0]['episodes'][0]
        self.src['S002']=text
        ep['quotes']=[text]
        ep['actor']=text
        s=State(self.src)
        for c in dump(self.demo):
            s=s.feed(bytes([c]))
            self.assertIsNotNone(s)
        self.assertEqual(s.action,'complete')
        self.assertEqual(diagnose(dump(self.demo).decode(),self.src)['reason'],'válida')
        self.assertIsNone(State(self.src).feed(dump(self.demo).replace(b'BTC',b'\xff',1)))

    def test_ne_is_a_choice(self):
        items=[dict(dimension=d,grade='NE',justification='gap',missing_fact='price',episodes=[])
               for d in 'MCLRU']
        self.assertEqual(self.s.feed(dump(items)).action,'complete')
        for key,value in [('missing_fact',None),('missing_fact',' \n '),('justification',''),
                          ('episodes',self.demo[0]['episodes'])]:
            m=deepcopy(items)
            m[2][key]=value
            self.assertIsNone(self.s.feed(dump(m)))

    def test_logits_and_early_eos(self):
        vocab=SimpleNamespace(pieces={0:b'`',1:self.raw},buckets=[np.array([],int)]*256,
                              native=lambda ids:self.raw.decode() if ids else '')
        vocab.buckets[91]=np.array([1])
        g=GreedyGuard(vocab,self.src,8,[2,3])
        self.assertEqual(g.choose(np.array([20.,1.,60.,40.,100.])),1)
        self.assertEqual(g.choose(np.array([60.,80.,2.,4.,90.])),3)
        self.assertEqual(g.forced,2)
        with self.assertRaises(ValueError):
            GreedyGuard(vocab,self.src,8,[2]).choose(np.array([1.,-np.inf,2.]))

    def test_truncation_and_mismatch(self):
        vocab=SimpleNamespace(pieces={0:self.raw[:-1],1:b']'},native=lambda ids:'broken')
        g=GreedyGuard(vocab,self.src,1,[2])
        g.state=g.state.feed(vocab.pieces[0])
        g.selected=[0]
        self.assertEqual(g.finish([0])[1:], (False,False))
        g.state=g.state.feed(b']')
        g.selected.append(1)
        with self.assertRaisesRegex(ValueError,'mismatch'):
            g.finish([0,1])
