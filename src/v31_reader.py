"""Emit confusion counts only for an offline Jupyter Book matrix explorer."""
from pathlib import Path
import json
from .v31_tables import MODELS, DIMS, ROOT, get_metric, report


def explore(x):
    obj={}
    for m in MODELS:
        obj[m]={}
        for ver in ('V2','V3.1'):
            obj[m][ver]={}
            for role in 'AB':
                obj[m][ver][role]={}
                for d in ('all',*DIMS):
                    a=get_metric(x['models'][m],ver,role,d)['matrix']
                    assert len(a)==5 and all(len(row)==6 for row in a)
                    assert all(type(n)==int and n>=0 for row in a for n in row)
                    assert sum(map(sum,a))==(85 if d=='all' else 17)
                    obj[m][ver][role][d]=a
    return 'window.v31Matrices='+json.dumps(obj,separators=(',',':'))+';\n'


if __name__=='__main__':
    (ROOT/'jbook/_static/v31matrices.js').write_text(explore(report()),encoding='utf-8')
