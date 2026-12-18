"""Pure unit tests. Numeric fixtures have no connection to financial documents or model outputs."""
import unittest
from pipeline import *
from statistics17 import *
from plan import membership,pick,selection
from jsonschema import ValidationError
class Checks(unittest.TestCase):
    def test_lock(self):
        self.assertFalse(CFG['enabled']);self.assertEqual(CFG['authorized_calls']+CFG['authorized_units'],0)
        for f,args in [(pilot,[]),(premask,[None]*3),(extraction,[None]*4),(evaluate_document,[None]*5)]:
            with self.assertRaises(PermissionError):f(*args)
    def test_binary_stability(self):
        a=paths([[[10000,9999]],[[10000,9999]]],[[0],[1]])
        self.assertAlmostEqual(a['q'],expit(-1));self.assertAlmostEqual(a['margin'],-1)
        self.assertEqual(binary([1,0,0,1],[1,0,1,1])['TP'],2)
    def test_branch(self):
        a=paths([[[0,0]],[[0,0],[0,0]]],[[0],[1,0]])
        self.assertAlmostEqual(a['q'],1/3)
        with self.assertRaises(ValueError):paths([[[0,0]],[[0,0],[0,0]]],[[0],[0,1]])
    def test_swap(self):
        z=[[[0,2]],[[0,2]]];ids=[[0],[1]]
        self.assertAlmostEqual(paths(z,ids,reverse=True)['q'],1-paths(z,ids)['q'])
        self.assertAlmostEqual(paths(z,ids,bias=2)['q'],.5)
    def test_json(self):
        x={k:[] for k in KEYS}
        self.assertEqual(resolve(json.dumps(x),{}),x)
        with self.assertRaises(ValueError):strict('{"a":1,"a":2}')
        with self.assertRaises(ValidationError):resolve('{}',{})
    def test_ids(self):
        x={k:[] for k in KEYS}
        x['U']=[dict(ids=['S001'],actor='',event='',asset='',channel='',consequence='',time='',modality='unclear',polarity='mixed')]
        with self.assertRaises(ValueError):resolve(json.dumps(x),{})
        e=resolve(json.dumps(x),{'S001':'unit'})['U']
        self.assertEqual(e[0]['quotes'],['unit']);self.assertEqual(reason(e,True),'review')
        self.assertEqual(reason([],True),'review');self.assertEqual(reason([],False),'negative')
    def test_nonfinite(self):
        with self.assertRaises(ValueError):paths([[[float('nan'),0]],[[0,0]]],[[0],[1]])
        with self.assertRaises(ValueError):fit([0,1],[0,1])
        with self.assertRaises(ValueError):binary([1,0],[1,np.nan])
    def test_calibrators(self):
        s=np.linspace(-2,2,14);y=np.array([0,1,0,0,1,0,1,0,1,0,1,1,0,1])
        for k in ['temperature','regularized','platt','isotonic','beta']:
            fn,_=fit(s,y,k,.01 if k in ['regularized','beta'] else 0)
            a=fn(s);self.assertTrue((np.diff(a)>=-1e-10).all())
            if k in ['temperature','regularized']:self.assertTrue(((a>=.5)==(s>=0)).all())
    def test_losses(self):
        m=discrimination([.1,.3,.7,.9],[0,1,0,1]);self.assertAlmostEqual(m['Brier'],.25)
        self.assertAlmostEqual(m['NLL'],-np.log(.9*.3)/2)
        self.assertLessEqual(m['ECE'],m['MCE'])
    def test_threshold(self):
        for k in ['BA','J','F1','F2','MCC','utility']:
            best,r=search([.1,.3,.7,.9],[0,0,1,1],k,cost=(1,1))
            self.assertAlmostEqual(best['BA'],1)
            self.assertTrue(all(a['FP']>=b['FP'] and a['FN']<=b['FN'] for a,b in zip(r,r[1:])))
        self.assertIsNone(search([.1,.3,.7,.9],[0,1,0,1])[0])
    def test_bootstrap(self):
        y=[0,1]*5;g=np.repeat(np.arange(5),2)
        a=paired(y,y,y,g)
        self.assertEqual(a,paired(y,y,y,g));self.assertEqual(a['CI'],[0.,0.])
        self.assertIsNone(paired([0,1],[0,1],[0,1],[0,1])['CI'])
    def test_holm(self):
        np.testing.assert_allclose(holm([.04,.01,.02]),[.04,.03,.04])
        self.assertEqual(holm([None,.02]),[None,.04])
        with self.assertRaises(ValueError):mcnemar([0,1],[1,1],[2,2])
    def test_partitions(self):
        selection()
        m=membership();self.assertEqual(len(set(x.cluster for x in pick(m))),20)
        self.assertEqual([x.doc for x in pick(m)],[x.doc for x in pick(m.sample(frac=1,random_state=1))])
    def test_integrity(self):
        self.assertEqual(digest(read('prompts/P0.txt').encode()),'4d48daa4e7e6ad2f0cc436637748a79ea4db9319d4b5f767d06f8bfdc53ee5e2')
        self.assertEqual(schema(),json.loads(read('evidence.schema.json')))
        with self.assertRaises(ValueError):record({}, {},'')
    def test_review(self):
        a=gate_metrics([0,1,0,1],[0,-1,-2,1])
        self.assertEqual(a['coverage'],.5);self.assertEqual(a['scheduled_BA'],.5)
        self.assertEqual(a['valid']['BA'],1)
    def test_leakage(self):
        with self.assertRaises(ValueError):swap_test([0,1],[0,1],[1,2])
        with self.assertRaises(ValueError):paths([[[0,1]],[[1,0]]],[[0],[1]])
    def test_frontier(self):
        _,r=search([.1,.2,.8,.9],[0,0,1,1])
        self.assertEqual(pareto(r)[0]['BA'],1.)
        self.assertEqual(len(sensitivity_table([.2,.8],[0,1],.5,.1,[.1,.5])),6)
if __name__=='__main__':unittest.main()
