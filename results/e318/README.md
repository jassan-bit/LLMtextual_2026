# E3.18 · Preparación de la detección binaria con Qwen

**Estado C. Preparado para validación en tiempo real, con ejecución bloqueada.** Se completaron las comprobaciones locales. No hay pesos, llamadas, entrenamiento, GPU ni gasto de Colab en esta entrega. Quedan dependencias operativas, incluida la integración con un destino privado persistente y un supervisor de consumo.

[Dictamen](pilot_readiness.md) · [25 controles](preflight_report.md) · [JSON](preflight_report.json) · [Artículo](paper/paper.pdf) · [LaTeX](paper/paper.tex) · [Bibliografía](paper/references.bib) · [12 figuras](atlas.pdf) · [PDF y SVG](figures/) · [Tablas](tables/) · [Cambios](CHANGELOG.md) · [Registro](registry.md)

[Notebook de CPU](notebooks/E318_CPU_Verification.ipynb) · [Piloto bloqueado](notebooks/E318_Qwen_Pilot_LOCKED.ipynb) · [Protocolo P3 sin cambios](../e317/prompts/P3.txt) · [Manifiesto](SHA256SUMS)

## 1–2. Auditoría y correcciones

Se verificaron las fuentes y las huellas de E3.17. La prueba con texto libre mostró que verificar los tokens de respuesta era insuficiente para validar la plantilla. Se exigió el turno exacto y se rechazaron marcadores internos. También se incorporaron máscaras contiguas, control de masa probabilística, recuperación local y parada presupuestaria. La [trazabilidad](tables/audit.csv) vincula cada riesgo con una solución y su prueba.

|Componente|E3.17|E3.18|
|---|---|---|
|Etiquetas|A/B provisionales|Validadas en contexto local|
|Longitudes|Supuestos y caracteres|Tokens oficiales y escenarios de citas|
|Puntuación|Diseño y cálculo|Selección por máscara, margen, masa y log masa|
|Custodia|Requisito|Ensayo autenticado local|
|Coste|Estimación|Simulador preventivo y nuevas proyecciones|
|Pruebas|17|65, incluidas las anteriores|

## 3–10. Tokenización

**3–6.** Se verificaron los archivos oficiales de Qwen2.5-1.5B-Instruct de la revisión 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. A indica ausencia de evidencia suficiente y B presencia. Son los tokens 32 y 33, uno por clase. [Huellas y tamaños](config/tokenizer_manifest.json).

**7.** Se conserva el prefijo en la configuración principal. Añadir un salto extra puede modificarlo. Se evaluaron 550 combinaciones de contexto y codificación. [Tabla completa](tables/label_candidates.csv).

**8–10.** El archivo P3 literal mide 96 tokens, o 125 con envoltura vacía de datos y marcadores sin sustituir. En las cinco fuentes, cada pregunta parametrizada con evidencia vacía mide entre 575 y 1.596 tokens. Las 25 suman 24.130. Las cinco extracciones usan 5.456 entradas adicionales. El total base es 29.586. Faltan las citas reales y sus campos. Recontar antes de cada solicitud y detenerse si supera 6.144. [Detalles por dimensión y variante](tables/lengths.csv) y [auditoría](reports/label_validation_report.md).

## 11–14. Puntuación

**11–12.** Se verificaron cinco formulaciones equivalentes cuando sus denominadores son representables. El máximo error absoluto en los 200 vectores de control fue 5,66 × 10⁻⁸ o menor. [Errores por precisión](tables/numerical.csv).

**13.** Se conservan puntuación condicionada, dos probabilidades originales, masa conjunta y log masa. Una preferencia entre dos etiquetas no prueba que el modelo otorgue masa apreciable al par.

**14.** La captura con pesos reales, el cotejo de la plantilla del motor y la alineación del prefijo aún requieren arranque autorizado. [Fundamento y sesgos](reports/logits_audit.md).

## 15–19. Conservación y gasto

**15–16.** Se recuperaron exactamente los registros artificiales cifrados. El ensayo comprendió 36 transiciones. Un resultado desconocido no se repite automáticamente. [Ensayo](reports/dry_run_report.md).

**17.** Falta verificar un destino externo persistente, una clave de ejecución y un ancla independiente. [Custodia](reports/security_audit.md).

**18–19.** El simulador rechaza presupuesto cero, telemetría ausente y coste superior al disponible. No existe una garantía de facturación efectiva o de apagado remoto. [Presupuesto](reports/budget_report.md).

## 20–22. Pruebas y reproducibilidad

Pasaron 65 pruebas, cero fallidas y cero omitidas en 6,953 segundos. Las 17 históricas se conservaron. Cobertura en 13 módulos seleccionados de la biblioteca, 373/457 líneas y 51/74 ramas. Pico RSS del proceso hijo de pruebas, 260.752 KiB. [Resultados](reports/test_summary.json) y [grupos](tables/tests.csv).

Se ejecutaron las cuatro celdas de código del cuaderno CPU y las 17 del piloto en procesos IPython separados. El kernel local de nbclient no arrancó. Las celdas se completaron mediante run_notebooks.py. No se usó Colab.

## 23–28. Presupuesto

El panel inicial comprende cinco documentos, cinco extracciones y 25 puntuaciones. Se presupuestan 30 solicitudes, incluidas las consultas directas. Se proyectan los siguientes valores para una sesión A100 a tarifa histórica.

|Escenario|Pasadas totales|Tokens entrada|Generados|Minutos|Unidades|
|---|---:|---:|---:|---:|---:|
|Optimista|1.305|31.186|1.280|6,30|1,01|
|Central|2.585|33.586|2.560|11,89|1,90|
|Conservador|5.145|37.586|5.120|19,79|3,16|
|Estrés|7.705|48.786|7.680|30,80|4,92|
|Topes de tokens sin parada|7.705|184.320|7.680|57,51|9,19|

Siete unidades son una referencia razonable si se admite parar antes de terminar. No son una garantía ni una autorización. [Proyecciones de 1, 5, 10 y 20 documentos](tables/gpu_budget_scenarios.csv).

## 29–35. Decisión

**29–30.** Cualquier discrepancia crítica detiene el procedimiento. Se exige revisión operativa independiente, custodia, telemetría y autorización antes de activar recursos. [Condiciones](pilot_readiness.md).

**31–33.** Están verificados los componentes locales. Siguen pendientes los cuatro controles en entorno real. El quinto bloqueo corresponde a la autorización y al lanzador. No corresponde ejecutar ahora. [Limitaciones](tables/limitations.csv).

**34.** El paquete se organiza por separado bajo results/e318, con enlaces en el README principal y el [capítulo del Jupyter Book](../../jbook/e318.md). Las huellas cubren los archivos de esta entrega salvo el propio manifiesto.

**35.** Mantener P3 congelado y exigir validación técnica antes de juzgar la discriminación. No hay evidencia nueva sobre precisión, falsos positivos, falsos negativos ni generalización.

## Reproducción pública

El entorno de referencia es Python 3.12 con [dependencias fijadas](requirements.txt). Desde esta carpeta, python tokenizer_audit.py --fetch verifica o recupera únicamente los tres archivos oficiales. Q18_TOKENIZER define la caché. python preflight.py reproduce el control público. Sin originales, el control 17 queda pendiente. python run_notebooks.py ejecuta todas las celdas en CPU. Los scripts que regeneran tablas e informes se utilizan en una copia de trabajo, porque cambian tiempos y hashes. Los archivos LaTeX del artículo se compilan desde paper. El control de integridad de E3.17 usa rutas relativas a la raíz del repositorio.

La lectura de originales para repetir los conteos es opcional y privada. El informe publicado incluye esa verificación. No se incluyen documentos, respuestas, archivos cifrados, credenciales ni tokenizadores en GitHub.
