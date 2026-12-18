"""CPU only. Run at repository root with PYTHONPATH=. Optional private directory outside git."""
import json,sys,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from src.e2.audit_sealed import check,sha,MODELS,ARMS
from src.e2.postrun import metrics
from src.baselines.evaluation import alternatives

def run(private=None):
    out=Path('results/e2_postrun');out.mkdir(exist_ok=True)
    raw=Path('phase3/cierre.md').read_text()
    data=[list(map(int,l.split('|')[2:7])) for l in raw.splitlines() if l.startswith(('|Mercado|','|Crédito y contraparte|','|Liquidez|','|Regulación|','|Incertidumbre|'))]
    a=np.array(data)
    check(a.shape==(5,5) and (a.sum(1)==50).all() and a.sum(0).tolist()==[169,0,25,19,37])
    dims=list('MCLRU');labels=['NE','0','1','2','3']
    pd.DataFrame(a,index=dims,columns=labels).to_csv(out/'reference.csv',index_label='dimension')
    registry=pd.read_csv('results/e21/membership.csv')
    pd.crosstab(registry.panel,registry.source).to_csv(out/'sources.csv')
    rows=[];mat=[]
    for d,freq in zip(dims+['FULL'],[*a,a.sum(0)]):
        for j,label in enumerate(labels):
            t=np.zeros((1,5,6),int);t[0,:,j]=freq
            r=metrics(t)
            rows.append(dict(dimension=d,constant=label,**{k:v[0] for k,v in r.items()}))
            for key,counts in zip(labels,t[0]):mat.append([d,label,key,*counts])
    pd.DataFrame(rows).to_csv(out/'constants.csv',index=False,na_rep='NA')
    pd.DataFrame(mat,columns=['dimension','constant','truth',*labels,'invalid']).to_csv(out/'constant_matrices.csv',index=False)
    if private:
        files=sorted((private/'sealed').glob('*.enc'))
        check(len(files)==715 and len({f.read_bytes()[:12] for f in files})==715)
        for m in MODELS:
            for i in range(118):
                for suffix in ('claim','result'):check((private/'sealed'/f'{m}-{i:03}-{suffix}.enc') in files)
        (private/'sealed.sha256').write_text(''.join(sha(f.read_bytes())+'  results/sealed/E2-01/'+f.name+'\n' for f in files))
        docs=json.loads((private/'panel.json').read_bytes())
        ids=registry.query("panel=='FULL'")
        check(len(docs)==len(ids)==50 and ids.segments.sum()==1700)
        for row in ids.itertuples():
            check(list(docs[row.doc])==['T000']+[f'S{i:03}' for i in range(1,row.segments+1)])
        text=[' '.join(docs[k].values()) for k in ids.doc]
        bounds=[]
        for d,n in zip(dims,a[:,1:].sum(1)):
            ctrl=alternatives(text,d)
            for name in ['dictionary_presence','rule_presence']:
                k=int(ctrl[name].sum());lo=max(0,k+n-50);hi=min(k,n)
                bounds.append([d,name,n,k,lo,hi,k-hi,k-lo,n-hi,n-lo])
        pd.DataFrame(bounds,columns=['dim','control','human_numeric','calls','TP_min','TP_max','FP_min','FP_max','FN_min','FN_max']).to_csv(out/'gate_bounds.csv',index=False)
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.hashsalt':'E2','pdf.fonttype':42})
    fig,ax=plt.subplots(figsize=(7.2,3.65))
    fig.subplots_adjust(left=.24,right=.94,bottom=.21,top=.79)
    colors=['#dce6ee','#fff0ca','#a4dfcf','#9cc0ea','#c1ade1']
    y=np.arange(5);left=np.zeros(5)
    for lab,col,vals in zip(labels,colors,a.T):
        ax.barh(y,vals,left=left,height=.69,color=col,label=lab)
        for i,v in enumerate(vals):
            if v:ax.text(left[i]+v/2,i,str(v),ha='center',va='center',color='#152c44',fontsize=9)
        left+=vals
    ax.set_yticks(y,['Market','Credit / counterparty','Liquidity','Regulation','Economic uncertainty'])
    ax.invert_yaxis();ax.set_xlim(0,50);ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6)
    ax.set_xlabel('Documents per dimension');ax.legend(ncol=5,loc='lower center',bbox_to_anchor=(.5,1),frameon=False)
    fig.text(.055,.92,'Human reference  |  50 Bitcoin documents',weight='bold',size=14,color='#15334e')
    fig.text(.055,.025,'NE = insufficient evidence. No document received grade 0 (explicit stability).',size=9)
    for ext in ['png','svg','pdf']:
        fig.savefig(out/('support.'+ext),dpi=600,metadata=({'CreationDate':None} if ext=='pdf' else {'Date':None} if ext=='svg' else {}))
    plt.close(fig)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
