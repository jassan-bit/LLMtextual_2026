from estimar import save,out,inputs,Path,pd,np,json,A,loss,checked
from scipy.special import xlogy
from scipy.stats import chi2,binomtest
from regimen.diagnostico import resample
def backtest(y,q,p):
    h=(y<q).astype(int)
    def ll(a,b):
        return xlogy(a,a/(a+b))+xlogy(b,b/(a+b)) if a+b else 0
    k=h.sum()
    uc=2*(ll(k,len(h)-k)-k*np.log(p)-(len(h)-k)*np.log1p(-p))
    n00,n01,n10,n11=np.bincount(2*h[:-1]+h[1:],minlength=4)
    ind=2*(ll(n00,n01)+ll(n10,n11)-ll(n00+n10,n01+n11))
    X=np.column_stack([np.ones(len(h)-4),q[4:]]+[h[4-i:-i]-p for i in range(1,5)])
    e=h[4:]-p
    dq=e@X@np.linalg.lstsq(X,e,rcond=None)[0]/(p*(1-p))
    return [k,chi2.sf(uc,1),chi2.sf(ind,1),chi2.sf(ind+uc,2),chi2.sf(dq,np.linalg.matrix_rank(X)),np.maximum(q-y,0).sum()/max(1,k) if k else np.nan]

def data():
    h,p,_,_=inputs()
    z={k:p[k] for k in ('M1-D','M2-L','M2-Q')}
    key=json.loads((out/'ejecucion.json').read_text())['sha256']
    z.update(dict(np.load(checked(Path('CAViaR_M2_LQ_717.npz').read_bytes(),key),allow_pickle=False)))
    return h,z
def main():
    assert __debug__
    h,z=data()
    samples=dict(total=np.ones(717,bool),desarrollo=h.index<'2026-09-01',transicion=h.index>='2026-09-01',
        anual2025=h.index.year==2025,ene_ago26=(h.index.year==2026)&(h.index.month<=8))
    met=[];comp=[];sub=[]
    prev=pd.read_csv('prev.csv').query("periodo=='total'").set_index(['modelo','alfa'])
    for label,m in samples.items():
        y=h.y.values[m];n=len(y)
        for j,a in enumerate(A):
            L={}
            for k,v in z.items():
                q=v[m,j]
                l=L[k]=loss(y,q,a)
                exc,uc,ind,cc,dq,ex=backtest(y,q,a)
                hit=(y<q).astype(int)
                if len(set(hit[:-1]))<2:ind=cc=np.nan
                if np.linalg.matrix_rank(np.column_stack([np.ones(n-4),q[4:]]+[hit[4-i:-i]-a for i in range(1,5)]))<6:dq=np.nan
                met.append(dict(periodo=label,alfa=a,modelo=k,n=n,QL=l.mean(),excepciones=exc,cobertura=1-exc/n,
                    p_binomial=binomtest(exc,n,a).pvalue,p_UC=uc,p_IND=ind,p_CC=cc,p_DQ=dq,exceso=ex,
                    cruces_brutos=(v[m,1]>v[m,0]).sum(),cruces=(v[m,1]-v[m,0]>1e-8).sum()))
                if label=='total' and k in ('M1-D','M2-L','M2-Q'):
                    row=prev.loc[k,a]
                    np.testing.assert_allclose([l.mean(),exc,uc,ind,cc,dq],[row.QL,row.excepciones,row.p_UC,row.p_IND,row.p_CC,row.p_DQ],atol=1e-10,rtol=0)
            for b in [14,7,28]:
                W=resample(n,b)
                sims={k:W@v for k,v in L.items()}
                for base,cand in [('M2-L','M2-LQ'),('M2-L','LQ_rho_L'),('M2-Q','M2-LQ'),('M1-D','M2-LQ')]:
                    g=100*(1-L[cand].mean()/L[base].mean())
                    lo,hi=np.percentile(100*(1-sims[cand]/sims[base]),[2.5,97.5])
                    comp.append(dict(periodo=label,alfa=a,bloque=b,base=base,candidato=cand,n=n,ganancia=g,inferior=lo,superior=hi))
            if label=='total':
                masks={str(t):h.index.to_period('Q')==t for t in h.index.to_period('Q').unique()}
                masks.update(estres=h.S.values>=.75,resto=h.S.values<.75)
                for tag,ix in masks.items():
                    u,v=L['M2-L'][ix],L['M2-LQ'][ix]
                    sub.append(dict(grupo=tag,alfa=a,n=ix.sum(),QL_L=u.mean(),QL_LQ=v.mean(),ganancia=100*(1-v.mean()/u.mean()),aporte=(u-v).sum()))
    for name,rows in [('metricas',met),('contrastes',comp),('subgrupos',sub)]:save(name,rows)
if __name__=='__main__':main()
