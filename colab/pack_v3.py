"""Build the current V3.1 kit locally only. No weights, predictions or forms."""
import csv
import io
from pathlib import Path
from pack_session import NAMES, pack, root

ITEMS=NAMES+['src/structured_session.py','src/structured_v2.py','src/structured_v3.py',
             'src/v3_session.py','src/v3_custody.py','tests/test_v3_release.py','tests/test_v3_github.py','tests/test_v3_engine.py','protocol/demo.document.json',
             'protocol/demo.response.json','protocol/route63/structured_v2.json',
             'protocol/route63/structured_v3.json']


def build(path):
    files={name:(root/name).read_bytes() for name in ITEMS}
    spans='results/tables/segments.csv'
    with (root/spans).open(encoding='utf-8-sig') as f:
        rd=csv.DictReader(f)
        buffer=io.StringIO()
        wr=csv.DictWriter(buffer, fieldnames=rd.fieldnames,lineterminator='\n')
        wr.writeheader()
        wr.writerows(row for row in rd if row['particion']=='validation')
    files[spans]=buffer.getvalue().encode()
    return pack(Path(path),files)


if __name__=='__main__':
    import sys
    print(build(sys.argv[1]))

