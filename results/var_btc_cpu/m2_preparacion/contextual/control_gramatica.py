"""Recorrido artificial de las 32 salidas de una oración, sin pesos."""
import itertools,numpy as np
from transformers import AutoTokenizer
from pilot19 import Vocabulary,ExtractionGuard,p
from panel19 import serialize_ids
from tokenizer_audit import F,audit
audit()
tok=AutoTokenizer.from_pretrained(F,local_files_only=True,trust_remote_code=False)
v=Vocabulary(tok,'B1')
for bits in itertools.product([False,True],repeat=5):
    raw=serialize_ids({d:['S001'] if b else [] for d,b in zip(p.KEYS,bits)})
    g=ExtractionGuard(v,{'S001':'Test.'},10,[151645,151643])
    tokens=tok.encode(raw,add_special_tokens=False)+[151645]
    for token in tokens:
        scores=np.full(151936,-np.inf)
        scores[token]=1
        assert g.choose(scores)==token
        g.selected.append(token)
    assert g.finish(tokens)==(raw,True,True)
print('32/32')
