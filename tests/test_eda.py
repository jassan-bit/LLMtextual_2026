"""Checks on versioned derivatives. No access to private text or model weights."""
from itertools import combinations
import json
import unittest
import yaml
import numpy as np
from src.common import ROOT,PRO,STA,TAB,DIA,SPL,DIM,ORDER,read,digest,sentences
from src.evaluation import agreement,agreement_ci,holm,compare,demo
from src.language import mattr

class EvidenceAudit(unittest.TestCase):
    def test_protocol_equivalence(self):
        plan=json.loads((PRO/'preregistration.json').read_text())
        self.assertEqual(plan,yaml.safe_load((PRO/'preregistration.yaml').read_text()))
        for name,fingerprint in plan['sha256'].items():
            self.assertEqual(digest(ROOT/name),fingerprint,name)

    def test_inventory(self):
        a=json.loads((STA/'inventory.json').read_text())
        self.assertEqual([a[k] for k in ('versions','stories','body','timed_body','dates','any','en','first')],
                         [135940,125897,815,779,608,276,168,86])
        z=read(TAB/'inventory_by_group.csv').query("group=='fuente_id'")
        self.assertEqual(z.versions.sum(),a['versions'])
        self.assertEqual(z.full.sum(),a['body'])
        self.assertEqual(len(read(PRO/'data_dictionary.csv')),109)

    def test_splits(self):
        m=read(PRO/'split_manifest.csv')
        self.assertEqual(m.stage.tolist(),ORDER)
        self.assertEqual(m.documents.tolist(),[76,17,7,51,35])
        ds=[]
        for row in m.itertuples():
            f=SPL/(row.stage+'.csv')
            self.assertEqual(digest(f),row.sha256)
            v=read(f)
            self.assertEqual(len(v),row.documents)
            ds.append(v)
        for a,b in combinations(ds,2):
            self.assertLess(a.date.max(),b.date.min())
            for field in ('id_version','id_noticia','group_id','canonical','sha256_version_textual'):
                self.assertTrue(set(a[field]).isdisjoint(b[field]),field)
        self.assertTrue(read(DIA/'review_crossing.csv').empty)

    def test_development_boundaries(self):
        dev=set().union(*(set(read(SPL/(i+'.csv')).id_version) for i in ORDER[:3]))
        x=read(TAB/'documents.csv')
        self.assertEqual(len(x),223)
        self.assertEqual(x.story.nunique(),126)
        self.assertEqual(set(x.query("source=='OP' and lang=='en'").version),dev)
        self.assertEqual(set(read(TAB/'token_counts.csv').version),dev)
        self.assertEqual(set(read(TAB/'segments.csv').version),dev)
        for i in ORDER[3:]:
            self.assertTrue(set(x.version).isdisjoint(read(SPL/(i+'.csv')).id_version))

    def test_token_budget(self):
        v=read(TAB/'token_counts.csv')
        m=read(PRO/'tokenizers.csv').set_index('id')
        self.assertEqual(len(v),800)
        self.assertEqual(v[['id','version']].drop_duplicates().shape[0],800)
        self.assertEqual(len(m),13)
        for key,df in v.groupby('id'):
            self.assertEqual(len(df),100)
            excess=np.maximum(df.tokens-m.loc[key,'entrada_con_reserva'],0)
            np.testing.assert_array_equal(df.exceso,excess)
            self.assertEqual(int((excess>0).sum()),57 if key=='M9' else 0)

    def test_segments(self):
        t=read(TAB/'segments.csv')
        self.assertEqual(t.ventanas.sum(),172)
        self.assertEqual(t.oraciones.sum(),6986)
        for r in t.itertuples():
            s=[tuple(map(int,k.split('-'))) for k in r.rangos.split()]
            self.assertEqual(len(s),r.ventanas)
            self.assertEqual((s[0][0],s[-1][1]),(1,r.oraciones))
            self.assertTrue(all(a[1]==b[0] for a,b in zip(s,s[1:])))
            self.assertTrue(all(left<=right for left,right in s))

    def test_archived_grades(self):
        p=read(TAB/'archive.csv')[DIM]
        self.assertEqual(p.shape,(36,5))
        self.assertEqual(p.stack().value_counts().to_dict(),dict(zip(['NE','0','1','2','3'],[136,14,5,16,9])))
        pairs=read(STA/'associations.csv')
        self.assertEqual(len(pairs),10)
        self.assertTrue((pairs.joint<=3).all())
        for r in pairs.itertuples():
            self.assertEqual(r.joint,(p[r.A].ne('NE')&p[r.B].ne('NE')).sum())
            self.assertEqual((r.spearman,r.kendall_b),('',''))

    def test_offsets_and_lexicon(self):
        s='BTC fell.  A lender paid.\n\nNew event!'
        a=sentences(s)
        self.assertEqual(len(a),3)
        for start,end,phrase in a:self.assertEqual(s[start:end],phrase)
        self.assertAlmostEqual(mattr(['a','a','b'],2),.75)
        self.assertTrue(np.isnan(mattr(['x'],2)))

    def test_metrics(self):
        np.testing.assert_allclose(demo(),[1,.5,.7])
        np.testing.assert_allclose(holm([.009,.042,.03]),[.027,.06,.06])
        with self.assertRaises(ValueError):holm([1.2])
        a=['NE','0','1','2','3']
        out=agreement(a,a)
        for key in ['exact','kappa_bin','kappa_w','alpha_ord']:self.assertAlmostEqual(out[key],1)
        self.assertEqual(out['mutual'],4)
        self.assertTrue(np.isnan(agreement(['NE'],['NE'])['kappa_w']))
        ci=agreement_ci(a*2,a*2,[0]*5+[1]*5,B=12)
        self.assertEqual(ci['kappa_w']['ci'],[1.,1.])
        with self.assertRaises(ValueError):agreement_ci(a,a,[1]*4,B=5)

    def test_cluster_comparison(self):
        y=np.array([['0']*5,['NE']*5]*2)
        yes=np.ones_like(y,dtype=bool)
        left=(y,yes,y!='NE')
        right=(np.full_like(y,'NE'),yes,~yes)
        r=compare(y,left,right,['x','x','y','y'],B=20,exchangeable=True)
        self.assertEqual(r['ci'],[.5,.5])
        self.assertEqual(r['delta'],.5)
        self.assertEqual(r['unsupported'],0)
        self.assertTrue(0<r['p_random']<=1)
        r=compare(y,left,right,[0,1,0,1],B=50)
        self.assertGreater(r['unsupported'],0)
        self.assertIsNone(r['ci'])

if __name__=='__main__':unittest.main()
