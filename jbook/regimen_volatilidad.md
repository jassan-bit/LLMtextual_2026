# Bitcoin y el valor predictivo de Qwen por régimen de volatilidad

**En los 124 días de estrés, la pérdida de Qwen superó en 0,04 % la de TF-IDF al 95 % y en 1,10 % al 99 %.** En el primer nivel las dos representaciones rindieron prácticamente igual. En el segundo la diferencia observada favoreció a TF-IDF. Las pocas excepciones impiden una conclusión firme sobre el 99 %.

![Intervalos de ganancia frente al control léxico](../results/var_btc_cpu/m2_2025/regimen/regimen.svg)

## Qué se comparó

Se reutilizaron los [pronósticos exploratorios](caviar_exploratorio.md) del 1 de enero de 2025 al 18 de diciembre de 2026. Se verificaron la huella del archivo, los 717 pares por especificación y la reproducción de las pérdidas y excepciones agregadas de los seis modelos y el placebo. Todo el cálculo se realizó en CPU. Se mantuvieron los parámetros originales y la reserva de 2027. La [revisión bibliográfica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/Revision_CAViaR_Qwen_Bitcoin.md) motivó el contraste.

Para cada fecha se tomó la desviación estándar muestral de los últimos 20 retornos logarítmicos porcentuales hasta el día anterior. Se comparó con las volatilidades previas al valor evaluado, a partir del primer objetivo del panel, 23 de abril de 2024, dando medio peso a empates. El primer pronóstico dispone de 253 referencias. El umbral de estrés es el percentil histórico 75. Como la referencia se amplía cada día, la fracción en estrés puede diferir del 25 % en la muestra evaluada. Aquí fue 17,3 %. Todos los días de estrés tuvieron noticias y 112 tuvieron una señal Qwen distinta de cero. Se conservaron dos días sin noticias fuera del estrés.

## Comparación principal

Una ganancia positiva significa menor pérdida cuantílica para M2-Q frente a M2-L. Ambos comparten mercado, volumen, diccionario y filtro temporal. Los intervalos percentiles al 95 % usan 5.000 remuestreos pareados circulares de bloques de 14 días. Se preservan el orden dentro del bloque, los regímenes y los pares de pérdidas. Los estados originales permanecen fijos.

| Nivel | Grupo | Días | QL de M2-L | QL de M2-Q | Ganancia e intervalo del 95 % |
|---|---|---:|---:|---:|---:|
| 95 % | Estrés | 124 | 0,345614 | 0,345756 | -0,04 % [-0,75 a 0,57] |
| 95 % | Resto | 593 | 0,272244 | 0,273943 | -0,62 % [-1,84 a 0,25] |
| 95 % | Total | 717 | 0,284933 | 0,286362 | -0,50 % [-1,46 a 0,18] |
| 99 % | Estrés | 124 | 0,113764 | 0,115010 | -1,10 % [-2,38 a -0,53] |
| 99 % | Resto | 593 | 0,093457 | 0,092448 | 1,08 % [-0,32 a 2,38] |
| 99 % | Total | 717 | 0,096969 | 0,096350 | 0,64 % [-0,48 a 1,77] |

Al 95 %, el cambio de ganancia entre estrés y resto fue +0,58 puntos porcentuales [−0,65 a +1,96]. En unidades de pérdida, la diferencia entre las medias de QL léxica menos QL semántica fue +0,00156 [−0,00191 a +0,00521]. No se distingue una ventaja condicionada. La pendiente descriptiva del diferencial de pérdidas frente al percentil continuo también tuvo un intervalo que incluyó cero.

Al 99 %, el cambio fue −2,18 puntos [−4,34 a −0,49] y la diferencia en pérdida fue −0,00226 [−0,00465 a −0,00053]. La pendiente continua sí incluyó cero en su intervalo. El deterioro en el cuartil alto no establece una relación lineal con la volatilidad. Este nivel es secundario y se realizaron varias comparaciones sin ajuste por multiplicidad.

## De dónde sale la diferencia

Los dos modelos tuvieron las mismas ocho excepciones al 95 % durante el estrés. En ellas, Qwen acumuló una ventaja de 0,15005 unidades de pérdida. En los 116 días restantes acumuló una desventaja de 0,16764. El saldo fue −0,01758. El desglose depende del retorno ya observado y no permite elegir de antemano qué días usar Qwen. Al 99 % coincidieron las dos excepciones y Qwen tuvo más pérdida acumulada tanto en ellas como en los demás días.

## Comprobaciones de sensibilidad

- **Episodios.** Los 124 días forman 15 intervalos consecutivos de estrés. Al retirar uno cada vez, la ganancia al 95 % osciló entre −0,144 % y +0,024 %. Al 99 % osciló entre −1,52 % y −0,61 %. El resultado no depende de un único episodio.
- **Calendario.** Al 95 %, la ganancia en estrés fue −0,28 % en 2025, −0,16 % en enero–agosto de 2026 y +0,21 % en la transición. Al 99 % fue negativa en los tres tramos.
- **Referencia y bloques.** Al ampliar la historia de volatilidad hasta 2020 se clasificaron 55 días de estrés, con ganancias de −0,09 % y −1,84 %. Con la referencia principal y bloques de 7 o 28 días se mantuvo la lectura cualitativa de ambos intervalos. En el diagnóstico adicional del percentil 90 hubo 54 días y se descartaron réplicas sin soporte.
- **Mercado y placebo.** Al 95 % en estrés, M2-Q ganó 4,63 % frente a M0 [−4,09 a +18,59] y 3,22 % frente al placebo de siete días [−1,13 a +10,85]. La comparación con M0 incluye otros controles además del texto. Ningún contraste establece una contribución semántica propia.
- **Fuentes.** El archivo disponible permite desglosar por medio los últimos 109 días. En los 31 de estrés, Bitcoin.com aportó 264 de 378 titulares (69,8 %), NewsBTC 59 y Yahoo 55. En los 78 restantes Bitcoin.com aportó 582 de 767 (75,9 %). No se dispone del detalle diario por medio para los 608 días previos en esta réplica. No se puede descartar confusión editorial en el periodo completo.

## Decisión

Conservar el resultado desfavorable y el protocolo original. No hay respaldo empírico para activar Qwen solo cuando la volatilidad es alta. Este análisis mide cómo rindieron los pronósticos ya emitidos. No estima el efecto de una interacción nueva dentro de CAViaR. La elección del diagnóstico siguió a la lectura de resultados globales, por lo que los intervalos son exploratorios y no constituyen una validación independiente.

[Código y entradas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/README.md) · [Métricas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/metricas.csv) · [Contrastes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/contrastes.csv) · [Episodios](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/episodios.csv) · [Atribución](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/regimen/atribucion.csv)
