"""Check the published Colab cells with stubbed GitHub and no model access."""
import hashlib
import json
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

from src.v3_tables import OUT, BASE, pricing


class CPU(unittest.TestCase):
    def test_notebook_default(self):
        import subprocess
        if subprocess.run([sys.executable,'-I','-c','import krippendorff, sklearn, numpy, pandas'],
                          capture_output=True).returncode:
            self.skipTest('Isolated optional dependencies unavailable')
        nb=json.loads((BASE/'colab/E1_estructura_v3.ipynb').read_text())
        module=types.ModuleType('google.colab')
        module.userdata=Mock()
        module.files=Mock()
        response=Mock()
        response.content=(BASE/'colab/E1_estructura_v3.zip').read_bytes()
        def serve(url,**kw):
            if url.endswith('.zip'): return response
            f=url.split('/',6)[-1]
            return Mock(content=(BASE/f).read_bytes())
        ctx={}
        with patch.dict(sys.modules,{'google.colab':module}),patch('requests.get',side_effect=serve), \
                patch('requests.put',side_effect=AssertionError),patch('subprocess.check_call',side_effect=AssertionError):
            for cell in nb['cells']:
                if cell['cell_type']=='code':
                    self.assertFalse(cell['outputs'])
                    exec(''.join(cell['source']),ctx)
            self.assertFalse(ctx['GENERAR'])
            self.assertEqual(ctx['pruebas'],dict(pruebas=30,inferencia=0))
            module.userdata.get.assert_not_called()
            module.files.upload.assert_not_called()
            response.content=b'altered'
            with self.assertRaises(ValueError):ctx['cargar']()

    def test_notebook_storage(self):
        raw=(BASE/'colab/E1_estructura_v3.ipynb').read_text()
        for forbidden in ('google.auth','authenticate_user','drive.mount','OwnerDrive','googleapiclient'):
            self.assertNotIn(forbidden,raw)
        for required in ('E1_ARCHIVE_KEY','GITHUB_TOKEN','PREPARAR_CUSTODIA=False','GENERAR = False','GitHubVault'):
            self.assertIn(required,raw)
        self.assertNotIn("input('Token",raw)

    def test_no_predictions(self):
        data=json.loads((OUT/'cpu.json').read_text())
        self.assertEqual(data['generation_calls'],0)
        rows=data['rows']
        self.assertEqual(sum(r['probe']['windows'] for r in rows),87)
        self.assertEqual(sum(r['probe']['separate_input'] for r in rows),1050855)
        self.assertEqual(sum(r['wire_tokens'] for r in rows),7624)
        self.assertEqual(sum(r['canonical_v2_tokens'] for r in rows),14600)
        self.assertTrue(all(r['probe']['demo_2048']==29 for r in rows))
        old=json.loads((OUT/'diagnostic.json').read_text())
        self.assertAlmostEqual(pricing(old['models'],2048)['full_length_minutes'],95.38)
        self.assertEqual(old['models']['B3']['comparisons']['A']['all']['matrix'][0][1],39)
        self.assertEqual(old['models']['B3']['flags']['no_lexical_exposure'],51)

