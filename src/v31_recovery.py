"""Authenticated, read-only evaluation of an immutable GitHub archive.

Run in a trusted ephemeral process with user-supplied credentials via stdin.
Only an aggregate report is written. There is no path to the generation function.
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys

from .v3_custody import GitHubVault, MEMBERS, INDEX, slot_id, digest, check
from .v31_evaluation import analyze
from .v31_preflight import panel, paired, ROOT
from colab.verificar_indice_v31 import BLOB


class ReadOnly(GitHubVault):
    """Read and authenticate every member by SHA at a single commit."""
    def _call(self,method,*args,**kwargs):
        check(method=='GET','Read only')
        return super()._call(method,*args,**kwargs)

    def close_snapshot(self,commit):
        check(re.fullmatch('[0-9a-f]{40}',commit) and self._head()==commit,'Archive changed')
        inventory=super().inventory()
        check(set(inventory)==set(MEMBERS) and self._known[INDEX]==BLOB,'Missing or replaced index')
        check(self._head()==commit,'Archive moved during listing')
        self.commit=commit
        # Four workers only read and authenticate. There are no writes or inference calls.
        def fetch(name):
            return name,self._read(name,commit,self._known[name])
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.snap=dict(pool.map(fetch,MEMBERS))
        check(self._head()==commit,'Archive changed during read')
        return digest(self.snap[INDEX])

    def inventory(self):
        return {name:slot_id(name) for name in self.snap}

    def get(self,name,fid):
        check(slot_id(name)==fid,'Unexpected member')
        return self.snap[name]


def evaluate(args):
    folder=Path(args['folder']).resolve()
    out=Path(args['out']).resolve()
    check(not out.is_relative_to(ROOT) and not out.exists(),'New temporary output required')
    docs,refs,*_=panel(folder)
    check(paired(folder,docs,refs)==dict(pairs=85,matches=84),'Reading mismatch')
    store=ReadOnly(args.pop('token'),args.pop('key'))
    registry=store.close_snapshot(args['commit'])
    report=analyze(store,registry,folder)
    report['archive']=dict(commit=store.commit,members=len(store.snap),verified=True)
    body=json.dumps(report,ensure_ascii=False,allow_nan=False,sort_keys=True,indent=1)+'\n'
    if any(k in body for k in ('"sentence_ids"', '"justification"', '"raw"', '"token_ids"', '"payload"',
             '"token"', '"request_hash"', '"quotes"', '"key"', '"text_hash"', '"version_id"')):
        raise ValueError('Unexpected field in public report')
    with out.open('x',encoding='utf-8') as f:
        f.write(body)
    return report


if __name__=='__main__':
    # Error output contains stage coordinates only, never text, input records or configuration.
    import traceback
    try:
        data=evaluate(json.load(sys.stdin))
        print(json.dumps(dict(verified=data['archive']['members'],models=len(data['models']))))
    except Exception as exc:
        tr=traceback.extract_tb(exc.__traceback__)
        print(json.dumps(dict(error=type(exc).__name__,lines=[(Path(t.filename).name,t.lineno) for t in tr[-6:]])))
        sys.exit(1)
