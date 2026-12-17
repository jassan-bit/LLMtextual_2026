# Concordancia intraevaluador en D1-R1

Una persona leyó dos veces 50 textos. El resultado describe repetibilidad bajo asistencia y posible recuerdo. Ninguna lectura constituye una verdad objetiva. Los 250 pares corresponden a cinco dimensiones correlacionadas por documento. El plan [cf9a48a](https://github.com/jassan-bit/LLMtextual_2026/tree/cf9a48a9768861b912d0e50cab941b7ca7cc4238/phase3) se fijó tras recoger datos y antes del análisis emparejado. [Resultados congelados](https://github.com/jassan-bit/LLMtextual_2026/blob/00cd08b3f19e1ea41820576bbaff36648b919492/phase3/estimates.zip).

## Tres preguntas distintas

|Dimensión|Iguales / 50|Kappa nominal|AC1|Ambas con grado|Grados iguales|
|---|---:|---:|---:|---:|---:|
|Mercado|49|0.4949|0.9798|1|0|
|Crédito|43|0.7340|0.8390|18|15|
|Liquidez|45|0.0000|0.8976|0|0|
|Regulación|46|0.8876|0.9027|44|40|
|Incertidumbre|42|0.6667|0.8185|15|13|

1. En cinco clases hubo 225 coincidencias. Al excluir los 157 NE conjuntos quedaron 68 de 93. Kappa global fue 0.8106 y la media entre dimensiones fue 0.5566. La mezcla de distribuciones distintas afecta al acuerdo esperado.
2. Al separar ausencia y presencia se obtuvieron 235 coincidencias. Los 15 cambios fueron de presencia a NE. El McNemar exacto exploratorio con el documento más antiguo por familia y Holm en cinco dimensiones dio un mínimo ajustado de 0.625. Esta reducción descarta información.
3. Con evidencia en ambas lecturas hubo 68 grados iguales de 78. El error absoluto medio fue 0.1410 y la raíz del error cuadrático medio fue 0.4082. La regulación aportó 44 pares. No se observó el grado cero. Entre los 68 acuerdos numéricos solo 46 conservaron el segmento principal.

## Estimación

Con proporciones conjuntas $p_{ij}$, márgenes $a_i,b_i$ y $q$ clases fijas, sea $m_i=(a_i+b_i)/2$. El acuerdo observado ponderado es $P_o=\sum w_{ij}p_{ij}$. Para Cohen se emplea $P_e=\sum w_{ij}a_i b_j$. Para Gwet se emplea

$$
P_e=\frac{\sum_{ij}w_{ij}}{q(q-1)}\sum_i m_i(1-m_i).
$$

Ambos usan $(P_o-P_e)/(1-P_e)$. Pesos identidad para categorías y presencia, y $1-|i-j|/3$ o $1-(i-j)^2/9$ para severidad. Para alfa se divide el desacuerdo observado por el esperado al muestrear dos valoraciones sin reemplazo y se resta esa razón de uno. Distancia nominal de desigualdad y distancia ordinal cuadrática de rangos medios conjuntos. Se conserva NE fuera de las distancias ordinales. La ausencia de variación puede impedir estimar coeficientes.

## Incertidumbre y decisión provisional

La estimación pondera documentos. Los 10 000 sorteos con semilla 1701 preservan las parejas y todas las dimensiones. Una familia provisional agrupa los siete boletines relacionados, otras 43 son unitarias. El IC percentil del acuerdo global fue 0.8452–0.9545. Por documento fue 0.8560–0.9400. Se omite el intervalo si falla cualquier réplica. La independencia de los eventos requiere validación humana. No se identificó un manifiesto certificado de E2-CLEAN en los protocolos examinados.

El intervalo de 17 h 29 min separa el cierre histórico de A de la primera entrega de B. No mide el recuerdo individual. A fue reconstruida con asistencia de IA tras la pérdida de acceso a la edición anterior. Se preservaron las entradas de B y 61 ajustes formales en justificaciones. La exposición previa, las comparaciones cruzadas y los bloques de cinco limitan el cegamiento. El revisor debe resolver 54 casos de 35 textos sin predicciones. Se mantiene la estimación previa separada de la futura referencia. La fase de inferencia sigue pendiente.

## Reproducción

Desde la raíz, con la custodia privada montada, ejecutar el cuaderno de phase3. La versión pública contiene solo resúmenes y código. Véanse [irrCAC](https://rdrr.io/cran/irrCAC/src/R/agree.coeff2.r), [Cohen, 1968](https://pubmed.ncbi.nlm.nih.gov/19673146/) y [Krippendorff en Python](https://github.com/pln-fing-udelar/fast-krippendorff).
