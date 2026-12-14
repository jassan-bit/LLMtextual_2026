"""Verify Colab bootstrap re-entry with fake secrets and local package bytes."""
import base64
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT/'colab/E1_estructura_v2.ipynb'


@unittest.skipUnless(NOTEBOOK.is_file(), 'Requires a checkout with the Colab notebook')
class ReloadTest(unittest.TestCase):
    def test_reentry_with_existing_modules(self):
        notebook = json.loads(NOTEBOOK.read_text())
        cells = [''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code']
        self.assertIn('GENERAR = False',cells[-1])
        # No dependency downloads are performed by tests.
        probe = 'import krippendorff, numpy, pandas, scipy, sklearn, jsonschema'
        if subprocess.run([sys.executable,'-I','-c',probe],capture_output=True).returncode:
            self.skipTest('Optional isolated Python dependencies unavailable')
        import requests
        colab = types.ModuleType('google.colab')
        colab.userdata = Mock()
        colab.userdata.get.return_value = 'test-placeholder'
        colab.files = Mock()
        stubs = {name:types.ModuleType(name) for name in
                 ['src','src.structured_session','extraction','verifier']}

        def read_package(url, **kwargs):
            self.assertFalse(kwargs['allow_redirects'])
            name = url.split('/contents/',1)[1]
            self.assertIn(name,['colab/E1_estructura_v2.zip','src/structured_session.py',
                                 'tests/test_structured_session.py','protocol/route63/structured_v2.json'])
            response = Mock(status_code=200)
            body = (ROOT/name).read_bytes()
            response.json.return_value = {'content':base64.b64encode(body).decode()}
            return response

        ctx = {}
        before = list(sys.path)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{'google.colab':colab,**stubs}), \
                patch.object(requests,'get',side_effect=read_package), \
                patch.object(importlib.metadata,'version',return_value='fixture'), \
                patch.object(subprocess,'check_call',side_effect=AssertionError('Unexpected install')):
            bootstrap = cells[0].replace("dir='/content'",f'dir={tmp!r}')
            for _ in range(2):
                exec(bootstrap,ctx)
                self.assertEqual(ctx['PLAN'],'E1-ESTRUCTURA-V2-01')
                self.assertEqual(sys.path,before)
                for key,obj in stubs.items():
                    self.assertIs(sys.modules[key],obj)
            exec(cells[-1],ctx)
            self.assertFalse(ctx['GENERAR'])
            self.assertEqual({c.args[0] for c in colab.userdata.get.call_args_list},{'GITHUB_TOKEN'})
            colab.files.upload.assert_not_called()
