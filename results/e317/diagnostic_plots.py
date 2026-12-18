"""Locked until authentic, independent Qwen margins are available."""
from pipeline import blocked
def render(q,y,costs):
    blocked()
    import matplotlib.pyplot as plt
    from statistics17 import discrimination,search,roc_curve,precision_recall_curve,pareto,np
    z=discrimination(q,y);_,tab=search(q,y,'utility',cost=costs)
    fig,axes=plt.subplots(2,4,figsize=(16,8),layout='constrained')
    a,b,c,d,e,f,g,h=axes.flat
    x,t,_=roc_curve(y,q);a.plot(x,t);a.set(xlabel='FPR',ylabel='TPR')
    p,r,_=precision_recall_curve(y,q);b.plot(r,p);b.set(xlabel='Recall',ylabel='Precision')
    _,_,m,k=np.array(z['reliability']).T;c.plot(m,k,'o-');c.plot([0,1],[0,1],'--');c.set(xlabel='Score',ylabel='Observed rate')
    for k in [0,1]:d.hist(np.asarray(q)[np.asarray(y)==k],alpha=.45,label=str(k))
    d.legend();d.set_xlabel('Score')
    for axis,keys in [(e,['sensitivity','specificity']),(f,['BA','F1','MCC'])]:
        for k in keys:axis.plot([v['tau'] for v in tab],[v[k] for v in tab],label=k)
        axis.legend();axis.set_xlabel('Threshold')
    g.plot([v['tau'] for v in tab],[-v['utility'] for v in tab]);g.set(xlabel='Threshold',ylabel='Total cost')
    u=pareto(tab);h.scatter([v['FPR'] for v in u],[v['FNR'] for v in u]);h.set(xlabel='FPR',ylabel='FNR')
    return fig
