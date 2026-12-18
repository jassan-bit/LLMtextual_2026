from gkg_extra import *
days=pd.date_range('2023-01-01','2026-08-31',freq='MS')
with cf.ThreadPoolExecutor(max_workers=4) as pool:
    a=list(pool.map(gkg,[d.strftime('%Y%m%d')+'150000' for d in days]))
print(pd.Series([x['status'] for x in a]).value_counts())
# Refuerzo dirigido para el único hueco restante fuera de la interrupción de junio.
with cf.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(gkg,['20250809'+t for t in ['060000','090000','120000','140000','160000','180000']]))
# Control posterior de homónimos y promociones.
with cf.ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(gkg,[day+t for day in ['20251221','20251231'] for t in ['060000','090000','120000','140000','160000','180000','200000']]))
with cf.ThreadPoolExecutor(max_workers=3) as pool:
    list(pool.map(gkg,['20251212'+t for t in ['060000','090000','120000','140000','160000','180000']]))
