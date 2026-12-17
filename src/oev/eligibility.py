"""Prospective admission checks. A screen.csv row alone cannot enter D2 or D3."""
from datetime import date
from src.financial_corpus.d1_benchmark import future_panels

def confirm(dev,d2,d3):
    for name,rows in [('dev',dev),('D2',d2),('D3',d3)]:
        for row in rows:
            date.fromisoformat(row['date'])
            if name!='dev':
                for field in ['full_text','permission_checked','original_verified','linked_btc','event_reviewed','representative']:
                    if row.get(field) is not True:raise ValueError(field)
                if row.get('previous_exposure') is not False:raise ValueError('exposure')
                if not 0<row['inclusion_probability']<=1:raise ValueError('sampling')
        if name!='dev' and len({x['event'] for x in rows})!=len(rows):raise ValueError('duplicate event')
    future_panels(dev,d2,d3)
    occupied=set()
    for rows in [dev,d2,d3]:
        families=set()
        for r in rows:
            for k in ['translation_family','semantic_family','story','canonical','event','version']:
                if not r.get(k):raise ValueError(k)
                families.add((k,r[k]))
        if families&occupied:raise ValueError('family crossing')
        occupied.update(families)
    return len(d2),len(d3)
