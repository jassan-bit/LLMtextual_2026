from evaluate import *
from methods import grouped,frontier
def build():
    a=pd.read_csv(R/'e21/membership.csv').query("panel=='FULL'").reset_index(drop=True)
    a.day=pd.to_datetime(a.day)
    g=a.cluster.to_numpy()
    r=[]
    def log(kind,i,tr,te):
        b=a.loc[tr];c=a.loc[te]
        assert len(b) and len(c) and not set(b.cluster)&set(c.cluster)
        if kind=='forward':assert b.day.max()<c.day.min()
        r.append(dict(scheme=kind,fold=i,train_docs=len(b),test_docs=len(c),excluded=len(a)-len(b)-len(c),
            train_groups=b.cluster.nunique(),test_groups=c.cluster.nunique(),overlap=0))
    for k in [None,5]:
        for i,(tr,te) in enumerate(grouped(g,k=k),1):log('LOGO' if k is None else 'Group5',str(i),tr,te)
    for source in sorted(a.source.unique()):
        take=a.source==source
        log('source',source,~a.cluster.isin(a.cluster[take]),take)
    dates=np.array_split(sorted(a.day.unique()),5)
    for i,chunk in enumerate(dates[1:],1):
        te=a.day.isin(chunk)
        log('forward',str(i),(a.day<min(chunk))&~a.cluster.isin(a.cluster[te]),te)
    save('splits',r)
    m=pd.read_csv(T/'metrics.csv')
    m['pareto_binary']=frontier(m[['FPR','FNR']])
    save('pareto',m[['system','FPR','FNR','pareto_binary']])
    print(pd.DataFrame(r).tail(9).to_string(index=False))
if __name__=='__main__':build()
