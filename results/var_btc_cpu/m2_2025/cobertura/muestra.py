from eventos.estudio_eventos import inputs,np,pd
def muestra(d,t):
    rng=np.random.default_rng(181226)
    s=d.groupby(['year','publish_date']).s.nunique()
    dates=[]
    for y in [2025,2026]:
        a=s[y][s[y]>=2].index
        for yes in [True,False]:
            dates.extend(rng.choice(a[a.isin(t[t.ok].date)==yes],4,replace=False))
    return [d[d.publish_date==date] for date in dates]
if __name__=='__main__':
    d,t,c=inputs()
    for k,g in enumerate(muestra(d,t)):
        print(k,len(g),g.publish_date.iloc[0],g.s.value_counts().to_dict())
