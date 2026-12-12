"""Reproduce the paper's descriptive tables and label-only diagnostic.

python audit.py [PATH_TO_DATA] [OUTPUT_DIR]
Inputs are read only. Restricted documents are never exported.
"""
from pathlib import Path
from hashlib import sha256
import sys, zipfile
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

def run(src, out):
    out.mkdir(parents=True, exist_ok=True)
    if src is None:
        return replay(Path(__file__).resolve().parent/'derived',out)
    csv = 'corpus_btc_v1.csv'
    days = 'cobertura_diaria_btc.csv'
    labels = 'anclas_historicas_btc.csv'
    arch = 'replica_wordscores_historico_btc.zip'
    for name,h in [(csv,'5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'),
                   (days,'bcd0d9ecbb16c9ebfdf6c24b1a4d430fa963368e46e1ea18e943d5bb9a9998ae'),
                   (labels,'d1a20e7ef43e2b95e96b4cf7a1d0f1b46a15548aae9ad49c7e0aa8c4b304a513')]:
        if sha256((src/name).read_bytes()).hexdigest()!=h: raise ValueError('Different input: '+name)
    if sha256((src/arch).read_bytes()).hexdigest()!='a9db118136eeb29bab2e3425f8df4e6c1fa76d1db16c124183b82d69ecf5657b':
        raise ValueError('Different historical archive')
    c=pd.read_csv(src/csv,usecols=['id_noticia','id_version','fuente_id','uso_texto','corte_minimo_por_disponibilidad_utc','primera_disponibilidad_verificada_utc','idioma','cuerpo_completo_verificado','sha256_version_textual'])
    assert c.id_version.is_unique
    print('Stories, versions, hashes',c.id_noticia.nunique(),len(c),c.sha256_version_textual.nunique())
    c.groupby(['fuente_id','uso_texto','cuerpo_completo_verificado','idioma'],dropna=False).agg(
        versions=('id_version','size'),families=('id_noticia','nunique'),timed=('primera_disponibilidad_verificada_utc','count')).to_csv(out/'inventory.csv')
    d=pd.read_csv(src/days).query("cohorte_DL!='fuera_de_cohorte'").set_index('fecha_objetivo_utc')
    assert d.index.is_unique
    d['period']=d.cohorte_DL.replace({'entrenamiento':'Fit','calibracion':'Cal'})
    test=d.cohorte_DL=='prueba'
    d.loc[test,'period']=d.index[test].str[:4]
    v=c[c.uso_texto.eq('texto_academico')&c.primera_disponibilidad_verificada_utc.notna()].copy()
    v['cut']=(pd.to_datetime(v.primera_disponibilidad_verificada_utc,utc=True).dt.floor('D')+pd.Timedelta(days=1)).dt.strftime('%Y-%m-%d')
    assert (v.cut==v.corte_minimo_por_disponibilidad_utc.str[:10]).all()
    v=v.sort_values(['cut','primera_disponibilidad_verificada_utc','id_version'])
    body=v[v.cuerpo_completo_verificado.eq(1)]
    eng=body[body.idioma.eq('en')]
    rules={'Any':v,'First':v.drop_duplicates('id_noticia'),'Full':body,'English':eng,'FirstEnglish':eng.drop_duplicates('id_noticia'),'Headline':v[v.fuente_id.eq('KAT')]}
    d['Days']=1
    for col,frame in rules.items():
        d[col]=d.index.isin(frame.cut).astype(int)
    assert (d.Any==d.A_texto).all() and (d.First==d.A_historia_nueva).all()
    d['HeadlineOnly']=d.Any-d.Full
    d['NoText']=1-d.Any
    d['RevisionsOnly']=d.Any-d.First
    a=pd.read_csv(src/labels,dtype=str)
    order=list('MCLRU')
    assert a.groupby('id_familia').size().eq(5).all() and not a.duplicated(['id_familia','codigo']).any()
    assert a.groupby('id_familia').sha256_pasaje.nunique().eq(1).all()
    assert (a.oracion_literal.map(lambda x:sha256(x.encode()).hexdigest())==a.sha256_pasaje).all()
    print('Archive sources',a.medio_original.nunique())
    t=pd.crosstab([a.particion,a.codigo],a.nivel)
    t.to_csv(out/'grade_counts.csv');print(t)
    with zipfile.ZipFile(src/arch) as z:
        assert z.read('datos/anclas_historicas_btc.csv')==(src/labels).read_bytes()
        w=pd.read_csv(z.open('resultados/comprobacion.csv'),dtype=str)
    w=w.merge(a.query("particion=='comprobacion'"),left_on=['id','codigo'],right_on=['id_familia','codigo'],validate='one_to_one')
    assert len(w)==85 and w.referencia.eq(w.nivel).all()
    # Exploratory extension with no supplied evaluability flag.
    p=a.pivot(index='id_familia',columns='codigo',values='nivel')[order]
    docs=a.drop_duplicates('id_familia').set_index('id_familia').loc[p.index]
    tr=docs.particion.eq('ajuste')
    assert tr.sum()==19 and (~tr).sum()==17
    vec=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
    train=vec.fit_transform(docs.loc[tr,'oracion_literal']); val=vec.transform(docs.loc[~tr,'oracion_literal'])
    derived=out.parent/'derived'
    derived.mkdir(parents=True,exist_ok=True)
    d[['period','Days',*rules,'HeadlineOnly','NoText','RevisionsOnly']].to_csv(derived/'calendar.csv')
    w[['id','codigo','nivel','sintetico','historico','mediana']].to_csv(derived/'wordscores.csv',index=False)
    p.assign(fit=tr.astype(int)).to_csv(derived/'labels.csv')
    np.savez_compressed(derived/'features.npz',train=train.toarray(),val=val.toarray())
    replay(derived,out)

def replay(derived,out):
    from scipy.sparse import csr_matrix
    d=pd.read_csv(derived/'calendar.csv',index_col=0,dtype={'period':str})
    rules=['Any','First','Full','English','FirstEnglish','Headline']
    order=list('MCLRU')
    w=pd.read_csv(derived/'wordscores.csv',dtype=str)
    p=pd.read_csv(derived/'labels.csv',dtype=str,index_col=0)
    tr=p.pop('fit').eq('1')
    assert p.columns.tolist()==order and tr.sum()==19 and (~tr).sum()==17
    assert not w.duplicated(['id','codigo']).any() and len(w)==85
    assert w.pivot(index="id",columns="codigo",values="nivel")[order].equals(p.loc[~tr])
    with np.load(derived/'features.npz',allow_pickle=False) as z:
        train,val=csr_matrix(z['train']),csr_matrix(z['val'])
    counts=p.assign(particion=np.where(tr,'ajuste','comprobacion')).melt(id_vars='particion',var_name='codigo',value_name='nivel')
    pd.crosstab([counts.particion,counts.codigo],counts.nivel).to_csv(out/'grade_counts.csv')
    g=d.groupby('period',sort=False)[['Days',*rules,'HeadlineOnly','NoText','RevisionsOnly']].sum()
    print(g.to_string());g.to_csv(out/'availability.csv')
    w=w[w.nivel.ne('NE')].copy()
    keep=w[['historico','sintetico','mediana']].isin(list('0123')).all(axis=1)
    w['common']=keep.astype(int)
    for name in ['historico','sintetico','mediana']:
        w[name+'_mae']=(pd.to_numeric(w[name].where(keep))-w.nivel.astype(int)).abs()
        w[name+'_correct']=(w[name]==w.nivel)&keep
    m=w.groupby('codigo').agg(n=('codigo','size'),common=('common','sum'),**{name:(name,'mean' if name.endswith('_mae') else 'sum') for name in w if name.endswith(('_correct','_mae'))}).loc[order]
    print(m.to_string());print(w.filter(regex='_(mae|correct)$').loc[keep].mean());m.to_csv(out/'lexical.csv')
    obs=p.loc[~tr].copy()
    pred=obs.copy()
    step=obs.copy()
    for code in order:
        clf=LogisticRegression(C=1.0,class_weight='balanced',max_iter=2000,solver='lbfgs',tol=1e-8)
        y0=p.loc[tr,code]
        pred[code]=clf.fit(train,y0).predict(val)
        flag=y0.ne('NE').to_numpy()
        eligible=clf.fit(train,flag).predict(val)
        grade=clf.fit(train[flag],y0[flag]).predict(val)
        step[code]=np.where(eligible,grade,'NE')
    step.to_csv(out/'archive_two_stage.csv')
    obs.to_csv(out/'archive_reference.csv');pred.to_csv(out/'archive_linear.csv')
    for key,df in [('always_NE',pd.DataFrame('NE',index=obs.index,columns=order)),('linear',pred),('two_stage',step)]:
        diag=[]
        for col in order+['all']:
            y=(obs if col=='all' else obs[col]).to_numpy().flatten()
            b=(df if col=='all' else df[col]).to_numpy().flatten()
            yes=y!='NE';sel=b!='NE';both=yes&sel
            tp,fp,fn,tn=(int(x.sum()) for x in [both,~yes&sel,yes&~sel,~yes&~sel])
            hit=(y==b)&yes
            diag.append([col,len(y),tp,fp,fn,tn,int(hit.sum()),int((y==b).sum()),(y==b).mean(),(2*tp)/(2*tp+fp+fn),.5*(tn/(tn+fp)+hit.sum()/(tp+fn))])
        diag=pd.DataFrame(diag,columns=['dim','n','TP','FP','FN','TN','numeric_exact','exact','accuracy','evaluable_f1','balanced_exact'])
        print(key,diag.to_string(index=False));diag.to_csv(out/(key+'.csv'),index=False)
        print('balanced exact macro',diag.iloc[:5].balanced_exact.mean())
if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else None,Path(sys.argv[2] if len(sys.argv)>2 else 'results'))
