"""End-to-end scripted logits from tiny random, untrained CPU architectures."""
from importlib.util import find_spec
import json
import unittest
from src.v3_session import measure
from src.structured_v3 import Guard
from src.structured_v2 import Vocabulary
from test_structured_transformers import artificial_tokenizer


@unittest.skipUnless(all(find_spec(k) for k in ('torch','tokenizers','transformers')), 'Transformers stack')
class Native(unittest.TestCase):
    def run_cpu(self,m):
        import torch
        from transformers import (Gemma2Config,Gemma2ForCausalLM,LlamaConfig,LlamaForCausalLM,
                                  Qwen2Config,Qwen2ForCausalLM,GenerationConfig)
        cfg,model_type={'B1':(Qwen2Config,Qwen2ForCausalLM),'B2':(LlamaConfig,LlamaForCausalLM),
                        'B3':(Gemma2Config,Gemma2ForCausalLM)}[m]
        tok=artificial_tokenizer(m)
        vocab=Vocabulary(tok,m)
        torch.manual_seed(1701)
        config=cfg(vocab_size=len(tok),hidden_size=16,intermediate_size=32,num_hidden_layers=1,
             num_attention_heads=2,num_key_value_heads=1,head_dim=8,max_position_embeddings=2048,
             pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id)
        config._attn_implementation='eager'
        net=model_type(config).eval()
        source={'T000':'Test','S001':'A documented stable price of BTC.'}
        demo=[['M','0','BTC estable “ñ”',None,[['issuer','price','BTC','0',['S001']]]]]
        demo += [[d,'NE','missing','unspecified event',[]] for d in 'CLRU']
        raw=json.dumps(demo,separators=(',',':'),ensure_ascii=False)
        stream=iter([256 if m=='B3' and c==32 else c for c in raw.encode()]+[tok.eos_token_id])
        guard=Guard(vocab,source,3,[tok.eos_token_id])
        def force(module,inputs,output):
            v=next(stream)
            wrong=tok.eos_token_id if v!=tok.eos_token_id else 65
            logits=output.logits[0,-1]
            logits.fill_(-10.)
            logits[v],logits[wrong]=10.,20.
        hook=net.register_forward_hook(force)
        x=torch.tensor([[65,66,67]])
        gc=GenerationConfig(max_new_tokens=2048,do_sample=False,num_beams=1,
                            pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id)
        try:
            with torch.inference_mode():
                ids=net.generate(input_ids=x,attention_mask=torch.ones_like(x),
                        generation_config=gc,logits_processor=[guard])[0,3:].tolist()
        finally:hook.remove()
        obj=measure(guard,ids,source)
        self.assertTrue(obj['complete'] and obj['syntax'] and obj['schema'] and obj['literal'])
        self.assertEqual(obj['changed_positions'],list(range(len(ids))))
        self.assertEqual(obj['raw'],raw)
        self.assertEqual(obj['records'][0]['episodes'][0]['quotes'],[source['S001']])

    def test_qwen(self):self.run_cpu('B1')
    def test_llama(self):self.run_cpu('B2')
    def test_gemma(self):self.run_cpu('B3')
