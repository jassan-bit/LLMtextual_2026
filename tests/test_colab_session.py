"""Artificial responses only. No credentials, model calls or drive access."""
import tempfile,unittest,json
from pathlib import Path
from src.colab_session import claim,evaluate_windows,selected,launch,data,ARMS,N,PRO
from src.route63 import diagnose

class ColabSession(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(len(ARMS)*3*N,174)
        for mids in ((),('B1','B1'),('M1',)):
            with self.assertRaises(ValueError):selected(mids)
        with self.assertRaises(PermissionError):launch('',None,None,execute=True)

    def test_block_unverified(self):
        with tempfile.TemporaryDirectory() as p:
            (Path(p)/'validation_17.json').write_text('{}')
            with self.assertRaises(ValueError):data(p)

    def test_reservation(self):
        with tempfile.TemporaryDirectory() as p:
            f=Path(p)/'case.json'
            claim(f)
            with self.assertRaises(FileExistsError):claim(f)
            f.write_text('done')
            with self.assertRaises(ValueError):claim(f)

    def test_artificial(self):
        source=json.loads((PRO/'demo.document.json').read_text())
        raw=(PRO/'demo.response.json').read_text()
        rows=[dict(id=str(i),text_hash='fixture'+str(i),window=k,raw=raw,source=source,
                   stop='EOS',seconds=.01,input_tokens=1,output_tokens=2)
              for i in range(17) for k in ([1,2] if i<12 else [1])]
        a=evaluate_windows(rows)
        self.assertEqual((a['valid'],a['valid_docs']),(29,17))
        self.assertIsNone(a['S'])
        rows[0]['raw']='~~~json\n'+raw+'\n~~~'
        b=evaluate_windows(rows)
        self.assertEqual((b['valid'],b['valid_docs']),(28,16))
        self.assertEqual(diagnose(chr(96)*3+raw,source)['reason'],'delimitadores')
        with self.assertRaises(ValueError):evaluate_windows(rows[1:]+[rows[1]])


    def test_a100_only(self):
        from src.colab_session import require_a100
        from unittest.mock import Mock
        gpu=Mock()
        gpu.is_available.return_value=True
        gpu.is_bf16_supported.return_value=True
        for name in ['NVIDIA A100-SXM4-40GB','NVIDIA A100 80GB PCIe','A100']:
            gpu.get_device_name.return_value=name
            self.assertEqual(require_a100(gpu),name)
        for name in ['NVIDIA L4','Tesla T4','A1000','H100']:
            gpu.get_device_name.return_value=name
            with self.assertRaises(RuntimeError):require_a100(gpu)
        gpu.get_device_name.return_value='NVIDIA A100-SXM4-40GB'
        gpu.is_bf16_supported.return_value=False
        with self.assertRaises(RuntimeError):require_a100(gpu)
        gpu.is_available.return_value=False
        with self.assertRaises(RuntimeError):require_a100(gpu)
