import unittest
from src.colab_ledger import clean, Ledger, trial_id
from src.common import SPL,read
import json

class LedgerTests(unittest.TestCase):
    def test_export(self):
        ids=list(read(SPL/'validation.csv').id_version)
        rows=[]
        for i,v in enumerate(ids):
            for j in range(2 if i<12 else 1):
                key=dict(id=v,window=j+1,input_tokens=1,stage='validation',arm='compact',model='B1')
                rows.append(dict(identity=key,raw='not for export',source={'S001':'confidential excerpt'},
                    stop='EOS',output_tokens=2,seconds=1,peak_bytes=10))
        a=clean('B1','compact',dict(valid_docs=0),rows)
        self.assertEqual((a['valid'],a['windows']),(0,29))
        self.assertNotIn('not for export',json.dumps(a))
        self.assertNotIn('confidential excerpt',json.dumps(a))
        self.assertNotIn('source',json.dumps(a))
        rows[0]['identity']['stage']='test'
        with self.assertRaises(ValueError):clean('B1','compact',dict(valid_docs=0),rows)

    def test_reentry(self):
        a=Ledger.__new__(Ledger)
        a.nonce='new'
        a.transfer=lambda k:dict(runner='old') if 'reservation' in k else None
        self.assertFalse(a.pending('B2','original'))
        a.transfer=lambda k:None
        self.assertTrue(a.pending('B2','original'))
        with self.assertRaises(ValueError):trial_id('B4','compact')


    def test_zero_attempt_only(self):
        from src.colab_session import PLAN
        a=Ledger.__new__(Ledger)
        a.nonce='test'
        a.owned=set()
        memory={'B1_compact_reservation':dict(runner='colab-playground-2026-12-13-B1',
                state='closed_before_inference',model='B1',arm='compact',attempts=0,plan=PLAN,evidence='preflight.json'),
                'preflight':dict(revision='93d4b074bcaaf33cd82853f1b2e96d9c1cf19a96',attempts=0,gpu_released=True)}
        def transfer(k,val=None):
            if val is None:return memory.get(k)
            self.assertNotIn(k,memory)
            memory[k]=val
        a.transfer=transfer
        self.assertTrue(a.pending('B1','compact'))
        memory['preflight']['attempts']=1
        self.assertFalse(a.pending('B1','compact'))
        memory['preflight']['attempts']=0
        a.reserve('B1','compact')
        self.assertEqual(memory['B1_compact_gpu_reservation']['runner'],'test')
        a.nonce='another'
        self.assertFalse(a.pending('B1','compact'))
