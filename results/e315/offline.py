"""Private E3.15 replay, offline. Only aggregate files are written."""
import csv,io,sys,hashlib,json,tempfile,zipfile,getpass,warnings,re,random,math,time
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'lib'))
if not (HERE/'lib').exists():
    sys.path[:0]=[str(HERE.parents[1]/p) for p in ['scripts','src/e2']]
from verify_adj import verify,unlock,unwrap,AESGCM,HKDF,hashes
from audit_sealed import audit,sha,check,REVS
LEX=[r'price|volatility',r'default|counterparty',r'liquidity|withdrawals',r'court|regulat',r'uncertain|may lose']
RULES=[
 r'\b(?:BTC|bitcoin)\b.{0,60}\b(?:price|value)\b.{0,40}\b(?:fell|rose|dropped)\b.{0,20}\d',
 r'\b(?:failed to (?:repay|return|deliver)|defaulted on)\b.{0,80}\b(?:funds|loan|bitcoin|BTC)\b',
 r'\b(?:payments?|withdrawals?)\b.{0,70}\b(?:blocked|failed|suspended)\b.{0,60}\b(?:reserves|liquidity|capacity)\b',
 r'\b(?:CFTC|SEC|FTC|court|DOJ)\b.{0,90}\b(?:charged|ordered|convicted|sentenced|filed)\b',
 r'\b(?:could|might|may)\b.{0,60}\b(?:lose funds|lose money|loss of funds)\b']
DIMS='MCLRU'
ARCHIVE='5868b20cbca4bd1581750818511b5dc8cb72b4386dbc55ad0684d15f3c732646'
def load_private(folder,private,phrase):
    keys=unwrap((folder/'sobre_R1.bin').read_bytes(),unlock(private,phrase))
    verify(folder,keys)
    def dec(name,key):
        p=folder/name;b=p.read_bytes()
        return json.loads(AESGCM(key).decrypt(b[:12],b[12:],p.name.encode()))
    a,b,l=[keys[k+'.key'] for k in ('A','B','link')]
    key=HKDF(algorithm=hashes.SHA256(),length=32,salt=hashlib.sha256((folder/'phase3/queue.enc').read_bytes()).digest(),info=b'D1-R1/ADJ/v1').derive(a+b+l)
    ref=dec('phase3/reference-v1.enc',key)['rows']
    mapping=dec('link.enc',l)['mapping']
    A=dec('records.enc',a)
    B={}
    for i in range(1,51):
        x=dec(f'reading-b/B-{i:06}.enc',b);B[mapping[x['id']]]=x
    docs={mapping[x['id']]:x for x in dec('B.enc',b)}
    return ref,A,B,docs
def controls(docs):
    out={}
    for u in sorted(docs):
        doc=docs[u];s=doc.get('sentences',{})
        if not isinstance(s,dict) or not all(isinstance(x,str) for x in s.values()):return {}
        text=' '.join([str(doc.get('title',''))]+[s[k] for k in sorted(s)])
        for j,k in enumerate(DIMS):
            out[u,k]=(int(bool(re.search(LEX[j],text,re.I) and re.search(r'bitcoin|\bBTC\b',text,re.I))),int(bool(re.search(RULES[j],text,re.I))))
    bits=''.join(str(n) for k in DIMS for u in sorted(docs) for n in out[u,k])
    return out if sha(bits.encode())=='2fe90da92ae2bf25d71ab2eac67cec7ec1d8be83e3589db41d8f9ea8e2f80bf1' else {}
def error(y,p):
    if p==y:return 'ok'
    if y==-1:return 'E01'
    if p==-1:return 'E02'
    return 'E03' if p>y else 'E04'
def assemble(rows,ref,A,B,docs,meta):
    grouped=defaultdict(list)
    for r in rows:
        q=r['id'];v=r['value']
        check(v['stop']=='EOS' and v['schema'] and v['complete'] and v['syntax'])
        check(''.join(x['dimension'] for x in v['verified'])==DIMS)
        grouped[q['doc'],q['model'],q['arm']].append(v['verified'])
    check(len(grouped)==300)
    grid={};flags=Counter()
    for (u,m,a),windows in grouped.items():
        for i,k in enumerate(DIMS):
            c=ref[u]['cells'][k];y=c['grade']
            ans=[w[i] for w in windows]
            p=max(x['grade'] for x in ans)
            eps=[e for x in ans for e in x['episodes']]
            uniq={json.dumps(e,sort_keys=True):e['grade'] for e in eps}
            check(max(uniq.values(),default=-1)==p)
            code=error(y,p)
            ids=set()
            for e in eps:
                check(len(e['sentence_ids'])==len(e['quotes'])>0)
                if e['grade']==p:ids.update(e['sentence_ids'])
            quotes=' '.join(s for e in eps for s in e['quotes'])
            tag=m+'/'+a[-2:]
            for name,rx in [('asset',r'\b(?:BTC|bitcoin)\b'),('negation',r'\b(?:no|not|never|without|denied)\b'),('conditional',r'\b(?:may|might|could|would|proposed|alleged)\b')]:
                if re.search(rx,quotes,re.I):flags[tag,code,name]+=1
            if p==0:flags[tag,code,'explicit_zero_to_review']+=1
            if len(windows)>1:flags[tag,code,'multiwindow']+=1
            if y>=0 and p>=0:
                for label,n in [('intersection',len(ids&set(c['segments']))),('selected',len(ids)),('reference',len(set(c['segments'])))]:
                    flags[tag,'evidence',label]+=n
            grid[u,k,tag]=dict(doc=u,dim=k,system=tag,revision=REVS[m],human_A=A[u]['answer'][k],human_B=B[u]['answer'][k],truth=y,reference=c,original=p,answers=ans,valid=True,exact=p==y,code=code,absolute=abs(p-y) if min(p,y)>=0 else None,windows=len(windows),source_text=docs[u]['sentences'],metadata=meta[u])
    check(len(grid)==1500 and Counter(x['code'] for x in grid.values())==Counter(ok=178,E01=941,E02=37,E03=45,E04=299))
    return grid,flags
def gates(pred,ctl):
    result={}
    for tag,b in pred.items():
        for i,code in enumerate(['C6','C7']):
            if ctl is not None:
                result[tag,code+'-AND']=b and ctl[i]
                result[tag,code+'-OR']=b or ctl[i]
    for a in ['B1','B2']:
        votes=sum(pred[m+'/'+a] for m in ['B1','B2','B3'])
        for j in [2,3]:result['ALL/'+a,'C8-'+str(j)]=votes>=j
    return result
def evaluate(grid,ctl,meta):
    counters=defaultdict(lambda:defaultdict(Counter))
    for u in sorted(meta):
        for k in DIMS:
            group=meta[u]['cluster'];source=meta[u]['source']
            labels={t:grid[u,k,t]['original'] for t in (m+'/'+a for m in ['B1','B2','B3'] for a in ['B1','B2'])}
            y=grid[u,k,'B1/B1']['truth'];truth=y>=0
            pred={t:g>=0 for t,g in labels.items()}
            for (tag,rule),v in gates(pred,ctl.get((u,k))).items():
                original=tag.replace('ALL','B1');before=pred[original]
                f=counters[tag,rule][group]
                f['p']+=truth;f['n']+=not truth
                f['tp']+=v and truth;f['tn']+=not v and not truth
                f['dp']+=(int(v)-int(before))*int(truth);f['dn']+=(int(before)-int(v))*int(not truth)
                f['keep']+=v==before==truth;f['lost']+=before==truth and v!=truth
                f['fixed']+=before!=truth and v==truth;f['wrong']+=before!=truth and v!=truth
                f['severe_new_miss']+=y==3 and before and not v
                if not tag.startswith('ALL') and before and v and truth:
                    f['num']+=1;f['abs']+=abs(y-labels[tag])
                if v and not before:f['added_no_grade']+=1
                for field,amount in [('p',truth),('n',not truth),('dp',(int(v)-int(before))*int(truth)),('dn',(int(before)-int(v))*int(not truth))]:
                    f[source+'_'+field]+=amount
    return counters
def analyze(counters):
    out=[]
    for (tag,rule),blocks in sorted(counters.items()):
        check(len(blocks)==43)
        total=Counter()
        for c in blocks.values():total.update(c)
        check(total['p']==81 and total['n']==169 and sum(total[k] for k in ('keep','lost','fixed','wrong'))==250)
        def delta(p,n,a,b):return .5*(a/p+b/n) if p and n else None
        keys=('p','n','dp','dn')
        m=[tuple(v[h] for h in keys) for _,v in sorted(blocks.items())]
        tot=[total[k] for k in keys]
        def minus(x):return delta(*(a-b for a,b in zip(tot,x)))
        loo=[minus(x) for x in m]
        sources={k[:-2] for k in total if k.endswith('_p')}
        loso=[minus([total[s+'_'+k] for k in keys]) for s in sources]
        rng=random.Random(1701);draw=[]
        for _ in range(10000):
            v=delta(*map(sum,zip(*rng.choices(m,k=len(m)))))
            if v is not None:draw.append(v)
        draw.sort()
        def q(p):
            if len(draw)!=10000:return None
            t=p*(len(draw)-1);i=int(t)
            return draw[i]+(t-i)*(draw[i+1]-draw[i])
        def span(a):return [min(a),max(a)] if a and None not in a else [None,None]
        out.append(dict(base=tag,rule=rule,**{k:total[k] for k in ['tp','tn','keep','fixed','lost','wrong','severe_new_miss','added_no_grade']},BA=.5*(total['tp']/81+total['tn']/169),change=delta(*tot),low=q(.025),high=q(.975),failed=10000-len(draw),family_range=span(loo),source_range=span(loso),MAE_common=total['abs']/total['num'] if total['num'] else None))
    return out
def main():
    from tkinter import Tk,filedialog
    warnings.simplefilter('error',getpass.GetPassWarning)
    root=Tk();root.withdraw()
    def pick(title,pattern):
        x=filedialog.askopenfilename(title=title,filetypes=[('Archivo',pattern)])
        if not x:sys.exit('Cancelado.')
        return Path(x)
    archive=pick('Verificador_E2_Windows.zip original','*.zip')
    check(sha(archive.read_bytes())==ARCHIVE)
    keyfile=pick('PRIVADO_D1_R1.json local','*.json')
    root.destroy()
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(archive) as z:
        folder=Path(tmp)
        with zipfile.ZipFile(io.BytesIO(z.read('D1_R1_ADJ_v1.zip'))) as d:
            d.extractall(folder)
        for n in z.namelist():
            if n.startswith('sealed/') and n.endswith('.enc'):z.extract(n,folder)
        ref,A,B,docs=load_private(folder,keyfile,getpass.getpass('Frase de D1 (oculta): '))
        rows=audit(folder/'sealed',bytes.fromhex(getpass.getpass('Clave hexadecimal de E2 (oculta): ').strip()))
    meta={r['doc']:r for r in csv.DictReader((HERE/'membership.csv').open()) if r['panel']=='FULL'}
    grid,flags=assemble(rows,ref,A,B,docs,meta)
    ctl=controls(docs)
    if not ctl:print('Texto no equivalente para los controles. Se calcula solo C8 y el diagnostico.')
    comparisons=analyze(evaluate(grid,ctl,meta))
    with (HERE/'limits.csv').open() as f:
        limits={(r['base'],r['rule']):r for r in csv.DictReader(f) if r['panel']=='FULL'}
    for v in comparisons:
        b=limits[v['base'],v['rule']]
        for k,x in [('BA',v['BA']),('TP',v['tp']),('FP',169-v['tn'])]:
            check(float(b[k+'_lo'])-1e-8<=x<=float(b[k+'_hi'])+1e-8)
    target=HERE/('E315_agregados_'+time.strftime('%Y%m%d_%H%M%S')+'.json')
    with target.open('x',encoding='utf8') as f:
        json.dump(dict(controls_verified=bool(ctl),comparisons=comparisons,counts=[[*k,int(v)] for k,v in sorted(flags.items())]),f,indent=2,allow_nan=False)
    print('OK. Solo agregados guardados en',target.name)
if __name__=='__main__':
    try:main()
    except Exception as exc:
        print('No se completo la verificacion. Comprueba ZIP, claves y archivos. Tipo:',type(exc).__name__)
        sys.exit(1)
