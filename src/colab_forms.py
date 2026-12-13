"""Private A/B forms for the 17 validation documents. No network calls or inferences."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from .common import PRO, ROOT, read
from .colab_session import data


def build(folder, name='Formulario'):
    folder = Path(folder).resolve()
    if folder.is_relative_to(ROOT):
        raise ValueError('Use a private folder outside Git')
    _, docs = data(folder)
    labels = {d: {} for d in 'MCLRU'}
    for d, g, desc in re.findall(r'^\| ([MCLRU])([0-3]|-NE) \| (.*?) \|$',
                                 (PRO/'rubrica_v2.md').read_text(), re.M):
        labels[d][g.lstrip('-')] = desc
    if any(len(v) != 5 for v in labels.values()):
        raise ValueError('Check rubric')
    layout = (PRO/'annotation/validacion.html').read_text()
    for role in 'AB':
        with zipfile.ZipFile(folder/f'lectura_validacion_{role}.zip') as z:
            raw = z.read(f'local_packet_{role}.jsonl')
        items = [json.loads(line) for line in raw.splitlines()]
        table = read(PRO/'annotation/assignment.csv')
        sample = table.loc[(table.reader_slot==role)&(table.stage=='validation')].sort_values('order')
        expected = [{'id':r.packet, 'document':docs[r.version]} for r in sample.itertuples()]
        if len(items) != 17 or items != expected:
            raise ValueError('Wrong packet')
        obj = dict(role=role, items=expected, guide=labels, signature=hashlib.sha256(raw).hexdigest())
        js = json.dumps(obj, ensure_ascii=True, separators=(',',':')).replace('<',r'\u003c')
        rendered = layout.replace('@@ROLE@@',role).replace('/*PACKET*/null',js)
        path = folder/f'{name}_{role}.html'
        with path.open('x',encoding='utf8') as f:
            f.write(rendered)


if __name__ == '__main__':
    build(*sys.argv[1:])
