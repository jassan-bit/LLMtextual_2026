"""Colab V3.1 start only. Require the original verified empty index and explicit consent.

Keep the original runner, grammar and model configuration byte-identical. Preserve
the GPU driver environment when starting the isolated Python process.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

KIT = 'cf12e47cc5fb38f5c55441237de1a022dfc788c33cfe7326275b882d24f942b0'
EMPTY = '82b4194e6fd20ce5d125fa967241bd2719052ce9'
GPU_VARS = ('LD_LIBRARY_PATH', 'CUDA_HOME', 'CUDA_VISIBLE_DEVICES',
            'NVIDIA_VISIBLE_DEVICES', 'NVIDIA_DRIVER_CAPABILITIES', 'CUDA_PATH', 'XLA_FLAGS')


def entorno(parent):
    env = dict(PATH=parent['PATH'], HOME=parent['HOME'], HF_HUB_OFFLINE='1',
               OMP_NUM_THREADS='1', TOKENIZERS_PARALLELISM='false',
               HF_HUB_DISABLE_TELEMETRY='1')
    env.update({k:parent[k] for k in GPU_VARS if k in parent})
    return env


WORKER = """
import sys, json, traceback
sys.path.insert(0,'.')
try:
    from src.v3_custody import GitHubVault, INDEX, Journal
    from src.v3_session import run, release_gate
    a=json.load(sys.stdin)
    release_gate(a['permit'],a['release'])
    store=GitHubVault(a.pop('token'),a.pop('key'))
    if store._head()!=a.pop('expected') or set(Journal(store,a['release']['registry']).inventory)!={INDEX}:
        raise RuntimeError('Not a fresh run')
    print('V31 EMPTY OK',flush=True)
    journal=run(persistent=store,execute=True,**a)
    print('V31 CONFIRMED',journal.cursor,flush=True)
except Exception as exc:
    trace=traceback.extract_tb(exc.__traceback__)
    print('V31 STOP',type(exc).__name__,*(t.lineno for t in trace[-6:]),flush=True)
    sys.exit(1)
"""


def iniciar(E, control, permit):
    if (E.get('v31_cuda_started') or E['GENERAR'] is not False or
        not all(E[k] for k in ('PREPARAR_CUSTODIA','VALIDAR_PANEL','VERIFICAR_PESOS','checks_v3')) or
        E['control']['calls']!=0 or len(E['control']['snapshots'])!=3 or
        control!=dict(capacidad=87,indice=True,reservas=0,respuestas=0) or
        E['estado_v31']['stored']!=0 or E['KIT_ID']!=KIT):
        raise RuntimeError('Requires verified fresh state')
    files=E['HUELLAS']
    if hashlib.sha256((E['DIGEST']+E['REVISION']+json.dumps(files,sort_keys=True)).encode()).hexdigest()!=KIT:
        raise ValueError('Kit mismatch')
    if not all(hashlib.sha256((E['ROOT_V3']/p).read_bytes()).hexdigest()==h for p,h in files.items()):
        raise ValueError('Runtime file mismatch')
    release=dict(approved=True,kit=KIT,registry=E['estado_v31']['registry'],
                 plan='E1-ESTRUCTURA-V3-01',maximum=87,runner=files['src/v3_session.py'],
                 settings=files['protocol/route63/structured_v3.json'])
    args=dict(permit=permit,release=release,expected=EMPTY,private=str(E['PRIV']),cache=str(E['CACHE']),
              token=E['userdata'].get('GITHUB_TOKEN').strip(),key=E['userdata'].get('E1_ARCHIVE_KEY').strip())
    E['v31_cuda_started']=True
    proc=subprocess.Popen([sys.executable,'-I','-B','-u','-c',WORKER],cwd=E['ROOT_V3'],env=entorno(os.environ),
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    proc.stdin.write(json.dumps(args))
    proc.stdin.close()
    del args
    complete=False
    for line in proc.stdout:
        s=line.strip()
        if re.fullmatch(r'E1 V3 B[123] [0-9]+ / 87 (?:limit|EOS|exception) [0-9]+|V31 (?:EMPTY OK|CONFIRMED 87|STOP [a-zA-Z]+[0-9 ]*)',s):
            print(s,flush=True)
            complete = s=='V31 CONFIRMED 87'
    if proc.wait()!=0 or not complete:
        raise RuntimeError('Audit the journal before any further action. No automatic retry.')
    return dict(confirmed=87)
