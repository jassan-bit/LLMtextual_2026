"""Offline native chat measurements. No generation or transmission of documents."""
from .common import *
from extraction import prompt
from transformers import AutoTokenizer
from functools import lru_cache
import os
os.environ['TOKENIZERS_PARALLELISM']='false'
reserve=1024
# Published limits for gated families, effective default configuration for downloaded files.
gated={'B2':131072,'B3':8192,'M3':131072,'M5':8192,'M6':131072}
def load_tokenizers():
    models=read(PRO/'models.csv')
    enc={};meta=[]
    for m in models.itertuples():
        mid=m.id; d=ROOT/'tokcache'/mid
        info=json.loads((d/'meta.json').read_bytes())
        param=info['safetensors']['total']
        cfg=json.loads((d/'config.json').read_bytes()) if (d/'config.json').exists() else {}
        W=gated[mid] if mid in gated else cfg['max_position_embeddings']
        r=dict(id=mid,modelo=m.model_id,revision=info["sha"],acceso='restringido' if info.get('gated') else 'abierto',
               licencia=info['cardData']['license'],parametros=param,GB_16=param*2/1e9,precision=cfg.get('torch_dtype','ND'),
               arquitectura=cfg.get('architectures',[info.get('config',{}).get('model_type','ND')])[0],
               contexto=W,entrada_con_reserva=W-reserve,salida_independiente=8192 if mid in ['B1','M1'] else 'ND',
               tokenizador='ND',sha256_json='',sha256_config='',sha256_plantilla='',ficha=m.model_card)
        if (d/'tokenizer.json').exists():
            t=AutoTokenizer.from_pretrained(str(d),local_files_only=True,trust_remote_code=False)
            r.update(tokenizador=type(t).__name__,sha256_json=digest(d/'tokenizer.json'),sha256_config=digest(d/'tokenizer_config.json'),
                sha256_plantilla=sha256(t.chat_template.encode()).hexdigest())
            enc[mid]=t
        meta.append(r)
    return enc,pd.DataFrame(meta)
def chat(mid,t,content):
    msgs=[dict(role='user',content=content)]
    if mid=='M10':
        # Avoid the default clock-dependent system prompt, including future date.
        msgs.insert(0,dict(role='system',content='Use only the supplied document.'))
    return t.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True)
def run():
    enc,meta=load_tokenizers()
    manifest=PRO/'tokenizers.csv'
    if manifest.exists():
        prior=read(manifest).set_index('id')
        for r in meta.itertuples():
            for col in ['revision','sha256_json','sha256_config','sha256_plantilla']:
                if prior.at[r.id,col] and prior.at[r.id,col]!=getattr(r,col):raise ValueError((r.id,col))
    save(meta,manifest)
    windows=meta.set_index('id').contexto.to_dict()
    c,_=data();dev=development(c).query("fuente_id=='OP' and idioma=='en'")
    rows=[]; measures=[];summary=[]
    demo=(PRO/'demo.response.json').read_text()
    for mid,t in enc.items():
        bare=prompt({'T000':'BTC'})
        rows0=len(rows)
        for v in dev.itertuples():
            doc=numbered(v.titular,v.texto_entregado)
            rendered=chat(mid,t,prompt(doc))
            ids=t(rendered,add_special_tokens=False,return_offsets_mapping=True,verbose=False)
            n=len(ids.input_ids); limit=windows[mid]-reserve
            first_lost=ids.offset_mapping[limit][0] if n>limit else -1
            pos=re.findall(r'"(S\d{3,})":',rendered[:first_lost]) if first_lost>=0 else []
            rows.append(dict(id=mid,version=v.id_version,particion=v.stage,tokens=n,exceso=max(0,n-limit),
             cerca_de=pos[-1] if pos else '',hash_solicitud=sha256(rendered.encode()).hexdigest()))
        values=pd.DataFrame(rows[rows0:])
        summary.append(dict(id=mid,ventana=windows[mid],reserva=reserve,
          minimo_con_BTC=len(t.encode(chat(mid,t,bare),add_special_tokens=False)),
          extra_chat=len(t.encode(chat(mid,t,bare),add_special_tokens=False))-len(t.encode(bare,add_special_tokens=False)),
          salida_demo=len(t.encode(demo.strip(),add_special_tokens=False)),**stats(values.tokens),
          exceden=int(values.exceso.gt(0).sum()),porcentaje=100*values.exceso.gt(0).mean(),tokens_exceso=int(values.exceso.sum())))
        print(mid,summary[-1]['exceden'],summary[-1]['p95'],flush=True)
    save(rows,TAB/'token_counts.csv')
    save(summary,TAB/'token_summary.csv')
    # Only documents exceeding a budget need segmentation. Start with the narrowest
    # context. Verify the identical span against EVERY accessible native template.
    ids=pd.DataFrame(rows).query('exceso>0').version.unique()
    for v in dev.itertuples():
        doc=numbered(v.titular,v.texto_entregado)
        keys=list(doc)[1:]; n=len(keys); spans=[]
        if v.id_version not in ids:spans=[(0,n)]
        else:
            @lru_cache(maxsize=128)
            def fits(i,j,mid):
                request=prompt({k:doc[k] for k in ['T000']+keys[i:j]})
                ids0=enc[mid].encode(chat(mid,enc[mid],request),add_special_tokens=False,verbose=False)
                return len(ids0)+reserve<=windows[mid]
            i=0
            while i<n:
                j=n
                for mid in sorted(enc,key=lambda k:windows[k]):
                    if fits(i,j,mid):continue
                    a,b=i,j
                    while a+1<b:
                        k=(a+b)//2
                        if fits(i,k,mid):a=k
                        else:b=k
                    j=a
                if j<=i or not all(fits(i,j,mid) for mid in enc):raise ValueError(v.id_version)
                spans.append((i,j))
                if j==n:break
                i=j-1 if j-i>1 else j
        assert {k for a,b in spans for k in range(a,b)}==set(range(n))
        measures.append(dict(version=v.id_version,particion=v.stage,oraciones=n,ventanas=len(spans),
                  rangos=' '.join(f'{a+1}-{b}' for a,b in spans)))
    save(measures,TAB/'segments.csv')
    # Validate loss of single-sentence anchors and adjacent pairs on validation.
    checks=[]
    for v in dev.query("stage=='validation'").itertuples():
        doc=numbered(v.titular,v.texto_entregado); keys=list(doc)[1:]; n=len(keys)
        slim=min(enc,key=lambda m:windows[m]); t=enc[slim]
        def ok(K):
            return len(t.encode(chat(slim,t,prompt({k:doc[k] for k in ['T000']+K})),add_special_tokens=False,verbose=False))+reserve<=windows[slim]
        for rule in ['inicio','final','extremos']:
            def subset(k):
                if rule=='inicio':return keys[:k]
                if rule=='final':return keys[n-k:]
                return keys[:(k+1)//2]+keys[n-k//2:]
            lo,hi=0,n+1
            while lo+1<hi:
                mid=(lo+hi)//2
                if ok(subset(mid)):lo=mid
                else:hi=mid
            checks.append([v.id_version,rule,n,lo])
    save(pd.DataFrame(checks,columns=['version','metodo','oraciones','conservadas']),TAB/'truncation.csv')
if __name__=='__main__':run()

