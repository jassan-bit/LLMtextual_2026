# ¿Mejora el VaR de Bitcoin al contar titulares?

**Validación retrospectiva de 2025.** En 365 fechas emparejadas, el conteo de Media Cloud redujo la pérdida cuantílica de M0 en 0,11 % al 95 % y la aumentó en 4,30 % al 99 %. La dirección cambió entre trimestres y al tratar de otra manera los días sin titulares admisibles. No encontramos una mejora estable atribuible al volumen. El valor predictivo del contenido de las noticias sigue sin medirse.

[Resultados agregados](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/mc_2025) · [Código](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m0_m1_mc.py) · [Auditoría del panel](mediacloud_btc.md)

## Fechas y diseño

Se reprodujo el calendario de Media Cloud a partir de las trece exportaciones y se comprobó su igualdad byte por byte con el panel publicado. Se usa mc_unicos_30 del panel alternativo, que cuenta titulares filtrados y deduplicados, indexados el mismo día editorial con al menos el margen exigido de 30 minutos antes del cierre UTC. El cruce estricto con las 110 523 familias es un diagnóstico separado. No se emplearon puntuaciones semánticas.

De los 5937 titulares se utilizaron 5922. El 31 de diciembre de 2025 aportaba 15 al pronóstico del 1 de enero de 2026, fuera del periodo. El primer objetivo de entrenamiento es el 23 de abril de 2024. Los 253 objetivos hasta el 31 de diciembre de 2024 usan 2077 titulares. Los 365 objetivos de 2025 usan 3845. Los predictores de ambos modelos comparten exactamente las mismas fechas. Evitamos asignar ceros históricos a 2020–2023, años sin una serie comparable de noticias.

El retorno objetivo es 100 por la diferencia de logaritmos de cierres BTCUSDT diarios consecutivos. Para el día d, M0 usa un CAViaR SAV con intercepto, cuantil previo y valor absoluto del retorno de d−1. M1 añade log(1+N) para los titulares del día d−1. Se estima el cuantil inferior de 5 % o 1 % por separado. El VaR de pérdida es el negativo del cuantil. Se reestima al inicio de cada mes con datos hasta el día anterior, se normaliza la variable externa dentro de entrenamiento y se actualiza la recursión diariamente. Se supone que el cierre está disponible al cambio de día. La disponibilidad histórica de la versión textual sigue siendo una aproximación mediante la indexación.

## Pérdida cuantílica y excepciones

| VaR | M0 | M1 | Ganancia de M1 | IC descriptivo 95 % | Excepciones M0 / M1 |
|---|---:|---:|---:|---:|---:|
| 95 % | 0,256999 | 0,256723 | +0,11 % | −5,87 a +6,08 % | 19 / 19 |
| 99 % | 0,075494 | 0,078740 | −4,30 % | −12,76 a +5,44 % | 4 / 7 |

La pérdida está expresada en puntos porcentuales de retorno. La ganancia es 100 × (1 − QL de M1 / QL de M0). Un valor positivo favorece al conteo. Los intervalos usan 5000 remuestreos circulares de las pérdidas emparejadas en bloques de 14 días, con semilla 20261218. Mantienen fijos los pronósticos y no incorporan la incertidumbre completa de reestimación. Con 7 y 28 días ambos intervalos también incluyen cero. No se interpretan como prueba de equivalencia.

Al 95 % se esperaban 18,25 excepciones. Aunque ambos modelos registraron 19, el exceso medio sobre el VaR pasó de 1,33 a 1,65 puntos. Al 99 % se esperaban 3,65. El exceso medio pasó de 1,50 a 1,29 puntos, con más excepciones en M1. En el contraste principal, los diagnósticos UC de Kupiec, independencia y cobertura condicional de Christoffersen y DQ con cuatro rezagos no rechazaron al 5 %. Los valores p son asintóticos y hay pocas excepciones para establecer calibración en la cola del 1 %.

## Robustez

| Cambio de especificación | Ganancia al 95 % | Ganancia al 99 % |
|---|---:|---:|
| Conteo observado | +0,11 % | −4,30 % |
| Mediana histórica para conteos cero | −0,96 % | +1,03 % |
| Indicador de fin de semana en ambas ecuaciones | +0,12 % | −2,83 % |
| Cuantiles ordenados después del ajuste | +0,14 % | −4,32 % |

El 23 de abril, 9 de junio y 18 de agosto de 2024 y el 30 de octubre de 2025 tuvieron cero titulares admisibles. El conteo es del panel observado. Estos ceros no acreditan ausencia de noticias en el mercado. En la sensibilidad se sustituyeron por la mediana expansiva previa de días positivos y se reestimó el modelo. Al omitir solo el objetivo del 31 de octubre de 2025 de la evaluación, sin reestimar, las ganancias fueron +0,23 % y −4,30 %. La diferencia entre ejercicios aconseja revisar la estabilidad del ajuste en entrenamiento.

M0 no presentó cruces y M1 registró cuatro fechas en que el cuantil de 1 % superó al de 5 %. Se conservaron los resultados originales y se ordenaron los dos cuantiles por fecha como sensibilidad. La variante con fin de semana produjo 21 cruces en M1 y una alerta DQ al 99 %. No se selecciona como sustituta. En los 120 ajustes de todas las variantes convergieron los tres inicios de Powell. La máxima dispersión de pérdidas de entrenamiento fue 0,01322. Esta convergencia no garantiza óptimo global.

| Trimestre | Ganancia al 95 % | Ganancia al 99 % |
|---|---:|---:|
| Primero | +4,43 % | −11,06 % |
| Segundo | +2,75 % | +3,67 % |
| Tercero | −2,19 % | +6,28 % |
| Cuarto | −5,41 % | −11,21 % |

No comparar estas cifras directamente con el piloto Optech de 2024. Cambian la muestra y la fuente. El año 2025 ya fue explorado en otros trabajos y en la construcción de la cobertura. Reservar un periodo independiente para confirmación. Conservar M1 como control de actividad informativa al evaluar M2 y mantener el mismo calendario y tratamiento de faltantes en ambas ramas. El conteo y la semántica son hipótesis diferentes.

## Reproducción

Desde results/var_btc_cpu con Python, NumPy, pandas y SciPy, ejecutar el comando con el [CSV de cierres](https://github.com/jassan-bit/MachineLearning_202630/blob/b449f988d53a6591ff32412a2abd6625231f5081/data/processed/daily_2020_2025.csv).

```sh
OPENBLAS_NUM_THREADS=1 python m0_m1_mc.py /ruta/daily_2020_2025.csv
```

El script verifica las huellas de las entradas, las fechas y los rezagos. Reutiliza piloto.py y escribe cinco tablas en mc_2025. ajustes.csv contiene los controles de optimización, metricas.csv los diagnósticos de calibración, ganancias.csv las comparaciones, bloques.csv las sensibilidades de remuestreo y periodos.csv los resultados por trimestre y días con conteo positivo. No publica registros individuales.
