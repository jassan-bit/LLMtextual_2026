"""Synthetic checks independent of private inputs, GPUs, network and Colab."""
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src import v31_preflight as audit


class OfflineChecks(unittest.TestCase):
    def setUp(self):
        self.doc = dict(T000='Example', S001='First.', S002='SECond.\n', S003='Last.')
        self.digest = sha256(b'first. second. last.').hexdigest()
        self.row = dict(oraciones=3, ventanas=2, rangos='1-2 2-3')

    def test_frozen_release(self):
        manifest = audit.release()
        self.assertFalse(manifest['approved'])
        self.assertEqual(len(manifest['sha256']), 17)

    def test_digest_mismatch(self):
        with patch.object(audit, 'RELEASE', '0'*64), self.assertRaises(ValueError):
            audit.release()

    def test_normalization_and_overlap(self):
        self.assertEqual(audit.coverage(self.doc, self.row, self.digest), 2)

    def test_changed_sentence(self):
        with self.assertRaises(ValueError):
            audit.coverage(dict(self.doc, S003='Modified.'), self.row, self.digest)

    def test_disordered_identifiers(self):
        with self.assertRaises(ValueError):
            audit.coverage(dict(reversed(list(self.doc.items()))), self.row, self.digest)

    def test_bad_spans(self):
        for spans in ('1-1 3-3', '1-2 1-3', '1-2 2-2', '1-2 2-4', '1-2', '1-3'):
            with self.subTest(spans=spans), self.assertRaises(ValueError):
                audit.coverage(self.doc, dict(self.row, rangos=spans), self.digest)

    def test_forbid_project_storage(self):
        with self.assertRaises(ValueError):
            audit.panel(audit.ROOT)

    def test_reject_unverified_input_before_parsing(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp)/'validation_17.json').write_bytes(b'SYNTHETIC')
            with self.assertRaisesRegex(ValueError, '^Digest mismatch$'):
                audit.panel(tmp)


class TokenizerPreflight(unittest.TestCase):
    def test_colab_aggregates_match_release_and_prior_control(self):
        import json

        release = audit.release()
        root = audit.ROOT / 'results/diagnostics/e1_v3'
        run = json.loads((root / 'preflight_v31.json').read_bytes())
        old = json.loads((root / 'cpu.json').read_bytes())
        prior = {row['probe']['model']: row['probe'] for row in old['rows']}
        config = json.loads((audit.ROOT / 'protocol/route63/structured_v3.json').read_bytes())
        self.assertEqual(run['kit_id'], release['kit_id'])
        self.assertEqual(run['plan'], release['plan'])
        self.assertEqual(run['trained_inference_calls'], 0)
        self.assertFalse(run['weights_loaded'])
        self.assertEqual(run['device'], 'CPU')
        self.assertEqual(run['document_count'], config['documents'])
        self.assertEqual(run['windows_per_model'], config['windows_per_model'])
        current = run['models']
        self.assertEqual(set(current), set(config['models']))
        canonical = json.dumps(current, sort_keys=True, separators=(',', ':')).encode()
        self.assertEqual(sha256(canonical).hexdigest(), run['models_sha256'])
        self.assertEqual(run['models_sha256'],
                         '8b009929c80ca3b17277498915c412ba93cd723cd6f7f5021b0da001d78683bd')
        for model, observed in current.items():
            with self.subTest(model=model):
                self.assertEqual(observed, {k: prior[model][k] for k in observed})
                self.assertEqual(observed['calls'], 0)
                self.assertEqual(observed['input_tokens'], config['assets'][model]['input_tokens'])
                for field in ('windows', 'demo_2048', 'stress_2048', 'fits_2048', 'extreme_4096'):
                    self.assertEqual(observed[field], run['windows_per_model'])
                self.assertEqual(observed['extreme_2048'], 0)
        self.assertEqual(sum(x['input_tokens'] for x in current.values()), 210316)
