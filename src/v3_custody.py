"""Owner-only Drive journal. File IDs, credentials and registry stay off GitHub."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

PLAN = 'E1-ESTRUCTURA-V3-01'
SLOTS = 87
INDEX = 'registry.v3.json'


def dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'),
                      allow_nan=False).encode('utf8')


def digest(x):
    return hashlib.sha256(dump(x)).hexdigest()


def check(condition, error):
    if not condition:
        raise ValueError(error)


def stamp():
    return datetime.now(timezone.utc).isoformat()


class OwnerDrive:
    """The caller authenticates interactively in Colab. Never persist credentials."""
    fields = 'id,name,mimeType,ownedByMe,shared,trashed,parents,permissions(type,role)'

    def __init__(self, service, folder):
        self.api = service.files()
        self.folder = folder
        self.verify()

    @staticmethod
    def private(info):
        check(info.get('ownedByMe') is True and info.get('shared') is False
              and info.get('trashed') is False and
              [(p.get('type'), p.get('role')) for p in info.get('permissions', [])]
              == [('user','owner')], 'Expected an unshared owner-only file')

    def verify(self):
        obj = self.api.get(fileId=self.folder, fields=self.fields).execute(num_retries=0)
        self.private(obj)
        check(obj['name']==PLAN and obj['mimeType']=='application/vnd.google-apps.folder',
              'Wrong folder')

    def inventory(self):
        self.verify()
        result = {}
        token = None
        while True:
            page = self.api.list(q=f"'{self.folder}' in parents and trashed=false",
                        spaces='drive',fields='nextPageToken,incompleteSearch,files('+self.fields+')',
                        pageToken=token,pageSize=500).execute(num_retries=0)
            check(not page.get('incompleteSearch'), 'Incomplete Drive inventory')
            for f in page.get('files', []):
                self.private(f)
                check(f['name'] not in result and f['parents']==[self.folder], 'Duplicate name or location')
                result[f['name']] = f['id']
            token=page.get('nextPageToken')
            if not token:
                return result

    def allocate(self, n):
        return self.api.generateIds(count=n, space='drive', type='files').execute(num_retries=0)['ids']

    def get(self, name, fid):
        f=self.api.get(fileId=fid,fields=self.fields).execute(num_retries=0)
        self.private(f)
        check(f['parents']==[self.folder] and f['id']==fid and f['name']==name, 'Changed location')
        data=self.api.get_media(fileId=fid).execute(num_retries=0)
        obj=json.loads(data)
        check(data==dump(obj),'Non-canonical record')
        return obj

    def create(self, name, fid, value):
        from googleapiclient.http import MediaInMemoryUpload
        self.verify()
        info=dict(id=fid,name=name,parents=[self.folder],mimeType='application/json')
        media=MediaInMemoryUpload(dump(value),mimetype='application/json',resumable=False)
        # A racing writer receives a conflict for the same pre-generated file ID.
        saved=self.api.create(body=info,media_body=media,fields='id').execute(num_retries=0)
        check(saved['id']==fid and self.get(name,fid)==value,'Remote verification failed')


def names(i):
    return (f'{i:02d}.attempt.json', f'{i:02d}.result.json')


def initialize(store):
    """Preflight only. One manifest, no claims, inputs or credentials."""
    current=store.inventory()
    if INDEX in current:
        index=store.get(INDEX,current[INDEX])
    else:
        check(not current,'Unexpected content in new vault')
        ids=store.allocate(2*SLOTS+2)
        check(len(set(ids))==len(ids)==2*SLOTS+2,'File ID allocation')
        files=[k for i in range(SLOTS) for k in names(i)]
        index=dict(plan=PLAN,folder=store.folder,version=1,index=ids[0],binding=ids[1],
                   files=dict(zip(files,ids[2:],strict=True)))
        store.create(INDEX,ids[0],index)
    journal=Journal(store,digest(index))
    return dict(registry=digest(index),stored=len(journal.inventory)-1,capacity=SLOTS)


class Journal:
    def __init__(self,store,pinned):
        self.store=store
        self.inventory=store.inventory()
        check(INDEX in self.inventory,'Missing manifest. Never reinitialize a run.')
        idx=store.get(INDEX,self.inventory[INDEX])
        check(digest(idx)==pinned and idx['index']==self.inventory[INDEX]
              and idx['folder']==store.folder and idx['plan']==PLAN,'Changed vault')
        self.mapping={INDEX:idx['index'],'binding.json':idx['binding'],**idx['files']}
        check(all(self.mapping.get(k)==v for k,v in self.inventory.items()),'Foreign document')
        self.plan=None

    def _put(self,name,value):
        check(name not in self.inventory,'Already reserved')
        self.store.create(name,self.mapping[name],value)
        self.inventory[name]=self.mapping[name]

    def _get(self,name):
        return self.store.get(name,self.mapping[name])

    def bind(self,plan):
        check(len(plan['keys'])==SLOTS and len(set(map(digest,plan['keys'])))==SLOTS,'Invalid panel')
        if 'binding.json' not in self.inventory:
            check(len(self.inventory)==1,'Orphaned attempts')
            self._put('binding.json',plan)
        check(self._get('binding.json')==plan,'Changed run')
        self.plan=plan
        # Require a contiguous prefix. Refuse to skip past any uncertain attempt.
        gap=False
        for i in range(SLOTS):
            a,r=names(i)
            claim,record=(k in self.inventory for k in (a,r))
            check(claim==record and not (gap and claim),'Ambiguous run. Audit before continuation.')
            gap |= not claim
        self.cursor=0

    def once(self,i,key,generate):
        check(self.plan and i in range(SLOTS) and self.plan['keys'][i]==key and
              i==self.cursor, 'Unexpected slot or identity')
        a,r=names(i)
        if a in self.inventory:
            check(r in self.inventory and self._get(a)['key']==key,'Interrupted attempt')
            envelope=self._get(r)
            payload=envelope['payload']
            check(envelope['key']==key and digest(payload)==envelope['sha256'],'Changed response')
        else:
            check(r not in self.inventory and callable(generate),'No implicit retry')
            self._put(a,dict(key=key,utc=stamp()))
            payload=generate()
            self._put(r,dict(key=key,payload=payload,sha256=digest(payload)))
        self.cursor+=1
        if payload.get('stop')=='exception':
            raise RuntimeError('Attempt preserved. Inspect failure before continuing.')
        return payload

    def recover(self,dest):
        """Download verified local envelopes only to a new private temporary path."""
        check(self.plan and self.cursor==SLOTS,'Incomplete panel')
        path=Path(dest)
        path.mkdir(mode=0o700,exist_ok=False,parents=True)
        for i,key in enumerate(self.plan['keys']):
            a,r=names(i)
            claim,record=self._get(a),self._get(r)
            check(claim['key']==record['key']==key and digest(record['payload'])==record['sha256'],
                  'Damaged result')
            (path/r).write_bytes(dump(record))
            (path/a).write_bytes(dump(claim))
