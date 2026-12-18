# E2 audit and custody

The [input revision](https://github.com/jassan-bit/LLMtextual_2026/commit/ae0b3a08500b8ab1dfd97b7db12b2b5bf061d956) supplied nine aggregate CSVs. Their hashes are in inputs.sha256. The [prior workflow](../../src/e2/diagnose.py) checks the frozen release, request identity, output digests, termination and schema before [consolidation](../../src/e2/replay_closed.py). Model revisions are listed in [audit_sealed.py](../../src/e2/audit_sealed.py).

Two copies of the review envelope matched byte for byte by SHA-256 (64145e25a9b26d0bf18ab791864277f5d26683a3792adf7fcff9d618923b8522, 902653 bytes, LLM-E2-review-v1). The private review key was unavailable. The current audit therefore establishes copy consistency and aggregate arithmetic only. The prior authentication claim comes from the input revision. No independent decryption, duplicate text check, adjudication replay or per-record linkage was possible.

All six structure rows report 59 complete, syntactically valid, schema-valid windows across 50 documents and zero limit stops. The nine extra windows per condition arise from segmentation. They contribute to document maxima. All six matrices sum to 250 with identical reference margins, zero invalid cells and consistent source and dimension totals. Agreement across margins alone cannot establish that individual labels match. The original data remain sealed.

## Verificación local opcional en Windows

Desde la raíz de la copia del repositorio, abrir PowerShell y ejecutar con Python y cryptography instalados. Sustituir la ruta por la carpeta que contiene los 715 archivos originales. Escribir la clave hexadecimal original de E2 únicamente en el campo oculto de la terminal.

~~~powershell
py scripts/e2_verify_local.py archive "C:\Custodia\sealed"
~~~

La alternativa siguiente requiere la clave privada PEM que corresponde a la clave pública de solo_e2.py. Solo puede usarla quien custodia esa clave. Una clave nueva no sirve para este sobre.

~~~powershell
py scripts/e2_verify_local.py export "C:\Custodia\Solo_E2.enc" "C:\Custodia\review.pem"
~~~

Cada modo verifica su propio origen y coteja las seis distribuciones de predicciones. El modo archive comprueba además el cierre del archivo original. El modo export verifica la etiqueta AES-GCM del sobre. Una distribución coincidente no certifica la alineación con D1. Para comprobarla hace falta recuperar la adjudicación autorizada y ejecutar diagnose.analyze(docs, rows, human) en memoria en una copia privada. No compartir secretos ni registros. El verificador se comprobó en la ruta de rechazo y queda pendiente probarlo con claves reales.
