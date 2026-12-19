# ¿Mejora Qwen el pronóstico del VaR de Bitcoin?

**En los 717 días evaluados, sustituir TF-IDF por Qwen aumentó la pérdida cuantílica media un 0,50 % al 95 %.** Al 99 % la redujo un 0,64 %. Ambos intervalos incluyen cero. Esta representación no alcanzó la mejora principal del 1 % fijada en el [protocolo](protocolo_var_2027.md). La comparación histórica no demuestra superioridad ni equivalencia.

![Comparación de pérdidas por periodo](../results/var_btc_cpu/m2_2025/exploratorio/ganancias.svg)

## Comparación de los seis modelos

Cada celda de pérdida representa el promedio diario. Una pérdida menor indica mejores pronósticos cuantílicos. Se considera excepción un retorno inferior al cuantil pronosticado. Con calibración nominal se esperarían 35,85 excepciones al 95 % y 7,17 al 99 %.

| Modelo | Señal adicional | Pérdida 95 % | Excepciones | Pérdida 99 % | Excepciones |
|---|---|---:|---:|---:|---:|
| M0 | Solo mercado | 0,285283 | 33 | 0,096285 | 9 |
| M1 | Volumen sobre M0 | **0,284826** | 41 | 0,096761 | 10 |
| M1-D | Diccionario sobre M1 | 0,286874 | 46 | **0,094425** | 10 |
| M2-L | TF-IDF con filtro modal sobre M1-D | 0,284933 | 42 | 0,096969 | 11 |
| M2-Q | Qwen con filtro modal sobre M1-D | 0,286362 | 45 | 0,096350 | 10 |
| M2-C | Qwen con consenso temporal sobre M1-D | 0,287601 | 45 | 0,097061 | 9 |

Las posiciones son descriptivas. M1 redujo la pérdida al 95 % en 0,16 % frente a M0, con intervalo de −3,24 % a +3,92 %. M1-D redujo la pérdida al 99 % en 2,41 % frente a M1, con intervalo de −1,58 % a +6,48 %. Ninguna de esas diferencias permite declarar superioridad.

## Estabilidad temporal

Ganancia = 100 × (1 − pérdida media M2-Q / pérdida media M2-L). El mismo filtro y denominador diario mantienen comparable la sustitución de la dirección léxica por la semántica. Esta prueba no mide añadir Qwen y conservar simultáneamente TF-IDF.

| Fechas objetivo | Días | Ganancia al 95 % e intervalo del 95 % | Ganancia al 99 % e intervalo del 95 % |
|---|---:|---:|---:|
| 2025 | 365 | −1,55 % [−3,40 a −0,27] | +0,12 % [−0,99 a +1,90] |
| Enero a agosto de 2026 | 243 | +0,41 % [−0,39 a +1,02] | +1,61 % [−0,94 a +3,02] |
| Septiembre al 18 de diciembre de 2026 | 109 | +0,22 % [−0,54 a +0,96] | −0,03 % [−0,25 a +0,23] |
| **Total** | **717** | **−0,50 % [−1,46 a +0,18]** | **+0,64 % [−0,48 a +1,77]** |

Los primeros 608 días dieron −0,71 % al 95 %. El cuarto trimestre de 2025 registró −4,27 %. El signo se invirtió en las dos partes de 2026 sin evidencia concluyente de mejora. Al 95 %, Qwen perdió un 0,88 % en los 356 días con mayoría de NewsBTC y un 0,14 % en los otros 359 días activos. Hubo dos fechas sin noticias. Las diferencias por fuente pueden reflejar el periodo o los hechos cubiertos.

Frente al mismo modelo con su señal semántica retrasada siete días, M2-Q ganó 0,79 % [−0,63 a +2,55] al 95 % y 1,12 % [−0,69 a +2,84] al 99 %. El placebo no permite atribuir la diferencia al momento de publicación. El consenso elevó la pérdida frente a M2-Q en 0,43 % y 0,74 %, respectivamente.

## Calibración

| Modelo al 95 % | Cobertura | Kupiec p | Independencia p | Cobertura condicional p | DQ p |
|---|---:|---:|---:|---:|---:|
| M0 | 95,40 % | 0,621 | 0,074 | 0,180 | 0,383 |
| M1 | 94,28 % | 0,388 | 0,104 | 0,184 | 0,131 |
| M1-D | 93,58 % | 0,095 | 0,241 | 0,125 | 0,040 |
| M2-L | 94,14 % | 0,304 | 0,039 | 0,069 | 0,052 |
| M2-Q | 93,72 % | 0,131 | 0,207 | 0,144 | 0,041 |
| M2-C | 93,72 % | 0,131 | 0,207 | 0,144 | 0,030 |

M2-Q incumplió el criterio de calibración dinámica al 5 %. La prueba DQ usa el cuantil y cuatro rezagos de las excepciones centradas. En transición, los seis modelos produjeron 10 u 11 excepciones al 95 % en 109 fechas frente a 5,45 esperadas. Todos registraron tres transiciones de excepción a excepción y p de cobertura condicional inferior a 0,05. Es una limitación compartida que merece investigarse antes de atribuir el fallo exclusivamente al texto. Al 99 % hubo entre 9 y 11 excepciones en todo el periodo. La prueba DQ de M2-Q dio p = 0,0025. Los pocos eventos limitan la fiabilidad de las aproximaciones asintóticas.

## Ejecución y límites

Se usaron 970 fechas con 11.053 titulares. Los primeros 253 días sirvieron de historia inicial. De enero de 2025 al 18 de diciembre de 2026 se ajustó mensualmente CAViaR conjunto con historia expansiva y estado diario. Se resolvieron 840 programas lineales para seis modelos y un placebo, cinco persistencias y 24 meses. Se generaron 8.604 pronósticos de los seis modelos y 1.434 del placebo. No hubo cruces brutos. El error máximo de reconstrucción fue inferior a 1,2 × 10⁻¹⁴. Los 608 pares de M1-D coincidieron con la réplica anterior.

Se aplicaron 5.000 remuestreos circulares pareados de 14 días. Los intervalos principales también incluyeron cero con bloques de 7 y 28 días. Son intervalos condicionados en los pronósticos. Las comparaciones secundarias son exploratorias. Aunque cada ajuste usó únicamente historia anterior, el diseño textual se desarrolló con conocimiento de estos periodos. Se usaron los 109 días de transición de forma exploratoria por petición expresa. El calendario prospectivo y el código del protocolo permanecen intactos. No se consultó 2027 ni se activó el registro. Se reutilizaron predictores congelados en CPU.

[Código y reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/exploratorio/README.md) · [Métricas completas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/exploratorio/metricas.csv) · [Intervalos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/exploratorio/contrastes.csv) · [Subgrupos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/exploratorio/subgrupos.csv) · [Ajustes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/exploratorio/ajustes.csv)
