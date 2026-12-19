import unittest,tempfile,sqlite3
from unittest.mock import patch
from datetime import datetime,timezone
import numpy as np
from . import registro as r, motor
class Test(unittest.TestCase):
    def test_m0(self):
        for rho in [0,.5,.8,.9,.95]:
            x=np.arange(18.)
            H,G,s=motor.design(x,np.empty((18,0)),rho,16)
            self.assertEqual((H.shape,G.shape,s.size),((18,2),(4,4),0))
            np.testing.assert_allclose(H[1:]-rho*H[:-1],np.c_[np.ones(17),x[1:]])
            np.testing.assert_array_equal(G,np.array([[1,0,0,0],[0,1,0,0],[-1,0,1,0],[0,-1,0,1]]))
    def test_m0_program(self):
        with patch.object(motor,'linprog',side_effect=InterruptedError) as f:
            with self.assertRaises(InterruptedError):motor.fit(-np.arange(20.),np.arange(20.),np.empty((20,0)),.8)
            self.assertEqual(f.call_args.kwargs['A_eq'].shape,(40,84))
    def test_rank(self):
        with self.assertRaises(ValueError):motor.design(np.ones(8),np.empty((8,0)),0,8)
    def test_store(self):
        p={k:dict(q05=-1.,q01=-2.) for k in r.MODELS}
        h={k:'a'*64 for k in ('datos','codigo','parametros','entorno','entrada_textual')}
        with tempfile.TemporaryDirectory() as folder,patch.object(r,'utc') as clock:
            clock.return_value=datetime(2027,1,1,0,3,tzinfo=timezone.utc)
            def send(v):return r.write(folder,'2027-01-01',v,h)
            for bad in [{},dict(p,M0=dict(q05=-3.,q01=-2.)),dict(p,M1=dict(q05=float('nan'),q01=-2.))]:
                with self.assertRaises(ValueError):send(bad)
            clock.return_value=clock.return_value.replace(minute=6)
            with self.assertRaises(ValueError):send(p)
            clock.return_value=clock.return_value.replace(minute=3)
            send(p)
            with self.assertRaises(ValueError):send(p)
            clock.return_value=clock.return_value.replace(day=2)
            last=r.write(folder,'2027-01-02',p,h)
            db=sqlite3.connect(folder+'/registro.sqlite')
            self.assertEqual(r.verify(db),last)
            db.execute("UPDATE registro SET huella='cambio' WHERE dia='2027-01-01'")
            with self.assertRaises(ValueError):r.verify(db)
            db.close()
if __name__=='__main__':unittest.main()
