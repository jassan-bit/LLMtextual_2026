from presion.diseno import data,sample,pd,np,Path,re
from adversa.muestra import sample as anterior
import hashlib
out=Path('presion_validacion')
def cohort():
    for file,h in [('diseno','76a610fbf7fa2179939466b0d3fef3792e7de6013555677933b1b37a56414abb'),('piloto','f09e0db7a8fc4804e2c8e8048c04988ffeb6d22b7ade5120e0cf01ca16c6aeca')]:
        assert hashlib.sha256(Path('presion/'+file+'.py').read_bytes()).hexdigest()==h
    d=data()
    blocked=set(sample(d))|set(anterior(d))
    g=d[~d.train&~d.index.isin(blocked)]
    rng=np.random.default_rng(20261219)
    main=[];more=[]
    for _,a in g.groupby(['year','media_name']):
        main.extend(rng.choice(a.index,40,replace=False))
    for _,a in g[~g.index.isin(main)&g.seed_free&g.modal].groupby(['year','media_name']):
        more.extend(rng.choice(a.index,20,replace=False))
    ids=rng.permutation(main+more)
    assert len(set(ids))==300 and not blocked.intersection(ids)
    return d,ids,np.isin(ids,main)
if __name__=='__main__':
    d,k,m=cohort()
    for i,x in enumerate(k):print(i,d.title[x])
