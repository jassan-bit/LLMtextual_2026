"""Synthetic fixtures, never a model call."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import colab_audit as a
from src.colab_session import claim, evaluate_windows
from src.route63_colab import record


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.raw = (a.PRO/'demo.response.json').read_text()
        self.src = json.loads((a.PRO/'demo.document.json').read_text())

    def test_never_repair(self):
        cases = [('', 'vacía'), ('[]', 'cantidad de dimensiones'), ('{}','raíz distinta de arreglo'),
                 (chr(96)*3 + self.raw, 'delimitadores'), (self.raw,'válida'),
                 ('{"a":1,"a":2}','clave duplicada'), (self.raw[:-3], 'fin incompleto')]
        for raw, outcome in cases:
            self.assertEqual(a.pattern(raw, a.diagnose(raw,self.src)), outcome)

    def test_spans_and_fingerprint(self):
        rec = a.consolidate([dict(id='test',text_hash='test',window=1,raw=self.raw,source=self.src)])
        eps = a.event_metadata(rec,self.src)
        self.assertEqual(len(eps),len(rec['events']))
        for entry, key in zip(eps,rec['events']):
            self.assertEqual(entry['signature'], a.fingerprint('test',key))
            self.assertNotEqual(entry['signature'], a.fingerprint('other',key))
            self.assertNotIn(key[0],json.dumps(entry))
            for sid, start, end in entry['spans']:
                self.assertIn(self.src[sid][start:end], self.raw)

    def test_six_arms_and_checkpoint_integrity(self):
        class Fake:
            def __init__(self):
                self.saved = {}
            def transfer(self, name, obj=None):
                if obj is None:
                    return self.saved.get(name)
                if name in self.saved:
                    raise ValueError('No overwrites')
                self.saved[name] = obj
        ledger = Fake()
        refs = a.read(a.PRO/'splits/validation.csv').set_index('id_version')
        spans = a.read(a.TAB/'segments.csv').query("particion=='validation'")
        docs = {v:{'T000':'test', **{f'S{j:03d}':'Private example' for j in range(1,301)}} for v in refs.index}
        with tempfile.TemporaryDirectory() as d, patch.object(a,'data',return_value=(refs,docs)):
            root = Path(d)/'results'/a.PLAN
            for mid,arm in a.product(a.SCOPE,a.ARMS):
                loc = root/arm/mid
                loc.mkdir(parents=True)
                rows = []
                for r in spans.itertuples():
                    for n,span in enumerate(r.rangos.split(),1):
                        v = r.version
                        key = dict(id=v,group=refs.loc[v,'group_id'],stage='validation',plan=a.PLAN,
                            window=n,span=span,model=mid,arm=arm,model_id=a.SPECS.loc[mid,'modelo'],
                            revision=a.SPECS.loc[mid,'revision'],text_hash=refs.loc[v,'sha256_version_textual'],
                            greedy=True, seed=1701, limit=1024, precision='BF16', batch_size=1, examples=0,
                            input_tokens=1, request_hash='a'*64, hardware='fixture', device_bytes=8,
                            versions={},program='test',template='test',snapshot='test',format_hash=None,
                            segments=a.file_hash(a.TAB/'segments.csv'),prompt_hash=a.file_hash(a.PRO/'prompt_v2.txt'))
                        f = loc/f'{v}-{n}.json'
                        claim(f)
                        x = record(f,key,dict(utc='2026-12-13T12:30:15+00:00',raw='Private example',
                                   seconds=.02,retries=0,peak_bytes=42,stop='EOS',output_tokens=2))
                        rows.append(dict(x,id=v,input_tokens=1,window=n,text_hash=key['text_hash'],source=docs[v]))
                name = mid+'_'+arm
                summary = evaluate_windows(rows)
                (root/(name+'.json')).write_text(json.dumps(summary))
                ledger.transfer(name,a.clean(mid,arm,summary,rows))
            report = a.publish(d, ledger)
            self.assertNotIn('Private example',json.dumps(report))
            self.assertEqual(report['attempts'],174)
            self.assertEqual(a.publish(d,ledger),report)
            f.with_suffix('.attempt').unlink()
            with self.assertRaises(ValueError):
                a.replay(d,ledger)
