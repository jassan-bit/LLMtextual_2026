"""Run from the repository root. Never export per-document test metadata."""
from src.common import *
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse.csgraph import connected_components
from scipy.stats import norm as gaussian,binom
from itertools import product
D=RES/'reference_expansion'
D.mkdir(exist_ok=True)
terms=[r'price|volatility|valuation|decline|liquidation',r'debt|insolven|bankrupt|creditor|default on|repayment',r'liquidity|withdrawal|slippage|depth|capacity',r'lawsuit|court|regulat|indict|settlement|sanction',r'uncertain|unknown|unresolved|pending|contingent']
def screen(c):
    c=c.copy()
    c['ym']=c.dia_publicacion_reportado.str[:7]
    c['body']=c.cuerpo_completo_verificado.eq(1)&c.uso_texto.eq('texto_academico')&c.texto_entregado.str.strip().ne('')
    c['dated']=c.publicado_en_utc.ne('')
    c['timed']=c.corte_minimo_por_disponibilidad_utc.ne('')
    c['btc']=c.titular.str.contains(r'(?i)\b(?:bitcoin|btc|xbt)\b')
    c['other']=c.titular.str.contains(r'(?i)\b(?:eth|ethereum|ether|solana|xrp|dogecoin|litecoin|usdt|cardano|bnb|usdc)\b')
    c['headline_only']=~c.body
    c['fragment_field']=c.tipo_texto_en_fuente.isin(['descripcion','resumen'])
    c['mixed_field']=c.tipo_texto_en_fuente.str.contains('extracto')
    for k,r in zip(DIM,terms):
        c[k]=c.body & c.idioma.eq('en') & c.texto_entregado.str.contains(r'(?i)\b(?:'+r+')')
    c['hit']=c[DIM].any(axis=1)
    return c
def families(x):
    a=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=2,sublinear_tf=True).fit_transform(x.texto_entregado.map(norm))
    sim=(a@a.T).toarray()
    return connected_components(sim>=.85,directed=False)[1]
def sample(pool,n,seed=1701):
    # strata predetermined before sampling, no labels
    parts=[]
    for j,(k,g) in enumerate(pool.groupby('stratum',sort=True)):
        size=n[k]
        if not 0<size<=len(g):raise ValueError('insufficient frame')
        parts.append(g.sort_values('id_version').sample(size,random_state=seed+j).assign(pi=size/len(g)))
    return pd.concat(parts)
def guard(x):
    for k in ['id_noticia','id_version','canonical','cluster','event']:
        if x[k].isna().any() or x[k].eq('').any() or x.groupby(k).arm.nunique().max()>1:raise ValueError(k)
    if x.id_noticia.duplicated().any():raise ValueError('duplicate')
    periods=x.groupby('arm').date.agg(['min','max'])
    if any(periods['max'].iloc[:-1].values>=periods['min'].iloc[1:].values):raise ValueError('time')
def audit(path):
    assert digest(path)=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
    c=screen(read(path))
    cols=['body','dated','timed','headline_only','fragment_field','mixed_field','btc','other']
    for group in ['ym','fuente_id','ym fuente_id']:
        g=c.groupby(group.split())
        save(g[cols].sum().assign(versions=g.size(),stories=g.id_noticia.nunique()).reset_index(),D/(group.replace(' ','_')+'.csv'))
    x=c[c.body & c.idioma.eq('en')].sort_values(['primera_disponibilidad_verificada_utc','id_version']).drop_duplicates('id_noticia').copy()
    x['canonical']=x.texto_entregado.map(lambda s:sha256(norm(s).encode()).hexdigest())
    x['cluster']=families(x)
    lineage=read(SPL/'lineage.csv')
    x['stage']=x.id_version.map(lineage.set_index('id_version').stage).fillna('archive')
    save(x.groupby('fuente_id')[DIM+['hit']].sum().assign(n=x.groupby('fuente_id').size()).reset_index(),D/'screen.csv')
    js(D/'audit.json',dict(versions=len(c),stories=c.id_noticia.nunique(),hashes=c.sha256_version_textual.nunique(),**c[cols].sum().to_dict(),english_unique=len(x),normalized=x.canonical.nunique(),clusters=x.cluster.nunique(),timed_unique=x.timed.sum(),stages=x.stage.value_counts().to_dict(),hits=x.hit.sum(),both=(c.btc&c.other).sum(),median_words=x.texto_entregado.str.split().str.len().median()))
    return x
def power():
    # One discordance per independent family. Exact two-sided sign test.
    rng=np.random.default_rng(SEED);out=[]
    for n,d,delta,k in product([100,150,200,250,300,400,500,600,700,800,900,1000],[.2,.4],[.05,.1,.15],[1,45]):
        m=rng.binomial(n,d,20000)
        w=rng.binomial(m,(d+delta)/(2*d))
        p=2*binom.cdf(np.minimum(w,m-w),m,.5)
        out.append([n,d,delta,k,(p<=.05/k).mean(),gaussian.ppf(.975)*.5/np.sqrt(n)])
    save(pd.DataFrame(out,columns=['families','discordance','gain','tests','power','halfwidth']),D/'power.csv')
if __name__=='__main__':
    audit(Path(sys.argv[1]));power()
