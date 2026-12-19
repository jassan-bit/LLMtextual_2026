# Mean Pooling y factor textual de entrenamiento para Bitcoin

**18 de diciembre de 2026 · Rama textual · Qwen2.5-1.5B-Instruct en CPU**

Mean Pooling superó los controles operativos en 160 titulares adicionales. La primera componente de los vectores diarios explicó el **30,41 % de su varianza**. Esta cifra describe variación textual. No es una reducción de la pérdida de VaR.

[Factor diario](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/factor_diario.csv) · [Parámetros de proyección](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/base_pca.csv) · [Código y réplica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/README.md) · [Piloto anterior](piloto_embeddings_m2.md)

![Serie diaria del factor estandarizado y varianza de las cinco primeras componentes](../results/var_btc_cpu/m2_preparacion/representaciones/validacion/factor.svg)

## Interpretación y límites

La correlación de Q con la fracción de noticias de NewsBTC fue **−0,451** entre los 250 días activos. También se observaron correlaciones de 0,239 con el logaritmo de uno más el volumen, −0,236 con la longitud media en tokens, −0,105 con el número medio de dígitos, −0,061 con la proporción de titulares con price y −0,075 con la densidad del diccionario de M1-D. Son asociaciones descriptivas. Una correlación baja con el diccionario no garantiza contenido predictivo nuevo. El signo de Q es convencional y un valor alto no equivale a mayor riesgo.

El contraste futuro debería controlar la proporción por medio en ambos modelos para investigar si Q añade información más allá de la composición editorial. Mantener el contraste previsto de M1-D con y sin Q e informar por separado esa sensibilidad. El factor se mantuvo sin ajustes posteriores al observar las correlaciones.

## Qué se comprobó antes de ampliar el procesamiento

Se reconstruyeron los 2077 titulares del entrenamiento y se exigió igualdad día a día con el calendario de [M0 y M1](m0_m1_mc.md). La validación excluyó por titular normalizado los 56 casos ya examinados. Se tomaron dos muestras disjuntas por orden de SHA-256 del prefijo MP-VALID-1701- y el identificador. Son titulares independientes de los pilotos anteriores por identidad de texto, dentro del mismo periodo y medios. Pueden compartir sucesos. La validación no constituye una prueba temporal externa.

**Estabilidad.** Se seleccionaron 16 titulares por cruce de NewsBTC o Yahoo y presencia o ausencia de la palabra price. Los 64 titulares cubren 60 fechas. Se alternó el punto final, se añadieron ocho posiciones de relleno en una prueba separada y se empleó distancia coseno. Se comprobaron dimensión, finitud y norma unitaria. El límite de 61 equivale a exigir al menos el 95 % de recuperación.

| Control fijado antes de la inferencia | Criterio | Resultado |
|---|---:|---:|
| El titular original es el vecino más cercano tras cambiar el punto | ≥ 61 de 64 | 64 de 64 |
| Distancia mediana por puntuación dividida por la mediana entre originales | < 10 % | 0,79 % |
| Distancia máxima al aumentar el relleno | < 0,001 | 0,00000156 |
| Clasificar Yahoo con centroides de NewsBTC | > 16 de 48 | 34 de 48 |
| Clasificar NewsBTC con centroides de Yahoo | > 16 de 48 | 35 de 48 |
| Permutación conjunta dentro de cada medio | ≤ 0,05 | 0,001 |

**Transferencia temática.** En otros 96 títulos de 71 fechas se eligieron 16 por medio y por cada una de tres categorías identificadas por vocabulario de ETF, minería o Trump. Se descartaron solapamientos entre categorías, incluidos términos de grandes tenedores. Antes de comparar las representaciones se retiró por regresión lineal en cada medio el efecto de la constante, longitud en tokens, número de dígitos y presencia de price. Se normalizaron los residuos. El centroide de cada tema de un medio permitió clasificar por similitud coseno los titulares del otro.

En total, 69 de 96 coincidieron con la etiqueta automática (71,9 %). Se usaron 999 permutaciones de etiquetas dentro de medios con semilla 1701 y corrección de una unidad. El valor 0,001 es la resolución mínima de esta prueba exploratoria. Los términos que definen las categorías permanecieron visibles. Reconocer palabras puede explicar parte del resultado. El ajuste de variables auxiliares usa el conjunto de cada medio sin sus etiquetas y solo interviene en el diagnóstico. No se infiere comprensión de negaciones, dirección del riesgo, independencia respecto del diccionario ni significación financiera. Tampoco se mide exactitud frente a una referencia humana.

## Construcción de Q

Se reutilizaron los 160 originales y se calcularon los otros 1917 vectores con Qwen2.5-1.5B-Instruct congelado en CPU, sin generar respuestas. Las variantes de control quedaron fuera del ajuste. Para cada titular se promediaron los estados de la última capa de los tokens válidos en float32 y se normalizó el vector por su norma L2. Los 1536 componentes de cada noticia se conservaron para la media de su día UTC. El panel conserva el margen de disponibilidad de 30 minutos y la depuración temporal del corpus.

Se centraron las medias diarias y se obtuvo la primera dirección por descomposición en valores singulares en float64. Cada día con noticias pesa lo mismo. La carga de mayor magnitud se orientó en positivo. Para calcular Q se resta el centro a la media diaria y se proyecta sobre la dirección PC1. Q_std divide ese valor por la desviación poblacional de Q en los días activos. El 23 de abril, el 9 de junio y el 18 de agosto de 2024 tuvieron conteo y factor cero por convención. Esos ceros se incorporaron después del ajuste.

La fecha del texto va del 22 de abril al 30 de diciembre de 2024. Usar **target_utc** para emparejar con el retorno del 23 de abril al 31 de diciembre. La base completa del entrenamiento solo debe utilizarse para pronósticos posteriores. Para validar dentro del entrenamiento habría que reajustar PCA en cada corte histórico. No se consultaron retornos para elegir PC1 ni se estimó el VaR.

## Comprobación del ajuste

El bucle completo duró 293,13 segundos, incluida la validación y sin la carga inicial de pesos. Se utilizó CPU local sin Colab. La matriz centrada de 250 días por 1536 variables tuvo rango 249. PC2 explicó 9,72 % y PC3 6,49 %. La desviación de Q en días activos fue 0,056857. Se comprobó la proyección desde cada titular individual y se volvió a obtener PC1 mediante la matriz de productos escalares entre días. La discrepancia absoluta máxima de Q fue inferior a 3 × 10⁻¹⁶. Al excluir un mes por vez y reajustar el centro, la similitud coseno absoluta con la dirección completa osciló entre 0,99587 y 0,99964. La estabilidad de la dirección no descarta un efecto persistente de fuente.

[Resultados PCA](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/pca.json) · [Verificación numérica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/verificacion.json) · [Validación](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/validado.json)
