import unittest
import numpy as np
from methods import *
from evaluate import *
from adapters import train,size,ARCH
class Tests(unittest.TestCase):
    def test_binary(self):
        a=metrics(61,20)
        self.assertTrue(feasible(a))
        self.assertAlmostEqual(a['precision'],61/81)
        self.assertFalse(feasible(metrics(61,21)))
        self.assertTrue(np.isnan(metrics(0,0)['MCC']))
    def test_search(self):
        q=pd.read_csv(T/'envelope.csv')
        self.assertEqual(q.binary_points.sum(),511)
        self.assertTrue(all(feasible(metrics(t,f))==(t>=61 and 3*f<=t) for t in range(82) for f in range(170)))
    def test_ceilings(self):
        x=pd.read_csv(T/'information.csv')
        self.assertTrue((x.FP_expected_floor>27).all())
        self.assertTrue((x.exact_hits_ceiling==169).all())
        for i,m in enumerate(names):
            c=tab('confusion').query("arm=='V4-B2' and model==@tag",local_dict={'tag':'B'+str(i+1)})[['NE','0','1','2','3']].values
            best=max(metrics(int(c[1:,mask].sum()),int(c[0,mask].sum()))['BA'] for mask in map(list,itertools.product([True,False],repeat=5)))
            self.assertAlmostEqual(best,x.BA_ceiling[i])
    def test_paths(self):
        rec=capture({'a':[0],'b':[1,1]},dict(a=[[0,0]],b=[[0,0],[0,0]]))
        np.testing.assert_allclose(rec['conditional'],[2/3,1/3])
        with self.assertRaises(ValueError):capture({'a':[0],'b':[0,1]},dict(a=[],b=[]))
    def test_ordinal(self):
        np.testing.assert_allclose(distribution(.6,[.8,.6,.2]),[.4,.12,.12,.24,.12])
        self.assertEqual(ordinal_loss([1,1,0],2),0)
        with self.assertRaises(ValueError):distribution(.7,[.3,.8,.1])
    def test_no_scores(self):
        with self.assertRaises(ValueError):temperature([0,1],[0,1])
        with self.assertRaises(ValueError):threshold([0,1],[0,1],.5,.5)
        with self.assertRaises(ValueError):calibration([0,0],[0,0])
    def test_math_only(self):
        y=[0,1,0,1];q=[.1,.3,.7,.9]
        self.assertIsNone(threshold(q,y,1,1))
        self.assertAlmostEqual(calibration(q,y)['brier'],.25)
        self.assertGreater(temperature([-2,-1,1,2],y,.01),0)
        np.testing.assert_array_equal(frontier([[1,1],[2,2],[1,0],[0,1]]),[False,False,True,True])
    def test_group(self):
        g=np.repeat(np.arange(5),3)
        for a,b in grouped(g,k=3):self.assertFalse(set(g[a])&set(g[b]))
        v=pd.read_csv(T/'splits.csv')
        self.assertEqual(len(v),57);self.assertEqual(v.overlap.sum(),0)
        self.assertEqual(v.query("scheme=='source'").excluded.sum(),2)
    def test_inactive(self):
        with self.assertRaises(PermissionError):train()
        self.assertTrue(all(size(s,16)==2*size(s,8) for s in ARCH))
        self.assertTrue(all(not json.loads(p.read_text())['enabled'] for p in (D/'prompts').glob('*.json')))
if __name__=='__main__':unittest.main()
