"""Pruebas algebraicas con datos artificiales y controles de futuro."""
from conjunto import fit,grid
import numpy as np,unittest

class JointTest(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(189)
        self.y=rng.standard_t(5,size=140)
        self.lag=np.r_[0.,self.y[:-1],rng.normal(size=20)]
        self.x=np.column_stack([np.log1p(rng.poisson(8,160)),rng.normal(size=160)])
    def test_restricciones(self):
        for rho in grid:
            for k in [1,2]:
                obj,q,b,scale=fit(self.y,self.lag,self.x[:,:k],rho)
                self.assertTrue(np.all(q[:,1]<=q[:,0]+1e-8))
                self.assertLessEqual(q.max(),1e-8)
                self.assertLessEqual(b[1,1],b[1,0]+1e-8)
                self.assertLessEqual(b[1,0],1e-8)
    def test_futuro(self):
        a=fit(self.y,self.lag,self.x,.95)
        x=self.x.copy();x[145:,0]=1e5;x[145:,1]=-1e6
        lag=self.lag.copy();lag[145:]=100.
        b=fit(self.y,lag,x,.95)
        np.testing.assert_allclose(a[1][:145],b[1][:145],atol=1e-9)
        np.testing.assert_allclose(a[2],b[2],atol=1e-9)
        self.assertTrue(np.all(b[1][:,1]<=b[1][:,0]+1e-8))
    def test_anidado(self):
        for r in grid:
            self.assertLessEqual(fit(self.y,self.lag,self.x,r)[0],fit(self.y,self.lag,self.x[:,:1],r)[0]+1e-7)
    def test_choque(self):
        lag=self.lag.copy();lag[-1]=abs(lag[-1])+20
        for r in grid:
            a=fit(self.y,self.lag,self.x,r)[1]
            b=fit(self.y,lag,self.x,r)[1]
            self.assertTrue(np.all(b[-1]<=a[-1]+1e-8))
if __name__=='__main__':unittest.main()
