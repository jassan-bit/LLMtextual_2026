"""Synthetic checks and integrity of the aggregate release. No private files required."""
import json
import unittest

import numpy as np

from src.colab_agreement import counts, shared_draws, summarize
from src.colab_report import RUN, load_runs


def answer(g, refs=''):
    return dict(grade=g, episodes=[{'citations':refs}] if refs else [])


class AgreementTests(unittest.TestCase):
    def test_ne_without_variation(self):
        ne = answer('NE')
        row = np.array([counts(ne, ne)], float)
        stats = summarize(row, np.ones((4, 1)))
        self.assertEqual(stats['exact']['value'], 1.)
        for name in ['kappa_bin', 'jaccard']:
            self.assertIsNone(stats[name]['value'])
            self.assertIsNone(stats[name]['ci95'])
            self.assertEqual(stats[name]['unsupported'], 4)

    def test_distinguish_grade_binary_and_citations(self):
        ne = answer('NE')
        x = answer('1', 'S001 | a\nS002 | b')
        y = answer('2', 'S002 | b\nS003 | c')
        z = answer('1', 'S003 | c')
        v = np.array([counts(x,y), counts(x,z), counts(ne,ne)], float)
        stats = summarize(v, np.array([[1,1,1],[0,0,3]]))
        self.assertEqual(stats['matches'], 2)
        self.assertEqual(stats['disjoint_evidence'], 1)
        self.assertAlmostEqual(stats['jaccard']['value'], 1/6)
        self.assertEqual(stats['kappa_bin']['value'], 1.)
        self.assertIsNone(stats['kappa_bin']['ci95'])

    def test_family_draws(self):
        for block in (1, 4):
            w = shared_draws(['a','a','b','c','d','e'], block)
            self.assertTrue(np.array_equal(w[:,0], w[:,1]))
            self.assertTrue((w[:,1:].sum(axis=1) == 5).all())

    def test_aggregate_release(self):
        doc = json.loads((RUN/'agreement_v2.json').read_text())
        pooled = doc['pooled']
        self.assertTrue(doc['pre_adjudication'])
        self.assertEqual(pooled['pairs'], 85)
        for key in ('matches','pairs','both_numeric','both_NE','only_A','only_B',
                    'same_evidence','disjoint_evidence'):
            self.assertEqual(pooled[key], sum(x[key] for x in doc['dimensions'].values()))
        self.assertEqual(pooled['matches'], 84)
        self.assertAlmostEqual(pooled['kappa_bin']['value'], 1-85/(23*63+22*62))
        self.assertEqual(len(doc['model_diagnostics']), 6)
        _, runs = load_runs()
        for arm in doc['model_diagnostics']:
            wins, cases, _ = runs[arm['model'],arm['arm']]
            self.assertEqual(arm['valid_windows'], sum(w['valid'] for w in wins))
            self.assertEqual(arm['readable'], sum(w['json'] for w in wins))
            self.assertEqual(arm['invalid_dimensions'], sum(c['invalid'] for c in cases.values()))
            self.assertIsNone(arm['S'])
            self.assertIsNone(arm['micro_F1'])
