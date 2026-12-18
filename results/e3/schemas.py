import json
from pathlib import Path
D=Path(__file__).parent
S=dict(type='string',minLength=1,pattern=r'\S')
def obj(**kw):return dict(type='object',properties=kw,required=list(kw),additionalProperties=False)
def en(*v):return dict(enum=list(v))
def seq(fn):return {'$schema':'https://json-schema.org/draft/2020-12/schema','type':'array','prefixItems':[fn({'const':k}) for k in 'MCLRU'],'items':False,'minItems':5,'maxItems':5}
ids=dict(type='array',uniqueItems=True,minItems=1,items=dict(type='string',pattern='^S[0-9]{3,}$'))
ev=obj(ids=ids,actor=S,asset=S,event=S,mechanism=S,time=S,modality=S,polarity=S)
def row(d,final=False):
    def branch(status,positive):
        r=dict(dimension=d,status=en(status),evidence=dict(type='array',items=ev,uniqueItems=True),missing=en(None) if positive else S)
        if positive:r['evidence']['minItems']=1
        if status=='NE':r['evidence']['maxItems']=0
        if final:r.update(grade=en(0,1,2,3) if positive else en(None),reason=S)
        return obj(**r)
    return dict(oneOf=[branch('graded' if final else 'candidate',True),branch('NE',False),branch('review',False)])
def save(n,v):(D/n).write_text(json.dumps(v,indent=2)+'\n')
if __name__=='__main__':
    save('output.schema.json',seq(lambda d:row(d,True)))
    save('stages.json',dict(detection=seq(lambda d:obj(dimension=d,status=en('candidate','NE','review'),reason=S)),extraction=seq(row),verification=seq(lambda d:obj(dimension=d,verdict=en('supported','contradicted','insufficient'),ids={**ids,'minItems':0},reason=S))))
