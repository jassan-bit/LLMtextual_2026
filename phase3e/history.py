"""Reconcile metadata. No reserved narrative, labels or predictions exported."""
from .get import *
from urllib.parse import urljoin,urlparse
import pandas as pd,sys
from collections import Counter
def normurl(u):return re.sub('^www[.]','',urlparse(str(u)).netloc.lower())+urlparse(str(u)).path.lower().replace('/archives/','/').rstrip('/')
def audit(src):
 lock=json.load(open('protocol/c3/lock.json'))
 assert sha(Path(src).read_bytes())==lock['corpus']
 assert sha(Path('protocol/c3/sources.csv').read_bytes())==lock['sources']
 cols='id_version id_noticia idioma dia_publicacion_reportado sha256_version_textual fuente_id url_original cuerpo_completo_verificado id_registro_fuente'.split()
 a=pd.read_csv(src,usecols=cols,dtype=str).fillna('')
 assert len(a)==135940
 a.to_csv(P/'legacy.csv',index=False)
 h=a.query('idioma=="en" and cuerpo_completo_verificado=="1"')
 assert len(h)==539
 c=pd.read_csv('protocol/c3/sources.csv');e=pd.read_csv('results/oev/screen.csv')
 pd.concat([c,e]).to_csv(P/'c3oev.csv',index=False)
 rows=[];b=json.load(open(P/'index/fr'))
 assert len(b['results'])==b['count']
 for x in b['results']:
  if '2015-01-01'<=x['publication_date']<='2026-12-16':rows.append(['FR'+x['document_number'],x['publication_date'],'FR',x['html_url'],x['title']])
 base='https://bitcoinops.org/en/newsletters/'
 for x in BS((P/'index/op').read_bytes(),'html.parser').select('a.post-link[href]'):
  u=urljoin(base,x['href'])
  if re.fullmatch(base+r'20\d\d/\d\d/\d\d/',u) and u[-11:-7]<'2023':
   day=u[-11:-1].replace('/','-');rows.append(['OP'+day,day,'OP',u,x.get_text(' ',strip=True)])
 d=pd.DataFrame(rows,columns=['uid','day','collection','url','title'])
 d.to_csv(P/'reindexed.csv',index=False)
 ref=pd.read_csv('results/feasibility/calendar.csv')
 sm=d.assign(year=d.day.str[:4].astype(int)).groupby(['collection','year']).size().rename('now').reset_index()
 z=ref[['collection','year','retrieved']].merge(sm,how='outer')
 z['delta']=z['now']-z.retrieved;z.to_csv(O/'index_check.csv',index=False)
 print(z[z.delta!=0]);print(h.groupby('fuente_id').size())
 hashes=set(a.sha256_version_textual)
 checks=[]
 for k in ['train','validation','calibration','test2025','test2026']:
  v=pd.read_csv('protocol/splits/'+k+'.csv')
  checks.append([k,len(v),int(v.sha256_version_textual.isin(hashes).sum())])
 pd.DataFrame(checks,columns=['split','metadata','matched']).to_csv(O/'split_check.csv',index=False)
 files=[]
 for name in ['results/feasibility/SHA256SUMS','results/oev2/SHA256SUMS','results/e2/SHA256SUMS','results/e21/SHA256SUMS','phase3d/SHA256SUMS','results/d1-r1/SHA256SUMS','results/d1-r1/phase3/SHA256SUMS-final']:
  for line in Path(name).read_text().splitlines():
   key,path=line.split(None,1);f=Path(path) if not name.startswith('results/d1-r1') else Path(name).parent/path
   files.append([name,str(f),key,'missing' if not f.exists() else 'match' if sha(f.read_bytes())==key else 'different'])
 f=pd.DataFrame(files,columns=['manifest','path','expected','status']);print(pd.crosstab(f.manifest,f.status));f.to_csv(O/'manifests.csv',index=False)
 inv=pd.read_csv('results/phase3d/inventory.csv')
 assert all(sha((P.parent/'phase3d'/(x.id+'.txt')).read_bytes())==x.sha256 for x in inv.dropna(subset=['sha256']).itertuples())
 out=dict(records=len(a),stories=a.id_noticia.nunique(),english_full=len(h),c3=len(c),oev=len(e),historical_comparison_rows=len(c)+len(e)+len(h),reindexed=len(d),distinct_ids=d.uid.nunique(),calendar_match=bool((z.delta==0).all()),exact_ledger_verified=False,latest_independent_restore_verified=False)
 print(out);(O/'history.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':audit(sys.argv[1])
