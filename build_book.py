"""Build the Jupyter Book and its portable version from repository inputs."""
import book_route63
import book_inference
from book_pilot import read_pilot, pilot_assets, portable_material
from book_eda import extend, extra_files, offline_files
from book_support import portable, verify, enrich
import csv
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
PAGES = "index senales corpus modelos piloto verificador validacion manuscrito".split() + [f"e1-{i:02}" for i in range(1,68)]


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
    enrich(ROOT, data)
    extend(ROOT,BOOK,data,read)
    pilot = read_pilot(ROOT,BOOK,read)
    book_route63.prepare(ROOT,BOOK,read)
    extra = book_inference.prepare(ROOT,BOOK,read)
    entries = []
    for page in PAGES:
        md = (BOOK/(page+".md")).read_text(encoding="utf-8")
        title = md.splitlines()[0].lstrip('# ')
        content = re.sub(r"<[^>]*>|\]\([^)]*\)|[#|*\[]"," ",md)
        if page in ("e1-59","e1-60","e1-61"):
            for k in {"e1-59":["products"],"e1-60":["controls","rubric","pages"],"e1-61":["references"]}[page]:
                content+=" "+" ".join(" ".join(v.values()) for v in extra[k])
        if page=="modelos":
            content += " " + " ".join(r["model_id"] for r in data["models"])
        if page=="senales":
            content += " " + " ".join(data["rubric"].values())
        if page=="e1-14": content += " " + " ".join(" ".join(r.values()) for r in data["refs"])
        if page=="e1-08": content += " " + " ".join(" ".join(r.values()) for r in data["cases"])
        if page=="e1-33": content += " " + " ".join(" ".join(r.values()) for r in data["more"])
        if page=="e1-45": content+=" "+" ".join(" ".join(r.values()) for r in pilot["studies"])
        entries.append([page,title," ".join(content.split())])
    data["search"] = entries
    scenarios = read(ROOT / 'results/diagnostics/e1_v3/scenarios.csv')
    assert [int(r['max_new_tokens']) for r in scenarios] == [1024,2048,4096]
    assert all(not r['billed'] and int(r['joint_requests'])==87 for r in scenarios)
    data["v3_budget"] = scenarios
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
    files = [pdf.name] + extra_files(ROOT,OUT) + pilot_assets(ROOT,OUT) + book_route63.assets(ROOT,OUT) + book_inference.assets(ROOT,OUT)
    for asset in ("reader.css","reader.js","study.js","entrega.js","eda.js","edadata.js","eda.css","pilotdata.js","pilot.js","pilot.css","route63data.js","route63.js","route63.css","inferencedata.js","inference.js","inference.css"):
        rel = "_static/"+asset
        shutil.copy2(built/rel,OUT/rel)
        files.append(rel)
    for path in sorted((BOOK/"figures").glob("*.svg")):
        rel = "figures/"+path.name
        (OUT/"figures").mkdir(exist_ok=True)
        shutil.copy2(path,OUT/rel)
        files.append(rel)
    for src in ("protocol/literatura.csv","protocol/casos_sinteticos.csv","protocol/prompt_v2.txt",
                "protocol/demo.document.json","protocol/demo.response.json","protocol/extraction.schema.json",
                "notebooks/01_atencion.ipynb","notebooks/02_evidencia.ipynb"):
        rel = "recursos/"+Path(src).name
        (OUT/"recursos").mkdir(exist_ok=True)
        shutil.copy2(ROOT/src,OUT/rel)
        files.append(rel)
    for page in PAGES:
        name=page+".html"
        source=(built/name).read_text(encoding="utf-8")
        source=re.sub(r'<script type="text/x-thebe-config">.*?</script>\s*<script>kernelName.*?</script>',"",source,flags=re.S)
        assert 'data-page="'+page+'"' in source and '<h1>' in source
        source=portable(source,data)
        (OUT/name).write_text(source,encoding="utf-8")
        files.append(name)
    verify(OUT,PAGES,files)
    with zipfile.ZipFile(OUT/"Jupyter_Book_Bitcoin.zip","w",zipfile.ZIP_DEFLATED) as z:
        def add(path,name):
            info = zipfile.ZipInfo(name, date_time=(2026,12,14,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, path.read_bytes())
        for name in sorted(files):
            add(OUT/name,name)
        for name in ("protocol/casos_sinteticos.csv","protocol/prompt_v2.txt","protocol/demo.document.json",
                     "protocol/demo.response.json","protocol/extraction.schema.json","replication/verifier.py",
                     "replication/extraction.py","jbook/requirements.txt","run_notebooks.py",
                     "notebooks/01_atencion.ipynb","notebooks/02_evidencia.ipynb"):
            add(ROOT/name,name)
        # Only the verification inputs and aggregates, never local forms or response text.
        campaign = 'results/colab/E1-COLAB-VALIDACION-01/'
        outputs = [m+'_'+a+'.json' for m in ('B1','B2','B3') for a in ('compact','original')]
        outputs += ['agreement_v2.json', 'preflight_tokens.csv', 'audit_a100.json',
                    'summary.csv', 'format_errors.csv', 'windows.csv', 'documents.csv',
                    'document_pairs.csv', 'preflight.json']
        release = ['protocol/annotation/assignment.csv', 'protocol/annotation/README.md',
                   'colab/README.md', 'protocol/route63/structured_v2.json'] + [campaign+name for name in outputs]
        release += ['protocol/route63/'+name for name in
                    ('structured_v3.md','structured_v3.json','selection_v3.md')]
        release += ['results/diagnostics/e1_v3/'+name for name in
                    ('agreement.csv','by_dimension.csv','confusion.csv','scenarios.csv','diagnostic.json','cpu.json')]
        for name in sorted(set(offline_files(ROOT)+portable_material(ROOT)+book_route63.materials()+book_inference.materials()+release)):
            add(ROOT/name,name)
    print("Verified",len(PAGES),"chapters. Open",OUT/"index.html")


if __name__ == "__main__":
    main()
