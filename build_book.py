"""Build the Jupyter Book and its portable version from repository inputs."""
import csv
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
BOOK = ROOT / "jbook"
RESULTS = ROOT / "replication" / "results"
OUT = ROOT / "book-dist"
PAGES = "index senales corpus modelos piloto verificador validacion manuscrito".split()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def bundle():
    calendar = read(RESULTS.parent / "derived" / "calendar.csv")
    monthly = {}
    years = [r for r in calendar if r['period'] in ('2025','2026')]
    assert len({r['fecha_objetivo_utc'] for r in years}) == len(years)
    for r in years:
        key = r["fecha_objetivo_utc"][:7]
        counts = monthly.setdefault(key, [0,0,0,0])
        en, full, any_text = map(int, (r["English"],r["Full"],r["Any"]))
        group = 0 if en else 1 if full else 2 if any_text else 3
        counts[group] += 1
    totals = list(map(sum, zip(*monthly.values())))
    coverage = read(RESULTS / "availability.csv")
    expected = [sum(int(r[k]) for r in coverage if r["period"] in ("2025","2026"))
                for k in ("Days","Any","English","HeadlineOnly")]
    if [sum(totals),sum(totals[:3]),totals[0],totals[2]] != expected:
        raise ValueError("Calendar does not match availability summary")
    rubric = (ROOT / "protocol/rubrica_v2.md").read_text(encoding="utf-8")
    cells = re.findall(r"^\| ([MCLRU](?:[0-3]|-NE)) \| ([^|]*) \|$",rubric,re.M)
    assert len(dict(cells)) == 25
    models = read(ROOT / "protocol/models.csv")
    assert len({r["model_id"] for r in models})==13
    for r in models:
        assert r['model_card'] == 'https://huggingface.co/'+r['model_id']
    scores = {key: read(RESULTS / (key + ".csv")) for key in
              ("always_NE","linear","two_stage","grade_counts","lexical")}
    return dict(months=monthly, periods=coverage, models=models, rubric=dict(cells),
                scores=scores, versions=sum(int(r['versions']) for r in read(RESULTS/'inventory.csv')))


def main():
    data = bundle()
    entries = []
    for page in PAGES:
        md = (BOOK/(page+".md")).read_text(encoding="utf-8")
        title = md.splitlines()[0].lstrip('# ')
        content = re.sub(r"<[^>]*>|\]\([^)]*\)|[#|*\[]"," ",md)
        if page=="modelos":
            content += " " + " ".join(r["model_id"] for r in data["models"])
        if page=="senales":
            content += " " + " ".join(data["rubric"].values())
        entries.append([page,title," ".join(content.split())])
    data["search"] = entries
    (BOOK / "_static/study.js").write_text(
        "window.study="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";\n",encoding="utf-8")
    cli = Path(sys.executable).parent / ("jupyter-book.exe" if sys.platform=="win32" else "jupyter-book")
    subprocess.run([str(cli),"build",str(BOOK),"--all","-W","--keep-going"],check=True,cwd=ROOT)
    built = BOOK / "_build/html"
    OUT.mkdir(exist_ok=True)
    (OUT / "_static").mkdir(exist_ok=True)
    pdf=ROOT/"paper/llm_bitcoin.pdf"
    shutil.copy2(pdf,built/pdf.name)
    shutil.copy2(pdf,OUT/pdf.name)
    files = [pdf.name]
    for asset in ("reader.css","reader.js","study.js"):
        rel = "_static/"+asset
        shutil.copy2(built/rel,OUT/rel)
        files.append(rel)
    for page in PAGES:
        name=page+".html"
        source=(built/name).read_text(encoding="utf-8")
        source=re.sub(r'<script type="text/x-thebe-config">.*?</script>\s*<script>kernelName.*?</script>',"",source,flags=re.S)
        assert 'data-page="'+page+'"' in source and '<h1>' in source
        (OUT/name).write_text(source,encoding="utf-8")
        files.append(name)
    for page in PAGES:
        source=(OUT/(page+'.html')).read_text(encoding='utf-8')
        for link in re.findall(r'(?:src|href)="([^"]+)"',source):
            link=html.unescape(link).split('#')[0]
            if link and not link.startswith("https://"):
                assert link in files, (page,link)
    with zipfile.ZipFile(OUT/"Jupyter_Book_Bitcoin.zip","w",zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(OUT/name,name)
    print("Verified",len(PAGES),"chapters. Open",OUT/"index.html")


if __name__ == "__main__":
    main()
