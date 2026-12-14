"""Aggregate controls only. No forms or private traces."""
import unittest
from src.v3_diagnostic import BAD, metric, letters, profile, shared_draws, ci


class Diagnostic(unittest.TestCase):
    def test_invalid_and_ne(self):
        r = metric(['NE', '1', '0'], [BAD, '0', 'NE'])
        self.assertEqual(r['matrix'][0][5], 1)
        self.assertEqual(r['valid'], 2)
        self.assertEqual(r['mae_ordinal'], 1)
        self.assertIsNone(r['kappa_linear'])
        self.assertIsNone(r['macro_f1_all_five'])
        self.assertEqual(r['under'], 1)
        self.assertEqual(r['recall_numeric'], .5)

    def test_constant(self):
        r = metric(['NE']*5, [BAD]*5)
        self.assertIsNone(r['micro_f1_label'])
        self.assertIsNone(r['kappa_evaluable'])
        self.assertEqual(r['penalized_exact'], 0)

    def test_kappa(self):
        y = ['NE','0','1','2','3']
        r = metric(y, y)
        for k in ['micro_f1_label','macro_f1_all_five','kappa_linear','kappa_evaluable','kappa_nominal']:
            self.assertEqual(r[k], 1)

    def test_traces(self):
        row = dict(raw='[{"dimension":"M","grade":"NE","justification":"X",',
                   complete=False,token_ids=[58,4913,42539,44],output_tokens=4)
        self.assertEqual(profile('B1',row)[0]['cut'],1)
        with self.assertRaises(ValueError):
            profile('B2',row)
        self.assertFalse(any(map(letters, ['.',' NULL ',':',' , '])))

    def test_grouped(self):
        w = shared_draws(['a','a','b'])
        self.assertTrue((w[:,0]==w[:,1]).all())
        self.assertIsNone(ci(w,[1,1,0],[1,1,0])['ci95'])

