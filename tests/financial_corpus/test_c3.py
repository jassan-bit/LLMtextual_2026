from src.financial_corpus.annotate_c3 import *
from cryptography.exceptions import InvalidTag
import pytest
doc=dict(id='D1-021',day='2023-07-06',sentences={'S001':'Example text.'})
msg='D1-021 - 06 JUL 2023\nM = 0 | S001 | Justificación: S001: "Example text."\n'+'\n'.join(i+' = NE | S___ | Justificación: falta evidencia' for i in 'CLRU')
def test_valid():
    a=parse_response(msg,doc)
    assert a['M'][0]==0 and a['C']==[-1,[],'falta evidencia']
@pytest.mark.parametrize('s,t',[('021','022'),('06 JUL','07 JUL'),('Example','Unknown'),('S001','S002'),('M = 0','M = 4'),('C = NE','M = NE'),('L = NE','L = 1'),('S___','S001')])
def test_block(s,t):
    with pytest.raises(ValueError):parse_response(msg.replace(s,t),doc)
def test_store(tmp_path):
    k=tmp_path/'keys';f=tmp_path/'vault';k.mkdir();f.mkdir()
    key=secrets.token_bytes(32);(k/'A.key').write_bytes(key);seal(key,f/'A.enc',[doc])
    assert intake(f,k,'A',msg,'test')==(1,None)
    with pytest.raises(ValueError):intake(f,k,'A',msg,'test')
    with pytest.raises(InvalidTag):recover(secrets.token_bytes(32),f/'A.enc')
def test_align():
    assert len(align('Number 7. Another test.', ['Número 7. Otra prueba.']))==2
    with pytest.raises(ValueError):align('Number 7.', ['Número 8.'])
def test_draw():
    a=pd.DataFrame([dict(index=i,review='M',admit=True,event=i,body_cluster=i,title_cluster=i,sha256=i,url=i,canonical=i) for i in range(10)])
    assert len(draw(a))==7 and draw(a).equals(draw(a.iloc[::-1]))
    with pytest.raises(ValueError):draw(a.assign(event=0))
