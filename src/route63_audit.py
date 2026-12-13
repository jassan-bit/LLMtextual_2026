"""Route 6.3. Hash-checked, development only. Never read private prose for ordinary rebuilds."""
import argparse
import csv
import itertools
import json
import re
from collections import Counter
from .common import PRO, SPL, TAB, RAW, RES, read, save, js, digest, sentences, pd
from .pilot_replay import summarize

OUT = RES/'route63'
STAGES = ('train','validation','calibration')
NEG = re.compile(r"\b(?:no|not|never|neither|nor|without)\b|n['’]t\b",re.I)
NAMES = ['Coinbase','Binance','Kraken','Bitfinex','MtGox','SEC','CFTC','DOJ','Tether','FTX','Federal Reserve']
NAME = re.compile(r'\b('+'|'.join(map(re.escape,NAMES))+r')\b',re.I)


def development():
    plan=read(PRO/'split_manifest.csv').set_index('stage')
    tables=[]
    for stage in STAGES:
        f=SPL/(stage+'.csv')
        assert digest(f)==plan.loc[stage,'sha256']
        t=read(f)
        assert len(t)==int(plan.loc[stage,'versions'])
        tables.append(t.assign(stage=stage))
    return pd.concat(tables,ignore_index=True)


def private_counts(dev):
    """Only use allowlisted, academic English Optech text after checking the frozen corpus."""
    fn=RAW/'corpus_btc_v1.csv'
    assert digest(fn)==next(l.split()[0] for l in (PRO/'input_hashes.sha256').read_text().splitlines() if l.endswith('data/corpus_btc_v1.csv'))
    keys=dev.set_index('id_version',verify_integrity=True)
    rows=[]
    with fn.open(encoding='utf-8-sig',newline='') as fh:
        for r in csv.DictReader(fh):
            vid=r['id_version']
            if vid not in keys.index:continue
            assert r['uso_texto']=='texto_academico' and r['idioma']=='en' and r['fuente_id']=='OP'
            assert r['sha256_version_textual']==keys.loc[vid,'sha256_version_textual']
            text=r['texto_entregado']
            terms=set(m.casefold() for m in NAME.findall(text))
            seq=sentences(text)
            rows.append(dict(version=vid,stage=keys.loc[vid,'stage'],sentences=len(seq),
                neg_hits=len(NEG.findall(text)),neg_sentences=sum(bool(NEG.search(s)) for _,_,s in seq),
                named_terms=len(terms),multi_terms=int(len(terms)>1)))
    assert len(rows)==len(dev)==len({r['version'] for r in rows})
    save(sorted(rows,key=lambda r:r['version']),OUT/'lexical.csv')


def crosscheck(dev, membership=None):
    """Return inter-partition overlaps. Economic events require a reviewed many-to-many mapping."""
    if membership is not None:
        if set(membership)!=set(dev.id_version):raise ValueError('Incomplete review')
        if any(not isinstance(v,(list,set,tuple)) or any(not str(t).strip() for t in v) for v in membership.values()):
            raise ValueError('Unresolved families')
    rows=[]
    for a,b in itertools.combinations(STAGES,2):
        x=dev[dev.stage==a];y=dev[dev.stage==b]
        row=dict(first=a,second=b,ordered=bool(x.date.max()<y.date.min()))
        for c in ['id_version','id_noticia','group_id','sha256_version_textual','canonical']:
            row[c]=len(set(x[c])&set(y[c]))
        row['economic_events']=None
        if membership is not None:
            def pool(t):return {e for vid in t.id_version for e in membership[vid]}
            row['economic_events']=len(pool(x)&pool(y))
        rows.append(row)
    return rows


def annotation(dev):
    folder=PRO/'annotation'
    ids=read(folder/'assignment.csv')
    refs=dev.set_index('id_version')
    counts=[]
    for role in 'AB':
        r=ids[ids.reader_slot==role]
        assert len(r)==r.version.nunique()==45
        blank=read(folder/f'reader_{role}.csv')
        assert len(blank)==225 and set(blank.packet)==set(r.packet)
        assert blank.grade.eq('').all() and not blank.duplicated(['packet','dimension']).any()
        for v in r.itertuples():
            assert v.text_hash==refs.loc[v.version,'sha256_version_textual'] and v.stage==refs.loc[v.version,'stage']
        assert (r['round']=='practice').sum()==5 and (r['round']=='double').sum()==40
        counts.append(r.version.tolist())
    assert set(counts[0])==set(counts[1]) and counts[0]!=counts[1]
    assert read(folder/'consensus.csv').consensus.eq('').all()
    return {'practice':5,'double':40,'readers_assigned':None,'adjudicated_in_forms':0}


def pilot(dev):
    base=RES/'pilot'
    logs=[json.loads(l) for l in (base/'requests.jsonl').read_text().splitlines()]
    valid=dev[dev.stage=='validation'].set_index('id_version')
    assert len({(r['version'],r['window'],r['run']) for r in logs})==len(logs)
    for r in logs:
        assert r['stage']=='validation' and r['model']=='B1' and r['version'] in valid.index
        assert r['text_hash']==valid.loc[r['version'],'sha256_version_textual']
        assert r['group']==valid.loc[r['version'],'group_id']
        assert r['protocol_sha256']==digest(PRO/'pilot_e1.json')
    main=[r for r in logs if r['run']=='main']
    ctl=[r for r in logs if r['run']=='control']
    assert len(main)+len(ctl)==len(logs)
    ref={r['request_hash']:r['output_hash'] for r in main}
    docs=summarize(logs,False)
    given=json.loads((base/'summary.json').read_text())
    vals=dict(documents=len(docs),requests=len(main),control=len(ctl),
        bad_windows=int(docs.bad_windows.sum()),valid_documents=int(docs.valid.sum()),
        at_limit=sum(r['stop']=='límite' for r in main),eos=sum(r['stop']=='EOS' for r in main),
        same_raw=sum(ref[r['request_hash']]==r['output_hash'] for r in ctl),
        tokens_in=sum(r['input_tokens'] for r in main),tokens_out=sum(r['output_tokens'] for r in main),
        fenced=sum(r['fenced'] for r in main),key_absent=sum(r['field_names_present']==0 for r in main),
        invalid_dimensions=int(docs.n_invalid.sum()))
    assert all(given[k]==v for k,v in vals.items()),(given,vals)
    assert given['S'] is None and len(valid)==len(docs)
    vals.update(affected_documents=int((docs['limit']>0).sum()),S=None,events_f1=None,semantic_support=None)
    return vals


def run(private=False):
    OUT.mkdir(exist_ok=True)
    dev=development()
    if private:private_counts(dev)
    x=read(OUT/'lexical.csv')
    assert len(x)==x.version.nunique()==len(dev) and set(x.version)==set(dev.id_version)
    checks=read(TAB/'documents.csv').set_index('version')
    assert all(checks.loc[r.version,'sentences']==r.sentences for r in x.itertuples())
    assert dict(zip(x.version,x.stage))==dict(zip(dev.id_version,dev.stage))
    history=read(SPL/'lineage.csv')
    history=history[history.stage.isin(STAGES)&history.id_noticia.isin(dev.id_noticia)]
    en=history[history.idioma=='en']
    assert set(en[en.use=='primary'].id_version)==set(dev.id_version)
    assert en.groupby('id_noticia').owned.nunique().eq(1).all()
    crossing=en[en.stage!=en.owned]
    assert crossing.use.eq('revision_audit').all()
    save(crossing[['id_version','id_noticia','date','stage','owned','use']].sort_values('date'),OUT/'later_versions.csv')
    counts=[]
    for label in STAGES+('development',):
        t=x if label=='development' else x[x.stage==label]
        cohort=dev[dev.id_version.isin(t.version)]
        line=en[en.id_noticia.isin(cohort.id_noticia)]
        counts.append(dict(stage=label,docs=len(t),sentences=t.sentences.sum(),with_neg=(t.neg_hits>0).sum(),
            hits=t.neg_hits.sum(),neg_sentences=t.neg_sentences.sum(),multi=t.multi_terms.sum(),
            stories_revised=(line.groupby('id_noticia').size()>1).sum(),revisions=len(line)-len(cohort),
            crossing=(line.groupby('id_noticia').stage.nunique()>1).sum()))
    save(counts,OUT/'development.csv')
    overlaps=crosscheck(dev)
    assert all(r['ordered'] and not any(r[c] for c in ['group_id','canonical','id_version','sha256_version_textual','id_noticia']) for r in overlaps)
    save(overlaps,OUT/'crossings.csv')
    d=dict(pilot=pilot(dev),annotation=annotation(dev),economic_families=None,
           measured_facts=None,missing_fact_fields=None,cross_sentence_episodes=None,confirmed_republications=None)
    js(OUT/'audit.json',d)
    return d


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--private',action='store_true')
    print(run(parser.parse_args().private))


def episode_profile(reviewed):
    """On a private copy. A missing field is not an adjudicated empty episode list.
    Each row is a completed document, with five grade labels and episode records.
    """
    if not reviewed or len({r['id'] for r in reviewed})!=len(reviewed):
        raise ValueError('Empty or duplicated set')
    if any(r.get('adjudicated') is not True or r['stage'] not in ('validation','train')
           or not isinstance(r.get('episodes'),list) for r in reviewed):
        raise ValueError('Unreviewed documents')
    counts=[];missing=Counter()
    for row in reviewed:
        events=row['episodes']
        if any(e['dimension'] not in 'MCLRU' or not e['actor'] or not e['sentence_ids']
               or not isinstance(e['missing_fields'],list) or type(e['negated']) is not bool for e in events):
            raise ValueError('Incomplete episode metadata')
        if len({e['episode_id'] for e in events})!=len(events):raise ValueError('Duplicated annotation ID')
        for e in events:missing.update(set(e['missing_fields']))
        counts.append(dict(id=row['id'],episodes=len(events),actors=len({e['actor'] for e in events}),
                       negated=sum(e['negated'] for e in events),
                       cross_sentence=sum(len(set(e['sentence_ids']))>1 for e in events),
                       **{d:sum(e['dimension']==d for e in events) for d in 'MCLRU'}))
    return {'documents':counts,'missing':dict(missing)}

