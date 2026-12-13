"""Integrate the reviewed E1 metadata, with no original text or generated prose in the release."""
import json
import shutil
import subprocess
import sys


def read_pilot(root, book, read):
    p = root / 'protocol'
    d = root / 'results/pilot'
    r = p / 'review'
    s = root / 'results/review'
    figs = root / 'results/pilot_figures'
    if not (figs / 'f41.pdf').exists():
        subprocess.run([sys.executable, '-m', 'src.pilot_figures'], cwd=root, check=True)
    queries = read(r / 'queries.csv')
    by_id = {x['id']: x for x in read(r / 'screening.csv')}
    records = []
    for query in queries:
        for row in read(r / query['file']):
            values = {k: v for k, v in by_id[row['id']].items() if k != 'id'}
            records.append(dict(**row, query_id=query['query_id'], **values))
    logs = [json.loads(line) for line in (d / 'requests.jsonl').read_text().splitlines()]
    assert all({'raw','response','source','ids','review','prompt','quotes'}.isdisjoint(x) for x in logs)
    assert len(logs) == 32 and {x['stage'] for x in logs} == {'validation'}
    bundle = dict(queries=queries, records=records, flow=json.loads((s/'flow.json').read_text()),
                  studies=read(r/'studies.csv'), matrix=read(r/'matrix.csv'),
                  models=read(p/'tokenizers.csv')[:3], docs=read(d/'documents.csv'),
                  logs=logs, summary=json.loads((d/'summary.json').read_text()), checks=read(p/'compliance.csv'))
    for f in ['performance', 'costs', 'contrasts']:
        bundle[f] = read(d/(f+'.csv'))
    assert len(bundle['docs']) == 17 and bundle['flow']['pairs'] == len(bundle['matrix'])
    assert all((root / row['Archivo o enlace']).exists() for row in bundle['checks'])
    js = 'window.pilot=' + json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + ';\n'
    (book / '_static/pilotdata.js').write_text(js, encoding='utf8')
    return bundle


def approved(root):
    """Release only the experiment files explicitly included in this edition."""
    folders = {
        'protocol/review': ['README.md','alternatives.csv','amendment.md','criteria.md','matrix.csv',
                            'queries.csv','screening.csv','studies.csv','exports/H.csv'] +
                           [f'exports/Q{i:02}.csv' for i in range(1,35)],
        'protocol/annotation': ['README.md','assignment.csv','claims.csv','consensus.csv','lectura.html',
                                'reader_A.csv','reader_B.csv'],
        'results/review': ['aliases.csv','flow.json','frequencies.csv','reasons.csv'],
        'results/pilot': ['access.csv','batches.csv','contrasts.csv','costs.csv','documents.csv',
                          'performance.csv','requests.jsonl','summary.json']
    }
    for folder, names in folders.items():
        for name in names:
            source = root / folder / name
            assert source.is_file(), source
            yield folder, name, source


def pilot_assets(root, out):
    files = []
    def copy(source, name):
        to = out / 'pilot' / name
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, to)
        files.append(to.relative_to(out).as_posix())
    prefixes = {'protocol/review':'review/','protocol/annotation':'annotation/',
                'results/review':'review_results/','results/pilot':'data/'}
    for folder, name, source in approved(root):
        copy(source, prefixes[folder] + name)
    for name in ['atlas_piloto.pdf'] + [f'f{i}.{ext}' for i in range(34,42) for ext in ('svg','pdf')]:
        copy(root / 'results/pilot_figures' / name, name)
    for name in ['evaluator.md','compliance.csv','pilot_e1.json','rubrica_v2.md','cumplimiento_e1_parte3.md','run_validation.md']:
        copy(root / 'protocol' / name, name)
    return files


def portable_material(root):
    files = ['protocol/pilot_e1.json','protocol/evaluator.md','protocol/run_validation.md',
             'protocol/cumplimiento_e1_parte3.md','requirements-pilot.txt']
    return files + [src.relative_to(root).as_posix() for _, _, src in approved(root)]
