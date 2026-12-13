"""No live inputs. The validation split supplies pseudonyms and scheduled counts only."""
from copy import deepcopy
from datetime import datetime, timezone
from itertools import product
from unittest import TestCase
from src import colab_report as report
from src import colab_readings as readers
from src.common import DIM


class OutputTests(TestCase):
    def setUp(self):
        self.ids, self.expected = report.cohort()
        self.docs = {v:{'S001':'Artificial text.'} for v in self.ids.id_version}
        self.mapping, self.sig = readers.packet(self.docs,'A')
        self.form = dict(role='A',rubric='v2',signature=self.sig,answers={})
        self.item = dict(checked=True,grade='NE',reason='Fixture',missing='Fixture',
                         episodes=[],date_utc=datetime.now(timezone.utc).isoformat())
        self.key = next(iter(self.mapping))+'-L'

    def test_independent_slots(self):
        a = readers.collect(self.form,self.docs,'A')
        self.assertEqual(a,{})
        self.assertEqual(readers.agreement_report(a,{})['L']['pending'],17)
        with self.assertRaises(ValueError):
            readers.collect(self.form,self.docs,'B')
        self.form['answers'][self.key] = self.item
        self.assertEqual(len(readers.collect(self.form,self.docs,'A')),1)
        self.item['missing']=''
        with self.assertRaises(ValueError):
            readers.collect(self.form,self.docs,'A')

    def test_blind_quote(self):
        self.form['answers'][self.key] = self.item
        self.item.update(grade='0',missing='',episodes=[dict(grade='0',actor='Party',
                       event='test',exposure='test',citations='S001 | Artificial text.')])
        self.assertEqual(len(readers.collect(self.form,self.docs,'A')),1)
        self.item['episodes'][0]['citations']='S001 | Changed'
        with self.assertRaises(ValueError):
            readers.collect(self.form,self.docs,'A')

    def test_merge_and_pairs(self):
        rows = [dict(version=v,window=w,grades=['NE']*5,elapsed_s=1)
                for v,w in self.expected]
        base = report.document_rows(rows,self.ids)
        self.assertEqual(len(base),17)
        self.assertTrue(all(x['valid'] for x in base.values()))
        next(r for r in rows if r['window']==2)['grades'][1]='⊥'
        revised = report.document_rows(rows,self.ids)
        self.assertEqual(sum(x['valid'] for x in revised.values()),16)
        runs = {(m,a):([],base if a=='compact' else revised,{})
                for m,a in product(report.SCOPE,report.ARMS)}
        pairs = list(report.pairs(self.ids,runs))
        self.assertEqual(len(pairs),18)
        self.assertAlmostEqual(pairs[0]['delta_pp'],100/17)
        self.assertEqual(pairs[0]['only_left'],1)
        self.assertTrue(pairs[-1]['degenerate'])

    def test_score_gates(self):
        docs = {}
        gold = []
        episodes = {}
        support = {}
        for j,t in enumerate(self.ids.itertuples()):
            v = t.id_version
            g = 'NE' if j%2==0 else '0'
            docs[v] = dict(grades=[g]*5)
            episodes[v] = [] if g=='NE' else [dict(signature='s'+d,dimension=d,grade=g) for d in DIM]
            ep = [(e['signature'],'digest','digest',e['dimension'],g) for e in episodes[v]]
            gold.append(dict(id=v,group=t.group_id,date=t.date,text_hash=t.sha256_version_textual,
                             stage='validation',grades=[g]*5,events=ep))
            if g!='NE':
                for m,a,d in product(report.SCOPE,report.ARMS,DIM):
                    support['/'.join([m,a,v,d])] = True
        runs = {(m,a):([],docs,dict(episodes=episodes)) for m,a in product(report.SCOPE,report.ARMS)}
        pending = readers.compute(gold,runs,{})['original'][1]
        self.assertIsNone(pending['S']['models']['B1']['value'])
        self.assertEqual(pending['F1']['models']['B1']['value'],1)
        result = readers.compute(gold,runs,support)['compact'][1]
        self.assertAlmostEqual(result['S']['models']['B3']['value'],1)
        self.assertEqual(len(result['S']['pairs']),3)
        self.assertNotIn('documents',result)
        empty = deepcopy(gold)
        for doc in empty:
            doc.update(grades=['NE']*5,events=[])
        self.assertIsNone(readers.compute(empty,runs,support)['original'][1]['S']['models']['B1']['value'])
