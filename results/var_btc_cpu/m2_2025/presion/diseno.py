"""Cohorte textual. Sin retornos, pronósticos ni etiquetas de VaR."""
from adversa.datos import read,pd,np,re,Path
out=Path('presion')
down=r'bearish|bears?|crash\w*|plung\w*|sell[ -]?offs?|tumbles?|tumbling|slumps?|sinks?|drops?|dropped|dropping|falls?|fell|falling|declines?|downside|losses|outflows?|selling pressure'
up=r'bullish|bulls?|surges?|surging|soars?|rall(?:y|ies|ied|ying)|jumps?|climbs?|climbing|gains?|upside|inflows?|rises?|rising|rose|rebounds?|buying pressure'
alt_down=r'weak\w*|capitulat\w*|panic\w*|fear\w*|dumps?|dumping|slides?|slips?|struggles?|meltdown|downtrend|downturn|pullback|correction|lower|lows?|loses?|suffers?|erases?|liquidations?|retreat\w*|rejected|rejection|breakdown|dips?|dipping|under pressure|bleed\w*'
alt_up=r'accumulat\w*|breakout|reclaim\w*|recover\w*|bounce\w*|strength\w*|higher|highs?|record|skyrocket\w*|optimis\w*|boom\w*|tops?|uptrend|upswing|clears?|outperform\w*|resilien\w*|upward|breaks above|exceeds?|advances?'
def has(x,reg):return x.str.contains(r'\b(?:'+reg+r')\b',regex=True)
def data():
    d=read()
    for key,a,b in [('seed',down,up),('alt',alt_down,alt_up)]:
        p=has(d.s,a);q=has(d.s,b)
        d[key]=p.astype(int)-q.astype(int)
        d[key+'_free']=~(p|q)
    d['train']=d.year.eq(2024)
    d['modal']=has(d.s,r'may|might|could|would|will|expect\w*|forecast\w*|predict\w*|warn\w*|target\w*|risk\w*|possible|potential|if|likely|set to|eyes|poised')
    d['past']=has(d.s,r'falls?|fell|dropped|drops?|jumps?|plunges?|tumbles?|slips?|slides?|rises?|rose|surges?|rallies|soars?|hits?|tops?|breaks?|reclaims?|loses?|gains?|sinks?')&~d.modal
    return d
def sample(d):
    rng=np.random.default_rng(181226)
    ids=[]
    for (y,s),g in d[~d.train&d.seed_free].groupby(['year','media_name']):
        for k,n in [(1,9),(-1,9),(0,8)]:
            ids.extend(rng.choice(g.index[g.alt==k],n,replace=False))
    return rng.permutation(ids)
if __name__=='__main__':
    d=data()
    print(pd.crosstab(d.loc[d.train,'media_name'],d.seed))
    print(pd.crosstab([d.loc[~d.train&d.seed_free,'year'],d.media_name],d.alt))
    print(len(sample(d)))
