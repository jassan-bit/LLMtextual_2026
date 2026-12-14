"""Archive only the authorized, closed E1 structured trial for private custody.

No model, source corpus, credential or network access. Supply the folder directly
containing B1, B2 and B3. This utility does not upload the archive.
"""
import argparse
from datetime import datetime
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

PLAN = 'E1-ESTRUCTURA-V2-01'
ALLOWED = set(('raw output_tokens stop seconds complete changed_argmax stop_ids token_ids '
               'retries utc peak_bytes identity output_hash').split())
KEYS = set(('plan model hardware decoder config snapshot id group window span '
            'text_hash request_hash input_tokens').split())


def collect(root):
    root = Path(root)
    if root.name != PLAN or root.is_symlink():
        raise ValueError('Use the isolated structured run directory')
    content = {}
    for mid in ('B1', 'B2', 'B3'):
        folder = root / mid
        answers = sorted(folder.glob('*.json'))
        if (folder.is_symlink() or len(answers) != 29 or
                len(list(folder.glob('*.attempt'))) != 29 or any(folder.glob('*.partial'))):
            raise ValueError('Incomplete block ' + mid)
        docs = set()
        for f in answers:
            marker = f.with_suffix('.attempt')
            if (not re.fullmatch(r'v_[0-9a-f]+-[1-9][0-9]*\.json', f.name) or
                    f.is_symlink() or marker.is_symlink() or not marker.is_file()):
                raise ValueError('Unexpected name or missing attempt')
            raw = f.read_bytes()
            stamp = marker.read_bytes()
            when = stamp.decode('ascii')
            if datetime.fromisoformat(when).isoformat() != when:
                raise ValueError('Unexpected marker')
            obj = json.loads(raw)
            record = obj['payload']
            k = record['identity']
            if (set(obj) != {'payload', 'sha256'} or set(record) != ALLOWED or
                    set(k) != KEYS or k['model'] != mid or k['plan'] != PLAN or
                    f.stem != k['id'] + '-' + str(k['window']) or record['retries'] != 0):
                raise ValueError('Unexpected fields or identity')
            encoded = json.dumps(record, sort_keys=True, ensure_ascii=False,
                                 allow_nan=False, separators=(',', ':')).encode()
            if (sha256(encoded).hexdigest() != obj['sha256'] or
                    sha256(record['raw'].encode()).hexdigest() != record['output_hash'] or
                    record['output_tokens'] != len(record['token_ids']) or
                    re.search(rb'github_pat_|gh[pousr]_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----', raw)):
                raise ValueError('Review archive integrity or private data')
            docs.add(k['id'])
            content[mid + '/' + f.name] = raw
            content[mid + '/' + marker.name] = stamp
        if len(docs) != 17:
            raise ValueError('Unexpected cohort')
    return content


def pack(root, destination):
    members = collect(root)
    buf = io.BytesIO()
    with ZipFile(buf, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, payload in sorted(members.items()):
            archive.writestr(name, payload)
    with ZipFile(buf) as archive:
        if len(archive.infolist()) != 174 or any(archive.read(k) != v for k, v in members.items()):
            raise ValueError('Copy did not match the originals')
    with Path(destination).open('xb') as f:
        f.write(buf.getvalue())
    return sha256(buf.getvalue()).hexdigest()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    print('87 respuestas y 87 marcas de intento verificadas. SHA-256', pack(args.root, args.destination))
