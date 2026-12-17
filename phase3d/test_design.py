from .design import *
import unittest,math
class Checks(unittest.TestCase):
 def test_counts(self):
  a=pd.read_csv(O/'T01_D1.csv').iloc[:,1:].values
  assert (a.sum(axis=1)==50).all() and a[:,0].sum()==169 and (a[:,0]<50).sum()==4
 def test_binomial(self):
  for n,p,k in [(100,.01,1),(50,.30,10),(200,.10,20)]:
   self.assertAlmostEqual(joint(n,p,k),sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1-k)))
  assert size(.01,1)==459 and size(.30,10,1)==49
 def test_grid(self):
  a=pd.read_csv(O/'T05_power.csv')
  assert len(a)==2205 and (a.testable<=a.estimable).all() and (a.bootlo<=a.boothi+1e-12).all()
  assert (a.estimable+a.undefined==10000).all() and a.mcse.max()<=.005
  assert (a.query('scenario==3').docs==a.query('scenario==3').families*2).all()
 def test_budget(self):
  a=pd.read_csv(O/'T09_cost.csv')
  assert np.allclose(a.inferences*2048,a.maxout) and np.allclose(a.inferences,a.windows*6)
  assert a.query("panel=='pilot'").forms.eq(210).all()
 def test_inventory(self):
  a=pd.read_csv(O/'inventory.csv');assert len(a)==30 and a.sha256.count()==28 and not a.admitted.sum()
  assert len(pd.read_csv(O/'overlap.csv'))==28*67+math.comb(28,2)
if __name__=='__main__':unittest.main()
