# PCA multicomponente antes de fPQR al 95 %

**Decisión.** Ninguna de las 18 configuraciones cumplió simultáneamente los controles. Reducir a dos componentes aumentó el acuerdo temporal y entre réplicas, pero dejó una marcada sensibilidad a las fuentes. La estabilidad obtenida depende de la orientación de la señal respecto a los ejes de PCA.

![Acuerdo entre periodos y réplicas de episodios](../results/var_btc_cpu/m2_2025/pca_fpqr/comparacion.svg)

## Qué se estimó

El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/pca_fpqr/protocolo.md) conserva las tres representaciones de Qwen y los criterios del piloto previo. Se estimaron los ajustes de formato y las bases de PCA usando 2.077 titulares distribuidos en 250 días activos del bloque objetivo de 2024. La variante principal descuenta las iniciales mayúsculas. La tercera añade longitud del titular y proporción de puntuación. Cada día recibe igual peso en PCA. Se congelaron los ejes, sin dividir por sus desviaciones estándar.

Se aplicó cada proyección a las medias de 7.831 titulares de 606 días activos entre 2025 y agosto de 2026. El control VD aportó 35 excepciones en 18 episodios. Para una base ortonormal V de k columnas y el gradiente g del piloto, el peso en el espacio reducido es la normalización de Vᵀg. En el espacio original corresponde a la normalización de VVᵀg. Esto permite cuantificar la norma retenida sin confundirla con la varianza de entrenamiento ni con utilidad predictiva.

La dirección se volvió a estimar para cada perturbación, conservando su signo. Se exigieron coseno y correlación de al menos 0,90 al retirar cada intervalo y 0,80 al retirar cada medio, coseno temporal de al menos 0,80 y magnitudes de Pearson y Spearman con el diccionario inferiores a 0,80 en cada periodo y en conjunto. Los bloques de aplicación ya se habían estudiado. No se ajustó CAViaR.

## Contraste entre dimensiones

Cada celda muestra el coseno entre periodos y el porcentaje de pares de réplicas con coseno de al menos 0,80. Cada par se obtuvo por muestreo con reemplazo de bloques completos, 12 en 2025 y 6 en 2026. Se usaron 10.000 pares y las mismas semillas que en la [referencia completa](incertidumbre_fpqr.md).

| Dimensiones | Original | Iniciales | Tres variables |
|---|---:|---:|---:|
| 2 | 0,99994 / 76,21 % | 0,878 / 50,22 % | 0,777 / 51,02 % |
| 5 | 0,847 / 63,56 % | 0,614 / 32,22 % | 0,415 / 30,13 % |
| 10 | 0,811 / 53,56 % | 0,525 / 25,07 % | 0,360 / 23,99 % |
| 20 | 0,746 / 50,65 % | 0,459 / 22,78 % | 0,325 / 21,82 % |
| 50 | 0,706 / 47,44 % | 0,422 / 19,57 % | 0,318 / 18,85 % |
| 100 | 0,689 / 45,51 % | 0,398 / 18,32 % | 0,297 / 17,72 % |
| 1.536 sin reducción | 0,604 / 38,36 % | 0,308 / 15,00 % | 0,239 / 14,32 % |

Las seis configuraciones originales superaron 18 de 18 episodios y una de tres retiradas de medios. Cada configuración corregida superó 17 de 18 episodios y ninguna retirada de medios. Todas superaron el control de redundancia con el diccionario. Cuatro de las 18 variantes pasaron el control temporal.

## Por qué dos componentes requieren cautela

Con iniciales, dos ejes capturaron el 24,33 % de la varianza diaria de entrenamiento y el 53,55 % de la norma del gradiente observado. Al retirar el episodio 2 de febrero y marzo de 2025, el coseno cayó a 0,439 y la correlación a 0,317. Las correlaciones de las series recompuestas al retirar Bitcoin.com, NewsBTC y Yahoo fueron 0,792, 0,457 y 0,599. El intervalo central de los cosenos entre réplicas fue de −0,918 a 1,000 por redondeo. El aumento de la mediana admite inversiones del signo.

En la representación original con dos ejes, retirar Yahoo redujo la correlación a 0,214. Como diagnóstico posterior se proyectaron los titulares en la dirección supervisada y se midió la asociación lineal con los siete indicadores de [formato](formato_editorial.md). El R² fue 83,32 % en la original, 12,04 % con iniciales y 2,10 % con tres variables. La asociación es descriptiva. Incluye rasgos numéricos que también pueden tener significado financiero.

## Rotaciones temporales

Se enumeraron las 88.088 combinaciones de desplazamientos circulares de las excepciones dentro de cada periodo sobre días activos. En la variante de iniciales con dos ejes, el 15,90 % igualó o superó el coseno observado y el 20,52 % alcanzó 0,80. En la original de dos ejes, el 0,41 % igualó o superó el valor observado. Al usar el máximo por rotación entre las 18 variantes y las tres referencias, las colas fueron 32,92 % y 1,12 %, respectivamente. Son referencias exploratorias con dependencia temporal. La rareza del alineamiento original puede coexistir con una alta dependencia de estilo.

## ¿Se recupera una señal conocida?

Se replicaron los 15 tamaños de muestra, cinco intensidades, dos orientaciones y 10.000 pares por escenario del piloto anterior. Se proyectaron tanto la señal como el ruido generado en las 1.536 coordenadas originales. Para la variante de iniciales con 18 episodios por muestra e intensidad 0,25, la probabilidad simulada de alcanzar un coseno de 0,80 con el verdadero PC1 de 2024 fue 87,58 % con dos ejes, 70,61 % con diez y 48,24 % sin reducción. Frente a dos estimaciones independientes, el acuerdo con dos ejes alcanzó el umbral en 72,44 % de los casos. Con señal nula también lo alcanzó en 22,56 %.

PC1 pertenece por construcción a cada subespacio ensayado. Para una dirección unitaria u fuera de la base, el máximo coseno recuperable es la norma de Vᵀu. Con la dirección aleatoria fija y el ajuste de iniciales el techo fue 0,039 con dos ejes y 0,261 con cien. Ninguna cantidad de episodios puede elevar esos techos manteniendo la misma base. Es un ejemplo geométrico, no una estimación de la orientación de la verdadera señal financiera. Las cancelaciones exactas reciben similitud cero en la simulación.

## Implicación para el módulo textual

La reducción estricta de dimensión mejora la estabilidad de algunas estimaciones a costa de excluir de antemano direcciones de menor varianza. El resultado no justifica escoger dos ejes por el coseno anual. Si se continúa, conviene comparar una penalización gradual de los ejes con este corte estricto y conservar los controles de formato y rotación. Queda abierta la contribución incremental del LLM al VaR.

El segundo cálculo comprobó los contrastes fPQR de 648 exclusiones de episodios y 54 retiradas de medios, los resúmenes de acuerdo entre réplicas, las colas de las 21 variantes y las tasas de los 2.700 escenarios simulados. Se conservaron los textos y puntuaciones individuales fuera del repositorio público.

[Resultados y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/pca_fpqr/) · [Resumen](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/pca_fpqr/resumen.csv) · [Rotaciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/pca_fpqr/placebo.csv) · [Simulación principal](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/pca_fpqr/sim_iniciales.csv)
