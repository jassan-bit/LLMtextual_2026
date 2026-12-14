"""Invariant checks for reporting. No private recovery or model calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import unittest
from src import v31_tables as t


class PublicationTests(unittest.TestCase):
    def test_deltas(self):
        rows=[dict(model=m,version=v,document_rate=n/17,seconds=10+n,reference_units_per_complete=None)
              for m in t.MODELS for v,n in zip(t.ARMS,[0,0,1,3])]
        results=list(t.changes(rows))
        r=[s for s in results if s['measure']=='document_rate']
        self.assertTrue(all(s['relative_percent'] is None for s in r if s['baseline']!='V2'))
        self.assertAlmostEqual(r[2]['relative_percent'],200)
        self.assertAlmostEqual(r[0]['delta'],300/17)
        self.assertAlmostEqual(r[2]['delta'],200/17)
        self.assertTrue(all(s['delta'] is None for s in results if s['measure']=='reference_units_per_complete'))

    def test_serialization(self):
        with TemporaryDirectory() as directory:
            where=Path(directory)
            t.write('one.csv',[dict(a=0,b=None,c='NE')],where)
            self.assertEqual((where/'one.csv').read_text(),'a,b,c\n0,,NE\n')
            with self.assertRaises(ValueError):
                t.write('two.csv',[dict(a=float('inf'))],where)


@unittest.skipUnless((t.OUT/'report.json').is_file(),'Requires the closed public report')
class ClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x=t.report()
        cls.rows=list(t.performance(cls.x))

    def test_arms(self):
        self.assertEqual(len(self.rows),12)
        self.assertEqual(sum(r['attempts'] for r in self.rows),348)
        self.assertEqual(sum(r['input_tokens'] for r in self.rows if r['version']=='V3.1'),210316)
        for r in self.rows:
            self.assertTrue(0<=r['valid_windows']<=r['schema']<=r['readable_json']<=29)
            self.assertTrue(0<=r['valid_documents']<=min(17,r['valid_windows']))
            self.assertEqual(bool(r['valid_documents']),r['seconds_per_complete'] is not None)
            if r['version'].startswith('V1'):
                self.assertIsNone(r['truncated'])
            if r['version']=='V3.1':
                self.assertLessEqual(r['output_tokens'],2048*29)
                self.assertEqual(r['citations'],r['literal_hits'])

    def test_confusion(self):
        sem,cls,conf=t.class_tables(self.x)
        self.assertEqual((len(sem),len(cls),len(conf)),(144,720,720))
        for s in sem:
            self.assertIsNone(s['kappa_linear'])
            self.assertIsNone(s['macro_f1_all_five'])
            self.assertIsNone(s['balanced_all_five'])
            self.assertAlmostEqual(s['penalized_accuracy'],s['hits']/s['opportunities'])
            self.assertAlmostEqual(s['numeric_coverage']+s['abstention']+s['invalid']/s['opportunities'],1,5)
        for m in t.MODELS:
            for v in t.ARMS:
                for r in 'AB':
                    z=self.x['models'][m]
                    big=t.get_metric(z,v,r,'all')['matrix']
                    dims=[t.get_metric(z,v,r,d)['matrix'] for d in t.DIMS]
                    for i,row in enumerate(big):
                        for j,k in enumerate(row):
                            self.assertEqual(k,sum(a[i][j] for a in dims))

    def test_effects(self):
        effects=list(t.effects(self.x))
        for e in effects:
            self.assertEqual(e['undefined']>0,e['lower95'] is None)
            if e['v2']==0:self.assertIsNone(e['relative_percent'])
        for m in t.MODELS:
            d=self.x['completion'][m]
            self.assertAlmostEqual((d['gained']-d['lost'])/17,d['delta'])
            self.assertLessEqual(d['p_exact'],d['p_holm'])
            for r in 'AB':
                z=self.x['models'][m]['readings'][r]['all']
                for v,stage in [('v2','lost'),('v31','recovered')]:
                    self.assertEqual(z['shared']['decisions']+z[stage]['decisions'],z[v]['valid'])
                    self.assertEqual(z['shared'][v+'_hits']+z[stage][v+'_hits'],z[v]['details']['hits'])
                self.assertEqual(z['recovered']['decisions'],d['gained']*5)

    def test_derivatives(self):
        with TemporaryDirectory() as directory:
            t.build(self.x,Path(directory))
            files=list(Path(directory).glob('*.csv'))
            self.assertEqual(len(files),10)
            for p in files:
                self.assertEqual(p.read_bytes(),(t.OUT/p.name).read_bytes())
                with p.open() as f:
                    rows=list(csv.DictReader(f))
                    self.assertTrue(rows)
                    self.assertFalse({'doc','actor','request','sentence_ids','justification'} & rows[0].keys())


class NEControl(unittest.TestCase):
    def test_all_abstention_patterns_at_byte_level(self):
        """Post-hoc diagnostic of admissibility, no weights, logits or tokenizer."""
        from itertools import product
        import json
        from src.common import PRO
        from src.structured_v3 import Wire, expand
        fixture=json.loads((PRO/'demo.document.json').read_text())
        sid=next(k for k in fixture if k!='T000')
        for grades in product(('NE','0'),repeat=5):
            rows=[]
            for d,grade in zip(t.DIMS,grades):
                if grade=='NE':
                    rows.append([d,grade,'Not stated','Need data',[]])
                else:
                    rows.append([d,grade,'Control case',None,[['A','event','BTC',grade,[sid]]]])
            raw=json.dumps(rows,separators=(',',':'))
            state=Wire(fixture,2048)
            for b in raw.encode():
                state=state.feed(bytes([b]))
                self.assertIsNotNone(state)
            self.assertEqual(state.action,'complete')
            self.assertEqual(tuple(x['grade'] for x in expand(raw,fixture)[0]),grades)
