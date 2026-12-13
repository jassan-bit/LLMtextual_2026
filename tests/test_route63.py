"""Synthetic truth and independent, authorized summary checks only."""
import unittest
from copy import deepcopy
from src.route63_examples import controls, fixtures, demo_windows, L, wire, HALT, window, buy
from src import route63 as r
from src.route63_audit import crosscheck, development, episode_profile, pilot
from src import pilot_metrics as old
import numpy as np


class ExtractionChecks(unittest.TestCase):
    def test_all_fictional_oracles(self):
        self.assertGreaterEqual(len(controls()),20)

    def test_purchase(self):
        self.assertEqual(buy('plan','hecho',1)['f1'],0)
        self.assertEqual(buy('hecho','hecho',2)['f1'],2/3)
        self.assertEqual(buy('hecho','hecho',2,True)['f1'],1)
        self.assertIsNone(buy('plan','plan',0)['precision'])

    def test_counter(self):
        self.assertEqual(old.one_to_one([L,L],[L]),(1,1,1))
        self.assertEqual(r.evaluate([L,L],[L])['fp'],1)
        self.assertEqual(r.evaluate([L],[L,L])['fn'],1)
        self.assertIsNone(r.evaluate([],[])['f1'])
        self.assertIsNone(r.evaluate([L],[])['recall'])
        self.assertRaises(ValueError,r.evaluate,[],None)
        self.assertRaises(ValueError,r.evaluate,[('short',)],[])

    def test_alias_matching(self):
        # A greedy match to reference 0 would steal the only match of row 1.
        self.assertEqual(r.maximum([[0,1],[0]],2),[(0,1),(1,0)])
        alias=('Z',*L[1:])
        x=r.evaluate([alias,L],[L,('B',*L[1:])],lambda a,b:a[0]=='Z')
        self.assertEqual(x['tp'],2)
        self.assertEqual(x['fields']['actor']['tp'],1)

    def test_overlapping_source(self):
        z=demo_windows()['solapamiento']
        self.assertEqual(r.consolidate(z[::-1])['overlap'],1)
        z[1]['source']['S002']='different'
        self.assertRaises(ValueError,r.consolidate,z)
        self.assertRaises(ValueError,r.consolidate,[z[0],z[0]])

    def test_keep_repetition_with_overlap(self):
        z=demo_windows()['solapamiento']
        z[0]['raw']=demo_windows()['duplicado'][0]['raw']
        p=r.consolidate(z)
        self.assertEqual((len(p['events']),p['local_copies'],p['overlap']),(2,1,1))
        self.assertEqual(p['provenance'][0]['windows'],[1,2])

    def test_tie_and_max(self):
        a=demo_windows()['dos_episodios']
        self.assertEqual(r.consolidate(a)['winners']['L'],0)
        lo=(*L[:4],'1')
        a[0]['raw']=wire([(lo,['S002'],[HALT])])
        self.assertEqual(r.consolidate(a)['winners']['L'],1)

    def test_bad_global_scope(self):
        a=demo_windows()['solapamiento'];a[0]['raw']=''
        self.assertEqual(r.consolidate(a)['events'],[])
        self.assertEqual(r.consolidate(a)['grades'],['⊥']*5)

    def test_literal_semantic(self):
        doc={'S001':HALT}
        v=r.diagnose(wire([(L,['S001'],['invented'])]),doc)
        self.assertEqual((v['syntax'],v['schema'],v['literal'],v['semantic']),(True,True,False,None))
        self.assertEqual(v['grades'],['NE','NE','⊥','NE','NE'])
        self.assertEqual(r.diagnose('{"a":0,"a":1}',doc)['reason'],'clave duplicada')

    def test_entities(self):
        name='Banco del Norte';ref=[(0,15,'ORG',name)]
        self.assertEqual(r.entities(name,[(10,15,'ORG','Norte')],ref)['partial'],1)
        self.assertEqual(r.entities(name,ref,ref)['tp'],1)
        self.assertEqual(r.entities(name,[(0,15,'LOC',name)],ref)['tp'],0)
        self.assertEqual(r.entities('Ágil',[(0,4,'ORG','Ágil')],[])['fp'],1)
        self.assertRaises(ValueError,r.entities,name,[(0,15,'ORG','Norte')],ref)

    def test_qa(self):
        self.assertEqual(r.qa(HALT,['Atlas'],'Atlas','Atlas'),'revisión pendiente')
        self.assertEqual(r.qa(HALT,['Atlas'],'Atlas','Boreal',True),'cita inválida')
        self.assertEqual(r.qa(HALT,[],'Atlas','Atlas',True),'respuesta incorrecta')

    def test_pairing(self):
        g,p=fixtures();p['B2'].reverse()
        self.assertAlmostEqual(r.paired(g,p,80)['S']['models']['B2']['value'],.9)
        for key in ('date','id','group','text_hash','stage'):
            z=deepcopy(p);z['B1'][1][key]='wrong'
            self.assertRaises(ValueError,r.paired,g,z,30)
        self.assertRaises(ValueError,r.paired,g+[g[0]],p,30)
        g[0]['events']=None
        self.assertRaises(ValueError,r.paired,g,p,30)

    def test_bootstrap_crosscheck(self):
        g,p=fixtures()
        for b in [1,4]:
            a=r.paired(g,p,80,b);hist=old.triplet(g,p,80,b)
            for k in p:
                np.testing.assert_allclose(a['S']['models'][k]['ci95'],hist['models'][k]['ci'])
            for k in a['S']['pairs']:
                np.testing.assert_allclose(a['S']['pairs'][k]['ci95'],hist['pairs'][k]['ci'],atol=1e-14)
                self.assertTrue(0<=a['S']['pairs'][k]['p_holm']<=1)
        self.assertIsNone(r.paired(g,p,30,16)['S']['models']['B1']['ci95'])

    def test_missing_support(self):
        g,p=fixtures();p['B2'][1]['support'][1]=None
        z=r.paired(g,p,30)
        self.assertIsNone(z['S']['models']['B2']['value'])
        self.assertTrue(all(t['p_holm'] is None for t in z['S']['pairs'].values()))
        self.assertIsNotNone(z['F1']['models']['B2']['value'])
        g[0]['grades'][1]=''
        self.assertRaises(ValueError,r.paired,g,p,10)

    def test_unsupported_draw(self):
        g,p=fixtures()
        for row in g+sum(p.values(),[]):row['group']=row['id'][-1]
        z=r.paired(g,p,100)
        self.assertGreater(z['S']['pairs']['B1-B2']['unsupported'],0)
        self.assertIsNone(z['S']['pairs']['B1-B2']['ci95'])
        self.assertIsNone(z['F1']['models']['B1']['ci95'])

    def test_independent_membership(self):
        d=development();m={k:[k] for k in d.id_version}
        self.assertIsNone(crosscheck(d)[0]['economic_events'])
        for s in ['train','validation']:m[d[d.stage==s].id_version.iloc[0]].append('shared')
        self.assertEqual(crosscheck(d,m)[0]['economic_events'],1)
        self.assertRaises(ValueError,crosscheck,d,{})

    def test_annotation_and_pending(self):
        e=dict(episode_id='one',actor='A',negated=False,dimension='C',sentence_ids=['S001','S002'],missing_fields=['date'])
        row=dict(id='mock',adjudicated=True,stage='validation',episodes=[e])
        self.assertEqual(episode_profile([row])['documents'][0]['cross_sentence'],1)
        self.assertEqual(episode_profile([row])['missing'],{'date':1})
        self.assertRaises(ValueError,episode_profile,[dict(row,adjudicated=False)])

    def test_historical_totals(self):
        p=pilot(development())
        self.assertEqual([p[k] for k in ('documents','requests','bad_windows','at_limit','eos','same_raw')],[17,29,29,19,10,3])
        self.assertIsNone(p['S'])

