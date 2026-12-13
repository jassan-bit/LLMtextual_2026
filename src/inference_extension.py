"""Exploratory second grid decided after examining 20–300. Synthetic only."""
from .inference_power import OUT,work,save,ProcessPoolExecutor

def grid():
    return [(n,d,1) for n in (1000,1500,2000,2500,3000) for d in (0,.02)]

if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows=[]
        for row in pool.map(work,grid()):
            rows.append(row)
            print(row['n'],row['d'],row['AB'],row['BC'],row['any'],row['all'],flush=True)
    save(OUT/'extension.csv',rows)
