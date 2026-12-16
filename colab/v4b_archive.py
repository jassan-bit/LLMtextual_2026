"""Colab launch from the verified registry. No implicit initialization or retries."""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from src.v3_custody import parse_key
from src.v4b_custody import GitHubVault,Journal,INDEX,SLOTS,names
from src.v4b_session import fingerprint,run
from src.v4b_budget import Budget

PIN='f0ec1f386786a99152aab3429edbd596dd138c82e52cba658f0e01bb6f65d14c'
FINGERPRINT='868731f6b6197bf66a32ac83387c9a6286f634f3500af6ce68499f33f4eafaf6'
BLOB='8fdb6f11294ec4886643f32e34e0371c7435f363'

def store_for(userdata):
    if fingerprint()!=FINGERPRINT:
        raise ValueError('Launch inputs differ from frozen version')
    key=HKDF(algorithm=hashes.SHA256(),length=32,salt=b'jassan-bit/LLMtextual_2026',
             info=b'E1-V4B-01/archive/20261216').derive(parse_key(userdata.get('E1_ARCHIVE_KEY').strip()))
    store=GitHubVault(userdata.get('GITHUB_TOKEN').strip(),key.hex())
    journal=Journal(store,PIN)
    if store._known[INDEX]!=BLOB: raise ValueError('Registry changed')
    done=sum(names(i)[1] in journal.inventory for i in range(SLOTS))
    claimed=sum(names(i)[0] in journal.inventory for i in range(SLOTS))
    if done!=claimed: raise RuntimeError('Inspect orphan claim before continuing')
    return store,done

def launch(userdata,folder,cache,*,rate,balance,allocated_at,prior_units):
    store,done=store_for(userdata)
    budget=Budget(rate,balance,allocated_at,prior_units,SLOTS-done)
    print('Budget projection',round(budget.projected,3),'prior results',done,flush=True)
    return run(folder,cache,store,PIN,execute=True,permit=FINGERPRINT,budget=budget)
