"""Constrained greedy decoding for the three reference models. No output repair.

A State describes the *generated* suffix only. Structural choices are prefix-free
byte strings. A token may cross any number of field boundaries. Candidate states
are private copies, committed only after selecting the highest legal score.
"""
import codecs
from copy import copy
import json
import re

import numpy as np
from .route63 import check_source


def quoted(value):
    return json.dumps(value, ensure_ascii=False).encode('utf-8')


class State:
    """Finite control plus local grades, source order and exact quote positions."""

    def __init__(self, source):
        check_source(source)
        self.source = dict(source)
        self.ids = tuple(source)
        self.dim = 0
        self.choices('record', b'[')

    def choices(self, action, *pieces):
        self.action, self.options, self.prefix = action, pieces, b''

    def string(self, after):
        self.action, self.after, self.options = 'string', after, None
        self.partial, self.escaped, self.content = b'', False, False

    def free_byte(self, c):
        if self.escaped:
            if c not in b'"\\/bfnrt':
                return False
            self.escaped = False
            self.content |= c not in b'fnrt'
        elif not self.partial and c == 34:
            if not self.content:
                return False
            self.advance(self.after, None)
        elif not self.partial and c == 92:
            self.escaped = True
        elif c < 32:
            return False
        else:
            try:
                buf = self.partial + bytes([c])
                text, used = codecs.utf_8_decode(buf, 'strict', False)
            except UnicodeDecodeError:
                return False
            self.partial = buf[used:]
            self.content |= bool(text.strip())
        return True

    def quote_options(self):
        # Each offset is a possible continuation of the SAME contiguous excerpt.
        # A prefix made solely of spaces cannot end a quote.
        self.end = len(self.sentence) if self.content else self.end
        chars = {self.sentence[i] for i in self.positions if i < self.end}
        opts = [quoted(c)[1:-1] for c in sorted(chars)]
        if self.content:
            opts.append(b'"')
        self.choices('quote_char', *opts)

    def begin_quote(self):
        self.sentence = self.source[self.ids[self.selected[self.quote_index]]]
        self.end = len(self.sentence.rstrip())
        self.positions = range(self.end)
        self.content = False
        self.quote_options()

    def choose_id(self):
        start = self.selected[-1]+1 if self.selected else self.floor
        self.choices('id', *(quoted(s) for s in self.ids[start:]))

    def advance(self, action, value):
        if action == 'record':
            self.floor = 0
            self.choices('grade', b'{"dimension":'+quoted('MCLRU'[self.dim])+b',"grade":')
        elif action == 'grade':
            self.choices('graded', b'"NE"', b'"0"', b'"1"', b'"2"', b'"3"')
        elif action == 'graded':
            self.grade, self.seen_max = value, False
            self.choices('justify', b',"justification":"')
        elif action == 'justify':
            self.string('justified')
        elif action == 'justified':
            if self.grade == b'"NE"':
                self.choices('missing', b',"missing_fact":"')
            else:
                self.choices('episode', b',"missing_fact":null,"episodes":[')
        elif action == 'missing':
            self.string('absent')
        elif action == 'absent':
            self.choices('next', b',"episodes":[]}')
        elif action == 'episode':
            self.choices('actor', b'{"actor":"')
        elif action == 'actor':
            self.string('event_key')
        elif action == 'event_key':
            self.choices('event', b',"event":"')
        elif action == 'event':
            self.string('exposure_key')
        elif action == 'exposure_key':
            self.choices('exposure', b',"exposure":"')
        elif action == 'exposure':
            self.string('episode_grade')
        elif action == 'episode_grade':
            self.choices('level', b',"grade":')
        elif action == 'level':
            self.choices('assigned', *(quoted(str(i)) for i in range(int(self.grade[1:2])+1)))
        elif action == 'assigned':
            self.seen_max |= value == self.grade
            self.selected = ()
            self.choices('first_id', b',"sentence_ids":[')
        elif action == 'first_id':
            self.choose_id()
        elif action == 'id':
            idx = self.ids.index(json.loads(value))
            if not self.selected:
                self.floor = idx
            self.selected += (idx,)
            more = (b',',) if idx+1 < len(self.ids) else ()
            self.choices('after_id', b'],"quotes":["', *more)
        elif action == 'after_id':
            if value == b',':
                self.choose_id()
            else:
                self.quote_index = 0
                self.begin_quote()
        elif action == 'quote_char':
            if value == b'"':
                self.quote_index += 1
                if self.quote_index < len(self.selected):
                    self.choices('next_quote', b',"')
                else:
                    self.choices('episode_end', b']}')
            else:
                c = json.loads(b'"'+value+b'"')
                self.content |= bool(c.strip())
                self.positions = tuple(i+1 for i in self.positions
                                       if i < self.end and self.sentence[i] == c)
                self.quote_options()
        elif action == 'next_quote':
            self.begin_quote()
        elif action == 'episode_end':
            self.choices('more', b',', *((b']}',) if self.seen_max else ()))
        elif action == 'more':
            self.advance('episode' if value == b',' else 'next', None)
        elif action == 'next':
            self.dim += 1
            if self.dim == 5:
                self.choices('end', b']')
            else:
                self.choices('record', b',')
        elif action == 'end':
            self.choices('complete')
        else:
            raise RuntimeError('Unknown transition')

    def feed(self, piece):
        """Return a fresh state, or None for an impossible token."""
        if not piece:
            return None
        s = copy(self)
        for c in piece:
            if s.action == 'string':
                if not s.free_byte(c):
                    return None
            else:
                i = len(s.prefix)
                s.options = tuple(p for p in s.options if p[i] == c)
                if not s.options:
                    return None
                s.prefix += bytes([c])
                if s.prefix == s.options[0]:
                    s.advance(s.action, s.prefix)
        return s

    def initials(self):
        if self.action == 'string':
            return None
        return {p[len(self.prefix)] for p in self.options}


def byte_alphabet():
    # Inverse of the reversible ByteLevel alphabet, including split UTF-8.
    visible = [b for b in range(256) if 33 <= b <= 126 or 161 <= b <= 172 or b >= 174]
    hidden = [b for b in range(256) if b not in visible]
    return {**{chr(b): b for b in visible}, **{chr(i+256): b for i,b in enumerate(hidden)}}


class Vocabulary:
    """Build once per verified fast tokenizer. Never treat special tokens as text."""

    def __init__(self, tokenizer, mid):
        if mid not in ('B1','B2','B3') or not tokenizer.is_fast:
            raise ValueError('Expected a reference fast tokenizer')
        self.tok = tokenizer
        decoder = json.loads(tokenizer.backend_tokenizer.to_str())['decoder']
        self.byte_level = mid != 'B3'
        if self.byte_level and decoder['type'] != 'ByteLevel':
            raise ValueError('Unexpected ByteLevel decoder')
        if not self.byte_level:
            chain = decoder.get('decoders', [])
            if ([part['type'] for part in chain] != ['Replace','ByteFallback','Fuse']
                    or chain[0].get('pattern') != {'String':'▁'} or chain[0].get('content') != ' '):
                raise ValueError('Unexpected Gemma decoder')
        inverse = byte_alphabet()
        special = set(tokenizer.all_special_ids)
        special.update(i for i,t in tokenizer.added_tokens_decoder.items() if t.special)
        self.pieces = {}
        buckets = [[] for _ in range(256)]
        for token, i in tokenizer.get_vocab().items():
            if i in special or not token:
                continue
            if self.byte_level:
                if any(c not in inverse for c in token):
                    continue
                piece = bytes(inverse[c] for c in token)
            elif re.fullmatch(r'<0x[\da-fA-F]{2}>', token):
                piece = bytes.fromhex(token[3:5])
            else:
                piece = token.replace('▁',' ').encode()
            self.pieces[i] = piece
            buckets[piece[0]].append(i)
        self.buckets = [np.array(sorted(v), dtype=np.int64) for v in buckets]
        singles = {p for p in self.pieces.values() if len(p) == 1}
        if not all(bytes([c]) in singles for c in range(32,127)):
            raise ValueError('ASCII coverage missing')
        self.ids = np.array(sorted(self.pieces), dtype=np.int64)

    def native(self, ids):
        return self.tok.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False)

    def replay(self, text, source):
        ids = self.tok.encode(text, add_special_tokens=False)
        s = State(source)
        if self.native(ids) != text or b''.join(self.pieces[i] for i in ids) != text.encode():
            raise ValueError('Tokenizer round trip')
        for i in ids:
            s = s.feed(self.pieces[i])
            if s is None:
                raise ValueError('Token violates grammar')
        if s.action != 'complete':
            raise ValueError('Incomplete replay')
        return len(ids)


class GreedyGuard:
    """Transformers logits processor. One fresh instance per prompt, one sequence."""

    def __init__(self, vocabulary, source, prompt_length, stops):
        self.vocab = vocabulary
        self.state = State(source)
        self.offset = prompt_length
        self.stops = frozenset(stops)
        self.selected = []
        if not self.stops or any(type(i) is not int or i < 0 for i in self.stops):
            raise ValueError('Invalid stopping tokens')
        self.forced = 0

    def choose(self, scores):
        # A finite score is required. First try the global argmax. On rejection
        # examine every compatible first-byte bucket, never just a fixed top k.
        best = int(np.argmax(scores))
        if self.state.action == 'complete':
            legal = [i for i in self.stops if i < len(scores) and np.isfinite(scores[i])]
            if not legal:
                raise ValueError('No finite EOS')
            win = min(legal, key=lambda i: (-float(scores[i]), i))
            self.forced += int(win != best)
            return win
        if best not in self.stops and np.isfinite(scores[best]):
            step = self.state.feed(self.vocab.pieces.get(best))
            if step is not None:
                self.state = step
                return best
        initials = self.state.initials()
        pool = (self.vocab.ids if initials is None else
                np.concatenate([self.vocab.buckets[c] for c in sorted(initials)]))
        if pool.size and pool.max() >= len(scores):
            pool = pool[pool < len(scores)]
        # First try the highest remaining score in the bucket. A full stable
        # ordering is needed only if that token crosses an illegal boundary.
        values = scores[pool]
        def candidates():
            if pool.size:
                winner = int(np.argmax(values))
                yield winner
                for j in np.argsort(-values, kind='stable'):
                    if j != winner:
                        yield j
        for j in candidates():
            i = int(pool[j])
            if i in self.stops or not np.isfinite(values[j]):
                continue
            step = self.state.feed(self.vocab.pieces[i])
            if step is not None:
                self.forced += 1
                self.state = step
                return i
        raise ValueError('No legal finite continuation')

    def __call__(self, input_ids, scores):
        if (tuple(input_ids.shape) != (1, self.offset+len(self.selected)) or
                scores.ndim != 2 or scores.shape[0] != 1 or
                (self.selected and int(input_ids[0,-1]) != self.selected[-1])):
            raise ValueError('Only single-sequence greedy decoding is supported')
        token = self.choose(scores[0].detach().float().cpu().numpy())
        self.selected.append(token)
        out = scores.new_full(scores.shape, -float('inf'))
        out[0,token] = scores[0,token]
        return out

    def finish(self, generated):
        if generated != self.selected:
            raise ValueError('Inconsistent generation trace')
        stopped = bool(generated and generated[-1] in self.stops)
        ids = generated[:-1] if stopped else generated
        raw = self.vocab.native(ids)
        stream = b''.join(self.vocab.pieces[i] for i in ids)
        complete = self.state.action == 'complete'
        if stopped and not complete:
            raise ValueError('Premature EOS')
        if complete and stream != raw.encode('utf-8'):
            raise ValueError('Native decoding mismatch')
        return raw, complete, stopped


def challenge(vocab, source, raw):
    """Force premature EOS to rank first, including across multi-byte token boundaries.

    This is a synthetic test of masking, never a prediction. No model or GPU.
    """
    eos = vocab.tok.eos_token_id
    scores = np.zeros(max(len(vocab.tok), int(vocab.ids.max())+1, eos+1)+1, dtype=np.float32)
    proc = GreedyGuard(vocab, source, 0, [eos])
    for expected in vocab.tok.encode(raw, add_special_tokens=False) + [eos]:
        bad = eos if expected != eos else len(scores)-1
        scores[bad], scores[expected] = 9, 8
        actual = proc.choose(scores)
        scores[bad] = scores[expected] = 0
        if actual != expected:
            raise ValueError('Invalid token selected in preflight')
        proc.selected.append(actual)
    if proc.finish(proc.selected) != (raw, True, True) or proc.forced != len(proc.selected):
        raise ValueError('Synthetic challenge failed')
    return proc.forced
