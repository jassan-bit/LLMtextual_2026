"""Synthetic calculations only. These tests never produce empirical scores."""
from src.pilot_metrics import *
from src.pilot_kit import kit
from src.review_flow import run
from src.pilot_replay import summarize
import unittest,copy
def synthetic():
    gold=[];data={k:[] for k in ['B1','B2','B3']}
    for j in range(4):
        for i in (0,1):
            base=dict(id=f'{j}-{i}',group=f'event-{j}',date=f'2024-01-{j+1:02}',stage='validation',text_hash='toy')
            g=['2','NE','3','NE','NE'] if i==0 else ['NE','0','NE','2','1']
            gold.append(dict(**base,grades=g))
            for m in data:
                z=g.copy();s=[a!='NE' for a in z]
                if m=='B2':z=['NE']*5;s=[None]*5
                if m=='B3':
                    if not i:z[:2]=['1',INVALID]
                    else:s[3]=False
                data[m].append(dict(**base,grades=z,support=s))
    return dict(gold=gold,systems=data)
class Pilot(unittest.TestCase):
    def setUp(self):
        self.source=json.loads((PRO/'demo.document.json').read_text())
        self.raw=(PRO/'demo.response.json').read_text()
        self.labels=json.loads(self.raw)
        z=synthetic();self.g=z['gold'];self.p=z['systems']
    def test_valid_missing_empty(self):
        a=audit_window(self.raw,self.source)
        self.assertEqual(a['status'],'válida')
        self.assertEqual(a['grades'],['2','NE','3','NE','NE'])
        self.assertIsNone(a['detail']['M']['semantic_support'])
        self.assertEqual(a['literal'],a['citations'])
        for r in ['',self.raw[:20],'[]','{}','null','[0,0,0,0,0]',self.raw.replace('"dimension": "M"','"dimension":"M","dimension":"M"')]:
            self.assertEqual(audit_window(r,self.source)['grades'],[INVALID]*5)
    def test_blind_pairing(self):
        from src.pilot_agreement import pair
        a={('x','C'):('2',{'S001','S002'},'one'),('y','C'):('NE',set(),'two')}
        b={('x','C'):('1',{'S002','S003'},'one'),('z','C'):('0',{'S001'},'three')}
        out=pair(a,b,B=10)[1]
        self.assertEqual(out['paired'],1)
        self.assertAlmostEqual(out['jaccard'],1/3)
        self.assertEqual(out['unpaired_or_pending'],39)
    def test_abstention_and_zero(self):
        self.labels[0]['grade']='0'
        self.labels[0]['episodes'][0]['grade']='0'
        self.labels[1]['missing_fact']=''
        r=audit_window(json.dumps(self.labels),self.source)
        self.assertEqual(r['grades'][:2],['0',INVALID])
    def test_fake_quote(self):
        self.labels[0]['episodes'][0]['quotes'][0]='invented'
        r=audit_window(json.dumps(self.labels),self.source)
        self.assertEqual((r['literal'],r['citations'],r['errors'][0]),(1,2,'cita'))
        self.assertEqual(r['grades'][2],'3')
    def test_wrong_subject_negation(self):
        ep=self.labels[2]['episodes'][0];ep['actor']='OTHER'
        ep['quotes'][0]='halted all BTC withdrawals'
        self.source['S001']='Atlas denied that it halted all BTC withdrawals.'
        out=audit_window(json.dumps(self.labels),self.source)
        self.assertEqual(out['status'],'válida')
        self.assertIsNone(out['detail']['L']['semantic_support'])
        self.assertEqual(claims(['contradicha','insuficiente','respaldada'])['unsupported_rate'],2/3)
        self.assertIsNone(claims([])['unsupported_rate'])
    def test_aggregation(self):
        a=audit_window(self.raw,self.source)
        self.assertEqual(len(merge([a,a])['episodes']),2)
        self.assertEqual(merge([a,audit_window('',self.source)])['grades'],[INVALID]*5)
        self.assertEqual(one_to_one([('actor','e','x','C','0')]*2,[('actor','e','x','C','0')]),(1,1,1))
    def test_ids(self):
        p=self.p['B1'][::-1]
        self.assertEqual(score(self.g,p)['S'],1)
        for rows in [p[:-1],p+[p[0]],p[:-1]+[dict(p[-1],group='other')]]:
            with self.assertRaises(ValueError):score(self.g,rows)
    def test_calculation(self):
        self.assertAlmostEqual(score(self.g,self.p['B3'])['S'],.7)
        self.assertEqual(score(self.g,self.p['B2'])['S'],.5)
        self.assertIsNone(score(self.g,self.p['B1'])['macro_f1'])
        r=score(self.g,self.p['B3'])
        self.assertEqual(r['dimensions']['C']['matrix'][0][-1],4)
        self.assertEqual(r['dimensions']['M']['mae'],1)
    def test_pending(self):
        p=self.p['B1'];p[0]['support'][0]=None
        self.assertIsNone(score(self.g,p)['S'])
        self.assertEqual(score(self.g,p)['pending'],1)
        self.assertIsNone(score(self.g[::2],self.p['B2'][::2])['S'])
        with self.assertRaises(ValueError):score([dict(self.g[0],grades=['']*5)],[p[0]])
    def test_triplet(self):
        a=triplet(self.g,self.p,B=60)
        self.assertEqual(set(a['pairs']),{'B1-B2','B1-B3','B2-B3'})
        self.assertEqual(a['pairs']['B1-B2']['ci'],[.5,.5])
        self.assertAlmostEqual(a['pairs']['B2-B3']['delta'],-.2)
        self.assertAlmostEqual(a['pairs']['B1-B2']['p_holm'],3/61)
    def test_stratification(self):
        rows=read(PRO/'annotation'/'assignment.csv')
        a,b=[rows[rows.reader_slot.eq(k)] for k in 'AB']
        self.assertFalse(a.version.tolist()==b.version.tolist())
        self.assertEqual(set(a.version),set(b.version))
        self.assertEqual(len(set(a.version)),45)
        self.assertEqual(a.stage.eq('validation').sum(),17)
        for reader in 'AB':
            z=read(PRO/'annotation'/('reader_'+reader+'.csv'))
            self.assertEqual(len(z),225)
            self.assertTrue(z.grade.eq('').all())
    def test_review(self):
        d=run()
        self.assertEqual((d['total'],d['sought'],d['assessed'],d['studies']),(191,29,24,9))
        m=read(RES/'review'/'frequencies.csv')
        self.assertTrue(m[m.code.isin(['B1','B2','B3'])].studies.eq(0).all())
    def test_shared_pilot(self):
        p=RES/'pilot'
        rows=[json.loads(l) for l in (p/'requests.jsonl').read_text().splitlines()]
        main=[r for r in rows if r['run']=='main']
        control=[r for r in rows if r['run']=='control']
        self.assertEqual((len(main),len(control)),(29,3))
        self.assertEqual({r['version'] for r in rows},set(read(SPL/'validation.csv').id_version))
        self.assertEqual({r['request_hash'] for r in control},{r['request_hash'] for r in main if r['batch']==1})
        for r in rows:
            self.assertFalse({'raw','response','source','ids','review','quotes'}&set(r))
            self.assertEqual(r['stage'],'validation')
            self.assertEqual(r['model'],'B1')
            self.assertEqual(r['protocol_sha256'],digest(PRO/'pilot_e1.json'))
            self.assertEqual(r['weights_sha256'],'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee')
            self.assertLessEqual(r['output_tokens'],1024)
            self.assertIsNone(r['support'])
        docs=summarize(rows,False)
        self.assertEqual(len(docs),17)
        totals=json.loads((p/'summary.json').read_text())
        self.assertEqual(totals['tokens_in'],int(docs.input_tokens.sum()))
        self.assertEqual(totals['tokens_out'],int(docs.output_tokens.sum()))
        self.assertEqual(totals['bad_windows'],int(docs.bad_windows.sum()))
        self.assertAlmostEqual(totals['main_sec'],docs.share_s.sum())
        self.assertIsNone(totals['S'])
    def test_tie_and_cost(self):
        from src.pilot_compare import rank,costs,practical,paired_loss
        m={k:dict(S=.6) for k in self.p}
        self.assertIsNone(rank(m,{}))
        a=dict(B1=dict(cost=2,p95=1),B2=dict(cost=1,p95=5),B3=dict(cost=1,p95=3))
        self.assertEqual(rank(m,a),['B3','B2','B1'])
        a['B2']['p95']=3
        self.assertEqual(rank(m,a),['B2','B3','B1'])
        self.assertIsNone(costs([dict(id=1,cost=None)]))
        self.assertIsNone(practical(0,.7)[0]['relative_pct'])
        self.assertFalse(practical(.99)[1]['possible'])
        self.assertAlmostEqual(sum(paired_loss(self.g,self.p['B3'])),.3)
    def test_incomplete_resampling(self):
        from src.pilot_compare import compare_run
        x=synthetic()
        for row in x['gold']+sum(list(x['systems'].values()),[]):row['group']=row['id'][-1]
        report=compare_run(x,B=40)
        for item in report['pairs'].values():
            self.assertTrue(item['unsupported']>0)
            self.assertIsNone(item['p_holm'])
            self.assertIsNone(item['ci'])
        for r in x['gold']:r['stage']='test2025'
        with self.assertRaises(ValueError):compare_run(x,B=5)
    def test_evidence_five_classes(self):
        gold=[dict(self.g[i],grades=[k]*5) for i,k in enumerate(GRADES)]
        pred=[dict(r,support=[True]*5) for r in gold]
        m=score(gold,pred)
        self.assertEqual(m['macro_f1'],1)
        self.assertEqual(m['S'],1)
        self.assertEqual(m['dimensions']['C']['mutual'],4)
if __name__=='__main__':unittest.main()
