"""Reconstruye el índice de Gemma a partir de los encabezados originales."""
from pathlib import Path
import json,sys,struct
def build(d):
    idx={};size=0
    for p in sorted(d.glob('model-*-of-00002.safetensors')):
        with p.open('rb') as f:
            header=json.loads(f.read(struct.unpack('<Q',f.read(8))[0]))
            base=f.tell()
        end=0
        for k,v in header.items():
            if k=='__metadata__':continue
            assert k not in idx
            idx[k]=p.name
            a,b=v['data_offsets']
            end=max(end,b);size+=b-a
        assert end+base==p.stat().st_size
    assert size==5228683776 and len(idx)==288
    (d/'model.safetensors.index.json').write_text(json.dumps(dict(metadata=dict(total_size=size),weight_map=idx)))
if __name__=='__main__':build(Path(sys.argv[1]))
