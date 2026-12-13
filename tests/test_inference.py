import unittest
from math import ceil
import numpy as np
from scipy.stats import norm
from src.inference_power import (sizing,wilcoxon_min,weights,indices,cell,trial,evaluate,paired_p,OUT,grid)
from src.inference_audit import audit,rows,sequence,practice
from src.inference_extension import grid as further
from src.common import PRO,ROOT
from src.route63_examples import fixtures
from src.route63 import paired

class Inference(unittest.TestCase):
    def test_ceil(self):
        for a,expected in [(.05,197),(.05/3,262)]:
            n,d=sizing(alpha=a)
            c=(norm.isf(a/2)+norm.ppf(.8))*.15
            self.assertEqual(n,expected)
            self.assertEqual(n,ceil((c/.03)**2))
            self.assertAlmostEqual(d,c/10)
            self.assertGreater(sizing(n=n-1,alpha=a)[1],.03)
            self.assertLessEqual(sizing(n=n,alpha=a)[1],.03)
        for k in ['sd','n','alpha','delta','power']:
            with self.assertRaises(ValueError):sizing(**{k:0})

    def test_exact(self):
        for n in (5,6,7):self.assertEqual(wilcoxon_min(n),2**(1-n))

    def test_pilot(self):
        r,t=audit()
        self.assertEqual([r[k] for k in ['documents','requests','control','same_raw','at_limit','eos',
               'bad_windows','invalid_dimensions','tokens_in','tokens_out']],[17,29,3,3,19,10,29,85,72012,26688])
        self.assertIsNone(r['S'])
        self.assertEqual(len(t),17)

    def test_alignment(self):
        for x,msg in [('aa','duplicado'),('ba','desordenado'),('a','ausente'),('abc','ajeno')]:
            with self.assertRaisesRegex(ValueError,msg):sequence('ab',x)

    def test_family(self):
        for b in [1,2,4,8]:
            m=indices(17,b,90)
            n=weights(17,b,90)
            np.testing.assert_equal(n.sum(1),17)
            np.testing.assert_equal(n[1:],np.array([np.bincount(row,minlength=17) for row in m]))
            if b>1:np.testing.assert_equal((m[:,1::b]-m[:,:-1:b])%17,1)

    def test_fixture(self):
        t,a=practice()
        self.assertEqual((len(t),len(a)),(24,32))
        self.assertLess(t[0]['efecto'],0)
        self.assertGreater(t[3]['efecto'],0)

    def test_missing(self):
        g,sys=fixtures()
        sys['B1'][1]['support'][0]=None
        r=paired(g,sys,B=25)
        self.assertIsNone(r['S']['models']['B1']['value'])
        self.assertTrue(all(x['p_holm'] is None for x in r['S']['pairs'].values()))
        S=np.ones((4,3))
        S[3,0]=np.nan
        self.assertIsNone(paired_p(S))
        self.assertIsNone(paired(g[:2],{k:v[:2] for k,v in sys.items()},B=9)['F1']['models']['B2']['ci95'])

    def test_coherence(self):
        rng=np.random.default_rng(17)
        x,info=trial(rng,12000,.02)
        S,F=evaluate(x.sum(0,keepdims=True))
        np.testing.assert_allclose(S[0],[.7688,.7488,.7288],atol=.009)
        self.assertTrue(np.logical_and(F>=0,F<=1).all())
        self.assertAlmostEqual(info[3]/(3*info[0]),.04,delta=.005)
        y=cell(20,.02,1,20,80)
        self.assertEqual(y,cell(20,.02,1,20,80))
        self.assertEqual(y['missing']+y['supported'],20)

    def test_grid(self):
        for f,params in [('power.csv',grid()),('extension.csv',further())]:
            r=rows(OUT/f)
            self.assertEqual([(int(x['n']),float(x['d']),int(x['block'])) for x in r],params)
            for x in r:
                self.assertEqual(int(x['supported'])+int(x['missing']),500)
                self.assertEqual(int(x['inner']),10000)
                self.assertAlmostEqual(float(x['SAB'])+float(x['SBC']),float(x['SAC']),places=7)
                for k,c in [('AB',1),('BC',1),('AC',2)]:
                    self.assertLessEqual(abs(float(x['S'+k])-c*float(x['d'])),5*float(x['S'+k+'_se']))
                    self.assertLessEqual(float(x['all']),float(x[k]))
                    self.assertLessEqual(float(x[k]),float(x['any']))
                    self.assertTrue(float(x[k+'_lo'])-1e-8<=float(x[k])<=float(x[k+'_hi'])+1e-8)

    def test_audit_trail(self):
        p=PRO/'inference'
        rub=rows(p/'rubric.csv')
        self.assertEqual(len(rub),12)
        self.assertEqual([sum(int(i['Máximo']) for i in rub[j:j+3]) for j in range(0,12,3)],[30,30,20,20])
        self.assertTrue(all(0<=int(i['Puntos'])<=int(i['Máximo']) for i in rub))
        for f,n in [('controls',10),('products',6),('pages',6)]:
            t=rows(p/(f+'.csv'))
            self.assertEqual(len(t),n)
            for i in t:self.assertIn(i['Estado'],['Cumple','Parcial','Pendiente','No aplica'])
        refs=rows(p/'references.csv')
        self.assertEqual(len(set(i['URL'] for i in refs)),23)
        self.assertEqual(len(set(i['Título'] for i in refs)),23)
        self.assertEqual(len([i for i in refs if i['Ficha']]),8)
        self.assertEqual(len(list((ROOT/'notebooks').glob('25*.ipynb'))),0)
        self.assertIn('GENERAR=False',(ROOT/'colab/25_validacion_manual.ipynb').read_text())

