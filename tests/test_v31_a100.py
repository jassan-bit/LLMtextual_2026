import unittest
from unittest.mock import patch
from colab.v31_a100 import iniciar, entorno, WORKER
class TestLaunch(unittest.TestCase):
    def test_env(self):
        e=entorno(dict(HOME='/home',PATH='bin',LD_LIBRARY_PATH='/gpu',CUDA_VISIBLE_DEVICES='0',
            GITHUB_TOKEN='dummy',HF_TOKEN='dummy',E1_ARCHIVE_KEY='dummy',PYTHONPATH='/foreign'))
        self.assertEqual(e['LD_LIBRARY_PATH'],'/gpu')
        self.assertEqual(e['CUDA_VISIBLE_DEVICES'],'0')
        self.assertFalse(set(e)&{'HF_TOKEN','GITHUB_TOKEN','E1_ARCHIVE_KEY','PYTHONPATH'})
        self.assertEqual(e['HF_HUB_OFFLINE'],'1')
    def test_refuse_duplicate(self):
        with patch('subprocess.Popen') as p:
            with self.assertRaises(RuntimeError): iniciar({'v31_cuda_started':True},{},'')
            p.assert_not_called()
    def test_worker(self):
        compile(WORKER,'<probe>','exec')
        self.assertLess(WORKER.index('release_gate(a'),WORKER.index('journal=run('))
        self.assertLess(WORKER.index('store._head()'),WORKER.index('journal=run('))
