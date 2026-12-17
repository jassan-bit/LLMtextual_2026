"""Validate candidate historic reconciliation using positive and negative pairs. No admission."""
from .web import *
from phase3e.frame import bodymap,normurl,normalized
import pandas as pd,sys,itertools
def run(src):
 assert sha(Path(src).read_bytes())==json.load(open('protocol/c3/lock.json'))['corpus']
 m=pd.read_csv(D/'legacy.csv',dtype=str).fillna('')
 keep=m.index[(m.dia_publicacion_reportado.str[:4].between('2015','2024'))&(m.idioma=='en')&(m.cuerpo_completo_verificado=='1')]
 c=pd.read_csv(src,dtype=str,skiprows=lambda i:i!=0 and i-1 not in keep).fillna('')
 assert len(c)==335
 data=bodymap()
 def triple(s):
  w=normalized(s).split();return set(zip(w,w[1:],w[2:]))
 z=[x for x in c.itertuples() if x.fuente_id=='DOJ'];assert len(z)==25
 ctrl=[]
 for i,x in enumerate(z):
  g=triple(x.texto_entregado)
  for j,y in enumerate(z):
   r=data[y.id_registro_fuente][0]
   text=soup(r['body'].encode()).get_text(' ',strip=True)
   g2=triple(text)
   sim=len(g&g2)/len(g|g2)
   day=datetime.datetime.fromtimestamp(int(r['date']),datetime.timezone.utc).date().isoformat()
   fields=(normurl(x.url_original)==normurl(r['url']) and x.id_registro_fuente==r['uuid'] and normalized(x.titular)==normalized(r['title']) and day==x.dia_publicacion_reportado)
   level='A' if fields and sha(text.encode())==sha(x.texto_entregado.encode()) else 'B' if fields and sim>=.9 else 'C' if (fields or sim>=.5) else 'D'
   ctrl.append([i==j,sim,level])
 d=pd.DataFrame(ctrl,columns=['same','jaccard','level'])
 d.groupby(['same','level']).jaccard.agg(['size','min','median','max']).to_csv(O/'controls.csv')
 print(pd.read_csv(O/'controls.csv'))
 # Historical missing versions stay D. All other checks apply to accessible files only.
 assert not ((d.same==False)&d.level.isin(['A','B'])).sum()
 assert len(d)==625
if __name__=='__main__':run(sys.argv[1])
