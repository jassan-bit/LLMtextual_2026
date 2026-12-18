"""Read a pinned private snapshot via the default browser. Verify locally before unlocking."""

import getpass, hashlib, time, webbrowser, io, json, math, os, sys, tempfile, warnings, zipfile
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.hashes import SHA256

COMMIT = "4ee4a599fce8493e97560f88ea5c00dd2e66f0a1"
HEAD = "dfae721224317287bec5b3814f3b9f61057aa4be732b71f7f81177a56624fea6"
PANEL = "97b8af4368b8515aa9e369718b8cec9f5dbafc83e5b979187b9e558cc6b67c80"
ARCHIVE = "5868b20cbca4bd1581750818511b5dc8cb72b4386dbc55ad0684d15f3c732646"


def sha(b):
    return hashlib.sha256(b).hexdigest()


run = sha(b"E319/P3/five/ids/58c3687")[:32]


def check(v):
    if not v:
        raise ValueError("integrity")


def derive(k, s, i):
    return HKDF(algorithm=SHA256(), length=32, salt=s, info=i).derive(k)


def snapshot(path):
    with zipfile.ZipFile(path) as z:
        prefix = f"e319/{run}/"
        entries = {
            i.filename.partition("/")[2]: i
            for i in z.infolist()
            if i.filename.partition("/")[2].startswith(prefix) and not i.is_dir()
        }
        check(
            len(entries) == 60
            and all(104 <= i.file_size <= 65536 for i in entries.values())
        )
        return [z.read(entries[f"{prefix}{i:05}.box"]) for i in range(60)]


def fetch(home):
    url = f"https://github.com/jassan-bit/LLMtextual_2026_private/archive/{COMMIT}.zip"

    def candidates():
        return sorted(
            home.glob(f"LLMtextual_2026_private-{COMMIT}*.zip"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )

    if not candidates():
        print(
            "Abriendo GitHub en tu navegador. Si pregunta, guarda el ZIP en Descargas sin extraerlo."
        )
        webbrowser.open(url)
    for _ in range(180):
        for p in candidates():
            try:
                if zipfile.is_zipfile(p):
                    return snapshot(p)
            except (PermissionError, FileNotFoundError, zipfile.BadZipFile):
                continue
        time.sleep(1)
    print(
        "No se encontro el ZIP en Descargas. Comprueba tu sesion en GitHub y la carpeta de descarga."
    )
    raise TimeoutError()


def chain(blobs, head=HEAD):
    check(len(blobs) == 60)
    prev = bytes(32)
    for i, b in enumerate(blobs):
        check(len(b) >= 104 and b[:44] == b"E318" + i.to_bytes(8, "big") + prev)
        prev = hashlib.sha256(b).digest()
    check(prev.hex() == head)


candidate_run = sha(b"E319/P3/five/evidence/dc88e6a")[:32]


def decode(blobs, secret, run_id=run, trace=None):
    check(run_id in (run, candidate_run))
    s = bytes.fromhex(run_id)
    key = derive(derive(secret, s, b"E319/store-master"), s, b"E319/private")
    rows = {}
    docs = []
    for i, b in enumerate(blobs):
        k = derive(key, b[44:76], b"E318/journal/" + i.to_bytes(8, "big"))
        ev = json.loads(AESGCM(k).decrypt(b[76:88], b[88:], b[:76]))
        check(ev["index"] == i // 2 and ev["state"] == ("started", "completed")[i % 2])
        if not i % 2:
            continue
        r = ev["record"]
        d = r["document"]
        t = r["task"]
        check(t == ["extract", *"MCLRU"][i // 2 % 6] and r["error"] is None)
        if trace is not None:
            trace[d, t] = (r["doc_hash"], r["prompt"], r["tokens"])
        if t == "extract":
            docs.append(d)
            continue
        check(
            d == docs[-1]
            and (d, t) not in rows
            and r["labels"] == [32, 33]
            and r["forward"] == 1
        )
        a = r["stats"]
        m = a["z1"] - a["z0"]
        check(
            math.isfinite(m)
            and m == a["margin"]
            and abs(a["q"] - 1 / (1 + math.exp(-m))) < 1e-12
        )
        check(r["decision"] == ("positive" if m >= 0 else "negative"))
        ids = {e["id"] for e in r["evidence"]}
        check(len(ids) == r["citation_count"] and r["review"] == (m >= 0 and not ids))
        rows[d, t] = (m, ids)
    check(
        sha(json.dumps(docs, separators=(",", ":")).encode()) == PANEL
        and len(rows) == 25
    )
    check(
        run_id == candidate_run
        or (
            sum(m >= 0 for m, c in rows.values()) == 21
            and sum(bool(c) for m, c in rows.values()) == 16
            and sum(m >= 0 and not c for m, c in rows.values()) == 6
        )
    )
    return rows


def human(archive, private):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            for name in (
                "bridge_e2.py",
                "audit_sealed.py",
                "verify_adj.py",
                "d1_r1_restore.py",
                "oev_recovery.py",
            ):
                z.extract(name, root)
            with zipfile.ZipFile(io.BytesIO(z.read("D1_R1_ADJ_v1.zip"))) as sub:
                sub.extractall(root)
        sys.path.insert(0, tmp)
        try:
            import bridge_e2

            return bridge_e2.human(
                root, private, getpass.getpass("Frase privada D1 (oculta): ")
            )
        finally:
            sys.path.pop(0)


def div(a, b):
    return a / b if b else None


def metrics(y, x):
    tp, tn, fp, fn = [
        sum((a, b) == (u, v) for a, b in zip(y, x))
        for u, v in ((1, 1), (0, 0), (0, 1), (1, 0))
    ]
    return dict(
        TP=tp,
        TN=tn,
        FP=fp,
        FN=fn,
        exactitud=div(tp + tn, len(y)),
        precision=div(tp, tp + fp),
        sensibilidad=div(tp, tp + fn),
        especificidad=div(tn, tn + fp),
        F1=div(2 * tp, 2 * tp + fp + fn),
        MCC=div(
            tp * tn - fp * fn, math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        ),
    )


def ranking(y, s):
    p = sum(y)
    n = len(y) - p
    if not p * n:
        return dict(ROC_AUC=None, PR_AUC=None, AP=None)
    tp = fp = area = ap = roc = 0
    prev = 1
    for score in sorted(set(s), reverse=True):
        group = [a for a, b in zip(y, s) if b == score]
        pos = sum(group)
        neg = len(group) - pos
        roc += neg * (tp + pos / 2)
        tp += pos
        fp += neg
        prec = tp / (tp + fp)
        area += pos / p * (prev + prec) / 2
        ap += pos / p * prec
        prev = prec
    return dict(ROC_AUC=roc / (p * n), PR_AUC=area, AP=ap)


def compare(rows, ref):
    check(len(ref) == 50 and all(set(a) == set("MCLRU") for a in ref.values()))
    y = []
    s = []
    c = []
    hit = 0
    for (d, t), (m, ids) in rows.items():
        g, segments = ref[d][t][:2]
        check(type(g) == int and g in (-1, 0, 1, 2, 3))
        y.append(int(g >= 0))
        s.append(m)
        c.append(int(bool(ids)))
        hit += int(g >= 0 and bool(ids.intersection(segments)))
    check(len(y) == 25)
    x = [int(m >= 0) for m in s]

    def count(a, b, v):
        return sum(z == (a, b, v) for z in zip(y, x, c))

    return dict(
        n=len(y),
        humanas_positivas=sum(y),
        Qwen=metrics(y, x),
        margenes=ranking(y, s),
        extractor_presencia_de_cita=metrics(y, c),
        positivas_humanas_con_cita_coincidente=hit,
        FP_sin_cita=count(0, 1, 0),
        FP_con_cita=count(0, 1, 1),
        FN_sin_cita=count(1, 0, 0),
        FN_con_cita=count(1, 0, 1),
        TP_sin_cita=count(1, 1, 0),
        errores_en_empates=sum(m == 0 and a == 0 for a, m in zip(y, s)),
    )


def paired_selector(old, new, ref, original, corrected):
    check(set(old) == set(new) and len(old) == 25)
    check(set(original) == set(corrected) and len(original) == 30)
    check(all(original[k][0] == corrected[k][0] for k in original))
    check(
        sum(original[k][1] != corrected[k][1] for k in original if k[1] == "extract")
        == 5
    )
    check(
        all(
            (original[k][1] == corrected[k][1]) == (old[k][1] == new[k][1]) for k in old
        )
    )
    a = compare(old, ref)
    b = compare(new, ref)
    check([a["Qwen"][k] for k in ("TP", "TN", "FP", "FN")] == [9, 4, 12, 0])
    counts = dict(
        fixed=0,
        added=0,
        retained=0,
        lost=0,
        persistent=0,
        changed_citations=0,
        unchanged_input_different_margin=0,
        changed_decisions=0,
    )
    for k in old:
        m, c = old[k]
        v, e = new[k]
        same = c == e
        counts["changed_citations"] += int(not same)
        counts["unchanged_input_different_margin"] += int(same and m != v)
        counts["changed_decisions"] += int((m >= 0) != (v >= 0))
        if ref[k[0]][k[1]][0] >= 0:
            counts["retained" if v >= 0 else "lost"] += 1
        elif m >= 0:
            counts["persistent" if v >= 0 else "fixed"] += 1
        elif v >= 0:
            counts["added"] += 1
    check(counts["persistent"] + counts["added"] == b["Qwen"]["FP"])
    return dict(
        summary=b,
        counts=counts,
        old_citations=sum(len(v[1]) for v in old.values()),
        new_citations=sum(len(v[1]) for v in new.values()),
        max_citations=max(len(v[1]) for v in new.values()),
        success=b["Qwen"]["FP"] < 12 and counts["retained"] == 9,
    )


def compare_colab(snapshot_path, reference_dir, encrypted_identity):
    """Explicit call only, in a fresh private CPU runtime with verified D1 modules.
    Uses the existing Colab secrets and returns only the aggregate report.
    The caller must verify the reference package before importing bridge_e2.
    """
    from google.colab import userdata
    import bridge_e2

    blobs = snapshot(Path(snapshot_path))
    chain(blobs)
    rows = decode(blobs, userdata.get("E1_ARCHIVE_KEY").strip().encode())
    ref = bridge_e2.human(
        Path(reference_dir), Path(encrypted_identity), userdata.get("D1_PASSPHRASE")
    )
    return compare(rows, ref)


def main():
    warnings.simplefilter("error", getpass.GetPassWarning)
    step = "Verificador_E2_Windows.zip y PRIVADO_D1_R1.json"
    try:
        home = Path.home() / "Downloads"
        archive = (home / "Verificador_E2_Windows.zip").read_bytes()
        private = home / "PRIVADO_D1_R1.json"
        check(sha(archive) == ARCHIVE and private.is_file())
        step = "lectura privada de GitHub"
        print("Verificando 60 registros cifrados en GitHub...")
        blobs = fetch(home)
        chain(blobs)
        step = "autenticacion de Qwen"
        print("60 registros verificados. Calculo local sin red.")
        secret = os.environ.get("E1_ARCHIVE_KEY") or getpass.getpass(
            "E1_ARCHIVE_KEY original (oculta): "
        )
        rows = decode(blobs, secret.strip().encode())
        step = "referencia D1"
        ref = human(archive, private)
        step = "cruce de posiciones"
        result = compare(rows, ref)
        print("RESUMEN E319")
        print(json.dumps(result, indent=2, allow_nan=False))
    except Exception as e:
        print("Parada en", step, type(e).__name__)
        sys.exit(1)


if __name__ == "__main__":
    main()
