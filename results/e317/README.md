# E3.17 · ¿Puede Qwen distinguir evidencia financiera de una simple mención?

**Decisión del 18 de diciembre de 2026. Mantener el piloto bloqueado.** La versión de CPU permite comprobar la aritmética y auditar el diseño. La ejecución con Qwen requiere otra autorización. Llama y Gemma permanecen congelados. Se suspende la estimación de intensidad.

[Registro previo](registry.md) · [Protocolo](protocol.md) · [Validación y costos](validation.md) · [Artículo](paper.pdf) · [Fuente LaTeX](paper.tex) · [16 figuras](atlas.pdf) · [Referencias](references.bib) · [Integridad](SHA256SUMS)

## 1–3 · Diagnóstico

**1. Problema principal.** Qwen B2 marcó presencia en 119 de 169 posiciones sin evidencia. Su especificidad fue 29,59 %. Esta es la principal deficiencia observable. La causa interna sigue abierta.

**2. Evidencia histórica.** De 250 posiciones había 81 con evidencia. El modelo omitió 21 y emitió 179 positivos, de los cuales 60 fueron correctos. Una salida válida puede contener una clasificación equivocada. El intervalo histórico de exactitud balanceada de Qwen fue 46,97–56,41 %.

|Sistema congelado|FP|FN|Precisión|Sensibilidad|Exactitud|Exactitud balanceada|
|---|---:|---:|---:|---:|---:|---:|
|Qwen B2|119|21|33,52 %|74,07 %|44,00 %|51,83 %|
|Diccionario|17|45|67,92 %|44,44 %|75,20 %|67,19 %|
|Reglas|1|66|93,75 %|18,52 %|73,20 %|58,96 %|

[Todos los controles](tables/historical.csv) · [Por dimensión](tables/qwen_dimensions.csv)

**3. Hipótesis.** Decidir antes de citar, arrastrar decisiones entre dimensiones o favorecer una etiqueta podrían contribuir al error. Los registros carecen de logits originales suficientes para determinarlo.

## 4–7 · Una sola propuesta principal

**4. Entrada.** Conservar texto íntegro numerado, fecha, BTC y definición de una dimensión. Separar metadatos de selección y etiquetas humanas. Detenerse si falta contexto.

**5. Cambios.** Se aislaron extracción, decisión e intensidad. El [extractor común](prompts/extract.txt) propone citas. Cada decisión recibe también el documento completo.

|Plantilla|Función|Solicitudes por ventana|
|---|---|---:|
|[P0](prompts/P0.txt)|Referencia histórica|1|
|[P1](prompts/P1.txt)|Pregunta directa por dimensión|5|
|[P2](prompts/P2.txt)|Extracción y decisión|6|
|[P3](prompts/P3.txt)|Exige vínculo económico explícito|6|
|[P4](prompts/P4.txt)|Añade contrastes a P3|6|

**6. Selección.** P3 quedó fijado por su correspondencia con el error observado antes de probarlo. Solo P3 se presupuesta. [Tamaños de las plantillas](tables/prompts.csv).

**7. Evidencia.** Comprobar esquema, identificadores y literalidad contra el original. Contrastar sujeto, activo y consecuencia con la [rúbrica](rubric.json). Una cita válida puede ser irrelevante. La estabilidad explícita cuenta como evidencia. Una extracción vacía mantiene abierta la decisión. Fallo, revisión y ausencia se contabilizan por separado.

## 8–15 · Medición y prevención de errores

**8. Logits.** Leer la última posición válida del prefijo antes de imponer restricciones. La [implementación](pipeline.py) bloquea el acceso real al modelo. Las respuestas guardadas no permiten reconstruir esos valores.

**9. Probabilidad.** Calcular s = log P(presencia) − log P(ausencia) para las dos continuaciones y q = 1/(1+exp(−s)). Es una puntuación condicionada a ambas alternativas. El corte 0,5 es diagnóstico.

**10. Sesgo.** Verificar A/B con el tokenizador exacto. Una inversión futura controlada permitiría detectar preferencias. Restar un sesgo solo con controles neutrales validados y estabilidad demostrada. No hay corrección estimada.

**11. Umbral.** Reservar su elección a predicciones internas fuera de pliegue con familias separadas. Congelarlo antes de evaluar. Prohibido optimizarlo en el piloto.

**12. Sobreajuste.** Una plantilla principal, controles fijos, selección sin etiquetas, calibración anidada y resultados completos con cobertura y fallos.

**13. Generalización.** Se reprodujeron [57 particiones](tables/splits.csv) por familia, grupos, fuente y tiempo. El corpus ya fue examinado. La transferencia requiere documentos independientes.

**14. Falsos positivos.** Exigir la relación económica y revisar menciones incidentales, negaciones y condiciones. Medir las falsas alarmas por dimensión.

**15. Falsos negativos.** Conservar el contexto y la estabilidad explícita, incluso si el extractor omitió una oración. Medir por separado pérdida de citas y rechazo de evidencia recuperada. Un único cambio de corte sobre puntuaciones fijas no puede reducir estrictamente ambos errores.

## 16–19 · Alcance matemático

**16. Verificado.** Pasaron 17 pruebas en CPU. Se comprobó el cálculo con entradas de prueba, la separación de grupos y la reproducción de artefactos. No hubo cambios de pesos.

**17. Pendiente.** No se conoce el rendimiento de P3, su separación de clases, su calibración ni su costo observado.

**18. Factibilidad.** De 13.940 matrices posibles, [511 cumplen las metas conjuntas](tables/feasibility.csv). La más cercana requiere al menos 100 cambios netos favorables si se conservan los aciertos.

|Indicador|Histórico|Meta|Ejemplo factible hipotético|
|---|---:|---:|---:|
|FP / FN|119 / 21|Reducir ambos|20 / 20|
|Precisión / sensibilidad / F1|33,52 / 74,07 / 46,15 %|≥75 % cada uno|75,31 % cada uno|
|Especificidad|29,59 %|≥75 %|88,17 %|
|Exactitud / balanceada|44,00 / 51,83 %|≥75 % cada una|84,00 / 81,74 %|
|MCC / kappa|0,038 / 0,028|≥0,60 ambos|0,635 ambos|

**19. Distinción.** Discriminar es ordenar los casos por evidencia. Calibrar es aproximar las frecuencias observadas. Una temperatura positiva conserva el orden. Si la separación falla, no avanzar a calibración para intentar compensarla.

## 20–26 · Presupuesto condicionado

**20. Preparación.** Suficiente para diseñar. Quedan verificaciones críticas para ejecutar.

|Limitación|Consecuencia|
|---|---|
|Solo se localizaron huellas del tokenizador|Faltan longitudes reales y rutas de A/B|
|Sin logits reales ni prueba de custodia activa|Falta validar captura, cifrado y recuperación|
|Sin positivos históricos de liquidez ni estabilidad explícita representada|No estimar esas sensibilidades|
|Cinco familias sin garantía de ambas clases|Piloto exclusivamente técnico|
|Tarifas históricas y sin corte de gasto operativo|No hay máximo garantizado|

**21. Tamaño.** Cinco documentos de cinco fuentes y familias, 101 oraciones. Los tamaños mayores son escenarios alternativos. [Selección](tables/pilot.csv).

**22. Solicitudes.** Cinco extracciones y 25 decisiones, con una ventana por documento y etiquetas de un token.

**23. Pasadas forward.** 25 de clasificación más las necesarias para generar las citas. Con L tokens por extracción, 5(L+5). No contar cada solicitud generativa como una sola pasada.

**24–25. Duración y consumo proyectados en A100.** Escenarios de sesión completa según [supuestos históricos](validation.md). [Desglose](tables/budget.csv).

|Documentos|Escenario|Pasadas|Minutos|Unidades|
|---:|---|---:|---:|---:|
|5|Optimista|1.305|5,38|0,86|
|5|Central|2.585|12,04|1,93|
|5|Estrés|7.705|38,12|6,09|
|10|Central|5.170|17,84|2,85|
|20|Central|10.340|29,43|4,70|

**26. Límite.** Se proponen 7 unidades para una futura tanda de cinco, sujeto a medición y corte preventivo. Autorizado y consumido en Colab en E3.17, cero. [Tiempos locales de CPU en segundos](runtime.json).

## 27–30 · Decisión

|Etapa|27. Condición de aceptación|28. Motivo de parada|
|---|---|---|
|Antes del piloto|Permiso, custodia, revisión, tokenizador y control de gasto verificados|Cualquier requisito pendiente|
|Técnica|Texto completo, etiquetas válidas, citas trazables y scores alineados|Fallo crítico, límite de gasto o quinto documento|
|Discriminación posterior|Dos clases y comparación agrupada con diccionario|Soporte insuficiente o separación inadecuada|
|Calibración y transferencia|Validación anidada y evidencia independiente|Fuga, inestabilidad o falta de cobertura|

**29. Piloto.** No ejecutar ahora. Una nueva versión deberá habilitar la ruta real con autorización expresa y preservar esta versión bloqueada.

**30. Recomendación.** Verificar primero que los márgenes distinguen evidencia y ausencia. Si el procedimiento supera las comprobaciones técnicas, decidir por separado si merece una comparación con el diccionario. Preservar el protocolo anterior y suspender cualquier expansión automática.

## Reproducción

[Cuaderno CPU](E317_CPU.ipynb) · [Piloto bloqueado](E317_Pilot_LOCKED.ipynb) · [Configuración](config.json) · [Estadística](statistics17.py) · [Pruebas](tests.py) · [Figuras](draw.py)

En este directorio, la secuencia pública es python pipeline.py, python plan.py, python tests.py y python draw.py. La compilación usa pdflatex paper.tex. El recuento opcional de caracteres de PDF exige originales bajo custodia. El manifiesto usa rutas desde la raíz del repositorio. Los gráficos que requieren márgenes genuinos permanecen pendientes.
