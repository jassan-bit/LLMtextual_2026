import numpy as np
"""Reglas exploratorias en inglés. Un rótulo principal y banderas independientes."""
import re
def hit(s,p):return bool(re.search(r'\b(?:'+p+r')\b',s))
def classify(s):
    link=hit(s,r'bitcoin|btc|bitcoins|satoshis?|crypto exchange|binance|coinbase|kraken|bybit|okx|bitfinex|ftx|mt\.? gox')
    denial=hit(s,r'den(?:y|ies|ied)|refutes?|debunks?|dismiss(?:es)?|not hacked|no (?:hack|breach|plans|evidence|ban)|rules? out|false (?:claims?|report|rumors?)')
    recovery=hit(s,r'resum(?:e|es|ed|ing)|restor(?:e|es|ed)|reopens?|unfreezes?|reinstates?|lifts? (?:the )?ban|withdrawals? (?:back|resume\w*)|recovers? .{0,35}(?:stolen|hacked)|repaid|repays? creditors')
    uncertain=hit(s,r'uncertain(?:ty|ties)?|unclear|doubts?|speculation|rumou?rs?|alleged(?:ly)?|unconfirmed|reportedly|fears?|may|might|could|would|if|proposal|proposes?|considers?|plans? to|warns?|at risk|threatens?|potential|possible|will|likely') or '?' in s
    price=hit(s,r'crash\w*|plung\w*|fall(?:s|ing)?|fell|drop(?:s|ped|ping)?|sinks?|tumbles?|slides?|down|dips?|sell.?off|declines?|slips?|slump\w*|rall(?:y|ies)|soars?|surges?|rebounds?|bounces?')
    liquidity=hit(s,r'(?:halts?|halted|pauses?|paused|suspends?|suspended|blocks?|freezes?|freezing|stops?|stopped|limits?) .{0,28}(?:withdrawals?|redemptions?|deposits?|trading|accounts?|funds)|(?:withdrawals?|redemptions?|deposits?|trading|accounts?|funds) .{0,14}(?:halted|frozen|blocked|paused|suspended)|outage|shuts? down (?:its )?(?:exchange|trading|atm network)')
    solvency=hit(s,r'files? (?:for )?(?:bankruptcy|chapter 11)|declares? bankruptcy|declared bankrupt|goes bankrupt|defaults? on|insolvent|enters? bankruptcy|chapter 11 filing')
    security=hit(s,r'hacked|steals?|stole|stolen|hackers? (?:hit|drain\w*|take|steal\w*|siphon\w*)|suffers? .{0,38}(?:hack|exploit|breach|attack|theft)|(?:lost|loses?|drained) .{0,42}(?:hack|attack|exploit|scam|breach|phishing)|discloses? .{0,45}(?:hack|breach|theft)|hit by .{0,20}(?:attack|hack)')
    policy=hit(s,r'bans?|outlaws?|prohibits?|banned|makes? .{0,18}illegal|imposes? .{0,15}restrictions?|orders? .{0,24}(?:closure|shutdown)')
    indirect=hit(s,r'years? ago|after .{0,28}(?:theft|hack|attack)|anniversary|sentenced?|arrest\w*|returns? .{0,24}stolen|moves? .{0,25}stolen|convicted|pleads?|launder\w*|seizes?|seized|extradit\w*|seeks?|calls? for|lift\w*|repeal\w*|predicts?|avoids?|proposed|urges?|rejected|opposes?|against|wants? to')
    chan=next((k for k,v in [('liquidez',liquidity),('solvencia',solvency),('seguridad',security),('regulacion',policy)] if v),'')
    ambiguous=hit(s,r'hack\w*|cyber\w*|heist|theft|breach\w*|exploit\w*|bankrupt\w*|insolven\w*|default\w*|freez\w*|halt\w*|suspend\w*|bans?|shuts?|withdrawals?|fraud\w*|scam\w*')
    active=bool(link and chan and not (denial or recovery or uncertain or indirect))
    cls=next((k for k,v in [('negacion',denial),('recuperacion',recovery),('incertidumbre',uncertain),('adverso',active),('ambiguo',chan or ambiguous),('mercado',price)] if v),'otros')
    return cls,chan if active else '',int(active),int(denial),int(recovery),int(uncertain),int(price)
def screen(s):
    return bool(re.search(r'hack|theft|stol|steal|breach|exploit|drain|heist|cyber|bankrupt|insolven|chapter 11|default|bust\b|halt|suspen|freez|frozen|outage|paus|\bban(?:s|ned)?\b|prohibit|outlaw|restrict|crackdown|withdraw|shut|blacklist|delist|compromis|scam|phish|funds locked|ransom|fraud|data leak|hijack|robbed|robbery',s))

def anterior(d):
    rng=np.random.default_rng(181226)
    keep=d.s.map(lambda s:screen(s) or bool(classify(s)[2]))
    return rng.permutation(np.r_[d.index[keep],rng.choice(d.index[~keep],50,replace=False)])
def sample(d):
    rng=np.random.default_rng(181226)
    ids=[]
    for (y,s),g in d[~d.train&d.seed_free].groupby(['year','media_name']):
        for k,n in [(1,9),(-1,9),(0,8)]:
            ids.extend(rng.choice(g.index[g.alt==k],n,replace=False))
    return rng.permutation(ids)
def cohort(d):
    d=d.iloc[:9908]
    blocked=set(sample(d))|set(anterior(d))
    g=d[~d.train&~d.index.isin(blocked)]
    rng=np.random.default_rng(20261219)
    main=[];more=[]
    for _,a in g.groupby(['year','media_name']):
        main.extend(rng.choice(a.index,40,replace=False))
    for _,a in g[~g.index.isin(main)&g.seed_free&g.modal].groupby(['year','media_name']):
        more.extend(rng.choice(a.index,20,replace=False))
    ids=rng.permutation(main+more)
    assert len(set(ids))==300 and not blocked.intersection(ids)
    return d,ids,np.isin(ids,main)

