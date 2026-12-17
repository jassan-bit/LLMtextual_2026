"""Private linkage audit. No experimental label input."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,sys,re,networkx as nx
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from sklearn.feature_extraction.text import TfidfVectorizer
from src.feasibility.extract import TOPICS,cluster
OUT=Path('results/oev2')
def retrieve(doc,share=.2):
    if not 0<share<=1:raise ValueError('share')
    scored=[]
    for i,(key,t) in enumerate(doc.items()):
        score=sum(bool(re.search(p,t,re.I)) for p in TOPICS.values())
        score+=bool(re.search(r'\b(bitcoin|BTC)\b',t,re.I))
        score+=bool(re.search(r'\d+%|\$\d|stable|unchanged|denied|no loss|despite|recovered',t,re.I))
        scored.append((-score,i))
    keep=sorted(i for _,i in sorted(scored)[:int(np.ceil(len(doc)*share))])
    return [list(doc)[i] for i in keep]
def partition(cos,cut=.85):
    if len(cos)==1:return np.ones(1,int)
    return fcluster(linkage(squareform(np.maximum(0,1-cos),checks=False),method='complete'),1-cut,criterion='distance')
def run(folder):
    if Path.cwd() in folder.resolve().parents or folder.resolve()==Path.cwd():raise ValueError('outside repository')
    d=pd.read_csv(folder/'ledger.csv').fillna('')
    assert len(d)==d.uid.nunique()==977
    docs=[];choices=[]
    for x in d.itertuples():
        assert hashlib.sha256((folder/(x.uid+'.html')).read_bytes()).hexdigest()==x.sha256
        doc=json.loads((folder/(x.uid+'.segments.json')).read_text())
        assert list(doc)==[f'S{i:03}' for i in range(1,len(doc)+1)]
        docs.append(' '.join(doc.values()))
        choices.append(retrieve(doc))
    d['proposed_segments']=list(map('|'.join,choices))
    d['state']=np.select([~d.full,d.prior,~d.screen],['incomplete','prior','weak'],default='pending')
    x=d[d.screen].copy().reset_index()
    texts=[docs[i] for i in x['index']]
    linked,semantic=cluster(texts)
    z=TfidfVectorizer(stop_words='english',ngram_range=(1,2),min_df=2,max_features=55000,sublinear_tf=True).fit_transform(texts)
    sim=(z@z.T).toarray()
    tri=np.triu((linked|(semantic>=.9)),1)
    for field in ['dossier','canonical','translation_group']:
        v=x[field].values
        tri|=np.triu((v[:,None]==v)&(v!=''),1)
    G=nx.from_numpy_array(tri|tri.T)
    report=[];edges=[]
    for c,g in x.groupby('cluster'):
        ix=g.index.to_numpy();mat=sim[np.ix_(ix,ix)]
        parts=partition(mat);h=G.subgraph(ix)
        cross=sorted({int(x.cluster[j]) for i in ix for j in G[i] if x.cluster[j]!=c})
        multi=any(g.title.str.contains('Year.in.Review|Correction',case=False)) or g.loc[g.dossier.ne(''),'dossier'].nunique()>1
        years=g.day.str[:4].nunique()
        flags=[s for s,f in [('cross_link',cross),('chaining',max(parts)>1),('multi_event',multi),('period',years>1),('digest',(g.collection=='OP').any()),('latent',g.event_check.any())] if f]
        report.append(dict(cluster=c,count=len(ix),min_cos=mat.min(),subgroups=max(parts),links=len(cross),cuts=len(list(nx.articulation_points(h))),flags='|'.join(flags),related='|'.join(map(str,cross))))
        for k,i in enumerate(ix):
            a=x.loc[i]
            state='duplicate' if g.canonical.duplicated().loc[i] else 'related' if not a.representative else 'multi_event' if multi else 'review' if flags else 'provisional'
            d.loc[a['index'],'state']=state
            d.loc[a['index'],'subgroup']=str(c)+'-'+str(parts[k])
            d.loc[a['index'],'candidate_events']='|'.join(sorted(a.events.split('|'),key=lambda w:-texts[i].lower().count(w)))
        for i,j in h.edges:edges.append((x.uid[i],x.uid[j],sim[i,j]))
    r=pd.DataFrame(report).sort_values(['count','links'],ascending=False)
    assert len(r)==412
    r.to_csv(folder/'groups2.csv',index=False)
    d.to_csv(folder/'review2.csv',index=False)
    pd.DataFrame(edges,columns=['a','b','cos']).to_csv(folder/'edges2.csv',index=False)
    r.groupby(['count','subgroups']).size().rename('groups').to_csv(OUT/'linkage.csv')
    d.groupby(['collection','state']).size().rename('records').to_csv(OUT/'states.csv')
    result=dict(authenticated=len(d),groups=len(r),flagged=int(r['flags'].ne('').sum()),split=int((r.subgroups>1).sum()),external=int((r.links>0).sum()),bridge=int((r.cuts>0).sum()),largest=int(r.iloc[0]['count']),blocks=int(r.iloc[0].subgroups),largest_cos=float(r.iloc[0].min_cos),edges=G.size(),components=nx.number_connected_components(G),admitted=0)
    # Anonymized illustrative graph, without labels, IDs or attributes.
    largest=x.index[x.cluster==r.iloc[0].cluster].tolist()
    order=np.random.default_rng(371).permutation(largest)
    np.save( folder/'graph2.npy',nx.to_numpy_array(G,nodelist=order))
    print(result)
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
