from phase3e.graph import *
from .web import D,P,O,tag
def run(src):
 a=pd.read_csv(O/"audit.csv").fillna("")
 a["episode"]=a.source+"-"+a.day.str[:4]
 a.loc[a.series.isin(["directed","authority"]),"episode"]=""
 docs={r.id:(P/"text"/r.id).read_text() for r in a.itertuples() if r.sha}
 new=list(docs);n=len(new);pub={r.id:r for r in a.itertuples()}
 assert all(sha(s.encode())==pub[key].sha for key,s in docs.items())
 for p in sorted((D/"clean").glob("*.txt")):docs[p.stem]=p.read_text()
 prior=pd.read_csv('results/phase3d/inventory.csv').fillna('')
 for r in prior.itertuples():
  if r.sha256:docs[r.id]=(P.parent/'phase3d'/(r.id+'.txt')).read_text()
 for name in ['panel','validation_17']:
  for j,(key,r) in enumerate(json.load(open(P.parent/(name+'.json'))).items()):
   docs[key if name=='panel' else 'E1-%03d'%(j+1)]=' '.join(r.values())
 # Read only non-reserved English bodies from the verified CSV, with no model or human responses.
 assert sha(Path(src).read_bytes())==json.load(open('protocol/c3/lock.json'))['corpus']
 meta=pd.read_csv(D/'legacy.csv',dtype=str).fillna('')
 keep=meta.index[(meta.dia_publicacion_reportado.str[:4].between('2015','2024'))&(meta.idioma=='en')&(meta.cuerpo_completo_verificado=='1')]
 hist=pd.read_csv(src,usecols=['id_version','texto_entregado'],dtype=str,skiprows=lambda i:i!=0 and i-1 not in keep).fillna('')
 assert set(hist.id_version)==set(meta.loc[keep].id_version)
 for r in hist.itertuples():docs['H'+sha(r.id_version.encode())[:12]]=r.texto_entregado
 keys=list(docs);s=[normalized(x) for x in docs.values()];N=len(keys)
 print(n,N,len(hist),flush=True)
 v=TfidfVectorizer(sublinear_tf=True,ngram_range=(1,2),dtype=np.float32).fit_transform(s)
 cos=np.clip((v[:n]@v.T).toarray(),0,1)
 # Exact nine-word containment for every pair using an inverted index on new captures.
 from hashlib import blake2b
 count=np.zeros((n,N),dtype=np.int32);sizes=[];posting=defaultdict(list)
 for j,t in enumerate(s):
  g=grams(t,9);sizes.append(len(g))
  for w in g:
   h=hash(w)
   for i in posting.get(h,()):count[i,j]+=1
   if j<n:posting[h].append(j)
 del posting
 cont=count/np.maximum(1,np.minimum.outer(sizes[:n],sizes))
 names=[entities(t) for t in docs.values()];freq=Counter(z for ss in names for z in ss)
 names=[{x for x in group if 2<=freq[x]<=9} for group in names]
 dockets=[cases(t) for t in docs.values()]
 known='BitConnect|OneCoin|BitClub Network|BTC-e|Mt. Gox|Cryptsy|Bitfinex|FTX|BlockFi|Celsius|QuadrigaCX|Cryptobravos|Trade Coin Club|HashFlare|Helix|Bitcoin Fog|Coinseed|AurumXchange|AirBit Club|Silk Road|ChipMixer|Bitcoin Maven|BitMEX|PlusToken|Roger Ver|Gemini Earn|Bitstamp|Bitcoin Savings and Trust|Bitcoin Funding Team|HyperFund|My Big Coin|Welcome to Video|Samourai Wallet|BitClout|Colonial Pipeline|My7Network|Coin.mx|Genesis Global Capital'
 aliases=[set(re.findall(r'\b(?:'+known.lower()+r')\b',t.lower())) for t in docs.values()]
 minhash={}
 def mh(i):
  if i not in minhash:
   g=grams(s[i],3);m=MinHash(num_perm=128,seed=1701);w=[' '.join(t).encode() for t in g]
   for k in range(0,len(w),1024):m.update_batch(w[k:k+1024])
   minhash[i]=m
  return minhash[i]
 graph=defaultdict(set,{k:set() for k in new});edges=[];lex=0
 for i in range(n):
  for j in range(i+1,N):
   matches=names[i]&names[j];org=aliases[i]&aliases[j];d=dockets[i]&dockets[j]
   similar=cos[i,j]>=.35 or cont[i,j]>=.05
   fam=bool(j<n and pub[keys[i]].episode and pub[keys[i]].episode==pub[keys[j]].episode)
   if not (similar or matches or d or org or fam):continue
   # Exact string check for all alerts
   if similar:lex+=1
   m=mh(i).jaccard(mh(j)) if similar else None
   if cont[i,j]>=.05:assert len(grams(s[i],9)&grams(s[j],9))==count[i,j]
   g=keys[i];h=keys[j];graph[g].add(h);graph[h].add(g)
   edges.append(dict(a=g,b=h,internal=j<n,cosine=round(float(cos[i,j]),6),nine=round(float(cont[i,j]),6),minhash128=m,lexical=similar,shared_entities=len(matches),shared_dockets=len(d),shared_aliases=len(org),episode_hint=fam,identical=docs[g]==docs[h],normalized=s[i]==s[j]))
 ed=pd.DataFrame(edges);ed.to_csv(P/'edges.csv',index=False)
 np.savez_compressed(P/'pairwise.npz',cosine=cos,nine=cont,keys=keys)
 print(ed[["lexical","identical","normalized","episode_hint"]].sum(),len(ed))
if __name__=="__main__":run(sys.argv[1])
