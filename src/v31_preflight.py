"""Offline checks before allocating a GPU. Never read credentials or run a model."""
import argparse
import ast
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import unicodedata
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RELEASE = '27424f34b3eb704188d6b69bea9e897f3d202e23a4bf8304f6b9b407d1e15b7e'
PANEL = '2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6'
ASSIGNMENT = '4c8113b0777b48b68f747f101a69b928eb2c79d07d997d200c213866bbb6a00a'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked(path, expected):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, 'Digest mismatch')
    return data


def release():
    manifest = json.loads(checked(ROOT / 'protocol/route63/release_v31.json', RELEASE))
    for path, expected in manifest['sha256'].items():
        checked(ROOT / path, expected)
    nb = json.loads((ROOT / 'colab/E1_estructura_v3.ipynb').read_bytes())
    code = ''.join(nb['cells'][1]['source'])
    flags = {s.targets[0].id: ast.literal_eval(s.value) for s in ast.parse(code).body
             if isinstance(s, ast.Assign) and isinstance(s.value, (ast.Constant, ast.Dict))}
    require(all(flags[k] is False for k in (
        'PREPARAR_CUSTODIA', 'GENERAR', 'VALIDAR_PANEL', 'DESCARGAR_TOKENIZADORES',
        'VERIFICAR_PESOS', 'RESTAURAR_PESOS')), 'Unexpected defaults')
    require(flags['REV'] == manifest['base'] and flags['REVISION'] == manifest['code']
            and flags['DIGEST'] == manifest['sha256']['colab/E1_estructura_v3.zip']
            and all(manifest['sha256'][k] == v for k, v in flags['HUELLAS'].items()),
            'Notebook and release disagree')
    tag = flags['DIGEST'] + flags['REVISION'] + json.dumps(flags['HUELLAS'], sort_keys=True)
    require(sha256(tag.encode()).hexdigest() == manifest['kit_id'], 'Wrong kit')
    return manifest


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))


def coverage(document, row, expected):
    n = len(document) - 1
    require(list(document) == ['T000'] + [f'S{i:03}' for i in range(1, n+1)]
            and n == int(row['oraciones']) and n > 0 and all(t.strip() for t in document.values()),
            'Missing or disordered segments')
    body = ' '.join(list(document.values())[1:])
    norm = ' '.join(unicodedata.normalize('NFKC', body).casefold().split())
    require(sha256(norm.encode()).hexdigest() == expected, 'Normalized body mismatch')
    spans = row['rangos'].split()
    end = 1
    for i, span in enumerate(spans):
        left, right = map(int, span.split('-'))
        require(left == end and left <= right <= n and (not i or left < right),
                'Gap or incorrect overlap')
        end = right
    require(end == n and len(spans) == int(row['ventanas']) > 0, 'Incomplete coverage')
    return len(spans)


def panel(folder):
    folder = Path(folder).resolve()
    path = (folder / 'validation_17.json').resolve()
    require(path.parent == folder and not folder.is_relative_to(ROOT), 'Private path required')
    docs = json.loads(checked(path, PANEL))
    with ZipFile(ROOT / 'colab/E1_estructura_v3.zip') as kit:
        split = kit.read('protocol/splits/validation.csv')
        known = json.loads(kit.read('protocol/preregistration.json'))['sha256']
        require(sha256(split).hexdigest() == known['protocol/splits/validation.csv'], 'Split mismatch')
        versions = rows(split)
        spans = [r for r in rows(kit.read('results/tables/segments.csv')) if r['particion']=='validation']
    source = rows((ROOT / 'results/tables/segments.csv').read_bytes())
    require(spans == [r for r in source if r['particion']=='validation'], 'Window table mismatch')
    refs = {r['id_version']: r for r in versions}
    require(len(versions) == len(spans) == len(docs) == 17
            and set(refs) == set(docs) == {s['version'] for s in spans}, 'Unexpected panel')
    windows = sum(coverage(docs[r['version']], r, refs[r['version']]['canonical']) for r in spans)
    require(windows == 29, 'Window count changed')
    return docs, refs, dict(documents=len(docs), families=len({v['group_id'] for v in versions}),
                            sentences=sum(len(v)-1 for v in docs.values()), windows=windows)


def paired(folder, docs, refs):
    assignment = rows(checked(ROOT / 'protocol/annotation/assignment.csv', ASSIGNMENT))
    scores = []
    folder = Path(folder).resolve()
    for role, name in [('A', 'lectura_A.json'), ('B', 'lectura_B_humano_IA.json')]:
        path = (folder / name).resolve()
        require(path.parent == folder and not folder.is_relative_to(ROOT), 'Private path required')
        form = json.loads(path.read_text(encoding='utf-8-sig'))
        group = sorted((x for x in assignment if x['stage']=='validation' and x['reader_slot']==role),
                       key=lambda x: int(x['order']))
        require(len(group) == len({x['packet'] for x in group}) == 17
                and {x['version'] for x in group} == set(docs)
                and all(x['text_hash'] == refs[x['version']]['sha256_version_textual']
                        and x['group'] == refs[x['version']]['group_id'] for x in group),
                'Invalid assignment')
        raw = ''.join(json.dumps(dict(id=x['packet'], document=docs[x['version']]),
                                 ensure_ascii=False)+'\n' for x in group)
        require(form['role']==role and form['rubric']=='v2' and
                sha256(raw.encode()).hexdigest()==form['signature'], 'Packet mismatch')
        answers = form['answers']
        require(len(answers)==85 and all(a.get('checked') is True and
                a.get('source_reviewed') is True and not a.get('pending_confirmation')
                and a['grade'] in ('NE','0','1','2','3') for a in answers.values()),
                'Incomplete reading')
        scores.append({(x['version'], d): answers[x['packet']+'-'+d]['grade']
                       for x in group for d in 'MCLRU'})
    return dict(pairs=len(scores[0]), matches=sum(scores[1][k]==v for k,v in scores[0].items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--private', type=Path, help='Ephemeral input directory outside this checkout')
    ap.add_argument('--readings', action='store_true', help='Verify packet identities and count agreement')
    ap.add_argument('--fixture', type=Path, help='Public synthetic envelope from v31-archivo')
    args = ap.parse_args()
    if args.readings and not args.private:
        ap.error('--readings requires --private')
    manifest = release()
    result = dict(components=len(manifest['sha256']), kit_id=manifest['kit_id'], inference_calls=0)
    if args.fixture:
        from .v3_custody import unseal, synthetic_key, TEST_PATH, dump, example
        data = checked(args.fixture, manifest['custody']['fixture_sha256'])
        require(dump(unseal(synthetic_key(), TEST_PATH, data))==dump(example()), 'Fixture mismatch')
        result['synthetic_bytes'] = len(data)
    if args.private:
        docs, refs, result['panel'] = panel(args.private)
        if args.readings:
            result['readings'] = paired(args.private, docs, refs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        raise SystemExit('Offline verification failed. Check release, paths and input integrity.') from None
