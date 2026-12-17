# E2 · Preparación del cierre de los tres modelos base

Corte del 17 de diciembre de 2026 sobre e99ca07c5b7634b045b2a9003f58c62ddc91f490. El [diseño aprobado](../../protocol/baselines/policy.json) y su [manifiesto](../../protocol/baselines/frozen.sha256) permanecen intactos.

## Estado antes de la segunda lectura

Se verificaron los seis hashes de D1-R1 y las etiquetas de autenticación de 54 objetos cifrados sin leer las respuestas. Una prueba temporal local de envoltura y recuperación con un par RSA de ensayo volvió a autenticar los 54 objetos. No acredita posesión del respaldo por el investigador. Falta recibir exclusivamente su archivo público, crear el sobre con el custodio y verificar la restauración independiente en el equipo del investigador. No publicar el archivo privado ni las claves. La [herramienta de respaldo](../../protocol/d1-r1/Respaldo_D1.html) funciona localmente. El procedimiento de [D1-R1](../../protocol/d1-r1/README.md) conserva la permutación y documenta las limitaciones de la transcripción.

La lectura B sigue cerrada. Se requiere una solicitud expresa tras asegurar la custodia y un contexto sin respuestas de A. Mantener ocultas las 12 incidencias de citas hasta el cierre. El mismo investigador repetirá la lectura. Documentar el tiempo efectivo y la asistencia. Conservar ambas lecturas y la adjudicación por separado.

## Procedimiento de evaluación futura

La [taxonomía](taxonomy.csv) contiene 15 categorías. E01, E02 y E03 describen presencia, ausencia y confusión con cero. E09 y E10 comparan exclusivamente valores numéricos. Para E04–E08 y E11–E15 se requiere un dictamen ciego con documento, segmentos, decisión y motivo. Documentar E14 contra todas las ventanas originales y E15 contra el contexto completo. Una cita literal por sí sola no determina pertinencia. Un valor nulo significa que no se ha evaluado la categoría. Los fallos técnicos se conservan y cuentan en los denominadores del criterio primario.

[errors.py](../../src/baselines/errors.py) genera frecuencias a partir de tablas privadas. [closeout.py](../../src/baselines/closeout.py) recibe un único marco por referencia con 1.500 posiciones, incluidas las fallidas. Usar doc, model, arm, dim, reading, truth, pred, valid, review, literal, reason_valid y supported. Las banderas manuales son booleanos anulables. El mapeo de B sólo se aplica en privado una vez cerrada. panel incorpora fuente y familia desde el manifiesto aprobado, valida unicidad y reutiliza las filas sin solicitar inferencias nuevas. TEMPORAL exige disponibilidad confirmada. ROBUST reparte una unidad de peso por familia. CLEAN es el análisis principal de transferencia entre fuentes.

La función analyze conserva las nueve posiciones H1–H3 con el procedimiento congelado. Se remuestrean 10.000 veces las familias ordenadas por primera fecha. Emplear bloques 1, 2, 4 y 8 cuando haya soporte. H1 compara S con el control ideal 0,5, sin prueba de intercambio contra una constante. H2 compara detección técnica y H3 acierto numérico respaldado. Los valores de intercambio sólo se habilitan si se justifica intercambiabilidad. Si falta un denominador se registra el fallo y no se confirma el contraste. H4 continúa suspendida. H5 y H6 siguen siendo exploratorias. No subir filas privadas ni resultados de subgrupos identificables.

## Reproducción en CPU

~~~bash
sha256sum -c protocol/baselines/frozen.sha256
sha256sum -c results/baselines/SHA256SUMS
OPENBLAS_NUM_THREADS=1 python -m pytest -q tests/baselines tests/e2 tests/e21 tests/financial_corpus/test_b_request.py tests/financial_corpus/test_d1_close.py tests/test_v4b.py tests/test_v4b_budget.py tests/test_v31_preflight.py
~~~

Pasaron 81 pruebas y 9 subpruebas con una advertencia de compatibilidad futura de pytest. Los ensayos del flujo E2 son simulaciones técnicas. [Presupuesto previo](../baselines/cost.csv) sin autorización de gasto. Permanecen pendientes la referencia adjudicada, el cotejo de fuentes canónicas, la verificación de tokenizadores restringidos y del entorno objetivo, el saldo y la tarifa reales. La primera solicitud debe computarse dentro de 354. Antes de continuar se deberá verificar su tiempo y costo y conservar su registro en una reanudación. No hay ejecución de modelos ni ganador.
