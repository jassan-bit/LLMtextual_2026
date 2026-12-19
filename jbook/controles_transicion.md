# Transición de BTC y preparación operativa

**109 días completos de 122** al cierre UTC del 18 de diciembre de 2026. Restan los objetivos del 19 al 31 de diciembre. Se conservaron el [protocolo](protocolo_var_2027.md) y la reserva de 2027. No se estimó ningún CAViaR.

## Cobertura diaria

| Mes objetivo | Días | Registros brutos | Titulares aptos | Días con texto | Minutos BTCUSDT |
|---|---:|---:|---:|---:|---:|
| Septiembre | 30 | 1.056 | 364 | 30 | 43.200 |
| Octubre | 31 | 675 | 291 | 31 | 44.640 |
| Noviembre | 30 | 672 | 269 | 30 | 43.200 |
| Diciembre hasta el 18 | 18 | 504 | 221 | 18 | 25.920 |
| Total | 109 | 2.907 | 1.145 | 109 | 156.960 |

Los recuentos de Media Cloud coincidieron con los 2.907 registros únicos de la exportación en las 109 fechas editoriales. Se verificó la identidad de los 9.908 titulares anteriores después de repetir la deduplicación acumulada y el filtro UTC de 30 minutos. Cada cierre diario coincidió con el último minuto de Binance. Se comprobaron las sumas SHA-256 de 21 archivos y la secuencia de minutos. Son dos vías del mismo proveedor.

De las diez fuentes consultadas, tres dominios aportaron titulares admisibles. Bitcoin.com aportó 846 de 1.145 (73,9 %), NewsBTC 170 y Yahoo 129. Yahoo pasó de 123 admisibles en septiembre a uno en octubre. De 87 registros brutos de octubre solo uno cumplía los criterios iniciales de idioma y mención del activo. La caída precede al filtro de indexación. La continuidad agregada puede ocultar cambios de composición. La recuperación retrospectiva no certifica la hora real de recepción por el investigador.

## Matrices y motor

Los 1.145 títulos adicionales se procesaron en CPU con la revisión congelada de Qwen, sin modificar pesos. Hay 11.053 representaciones en 970 fechas objetivo, 965 activas. Se reconstruyeron las transformaciones de 2024. El análisis usa las matrices de diseño filtradas por persistencia y escaladas para el diagnóstico a norma euclidiana uno por columna.

| Modelo | Rango / columnas a 970 días | Condición máxima |
|---|---:|---:|
| M0 | 2/2 | 8,05 |
| M1 | 3/3 | 20,90 |
| M1-D | 4/4 | 34,67 |
| M2-L | 5/5 | 36,19 |
| M2-Q | 5/5 | 37,34 |
| M2-C | 5/5 | 37,31 |

Los seis diseños tuvieron rango completo para las cinco persistencias y tres cortes de historia de 253, 861 y 970 días. Las 90 comprobaciones se reprodujeron. Esto descarta dependencia lineal exacta en esas matrices. Quedan sin demostrar la unicidad de la solución cuantílica, la estabilidad de coeficientes y la utilidad predictiva. Repetir la prueba con las 983 fechas antes del primer pronóstico.

El adaptador de M0 recibe una matriz de cero variables textuales. Solo conserva intercepto y retorno absoluto rezagado. Se verificaron recursión, restricciones, dimensiones del programa lineal y rechazo de rango deficiente. El optimizador se interceptó antes de resolver. Las cuatro pruebas automatizadas también incluyen el registro privado simulado de doce cuantiles diarios, duplicados, entregas tardías, alteración y datos inválidos.

## Pendientes

Completar diciembre, verificar recepción en tiempo real y cuotas, sellar el ejecutor y su entorno, asegurar respaldo externo de huellas y completar la validación semántica externa para cualquier lectura confirmatoria. El límite técnico sigue siendo anterior al 31 de diciembre de 2026 a las 00:00 UTC. El último cierre de transición se incorporaría posteriormente al quedar disponible y antes del primer pronóstico. Ninguna captura o ejecución prospectiva quedó programada.

[Código y fuentes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/operativo/README.md) · [Continuidad](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/operativo/continuidad.csv) · [Efecto por medio](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/operativo/medios.csv) · [Rangos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/operativo/rangos.csv) · [Registro](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/operativo/registro.py)
