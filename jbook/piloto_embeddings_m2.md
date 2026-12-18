# Piloto de embeddings de Qwen para titulares de Bitcoin

**18 de diciembre de 2026 · CPU local · Artículo textual de VaR**

Ambos métodos superaron el mínimo del [protocolo previo](representaciones_m2.md). El desempate previsto selecciona el último token. Sin embargo, cambiar solo un punto final desplazó su representación más que la distancia habitual entre noticias diferentes. Conviene comprobar el promedio de tokens en otra muestra antes de procesar el panel completo. No se ha cambiado el modelo financiero.

[Resultados agregados](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/resultados.json) · [Robustez exploratoria](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/robustez.json) · [Código y controles sintéticos](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_preparacion/representaciones)

## Muestra y ejecución

Se reconstruyeron 2077 titulares elegibles del entrenamiento para los objetivos del 23 de abril al 31 de diciembre de 2024. Tras retirar los 24 titulares anteriores, había 1003 y 483 de NewsBTC sin y con la palabra price, respectivamente, y 525 y 30 de Yahoo. La selección por huella SHA-256 con prefijo M2-REP-1701- tomó ocho por estrato. Los 32 titulares cubren 31 fechas. Este balance deliberado no reproduce la frecuencia de cada medio. No se usaron retornos ni titulares de prueba de 2025 para construir la muestra.

Se fijaron ocho contextos artificiales con caída, recuperación, estabilidad y ausencia explícita de datos de precio. Para obtener una referencia de variación por redacción se escribió una paráfrasis por caso. Son 32 casos con 64 textos. El control de ausencia se restringe a precio no informado. No cubre todas las noticias sin evidencia financiera.

Qwen2.5-1.5B-Instruct se ejecutó sin generación, sin plantilla de chat y con pesos congelados en BF16. Para cada entrada se tomaron el último token válido y la media enmascarada de la última capa normalizada, con reducción en float32 y norma L2 unitaria. Se obtuvieron vectores de 1536 componentes. Las 160 entradas incluyen 32 reales originales, 64 textos artificiales, los 32 originales con ocho posiciones adicionales de relleno y 32 variantes de puntuación. Fueron 20 lotes de ocho con cinco hilos. El bucle tardó 16,91 segundos, sin carga de pesos ni preparación. No hubo GPU ni consumo de Colab.

## Criterios fijados antes de la inferencia

La distancia coseno es uno menos la similitud coseno. Para cada contexto se calculó la mediana de las doce distancias entre clases distintas dentro de la misma versión de redacción y se restó la mediana de las cuatro distancias entre paráfrasis. Para estabilidad frente a ausencia se usaron solo esas dos clases. Una diferencia positiva indica mayor distancia entre significados que entre redacciones. Se exigieron al menos seis de ocho diferencias positivas en cada prueba y un desplazamiento máximo por relleno inferior a ambas medianas de separación. La comparación numérica utilizó los mismos lotes con distinto relleno.

| Diagnóstico | Último token | Promedio |
|---|---:|---:|
| Contextos con separación global positiva | 7/8 | 8/8 |
| Estabilidad frente a ausencia | 7/8 | 8/8 |
| Separación global mediana | 0,038988 | 0,008485 |
| Separación mediana de estabilidad y ausencia | 0,041738 | 0,007988 |
| Máxima distancia al añadir relleno | 0,00002781 | 0,00000052 |
| Cumple ambos mínimos y control numérico | Sí | Sí |

El último token tuvo márgenes medianos mayores y falló ambas pruebas en el octavo contexto. El promedio pasó en los ocho, aunque en el último su margen global fue apenas 0,000137. Estos conteos no son porcentajes de clasificación correcta. Los controles artificiales no sustituyen una evaluación predictiva.

## Sensibilidad a la forma del titular

Se quitó el punto final si lo había y se añadió uno en caso contrario. El protocolo contemplaba revisar la puntuación sin fijar un umbral de exclusión. Como análisis exploratorio posterior se buscó el original más próximo a cada variante entre los 32 originales.

| Medida | Último token | Promedio |
|---|---:|---:|
| Distancia mediana por cambiar un punto | 0,176484 | 0,000519 |
| Distancia mediana entre titulares originales distintos | 0,130683 | 0,055322 |
| Cambios por encima de la distancia típica entre noticias | 25/32 | 0/32 |
| El original sigue siendo el vecino más próximo | 6/32 | 32/32 |

Al añadir puntuación se cambia precisamente el token que resume el texto en el primer método. La media diluye ese efecto. La similitud mediana del promedio fue 0,950 entre noticias del mismo medio y 0,942 entre medios diferentes. Conviene controlar el estilo editorial. La correlación de Spearman de distancia con diferencia de longitud fue 0,075 para el último token y 0,132 para el promedio. Para diferencias de cantidad de dígitos fue −0,091 y −0,027. Los 496 pares comparten titulares y no son observaciones independientes.

## Verificación y decisión

Pasaron las nueve pruebas sintéticas de reducción. Se verificaron dimensiones, finitud y normas. Un recálculo con SciPy reprodujo las diferencias semánticas, el efecto del relleno y las medianas de distancia. No se publican registros individuales, títulos originales ni vectores.

Se conserva el resultado formal del desempate en resultados.json. La recomendación posterior es evaluar el promedio en titulares nuevos de entrenamiento con un criterio de puntuación fijado de antemano. La sensibilidad observada impide recomendar un procesamiento masivo con el último token sin más comprobaciones. No se ajustó PCA ni CAViaR. El aporte al VaR de BTC al 95 % y 99 % queda pendiente del contraste de pérdida cuantílica frente a M1 y, para controlar el diccionario, frente a M1-D con y sin el factor de Qwen.
