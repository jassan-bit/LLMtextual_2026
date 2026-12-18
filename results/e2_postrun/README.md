# E2 | Controles y límites de la evaluación retrospectiva

18 de diciembre de 2026. Se cotejaron 715 objetos añadidos entre 43c4642 y [el cierre de archivo](https://github.com/jassan-bit/LLMtextual_2026/tree/e806f4aeb4486dbbb77ce4c1976833989599f79b/results/sealed/E2-01) con sus identificadores Git. Las 715 cabeceras de 12 bytes son distintas. El SHA-256 del manifiesto local ordenado, con rutas relativas al repositorio, dos espacios y terminadores LF, es a02e471a21a3eaff6984977e9a77e3c320e8b4f3d67311aae8b02d6b19b640e0. Se comprobó el inventario de reservas, resultados, tres resúmenes, vinculación, custodia, reanudación y cierre. Los 147 elementos de los tres manifiestos de D1 coinciden. Se recibió y abrió la exportación cifrada de grados y segmentos de D1. Falta autenticar el contenido de las predicciones E2.

| Sistema | V4-B1, pares | V4-B2, pares | Calidad financiera |
|---|---:|---:|---|
| Qwen2.5 1.5B |59|59| Pendiente |
| Llama 3.2 1B |59|59| Pendiente |
| Gemma 2 2B |59|59| Pendiente |

El desglose sigue el orden congelado del lanzador. La identidad interna, el cierre autenticado, la calidad estructural, las citas y el desempeño requieren abrir los archivos. Las citas se expanden a partir de identificadores. Una coincidencia literal por construcción no acredita pertinencia. El respaldo semántico y la validez de las razones de NE requieren revisión humana ciega.

## Controles calculables en FULL

[Referencia publicada](../../phase3/cierre.md) y [matrices](constant_matrices.csv). Predecir NE siempre acierta 169 de 250 y omite las 81 decisiones numéricas. Los cuatro predictores constantes numéricos aciertan 0, 25, 19 y 37 veces respectivamente. Cada constante obtiene 50 % de exactitud balanceada binaria. La constante 2 alcanza un MAE de 62/81 sobre los pares numéricos, pero produce 169 falsas alarmas. Así, una distancia ordinal pequeña puede coexistir con una clasificación deficiente. Las [métricas](constants.csv) separan denominadores programados y válidos. NA señala un denominador ausente o una métrica sin soporte. Las diferencias de redondeo cercanas a cero en kappa son numéricas.

Se aplicaron las [reglas congeladas](../../src/baselines/evaluation.py) al título y a las oraciones inglesas de cada PDF, en orden y unidos por espacios. Sin ajuste ni entrenamiento. Para cada dimensión, si h de 50 referencias tienen grado y el control emite k positivos, el número de aciertos positivos está entre max(0,h+k−50) y min(h,k). Estos [límites por conteos](gate_bounds.csv) son deterministas. No son intervalos de confianza. El diccionario produjo cinco falsas alarmas de liquidez y omitió los 15 casos de incertidumbre. La regla determinista omitió al menos 20 de 21 casos de crédito. La coincidencia exacta de los otros conjuntos requiere datos emparejados.

## Detección de evidencia con referencia emparejada

La [comparación de controles](paired_controls.csv) utiliza los grados de la referencia definitiva y el texto inglés. Los 250 pares documento-dimensión son únicos y los identificadores de evidencia existen en el corpus. La exportación incluye grados y segmentos de A, B y adjudicación. No incluye las justificaciones originales. La coincidencia de grado entre A y B alcanza 225/250 (90,0 %, IC 95 % de 84,41 a 95,56 %, kappa nominal 0,811). Las 196 coincidencias conservadas sin adjudicar responden a una definición más estricta que el acuerdo de etiqueta.

En CLEAN hay 75 referencias graduadas y 130 NE. El diccionario reconoce 35 de las 75 y produce 10 falsas alarmas. La regla detecta 15 sin falsas alarmas observadas. La exactitud balanceada del diccionario supera la de la regla en 9,49 puntos porcentuales (IC 95 % de 3,83 a 15,72 puntos). En FULL el diccionario detecta 36 de 81 con 17 falsas alarmas y la regla detecta 15 con una falsa alarma. Estos resultados emparejados precisan los límites anteriores. Solo evalúan la presencia de evidencia. No miden gravedad ni respaldo semántico.

El [código de análisis](../../src/e2/reference_controls.py) aplica controles congelados sin entrenamiento. Con la exportación y el panel originales en memoria, ejecutar evaluate(human, docs). Se remuestrearon 10 000 veces familias completas con semilla 1701 y los mismos índices para los controles comparados. Los IC percentiles son exploratorios, sin ajuste por multiplicidad. No forman parte de H1–H3. Las celdas TN, FP, FN y TP son recuentos, con masa ponderada por familia en ROBUST. Los campos de IC para recuentos no se aplican. No se informa un intervalo si alguna réplica carece de denominador. El control always_numeric agrupa los cuatro grados constantes exclusivamente para la detección binaria.

## Interpretación

CLEAN cubre 41 familias operativas de cuatro fuentes estadounidenses. FULL incluye 43 grupos. No sumar paneles. Los conteos de [fuentes](sources.csv) no acreditan independencia de preentrenamiento. El intervalo histórico de 17 h 29 min, la exposición previa, la corrección formal asistida y un solo evaluador limitan la referencia. El grado 0 está ausente. Liquidez carece de positivos y regulación carece de NE en CLEAN. S y los nueve contrastes H1–H3 quedan indefinidos. Se conservan las nueve posiciones de Holm, H4 suspendida y H5–H6 exploratorias. TEMPORAL sigue inactiva. No se autorizan conclusiones de transferencia externa.

## Reproducibilidad

Desde la raíz, con PYTHONPATH=. ejecutar python scripts/e2_support.py para los agregados públicos. Un directorio privado externo opcional con panel.json y sealed/ permite recalcular los límites y el manifiesto privado. Ver [cuaderno CPU](support.ipynb). Ejecutar python -m pytest tests/test_e2_postrun.py para verificar las pruebas sintéticas. El [lector privado](../../src/e2/replay_closed.py) exige el SHA-256 original del paquete antes de cruzar predicciones y referencias. Su aplicación a datos reales sigue pendiente. El bootstrap usa familias alineadas, semilla 1701 y 10 000 réplicas. Si falta un denominador en alguna réplica se omite el intervalo. No se presentan resultados simulados como mediciones de modelos.
