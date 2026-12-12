"""Numerical tests use artificial arrays. No LLM responses are simulated."""
import unittest
import numpy as np
from scipy.optimize import check_grad
from verifier import _loss, decide, balanced_score, fit, predict_heads


class VerifierTests(unittest.TestCase):
    def test_incompatible_evidence(self):
        p = np.array([[.95,.2,.1,.1], [.2,.95,.1,.1]])
        grade, idx, q = decide(p)
        self.assertEqual((grade,idx), ("0",0))
        self.assertAlmostEqual(q[1],.19)
        self.assertAlmostEqual(p.max(0)[:2].prod(),.9025)

    def test_order_and_duplicates(self):
        rng = np.random.default_rng(3)
        for _ in range(100):
            p = rng.uniform(size=(12,4))
            q = decide(p)[2]
            self.assertTrue((np.diff(q)<=0).all())
            np.testing.assert_allclose(q,decide(np.vstack([p,p]))[2])
        self.assertEqual(decide(np.empty((0,4)))[:2],("NE",None))
        self.assertEqual(decide([[1,1,1,1]]*2)[:2],("3",0))
        with self.assertRaises(ValueError):
            decide([[np.nan,0,0,0]])

    def test_score(self):
        y = np.array([["NE"]*5, ["0","1","2","3","0"]])
        yes = np.ones(y.shape,bool)
        self.assertEqual(balanced_score(y,y,yes,yes)[0],1.)
        self.assertEqual(balanced_score(y,np.full_like(y,"NE"),yes,yes)[0],.5)
        self.assertEqual(balanced_score(y,y,yes,~yes)[0],.5)
        self.assertEqual(balanced_score(y,y,~yes,yes)[0],0.)
        with self.assertRaises(ValueError):
            balanced_score(y[:1],y[:1],yes[:1],yes[:1])

    def test_gradient(self):
        rng=np.random.default_rng(8)
        z=rng.normal(size=(5,3))
        grades=np.arange(-1,4)[:,None]
        args=(z,grades>=np.arange(4),grades>=np.arange(-1,3),2)
        theta=rng.normal(size=20)
        err=check_grad(lambda t:_loss(t,*args)[0], lambda t:_loss(t,*args)[1],theta)
        self.assertLess(err,1e-6)

    def test_toy_fit(self):
        z=np.eye(5)
        labels=['NE','0','1','2','3']
        heads=predict_heads(z,fit(z,labels,seed=7))
        self.assertEqual([decide(p[None,:])[0] for p in heads],labels)


if __name__=="__main__":
    unittest.main()

