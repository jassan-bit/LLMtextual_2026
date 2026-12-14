"""Read-only verification of the private E1 structured archive. No inference or network.

Run python -m src.structured_audit from the repository root. Optionally provide
--validation-dir /private/folder to replay checks against validation_17.json.
The report contains counts and fingerprints only. The archive stays compressed.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .colab_audit import require
from .colab_session import SCOPE, N, VALIDATION, data
from .common import RES, SPL, TAB, read
from .route63 import consolidate
from .structured_session import PLAN, PLAN_FILE, PROGRAM, SETUP, summarize
from .structured_v2 import State

RUN = RES / 'colab' / PLAN
PRIOR = RES / 'colab' / SETUP['baseline']
ARCHIVE = RUN / 'evidencia_privada.zip'
PAYLOAD = set(('raw output_tokens stop seconds complete changed_argmax stop_ids token_ids '
               'retries utc peak_bytes identity output_hash').split())
IDENTITY = set(('plan model hardware decoder config snapshot id group window span '
                'text_hash request_hash input_tokens').split())


def digest(value):
    return sha256(value if isinstance(value, bytes) else value.encode('utf-8')).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      allow_nan=False, separators=(',', ':')).encode('utf-8')


def get_json(path):
    return json.loads(path.read_bytes())


def schedule():
    segments = read(TAB / 'segments.csv').query("particion == 'validation'")
    refs = read(SPL / 'validation.csv').set_index('id_version', verify_integrity=True)
    windows = [(r.version, n, span) for r in segments.itertuples()
               for n, span in enumerate(r.rangos.split(), 1)]
    require(len(windows) == len(set((i, n) for i, n, _ in windows)) == N and
            len(refs) == 17 and set(refs.index) == set(segments.version), 'Cohort mismatch')
    return refs, windows


def check_members(z, windows):
    expected = {f'{mid}/{doc}-{n}.{ext}' for mid in SCOPE
                for doc, n, _ in windows for ext in ('json', 'attempt')}
    require(len(z.namelist()) == len(expected) and set(z.namelist()) == expected,
            'Unexpected, duplicate or missing archive member')
    require(all(i.file_size <= 256 * 1024 for i in z.infolist()), 'Unexpected member size')


def decode(buf, identity):
    envelope = json.loads(buf)
    require(set(envelope) == {'payload', 'sha256'} and canonical(envelope) == buf,
            'Noncanonical envelope')
    row = envelope['payload']
    require(set(row) == PAYLOAD and digest(canonical(row)) == envelope['sha256'],
            'Payload fields or hash')
    key = row['identity']
    require(set(key) == IDENTITY and all(key[k] == v for k, v in identity.items()),
            'Unexpected record identity')
    require(re.fullmatch(r'[a-f0-9]{64}', key['snapshot']) and
            re.fullmatch(r'[a-f0-9]{64}', key['request_hash']) and
            re.search(r'(?<![A-Za-z0-9])A100(?![A-Za-z0-9])', key['hardware']),
            'Unrecognized snapshot or GPU')
    require(row['retries'] == 0 and digest(row['raw']) == row['output_hash'], 'Output integrity')
    tokens, stops = row['token_ids'], row['stop_ids']
    require(isinstance(tokens, list) and isinstance(stops, list) and stops and
            all(type(i) is int and i >= 0 for i in tokens + stops) and
            0 < len(tokens) == row['output_tokens'] <= SETUP['max_new_tokens'] and
            not set(stops).intersection(tokens[:-1]), 'Invalid token trace')
    eos = tokens[-1] in stops
    require(type(row['complete']) is bool and row['stop'] == ('EOS' if eos else 'límite') and
            (row['complete'] if eos else len(tokens) == SETUP['max_new_tokens']) and
            0 <= row['changed_argmax'] <= len(tokens) and row['seconds'] > 0 and
            row['peak_bytes'] > 0, 'Stop rule or resource counters')
    return row


def prefix_status(row, source):
    # A partial UTF-8 sequence can be decoded differently on a hard token cap.
    state = State(source).feed(row['raw'].encode('utf-8'))
    if state is None:
        require(not row['complete'], 'Completed answer rejected on replay')
        return 'unclassified'
    require(row['complete'] == (state.action == 'complete'), 'Termination state')
    if row['complete']:
        return 'complete'
    field = state.after if state.action == 'string' else state.action
    return f'{state.dim + 1}/{field}'


def replay(mid, z, refs, windows, docs):
    reservation = get_json(RUN / f'{mid}_reservation.json')
    reported = get_json(RUN / f'{mid}_summary.json')
    old = get_json(PRIOR / f'{mid}_compact.json')
    legacy = get_json(PRIOR / 'audit_a100.json')['conditions'][mid + '_compact']
    hashes = {k: digest(f.read_bytes()) for k, f in
              [('decoder', PROGRAM), ('config', PLAN_FILE),
               ('runner', PROGRAM.with_name('structured_session.py'))]}
    require(reservation['plan'] == PLAN and reservation['model'] == mid and
            reservation['max_requests'] == N and reservation['validation'] == VALIDATION and
            all(reservation[k] == reported[k + '_hash'] == v for k, v in hashes.items()),
            'Reservation or code digest')
    require(reported['model'] == mid and reported['plan'] == PLAN and
            reported['arm'] == 'structured' and reported['stage'] == 'validation' and
            reported['revision'] == old['revision'] and reported['windows'] == N and
            reported['documents'] == 17 and reported['S'] is None and
            reported['micro_F1'] is None, 'Summary mismatch')
    starts = datetime.fromisoformat(reservation['utc'])
    rows, states, grouped = [], Counter(), defaultdict(list)
    for (doc, n, span), baseline, request in zip(windows, old['rows'],
                                               legacy['request_hashes'], strict=True):
        require((doc, n) == (baseline['version'], baseline['window']), 'Window order')
        expected = dict(plan=PLAN, model=mid, id=doc, window=n, span=span,
                        group=refs.at[doc, 'group_id'], text_hash=refs.at[doc, 'sha256_version_textual'],
                        request_hash=request, input_tokens=baseline['input_tokens'],
                        config=hashes['config'], decoder=hashes['decoder'])
        stem = f'{mid}/{doc}-{n}'
        raw = z.read(stem + '.json')
        require(not re.search(rb'github_pat_[A-Za-z0-9_]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----', raw),
                'Credential-like bytes require review')
        row = decode(raw, expected)
        marker = z.read(stem + '.attempt').decode('ascii')
        issued, finished = datetime.fromisoformat(marker), datetime.fromisoformat(row['utc'])
        require(issued.isoformat() == marker and starts <= issued <= finished, 'Attempt chronology')
        starts = finished
        row.update(id=doc, window=n, input_tokens=expected['input_tokens'], text_hash=expected['text_hash'])
        if docs is not None:
            a, b = map(int, span.split('-'))
            source = docs[doc]
            row['source'] = {k:source[k] for k in ['T000'] + list(source)[a:b+1]}
            states[prefix_status(row, row['source'])] += 1
        rows.append(row)
        grouped[doc].append(row)
    require(len({r['identity']['hardware'] for r in rows}) == 1 and
            len({r['identity']['snapshot'] for r in rows}) == 1, 'Hardware or snapshot drift')
    require(digest(''.join(r['identity']['request_hash'] for r in rows)) ==
            reported['input_hash'] == SETUP['original_inputs'][mid]['requests'] and
            digest(''.join(r['output_hash'] for r in rows)) == reported['output_hash'],
            'Block hash')
    counters = dict(tokens_in=sum(r['input_tokens'] for r in rows),
                    tokens_out=sum(r['output_tokens'] for r in rows),
                    peak_bytes=max(r['peak_bytes'] for r in rows),
                    generation_s=round(sum(r['seconds'] for r in rows), 4),
                    limit=sum(r['stop'] == 'límite' for r in rows),
                    truncated=sum(not r['complete'] for r in rows),
                    changed_argmax=sum(r['changed_argmax'] for r in rows),
                    valid_windows=sum(r['complete'] for r in rows),
                    valid_documents=sum(all(x['complete'] for x in part) for part in grouped.values()))
    require(all(reported[k] == v for k, v in counters.items()), 'Counter mismatch')
    result = dict(model=mid, attempts=len(rows), hardware=rows[0]['identity']['hardware'],
                  environment_matches_baseline=legacy['meta']['versions'] == reported['versions'],
                  **counters)
    if docs is not None:
        recomputed = summarize(mid, rows)
        # The offline interpreter can have other packages than the original A100.
        require(set(reported) == set(recomputed) and
                all(reported[k] == v for k, v in recomputed.items() if k != 'versions'),
                'Independent replay disagrees')
        grades = Counter(g for part in grouped.values() for g in consolidate(part)['grades'])
        result.update(end_states=dict(states), document_grades=dict(grades))
    return result


def audit(archive, private=None):
    archive = Path(archive)
    refs, windows = schedule()
    docs = data(private)[1] if private is not None else None
    with ZipFile(archive) as z:
        check_members(z, windows)
        summaries = [replay(mid, z, refs, windows, docs) for mid in SCOPE]
    require(sum(s['attempts'] for s in summaries) == SETUP['max_requests'] == 87, 'Request count')
    return dict(plan=PLAN, archive_sha256=digest(archive.read_bytes()),
                source_replay=docs is not None, models=summaries)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ARCHIVE)
    parser.add_argument('--validation-dir', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.archive, args.validation_dir), ensure_ascii=False, indent=2))
