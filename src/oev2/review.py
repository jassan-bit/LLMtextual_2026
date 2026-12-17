"""Offline event review. No grades accepted."""
import pandas as pd,sys,json
from pathlib import Path
def review(folder):
    if folder.resolve()==Path.cwd() or Path.cwd() in folder.resolve().parents:raise ValueError('private workspace required')
    r=pd.read_csv(folder/'groups2.csv').fillna('')
    d=pd.read_csv(folder/'review2.csv').fillna('')
    log=folder/'human_links.jsonl'
    done={json.loads(t)['cluster'] for t in log.read_text().splitlines()} if log.exists() else set()
    for row in r[r['flags']!=''].itertuples():
        if row.cluster in done:continue
        print('Grupo',row.cluster,row.flags,'Revisar también',row.related)
        related=[int(i) for i in str(row.related).split('|') if i]
        sample=d[d.cluster.isin([row.cluster,*related])&d.screen]
        print(sample[['cluster','subgroup','uid','day','title','dossier','url']].to_string(index=False))
        while True:
            cmd=input('ID para leer · unir / separar / excluir / pendiente / salir > ').strip()
            if cmd=='salir':return
            if cmd in set(sample.uid):
                doc=json.loads((folder/(cmd+'.segments.json')).read_text())
                for k,v in doc.items():print(k,v)
            elif cmd in ['unir','separar','excluir','pendiente']:
                why=input('Registre los ID afectados, los eventos y el motivo > ').strip()
                if not why:continue
                with log.open('a') as f:f.write(json.dumps(dict(cluster=row.cluster,decision=cmd,note=why))+'\n')
                break
def sensitivity(gold,choices):
    if not gold or set(gold)!=set(choices):raise ValueError('missing full reviews')
    total=sum(len(set(v)) for v in gold.values())
    if not total:raise ValueError('no gold evidence')
    return sum(len(set(v)&set(choices[k])) for k,v in gold.items())/total
if __name__=='__main__':review(Path(sys.argv[1]))
