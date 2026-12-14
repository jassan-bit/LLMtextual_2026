"""Reproducible, allowlisted Colab package. No checkpoint, forms or source text."""
from pathlib import Path
from pack_session import NAMES, root, pack
import csv
import io

EXTRA = ('src/structured_v2.py', 'src/structured_session.py',
         'protocol/route63/structured_v2.json', 'protocol/demo.response.json',
         'protocol/demo.document.json', 'tests/test_structured_v2.py',
         'tests/test_structured_session.py', 'tests/test_structured_transformers.py')


def build(path):
    files = {n:(root/n).read_bytes() for n in (*NAMES, *EXTRA)}
    spans = 'results/tables/segments.csv'
    with (root/spans).open(encoding='utf-8-sig') as f:
        rd = csv.DictReader(f)
        buf = io.StringIO()
        wr = csv.DictWriter(buf, fieldnames=rd.fieldnames, lineterminator='\n')
        wr.writeheader()
        wr.writerows(row for row in rd if row['particion']=='validation')
    files[spans] = buf.getvalue().encode()
    return pack(path, files)


if __name__=='__main__':
    import sys
    print(build(Path(sys.argv[1])))
