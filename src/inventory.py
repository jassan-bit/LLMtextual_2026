"""Create structural inventory, chronological holdouts and unlabeled QC."""
from .common import *
from itertools import combinations
from statsmodels.tsa.stattools import acf,pacf
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from datasketch import MinHash, MinHashLSH

def describe(c):
    def counts(k,v,f):
        return dict(group=k,value=v,versions=len(f),stories=f.id_noticia.nunique(),outlets=f.medio_original.nunique(),
          distinct_hash=f.sha256_version_textual.nunique(),titles=f.titular.ne('').sum(),
          full=f.full.sum(),permitted=(f.uso_texto=='texto_academico').sum(),
          repeated_story_language=f.key.duplicated().sum(),multilingual=f.groupby('id_noticia').idioma.nunique().gt(1).sum(),
          missing_cells=f.iloc[:,:35].eq('').sum().sum(),missing_body=f.texto_entregado.eq('').sum(),authors='ND')
    records=[counts('all','all',c)]
    c=c.assign(year=c.dia_publicacion_reportado.str[:4])
    for k in ['fuente_id','idioma','year','genero_documental','tipo_texto_en_fuente','uso_texto']:
        records.extend(counts(k,v,f) for v,f in c.groupby(k))
    save(records,TAB/'inventory_by_group.csv')
    rows=[]
    for k,f in c.groupby('fuente_id'):
        for col in c.columns[:35]:
            n=f[col].eq('').sum()
            rows.append([k,col,len(f),n,100*n/len(f)])
    save(pd.DataFrame(rows,columns=['source','field','n','missing','pct']),TAB/'missing.csv')
    sources=read(RAW/'fuentes_y_condiciones.csv')
    save(sources[['fuente_id','distribuidor','url_datos','condiciones','material_entregado','tratamiento_temporal','acceso','archivo_o_localizador','sha256_archivo_descargado','atribucion_y_aviso','desde_dia_reportado','hasta_dia_reportado']],PRO/'sources.csv')
    cp=read(RAW/'Noticias_Bitcoin_CryptoPanic.csv')
    daily=read(RAW/'cobertura_diaria_btc.csv')
    eligible=c[c.uso_texto.eq('texto_academico')&c.date.ne('')]
    en=eligible[eligible.full & eligible.idioma.eq('en')]
    test=daily.loc[daily.cohorte_DL.eq('prueba'),'fecha_objetivo_utc']
    z=dict(versions=len(c),stories=c.id_noticia.nunique(),hashes=c.sha256_version_textual.nunique(),sources=c.fuente_id.nunique(),
        titles=c.titular.ne('').sum(),restricted=c.uso_texto.eq('solo_metadatos').sum(),body=c.full.sum(),timed_body=eligible.full.sum(),
        allowed=c.uso_texto.eq('texto_academico').sum(),dates=len(test),any=test.isin(eligible.date).sum(),en=test.isin(en.date).sum(),
        first=test.isin(en.drop_duplicates('id_noticia').date).sum(),cp_rows=len(cp),cp_ids=cp.id_archivo.nunique(),
        cp_original=cp.url_original.ne('').sum(),cp_links=cp.url_original[cp.url_original.ne('')].nunique(),
        cp_first=cp.fecha_hora_segun_archivo.min(),cp_last=cp.fecha_hora_segun_archivo.max(),
        multi_source_stories=c.groupby('id_noticia').fuente_id.nunique().gt(1).sum())
    assert [z[k] for k in ['versions','stories','dates','any','en','first']]==[135940,125897,608,276,168,86]
    js(STA/'inventory.json',z)
    (PRO/'input_hashes.sha256').write_text(''.join(f'{digest(p)}  data/{p.name}\n' for p in sorted(RAW.glob('*')) if p.is_file()))
    print(z)

def split(op,cal):
    take=op[op.idioma.eq('en')&op['first']&op.stage.isin(ORDER)].copy()
    take['canonical']=take.texto_entregado.map(lambda s:sha256(norm(s).encode()).hexdigest())
    take['group_id']='F_'+take.id_noticia.str[4:]
    assert not take.canonical.duplicated().any() and not take.id_noticia.duplicated().any()
    group=take.set_index('id_noticia').stage
    op=op.assign(owned=op.id_noticia.map(group).fillna('excluded'))
    op['use']=np.where(op.id_version.isin(take.id_version),'primary',
             np.where(op.idioma.eq('fr'),'translation_audit','revision_audit'))
    save(op[['id_version','id_noticia','idioma','date','stage','owned','use']],SPL/'lineage.csv')
    manifests=[]
    for name in ORDER:
        f=take[take.stage.eq(name)]
        path=SPL/(name+'.csv')
        save(f[['id_version','id_noticia','group_id','date','fuente_id','idioma','sha256_version_textual','canonical']],path)
        manifests.append(dict(stage=name,documents=len(f),versions=f.id_version.nunique(),groups=f.group_id.nunique(),
           sources=f.fuente_id.nunique(),first=f.date.min(),last=f.date.max(),pct=100*len(f)/len(take),sha256=digest(path)))
    save(manifests,PRO/'split_manifest.csv')
    mat=[]
    for a in ORDER:
        for b in ORDER:
            row=dict(left=a,right=b)
            for k in ['group_id','id_version','id_noticia','sha256_version_textual','canonical']:
                row[k]=len(set(take[take.stage.eq(a)][k])&set(take[take.stage.eq(b)][k]))
                if a!=b:assert row[k]==0
            mat.append(row)
    save(mat,DIA/'intersections.csv')
    dev=op[op.stage.isin(ORDER[:3])].copy()
    timeline=cal[cal.period.isin(['Fit','Cal'])].copy().set_index('fecha_objetivo_utc')
    eng=dev[dev.idioma.eq('en')]
    for col,f in [('versions',dev),('english',eng),('first_en',eng[eng['first']]),('french',dev[dev.idioma.eq('fr')])]:
        timeline[col]=f.groupby('date').size().reindex(timeline.index,fill_value=0)
    daily=timeline[['period','versions','english','first_en','french']].copy()
    save(daily.reset_index(),TAB/'days.csv')
    dates=pd.to_datetime(daily.index)
    daily['days']=1
    parts=[]
    for unit,period in [('week',dates.to_period('W')),('month',dates.to_period('M')),('quarter',dates.to_period('Q')),('year',dates.year),('weekday',dates.dayofweek)]:
        x=daily.drop(columns='period').groupby(period).sum().reset_index()
        x.columns=['period','versions','english','first_en','french','days']
        parts.append(x.assign(unit=unit))
    save(pd.concat(parts),TAB/'periods.csv')
    observed=pd.to_datetime(dev.primera_disponibilidad_verificada_utc,utc=True)
    lag=(observed.dt.tz_localize(None).dt.normalize()-pd.to_datetime(dev.dia_publicacion_reportado)).dt.days
    save(dev.assign(lag_days=lag,hour=observed.dt.hour)[['id_version','idioma','date','first','stage','lag_days','hour']],TAB/'availability_time.csv')
    fit=daily.loc['2023-04-01':'2024-06-30'].copy()
    x=fit.english.to_numpy()
    assert (pd.to_datetime(fit.index).diff()[1:]==pd.Timedelta(days=1)).all()
    save(dict(lag=np.arange(29),acf=acf(x,nlags=28),pacf=pacf(x,nlags=28,method='ywm')),STA/'correlation_time.csv')
    print('splits',take.stage.value_counts().to_dict(),'dev versions',len(dev))
    return take

def shingles(s):
    w=words(s)
    return {' '.join(w[i:i+5]) for i in range(len(w)-4)}
def audit_pairs(op):
    # Only structural duplicate detection reaches reserved inputs. No labels, predictions or features for fitting.
    english=op[op.idioma.eq('en')].sort_values(['date','id_version']).reset_index(drop=True)
    dev=english.stage.isin(ORDER[:3]); ix=list(english.index[dev])
    hashs=[sha256(norm(s).encode()).hexdigest() for s in english.texto_entregado]
    grams=[shingles(s) for s in english.texto_entregado]
    idx=MinHashLSH(threshold=.60,num_perm=128)
    pairs=set()
    for j,g in enumerate(grams):
        mh=MinHash(num_perm=128,seed=SEED)
        mh.update_batch([v.encode() for v in sorted(g)])
        pairs.update((i,j) for i in idx.query(mh))
        idx.insert(j,mh)
    tf=TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True)
    X=tf.fit_transform(english.loc[ix,'texto_entregado'])
    knn=NearestNeighbors(n_neighbors=5,metric='cosine',algorithm='brute').fit(X)
    near=knn.kneighbors(X,return_distance=False)
    pos={i:j for j,i in enumerate(ix)}
    neighbors={tuple(sorted((ix[j],ix[k]))) for j,row in enumerate(near) for k in row if k!=j}
    ordered=set()
    for _,group in english.loc[ix].groupby('id_noticia'):
        ids=list(group.index)
        ordered.update(zip(ids[:-1],ids[1:]))
    rows=[];quarantine=[]
    for i,j in sorted(pairs|neighbors|ordered):
        a,b=english.iloc[i],english.iloc[j]
        same=a.id_noticia==b.id_noticia
        jac=len(grams[i]&grams[j])/len(grams[i]|grams[j])
        if not(dev[i] and dev[j]):
            if not same and jac>=.6:quarantine.append([a.id_version,b.id_version,'review'])
            continue
        cos=float(X[pos[i]].multiply(X[pos[j]]).sum())
        rows.append(dict(A=a.id_version,B=b.id_version,same_story=int(same),lsh=int((i,j) in pairs),adjacent=int((i,j) in ordered),
           normalized_equal=int(hashs[i]==hashs[j]),title_changed=int(a.titular!=b.titular),jaccard=jac,cosine=cos))
    out=pd.DataFrame(rows)
    # Select operating point against known story IDs only on train; true event identity is still unknown.
    training=set(english.loc[english.stage.eq('train'),'id_version'])
    tr=out[out.A.isin(training)&out.B.isin(training)]
    grid=[]
    for cutoff in [.20,.35,.50,.65,.80,.90,.95,.98,.99]:
        y=tr.same_story.eq(1); z=tr.jaccard.ge(cutoff)
        tp=(y&z).sum(); fp=((~y)&z).sum();fn=(y&~z).sum()
        grid.append(dict(cutoff=cutoff,tp=tp,fp=fp,fn=fn,F1=2*tp/(2*tp+fp+fn)))
    save(grid,DIA/'thresholds.csv')
    save(out.groupby(['same_story',pd.cut(out.jaccard,np.linspace(0,1,21),include_lowest=True).rename('bin')],observed=False).size().reset_index(name='count'),DIA/'pairs_hist.csv')
    picks=pd.concat([out[out.same_story.eq(0)].nlargest(6,'jaccard'),out[out.same_story.eq(1)].nsmallest(5,'jaccard'),
        out[out.same_story.eq(1)].nlargest(4,'jaccard'),out[out.title_changed.eq(1)&out.same_story.eq(1)].head(2)]).drop_duplicates()
    save(picks,DIA/'pairs_sample.csv')
    save(pd.DataFrame(quarantine,columns=['A','B','status']),DIA/'review_crossing.csv')
    js(DIA/'duplication.json',dict(documents=len(ix),n_candidates=len(out),same=int(out.same_story.sum()),
       lsh=int(out.lsh.sum()),exact=int(out.normalized_equal.sum()),revisions=int(out.adjacent.sum()),
       suspicious=len(quarantine),different_max=out[out.same_story.eq(0)].jaccard.max()))
    print((DIA/'duplication.json').read_text())
if __name__=='__main__':
    c,cal=data()
    describe(c); op=optech(c)
    split(op,cal);audit_pairs(op)

