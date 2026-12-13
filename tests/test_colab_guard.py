"""Artificial controls only. The guard is never applied to the six measured arms."""
import json
import unittest
from src.common import PRO
from src.format_guard import start, consume, candidates, status
from src.route63 import diagnose


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((PRO/'demo.document.json').read_text())
        self.items = json.loads((PRO/'demo.response.json').read_text())
        self.raw = json.dumps(self.items,separators=(',',':'))

    def test_prefix_and_stop(self):
        self.assertEqual(status(self.raw),'complete')
        self.assertEqual(status(self.raw[:-1]),'prefix')
        self.assertEqual(candidates(start(),{10:'[',11:'[{"dim',12:'[a',13:'',14:'x'},13),[10,11])
        end = consume(start(),self.raw)
        self.assertEqual(candidates(end,{1:'text',2:'x'},2),[2])
        self.assertEqual(status(self.raw+' ok'),'blocked')
        for bad in ('Here:', chr(96)*3, '[]', '{}', '[{"dimension":"U"'):
            self.assertEqual(status(bad),'blocked')

    def test_originals_remain_invalid(self):
        bad = self.raw.replace('"grade":"2"','"grade":2',1)
        self.assertEqual(status(bad),'blocked')
        self.assertNotEqual(diagnose(bad,self.source)['reason'],'válida')
        self.items[0]['episodes'][0]['quotes'] = ['BTC closed at a new high.']
        wrong = json.dumps(self.items,separators=(',',':'))
        self.assertEqual(status(wrong),'complete')
        self.assertNotEqual(diagnose(wrong,self.source)['reason'],'válida')

    def test_ne_and_longer_lists(self):
        ne = [dict(dimension=d,grade='NE',justification='A "quote" and an accent é',
                 missing_fact='missing',episodes=[]) for d in 'MCLRU']
        for ascii_only in (True,False):
            self.assertEqual(status(json.dumps(ne,separators=(',',':'),ensure_ascii=ascii_only)),'complete')
        ne[-1]['missing_fact'] = '  '
        self.assertEqual(status(json.dumps(ne,separators=(',',':'))),'blocked')
        ep = self.items[0]['episodes'][0]
        ep['sentence_ids'] = ['T000','S007','S1234']
        ep['quotes'] = ['Title','one','two']
        self.items[0]['episodes'] = [ep,ep]
        raw = json.dumps(self.items,separators=(',',':'))
        self.assertEqual(status(raw),'complete')
        self.assertEqual(status(raw.replace('T000','T001')),'blocked')
