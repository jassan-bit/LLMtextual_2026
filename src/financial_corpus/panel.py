from src.reference_expansion.reader import *
from sklearn.feature_extraction.text import TfidfVectorizer
from datasketch import MinHash
from itertools import combinations
from datetime import datetime,timezone
from scipy.sparse.csgraph import connected_components
OUT=RES/'financial_corpus'
SEED=1701
def groups(text):
    normalized=[norm(s) for s in text]
    z=TfidfVectorizer(ngram_range=(1,2),stop_words='english',sublinear_tf=True).fit_transform(normalized)
    cos=(z@z.T).toarray()
    sketches=[]
    for s in normalized:
        w=s.split()
        h=MinHash(num_perm=128,seed=SEED)
        h.update_batch([' '.join(w[j:j+3]).encode() for j in range(max(1,len(w)-2))])
        sketches.append(h.hashvalues)
    mh=np.array(sketches)
    links=(cos>=.85)
    for i in range(len(text)):
        links[i]|=(mh[i]==mh).mean(axis=1)>=.8
    return connected_components(links,directed=False)[1]
def check_eligibility(x):
    return x[['body','permission','btc','date','source','version','primary','relevant']].all(axis=1)
def build(src):
    assert digest(src)=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
    x=read(src)
    x=x[(x.idioma=='en')&x.dia_publicacion_reportado.between('2015-01-01','2024-12-31')].sort_values(['dia_publicacion_reportado','id_version'])
    doj=x[x.fuente_id=='DOJ'].drop_duplicates('id_noticia').reset_index(drop=True)
    assert len(doj)==24
    # Editorial case mapping, bound to the hashed input and stable order.
    doj['event']='helix ilg helix helix payza santa coinucopia freeman hooper farace weymouth freeman fog fog goklu sun ver ver austin council fog fog lancaster austin'.split()
    doj['relevant']=~doj.event.isin(['ilg','hooper','farace'])
    doj['stratum']=doj.event.map({'weymouth':'C','council':'M','sun':'G','austin':'G','helix':'G'}).fillna('R')
    a=x[(x.fuente_id=='CDA')&x.url_original.str.startswith('https://')&x.titular.str.contains(r'(?i)\b(?:bitcoin|btc)\b',regex=True)].drop_duplicates('id_noticia').drop_duplicates('url_original').copy()
    a['titlekey']=a.titular.map(norm)
    a=a.drop_duplicates('titlekey')
    a['stratum']='G'
    for k,r in zip('MCLRU',['price|fall|rally|steady|stable|unchanged|liquidation','repay|bankrupt|creditor|default|insolven','liquidity|withdraw|order book|spread|slippage','sec |regulat|court|lawsuit|approval','uncertain|outlook|pending|federal reserve|inflation']):
        a.loc[a.titlekey.str.contains(r),'stratum']=k
    a=pd.concat([g.sample(min(60,len(g)),random_state=SEED) for _,g in a.groupby('stratum')])
    c=pd.concat([doj,a],ignore_index=True)
    assert c.id_noticia.is_unique
    c['canonical']=c.texto_entregado.where(c.fuente_id=='DOJ',c.titular).map(lambda s:sha256(norm(s).encode()).hexdigest())
    c['cluster']=groups(c.titular)
    c.loc[:23,'cluster']=groups(doj.texto_entregado)+10000
    c['primary']=~(c.event.fillna(c.id_noticia).duplicated()|c.cluster.duplicated()|c.canonical.duplicated())
    c['body']=c.cuerpo_completo_verificado.eq(1)&c.texto_entregado.str.strip().ne('')
    c['permission']=c.uso_texto.eq('texto_academico')
    c['btc']=c.texto_entregado.str.contains(r'(?i)\b(?:bitcoin[s]?|btc)\b')
    c['source']=c.url_original.str.startswith('https://www.justice.gov/')
    c['version']=c.sha256_version_textual.str.len().eq(64)
    c['date']=pd.to_datetime(c.dia_publicacion_reportado,errors='coerce').notna()
    c['relevant']=c.relevant.eq(True)
    c['ok']=check_eligibility(c)
    c['year']=c.dia_publicacion_reportado.str[:4]
    c['quality']=c[['body','permission','btc','source','version','date','primary','relevant']].sum(axis=1)/8
    c['reason']=np.select([~c.body,~c.primary,~c.relevant,c.ok],['metadata','related','incidental','admitted'],default='other')
    c['document_id']=c.id_version.map(lambda s:sha256(('C2'+s).encode()).hexdigest())
    c['retrospective']=True
    c['family_id']=c.event.fillna('proxy_'+c.cluster.astype(str))
    c['retrieved_utc']=datetime.now(timezone.utc).isoformat()
    c['forecast_allowed']=False
    return c
def select(c):
    parts=[]
    for i,k in enumerate('CMRGLU'):
        g=c[c.ok & c.stratum.eq(k)]
        parts.append(g.sample(min(3 if k=='G' else 8,len(g)),random_state=SEED+i))
    chosen=pd.concat(parts).copy()
    chosen=chosen.iloc[np.random.default_rng(SEED).permutation(len(chosen))].copy()
    assert chosen.event.is_unique and chosen.canonical.is_unique
    chosen['blind']=['D1-%03d'%j for j in range(8,len(chosen)+8)]
    return chosen
def review(x):
    for name,keys in [('funnel',['fuente_id','year','reason']),('topics',['stratum','reason'])]:
        save(x.groupby(keys).size().rename('count').reset_index(),OUT/(name+'.csv'))
    y=select(x)
    save(y.groupby(['year','stratum']).size().rename('count').reset_index(),OUT/'draw.csv')
    print(x.reason.value_counts(),x.cluster.nunique(),x.canonical.nunique(),x.event.nunique(),len(y))
    print(y[['blind','event','stratum']].to_string(index=False))
    print(y.texto_entregado.str.split().str.len().describe())
def make_packet(x,folder):
    y=select(x)
    folder.mkdir(mode=0o700,exist_ok=False)
    for i,role in enumerate('AB'):
        key=secrets.token_bytes(32)
        with os.fdopen(os.open(folder/(role+'.key'),os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600),'wb') as f:f.write(key)
        order=y if i==0 else y.sample(frac=1,random_state=SEED)
        docs=[]
        for r in order.itertuples():
            parts=re.split(r'(?<!U\.S\.)(?<!\b[A-Z]\.)(?<!Mr\.)(?<!Dr\.)(?<=[.?!”])\s+(?=[A-Z“])',r.texto_entregado)
            docs.append(dict(id=r.blind,title=r.titular,day=r.dia_publicacion_reportado,body=r.texto_entregado,sentences={f'S{j:03}':v for j,v in enumerate(parts,1)}))
        seal(key,folder/(role+'.enc'),docs)
        assert recover(key,folder/(role+'.enc'))==docs
        if not i:
            seal(key,folder/'manifest.enc',dict(utc=datetime.now(timezone.utc).isoformat(),data=json.loads(x.drop(columns=['texto_entregado','titular']).to_json(orient='records')),selected=y.document_id.tolist()))
if __name__=='__main__':
    x=build(Path(sys.argv[1]));review(x)
    if len(sys.argv)>2:make_packet(x,Path(sys.argv[2]))
