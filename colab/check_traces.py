"""Repeat the Colab token check locally. No network, credentials or inference.

Use the tokenizer cache of the original run, with B1/B2/B3 subdirectories.
The only printed results are model identifiers and aggregate counts.
"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

PLAN = 'E1-ESTRUCTURA-V2-01'
RUN = Path(__file__).resolve().parents[1] / 'results' / 'colab' / PLAN
MODELS = ('B1', 'B2', 'B3')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def check_block(archive, cache, mid):
    """Decode exactly the saved suffix, removing an actual terminal stop ID only."""
    from tokenizers import Tokenizer

    if mid not in MODELS:
        raise ValueError('Unknown model')
    entries = [p for p in archive.namelist() if p.startswith(mid + '/') and p.endswith('.json')]
    if len(entries) != 29 or len(set(entries)) != 29:
        raise ValueError(f'{mid} requires 29 unique outputs')
    rows = [json.loads(archive.read(p))['payload'] for p in entries]
    if any(x['identity']['model'] != mid or x['identity']['plan'] != PLAN for x in rows):
        raise ValueError('Unexpected model or run')
    folder = Path(cache) / mid
    model = folder / 'tokenizer.json'
    manifest = folder / 'manifest.json'
    # The full Colab cache has a manifest. A tokenizer-only copy can still
    # reproduce the text check without proving the identity of the snapshot.
    if manifest.is_file():
        data = manifest.read_bytes()
        if any(x['identity']['snapshot'] != sha256(data) for x in rows):
            raise ValueError(f'{mid} manifest mismatch')
        if json.loads(data)['sha256']['tokenizer.json'] != sha256(model.read_bytes()):
            raise ValueError(f'{mid} tokenizer mismatch')
    tokenizer = Tokenizer.from_file(str(model))
    matches = 0
    for row in rows:
        ids = row['token_ids']
        if not ids or len(ids) != row['output_tokens']:
            raise ValueError('Invalid token count')
        stop = ids[-1] in row['stop_ids']
        if stop != (row['stop'] == 'EOS'):
            raise ValueError('Unexpected stopping rule')
        text = tokenizer.decode(ids[:-1] if stop else ids, skip_special_tokens=False)
        matches += text == row['raw'] and sha256(text.encode()) == row['output_hash']
    if matches != len(rows):
        raise ValueError(f'{mid} solo reprodujo {matches} de {len(rows)} respuestas')
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--model', choices=MODELS, help='Check a single local tokenizer')
    args = parser.parse_args()
    archive = RUN / 'evidencia_privada.zip'
    if sha256(archive.read_bytes()) != json.loads((RUN / 'audit.json').read_bytes())['archive_sha256']:
        raise ValueError('Archive fingerprint changed')
    with ZipFile(archive) as z:
        for mid in ((args.model,) if args.model else MODELS):
            print(mid, 'trazas coincidentes', check_block(z, args.cache, mid), 'de 29')


if __name__ == '__main__':
    main()
