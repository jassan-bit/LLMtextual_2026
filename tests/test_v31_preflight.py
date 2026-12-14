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
