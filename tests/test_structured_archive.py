"""In-memory control cases. Neither model calls nor private text are required."""
from datetime import datetime, timezone
import json
import tempfile
from pathlib import Path
import unittest
from zipfile import ZipFile

from colab.pack_evidence import collect, pack
from src.structured_audit import (PLAN, SCOPE, canonical, check_members, decode,
                                  digest, prefix_status, schedule)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.root = self.path / PLAN
        self.windows = schedule()[1]
        self.answer = json.dumps([dict(dimension=d, grade='NE', justification='no data',
                                  missing_fact='missing', episodes=[])
                                  for d in 'MCLRU'], separators=(',', ':'))
        for mid in SCOPE:
            (self.root / mid).mkdir(parents=True)
            for doc, n, span in self.windows:
                k = dict(plan=PLAN, model=mid, hardware='NVIDIA A100', decoder='a'*64,
                         config='b'*64, snapshot='f'*64, id=doc, group='group', window=n,
                         span=span, text_hash='d'*64, request_hash='e'*64, input_tokens=13)
                now = datetime.now(timezone.utc).isoformat()
                row = dict(identity=k, raw=self.answer, output_hash=digest(self.answer),
                           output_tokens=3, token_ids=[13, 15, 17], stop_ids=[17], complete=True,
                           stop='EOS', utc=now, retries=0, peak_bytes=32, changed_argmax=1, seconds=.2)
                self.f = self.root / mid / f'{doc}-{n}.json'
                self.f.with_suffix('.attempt').write_text(now)
                self.save(row)
        self.dest = self.path / 'archive.zip'

    def save(self, row):
        self.f.write_bytes(canonical(dict(payload=row, sha256=digest(canonical(row)))))

    def test_exact_copy_excludes_unrelated_data_and_never_overwrites(self):
        (self.root.parent / 'validation_17.json').write_text('not part of archive')
        (self.root / 'B2' / 'unrelated.txt').write_text('not for export')
        self.assertEqual(pack(self.root, self.dest), digest(self.dest.read_bytes()))
        with ZipFile(self.dest) as z:
            check_members(z, self.windows)
            for name in z.namelist():
                self.assertEqual(z.read(name), (self.root / name).read_bytes())
        with self.assertRaises(FileExistsError):
            pack(self.root, self.dest)

    def test_missing_marker_and_incomplete_run(self):
        self.f.with_suffix('.attempt').unlink()
        with self.assertRaises(ValueError):
            pack(self.root, self.dest)
        self.assertFalse(self.dest.exists())

    def test_field_injection_and_changed_payload(self):
        row = json.loads(self.f.read_bytes())['payload']
        self.save(dict(row, source={'S001':'excluded'}))
        with self.assertRaises(ValueError):
            collect(self.root)
        self.save(dict(row, raw='repaired'))
        with self.assertRaises(ValueError):
            collect(self.root)
        with self.assertRaises(ValueError):
            decode(self.f.read_bytes(), row['identity'])

    def test_trace_and_completed_prefix(self):
        pair = json.loads(self.f.read_bytes())
        row = decode(self.f.read_bytes(), pair['payload']['identity'])
        self.assertEqual(prefix_status(row, {'S001': 'Test'}), 'complete')
        self.assertNotEqual(prefix_status(dict(row, complete=False, raw=self.answer[:-1]),
                                          {'S001': 'Test'}), 'complete')
        for faulty in [dict(token_ids=[17,15,17]), dict(retries=1), dict(output_tokens=4),
                       dict(complete=False), dict(stop='límite')]:
            self.save(dict(row, **faulty))
            with self.assertRaises(ValueError):
                decode(self.f.read_bytes(), row['identity'])

    def test_exact_length_can_be_complete(self):
        row = json.loads(self.f.read_bytes())['payload']
        self.save(dict(row, stop='límite', token_ids=[1]*1024, output_tokens=1024))
        self.assertTrue(decode(self.f.read_bytes(), row['identity'])['complete'])


if __name__ == '__main__':
    unittest.main()
