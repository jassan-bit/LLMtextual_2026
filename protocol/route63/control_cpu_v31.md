# V3.1 · Control previo en CPU del 14 de diciembre de 2026

**E1-ESTRUCTURA-V3-01** · [Revisión evaluada](https://github.com/jassan-bit/LLMtextual_2026/tree/b9071cf803c8611bdaf2ec797a6044e2ded45f78) · [Acta de liberación](release_v31.md) · [Manifiesto congelado](release_v31.json)

Este control documenta la preparación de la campaña. Se mantienen los 261 intentos históricos. No se usaron pesos entrenados, no hubo solicitudes de generación y no se creó ninguna reserva de producción.

## Evidencia comprobada

| Control | Resultado obtenido | Alcance |
|---|---|---|
| Integridad del paquete | 17 de 17 huellas SHA-256 y el identificador conjunto coinciden | El cuaderno verificó la base y los seis archivos de la revisión fijada |
| Panel original | 17 textos normalizados, 17 familias provisionales, 1.097 oraciones, 29 ventanas | Comprobado localmente y en la sesión temporal de Colab. El subconjunto de validación de la tabla completa coincide con las 17 filas del paquete |
| Lecturas | Dos firmas de entrada válidas y 84 coincidencias en 85 decisiones | Cotejo local por versión y dimensión. La firma identifica el texto presentado, sin autenticar al evaluador. B recibió asistencia de IA con exposición a A. Sigue pendiente la adjudicación independiente |
| Archivo cifrado de prueba | 4.128 bytes recuperados del [control público](https://github.com/jassan-bit/LLMtextual_2026/blob/46ba62025567f563cce011a55a4d9772b5826a44/tests/fixtures/v31-synthetic.enc) y descifrados con la clave sintética | Coincidieron el SHA-256 del archivo y los bytes canónicos del contenido. La clave sintética está excluida de producción |
| Pruebas | 30 controles del paquete en Colab, 9 pruebas locales del transporte simulado y 8 iniciales del verificador de entrada | Las 9 de transporte forman parte de las 30 del paquete. La simulación incluye recuperación de 87 posiciones y rechazo de duplicados, corrupción, clave errónea y escrituras fallidas |
| Entorno | 13 de 14 versiones coinciden exactamente. PyTorch en CPU es 2.14.1+cpu | El control de generación exige 2.14.1+cu130 y todas las versiones congeladas en la nueva sesión |
| B1 en CPU | 70.620 tokens de entrada, máximo 3.222. Las 29 ventanas admiten 2.048 tokens de salida. Los dos controles de ejemplo y estrés pasaron en 29 de 29 | Revisión, plantilla, mensajes históricos compactos y huella del conjunto V3 comprobados con el tokenizador de Qwen. Cero llamadas al modelo |

## Reproducir el control local

Desde la raíz del repositorio, con Python 3.11 o superior, el [verificador](../../src/v31_preflight.py) comprueba el manifiesto sin ejecutar el código del cuaderno. Las pruebas de cifrado y la verificación de la muestra requieren la dependencia cryptography.

```bash
python -m src.v31_preflight
python -m unittest discover -s tests -p 'test_v31_preflight.py'
python -m unittest discover -s tests -p 'test_v3_github.py'
```

Para repetir el cotejo completo, usar un directorio temporal fuera del repositorio con los originales autorizados y una copia de la muestra sintética del commit indicado. El verificador no accede a la red ni escribe archivos de resultados. Su salida se limita a contadores y a la identidad pública del paquete.

```bash
python -m src.v31_preflight --private "$PANEL_TEMPORAL" --readings --fixture "$MUESTRA_SINTETICA"
```

El argumento opcional `--readings` coteja las dos asignaciones, la firma de los textos, el estado de revisión y los grados. La [auditoría de lecturas](../../src/colab_agreement.py) conserva las comprobaciones detalladas de las citas. Las lecturas se mantienen fuera del flujo de inferencia.

## Segundo control en Colab con los tres tokenizadores

Se ejecutó la celda de validación del [cuaderno](../../colab/E1_estructura_v3.ipynb) en CPU con las 17 versiones originales y sin cargar pesos. Se habilitaron únicamente la validación del panel y la descarga de tokenizadores. El [control de entradas](../../src/v3_session.py) cotejó las revisiones, las plantillas y las huellas de los mensajes de cada modelo. La plantilla de Llama conservó la fecha histórica del 13 de diciembre de 2026. La segunda comprobación de B1 se incluye una sola vez en el total.

| Referente | Tokens de entrada | Máximo por ventana | Caben 2.048 adicionales | Ejemplo breve | Estrés de 260 repeticiones |
|---|---:|---:|---:|---:|---:|
| Qwen 2.5 1.5B | 70.620 | 3.222 | 29/29 | 29/29 | 29/29 |
| Llama 3.2 1B | 67.134 | 3.050 | 29/29 | 29/29 | 29/29 |
| Gemma 2 2B | 72.562 | 3.341 | 29/29 | 29/29 | 29/29 |
| Total | 210.316 | 3.341 | 87/87 | 87/87 | 87/87 |

Las 87 combinaciones corresponden a 29 ventanas compartidas por tres tokenizadores. En el control extremo de 480 repeticiones por justificación, la gramática aceptó 0 de 87 cadenas a 2.048 tokens y 87 de 87 a 4.096. Estos ensayos miden si caben respuestas artificiales prefijadas. No estiman la tasa de truncamiento de un modelo entrenado.

Los [agregados de esta sesión](../../results/diagnostics/e1_v3/preflight_v31.json) coinciden en los nueve campos por modelo con el [registro anterior](../../results/diagnostics/e1_v3/cpu.json). Se calculó en Colab la huella SHA-256 del objeto `models` serializado en UTF-8 con claves ordenadas y sin espacios. Se cotejó esa misma huella localmente. La [prueba de integración](../../tests/test_v31_preflight.py) permite repetir la comparación sin acceso a datos privados. Pasaron las ocho pruebas previas del verificador y esta novena prueba de integración, además de las nueve del transporte simulado.


## Comprobación del índice de producción

El 14 de diciembre de 2026, con `PREPARAR_CUSTODIA = True` y `GENERAR = False`, Colab creó el [índice de producción](https://github.com/jassan-bit/LLMtextual_2026/commit/82b4194e6fd20ce5d125fa967241bd2719052ce9) en `v31-archivo`. El único cambio fue un archivo cifrado de 8.224 bytes. Su SHA-256 es `716e85cdf31ac9cac90ebd4eef7484e14ac6028f9c5eed4312b2396dfc118968`. Una segunda descarga del archivo cifrado confirmó el tamaño, la cabecera y las huellas de Git y SHA-256.

El primer proceso verificó la lectura en la revisión de escritura y la estabilidad de la inicialización. Un segundo proceso abrió el mismo índice con autenticación AES-256-GCM y comprobó su identidad, el inventario y 176 identificadores distintos. Corresponden a un índice, una vinculación, 87 reservas y 87 resultados. En ese momento solo existía el índice. Las 87 posiciones seguían disponibles. Los controles de interrupción y concurrencia usaron un transporte simulado, sin ocupar posiciones de producción.

Una primera transferencia mediante portapapeles se descartó antes de usarla. El [control de primera configuración](../../colab/clave_v31.md) transfirió la clave definitiva por arrastre interno a Secretos de Colab. En la comprobación inicial se confundió el número de huellas del manifiesto completo (17) con las revisiones adicionales cargadas por el cuaderno (6). Se corrigió esa aserción auxiliar antes de la escritura y se verificaron por separado los dos conjuntos y el identificador del paquete. El manifiesto histórico y los archivos congelados permanecen intactos.

Para repetir el control antes de la primera reserva, el [verificador de solo lectura](../../colab/verificar_indice_v31.py) ofrece `verificar_inicio(globals())` en el entorno del cuaderno después de la comprobación de custodia. Verifica además el identificador Git del índice y las rutas individuales. Si ya hay una vinculación o intentos, corresponde usar el diario de recuperación definido en el [acta](release_v31.md). La presencia de una reserva sin resultado obliga a auditarla y prohíbe repetir la solicitud.

Pasaron 36 pruebas locales con los patrones `test_v31*.py` y `test_v3_github.py`. Los controles se solapan con los de Colab. Se mantiene la separación entre esta verificación en CPU y la posterior revisión de entorno, pesos y entradas en A100.
