"""Additional plots only for genuine authorized held-out score vectors."""
from pipeline import blocked
def score_figures(q,y,costs):
    blocked()
    from statistics17 import discrimination,search,roc_curve,precision_recall_curve,np
    from matplotlib import pyplot as plt
    z=discrimination(q,y);_,tab=search(q,y,'utility',cost=costs)
    fig,axes=plt.subplots(2,3,figsize=(14,8),layout='constrained')
    a,b,c,d,e,f=axes.flat
    x,t,_=roc_curve(y,q);a.plot(x,t);a.set(xlabel='FPR',ylabel='TPR')
    p,r,_=precision_recall_curve(y,q);b.plot(r,p);b.set(xlabel='Recall',ylabel='Precision')
    _,_,m,h=np.array(z['reliability']).T;c.plot(m,h,'o-');c.plot([0,1],[0,1],'--');c.set(xlabel='Score',ylabel='Observed rate')
    for k in [0,1]:d.hist(np.asarray(q)[np.asarray(y)==k],alpha=.45,label=str(k))
    d.legend();d.set_xlabel('Score')
    for k in ['sensitivity','specificity','BA']:e.plot([v['tau'] for v in tab],[v[k] for v in tab],label=k)
    e.legend();e.set_xlabel('Threshold')
    f.plot([v['tau'] for v in tab],[-v['utility'] for v in tab]);f.set(xlabel='Threshold',ylabel='Total cost')
    return fig
