import unittest,json,zipfile
from bounds import *
import offline
from corpus import ROOT
from src.v4b import synthetic,verify,Wire,ARMS
from src.e2.stats import holm,mcnemar
from src.e2.postrun import matrix
from src.e2.controls import LEX
from src.baselines.evaluation import RULES
from report import binary
class Audit(unittest.TestCase):
    def test_wire(self):
        for arm in ARMS:
            source,raw=synthetic(arm)
            self.assertEqual([r['grade'] for r in verify(raw,source,arm)['verified']],list(range(-1,4)))
            state=Wire(source,arm)
            for c in raw.encode():state=state.feed(bytes([c]))
            self.assertEqual(state.action,'complete')
            for bad in (raw[:-1],raw.replace('-1','-2',1),raw.replace('S001','S999')):
                with self.assertRaises(ValueError):verify(bad,source,arm)
    def test_counts(self):
        self.assertEqual(binary(60,50,119,21)['BA'],(60/81+50/169)/2)
        a=matrix([-1,0,3],[-1,0,np.nan])
        self.assertTrue(a[0,0]==a[1,1]==a[4,5]==1)
        self.assertTrue(np.isnan(binary(0,50,0,0)['BA']))
    def test_control_identity(self):
        self.assertEqual(LEX,offline.LEX);self.assertEqual(RULES,offline.RULES)
        self.assertEqual(offline.controls({}),{})
    def test_rules(self):
        tags=[m+'/'+a for m in ('B1','B2','B3') for a in ('B1','B2')]
        for x in it.product((0,1),repeat=6):
            g=offline.gates(dict(zip(tags,x)),(1,0))
            self.assertEqual(len(g),28)
            self.assertEqual(g['ALL/B2','C8-2'],sum(x[1::2])>=2)
            self.assertEqual(g['ALL/B2','C8-3'],all(x[1::2]))
            for k,v in zip(tags,x):
                self.assertEqual(g[k,'C6-AND'],v);self.assertEqual(g[k,'C7-OR'],v)
    def test_bounds(self):
        t=pd.read_csv(T/'limits.csv')
        self.assertEqual(len(t),84)
        self.assertTrue((t.BA_lo<=t.BA_hi).all())
        for k in ['TP','FP','TP_lost','FP_fixed','FN_fixed','TN_lost']:
            self.assertTrue((t[k+'_lo']<=t[k+'_hi']).all())
        self.assertTrue((t.query("base.str.endswith('/B1') and rule=='C6-AND'",engine='python').TP_lo.values==[35]*3+[36]*6).all())
        d=pd.read_csv(T/'decisions.csv')
        self.assertEqual(len(d),28);self.assertTrue(d.decision.eq('reject').all())
    def test_partition(self):
        t=pd.read_csv(T/'shared.csv')
        self.assertTrue((t[['all_wrong','one_right','two_right','three_right']].sum(axis=1)==50).all())
        c=pd.read_csv(T/'ordinal.csv')
        self.assertEqual(c[['d0','d1','d2','d3']].values.sum(),449)
        self.assertEqual(c.pairs.sum(),449)
    def test_multiplicity(self):
        self.assertEqual(mcnemar([1],[1]),1)
        self.assertTrue(np.allclose(holm([.04,.01,.02]),[.04,.03,.04]))
    def test_family(self):
        from collections import Counter
        blocks={str(i):Counter(p=2 if i<38 else 1,n=4 if i<40 else 3,keep=6 if i<38 else (5 if i<40 else 4),tp=1,tn=1) for i in range(43)}
        r=offline.analyze({('fixture','unit'):blocks})[0]
        self.assertEqual((r['low'],r['high'],r['failed']),(0,0,0))
    def test_closed(self):
        with self.assertRaises(ValueError):offline.assemble([],{}, {},{}, {},{})
    def test_artifact(self):
        with zipfile.ZipFile(D/'E315_Windows.zip') as z:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(n.endswith(('.enc','.key','.json','.bin')) for n in z.namelist()))
if __name__=='__main__':unittest.main()
