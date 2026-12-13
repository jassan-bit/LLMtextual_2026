"""Only allowed technical derivatives may leave the Colab runtime."""
import base64,json,math,hashlib
from pathlib import Path
from .colab_session import SCOPE,ARMS,N,PLAN,SPECS,diagnose
from .common import SPL,read

REPO='jassan-bit/LLMtextual_2026'
API='https://api.github.com/repos/'+REPO

def trial_id(mid,arm):
    if mid not in SCOPE or arm not in ARMS:raise ValueError('Outside E1 scope')
    return mid+'_'+arm

def clean(mid,arm,result,rows):
    trial_id(mid,arm)
    if len(rows)!=N:raise ValueError('Incomplete arm')
    allowed=set(read(SPL/'validation.csv').id_version)
    safe=[]
    for raw in rows:
        identity=raw['identity']
        if identity['id'] not in allowed or identity['arm']!=arm or identity['model']!=mid or identity['stage']!='validation':
            raise ValueError('Cohort mismatch')
        a=diagnose(raw['raw'],raw['source'])
        grades=a['grades']
        if len(grades)!=5 or set(grades)-{'NE','0','1','2','3','⊥'}:raise ValueError('Grade')
        seconds=float(raw['seconds'])
        if seconds<0 or not math.isfinite(seconds):raise ValueError('Time')
        safe.append(dict(version=identity['id'],window=int(identity['window']),grades=grades,
               input_tokens=int(identity['input_tokens']),output_tokens=int(raw['output_tokens']),
               elapsed_s=round(seconds,5),peak_bytes=int(raw['peak_bytes']),
               output_sha256=hashlib.sha256(raw['raw'].encode()).hexdigest(),
               json=a['syntax'],schema=a['schema'],valid=a['reason']=='válida',
               stop='EOS' if raw['stop']=='EOS' else 'limit'))
    if {x['version'] for x in safe}!=allowed or len({(x['version'],x['window']) for x in safe})!=N:
        raise ValueError('Missing or repeated ID')
    return dict(plan=PLAN,model=mid,arm=arm,revision=SPECS.loc[mid,'revision'],stage='validation',
         grade_order='MCLRU',windows=len(safe),valid=sum(x['valid'] for x in safe),
         documents=len(allowed),valid_documents=int(result['valid_docs']),S=None,micro_F1=None,cost=None,rows=safe)

class Ledger:
    """Atomic create-only condition reservations. Never retry an incomplete block silently."""
    def __init__(self,credential):
        import requests,secrets
        self.__session=requests.Session()
        self.__session.headers.update({'Authorization':'Bearer '+credential,'Accept':'application/vnd.github+json'})
        self.nonce=secrets.token_hex(16)
        self.owned=set()
        info=self.__session.get(API,timeout=25,allow_redirects=False)
        if info.status_code!=200 or not info.json().get('private') or info.json()['full_name'].lower()!=REPO.lower():
            raise RuntimeError('Check repository read access and private visibility')
        if not info.json().get('permissions',{}).get('push'):raise PermissionError('Repository write access is required')

    def transfer(self,name,content=None):
        url=API+'/contents/results/colab/'+PLAN+'/'+name+'.json'
        if content is None:
            r=self.__session.get(url,params={'ref':'main'},timeout=25,allow_redirects=False)
            if r.status_code==404:return None
            if r.status_code!=200:raise RuntimeError('GitHub read '+str(r.status_code))
            return json.loads(base64.b64decode(r.json()['content']))
        raw=(json.dumps(content,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
        b=dict(message='E1 Colab · '+name,branch='main',content=base64.b64encode(raw).decode('ascii'))
        r=self.__session.put(url,json=b,timeout=40,allow_redirects=False)
        expect=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
        if r.status_code!=201 or r.json()['content']['sha']!=expect:raise RuntimeError('GitHub create '+str(r.status_code))
        print('GitHub',name,r.json()['commit']['sha'][:12],flush=True)

    def reservation_key(self,mid,arm):
        name=trial_id(mid,arm)
        key=name+'_reservation'
        if mid=='B1':
            history=self.transfer(key)
            if (history and history.get('runner')=='colab-playground-2026-12-13-B1'
                    and history.get('state')=='closed_before_inference' and history.get('attempts')==0
                    and history.get('model')==mid and history.get('arm')==arm
                    and history.get('plan')==PLAN and history.get('evidence')=='preflight.json'):
                audit=self.transfer('preflight')
                if (audit and audit.get('revision')=='93d4b074bcaaf33cd82853f1b2e96d9c1cf19a96'
                        and audit.get('attempts')==0 and audit.get('gpu_released') is True):
                    return name+'_gpu_reservation'
        return key

    def pending(self,mid,arm):
        name=trial_id(mid,arm)
        if self.transfer(name) is not None:return False
        reservation=self.transfer(self.reservation_key(mid,arm))
        if reservation is not None and reservation.get('runner')!=self.nonce:
            print(name,'reservada por otra sesión. Revisar antes de repetir.',flush=True)
            return False
        return True

    def reserve(self,mid,arm):
        name=trial_id(mid,arm)
        if name in self.owned:return
        self.transfer(self.reservation_key(mid,arm),dict(plan=PLAN,arm=arm,model=mid,runner=self.nonce,max_attempts=N))
        self.owned.add(name)

    def finish(self,mid,arm,result,rows):
        name=trial_id(mid,arm)
        if name not in self.owned:raise ValueError('No reservation')
        self.transfer(name,clean(mid,arm,result,rows))

