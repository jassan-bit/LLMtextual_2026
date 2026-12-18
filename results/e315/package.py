from pathlib import Path
import zipfile
d=Path(__file__).resolve().parent
root=d.parents[1]
files={s:d/s for s in ['offline.py','VERIFY.cmd','LOCAL.txt']}
files.update({'membership.csv':root/'results/e21/membership.csv','limits.csv':d/'tables/limits.csv','lib/audit_sealed.py':root/'src/e2/audit_sealed.py'})
for n in ['verify_adj.py','oev_recovery.py','d1_r1_restore.py']:files['lib/'+n]=root/'scripts'/n
with zipfile.ZipFile(d/'E315_Windows.zip','w') as z:
    for path,f in files.items():
        data=f.read_bytes()
        if path.endswith('.cmd'):data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        z.writestr(zipfile.ZipInfo(path),data,compress_type=zipfile.ZIP_DEFLATED)
