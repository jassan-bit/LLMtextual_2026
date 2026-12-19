# Estabilidad de la dirección supervisada para VaR al 95 %

**Bitcoin · Enero de 2025 a agosto de 2026 · Piloto matemático sin pronósticos nuevos**

**Decisión: detener el paso a CAViaR.** La dirección existe y resiste la eliminación de episodios individuales. Al cambiar de periodo pierde estabilidad angular y al retirar Yahoo cambia tanto la dirección como la serie proyectada. Tiene baja correlación con el diccionario y alta correlación con PC1. Las dos últimas propiedades no establecen capacidad de pronóstico.

Se aplicó el [protocolo fijado antes del cálculo](https://github.com/jassan-bit/LLMtextual_2026/blob/f05da594f4cab25570fefc8dafd17d1afc132036/results/var_btc_cpu/m2_2025/fpqr_estabilidad/protocolo.md). Los límites son decisiones de este piloto, sin interpretación de significancia estadística. Los episodios ya se conocían al fijar los criterios.

![Sensibilidad al retirar episodios y cambiar de fuente o periodo](../results/var_btc_cpu/m2_2025/fpqr_estabilidad/estabilidad.svg)

## Cómo se obtuvo el índice

Se usaron los [pronósticos VD existentes](vd608.md) y los 7831 titulares de sus 608 fechas objetivo. Los 2077 titulares del entrenamiento inicial no disponen de esos errores previos y quedaron fuera. Las 606 fechas con noticias contienen las 35 excepciones del cuantil inferior de 5 %. Se omitieron dos días sin titulares. Cada día tiene el mismo peso tras promediar sus embeddings normalizados. No se usó intensidad de pérdidas.

Es una adaptación de la primera dirección de [fPQR](https://doi.org/10.1016/j.chemolab.2022.104533) a las excepciones de un control condicionado a mercado, volumen y diccionario. No se ajustó una regresión final ni se estimó una dirección al 1 %. Para un vector diario centrado y un indicador de excepción H se calculó

$$
g=\sum_t(x_t-\bar x)(0{,}05-H_t)
=-\sum_{t:H_t=1}(x_t-\bar x),\qquad
w=g/\|g\|_2,\qquad F_t=(x_t-\bar x)^\top w.
$$

La norma de g fue 0,857097 y la de w fue 1. Se comprobó la equivalencia con el contraste de medias entre días sin y con excepción. La diferencia entre estos grupos está incorporada al cálculo de la dirección y no puede usarse como evidencia de discriminación fuera de muestra. Las reestimaciones siguientes solo diagnostican la estabilidad de este índice. No hay señales adicionales para el modelo financiero.

## Episodios y comparación con PC1

Se retiraron sucesivamente las fechas desde la primera hasta la última excepción de cada uno de los 18 episodios. Se abre otro episodio si transcurren más de siete días entre excepciones. Se recalcularon el centro y los pesos en los días retenidos. PC1 se reestimó con iguales exclusiones, alineando su signo arbitrario. Se conservó el signo de la dirección supervisada.

| Indicador al retirar un intervalo | Dirección supervisada | PC1 |
|---|---:|---:|
| Coseno mínimo de los pesos | 0,9079 | 0,9998 |
| Coseno mediano | 0,9945 | 1,0000 redondeado |
| Correlación mínima de proyecciones | 0,9836 | 0,99996 aprox. |

Las 18 exclusiones satisfacen ambos umbrales de 0,90. El episodio más influyente fue el segundo, entre febrero y marzo de 2025, con cinco excepciones y un desplazamiento de 24,78°. El de enero y febrero de 2026, el más severo en magnitud de excesos, tuvo un coseno de 0,9712. Si se retiran solo las fechas de excepción, los mínimos de la dirección supervisada son 0,9037 y 0,9830 para coseno y correlación. Cada exclusión comparte la mayor parte de los datos con la referencia.

## Dependencia de las fuentes

Se conservaron las excepciones originales de VD. Se retiraron titulares, se reconstruyeron las medias diarias y se excluyeron fechas sin texto remanente. La correlación final compara las puntuaciones con y sin el medio en las fechas que permiten ambas. Se exigieron coseno y correlación final de al menos 0,80.

| Medio retirado | Titulares retirados | Días / excepciones restantes | Coseno F | Correlación final F | Coseno PC1 | Correlación final PC1 |
|---|---:|---:|---:|---:|---:|---:|
| Bitcoin.com | 986 | 604 / 35 | 0,932 | 0,867 | 0,996 | 0,901 |
| NewsBTC | 4026 | 529 / 32 | 0,915 | 0,733 | 0,984 | 0,668 |
| Yahoo | 2819 | 606 / 35 | 0,586 | 0,082 | 0,110 | 0,186 |

Al retirar Yahoo se conservan todas las fechas y excepciones. La caída no se explica por perder días. Si se mantienen los pesos y solo se cambia la media diaria, la correlación es 0,242. Si se mantienen los textos originales y solo se cambian los pesos es 0,588. Al cambiar ambos es 0,082. PC1 también es sensible a la exclusión. La prueba no separa estilo, selección temática, cobertura de eventos o cantidad de titulares.

Durante la preparación se detectó un desajuste de índices en la agrupación de los titulares filtrados. Se corrigió antes de emitir resultados. Se verificaron de forma independiente los días retenidos y las correlaciones al reagrupar por códigos de fecha. Solo se presentan los resultados corregidos.

## Dos periodos disjuntos

Con 364 días activos y 24 excepciones en 2025 frente a 242 días y 11 excepciones en 2026, el coseno entre las direcciones supervisadas fue **0,604**, equivalente a 52,87°. Quedó por debajo de 0,80. En PC1 fue 0,976, equivalente a 12,50°. Sin embargo, al aplicar ambas direcciones supervisadas a la misma matriz de 606 días, las puntuaciones correlacionan 0,945. Ese valor es 0,966 en las entradas de 2025 y 0,938 en las de 2026. Por tanto, hay más estabilidad en las proyecciones que en los pesos. La correlación no convierte el diagnóstico en una evaluación predictiva.

## Diccionario y redundancia

| Periodo | Pearson con D | Spearman con D | Varianza de F remanente tras ajuste lineal por D |
|---|---:|---:|---:|
| 2025 | −0,075 | −0,096 | 99,44 % |
| Enero–agosto de 2026 | −0,201 | −0,149 | 95,95 % |
| Total | −0,105 | −0,108 | 98,90 % |

Se cumple el criterio de baja redundancia bivariada. Tras descontar simultáneamente D, logaritmo de uno más el volumen y participaciones de NewsBTC y Bitcoin.com, queda el 80,55 % de la varianza de F. Es un cálculo descriptivo en la misma muestra. La varianza restante puede incluir ruido. La correlación absoluta con las puntuaciones de PC1 reestimado sobre los mismos días fue 0,961 y con las del PC1 congelado de 2024 fue 0,960. Hay poca evidencia geométrica de que este índice se aleje de la serie producida por PCA.

## Alcance

Se conserva una dirección de diagnóstico de 1536 coordenadas junto con su centro. No debe incorporarse retrospectivamente al CAViaR sobre las fechas usadas para construirla. No se ejecutaron Qwen, Colab ni nuevos modelos de VaR. Para decidir si merece revisarse el método conviene separar primero el efecto de la composición por fuente del efecto de la proyección. Mantener intacta la reserva prospectiva.

[Dirección y centro](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/direccion.csv) · [Episodios](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/episodios.csv) · [Fuentes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/fuentes.csv) · [Periodos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/temporal.csv) · [Redundancia](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/redundancia.csv) · [Decisión](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/decision.json) · [Código y réplica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_estabilidad/README.md)
