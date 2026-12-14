"""CPU-only integration. Real Transformers generation loop, *not* pretrained inference."""
from importlib.util import find_spec
import json
import unittest
from src.common import PRO
from src.structured_v2 import Vocabulary, byte_alphabet
from src.structured_session import generate, diagnose

DEPS = all(find_spec(k) for k in ('torch','transformers','tokenizers'))


def artificial_tokenizer(mid):
    from tokenizers import Tokenizer, decoders, models
    from transformers import PreTrainedTokenizerFast
    # The byte layouts exercise both fast decoder families with no remote assets.
    if mid == 'B3':
        alphabet = {f'<0x{i:02X}>':i for i in range(256)}
        alphabet['▁'] = 256
        chain = decoders.Sequence([decoders.Replace('▁',' '),decoders.ByteFallback(),decoders.Fuse()])
    else:
        alphabet = byte_alphabet()
        chain = decoders.ByteLevel()
    alphabet.update({'<eos>':len(alphabet),'<pad>':len(alphabet)+1})
    backend = Tokenizer(models.BPE(vocab=alphabet, merges=[]))
    backend.decoder = chain
    return PreTrainedTokenizerFast(tokenizer_object=backend, eos_token='<eos>', pad_token='<pad>')


@unittest.skipUnless(DEPS, 'Optional CPU Transformers integration')
class TransformersControls(unittest.TestCase):
    def exercise(self, mid):
        import torch
        from transformers import (Gemma2Config, Gemma2ForCausalLM, LlamaConfig, LlamaForCausalLM,
                                  Qwen2Config, Qwen2ForCausalLM)
        config, factory = {'B1':(Qwen2Config,Qwen2ForCausalLM),'B2':(LlamaConfig,LlamaForCausalLM),
                           'B3':(Gemma2Config,Gemma2ForCausalLM)}[mid]
        tok = artificial_tokenizer(mid)
        v = Vocabulary(tok, mid)
        src = json.loads((PRO/'demo.document.json').read_text())
        demo = json.loads((PRO/'demo.response.json').read_text())
        demo[0]['justification']='USD • caída “BTC”'
        for item in demo:
            if item['grade']=='NE':
                item.update(justification='Insufficient detail',missing_fact='No identified event')
        raw = json.dumps(demo,ensure_ascii=False,separators=(',',':'))
        target = list(raw.encode())
        if mid=='B3':
            target = [256 if i == 32 else i for i in target]
        self.assertEqual(v.native(target),raw)
        self.assertLess(len(target)+1,1024)
        cfg = config(vocab_size=len(tok), hidden_size=16, intermediate_size=32,
                     num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=1,
                     head_dim=8, max_position_embeddings=2048,
                     pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id)
        cfg._attn_implementation='eager'
        torch.manual_seed(1701)
        model = factory(cfg).eval()
        task = dict(ids=[66,67,68],source=src)
        # Unmodified random logits must remain a prefix at an artificial short cap.
        partial = generate(model,v,task,'cpu',limit=8)
        self.assertFalse(partial['complete'])
        self.assertEqual(partial['stop'],'límite')
        self.assertNotIn(tok.eos_token_id,partial['token_ids'])
        self.assertNotEqual(diagnose(partial['raw'],src)['reason'],'válida')
        # Scripted second choice exercises the full generation API and forces the
        # guard to reject an illegal top-1 at *every* step, including after ']'.
        stream = iter(target+[tok.eos_token_id])
        def adversarial(module, inputs, output):
            good = next(stream)
            bad = tok.eos_token_id if good!=tok.eos_token_id else ord('x')
            scores = output.logits[0,-1]
            scores.fill_(-50.)
            scores[good],scores[bad] = 10.,20.
        hook=model.register_forward_hook(adversarial)
        try:
            saved=generate(model,v,task,'cpu')
        finally:
            hook.remove()
        self.assertEqual(saved['raw'],raw)
        self.assertTrue(saved['complete'])
        self.assertEqual(saved['changed_argmax'],len(target)+1)
        self.assertEqual(saved['stop'],'EOS')
        self.assertEqual(diagnose(saved['raw'],src)['reason'],'válida')

    def test_qwen2(self):
        self.exercise('B1')

    def test_llama(self):
        self.exercise('B2')

    def test_gemma2(self):
        self.exercise('B3')
