"""Whole-panel binary transition bounds. For voting, TP changes are identified."""
from bounds import *
b=pd.read_csv(T/'binary.csv').set_index('system')
rows=[]
for r in pd.read_csv(T/'limits.csv').query("panel=='FULL'").itertuples():
    orig=b.loc[r.base.replace('ALL','B1')]
    if r.rule.startswith('C8'):assert r.TP_lo==r.TP_hi
    fixed=[r.FP_fixed_lo+r.FN_fixed_lo,r.FP_fixed_hi+r.FN_fixed_hi]
    lost=[r.TP_lost_lo+r.TN_lost_lo,r.TP_lost_hi+r.TN_lost_hi]
    kept=[orig.TP+orig.TN-z for z in reversed(lost)]
    wrong=[orig.FP+orig.FN-z for z in reversed(fixed)]
    assert all(sum(pair)==250 for pair in zip(fixed,lost,kept[::-1],wrong[::-1]))
    rows.append([r.base,r.rule,*fixed,*lost,*kept,*wrong,0,1,r.TP_lo/81,r.TP_hi/81,1-r.FP_hi/169,1-r.FP_lo/169])
save('transitions',pd.DataFrame(rows,columns='base rule recovered_min recovered_max lost_min lost_max kept_min kept_max persistent_min persistent_max abstentions coverage recall_min recall_max specificity_min specificity_max'.split()))
for name in ['control_calls','keywords']:
    save(name,pd.read_csv(T/(name+'.csv')))
