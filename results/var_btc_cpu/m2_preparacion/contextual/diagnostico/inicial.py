"""Piloto M2 CPU restringido al panel con huella fija. Sin red ni reintentos."""
import torch, os,json,time,hashlib
from pathlib import Path
from types import SimpleNamespace
from transformers import AutoTokenizer,Qwen2ForCausalLM
from pilot19 import extract_only, Vocabulary, compare, Tok, prompt, p, classify
from tokenizer_audit import F,audit
from panel19 import serialize_ids, EMPTY_IDS
from scipy.special import softmax
torch.manual_seed(1701)
torch.set_num_threads(5)
def check(b,msg='control'):
    if not b:raise ValueError(msg)
path=Path('panel16.json')
check(hashlib.sha256(path.read_bytes()).hexdigest()=='6c5e05ab2eff4a899850082e275bb12c6eb9967e0a8041469cb7c5b21371452f')
rows=json.loads(path.read_text())
check(len(rows)==16 and all('2024-04-22'<=r['publish_date']<='2024-12-30' for r in rows))
audit()
with open(F/'model.safetensors','rb') as f:
    check(hashlib.file_digest(f,'sha256').hexdigest()=='dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee')
check(hashlib.sha1(b'blob 242\0'+(F/'generation_config.json').read_bytes()).hexdigest()=='dfc11073787daf1b0f9c0f1499487ab5f4c93738')
native=AutoTokenizer.from_pretrained(F,local_files_only=True,trust_remote_code=False)
tok=Tok()
vocab=Vocabulary(native,'B1')
model=Qwen2ForCausalLM.from_pretrained(F,dtype=torch.bfloat16,local_files_only=True,use_safetensors=True,attn_implementation='sdpa').eval()
check(model.device.type=='cpu' and model.dtype==torch.bfloat16)
print('loaded',flush=True)
