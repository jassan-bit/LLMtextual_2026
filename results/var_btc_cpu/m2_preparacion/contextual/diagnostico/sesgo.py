"""Contraste de letra y posición con el mismo P3 y las mismas entradas, solo CPU."""
from inicial import *
check(hashlib.sha256(Path('privado.jsonl').read_bytes()).hexdigest()=='7b77be76e4b68a373e07149b00ec4db0009319298bbc728dfd32363dc754a0d1')
old=[json.loads(s) for s in Path('privado.jsonl').read_text().splitlines()]
check(len(old)==16)
def cambiar(texto,modo):
    origen='A = insufficient evidence. B = sufficient evidence.'
    opciones={'BA':'B = insufficient evidence. A = sufficient evidence.',
              'AB_inv':'A = sufficient evidence. B = insufficient evidence.',
              'BA_inv':'B = sufficient evidence. A = insufficient evidence.'}
    check(texto.count(origen)==1)
    return texto.replace(origen,opciones[modo])
def score(prefix):
    ids=compare(native,tok,prefix)
    check(tok.verify(prefix)==len(ids))
    return classify(model,torch.tensor([ids]))
if __name__=='__main__':
    with torch.inference_mode(),open(os.open('mapas.jsonl',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'w') as f:
        for i,r in enumerate(rows):
            check(old[i]['index']==i)
            for k in p.KEYS:
                ref=old[i]['answers'][k]
                check(not ref['cited'])
                msg,_=prompt(tok,{'S001':r['title']},r['publish_date'],k,EMPTY_IDS)
                res={'AB':ref['original']}
                for modo in ['BA','AB_inv','BA_inv']:
                    res[modo]=score(cambiar(msg,modo))
                f.write(json.dumps([i,k,res],allow_nan=False)+'\n')
                f.flush()
            print(i,flush=True)
