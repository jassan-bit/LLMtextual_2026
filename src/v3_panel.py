"""Derive an engineering screen solely from public frozen model metadata."""
import csv
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT/'protocol'/name).open(encoding='utf-8-sig',newline='') as f:
        return {x['id']:x for x in csv.DictReader(f)}


def screen():
    models=read('models.csv')
    metadata=read('tokenizers.csv')
    ids=[f'M{i}' for i in range(1,11)]
    if {k for k in models if k.startswith('M')} != set(ids):
        raise ValueError('Registry changed')
    for m in ids:
        x=metadata[m]
        name=x['modelo']
        if (name!=models[m]['model_id'] or models[m]['model_card']!='https://huggingface.co/'+name
            or x['ficha']!=models[m]['model_card'] or not re.fullmatch('[a-f0-9]{40}',x['revision'])):
            raise ValueError('Check model identity '+m)
        params=int(x['parametros'])
        yield dict(candidate=m,model=name,card=models[m]['model_card'],proposed_revision=x['revision'],
               family=models[m]['family'],architecture=x['arquitectura'],
               parameters=params,context_registry=int(x['contexto']),
               input_at_2048=int(x['contexto'])-2048,
               tokenizer=x['tokenizador'] if x['tokenizador']!='ND' else 'pending_access',
               tokenizer_sha256=x['sha256_json'],license_tag=x['licencia'],access_registry=x['acceso'],
               bf16_weights_GiB=round(2*params/2**30,3),
               dense_proxy_TFLOP_4096=round(2*params*4096/1e12,3),
               verified_v3_grammar='pending',measured_runtime_s=None,billed_units=None,
               independent_score_S=None)


def write():
    rows=list(screen())
    if len(set(r['model'] for r in rows))!=10:
        raise ValueError('Repeated model')
    with (ROOT/'protocol/route63/candidate_screen.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':write()
