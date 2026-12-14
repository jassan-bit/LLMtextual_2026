"""CPU release regression tests. No Hub, Drive or credential access."""
import copy,json,unittest
from types import SimpleNamespace
from unittest.mock import Mock
from src.v3_custody import Journal,OwnerDrive,initialize,names
from src.structured_v3 import Wire,Guard
from src.v3_session import measure,release_gate,fixture,check_panel,CONFIG
from src.structured_v2 import Vocabulary

SOURCE={'T000':'Synthetic title','S001':'A “quoted” payment.\nEnd.'}


class MemoryStore:
    folder='test'
    def __init__(self):
        self.data={}
    def allocate(self,n):
        return [str(i) for i in range(n)]
    def inventory(self):
        return {k:v[0] for k,v in self.data.items()}
    def get(self,name,fid):
        if self.data[name][0]!=fid: raise ValueError()
        return copy.deepcopy(self.data[name][1])
    def create(self,name,fid,value):
        if any(i==fid for i,_ in self.data.values()): raise FileExistsError()
        self.data[name]=(fid,copy.deepcopy(value))


class Custody(unittest.TestCase):
    def setUp(self):
        self.store=MemoryStore()
        self.reg=initialize(self.store)['registry']
        self.plan={'keys':list(range(87))}
    def bound(self):
        log=Journal(self.store,self.reg)
        log.bind(self.plan)
        return log
    def test_full_resume(self):
        log=self.bound()
        call=Mock(return_value={'token_ids':[4,5]})
        for i in range(87): log.once(i,i,call)
        again=self.bound()
        for i in range(87): again.once(i,i,call)
        self.assertEqual(call.call_count,87)
        self.assertEqual(self.reg,initialize(self.store)['registry'])
        self.assertEqual(len(self.store.data),176)
        with self.assertRaises(ValueError): again.once(87,87,call)
    def test_concurrent_claim(self):
        a,b=self.bound(),self.bound()
        call=Mock(return_value={'raw':'test'})
        a.once(0,0,call)
        with self.assertRaises(FileExistsError): b.once(0,0,call)
        self.assertEqual(call.call_count,1)
    def test_damage_and_interruption(self):
        log=self.bound()
        with self.assertRaises(RuntimeError): log.once(0,0,Mock(side_effect=RuntimeError))
        with self.assertRaises(ValueError): self.bound()
        with self.assertRaises(ValueError): Journal(self.store,'a'*64)
    def test_corrupt_payload(self):
        self.bound().once(0,0,lambda:{'raw':'test'})
        self.store.data[names(0)[1]][1]['payload']['raw']='edited'
        with self.assertRaises(ValueError): self.bound().once(0,0,None)
    def test_owner(self):
        a=dict(ownedByMe=True,shared=False,trashed=False,permissions=[dict(type='user',role='owner')])
        OwnerDrive.private(a)
        for edit in [dict(shared=True),dict(ownedByMe=False),dict(trashed=True),dict(permissions=[])]:
            with self.assertRaises(ValueError):OwnerDrive.private({**a,**edit})
    def test_exception_frozen(self):
        with self.assertRaises(RuntimeError): self.bound().once(0,0,lambda:{'stop':'exception'})
        with self.assertRaises(RuntimeError): self.bound().once(0,0,None)
    def test_no_consent(self):
        for release in [None,{},dict(approved=True),dict(approved=False)]:
            with self.assertRaises(PermissionError):release_gate('',release)


class Control(unittest.TestCase):
    def test_budget_split_lower_episode(self):
        s=Wire(SOURCE,1024)
        prefix=b'[["M","2","'
        s=s.feed(prefix)
        for _ in range(155):
            s=s.feed(b'a')
            self.assertIsNotNone(s)
        s=s.feed(b'",null,[["x","x","x","')
        while s.used+s.reserve()<204:
            # Exercise exact boundary at a split grade token.
            s.used+=1
        self.assertIsNone(s.feed(b'0'))
        self.assertIsNotNone(s.feed(b'2'))
    def test_prompt_change(self):
        d={m:{**r,'calls':0,'windows':29,'independent_windows':145,
              **{f'{k}_{size}':29 if size>=minimum else 0
              for size in (1024,2048,4096) for k,minimum in
              [('fits',0),('demo',0),('stress',2048),('extreme',4096)]}}
            for m,r in CONFIG['assets'].items()}
        check_panel(d)
        d['B2']['input_digest']='changed'
        with self.assertRaises(ValueError):check_panel(d)
    def test_missing_eos(self):
        raw=fixture(SOURCE)
        v=SimpleNamespace(native=lambda ids:bytes(ids).decode(),
                          pieces={i:bytes([i]) for i in range(256)})
        g=Guard(v,SOURCE,1,[256])
        for c in raw.encode():
            g.token_dims.append(g.state.order[g.state.dim])
            g.state=g.state.feed(bytes([c]))
            g.selected.append(c)
        result=measure(g,g.selected,SOURCE)
        self.assertTrue(result['syntax'])
        self.assertFalse(result['complete'])
        self.assertIn('no_eos',result['flags'])
        self.assertEqual(result['output_tokens'],sum(result['token_counts'].values()))
        self.assertFalse(measure(g,g.selected,SOURCE,'Interruption')['automatic_pass'])
    def test_escapes(self):
        s=Wire(SOURCE,1024,'C')
        text=json.dumps([['C','NE','á “quoted” ß \\ 😀\n','No borrower',[]]],ensure_ascii=False,separators=(',',':'))
        for byte in text.encode():
            s=s.feed(bytes([byte]))
            self.assertIsNotNone(s)
        self.assertEqual(s.action,'complete')
