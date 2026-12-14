"""Prospective arm only. Private Colab inputs, explicit new authorization and create-only ledger."""
from collections import Counter
from datetime import datetime, timezone
from functools import partial
from types import SimpleNamespace
from pathlib import Path
import base64
import gc
import hashlib
import json
import time

from .common import ROOT, PRO, SEED
from .colab_session import (N, SCOPE, VALIDATION, access, snapshot, data, claim,
                            require_a100, evaluate_windows)
from .route63_colab import LIMIT, SPECS, sha, file_hash, requests_for, dry, record
from .colab_ledger import API, Ledger
from .route63 import diagnose
from .structured_v2 import GreedyGuard, Vocabulary, challenge

PLAN_FILE = PRO/'route63/structured_v2.json'
SETUP = json.loads(PLAN_FILE.read_text())
PLAN = 'E1-ESTRUCTURA-V2-01'
PERMIT = 'AUTORIZO E1-ESTRUCTURA-V2-01 A100 HASTA 87'
PROGRAM = Path(__file__).with_name('structured_v2.py')


def check_setup():
    if (SETUP['id'], SETUP['model_order'], SETUP['windows_per_model'], SETUP['max_requests'],
        SETUP['max_new_tokens'], SETUP['seed'], SETUP['prompt']) != (
            PLAN, list(SCOPE), N, N*len(SCOPE), LIMIT, SEED, 'compact'):
        raise ValueError('Unexpected campaign')


def compact_inputs(mid, tok, refs, docs):
    """Replay the pilot date without changing the clock, tokenizer or historical runner."""
    spec = SETUP['original_inputs'][mid]
    if not tok.chat_template or sha(tok.chat_template) != spec['template']:
        raise ValueError(f'{mid}: cambió la plantilla de chat. Sin generación.')
    renderer = tok
    if mid == 'B2':
        # Llama 3.2 defaults Today Date to the runtime's wall clock. Bind the
        # historical value only for rendering, never for audit timestamps.
        renderer = SimpleNamespace(
            apply_chat_template=partial(tok.apply_chat_template, date_string=spec['date_string']),
            encode=tok.encode, model_max_length=tok.model_max_length)
    tasks = requests_for(renderer, mid, refs, docs, 'compact')
    actual = sha(''.join(t['request_hash'] for t in tasks))
    if actual != spec['requests']:
        raise ValueError(f"{mid}: los mensajes difieren del piloto. "
                         f"Huella esperada {spec['requests'][:12]}, obtenida {actual[:12]}. "
                         "Sin generación.")
    return tasks


def preflight(mid, tok, refs, docs):
    """Check exact old compact inputs, then replay canonical artificial answers without weights."""
    check_setup()
    tasks = compact_inputs(mid, tok, refs, docs)
    vocab = Vocabulary(tok, mid)
    example = json.loads((PRO/'demo.response.json').read_text())
    source = json.loads((PRO/'demo.document.json').read_text())
    def replay(obj, src):
        raw = json.dumps(obj, ensure_ascii=False, separators=(',',':'))
        n = vocab.replay(raw, src)
        if n >= LIMIT or diagnose(raw, src)['reason'] != 'válida':
            raise ValueError('Failed synthetic replay')
        return n
    baseline = replay(example, source)
    # This is a tokenizer probe, not an inferred label. Never store its content.
    lengths, blocked = [], 0
    for t in tasks:
        src = t['source']
        sid = next(k for k in src if k != 'T000')
        for i in (0,2):
            ep = example[i]['episodes'][0]
            ep['sentence_ids'],ep['quotes'] = [sid],[src[sid].strip()[:48]]
        lengths.append(replay(example, src))
        blocked += challenge(vocab, src, json.dumps(example,ensure_ascii=False,separators=(',',':')))
    summary = dict(model=mid, windows=len(tasks), matches_previous_inputs=True,
                   input_tokens=sum(t['input_tokens'] for t in tasks), demo_tokens=baseline,
                   max_probe_tokens=max(lengths), synthetic_roundtrips=len(lengths)+1,
                   calls=0, rejected_first_choices=blocked, adversarial_windows=len(tasks))
    if mid == 'B2':
        summary['template_date'] = SETUP['original_inputs'][mid]['date_string']
    return tasks, vocab, summary


def generate(model, vocab, task, device, limit=LIMIT):
    """One greedy call. Capture the exact decoded suffix including any unfinished output."""
    import torch
    from transformers import GenerationConfig
    stop = model.generation_config.eos_token_id
    stops = stop if isinstance(stop,list) else [stop]
    guard = GreedyGuard(vocab, task['source'], len(task['ids']), stops)
    pad = vocab.tok.pad_token_id
    cfg = GenerationConfig(do_sample=False, num_beams=1, max_new_tokens=limit,
                           eos_token_id=stops, pad_token_id=stops[0] if pad is None else pad,
                           repetition_penalty=1.0, use_cache=True)
    x = torch.tensor([task['ids']], device=device)
    then = time.perf_counter()
    with torch.inference_mode():
        ids = model.generate(input_ids=x, attention_mask=torch.ones_like(x),
                             generation_config=cfg, logits_processor=[guard])[0,x.size(1):].tolist()
    elapsed = time.perf_counter() - then
    raw, complete, eos = guard.finish(ids)
    return dict(raw=raw, output_tokens=len(ids), stop='EOS' if eos else 'límite',
                seconds=elapsed, complete=complete, changed_argmax=guard.forced,
                stop_ids=stops, token_ids=ids, retries=0)


def summarize(mid, rows):
    """Allowlist aggregates for GitHub. Raw strings, token traces and judgments stay local."""
    if mid not in SCOPE or any(r['identity']['plan'] != PLAN or
            r['identity']['model'] != mid for r in rows):
        raise ValueError('Structured run mismatch')
    before = SETUP['original_inputs'][mid]
    if sha(''.join(r['identity']['request_hash'] for r in rows)) != before['requests']:
        raise ValueError('Unexpected inputs in published block')
    totals = evaluate_windows(rows)
    counts = Counter()
    for r in rows:
        outcome = diagnose(r['raw'],r['source'])
        if (not r['complete'] and outcome['reason']=='válida') or (
                r['complete'] and outcome['reason']!='válida'):
            raise ValueError('Decoder and independent validator disagree')
        counts.update(outcome['grades'])
    return dict(plan=PLAN, arm='structured', stage='validation', model=mid,
                revision=SPECS.at[mid,'revision'], windows=N, documents=17,
                syntax=totals['syntax'], schema=totals['schema'],
                valid_windows=totals['valid'], valid_documents=totals['valid_docs'],
                delta_windows_vs_compact=totals['valid']-before['valid'],
                limit=totals['limit'], truncated=sum(not x['complete'] for x in rows),
                invalid_window_dimensions=counts['⊥'], NE=counts['NE'],
                numeric=sum(counts[str(i)] for i in range(4)), citations=totals['citations'],
                tokens_in=totals['tokens_in'], tokens_out=totals['tokens_out'],
                generation_s=totals['seconds'], peak_bytes=max(r['peak_bytes'] for r in rows),
                changed_argmax=sum(r['changed_argmax'] for r in rows),
                output_hash=sha(''.join(r['output_hash'] for r in rows)),
                input_hash=before['requests'], config_hash=file_hash(PLAN_FILE),
                decoder_hash=file_hash(PROGRAM), runner_hash=file_hash(__file__),
                versions=dry()['versions'], S=None, micro_F1=None)


class StructuredLedger:
    """A reservation owns one 29-window model block. No prior campaign paths or updates."""
    def __init__(self, credential):
        import requests
        # Check repository identity, private visibility and write permission.
        Ledger(credential)
        self.http = requests.Session()
        self.http.headers.update({'Authorization':'Bearer '+credential,
                                  'Accept':'application/vnd.github+json'})
        self.reserved = set()

    def _create(self, mid, phase, contents):
        if mid not in SCOPE or phase not in ('reservation','summary'):
            raise ValueError('Unknown destination')
        target = f'{API}/contents/results/colab/{PLAN}/{mid}_{phase}.json'
        buf = (json.dumps(contents,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
        payload = dict(message=f'{PLAN} · {mid} · {phase}',branch='main',
                       content=base64.b64encode(buf).decode())
        # Deliberately no sha field. Existing files cause a conflict.
        resp = self.http.put(target, json=payload, timeout=40, allow_redirects=False)
        expect = hashlib.sha1(b'blob '+str(len(buf)).encode()+bytes([0])+buf).hexdigest()
        if resp.status_code != 201 or resp.json()['content']['sha'] != expect:
            raise RuntimeError('Reservation or publication conflict. Do not retry.')

    def reserve(self, mid):
        if mid in self.reserved:
            raise ValueError('Block already claimed')
        self._create(mid,'reservation',dict(plan=PLAN,model=mid,max_requests=N,
                     validation=VALIDATION,config=file_hash(PLAN_FILE),decoder=file_hash(PROGRAM),
                     runner=file_hash(__file__),utc=datetime.now(timezone.utc).isoformat()))
        self.reserved.add(mid)

    def publish(self, mid, rows):
        if mid not in self.reserved:
            raise ValueError('Missing reservation')
        aggregate = summarize(mid,rows)
        self._create(mid,'summary',aggregate)
        self.reserved.remove(mid)
        return aggregate


def launch(private, cache, hf_token=None, execute=False, permit=None, github_token=None):
    """By default just validate tokenizer compatibility. Never use a historical permit."""
    check_setup()
    if execute is not False:
        if execute is not True or permit != PERMIT or not github_token:
            raise PermissionError('Se requiere nueva autorización para esta campaña.')
        import torch
        from transformers import AutoModelForCausalLM
        hardware = require_a100(torch.cuda)
        ledger = StructuredLedger(github_token)
    private, cache = Path(private).resolve(), Path(cache).resolve()
    if cache.is_relative_to(ROOT) or cache.is_relative_to(private) or private.is_relative_to(cache):
        raise ValueError('Use separate temporary folders outside Git')
    refs,docs = data(private)
    info = access(SCOPE,hf_token)
    if set(info) != set(SCOPE):
        raise PermissionError('Preflight requires access to all three revisions')
    from transformers import AutoTokenizer
    checks, ready = {}, {}
    for mid in SCOPE:
        path = snapshot(mid,info[mid],hf_token,cache)
        tok = AutoTokenizer.from_pretrained(str(path),local_files_only=True,trust_remote_code=False,
                                            use_fast=True)
        items,vocab,checks[mid] = preflight(mid,tok,refs,docs)
        ready[mid] = items,vocab
        print('CPU',checks[mid],flush=True)
    if not execute:
        return checks
    result = {}
    for mid in SCOPE:
        items,vocab = ready[mid]
        path = snapshot(mid,info[mid],hf_token,cache,weights=True)
        torch.manual_seed(SEED)
        model = AutoModelForCausalLM.from_pretrained(str(path),local_files_only=True,
                    trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,
                    attn_implementation='eager' if mid=='B3' else 'sdpa').to('cuda').eval()
        model.requires_grad_(False)
        out = private/'results'/PLAN/mid
        out.mkdir(parents=True,exist_ok=True)
        ledger.reserve(mid)
        rows = []
        for task in items:
            path_out = out/(task['id']+'-'+str(task['window'])+'.json')
            key = dict(plan=PLAN, model=mid, hardware=hardware, decoder=file_hash(PROGRAM),
                       config=file_hash(PLAN_FILE), snapshot=file_hash(path/'manifest.json'),
                       **{k:v for k,v in task.items() if k not in ('source','ids')})
            claim(path_out)
            torch.cuda.reset_peak_memory_stats()
            val = generate(model,vocab,task,'cuda')
            val.update(utc=datetime.now(timezone.utc).isoformat(),
                       peak_bytes=torch.cuda.max_memory_allocated())
            saved = record(path_out,key,val)
            rows.append(dict(task,**saved))
            print(mid,len(rows),'/',N,flush=True)
        result[mid] = ledger.publish(mid,rows)
        del model
        gc.collect()
        torch.cuda.empty_cache()
    return result
