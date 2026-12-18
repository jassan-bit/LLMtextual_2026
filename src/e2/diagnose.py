"""Post-run CPU analysis of the frozen E2-01 exports. No plaintext record output."""
import json,itertools
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score,matthews_corrcoef,cohen_kappa_score,confusion_matrix
from src.e2.replay_closed import recover,replay,panel
from src.e2.audit_sealed import check,sha,REVS,BASE,PIN,ARMS
from src.e2.postrun import matrix,metrics,ratio
from src.baselines.evaluation import alternatives
from src.baselines.retrospective import tables
from src.financial_corpus.d1_metrics import measures
OUT=Path('results/e2_diagnostic')
KEY=['model','arm']
LABELS=['NE','0','1','2','3']
def save(name,rows):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,na_rep='NA',float_format='%.9g')
def extra(c):
    with np.errstate(invalid="ignore"):
        v=metrics(c)
    # Undefined MCC for constant predictions, including fractional family weights.
    v["mcc_valid"][(c[:,:,:5].sum(1)>0).sum(1)<2]=np.nan
    y=c.sum(2);pred=c[:,:,:5].sum(1);hits=c[:,:,:5].diagonal(axis1=1,axis2=2)
    mask=y>0
    v['macro_observed']=(2*hits/np.maximum(np.where(mask,y+pred,1),1e-12)).sum(1)/mask.sum(1)
    v['balanced_observed']=(hits/np.where(mask,y,1)).sum(1)/mask.sum(1)
    v['grade_hits']=hits[:,1:].sum(1)
    v['grade_recall']=ratio(v['grade_hits'],y[:,1:].sum(1))
    v['detection']=(v['TN']+v['TP'])/v['scheduled']
    v['zero_on_NE']=c[:,0,1]
    v['NE_share']=pred[:,0]/v['scheduled']
    for i,l in enumerate(LABELS):v['calls_'+l]=pred[:,i]
    missing=(mask!=mask[0]).any(1)
    for key in ('macro_observed','balanced_observed'):v[key][missing]=np.nan
    return v
def boot(x,block):
    n=x.shape[0];B=10000
    rng=np.random.default_rng(1701)
    ix=(rng.integers(n,size=(B,(n+block-1)//block,1))+np.arange(block))%n
    w=np.zeros((B+1,n));w[0]=1
    np.add.at(w[1:],(np.arange(B)[:,None],ix.reshape(B,-1)[:,:n]),1)
    return extra((w@x.reshape(n,-1)).reshape(-1,5,6))
def cube(x,robust):
    a=np.stack([matrix(t.truth,t.pred) for _,t in x.groupby('family',sort=False)])
    if robust:a=a/(a.sum((1,2))[:,None,None]/5)
    return a
def interval(arr):
    n=int((~np.isfinite(arr[1:])).sum())
    return [arr[0],*(np.quantile(arr[1:],[.025,.975]) if not n and np.isfinite(arr[0]) else [None,None]),n]
def analyze(docs,rows,human):
    OUT.mkdir(parents=True,exist_ok=True)
    check(len(rows)==354)
    for r in rows:
        k=r['id'];v=r['value']
        check(k['input']==PIN and k['release']==BASE and k['revision']==REVS[k['model']])
        check(sha(v['raw'].encode())==v['output_sha256'] and len(v['token_ids'])==v['output_tokens']<=2048)
        check(v['retries']==0 and v['stop']=='EOS' and v['syntax'] and v['schema'] and v['complete'])
    tasks=recover(docs,rows)
    full,w=replay(docs,tasks,rows,human)
    full=full.drop(columns=['segments'])
    check(full.valid.all() and len(full)==1500 and not w.duplicated(KEY+['doc','w']).any())
    for key in ['pressure','changed_argmax','units_estimate']:
        w[key]=[r['value'][key] for r in rows]
    for key in ['long_id_list','repeated_episode','zero_without_affirmation','title_only']:
        w[key]=[key in r['value']['flags'] for r in rows]
    structure=[];points=[];conf=[];cis=[];shared=[];support=[];subsets=[];sensitivity=[]
    for (m,arm),g in w.groupby(KEY):
        structure.append(dict(model=m,arm=arm,windows=len(g),documents=g.doc.nunique(),syntax=g.syntax.sum(),schema=g.schema.sum(),complete=g.complete.sum(),
          limit=(g.stop=='limit').sum(),seconds=g.seconds.sum(),median_s=g.seconds.median(),p95_s=g.seconds.quantile(.95),peak_GiB=g.peak_bytes.max()/2**30,
          input_tokens=g.input_tokens.sum(),output_tokens=g.output_tokens.sum(),tokens_s=g.output_tokens.sum()/g.seconds.sum(),last_cumulative_estimate=g.units_estimate.iloc[-1],
          **{k:g[k].sum() for k in ['pressure','changed_argmax','long_id_list','repeated_episode','zero_without_affirmation','title_only']}))
    paired_mae=[]
    for view in ['CLEAN','FULL','DOMAIN','ROBUST']:
        robust=view=='ROBUST'
        data=panel(full,view)
        if not robust:
            _,sh=tables(full,view);shared.extend(sh.assign(panel=view).to_dict('records'))
        cubes={}
        for (m,arm),g in data.groupby(KEY):
            tag=m+'/'+arm
            a=cube(g,robust);cubes[tag]=a
            counts=a.sum(0);r={k:v[0] for k,v in extra(counts[None]).items()}
            points.append(dict(panel=view,model=m,arm=arm,documents=g.doc.nunique(),families=len(a),**r))
            for l,row in zip(LABELS,counts):conf.append([view,m,arm,l,*row])
            if robust:continue
            check(np.array_equal(confusion_matrix(g.truth,g.pred,labels=list(range(-1,4))),counts[:,:5]))
            check(abs(r['accuracy']-accuracy_score(g.truth,g.pred))<1e-9 and abs(r['mcc_valid']-matthews_corrcoef(g.truth,g.pred))<1e-9)
            num=g[(g.truth>=0)&(g.pred>=0)]
            check(abs(cohen_kappa_score(num.truth,num.pred,weights='quadratic',labels=[0,1,2,3])-r['ordinal_kappa_quadratic'])<1e-9)
            overlap=union=equal=literal=episodes=cites=exact=0
            for t in g.itertuples():
                for ans in t.answers:
                    for e in ans['episodes']:
                        episodes+=1
                        for sid,quote in zip(e['sentence_ids'],e['quotes'],strict=True):
                            cites+=1;literal+=int(docs[t.doc].get(sid)==quote)
                if t.truth>=0 and t.pred>=0:
                    ids={s for ans in t.answers if ans['grade']==t.pred for e in ans['episodes'] if e['grade']==t.pred for s in e['sentence_ids']}
                    ref=set(t.references)
                    equal+=int(ids==ref);overlap+=int(bool(ids&ref));union+=len(ids|ref);exact+=len(ids&ref)
            support.append([view,m,arm,episodes,cites,literal,len(num),equal,overlap,exact,union])
            for field in ['dim','source','length']:
                keys=g[field] if field!='length' else pd.cut(g.segments,[0,15,30,60,np.inf],labels=['1-15','16-30','31-60','61+'])
                for label,sub in g.groupby(keys,observed=True):
                    if field!='dim' and sub.doc.nunique()<5:continue
                    cm=matrix(sub.truth,sub.pred);val=extra(cm[None])
                    subsets.append([view,m,arm,field,label,len(sub),*[val[k][0] for k in ['accuracy','TP','TN','FP','FN','grade_hits','ordinal_mae','zero_on_NE','over','under']]])
            for name,i in [('A',2),('B',3)]:
                y=[human[t.doc][t.dim][i][0] for t in g.itertuples()]
                rr=extra(matrix(y,g.pred)[None])
                sensitivity.append([view,m,arm,name,*[rr[k][0] for k in ['accuracy','balanced_gate','ordinal_mae','numeric_pairs']]])
        if not robust:
            idx=['family','doc','dim','truth']
            pairs=data.pivot(index=idx,columns=KEY,values='pred')
            truth=pairs.index.get_level_values('truth').to_numpy()
            for left,right in itertools.combinations(pairs.columns,2):
                if left[0]!=right[0] and left[1]!=right[1]:continue
                x=pairs[left].to_numpy();y=pairs[right].to_numpy()
                mask=(truth>=0)&(x>=0)&(y>=0)
                loss=np.stack([mask,mask*abs(x-truth),mask*abs(y-truth)],axis=1)
                block=pd.DataFrame(loss).groupby(pairs.index.get_level_values('family').to_numpy()).sum().reindex(data.family.unique()).to_numpy()
                draws=np.random.default_rng(1701).integers(len(block),size=(10000,len(block)))
                n,l,r=np.vstack([block.sum(0),block[draws].sum(1)]).T
                paired_mae.append([view,'/'.join(left),'/'.join(right),n[0],l[0]/n[0],r[0]/n[0],*interval(ratio(l-r,n))])
        base=g.copy()
        for grade in range(-1,4):
            base['pred']=grade;cubes['Always_'+LABELS[grade+1]]=cube(base,robust)
        for rule in ['dictionary_presence','rule_presence']:
            for dim,group in base.groupby('dim'):
                vals=alternatives([' '.join(docs[u].values()) for u in group.doc],dim)[rule]
                base.loc[group.index,'pred']=np.where(vals,1,-1)
            cubes[rule]=cube(base,robust)
        models=list(cubes)[:6]
        pairs=[(x,'') for x in models]+[(models[i+1],models[i]) for i in [0,2,4]]
        pairs+=[(x,y) for x,y in itertools.combinations(models,2) if x[-1]==y[-1]]
        pairs+=[(x,y) for x in models for y in list(cubes)[6:]]
        for block in [1,2,4,8]:
            draws={k:boot(v,block) for k,v in cubes.items()}
            for x,y in pairs:
                keys=['accuracy','balanced_gate','sensitivity','NE_recall','detection','ordinal_mae','rmse','ordinal_kappa_quadratic','grade_recall','macro_observed','mcc_valid','valid_kappa','valid_AC1','ordinal_AC2','balanced_observed','f1_gate','precision_gate']
                if y in ['dictionary_presence','rule_presence']:keys=['balanced_gate','sensitivity','NE_recall','detection']
                if y.startswith('Always'):keys=['accuracy','detection','balanced_gate']
                for k in keys:
                    if block>1 and k not in ('accuracy','balanced_gate','ordinal_mae'):continue
                    arr=draws[x][k]-(draws[y][k] if y else 0)
                    cis.append([view,block,x,y or 'point',k,*interval(arr)])
    save('common_pairs',pd.DataFrame(paired_mae,columns='panel left right pairs mae_left mae_right delta low95 high95 undefined'.split()))
    save('performance',points);save('structure',structure);save('shared',shared)
    for name,values,cols in [('confusion',conf,'panel model arm truth NE 0 1 2 3 invalid'),
         ('citations',support,'panel model arm episodes quotations literal numerical_pairs equal_sets any_overlap intersection union'),
         ('strata',subsets,'panel model arm grouping level scheduled accuracy TP TN FP FN grade_hits mae zero_on_NE over under'),
         ('readings',sensitivity,'panel model arm reference accuracy balanced_gate mae numeric_pairs'),
         ('intervals',cis,'panel block left right metric estimate low95 high95 undefined')]:
        save(name,pd.DataFrame(values,columns=cols.split()))
    return full,w

