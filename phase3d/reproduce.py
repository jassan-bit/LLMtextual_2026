"""Run from repository root with python -m phase3d.reproduce."""
from .design import *
from .cost import cost
import subprocess as sp,concurrent.futures as cf,tempfile
def run():
 with tempfile.TemporaryDirectory() as tmp:
  binary=Path(tmp)/'simulate'
  sp.run(['g++','-O3','-std=c++17','phase3d/power.cpp','-o',binary],check=True)
  (P/'sim').mkdir(exist_ok=True)
  def one(x):
   i,d=x
   with (P/'sim'/f'{i}-{d}.csv').open('w') as f:sp.run([binary,str(i),str(d)],stdout=f,check=True)
  with cf.ThreadPoolExecutor(5) as pool:list(pool.map(one,[(i,d) for i in range(5) for d in [0,3,5,10,15]]))
 coverage();power();reliability();cost()
 sp.run(['python','-m','unittest','phase3d.test_design'],check=True)
if __name__=='__main__':run()
