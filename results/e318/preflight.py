"""Offline release audit. All output defaults to stdout. No runtime permissions."""

from common18 import *
from tokenizer_audit import audit, Tok, candidates, REV
from pilot_gate import validate_panel, verify_lock
from numerical_validation import validate
from dry_run import run
from plan import membership, pick
from raw_logits import select
import importlib.metadata, subprocess, tempfile, re, xml.etree.ElementTree as ET
import numpy as np


def integrity():
    for folder, root in [(D.parent / "e317", D.parents[1]), (D, D)]:
        for line in (folder / "SHA256SUMS").read_text().splitlines():
            h, f = line.split("  ", 1)
            require(sha((root / f).read_bytes()) == h, "hash mismatch")
    return True


def clean():
    forbidden = rb"-----BEGIN (?:RSA |EC )?PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{35,}|hf_[a-zA-Z0-9]{30,}|AKIA[A-Z0-9]{16}"
    for line in (D / "SHA256SUMS").read_text().splitlines():
        f = D / line.split("  ", 1)[1]
        require(f.suffix not in [".enc", ".box", ".key", ".env", ".safetensors"])
        require(not re.search(forbidden, f.read_bytes()))
    return True


def pins():
    for s in (D / "requirements.txt").read_text().splitlines():
        if "==" in s:
            lib, v = s.split("==")
            require(importlib.metadata.version(lib) == v, lib)
    return True


def tests():
    with tempfile.TemporaryDirectory() as tmp:
        x = Path(tmp) / "checks.xml"
        a = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "tests",
                "--junitxml=" + str(x),
            ],
            cwd=D,
            env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"),
            capture_output=True,
        )
        require(a.returncode == 0)
        r = ET.parse(x).getroot()[0]
        require(r.get("skipped") == "0" and r.get("tests") == "65")
    return True


def inspect(folder=None):
    rows = []

    def add(
        name, file, expect, check=None, action="Corregir y repetir", state="PENDING"
    ):
        status = state
        observed = "Sin prueba operativa"
        if check is not None:
            try:
                require(check())
                status = "PASS"
                observed = expect
                action = "Conservar control"
            except Exception as exc:
                status = "FAIL"
                observed = type(exc).__name__
        rows.append(
            dict(
                id=len(rows) + 1,
                check=name,
                critical=True,
                file=file,
                expected=expect,
                observed=observed,
                status=status,
                action=action,
                depends_on="CPU" if check else action,
            )
        )

    add("Integridad", "SHA256SUMS", "SHA-256 local E3.17 y E3.18", integrity)
    add(
        "Revisión",
        "config/tokenizer_manifest.json",
        "SHA fijado en E3.17",
        lambda: (
            REV
            == read("config/tokenizer_manifest.json")["revision"]
            == p.CFG["revision"]
        ),
    )
    add(
        "Tokenizador",
        "tokenizer_audit.py",
        "Tres huellas oficiales",
        lambda: audit()["files"] == read("config/tokenizer_manifest.json")["files"],
    )
    add("Dependencias", "requirements.txt", "Versiones directas", pins)
    add(
        "Plantilla",
        "tokenizer_audit.py",
        "29 tokens en envoltura vacía",
        lambda: len(Tok().ids(Tok().chat(""))) == 29,
    )
    add(
        "Etiquetas",
        "tables/label_candidates.csv",
        "A/B estables en las cinco dimensiones",
        lambda: candidates(Tok())[0]["distinct_single"],
    )
    add(
        "IDs",
        "config/label_token_ids.json",
        "32 y 33",
        lambda: Tok().pair(Tok().chat("Test")) == [[32], [33]],
    )
    add(
        "Entradas medidas",
        "tables/lengths.csv",
        "Máximo base dentro de 6144",
        lambda: (
            max(
                __import__("pandas").read_csv(D / "tables/lengths.csv").max_ext.max(),
                __import__("pandas").read_csv(D / "tables/lengths.csv").max_P3.max(),
            )
            <= 6144
        ),
    )
    add(
        "Alineación sintética",
        "raw_logits.py",
        "Ambos sentidos de padding",
        lambda: len(select(np.zeros((2, 2, 64)), [[1, 0], [0, 1]])) == 2,
    )
    add(
        "Estabilidad",
        "tables/numerical.csv",
        "200 vectores dentro de tolerancia",
        lambda: len(validate()) == 2,
    )
    add(
        "Esquema",
        "../e317/evidence.schema.json",
        "Rúbrica congelada",
        lambda: p.schema() == read("../e317/evidence.schema.json"),
    )
    add(
        "Cifrado y recuperación",
        "dry_run.py",
        "36 eventos autenticados",
        lambda: run()["verified_transitions"] == 36,
    )
    add("Regresión y límites", "tests", "65 pruebas sin omisiones", tests)
    add(
        "Autorización",
        "config/execution_limits.json",
        "Cero unidades y cero llamadas",
        lambda: verify_lock(read("config/execution_limits.json")),
    )
    panel = pick(membership())[:5]
    add(
        "Panel",
        "config/panel_digest.json",
        "Mismo compromiso E3.17",
        lambda: (
            sha(p.encode([x.doc for x in panel]).encode())
            == read("config/panel_digest.json")["commitment"]
            == __import__("pandas")
            .read_csv(D.parent / "e317/tables/pilot.csv")
            .iloc[0]
            .commitment
        ),
    )
    add(
        "Familias",
        "../e317/plan.py",
        "Cinco familias distintas",
        lambda: len({x.cluster for x in panel}) == 5,
    )
    add(
        "Formulario privado",
        "pilot_gate.py",
        "Huella conjunta de cinco PDF",
        (lambda: validate_panel(folder)) if folder else None,
        "Originales bajo custodia",
    )
    add(
        "Entradas sin referencia",
        "pilot_gate.py",
        "Solo campos previstos",
        lambda: (
            set(
                json.loads(
                    p.request("P3", {"S001": "Example"}, "2000-01-01", "M", []).split(
                        "\nDATA\n"
                    )[1]
                )
            )
            == set("asset publication text dimension definition evidence".split())
        ),
    )
    add("Secretos", "preflight.py", "Sin patrones conocidos en manifiesto", clean)
    add(
        "Bloqueo",
        "tests/test_gate.py",
        "Lanzador denegado",
        lambda: (
            next(x["status"] for x in rows if x["check"] == "Regresión y límites")
            == "PASS"
        ),
    )
    for n, f, e, a in [
        (
            "Plantilla en producción",
            "tokenizer_audit.py",
            "Paridad y contexto de cada cita",
            "Validar cada prefijo real",
        ),
        (
            "Logits reales",
            "raw_logits.py",
            "Antes de procesadores",
            "Arranque autorizado",
        ),
        (
            "Custodia externa",
            "recovery.py",
            "Recuperación privada y ancla externa",
            "Provisionar destino y clave fuera de GitHub",
        ),
        (
            "Consumo",
            "budget_controller.py",
            "Tarifa y parada verificadas",
            "Integrar telemetría en entorno autorizado",
        ),
        (
            "Ejecución",
            "pilot_gate.py",
            "Permiso separado y versión habilitada",
            "Nueva revisión y autorización explícita",
        ),
    ]:
        add(n, f, e, None, a, "BLOCKED" if n == "Ejecución" else "PENDING")
    return dict(
        state="NOT_READY"
        if any(x["status"] == "FAIL" for x in rows)
        else "RUNTIME_VALIDATION_PENDING",
        authorized=False,
        checks=rows,
    )


if __name__ == "__main__":
    r = inspect(sys.argv[1] if len(sys.argv) > 1 else None)
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(int(r["state"] == "NOT_READY"))
