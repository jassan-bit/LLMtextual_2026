"""Recompute aggregate E2 results. No individual records are reconstructed."""
from pathlib import Path
import hashlib,sys,importlib.metadata as md
import numpy as np,pandas as pd
from scipy.stats import binomtest,spearmanr
from sklearn.metrics import cohen_kappa_score,matthews_corrcoef,f1_score,balanced_accuracy_score
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
d=root/'results/e2_diagnostic'
o=root/'results/e2_review'
o.mkdir(exist_ok=True)
def read(x):return pd.read_csv(d/(x+'.csv'))
def full(x):return read(x).query("panel=='FULL'").reset_index(drop=True)
def save(df,name):
    df.to_csv(o/(name+'.csv'),index=False,na_rep='NA',float_format='%.10g')
    (o/(name+'.tex')).write_text(df.to_latex(index=False,escape=True,na_rep='NA',float_format='%.4f'),encoding='utf8')
def manifest(files,path):
    path.write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(root).as_posix()+'\n' for f in sorted(files)),encoding='utf8',newline='\n')
manifest([d/(s+'.csv') for s in 'performance confusion structure intervals strata citations readings shared common_pairs'.split()],o/'inputs.sha256')
deps=['numpy','pandas','scipy','scikit-learn','matplotlib','jinja2','cryptography']
(o/'requirements.txt').write_text('# Python '+sys.version.split()[0]+'\n'+''.join(k+'=='+md.version(k)+'\n' for k in deps))
p=full('performance')
models=['Qwen','Llama','Gemma']
names=[m+' '+a for m in models for a in ['B1','B2']]
tags=(p.model+'/'+p.arm).tolist()
assert tags==[f'B{i}/V4-B{j}' for i in (1,2,3) for j in (1,2)]
st=read('structure').set_index(['model','arm'])
assert len(st)==6 and st.index.is_unique and (st[['windows','syntax','schema','complete']]==59).all().all() and (st.documents==50).all() and (st.limit==0).all()
labels=['NE','0','1','2','3']
cm=full('confusion')
assert (cm.invalid==0).all() and len(cm)==30
mats=[]
for t in p.itertuples():
    v=cm[(cm.model==t.model)&(cm.arm==t.arm)].set_index('truth').loc[labels,labels].values
    assert list(v.sum(1))==[169,0,25,19,37] and (v>=0).all()
    assert np.all(v==v.astype(int))
    mats.append(v.astype(int))
mats=np.stack(mats)
def measures(c):
    # Frequency expansion for point estimates only. Pairings across conditions are unknown.
    y,x=np.repeat(np.indices((5,5)).reshape(2,-1),c.ravel(),axis=1)
    sel=(x>0)&(y>0)
    a,b=y[sel],x[sel]
    tp=len(a);tn=c[0,0];fp=c[0].sum()-tn;fn=c[:,0].sum()-tn
    return dict(n=len(y),accuracy=np.mean(y==x),balanced_gate=balanced_accuracy_score(y>0,x>0),
        precision_gate=tp/(tp+fp),sensitivity=tp/(tp+fn),f1_gate=2*tp/(2*tp+fp+fn),
        macro_observed=f1_score(y,x,labels=[0,2,3,4],average='macro',zero_division=0),
        weighted=f1_score(y,x,average='weighted'),mcc_valid=matthews_corrcoef(y,x),
        valid_kappa=cohen_kappa_score(y,x),numeric_pairs=tp,ordinal_mae=np.mean(abs(a-b)),
        rmse=np.sqrt(np.mean((a-b)**2)),ordinal_kappa_quadratic=cohen_kappa_score(a,b,labels=[1,2,3,4],weights='quadratic'),
        rho=spearmanr(a,b).statistic if min(len(set(a)),len(set(b)))>1 else np.nan,
        FP=fp,FN=fn,over=sum(b>a),under=sum(b<a))
groups=[[i] for i in range(6)]+[[0,1],[2,3],[4,5],[0,2,4],[1,3,5],list(range(6))]
s=pd.DataFrame([dict(system=name,**measures(mats[g].sum(0))) for name,g in zip(names+models+['V4-B1','V4-B2','Pooled'],groups)])
for k in set(s)&set(p):np.testing.assert_allclose(s[k][:6],p[k],atol=1e-8)
save(s,'metrics')
save(s.iloc[:6][['system','accuracy','balanced_gate','valid_kappa','ordinal_mae','rho']],'summary')
strata=read('strata')
sub=full('strata')
for g in ['source','dim']:
    q=sub[sub.grouping==g]
    assert (q.groupby(['model','arm']).scheduled.sum()==250).all()
    for k in ['TP','TN','FP','FN','grade_hits','over','under']:
        assert np.array_equal(q.groupby(['model','arm'])[k].sum().values,p[k])
    save(q[['model','arm','level','scheduled','accuracy','FP','FN','grade_hits','mae']],g)
tests=[]
for m,title in zip(['B1','B2','B3'],models):
    for dim in 'MCLRU':
        pair=strata.query("panel=='CLEAN' and grouping=='dim' and level==@dim and model==@m").sort_values('arm')
        a,b=list(pair.itertuples())
        assert a.TN==a.FN==0 and a.scheduled==b.scheduled==41 and a.TP==b.TP+b.FN and a.FP==b.FP+b.TN
        n=b.TN+b.FN
        tests.append(dict(model=title,dim=dim,gains=b.TN,losses=b.FN,delta=(b.TN-b.FN)/41,
                  p=binomtest(b.TN,n).pvalue if n else 1.))
t=pd.DataFrame(tests).sort_values('p')
t['holm']=np.minimum(1,np.maximum.accumulate(t.p.values*np.arange(15,0,-1)))
save(t,'exploratory')
print(t.head(),s[['system','accuracy','balanced_gate','rho']])
iv=full('intervals').query('block==1')
def points(k):
    return iv[(iv.metric==k)&(iv.right=='point')].set_index('left').loc[tags]
def pairs(k):
    return iv[(iv.metric==k)&iv.right.isin(tags)].copy()
for k in ['accuracy','balanced_gate']:
    np.testing.assert_allclose(points(k).estimate,p[k])
    x=pairs(k)
    vals=dict(zip(tags,p[k]))
    np.testing.assert_allclose(x.estimate,x.left.map(vals)-x.right.map(vals),atol=1e-8)
    save(x[['left','right','estimate','low95','high95']],k+'_pairs')
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titleweight':'bold','text.color':'#163248','axes.labelcolor':'#163248','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'E2'})
import os
os.environ['SOURCE_DATE_EPOCH']='1797552000'
pal=['#b8c7df','#f7cf91','#8bd3c7','#c7b5ea','#f4a999']
colors=['#8ec7ce','#b6abe4','#efb599']
def start(title,sub,r=1,c=1,h=4.8):
    global fig,ax
    fig,ax=plt.subplots(r,c,figsize=(9,h))
    fig.subplots_adjust(left=.20,right=.95,bottom=.16,top=1-1.05/h,hspace=.48,wspace=.42)
    fig.text(.05,1-.39/h,title,weight='bold',size=16)
    fig.text(.05,1-.72/h,sub,size=10)
def end(i):
    for ext in ['pdf','svg']:fig.savefig(o/f'fig{i:02}.{ext}',bbox_inches='tight',pad_inches=.23)
    plt.close(fig)
def bars(v,n=names,col=None,fmt='.1f'):
    b=ax.barh(n,v,color=col or np.repeat(colors,2).tolist(),height=.64)
    ax.bar_label(b,labels=[format(z,fmt) for z in v],padding=5)
    ax.invert_yaxis()
    ax.margins(x=.16)
start('Human reference','FULL   /   250 decisions across 50 documents     •     0 indicates explicit stability')
bars(mats[0].sum(1),labels,pal,'d');ax.set_xlabel('Decisions');end(1)
def stack(counts,labs,cols):
    base=np.zeros(6)
    for v,l,col in zip(counts.T,labs,cols):
        ax.barh(names,v,left=base,color=col,label=l,height=.65)
        for i,z in enumerate(v):
            if z>=counts.sum(1).max()*.065:ax.text(base[i]+z/2,i,str(z),ha='center',va='center')
        base+=v
    ax.invert_yaxis();ax.legend(ncol=len(labs),loc='upper center',bbox_to_anchor=(.5,-.12),frameon=False)
start('Predicted labels','FULL   /   250 predictions per condition     •     Counts shown for larger segments')
stack(mats.sum(1),labels,pal);end(2)
start('Exact agreement with adjudication','FULL   /   Correct NE or exact numeric grade, percent of 250 decisions')
bars(100*p.accuracy);end(3)
def heat(a,v,xx,yy,f):
    a.imshow(v,cmap='GnBu',aspect='auto',vmin=0)
    a.set_xticks(range(len(xx)),xx);a.set_yticks(range(len(yy)),yy)
    for (i,j),z in np.ndenumerate(v):a.text(j,i,format(z,f),ha='center',va='center',color='white' if z>v.max()*.64 else '#102f40')
start('Exact agreement by financial dimension','FULL   /   Percent of 50 documents per cell     •     All liquidity references are NE')
q=sub[sub.grouping=='dim'].pivot(index=['model','arm'],columns='level',values='accuracy')
heat(ax,100*q[list('MCLRU')].values,['Market','Credit','Liquidity','Regulation','Uncertainty'],names,'.0f');end(4)
start('Confusion matrices','FULL   /   Rows show human labels, columns show predictions     •     Counts per condition',2,3,7)
fig.subplots_adjust(left=.08)
for a,v,n in zip(ax.flat,mats,names):heat(a,v,labels,labels,'d');a.set_title(n)
end(5)
start('What changes with the prompt format?','FULL   /   V4-B2 minus V4-B1, percentage points     •     Positive values favor V4-B2')
for off,k,col,l in [(-.18,'accuracy',pal[2],'Exact agreement'),(.18,'balanced_gate',pal[3],'Balanced detection')]:
    b=ax.barh(np.arange(3)+off,100*np.diff(p[k].values.reshape(3,2)).ravel(),height=.33,color=col,label=l)
    ax.bar_label(b,fmt='%+.2f',padding=4)
ax.set_yticks(range(3),models);ax.invert_yaxis();ax.axvline(0,color='#495676',lw=.8);ax.set_xlim(-5,20);ax.legend(frameon=False);end(6)
start('Nominal agreement beyond chance','FULL   /   Cohen’s kappa on 250 labels per condition     •     Zero denotes chance agreement')
bars(p.valid_kappa,fmt='.4f');ax.set_xlim(-.045,.002);ax.axvline(0,color='gray');end(7)
def forest(v,labs,ref):
    ax.axvline(ref,ls='--',color='#728395')
    ax.errorbar(100*v.estimate,labs,xerr=100*np.array([v.estimate-v.low95,v.high95-v.estimate]),fmt='o',color='#287681',capsize=4)
    ax.invert_yaxis()
start('Balanced detection accuracy','FULL   /   Percent with 95% family bootstrap intervals     •     Dashed line marks the constant baseline')
forest(points('balanced_gate'),names,50);end(8)
start('Direction of grade errors','FULL   /   Jointly numeric pairs only     •     The number of eligible pairs varies by condition')
stack(p[['under','grade_hits','over']].values.astype(int),['Underestimated','Correct','Overestimated'],[pal[3],pal[2],pal[4]]);end(9)
start('Detection errors','FULL   /   Counts among 169 NE decisions and 81 numeric decisions')
stack(p[['FP','FN']].values.astype(int),['False positive','False negative'],[pal[4],pal[0]]);end(10)
start('Paired differences in exact agreement','FULL   /   First minus second, percentage points     •     Pointwise 95% family bootstrap intervals',h=5.6)
fig.subplots_adjust(left=.32)
v=pairs('accuracy');mapping=dict(zip(tags,names))
forest(v,[mapping[a]+' − '+mapping[b] for a,b in zip(v.left,v.right)],0);end(11)
start('Detection against frozen controls','FULL   /   Balanced accuracy (%)     •     Binary decision between NE and any grade')
controls=[50]+[100*(p.balanced_gate[1]-iv.query("left=='B1/V4-B2' and metric=='balanced_gate' and right==@k").estimate.iloc[0]) for k in ['rule_presence','dictionary_presence']]
bars(list(100*p.balanced_gate)+controls,names+['Always NE','Rule','Dictionary'],np.repeat(colors,2).tolist()+['#bac7d7']*3);end(12)
manifest([f for f in o.iterdir() if f.is_file() and f.name!='SHA256SUMS']+[Path(__file__),root/'scripts/e2_verify_local.py'],o/'SHA256SUMS')
