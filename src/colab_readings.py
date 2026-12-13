"""Independent readings and adjudication for the 17 cases only. No network or generation.

A reviewer must confirm the actual source version. A chat summary alone is insufficient.
No part of the returned registry should be committed. Print aggregate metrics only.
"""
import argparse
import csv
import json
import re
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from collections import defaultdict
from itertools import product

from .common import PRO, DIM, ROOT, read
from .colab_session import SCOPE, ARMS, data
from .colab_report import load_runs
from .colab_audit import fingerprint, require
from .evaluation import agreement
from .pilot_metrics import GRADES, INVALID
from .pilot_agreement import finite
from .route63 import paired


def private(path):
    path = Path(path).resolve()
    require(not path.is_relative_to(ROOT),'Reader data must remain private, outside Git')
    return path


def packet(docs, role):
    assignment = read(PRO/'annotation/assignment.csv')
    sub = assignment[(assignment.reader_slot==role)&(assignment.stage=='validation')].sort_values('order')
    mapping = dict(zip(sub.packet,sub.version))
    require(len(mapping)==len(sub)==17 and set(mapping.values())==set(docs),'Assignment')
    raw = ''.join(json.dumps(dict(id=k,document=docs[v]),ensure_ascii=False)+'\n'
                  for k,v in mapping.items())
    return mapping, sha256(raw.encode()).hexdigest()


def check_episode(e, src):
    require(e.get('grade') in GRADES[1:] and all(isinstance(e.get(k),str) and e[k].strip()
            for k in ('actor','event','exposure','citations')), 'Missing episode')
    parts = re.split(r'\r?\n(?=(?:T000|S\d{3,}) \| )',e['citations'])
    indices = []
    for line in parts:
        sid,sep,quote = line.partition(' | ')
        require(sep and quote.strip() and sid in src and quote in src[sid], 'Quote mismatch')
        indices.append(list(src).index(sid))
    require(indices==sorted(set(indices)),'Repeated or out-of-order citations')
    return indices


def collect(response, docs, role):
    mapping, signature = packet(docs,role)
    require(response['role']==role and response['signature']==signature and response['rubric']=='v2',
            'Wrong reader or version')
    require(set(response['answers']) <= {p+'-'+d for p in mapping for d in DIM},'Unassigned case')
    accepted = {}
    for code,item in response['answers'].items():
        p,d = code.split('-')
        v = mapping[p]
        if item.get('checked') is not True:
            continue
        require(item['grade'] in GRADES and item['reason'].strip(), 'Unexplained reading')
        require(datetime.fromisoformat(item['date_utc']).tzinfo is not None, 'Timestamp')
        require(item.get('source_reviewed', True) is True, 'Pending full text check')
        eps = item['episodes']
        require(isinstance(eps,list), 'Episode list')
        if item['grade']=='NE':
            require(item['missing'].strip() and not eps, 'Missing fact needed for NE')
        else:
            require(eps and not item['missing'].strip(), 'Check numerical decision')
            for e in eps:
                check_episode(e, docs[v])
            require(item['grade']==max(e['grade'] for e in eps), 'Maximum grade')
        accepted[v,d] = item
    return accepted


def agreement_report(a,b):
    result = {}
    for d in DIM:
        keys = sorted(k for k in a.keys()&b.keys() if k[1]==d)
        result[d] = dict(paired=len(keys),pending=17-len(keys))
        if keys:
            aa,bb = [[r[k]['grade'] for k in keys] for r in (a,b)]
            result[d].update(finite(agreement(aa,bb)))
            overlap = []
            for k in keys:
                x,y = [{line.split(' | ',1)[0] for e in r[k]['episodes']
                        for line in re.split(r'\r?\n(?=(?:T000|S\d{3,}) \| )',e['citations'])}
                        for r in (a,b)]
                if x and y:
                    overlap.append(len(x&y)/len(x|y))
            result[d].update(jaccard=sum(overlap)/len(overlap) if overlap else None,
                             pairs_with_citations=len(overlap))
    return result


def adjudicate(folder,refs,docs,a,b):
    keys = set(product(docs,DIM))
    require(set(a)==set(b)==keys,'Need two complete and independent readings')
    with private(folder/'consenso_validacion.csv').open(encoding='utf-8-sig',newline='') as fh:
        rows = list(csv.DictReader(fh))
    consensus = {(r['version'],r['dimension']):r for r in rows}
    require(set(consensus)==keys and len(rows)==85,'Consensus coverage')
    occurrences = json.loads(private(folder/'episodios_consenso.json').read_text())
    require(set(occurrences)==set(docs),'List every case, even empty ones')
    gold = []
    for v in refs.index:
        grades,events,families = [],[],set()
        require(set(occurrences[v])==set(DIM),'Every dimension must be reviewed')
        for d in DIM:
            k = (v,d)
            r = consensus[k]
            require(r['grade_A']==a[k]['grade'] and r['grade_B']==b[k]['grade']
                    and r['consensus'] in GRADES and all(r[x].strip() for x in
                    ('same_event_check','adjudicator','reason','date_utc')), 'Pending adjudication')
            require(datetime.fromisoformat(r['date_utc']).tzinfo is not None,'Adjudication date')
            families.add(r['same_event_check'].strip())
            grade = r['consensus']
            grades.append(grade)
            eps = occurrences[v][d]
            require(isinstance(eps,list) and ((grade=='NE') == (not eps)), 'Episode coverage')
            for ep in eps:
                check_episode(ep,docs[v])
                signature = fingerprint(v,[ep['actor'],ep['event'],ep['exposure'],d,ep['grade']])
                events.append((signature,'digest','digest',d,ep['grade']))
            if eps:
                require(max(e['grade'] for e in eps)==grade, 'Adjudicated maximum')
        require(len(families)==1, 'Confirm one adjudicated event family per case')
        gold.append(dict(id=v,grades=grades,group=families.pop(),stage='validation',events=events,
                    date=refs.loc[v,'date'],text_hash=refs.loc[v,'sha256_version_textual']))
    return gold


def compute(gold, runs, support):
    """Compare complete 5-field hashes as multisets per document, not field projections."""
    out = {}
    expected = set()
    for arm in ARMS:
        systems = defaultdict(list)
        for m in SCOPE:
            _,docs,extra = runs[m,arm]
            for g in gold:
                v = g['id']
                grades = docs[v]['grades']
                events = [(e['signature'],'digest','digest',e['dimension'],e['grade'])
                          for e in extra['episodes'][v]]
                verdicts = []
                for d, grade in zip(DIM,grades):
                    k = '/'.join([m,arm,v,d])
                    if grade not in (INVALID,'NE'):
                        expected.add(k)
                        require(k not in support or type(support[k]) is bool, 'Blind verdict must be boolean')
                    verdicts.append(support.get(k))
                systems[m].append(dict(g,grades=grades,events=events,support=verdicts))
        groups = len(set(r['group'] for r in gold))
        arm_out = {}
        for block in (1,4,2,8):
            if groups<block:
                continue
            stats = paired(gold,systems,B=10000,block=block)
            # Field projections on digests are not meaningful, expose only complete tuples.
            stats.pop('documents')
            arm_out[block] = stats
        out[arm] = arm_out
    require(set(support)<=expected,'Unexpected verdict')
    return out


def review(folder,final=False):
    folder = private(folder)
    refs, docs = data(folder)
    readers = []
    for role in 'AB':
        f = private(folder/('lectura_'+role+'.json'))
        readers.append(collect(json.loads(f.read_text()),docs,role) if f.exists() else {})
    a,b = readers
    result = dict(validated_A=len(a),validated_B=len(b),pre_consensus=agreement_report(a,b),
                  comparisons=None)
    if final:
        gold = adjudicate(folder,refs,docs,a,b)
        _,runs = load_runs()
        support_path = private(folder/'respaldo_ciego.json')
        support = json.loads(support_path.read_text()) if support_path.exists() else {}
        result['comparisons'] = compute(gold,runs,support)
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    ap.add_argument('--adjudicated',action='store_true')
    args=ap.parse_args()
    print(json.dumps(review(args.folder,args.adjudicated),allow_nan=False,indent=2,
                     default=lambda x:x.item()))
