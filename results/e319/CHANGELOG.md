# E3.19

Se conserva E3.18 y se separan la paridad de Transformers, la puntuación directa, el control del presupuesto de siete unidades, la custodia y la comparación pareada. No se reutiliza el límite de reserva de E3.18.

El piloto se detuvo en la primera extracción. El notebook existente de E2 recibió la integración de ejecución sin activación automática. Después del cierre se corrigió solo la comparación del registro de fallo con su representación JSON. Superadas 12 pruebas de E3.19, incluida la nueva prueba de regresión.

## Corrección del extractor tras la parada

Se reutiliza GreedyGuard exclusivamente en la generación de evidencia. El procesador exige objetos completos y citas del documento. Las decisiones directas de P3 no reciben el procesador. El manifiesto activo identifica la corrección y apunta al [manifiesto histórico](https://github.com/jassan-bit/LLMtextual_2026/blob/0b7a6e5e46270506df08ffcfa5534ffd31a82edd/results/e319/config/frozen.json). La revisión histórica del experimento y su respuesta cifrada se conservan. Sin reintentos, sin cambios de pesos, prompts, orden, umbral ni modelo.

Se ejecutó el piloto corregido con autorización expresa y presupuesto acumulado. Parada al alcanzar 1.536 tokens en la primera extracción. Recuperación en CPU confirmada. Cero pares de logits de clasificación. No se modificó P3 después del resultado.

Se simplificó el extractor a identificadores de oración. Se conserva el [registro anterior](https://github.com/jassan-bit/LLMtextual_2026/tree/f77299d9c6aa450a3abb9d4796f50698ccb16bca/results/e319) con las dos paradas. Se separó la predicción binaria de la marca de revisión por falta de citas. Pruebas exclusivas de CPU. El presupuesto acumulado no se reinicia.

## Parada previa a la primera extracción con identificadores

Se documentó el fallo de verificación remota y se añadió el diagnóstico HTTP al Colab existente. Sin cambios en P3, selección, límites, clasificación o política de parada.

## Piloto completado

Se verificaron 25 pares de logits en CPU tras completar las 30 solicitudes. Los informes recogen las decisiones agregadas, las discrepancias con las citas y el consumo acumulado. Comparación humana pendiente.

## Comparación humana del piloto

Se autenticó la referencia definitiva y se verificaron las métricas de las 25 posiciones. Se conservan el corte original y los registros cifrados. Se documentó el efecto de exigir citas sin aplicar ese cambio.

## Revisión de citas y márgenes

Se documentaron las categorías de las nueve posiciones falsas positivas con cita y las distribuciones de margen por clase. Se añadió una función explícita de evaluación en CPU con secretos de Colab, sin valores de credenciales ni ejecución automática. El clasificador y el umbral permanecen congelados.

## Comparación pareada del extractor

El selector con exclusiones y ejemplos de frontera perdió dos verdaderos positivos a cambio de un falso positivo neto menos. No se adopta. Se conserva el código probado en su commit previo, se devuelve el cuaderno a la referencia bloqueada y se publican únicamente métricas agregadas y el comparador.
