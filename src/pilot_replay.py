"""Replay window diagnostics from local raw output, or aggregate shareable metadata without inference."""
from .common import *
from .pilot_metrics import audit_window,INVALID,merge
from itertools import combinations
import statistics
P=RES/'pilot'
def share(mid='B1',partial=False):
    from .pilot_run import rawdocs,sha
    meta,docs=rawdocs()
    seen=set();tech=[];full={}
    raw=RAW/('val_'+mid+'.jsonl')
    grouped={}
    for line in raw.read_text().splitlines():
        r=json.loads(line)
        k=(r['version'],r['window']);v,w=k
        assert r['stage']=='validation' and meta.loc[v,'group_id']==r['group']
        assert sha(r['raw'])==r['output_hash'] and r['text_hash']==meta.loc[v,'sha256_version_textual']
        assert (r['run'],k) not in seen
        seen.add((r['run'],k))
        doc=docs[v];a,b=map(int,r['span'].split('-'))
        src={q:doc[q] for q in ['T000']+list(doc)[a:b+1]}
        verdict=audit_window(r['raw'],src)
        if r['run']=='main':
            full[k]=r
            grouped.setdefault(v,[]).append((w,verdict))
        permitted={key:t for key,t in r.items() if key not in ['raw','review']}
        key_count=sum(('"' + key + '"') in r['raw'] for key in ('dimension','grade','justification','missing_fact','episodes'))
        permitted.update(status=verdict['status'],grades=verdict['grades'],errors=verdict['errors'],
                         field_names_present=key_count,
                         fenced_close=r['raw'].rstrip().endswith(chr(96)*3),
                         literal=verdict['literal'],citations=verdict['citations'],fenced=r['raw'].lstrip().startswith('```'),
                         whitespace_only=not bool(r['raw'].strip()),support=None,episode_count=len(verdict['events']))
        if r['run']=='control':
            ref=full[k]
            assert r['request_hash']==ref['request_hash']
            eq=ref['review'] is not None and r['review'] is not None
            permitted.update(same_raw=r['raw']==ref['raw'],same_structure=ref['review']==r['review'] if eq else None,
                             same_status=verdict['status']==audit_window(ref['raw'],src)['status'])
        tech.append(permitted)
    records=[]
    for v,vals in grouped.items():
        if len(vals)!=next(r['nwindows'] for r in tech if r['version']==v):continue
        item=merge([a for _,a in sorted(vals)])
        records.append(dict(id=v,stage='validation',group=meta.loc[v,'group_id'],text_hash=meta.loc[v,'sha256_version_textual'],
            grades=item['grades'],date=meta.loc[v,'date'],events=item['events'],episodes=item['episodes'],support=[None]*5))
    if not partial:
        assert len(records)==17 and len(tech)==32
        with (RAW/'val_consolidated.json').open('w') as f:json.dump(records,f,ensure_ascii=False)
        (P/'requests.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in tech))
    return tech
def summarize(log,persist=True):
    r=pd.DataFrame(log)
    df=r.query("run=='main'").copy()
    check=r.query("run=='control'")
    assert df.stage.eq('validation').all()
    assert not df.duplicated(['model','version','window']).any()
    docs=read(TAB/'documents.csv').set_index('version')
    plan=read(TAB/'segments.csv').query("particion=='validation'").set_index('version')
    batches=df.drop_duplicates('batch')
    items=[]
    for k,x in df.groupby('version'):
        if len(x)!=int(plan.loc[k,'ventanas']):continue
        assert set(x.span)==set(plan.loc[k,'rangos'].split())
        assert x.request_hash.str.len().eq(64).all()
        gs=merge([dict(grades=t,events=[]) for t in x.grades])['grades']
        items.append(dict(version=k,group=x.group.iloc[0],date=docs.loc[k,'date'],words=docs.loc[k,'words'],
            sentences=docs.loc[k,'sentences'],windows=len(x),input_tokens=x.input_tokens.sum(),output_tokens=x.output_tokens.sum(),
            bad_windows=(x.status!='válida').sum(),limit=(x.stop=='límite').sum(),n_invalid=gs.count(INVALID),
            valid=int(INVALID not in gs),service_s=x.drop_duplicates('batch').batch_sec.sum(),
            share_s=(x.batch_sec/x.batch_n).sum(),**dict(zip(DIM,gs))))
    out=pd.DataFrame(items)
    if not persist:return out
    assert len(df)==29 and len(check)==3 and len(out)==17 and out.group.nunique()==17
    assert set(check.version)==set(df.query("batch==1").version)
    assert all(df.groupby('batch').size()==batches.set_index('batch').batch_n.sort_index())
    assert abs(out.share_s.sum()-batches.batch_sec.sum())<1e-4
    save(out.sort_values('date'),P/'documents.csv')
    save(r.drop_duplicates('batch')[['batch','run','batch_n','batch_sec','rss_kib','utc']],P/'batches.csv')
    data=dict(requests=len(df),documents=len(out),groups=out.group.nunique(),bad_windows=int(df.status.ne('válida').sum()),
         valid_documents=int(out.valid.sum()),invalid_dimensions=int(out.n_invalid.sum()),tokens_in=int(df.input_tokens.sum()),
         tokens_out=int(df.output_tokens.sum()),eos=int(df.stop.eq('EOS').sum()),at_limit=int(df.stop.eq('límite').sum()),
         blank=int(df.whitespace_only.sum()),fenced=int(df.fenced.sum()),literal=int(df.literal.sum()),citations=int(df.citations.sum()),
         closed=int((df.fenced & df.fenced_close).sum()),key_set=int(df.field_names_present.eq(5).sum()),
         key_absent=int(df.field_names_present.eq(0).sum()),fenced_with_eos=int((df.fenced&df.stop.eq('EOS')).sum()),
         main_sec=float(batches.batch_sec.sum()),p50=float(out.service_s.median()),p95=float(out.service_s.quantile(.95)),
         average=float(out.service_s.mean()),sd=float(out.service_s.std()),cv=float(out.service_s.std()/out.service_s.mean()),
         peak_gib=float(df.rss_kib.max()/1048576),control=len(check),same_raw=int(check.same_raw.sum()),
         comparable=int(check.same_structure.notna().sum()),same_schema=int(check.same_structure.sum()),
         same_status=int(check.same_status.sum()),control_sec=float(check.batch_sec.iloc[0]),retries=int(df.retries.sum()),
         grades_known=None,price=None,S=None)
    js(P/'summary.json',data)
    ms=read(PRO/'tokenizers.csv').iloc[:3]
    nd='NEst';unrun='Sin ejecutar'
    save([dict(model=m.modelo,revision=m.revision,stage='validation',documents=len(out) if i==0 else 0,groups=17 if i==0 else 0,
          runs=1 if i==0 else 0,S=nd if i==0 else unrun,SD='no aplica',CI95=nd,events_F1=nd,macro_F1=nd,ordinal_MAE=nd,
          coverage=round(sum(out[d].isin(list('0123')).sum() for d in DIM)/85,5) if i==0 else nd,
          quote_fidelity=data['literal']/data['citations'] if i==0 and data['citations'] else nd)
          for i,m in ms.iterrows()],P/'performance.csv')
    save([dict(model=m.modelo,revision=m.revision,stage='validation',input_tokens=data['tokens_in'] if i==0 else unrun,
          output_tokens=data['tokens_out'] if i==0 else unrun,p50_s=data['p50'] if i==0 else nd,p95_s=data['p95'] if i==0 else nd,
          RSS_GiB=data['peak_gib'] if i==0 else nd,cost_1000=nd,format_failures=data['bad_windows'] if i==0 else nd,
          retries=data['retries'] if i==0 else nd) for i,m in ms.iterrows()],P/'costs.csv')
    save([dict(left=a,right=b,difference=nd,CI95=nd,p=nd,p_holm=nd,delta=.02,versus_margin=nd,decision='Faltan modelos y referencia adjudicada') for a,b in combinations(ms.id,2)],P/'contrasts.csv')
    return data
if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('--raw',action='store_true')
    a=cli.parse_args()
    log=share() if a.raw else [json.loads(line) for line in (P/'requests.jsonl').read_text().splitlines()]
    print(summarize(log))

