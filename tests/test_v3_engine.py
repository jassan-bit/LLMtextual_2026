"""Pure CPU regression tests. All strings below are synthetic."""
from pathlib import Path
import json
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
import numpy as np
from src.structured_v3 import Guard, Wire, compact, expand, prompt
from src.v3_session import Ledger, CONFIG, run, fixture

DOC={'T000':'Title','S001':'He said "BTC" rose.','S002':'A fee is not a price.'}


def example(d='M',grade='1',why='text'):
    return [d,grade,why,None,[['party','event','BTC',grade,['S001']]]]


def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))


class Engine(unittest.TestCase):
    def test_recovery(self):
        raw=fixture(DOC)
        result,flags=expand(raw,DOC)
        self.assertEqual(compact(result),raw)
        self.assertFalse(flags)
        self.assertEqual(result[0]['episodes'][0]['quotes'],[DOC['S001']])
        self.assertIn('Requested order: MCLRU',prompt(DOC))

    def test_no_repair_or_fake_ids(self):
        raw=fixture(DOC)
        for s in [raw[:-1],raw+'!',raw.replace('S001','S999'),raw.replace('"M"','"L"'),
                  raw.replace('S001"','S001","S001"'),raw.replace('S001"','S002","S001"')]:
            with self.assertRaises(ValueError): expand(s,DOC)

    def test_all_grades_and_ne(self):
        for g in '0123':
            obj=example(grade=g,why='é 😀')
            s=Wire(DOC,1024,'M')
            for c in encode([obj]).encode('utf-8'):
                s=s.feed(bytes([c]))
                self.assertIsNotNone(s)
            self.assertEqual(s.action,'complete')
            self.assertEqual(expand(encode([obj]),DOC,'M')[0][0]['grade'],g)
        for bad in [None,'   ','.',',','none','NULL','n/a']:
            with self.assertRaises(ValueError): expand(encode([['M','NE','gap',bad,[]]]),DOC,'M')
        valid=encode([['M','NE','gap','no comparison',[]]])
        self.assertEqual(expand(valid,DOC,'M')[0][0]['grade'],'NE')

    def test_max_and_repetition(self):
        a=example(grade='3')
        a[-1][0][3]='0'
        with self.assertRaises(ValueError): expand(encode([a]),DOC,'M')
        a[-1].append(example(grade='3')[-1][0])
        a[-1].append(a[-1][-1])
        records,flags=expand(encode([a]),DOC,'M')
        self.assertIn('repeated_episode',flags)
        self.assertEqual(len(records[0]['episodes']),3)
        for field in (0,1,2):
            b=example()
            b[-1][0][field]=':'
            with self.assertRaises(ValueError): expand(encode([b]),DOC,'M')

    def test_warning_flags_do_not_relabel(self):
        record=example(grade='0',why='No evidence of a fall')
        record[-1][0][-1]=['T000']
        records,flags=expand(encode([record]),DOC,'M')
        self.assertEqual(flags,['title_only','zero_without_affirmation'])
        self.assertEqual(records[0]['grade'],'0')

    def test_dynamic_limit(self):
        wire=Wire(DOC,1024)
        partial=wire.feed(b'[["M","1","')
        for _ in range(220):
            step=partial.feed(b'a')
            if step is None: break
            partial=step
        self.assertTrue(partial.alarms)
        self.assertIsNotNone(partial.feed(b'"'))
        self.assertEqual(partial.grade,b'"1"')
        self.assertTrue(partial.used<205)

    def test_bad_top_choice_and_early_stop(self):
        vocab=SimpleNamespace(ids=np.arange(256),pieces={i:bytes([i]) for i in range(256)},
                         buckets=[np.array([i]) for i in range(256)],
                         native=lambda ids:bytes(ids).decode())
        g=Guard(vocab,DOC,1,[256],2048)
        target=list(fixture(DOC).encode())+[256]
        for i in target:
            logits=np.zeros(257)
            logits[256 if i!=256 else 45]=10.
            logits[i]=8.
            chosen=g.choose(logits)
            self.assertEqual(chosen,i)
            g.selected.append(chosen)
        self.assertTrue(g.result(target)['automatic_pass'])
        self.assertEqual(g.forced,len(target))

    def test_not_authorized(self):
        self.assertFalse(CONFIG['approved'])
        with self.assertRaises(PermissionError):
            run('x','y','z',execute=True,permit='AUTORIZO E1-ESTRUCTURA-V3-01 A100 87')

    def test_interrupt(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'PRIVATE_PERSISTENT').touch()
            ledger=Ledger(p)
            ledger.bind({'keys':list(range(87))})
            with self.assertRaises(ValueError): ledger.bind({'keys':[]})
            fail=Mock(side_effect=RuntimeError('crash'))
            with self.assertRaises(RuntimeError): ledger.once(0,0,fail)
            with self.assertRaises(RuntimeError): Ledger(p).once(0,0,fail)
            self.assertEqual(fail.call_count,1)
            with self.assertRaises(ValueError): ledger.once(87,87,fail)
            with self.assertRaises(ValueError): ledger.export(p/'stats.json')

    def test_resume_no_second_attempt_or_raw_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'PRIVATE_PERSISTENT').touch()
            ledger=Ledger(p)
            ledger.bind({'keys':list(range(87))})
            call=Mock(return_value=dict(complete=True,automatic_pass=True,
                                       flags=[],raw='SENSITIVE',output_tokens=20))
            for i in range(87): ledger.once(i,i,call)
            self.assertEqual(Ledger(p).once(1,1,call)['raw'],'SENSITIVE')
            with self.assertRaises(ValueError): ledger.once(0,1,call)
            ledger.export(p/'summary.json')
            self.assertEqual(call.call_count,87)
            self.assertNotIn('SENSITIVE',(p/'summary.json').read_text())
            with self.assertRaises(FileExistsError): ledger.export(p/'summary.json')

