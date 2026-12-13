"""Reproduce the strict diagnostic inside the A100 session, without model calls.

Only closed categories, document pseudonyms, counts, offsets, digests and execution
metadata may leave the temporary directory. Never export raw or parsed text.
"""
import hashlib
import json
import re
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from src.colab_session import data, N, PLAN, SCOPE, ARMS, VALIDATION, SPECS
from src.route63_colab import record, file_hash
from src.route63 import consolidate, diagnose, parse, validator
from src.colab_ledger import clean
from src.common import DIM, TAB, PRO, read

CODE_COMMIT = 'd8b7a3e6841b25f9ab7bf6bff2409221c5335a70'
CATEGORIES = {'vacía', 'delimitadores', 'fin incompleto', 'sintaxis', 'clave duplicada',
              'esquema', 'fallo local', 'válida'}


def require(test, detail):
    if not test:
        raise ValueError(detail)


def fingerprint(version, values):
    """Exact ordered tuple, preserving duplicate occurrences and Unicode."""
    raw = json.dumps([PLAN, version, list(values)], ensure_ascii=False,
                     separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def pattern(raw, report):
    """A diagnostic only. Never strip wrappers or fill missing records."""
    reason = report['reason']
    require(reason in CATEGORIES, 'Unknown outcome')
    if reason == 'esquema':
        obj = parse(raw)
        if not isinstance(obj, list):
            return 'raíz distinta de arreglo'
        if len(obj) != len(DIM):
            return 'cantidad de dimensiones'
        if any(not isinstance(v, dict) or v.get('dimension') != d for v, d in zip(obj, DIM)):
            return 'orden o dimensión'
        err = next(validator.iter_errors(obj))
        kinds = {'required': 'campo ausente', 'additionalProperties': 'campo adicional',
                 'enum': 'valor fuera de catálogo', 'type': 'tipo incorrecto',
                 'pattern': 'cadena o identificador', 'uniqueItems': 'identificador repetido',
                 'minItems': 'episodio o cita ausente', 'maxItems': 'episodio incompatible'}
        return kinds.get(err.validator, 'otra regla del esquema')
    if reason == 'fallo local':
        errors = [e for v in (report.get('detail') or {}).values() for e in v['errors']]
        names = {'Unmatched source or quote count': 'ID o número de citas',
                 'Sentence order': 'orden de oraciones', 'Episode order': 'orden de episodios',
                 'Quote absent from stated sentence': 'cita no literal',
                 'Incorrect maximum': 'grado máximo'}
        return names.get(next(iter(errors), None), 'otra regla local')
    return reason


def event_metadata(doc, source):
    """Only offsets in the authorized source. A local reviewer can retrieve a literal."""
    events = []
    for item in doc['provenance']:
        ep = item['episode']
        spans = []
        for key, quote in zip(ep[5], ep[6], strict=True):
            require(re.fullmatch(r'T000|S[0-9]{3,}', key), 'Bad sentence ID')
            i = source[key].index(quote)
            spans.append([key, i, i + len(quote)])
        events.append({'signature': fingerprint(doc['id'], ep[:5]),
                       'dimension': ep[3], 'grade': ep[4], 'spans': spans})
    return events


def replay(private, ledger):
    """Recheck all 174 identities, checksums, answers, grade vectors and timings."""
    private = Path(private)
    refs, docs = data(private)
    spans = read(TAB/'segments.csv').query("particion=='validation'")
    windows = {(r.version, n): s for r in spans.itertuples()
               for n, s in enumerate(r.rangos.split(), 1)}
    require(len(windows) == N and set(spans.version) == set(docs), 'Validation only')
    directory = private/'results'/PLAN
    result = dict(plan=PLAN, stage='validation', validation=VALIDATION,
                  source_commit=CODE_COMMIT, attempts=0, conditions={})
    for mid, arm in product(SCOPE, ARMS):
        name = mid+'_'+arm
        folder = directory/arm/mid
        require(len(list(folder.glob('*.attempt'))) == N and
                len(list(folder.glob('*.json'))) == N and not list(folder.glob('*.partial')),
                'Check incomplete block '+name)
        rows, episodes, by_doc = [], {}, defaultdict(list)
        diag, details, input_sha256, dates = [], Counter(), [], []
        for (version, n), span in windows.items():
            f = folder/(version+'-'+str(n)+'.json')
            require(f.with_suffix('.attempt').is_file(), 'Missing attempt')
            key = json.loads(f.read_text())['payload']['identity']
            val = record(f, key)
            expected = dict(id=version, group=refs.loc[version,'group_id'], window=n,
                            span=span, stage='validation', model=mid, arm=arm, plan=PLAN,
                            text_hash=refs.loc[version,'sha256_version_textual'],
                            model_id=SPECS.loc[mid,'modelo'], revision=SPECS.loc[mid,'revision'],
                            greedy=True, seed=1701, limit=1024, precision='BF16', batch_size=1,
                            segments=file_hash(TAB/'segments.csv'), prompt_hash=file_hash(PRO/'prompt_v2.txt'))
            require(all(key[k] == v for k, v in expected.items()) and val['retries'] == 0,
                    'Different study configuration')
            require(re.fullmatch('[0-9a-f]{64}', key['request_hash']), 'Invalid request hash')
            input_sha256.append(key['request_hash'])
            dates.append(val['utc'])
            a, b = map(int, span.split('-'))
            source = docs[version]
            fragment = {k:source[k] for k in ['T000'] + list(source)[a:b+1]}
            row = dict(val, id=version, window=n, text_hash=key['text_hash'], source=fragment)
            audit = diagnose(val['raw'], fragment)
            diag.append(audit['reason'])
            details[pattern(val['raw'], audit)] += 1
            rows.append(row)
            by_doc[version].append(row)
        for version, part in by_doc.items():
            doc = consolidate(part)
            episodes[version] = event_metadata(doc, docs[version])
        summary = json.loads((directory/(name+'.json')).read_text())
        saved = ledger.transfer(name)
        require(clean(mid, arm, summary, rows) == saved, 'GitHub mismatch '+name)
        require([x['version'] for x in saved['rows']] == [x['id'] for x in rows],
                'Unexpected order')
        common = ('hardware','device_bytes','versions','seed','limit','precision','batch_size',
                  'greedy','examples','program','template','snapshot','prompt_hash','format_hash')
        meta = {k:rows[0]['identity'][k] for k in common}
        require(all(all(r['identity'][k] == v for k,v in meta.items()) for r in rows),
                'Hardware or config drift')
        result['attempts'] += len(rows)
        result['conditions'][name] = dict(meta=meta, first_end_utc=min(dates), last_end_utc=max(dates),
             request_hashes=input_sha256, reasons=diag, first_issue=dict(details),
             citations=summary['citations'], episodes=episodes)
    require(result['attempts'] == 174, 'Incomplete campaign')
    return result


def publish(private, ledger):
    report = replay(private, ledger)
    name = 'audit_a100'
    previous = ledger.transfer(name)
    if previous is None:
        ledger.transfer(name, report)
    require(ledger.transfer(name) == report, 'Recheck the audit in GitHub')
    print('Auditoría verificada en GitHub', report['attempts'], 'intentos, sin reintentos')
    return report
