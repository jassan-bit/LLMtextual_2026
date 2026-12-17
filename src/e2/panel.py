"""Private English forms only. Never read responses, mappings, or the B packet."""
import json,re,hashlib,sys
from pathlib import Path
import fitz,pandas as pd,numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from . import OUT
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(path,i):
    d={};key=None
    with fitz.open(path) as f:
        header=f[0].get_text().splitlines()
        assert header[0].startswith('D1-%03d'%i)
        if i<=7:
            day=str((pd.Timestamp('2024-11-08')+pd.Timedelta(weeks=i-1)).date())
            assert header[1].startswith(pd.Timestamp(day).strftime('%d ')+('NOV' if i<=4 else 'DIC')+' 2024')
            d['T000']=header[0].split('/',1)[1].strip()
        else:day=header[0][-10:];pd.Timestamp(day)
        for page in f:
            if i<=7 and 'The MIT License (MIT)' in page.get_text():continue
            key=None
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        x,y=span['bbox'][:2];t=span['text'].strip()
                        if y<76 or y>page.rect.height-60:continue
                        if (i!=7 and x>45) or not t:continue
                        if x<45 and re.fullmatch('[ST][0-9]{3}',t):
                            if t in d:raise ValueError((i,t))
                            key=t;d[t]=''
                        elif i==7 and x<45:key=None
                        elif key:d[key]=(d[key]+' '+t).strip()
    assert list(d)==['T000']+[f'S{j:03}' for j in range(1,len(d))] and all(d.values()),i
    return day,d
def comparisons(ref,docs):
    text=[' '.join(s.values()).lower() for s in ref+docs]
    z=TfidfVectorizer(stop_words='english',ngram_range=(1,2),sublinear_tf=True).fit_transform(text)
    sim=(z[17:]@z.T).toarray()
    def shingles(t):
        w=re.findall(r'\w+',t)
        return set(zip(*[w[i:] for i in range(9)]))
    grams=list(map(shingles,text))
    rows=[]
    for i,t in enumerate(text[17:]):
        for j,u in enumerate(text):
            if j>=17+i:continue
            hits=len(grams[17+i]&grams[j])
            overlap=hits/max(1,min(len(grams[17+i]),len(grams[j])))
            refnum=j+310 if j<17 else 328+j-17
            link=bool((j<24) and re.search(r'(?:newsletter\s*#?|newsletters?/|\[#)'+str(refnum)+r'\b',t))
            rows.append(dict(doc=i+1,other=j+1 if j<17 else j-16,panel='E1' if j<17 else 'D1',cos=sim[i,j],shared9=hits,overlap=overlap,link=link,exact=t==u,flag=link or overlap>=.05 or sim[i,j]>=.35 or t==u))
    return pd.DataFrame(rows)
def run(folder):
    hist=folder/'validation_17.json'
    assert digest(hist)=='2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6'
    ref=list(json.loads(hist.read_text()).values());assert len(ref)==17
    src=pd.read_csv('protocol/c3/sources.csv')
    dates=json.loads((folder/'times.json').read_text()) if (folder/'times.json').exists() else {}
    rows=[];docs={}
    for i in range(1,51):
        uid=f'D1-{i:03}';p=folder/(uid+'.pdf');day,d=parse(p,i)
        agency='OP' if i<=7 else 'DOJ' if i<=20 else '|'.join(sorted(set(src.loc[src.day==day,'source'])))
        rows.append(dict(doc=i,day=day,source=agency,segments=len(d)-1,stored=dates.get(uid,''),pdf=digest(p)))
        docs[uid]=d
    m=pd.DataFrame(rows)
    assert m.pdf.nunique()==50 and m.tail(30).segments.sum()==611
    a=comparisons(ref,list(docs.values()))
    for group in ('E1','D1'):
        idx=a[(a.panel==group)&a.flag]
        m[group]=m.doc.isin(set(idx.doc)|(set(idx.other) if group=='D1' else set()))
    m.to_csv(folder/'audit.csv',index=False);a.to_csv(folder/'pairs.csv',index=False)
    (folder/'panel.json').write_text(json.dumps(docs,ensure_ascii=False))
    m.assign(year=m.day.str[:4]).groupby(['year','source']).size().rename('n').to_csv(OUT/'composition.csv')
    report=dict(n=len(m),segments=int(m.segments.sum()),historical_flags=int(m.E1.sum()),within_flags=int(m.D1.sum()),either=int((m.E1|m.D1).sum()),duplicates=int(a.exact.sum()),pretraining='unknown',certified=0)
    print(report,m.source.value_counts().to_dict(),m.segments[:7].tolist())
    print(a.query('flag').groupby('panel').size())
    (OUT/'overlap.json').write_text(json.dumps(report,indent=2)+'\n')
    a[a.panel=='E1'].pivot(index='doc',columns='other',values='flag').astype(int).to_csv(OUT/'flags.csv')
if __name__=='__main__':run(Path(sys.argv[1]))
