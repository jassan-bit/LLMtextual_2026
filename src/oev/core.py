"""Episode-level OEV, no model calls. Reference order NE,0,1,2,3."""
import re
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit,logit
from replication.verifier import fit,predict_heads

DIMS='MCLRU'
def segment(text):
    if not isinstance(text,str) or not text.strip():raise ValueError('empty document')
    lines=[s.strip() for s in text.splitlines() if s.strip()]
    return {f'S{i:03d}':s for i,s in enumerate(lines,1)}

def cite(doc,record):
    ids=record.get('ids')
    quotes=record.get('quotes')
    if not isinstance(ids,list) or not ids or not isinstance(quotes,list) or len(ids)!=len(quotes):return False
    if not all(isinstance(i,str) and re.fullmatch('S[0-9]{3,}',i) and i in doc for i in ids):return False
    return len(set(ids))==len(ids) and all(isinstance(q,str) and q.strip() and q in doc[i] for i,q in zip(ids,quotes))

def features(z,dim,g):
    if dim not in tuple(DIMS) or type(g)!=int or g not in range(4):raise ValueError('schema')
    z=np.asarray(z,float)
    if z.ndim!=1 or not z.size or not np.isfinite(z).all():raise ValueError('embedding')
    return np.r_[z,np.eye(5)[DIMS.index(dim)],np.eye(4)[g]]

def calibrated(heads,T=1):
    x=np.asarray(heads,float)
    if x.ndim!=2 or x.shape[1]!=4 or not np.isfinite(x).all() or np.any((x<0)|(x>1)) or not np.isfinite(T) or T<=0:
        raise ValueError('invalid conditional probabilities or temperature')
    return expit(logit(x)/T)

def temperature(heads,y):
    # Held-out episodes from separate development families. Shared scalar.
    y=np.asarray(y)
    if y.shape!=(len(heads),) or not np.isin(y,range(-1,4)).all() or len(set(y))<2:raise ValueError('support')
    mask=y[:,None]>=np.arange(-1,3)
    target=y[:,None]>=np.arange(4)
    def loss(logT):
        p=calibrated(heads,np.exp(logT))
        return -np.log(np.clip(np.where(target,p,1-p)[mask],1e-12,1)).mean()
    opt=minimize_scalar(loss,bounds=(-3,3),method='bounded')
    if not opt.success:raise ValueError('calibration failed')
    return float(np.exp(opt.x))

def pool(heads,contradictions,T=1,penalty=0):
    a=calibrated(heads,T)
    c=np.asarray(contradictions,float)
    if c.shape!=a.shape or not len(a) or not np.isfinite(c).all() or np.any((c<0)|(c>1)) or not np.isfinite(penalty) or penalty<0:
        raise ValueError('independent contradiction checks required')
    q=np.cumprod(a*np.exp(-penalty*c),axis=1)
    Q=q.max(0)
    return q,Q,-np.diff(np.r_[1.,Q,0.])

def decide(doc,records,weights,*,reason='',tau=.5,margin=.1,T=1,penalty=0):
    """One dimension per call. Review and invalid never masquerade as NE."""
    if not 0<tau<1 or not 0<=margin<min(tau,1-tau):raise ValueError('cutoff')
    if not records:return {'status':'NE' if reason.strip() else 'invalid','reason':reason}
    if any(not cite(doc,r) for r in records) or len({r['dimension'] for r in records})!=1:return {'status':'invalid'}
    records=sorted(records,key=lambda r:min(int(x[1:]) for x in r['ids']))
    z=np.stack([features(r['embedding'],r['dimension'],r['grade']) for r in records])
    q,Q,mass=pool(predict_heads(z,weights),[r['contradiction'] for r in records],T,penalty)
    g=int((Q>=tau).sum())-1
    out=dict(mass=mass.tolist(),margin=float(abs(Q-tau).min()))
    if out['margin']<margin:return dict(out,status='review')
    if g<0:return dict(out,status='NE' if reason.strip() else 'review',reason=reason)
    e=records[int(np.argmax(q[:,g]))]
    return dict(out,status='graded',grade=g,ids=e['ids'],quotes=e['quotes'])

def extract(doc,packets,weights,**params):
    if set(packets)!=set(DIMS):raise ValueError('five signals required')
    out={}
    for d,p in packets.items():
        if any(r['dimension']!=d for r in p['records']):raise ValueError('wrong dimension')
        out[d]=decide(doc,p['records'],weights,reason=p.get('reason',''),**params)
    return out
