"""Exercise GitHub protocol, contention and recovery against an in-memory transport."""
import base64
import json
import secrets
import unittest
from types import SimpleNamespace
from cryptography.exceptions import InvalidTag

from src.v3_custody import (API, BRANCH, FOLDER, REPO, INDEX, GitHubVault, Journal,
                            blob_id, dump, initialize, names, seal, unseal)


class Remote:
    def __init__(self):
        self.items={}
        self.old=set()
        self.writes=[]
        self.reject=False
        self.corrupt=False

    def request(self,method,url,*,headers,params,json,allow_redirects,timeout):
        assert not allow_redirects and url.startswith(API) and method in ('GET','PUT')
        def res(data,code=200):return SimpleNamespace(status_code=code,json=lambda:data)
        def item(p):
            b=self.items[p]
            return dict(name=p.split('/')[-1],type='file',sha=blob_id(b),path=p,
                        encoding='base64',content=base64.b64encode(b).decode())
        route=url[len(API):]
        if not route:return res(dict(full_name=REPO,permissions=dict(push=True)))
        if route=='/git/ref/heads/'+BRANCH:
            return res({'ref':'refs/heads/'+BRANCH,'object':{'type':'commit','sha':'e'*40}})
        if route=='/commits':
            assert params['sha']==BRANCH
            return res([1] if params['path'] in self.old else [])
        assert route.startswith('/contents/'+FOLDER)
        path=route[len('/contents/'):]
        if method=='PUT':
            assert set(json)=={'content','message','branch'} and json['branch']==BRANCH
            if path in self.items or self.reject:return res({},422)
            self.old.update((path,FOLDER))
            self.writes.append(dump(json))
            self.items[path]=base64.b64decode(json['content'])
            sha=blob_id(self.items[path])
            if self.corrupt:self.items[path]+=b'!'
            return res({'content':{'sha':sha},'commit':{'sha':'a'*40}},201)
        if path==FOLDER and self.items:return res([item(i) for i in self.items])
        return res(item(path)) if path in self.items else res({},404)


class TestGitHub(unittest.TestCase):
    def setUp(self):
        self.api=Remote()
        self.key=secrets.token_hex(32)
        self.vault=lambda:GitHubVault('dummy-auth',self.key,transport=self.api)
        self.plan={'keys':list(range(87))}
        self.pin=initialize(self.vault())['registry']
    def bound(self):
        obj=Journal(self.vault(),self.pin)
        obj.bind(self.plan)
        return obj

    def test_no_leak_resume(self):
        j=self.bound()
        record={'raw':'PRIVATE_TEST_é','token_ids':[345,876],'complete':False}
        for i in range(87):j.once(i,i,lambda:record)
        again=self.bound()
        for i in range(87):
            self.assertEqual(again.once(i,i,lambda: self.fail('retry')),record)
        self.assertEqual(len(self.api.writes),176)
        for body in self.api.writes:
            enc=base64.b64decode(json.loads(body)['content'])
            self.assertTrue(enc.startswith(b'E1G1'))
            for secret in ('PRIVATE_TEST','token_ids','dummy-auth',self.key):
                self.assertNotIn(secret.encode(),body+enc)

    def test_branch_integrity(self):
        self.api.items.clear()
        with self.assertRaises(ValueError):initialize(self.vault())
    def test_missing_slot_history(self):
        self.bound().once(0,0,lambda:{})
        for n in names(0):del self.api.items[FOLDER+'/'+n+'.enc']
        with self.assertRaises(ValueError):self.bound().once(0,0,lambda:self.fail('retry'))
    def test_failed_claim(self):
        j=self.bound()
        self.api.reject=True
        with self.assertRaises(RuntimeError):j.once(0,0,lambda:self.fail('unreserved'))
    def test_bad_readback(self):
        j=self.bound()
        self.api.corrupt=True
        with self.assertRaises(ValueError):j.once(0,0,lambda:self.fail('invalid read-back'))
    def test_corrupt_file(self):
        name=FOLDER+'/'+INDEX+'.enc'
        b=self.api.items[name]
        self.api.items[name]=b[:-1]+bytes([b[-1]^1])
        with self.assertRaises(InvalidTag):initialize(self.vault())
    def test_wrong_key(self):
        self.key=secrets.token_hex(32)
        with self.assertRaises(InvalidTag):initialize(self.vault())
    def test_context_and_nonce(self):
        k=bytes.fromhex(self.key)
        a=seal(k,'a',self.plan)
        self.assertNotEqual(a,seal(k,'a',self.plan))
        self.assertEqual(unseal(k,'a',a),self.plan)
        with self.assertRaises(InvalidTag):unseal(k,'b',a)
    def test_unknown_name(self):
        self.api.items[FOLDER+'/x.json']=b'{}'
        with self.assertRaises(ValueError):initialize(self.vault())
