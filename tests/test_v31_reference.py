"""Aggregate only. Does not create or simulate any V3.1 result."""
import unittest
import json
from src.v31_reference import historical, costs, semantic_counts, DIAGNOSTIC


class Comparisons(unittest.TestCase):
    def test_totals(self):
        out=historical()
        self.assertEqual(out['prior_attempts'],261)
        self.assertEqual(out,json.loads(DIAGNOSTIC.with_name('historical_v31.json').read_text()))
        v2=[x for x in out['comparisons'] if x['version']=='V2']
        self.assertEqual([x['valid_documents'] for x in v2],[1,0,16])
        self.assertEqual(sum(x['truncated'] for x in v2),49)
        self.assertTrue(all(x['truncated'] is None for x in out['comparisons'] if x['version']!='V2'))

    def test_gemma(self):
        g=next(x['readings'] for x in historical()['comparisons'] if x['model']=='B3' and x['version']=='V2')
        for r,hits,ne in [('A',19,62),('B',20,63)]:
            x=g[r]
            self.assertEqual(x['valid_accuracy'],hits/80)
            self.assertAlmostEqual(x['penalized_accuracy'],hits/85)
            self.assertEqual(x['NE_among_zeros'],39/50)
            self.assertAlmostEqual(x['zeros_among_all_NE'],39/ne)
            self.assertIsNone(x['balanced_all_five'])

    def test_invalid(self):
        mat=[[0]*6 for _ in range(5)]
        mat[0][-1]=85
        r=semantic_counts(mat)
        self.assertEqual(r['penalized_accuracy'],0)
        self.assertIsNone(r['valid_accuracy'])
        self.assertIsNone(r['NE_among_zeros'])
        self.assertIsNone(r['balanced_supported'])
        self.assertIsNone(costs(30,0,10)['units_per_document'])
        self.assertIsNone(costs(30,0,10)['s_per_document'])
        self.assertAlmostEqual(costs(30,1,10)['s_per_document'],30)

    def test_denominators(self):
        mat=[[0]*6 for _ in range(5)]
        mat[0][0]=8
        mat[0][1]=2
        mat[1][1]=1
        mat[1][-1]=3
        r=semantic_counts(mat)
        self.assertAlmostEqual(r['balanced_supported'],0.9)
        self.assertAlmostEqual(r['precision'][1],1/3)
        self.assertEqual(r['recall'][1],1)
        self.assertAlmostEqual(r['penalized_accuracy'],9/14)
        with self.assertRaises(ValueError):
            semantic_counts([r[:5] for r in mat])
