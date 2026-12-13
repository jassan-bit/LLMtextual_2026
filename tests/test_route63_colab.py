"""No Google services, inference libraries, device queries or real weights."""
from pathlib import Path
import tempfile
import json
import unittest
import sys
from src.route63_colab import run, record, dry, render, requests_for, local_snapshot, file_hash
from src.common import SPL, TAB, read

class Stub:
    model_max_length=8192
    def apply_chat_template(self,msgs,**kwargs):return msgs[0]['content']
    def encode(self,message,**kwargs):return [1]*100


class Guards(unittest.TestCase):
    def test_disabled_before_import(self):
        before=set(sys.modules)
        self.assertRaises(PermissionError,run,'','.',execute=True)
        self.assertEqual(dry()['seed'],1701)
        self.assertFalse({'torch','transformers'} & (set(sys.modules)-before))

    def test_atomic_progress(self):
        with tempfile.TemporaryDirectory() as root:
            target=Path(root)/'key.json';key={'id':'artificial','window':1}
            self.assertIsNone(record(target,key))
            orig=record(target,key,{'raw':'example'})
            self.assertEqual(record(target,key,{'raw':'do not overwrite'}),orig)
            self.assertRaises(ValueError,record,target,dict(key,window=2))
            target.write_text(target.read_text().replace('example','changed'))
            self.assertRaises(ValueError,record,target,key)

    def test_local_manifest(self):
        with tempfile.TemporaryDirectory() as root:
            d=Path(root)/'B2';d.mkdir()
            for fn in ['tokenizer.json','tokenizer_config.json','config.json','mock.safetensors']:
                (d/fn).write_text('synthetic')
            from src.route63_colab import SPECS
            meta=dict(model_id=SPECS.loc['B2','modelo'],revision=SPECS.loc['B2','revision'],
                      access_confirmed=True,sha256={f.name:file_hash(f) for f in d.iterdir()})
            (d/'manifest.json').write_text(json.dumps(meta))
            self.assertEqual(local_snapshot(root,'B2'),d)
            (d/'config.json').write_text('changed')
            self.assertRaises(ValueError,local_snapshot,root,'B2')

    def test_no_examples_or_corpus(self):
        src={'S001':'A short fictional input.'}
        self.assertTrue(render(src,'compact').endswith(render(src,'original')))
        self.assertRaises(ValueError,render,src,'other')

    def test_span_plan_stub(self):
        refs=read(SPL/'validation.csv').set_index('id_version')
        d=read(TAB/'segments.csv').query("particion=='validation'")
        docs={r.version:dict(T000='title',**{f'S{i:03}':'stub' for i in range(1,r.oraciones+1)}) for r in d.itertuples()}
        for mid in ('B1','B2','B3'):
            self.assertEqual(len(requests_for(Stub(),mid,refs,docs,'compact')),29)
        t=Stub();t.model_max_length=1100
        self.assertRaises(ValueError,requests_for,t,'B1',refs,docs,'original')

