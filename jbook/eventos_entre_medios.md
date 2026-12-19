# ¿Reconoce Qwen el mismo acontecimiento entre medios?

Los vectores completos centrados se acercan cuando dos medios cubren hechos compatibles. Esa ventaja desaparece en la distancia media del primer componente principal (PC1). En Yahoo encontramos además una asociación muy fuerte entre PC1 y la capitalización del titular. La comparación se refiere al módulo textual de Bitcoin y deja abierta la cuestión del aporte incremental al VaR.

![Diferencia de cosenos y correlación de PC1 con las mayúsculas](../results/var_btc_cpu/m2_2025/eventos/eventos.svg)

## Selección sin consultar los vectores de los pares

Se verificaron los 9.908 embeddings de 1.536 dimensiones. Se conservaron las 250 fechas activas de entrenamiento de 2024 con 2.077 titulares para estimar el vocabulario, las ponderaciones IDF, la media de las medias diarias y el eje de PC1. Los bloques de aplicación se identifican por fecha objetivo, un día después de la publicación UTC. Ya se habían examinado en análisis anteriores.

En cada día de publicación y combinación de dos medios se buscaron vecinos recíprocos por coseno TF-IDF con al menos dos términos compartidos y similitud mínima de 0,32. Se descartaron términos comunes. De 30.696 combinaciones posibles se obtuvieron 126 candidatos. Una única revisión del asistente basada en los titulares retuvo 80 pares compatibles en 60 días. No hubo validación humana ni de artículos completos. Varios pares pueden referirse al mismo hecho o compartir un titular. El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/eventos/protocolo.md) se guardó tras la selección y antes de calcular las similitudes de Qwen.

| Bloque | Medios | Candidatos | Pares retenidos |
|---|---|---:|---:|
| 2025 | NewsBTC y Yahoo | 14 | 8 |
| Enero a agosto de 2026 | Bitcoin.com y NewsBTC | 25 | 16 |
| Enero a agosto de 2026 | Bitcoin.com y Yahoo | 57 | 38 |
| Enero a agosto de 2026 | NewsBTC y Yahoo | 30 | 18 |

Para cada par se sustituyó un titular por la alternativa léxicamente más próxima de su propio medio y día con coseno inferior a 0,32 respecto al otro titular. Se promediaron las sustituciones disponibles en ambas direcciones. Los controles pueden contener otros relatos del mismo hecho. Todos los pares retenidos tuvieron control.

## Resultados de la comparación

Se restó a cada vector la media de entrenamiento y se calculó el coseno. El contraste es la media de las diferencias por par. Los intervalos son percentiles de 5.000 remuestreos de fechas completas con reemplazo. Agrupar por fecha conserva las coincidencias intradía, pero deja fuera la dependencia entre días y la incertidumbre de selección.

| Medios | Coseno de pares | Control | Diferencia | Intervalo descriptivo del 95 % |
|---|---:|---:|---:|---:|
| Bitcoin.com y NewsBTC | 0,574 | 0,122 | 0,452 | 0,364 a 0,538 |
| Bitcoin.com y Yahoo | 0,432 | 0,149 | 0,282 | 0,181 a 0,378 |
| NewsBTC y Yahoo | 0,235 | 0,000 | 0,234 | 0,097 a 0,374 |
| Total | 0,396 | 0,095 | 0,301 | 0,234 a 0,370 |

La ventaja apareció en 66 de 80 pares. Con los 126 candidatos automáticos fue de 0,246 en promedio y con los 52 retenidos de similitud léxica inferior a 0,50 fue de 0,255. Sin centrar, los cosenos fueron 0,935 y 0,918. El centrado por fuente y el ajuste por efectos de fecha dejaron ventajas de 0,232 y 0,230. En 2025 solo hubo ocho pares y el intervalo de la diferencia incluyó cero (−0,104 a 0,381). El resultado agregado depende principalmente de 2026.

El filtro favorece vocabulario compartido. Como comprobación posterior, se emparejaron candidatos aceptados y descartados por año y combinación de fuentes, sin reemplazo, minimizando la distancia léxica con una tolerancia de 0,05. En las 40 comparaciones posibles, las medias TF-IDF fueron 0,404 y 0,392. Los cosenos de Qwen centrados fueron 0,317 y 0,182, con ventaja en 26 de 40. Esta comparación reduce el desequilibrio léxico y admite fechas distintas. Quedan diferencias de vocabulario y los descartados incluyen casos ambiguos.

## Qué conserva PC1

Con el eje original congelado, la distancia absoluta media en PC1 fue 0,166 entre titulares compatibles y 0,159 en los controles. La concordancia de Lin por combinación de fuentes fue 0,141 para Bitcoin.com y NewsBTC, −0,030 para Bitcoin.com y Yahoo y 0,043 para NewsBTC y Yahoo. La orientación del eje se fija haciendo positiva la carga de mayor magnitud. La desviación de Yahoo en los pares fue 4,88 veces la de Bitcoin.com y 5,67 veces la de NewsBTC.

Se comprobó también si era posible asignar cada titular de un par a su medio conocido. Se proyectó la diferencia de vectores sobre la diferencia media de esa combinación en los demás meses, excluyendo el mes de publicación completo. El signo acertó en 15 de 16, 28 de 38 y 21 de 26, respectivamente. En total, 64 de 80. Es un diagnóstico retrospectivo que puede emplear meses posteriores y no mide pronóstico. Con el centrado por fuente se acertó en 69 de 80. La estimación de Bitcoin.com en 2024 solo contó con 12 titulares.

## Una pista sobre la dispersión de Yahoo

En una exploración posterior se calculó la fracción de palabras con inicial mayúscula entre secuencias de dos o más letras latinas ASCII, omitiendo la primera palabra elegible. Se incluyen siglas y nombres propios. En Yahoo la correlación con PC1 fue −0,943 en 2025 y −0,948 en 2026. Controlando linealmente la longitud en caracteres fue −0,941 y −0,948. Entre titulares emparejados, la correlación de las diferencias de capitalización y PC1 fue −0,920 para Bitcoin.com y Yahoo y −0,922 para NewsBTC y Yahoo.

Esta relación puede reflejar formato, procedencia de contenidos sindicados o temas. Los datos observacionales no permiten separar esas causas. Conviene evaluar cuánto de la señal persiste al descontar la capitalización con parámetros estimados solo en entrenamiento y repetir las exclusiones por fuente antes de utilizar el factor en el VaR.

[Resultados completos y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/eventos/) · [Control léxico](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/eventos/control_lexico.csv) · [Diagnóstico de estilo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/eventos/estilo.csv)
