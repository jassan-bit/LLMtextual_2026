"""Create the private validation slice from the registered corpus. No hub or inference calls."""
import csv, io, json, hashlib, zipfile
from pathlib import Path
from .common import PRO, SPL, TAB, read, ROOT
from .route63_colab import load_docs, file_hash

def pack(path,members):
    with zipfile.ZipFile(path,'x') as out:
        for name,body in sorted(members.items()):
            desc=zipfile.ZipInfo(name,date_time=(2026,12,13,0,0,0))
            desc.compress_type=zipfile.ZIP_DEFLATED
            desc.external_attr=0o600 << 16
            out.writestr(desc,body)
    return file_hash(path)

def private_inputs(corpus,directory):
    dest=Path(directory).resolve()
    if dest.is_relative_to(ROOT):raise ValueError('Keep material outside the repository')
    dest.mkdir(exist_ok=True,parents=True)
    refs,docs=load_docs(corpus)
    if len(docs)!=17 or set(docs)!=set(refs.index):raise ValueError('Cohort')
    raw=json.dumps(docs,ensure_ascii=False,sort_keys=False,separators=(',',':')).encode()
    data=dest/'validation_17.json'
    with data.open('xb') as handle:handle.write(raw)
    print('validation_17.json',len(docs),len(raw),hashlib.sha256(raw).hexdigest())
    # Each blind reader sees only the 17 authorized validation versions in assigned order.
    assignment=read(PRO/'annotation/assignment.csv')
    for role in 'AB':
        part=assignment.loc[(assignment.reader_slot==role)&(assignment.stage=='validation')].sort_values('order')
        if len(part)!=17 or set(part.version)!=set(docs):raise ValueError('Blind IDs')
        packet=''.join(json.dumps(dict(id=r.packet,document=docs[r.version]),ensure_ascii=False)+'\n' for r in part.itertuples())
        form=read(PRO/('annotation/reader_'+role+'.csv'))
        form=form.loc[form.packet.isin(part.packet)]
        if len(form)!=85:raise ValueError('Dimensions')
        files={'local_packet_'+role+'.jsonl':packet,'reader_'+role+'.csv':form.to_csv(index=False,lineterminator='\n'),
               'lectura.html':(PRO/'annotation/lectura.html').read_bytes(),'rubrica_v2.md':(PRO/'rubrica_v2.md').read_bytes(),
               'episodes.csv':(PRO/'route63/episodes.csv').read_bytes(),
               'LEEME.txt':('Validación E1 · Solo para el lector asignado. Extraiga el ZIP y abra lectura.html localmente. '
                'Cargue local_packet_'+role+'.jsonl en el formulario. Revise los 17 documentos y registre las cinco '
                'dimensiones por versión, incluso NE. Use episodes.csv para detallar cada ocurrencia por separado. '
                'Siga las reglas de rubrica_v2.md. Guarde su avance y devuelva el archivo por el canal privado '
                'acordado. No consulte predicciones ni el formulario del otro lector. Este subconjunto no completa '
                'la ronda de 40 documentos del plan de desarrollo. No publique el paquete ni las citas.')}
        pack(dest/('lectura_validacion_'+role+'.zip'),files)
    ref=read(PRO/'annotation/consensus.csv')
    ref=ref.loc[ref.version.isin(docs)]
    if len(ref)!=85 or ref.consensus.fillna('').ne('').any():raise ValueError('Pending human labels only')
    with (dest/'consenso_validacion.csv').open('x',encoding='utf8',newline='') as f:ref.to_csv(f,index=False)

if __name__=='__main__':
    import sys
    private_inputs(*sys.argv[1:])
