"""Only synthetic paired observations and public, historical aggregate counts."""
import csv
import io
import unittest

import numpy as np
from scipy.stats import binomtest, binom
from src import v31_contrasts as c


class PairedChecks(unittest.TestCase):
    def setUp(self):
        self.keys = [(f'v{i}', f'g{i}') for i in range(17)]
        self.base = {m: dict.fromkeys(self.keys, False) for m in c.MODELS}
        self.after = {m: {key: j < 7 for j,key in enumerate(self.keys)} for m in c.MODELS}

    def test_mcnemar_all_tables(self):
        self.assertEqual(c.mcnemar(0, 0), 1)
        for n in range(1, 18):
            for g in range(n+1):
                self.assertAlmostEqual(c.mcnemar(g, n-g), binomtest(g, n, .5).pvalue)

    def test_holm_monotone_and_capped(self):
        adjusted = c.holm({'B2':.02,'B3':.9,'B1':.019})
        self.assertAlmostEqual(adjusted['B1'],.057)
        self.assertAlmostEqual(adjusted['B2'],.057)
        self.assertEqual(adjusted['B3'],.9)
        self.assertEqual(c.holm(dict.fromkeys(c.MODELS, .9))['B3'],1.)

    def test_matching_and_direction(self):
        self.after['B1'] = dict(reversed(list(self.after['B1'].items())))
        out = c.compare_documents(self.keys, self.base, self.after)
        for row in out.values():
            self.assertEqual((row['gained'], row['lost']), (7,0))
            self.assertAlmostEqual(row['delta'],7/17)
            self.assertAlmostEqual(row['p_holm'],3/64)
            self.assertIsNone(row['relative_delta'])
            self.assertEqual(row['ci95'],out['B1']['ci95'])
        reverse = c.compare_documents(self.keys,self.after,self.base)['B1']
        self.assertEqual(reverse['relative_delta'],-1.)
        self.assertAlmostEqual(reverse['delta'],-7/17)

    def test_incomplete_not_invalid(self):
        self.after['B2'].pop(self.keys[0])
        with self.assertRaises(ValueError):
            c.compare_documents(self.keys,self.base,self.after)

    def test_duplicated_family(self):
        keys = [(a, 'g0') for a, _ in self.keys]
        with self.assertRaises(ValueError):
            c.compare_documents(keys,self.base,self.after)

    def test_shared_draws_and_totals(self):
        w = c.family_weights()
        expected = np.random.default_rng(1701).integers(17,size=(10000,17))
        np.testing.assert_array_equal(w[:, 1], (expected==1).sum(axis=1))
        np.testing.assert_array_equal(w.sum(axis=1),np.full(10000,17))
        rows = [(3,1,3,1)]*16+[(10,0,10,0)]
        metric = c.paired_ratio(rows,w)
        self.assertEqual(metric['v2'],58/16)
        self.assertEqual(metric['ci95'],[0.,0.])

    def test_undefined_replicates(self):
        w = c.family_weights()
        rows = [(1,0,1,1)]*16 + [(1,1,1,1)]
        metric = c.paired_ratio(rows, w)
        self.assertEqual(metric['undefined'], int((w[:,16] == 0).sum()))
        self.assertGreater(metric['undefined'], 0)
        self.assertIsNone(metric['ci95'])
        unsupported = c.paired_ratio([(1,0,1,1)]*17,w)
        self.assertIsNone(unsupported['delta'])
        self.assertEqual(unsupported['undefined'], 10000)

    def test_ceiling_and_power(self):
        self.assertEqual(c.favorable_power(16,1.,0.,.05),0.)
        self.assertEqual(c.mcnemar(1,0),1.)
        self.assertAlmostEqual(c.favorable_power(0,.5,0.),binom.sf(6,17,.5))
        self.assertAlmostEqual(c.favorable_power(1,.5,0.,.05),binom.sf(5,16,.5))

    def test_design_table_reproduces_file(self):
        results=list(c.design())
        self.assertEqual(len(results),24)
        buf = io.StringIO()
        writer=csv.DictWriter(buf,fieldnames=list(results[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
        path=c.ROOT/'results/diagnostics/e1_v3/design_power_v31.csv'
        self.assertEqual(buf.getvalue(),path.read_text())
