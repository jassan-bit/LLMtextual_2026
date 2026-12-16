from src.financial_corpus.panel import *
def statistics(x):
    a=np.asarray(x)
    if a.ndim!=2 or a.shape[1]!=5 or not np.isin(a,[-1,0,1,2,3]).all():raise ValueError('invalid')
    counts=np.stack([(a==g).sum(0) for g in range(-1,4)])
    p=counts.sum(1)/a.size
    h=-(p[p>0]*np.log2(p[p>0])).sum()
    return counts,dict(entropy_bits=h,normalized=h/np.log2(5),HHI=p@p,coverage=1-p[0])
def aggregate(folder):
    k=(folder/'A.key').read_bytes()
    packet=recover(k,folder/'A.enc')
    if resume(folder,k,'A',packet)!=(7,None):raise ValueError('open')
    results={}
    for path in sorted(folder.glob('A-*.enc')):
        item=recover(k,path);results[item['id']]=item['answer']
    counts,stats=statistics([[results[d['id']][i][0] for i in DIM] for d in packet])
    save(pd.DataFrame(counts,columns=DIM).assign(grade=range(-1,4)),OUT/'support.csv')
    ids=sorted(set(re.findall(r'news(3[0-9]{2})',packet[-1]['body'])))
    js(OUT/'pilot.json',dict(**stats,reference_links=len(ids),within_block=sum(328<=int(i)<=333 for i in ids)))
if __name__=='__main__':aggregate(Path(sys.argv[1]))
