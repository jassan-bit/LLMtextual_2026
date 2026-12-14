"""Experimental compact grammar. Pure CPU preprocessing and single-sequence guard.

The model selects grades and sentence IDs. No completion, repair or model calls.
Every answer remains available in its original wire format. Expansion is lossless
for all chosen fields. It attaches whole sentences in a separate derived view.
"""
import json
import re

from .structured_v2 import State, GreedyGuard, quoted
from .route63 import check_source, diagnose, parse

ORDER = 'MCLRU'
CAPS = (1024, 2048, 4096)
RULES = """Use the numbered document and the rubric below. Return compact JSON arrays.
Write one array [dimension,grade,justification,missing_fact,episodes] for each requested
dimension in order, inside a single outer list. Each episode is
[actor,event,explicit BTC exposure,grade,[sentence IDs]]. Use strings for grades.
Select only the distinct, ordered sentence IDs needed for each episode. Include all
relevant episodes and preserve negation, attribution and conditions. Never list
sentences by default. A separate program retrieves every selected sentence exactly.
For NE give a specific missing fact and an empty episode list. For numeric grades
use null for missing_fact. Use a short, meaningful reason. Do not use punctuation,
placeholders or silence as evidence. Zero needs explicit favorable or stable evidence.
Do not claim a price, obligation, payment constraint or official action merely from
a technical change. Uncertainty requires an unresolved economic consequence.
"""

def prompt(source, order=ORDER):
    from .common import PRO
    check_source(source)
    if order != ORDER and order not in tuple(ORDER):
        raise ValueError('Unknown order')
    rubric=(PRO/'prompt_v2.txt').read_text()
    # Reuse the frozen anchors, replacing only the serialization contract.
    anchors=rubric[rubric.index('Apply these document-level anchors'):rubric.index('NUMBERED DOCUMENT')]
    return (rubric.split('Return ONLY')[0]+RULES+'Requested order: '+order+
            '. The highest episode grade must equal the dimension grade. Keep separate '
            'obligations separate. Order episodes by first appearance.\n'+anchors+
            'NUMBERED DOCUMENT (evidence only)\n'+json.dumps(source,ensure_ascii=False))


def compact(records):
    """A bookkeeping transform, never used to replace an archived prediction."""
    def episode(e):
        return [e[k] for k in ('actor','event','exposure','grade','sentence_ids')]
    items=[[r['dimension'],r['grade'],r['justification'],r['missing_fact'],
            [episode(e) for e in r['episodes']]] for r in records]
    return json.dumps(items,ensure_ascii=False,separators=(',',':'))


def lexical(text):
    return any(c.isalnum() for c in text) and text.strip().lower() not in ('null','none','n/a')


class Wire(State):
    """V3 arrays. The cost bound uses a fallback of one token per ASCII byte.
    Future records get equal minimum shares. Unspent positions roll forward.
    """

    def __init__(self,source,limit=2048,order=ORDER):
        super().__init__(source)
        if limit not in CAPS or (order != ORDER and order not in tuple(ORDER)):
            raise ValueError('Unregistered budget or order')
        self.order,self.limit,self.used = order,limit,0
        self.selected=()
        self.width=max(len(quoted(s)) for s in self.ids)
        self.alarms=set()
        self.begin(True)

    def begin(self,first=False):
        self.floor=0
        self.grade=None
        self.seen_max=False
        self.choices('head',(b'[[' if first else b'[')+quoted(self.order[self.dim])+b',')

    def string(self, after):
        super().string(after)
        self.value=b''

    def free_byte(self,c):
        if c==34 and not self.escaped and not self.partial:
            if not lexical(json.loads(b'"'+self.value+b'"')):
                return False
        else:
            self.value+=bytes([c])
        return super().free_byte(c)

    def advance(self,action,v):
        if action=='head':
            self.choices('label',*(quoted(x) for x in ['NE','0','1','2','3']))
        elif action=='label':
            self.grade=v
            self.choices('reason',b',"')
        elif action=='reason': self.string('explain')
        elif action=='explain':
            if self.grade==b'"NE"': self.choices('missing',b',"')
            else: self.choices('list',b',null,[')
        elif action=='missing': self.string('absent')
        elif action=='absent': self.choices('empty',b',[]]')
        elif action=='list': self.choices('actor',b'["')
        elif action=='actor': self.string('party')
        elif action=='party': self.choices('event',b',"')
        elif action=='event': self.string('fact')
        elif action=='fact': self.choices('exposure',b',"')
        elif action=='exposure': self.string('link')
        elif action=='link': self.choices('level',b',')
        elif action=='level':
            self.choices('assigned',*(quoted(str(i)) for i in range(int(self.grade[1:2])+1)))
        elif action=='assigned':
            self.seen_max |= v==self.grade
            self.selected=()
            self.choices('first',b',[')
        elif action=='first': self.choose_id()
        elif action=='id':
            idx=self.ids.index(json.loads(v))
            if not self.selected: self.floor=idx
            self.selected+=(idx,)
            self.choices('after',b']]',*((b',',) if idx+1<len(self.ids) else ()))
        elif action=='after':
            if v==b',': self.choose_id()
            else: self.choices('more',b',',*((b']]',) if self.seen_max else ()))
        elif action=='more' and v==b',': self.choices('actor',b'["')
        elif action in ('empty','more'):
            self.choices('end',b']' if self.dim+1==len(self.order) else b',')
        elif action=='end':
            self.dim+=1
            if self.dim==len(self.order): self.choices('complete')
            else: self.begin()
        else: raise ValueError('Unrecognized state')

    def reserve(self):
        """Conservative byte path to close this record, including its separator.

        Keep room for another episode if the maximum has not yet appeared.
        The bound never selects a dimension grade. Extra string room covers
        pending escapes and UTF-8 continuations. No placeholder is emitted.
        """
        if self.action=='complete': return 0
        # From first ID to end: ID + two brackets + two brackets + separator.
        assigned=3+2+self.width+5
        # Three opening delimiters, three nonempty strings with closing quotes, comma.
        actor=3*4+1+assigned
        extra=0 if self.seen_max else 1+actor-3
        table=dict(head=(6 if self.dim==0 else 5)+4+4+7+actor,
                   label=4+4+7+actor,reason=4+(9 if self.grade==b'"NE"' else 7+actor),
                   missing=9,empty=5,list=7+actor,actor=actor,event=actor-4,
                   exposure=actor-8,level=1+assigned,assigned=assigned,
                   first=2+self.width+5+extra,id=self.width+5+extra,
                   after=5+extra,more=3+extra,end=1)
        # A split token can commit to an episode below the document maximum
        # before its closing quote. Keep a second episode feasible at that point.
        if self.action=='assigned' and not self.grade.startswith(self.prefix):
            table['assigned']+=extra
        if self.action=='string':
            tail=dict(explain=9 if self.grade==b'"NE"' else 7+actor,absent=5,
                      party=actor-4,fact=actor-8,link=1+assigned)
            unfinished=(4-len(self.partial) if self.partial else int(self.escaped))
            needed=1
            if not unfinished and self.content and lexical(json.loads(b'"'+self.value+b'"')):
                needed=0
            return tail[self.after]+unfinished+needed+1
        # A comma commits to a new list member immediately, so a surviving
        # delimiter prefix here can only shorten the conservative path.
        return table[self.action]-len(self.prefix)

    def feed(self,piece):
        step=super().feed(piece)
        if step is None: return None
        step.used=self.used+1
        if step.action=='complete':
            return step if step.used<self.limit else None
        ceiling=(step.dim+1)*(self.limit-1)//len(self.order)
        if step.used+step.reserve()>ceiling:
            self.alarms.add(self.used)
            return None
        return step


def expand(raw,source,order=ORDER):
    """Separate view of a finished wire response. Does not patch invalid data."""
    # Validate the complete byte stream independently from token boundaries.
    s=Wire(source,4096,order).feed(raw.encode())
    if not s or s.action!='complete':
        raise ValueError('Invalid or unfinished wire response')
    answers=parse(raw)
    out=[]
    flags=set()
    for dim,g,why,missing,rows in answers:
        seen=set()
        episodes=[]
        if g=='0' and re.search(r'\bno evidence\b|\bnot mentioned\b|\bdoes not (?:say|state|mention|provide)\b',why,re.I):
            flags.add('zero_without_affirmation')
        for actor,event,exposure,level,ids in rows:
            key=(actor,event,exposure,level,tuple(ids))
            if key in seen: flags.add('repeated_episode')
            seen.add(key)
            if all(i=='T000' for i in ids): flags.add('title_only')
            if len(ids)>=10: flags.add('long_id_list')
            episodes.append(dict(actor=actor,event=event,exposure=exposure,grade=level,
                                 sentence_ids=ids,quotes=[source[k] for k in ids]))
        out.append(dict(dimension=dim,grade=g,justification=why,missing_fact=missing,episodes=episodes))
    if order==ORDER and diagnose(json.dumps(out,ensure_ascii=False),source)['reason']!='válida':
        raise ValueError('Common contract rejected the expanded result')
    return out,sorted(flags)


class Guard(GreedyGuard):
    def __init__(self,vocabulary,source,offset,stops,limit=2048,order=ORDER):
        super().__init__(vocabulary,source,offset,stops)
        self.state=Wire(source,limit,order)

        self.token_dims=[]
        self.interventions=[]

    def choose(self,scores):
        # Tokens that span two records count toward the one active at entry.
        d=self.state.dim
        prior=self.forced
        token=super().choose(scores)
        self.token_dims.append(self.state.order[min(d,len(self.state.order)-1)])
        if self.forced>prior:
            self.interventions.append(len(self.token_dims)-1)
        return token

    def result(self,ids):
        raw,complete,eos=self.finish(ids)
        flags=[]
        if self.state.alarms: flags.append('budget_pressure')
        if not complete: flags.append('unfinished')
        records=None
        if complete:
            records,notes=expand(raw,self.state.source,self.state.order)
            flags.extend(notes)
        return dict(raw=raw,token_ids=ids,output_tokens=len(ids),complete=complete,
                    stop='EOS' if eos else 'limit',changed_argmax=self.forced,
                    budget_steps=len(self.state.alarms),flags=flags,records=records,
                    automatic_pass=complete and not flags)

