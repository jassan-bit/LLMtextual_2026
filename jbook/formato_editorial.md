# ¿Cuánto influye el formato de los titulares en PC1?

La corrección completa redujo la asociación de PC1 con la composición por medios. Se mantuvo una ventaja de similitud entre titulares que describen acontecimientos compatibles. Ninguna de las cinco variantes alcanzó la estabilidad exigida al retirar fuentes. Por ello mantenemos la representación en evaluación y dejamos pendiente el uso de fPQR para el VaR.

![Estabilidad de PC1 y similitud de titulares](../results/var_btc_cpu/m2_2025/formato/comparacion.svg)

## Diseño

Se reutilizaron 9.908 vectores de Qwen de 1.536 dimensiones. Los ajustes se estimaron con 2.077 titulares de 250 días activos del bloque objetivo 2024. Se congelaron antes de aplicarlos a 3.845 titulares de 2025 y 3.986 de enero a agosto de 2026, con 606 días activos en conjunto. La fecha objetivo sigue en un día a la publicación UTC. Los dos bloques de aplicación ya se conocían. El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/formato/protocolo.md) se fijó antes del cálculo de esta corrección.

Por titular se midieron la fracción de iniciales mayúsculas entre palabras ASCII de al menos dos letras tras omitir la primera elegible, longitud en caracteres, fracción de signos de puntuación Unicode, fracción de dígitos, cantidad de expresiones numéricas y presencia de los signos de porcentaje y dólar. La variante de tres variables usa las tres primeras. El símbolo de porcentaje también puede contribuir a la puntuación.

Con Z estandarizada según 2024 y X la matriz de embeddings, se estimó por mínimos cuadrados la matriz B de pendientes de X sobre Z con intercepto. Para cada titular se usó X − ZB, preservando el nivel medio de entrenamiento. La corrección completa retiró el 35,66 % de la variación total por titular en entrenamiento. Se promediaron los vectores corregidos por día sin volver a normalizarlos y se recalculó PCA con igual peso por fecha en 2024. La variante balanceada promedia primero dentro de cada medio. La varianza diaria explicada por PC1 pasó del 30,41 % al 13,22 % en la especificación completa.

## Estabilidad editorial

El R² de cuotas relaciona la señal diaria con las proporciones de NewsBTC y Bitcoin.com, con Yahoo como referencia. El R² de formato relaciona las proyecciones por titular con los siete indicadores. Son asociaciones descriptivas en aplicación, con unidades distintas. Lin mide concordancia de nivel y escala además de correlación. La última columna corresponde a los pares de eventos, no a las exclusiones.

| Ajuste | R² cuotas diario | R² formato por titular | Menor Lin al retirar un medio | Lin entre titulares emparejados |
|---|---:|---:|---:|---:|
| Original | 28,85 % | 83,83 % | 0,078 | −0,014 |
| Solo iniciales | 4,28 % | 47,63 % | 0,402 | 0,624 |
| Tres variables sin indicadores numéricos explícitos | 5,69 % | 42,81 % | 0,415 | 0,612 |
| Completo | 3,87 % | 2,88 % | 0,397 | 0,239 |
| Completo con peso igual por medio | 2,67 % | 3,25 % | 0,389 | 0,161 |

El R² de cuotas de los vectores diarios bajó del 14,51 % al 5,88 % con la corrección completa. En Yahoo, la correlación de PC1 con las iniciales mayúsculas pasó de −0,943 a −0,107 en 2025 y de −0,948 a −0,282 en 2026, con el signo del eje fijado por la carga de mayor magnitud. El R² diario de cuotas del factor corregido fue 0,17 % en 2025 y 7,57 % en 2026.

Se retiró cada medio durante la aplicación, manteniendo fijos los parámetros. Se evaluaron solo fechas donde estaba presente y quedaba otra fuente. El criterio exige 0,80 simultáneamente en coseno global de las matrices centradas, correlación de Pearson y concordancia de Lin. Ninguna de las 25 exclusiones cumplió las tres condiciones.

| Medio retirado | Periodo | Días comparables | Días perdidos | Coseno completo | Pearson completo | Lin original | Lin completo |
|---|---:|---:|---:|---:|---:|---:|---:|
| NewsBTC | 2025 | 288 | 76 | 0,541 | 0,580 | 0,321 | 0,397 |
| Yahoo | 2025 | 288 | 0 | 0,741 | 0,700 | 0,103 | 0,689 |
| Bitcoin.com | 2026 | 156 | 2 | 0,686 | 0,701 | 0,578 | 0,446 |
| NewsBTC | 2026 | 199 | 1 | 0,768 | 0,695 | 0,532 | 0,643 |
| Yahoo | 2026 | 239 | 0 | 0,737 | 0,636 | 0,078 | 0,503 |

La sensibilidad a Yahoo disminuyó y la sensibilidad a Bitcoin.com aumentó. Retirar un medio también retira acontecimientos de cobertura exclusiva. Bitcoin.com solo aportó 12 titulares al entrenamiento y estuvo ausente en 2025.

## Similitud entre acontecimientos

Se reprodujeron los mismos 80 pares compatibles en 60 fechas, revisados previamente por el asistente sin confirmación humana. Cada control sustituye un titular por una alternativa léxica del mismo medio y día por debajo del umbral de selección. Se promedian ambas direcciones cuando están disponibles. La ventaja es la diferencia media entre cosenos de pares y controles, tras centrar por la media diaria de entrenamiento de la variante. Los intervalos descriptivos del 95 % proceden de 5.000 remuestreos emparejados por fecha.

| Ajuste | Coseno pares | Control | Ventaja | Pares con ventaja | Cambio frente al original e intervalo |
|---|---:|---:|---:|---:|---:|
| Original | 0,396 | 0,095 | 0,301 | 66/80 | Referencia |
| Solo iniciales | 0,466 | 0,124 | 0,341 | 73/80 | +0,041 [0,007 a 0,075] |
| Tres variables | 0,462 | 0,115 | 0,346 | 71/80 | +0,046 [0,009 a 0,082] |
| Completo | 0,437 | 0,110 | 0,327 | 69/80 | +0,027 [−0,014 a 0,064] |
| Completo con peso igual | 0,433 | 0,104 | 0,329 | 69/80 | +0,028 [−0,013 a 0,066] |

La ventaja completa fue positiva [0,264 a 0,389], aunque el intervalo de su cambio incluye cero. En los 126 candidatos automáticos fue 0,279 y en los 52 pares de solapamiento léxico moderado, 0,267. Solo ocho pares revisados correspondieron a 2025, con ventaja 0,127 [−0,059 a 0,323]. La identificación retrospectiva del medio excluyendo el mes del propio par pasó de 64 a 57 aciertos sobre 80. La persistencia de diferencias entre medios limita la interpretación.

## Qué aportan las cifras al acuerdo

En un diagnóstico posterior se fijó cada eje y se descontó de la proyección únicamente la contribución lineal de los cuatro indicadores numéricos, estimada en 2024 conjuntamente con los otros tres. En la variante de tres variables, Lin entre pares cayó de 0,612 a 0,383. En la de solo iniciales pasó de 0,624 a 0,406. Parte del acuerdo coincide con rasgos numéricos compartidos. Un monto o porcentaje puede identificar el acontecimiento y tener contenido económico. No se puede atribuir toda la reducción a ruido editorial.

Este análisis no estima el desempeño financiero. Conviene conservar por separado el ajuste completo y la sensibilidad sin indicadores numéricos explícitos. La comparación pendiente es distinguir cobertura exclusiva de formato en los días donde retirar un medio altera más la señal.

[Tablas, código y réplica](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/formato/) · [Exclusiones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/formato/exclusiones.csv) · [Eventos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/formato/eventos.csv) · [Cifras](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/formato/cifras.csv)
