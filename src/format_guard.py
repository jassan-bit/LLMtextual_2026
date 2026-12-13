"""Offline prototype only. Predict the legal next characters of a compact v2 reply.

This grammar cannot turn malformed model output into an accepted reply. It has no
decoder, model, tokenizer, HTTP client or fallback grade. Never use it for rescoring.
The constraint is a strict subset of the JSON schema, with a fixed key order.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Choice:
    paths: tuple


@dataclass(frozen=True)
class Char:
    kind: str


def choice(*xs):
    return Choice(tuple(tuple(x) for x in xs))


# Strings must contain at least one non-whitespace character. Allow ordinary
# Unicode and JSON escapes, retaining exact content including embedded quotes.
EMPTY, TEXT = Char('initial'), Char('text')
ESC = Char('escape')
DIGIT = Char('digit')
GRADE = choice(*[(f'"{x}"',) for x in range(4)])
STRING = ('"',EMPTY)
SID = ('"',choice(('T000"',),('S',DIGIT,DIGIT,DIGIT,Char('id_end'))))
EPISODE = ('{"actor":',*STRING,',"event":',*STRING,',"exposure":',*STRING,
           ',"grade":',GRADE,',"sentence_ids":[',*SID,Char('ids'),
           ',"quotes":[',*STRING,Char('quotes'),'}')


def fields(d):
    return ('{"dimension":"'+d+'","grade":',
          choice(('"NE","justification":',*STRING,',"missing_fact":',*STRING,',"episodes":[]}'),
                 (GRADE,',"justification":',*STRING,',"missing_fact":null,"episodes":[',
                  *EPISODE,Char('episodes'),'}')))


START = ('[',) + tuple(unit for d in 'MCLRU' for unit in
                         ((() if d=='M' else (',',)) + fields(d))) + (']',)
ACCEPT = frozenset({()})
DIGITS = '0123456789'


def advance(state, c):
    if not state:
        return
    here,tail = state[0],state[1:]
    if isinstance(here,str):
        if here.startswith(c):
            yield ((here[1:],) if len(here)>1 else ()) + tail
    elif isinstance(here,Choice):
        for path in here.paths:
            yield from advance(path+tail,c)
    elif here in (EMPTY,TEXT):
        if c=='"':
            if here==TEXT:
                yield tail
        elif c=='\\':
            yield (ESC,here)+tail
        elif ord(c)>=32 and not 0xd800<=ord(c)<=0xdfff:
            yield ((here if c.isspace() else TEXT),)+tail
    elif here==ESC:
        if c in ('"', '\\', '/', 'b','f','n','r','t'):
            yield ((TEXT,) if c not in 'fnrt' else (tail[0],)) + tail[1:]
        elif c=='u':
            yield (Char('u'),)+tail
    elif here.kind.startswith('u'):
        if c in 'abcdefABCDEF'+DIGITS:
            digits = here.kind[1:]+c
            if len(digits)<4:
                yield (Char('u'+digits),)+tail
            else:
                value = chr(int(digits,16))
                if not 0xd800<=ord(value)<=0xdfff:
                    yield ((tail[0] if value.isspace() else TEXT),)+tail[1:]
    elif here==DIGIT:
        if c in DIGITS:
            yield tail
    elif here.kind=='id_end':
        if c in DIGITS:
            yield state
        elif c=='"':
            yield tail
    elif here.kind in ('ids','quotes','episodes'):
        if c==']':
            yield tail
        elif c==',':
            entry = {'ids':SID,'quotes':STRING,'episodes':EPISODE}[here.kind]
            yield entry+state


def consume(states, piece):
    for c in piece:
        states=frozenset(n for s in states for n in advance(s,c))
        if not states:
            break
    return states


def start():
    return frozenset({START})


def candidates(states, decoded_suffixes, eos):
    """Reference filter for context-correct decoded suffixes, before a sampling step.

    Only use it where concatenation matches actual decoder behavior. The caller
    must distinguish incomplete bytes and special tokens from decoded text.
    """
    if not states:
        raise ValueError('Invalid prefix')
    if states==ACCEPT:
        return [eos]
    return [i for i,piece in decoded_suffixes.items()
            if i!=eos and piece and consume(states,piece)]


def status(text):
    states=consume(start(),text)
    return 'complete' if states==ACCEPT else 'prefix' if states else 'blocked'
