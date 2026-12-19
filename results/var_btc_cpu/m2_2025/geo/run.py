import audit as a
a.init()
for a.name,key in [('Llama','M2-LL'),('Gemma','M2-LG')]:
    a.prepare(key)
    for stage,A in [('X',a.X),('R',a.R),('Y',a.Y)]:
        V=a.spectrum(A,stage)
        for y in [2024,2025,2026]:a.local(A,stage,y)
        if stage!='R':a.geo(A,V,stage)
        a.save()
