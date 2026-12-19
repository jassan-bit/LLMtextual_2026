# ¿Anticipan las noticias novedosas el riesgo de caída de Bitcoin?

**Revisión de la rama textual de la tesis · 18 de diciembre de 2026**

La pregunta útil para el VaR diario es si los titulares conocidos antes del cierre ayudan a anticipar la cola inferior del retorno siguiente, más allá del mercado, la cantidad de noticias y el diccionario financiero. La evidencia revisada justifica probar la novedad semántica histórica frente a un control léxico. No permite dar por demostrada una mejora del VaR con Qwen.

[20 estudios y criterios de selección](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/literatura_novedad/README.md) · [Matriz CSV](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/literatura_novedad/matriz.csv) · [Referencias BibTeX](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/literatura_novedad/referencias.bib) · [Diseño propuesto](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/literatura_novedad/diseno.md)

## Evidencia directa para el VaR de Bitcoin

[Kang et al. (2024)](https://doi.org/10.1016/j.procs.2024.08.258) es el antecedente más próximo de los revisados. Los autores procesan titulares con ChatGPT y usan sentimiento junto con cinco variables de mercado y de red. Reportan una mejora con KNN al aproximar una medida de VaR obtenida por simulación de Monte Carlo. Nuestro criterio sería diferente. El pronóstico se juzgaría contra el retorno efectivamente observado mediante pérdida cuantílica. Una mejor aproximación a una serie de riesgo simulada no garantiza una mejor cobertura de pérdidas realizadas.

[Kwon (2021)](https://doi.org/10.1186/s40854-021-00297-3) estudia 30 variables en extensiones de CAViaR para los cuantiles del 5 % y del 1 %. Los efectos cambian por cola y periodo. Entre los factores asociados al 1 % aparece la incertidumbre de política económica estadounidense. Esta relación motiva un control de incertidumbre externa, sin identificar por sí sola el valor de la semántica de titulares. [Gao et al. (2022)](https://doi.org/10.1016/j.frl.2022.102826) estudian VaR y pérdida esperada de cola bajo cambios de régimen e incorporan un indicador de burbuja. Es un antecedente para evaluar predictores adicionales bajo una base financiera exigente.

| Pregunta | Evidencia más próxima | Lo que falta identificar |
|---|---|---|
| ¿Puede ayudar un LLM al VaR de BTC? | Sentimiento de titulares y VaR simulado en Kang et al. | Pérdida cuantílica diaria contra retornos observados |
| ¿Aporta algo la novedad en criptomonedas? | Sentimiento ponderado por novedad en Rognone et al. | Efecto aislado de la novedad semántica sobre la cola |
| ¿Sirve la incertidumbre específica del sector? | UCRY de precio y volatilidad en Xia et al. | Capacidad predictiva diaria al 5 % y 1 % |
| ¿Qué parte corresponde al LLM? | Comparación de arquitectura y texto en Teng y Chiou | Misma arquitectura, mismos datos y comparación con TF-IDF |

## Qué dicen los resultados favorables y los nulos

[Fiszeder et al. (2026)](https://doi.org/10.1186/s40537-026-01392-x) encuentran que los indicadores de sentimiento construidos con ChatGPT mejoran el ajuste de retornos y volatilidad de Bitcoin dentro de muestra. Al pronosticar fuera de muestra, las diferencias carecen de significación estadística. El resultado es compatible con una reacción concentrada el día de la noticia. En nuestro diseño, correlacionar los titulares de un día con su caída ya realizada podría exagerar el valor predictivo.

[Xia et al. (2023)](https://doi.org/10.1016/j.frl.2022.103391) comparan índices de incertidumbre en GARCH-MIDAS. En su evaluación de volatilidad destaca el componente de precio de UCRY. [Sapkota (2022)](https://doi.org/10.1016/j.irfa.2022.102183) encuentra diferencias por horizonte entre diccionarios financieros y psicológicos. Estos trabajos dan motivos para incorporar controles específicos. Una variación de volatilidad puede afectar ambas colas y deja indeterminada la dirección del movimiento.

[Rognone et al. (2020)](https://doi.org/10.1016/j.irfa.2020.101462) ya ponderan sentimiento con una medida de novedad en noticias de Bitcoin y divisas. Por ello conviene delimitar la contribución del proyecto a una comparación entre novedad semántica y léxica para cuantiles diarios. [Teng y Chiou (2026)](https://doi.org/10.1016/j.frl.2026.110976) encuentran ganancias pequeñas en volatilidad intradía condicionadas por la forma de incorporar las noticias. Su contraste con Text-HAR advierte que una mejora puede provenir de la arquitectura. En acciones, [Cao et al. (2025)](https://doi.org/10.1016/j.iref.2025.104403) reportan mejoras del VaR con información textual y modelos híbridos. Cambian a la vez el universo y las condiciones del pronóstico.

## Novedad, tono e incertidumbre

Una noticia repetida puede ser muy negativa. Un anuncio inesperado puede ser inequívoco. Dos titulares distantes pueden describir hechos distintos sin discrepar. Estas distinciones determinan qué se puede atribuir a cada indicador.

| Concepto | Qué medir | Riesgo de interpretación |
|---|---|---|
| Novedad | Distancia de un titular al antecedente más parecido disponible | Cambios de medio, estilo, cifra o tamaño del archivo |
| Tono negativo | Orientación adversa del texto | Describir una pérdida ya ocurrida |
| Incertidumbre explícita | Dudas sobre una variable o decisión futura identificable | Confundir amenaza cierta con incertidumbre |
| Dispersión temática | Distancia entre titulares distintos del mismo día | Mezcla de acontecimientos y fuentes |
| Desacuerdo | Diferencias de valoración sobre el mismo hecho | Tratar distintas agendas periodísticas como opiniones contrarias |

[Tetlock (2011)](https://doi.org/10.1093/rfs/hhq141) mide el carácter repetido de una noticia mediante su parecido con diez noticias anteriores de la misma firma. [Humann et al. (2026)](https://doi.org/10.1016/j.frl.2026.110475) comparan cada párrafo de las actas del FOMC con el párrafo previo más próximo de las comunicaciones públicas relevantes. La novedad general se relaciona sobre todo con la magnitud del movimiento. Esa separación entre magnitud y dirección es crucial para una cola inferior. El paso de comunicaciones oficiales a titulares de distintos medios requiere validar candidatos y duplicados.

[Glasserman y Mamaysky (2019)](https://doi.org/10.1017/S0022109019000127) muestran que la combinación de rareza y tono diferencia la respuesta de la volatilidad bursátil. Motiva estudiar la interacción con tono negativo después de evaluar la novedad por sí sola. [Glasserman et al. (2023)](https://arxiv.org/abs/2309.05560) emplean entropía de un modelo recurrente para detectar cambios en el lenguaje de la prensa y estudian retornos de acciones a horizontes más largos. Las distancias de Qwen no son probabilidades del lenguaje y no deben presentarse como entropía.

[Baker et al. (2016)](https://doi.org/10.1093/qje/qjw024) construyen incertidumbre de política económica mediante cobertura periodística. [Lucey et al. (2022)](https://doi.org/10.1016/j.frl.2021.102147) distinguen incertidumbre sobre precios y sobre política en criptomonedas. [Audrino et al. (2024)](https://www.snb.ch/en/publications/research/working-papers/2024/working_paper_2024_12) emplean LLM para obtener indicadores contextuales de incertidumbre. Su trabajo requiere interpretar la naturaleza de la duda. La mera distancia entre dos vectores no satisface esa condición. [Hillert et al. (2018)](https://doi.org/10.1016/j.finmar.2018.09.002) estudian diferencias de tono entre periodistas. [Loughran y McDonald (2011)](https://doi.org/10.1111/j.1540-6261.2010.01625.x) documentan los riesgos de trasladar un diccionario general al lenguaje financiero. Ambos antecedentes aconsejan validar el concepto antes de nombrar la serie.

## Qué implica para los resultados del repositorio

El [piloto de PCA y fPQR](pca_fpqr.md) mostró que ninguna de 18 configuraciones cumplió todos los criterios. Con dos componentes originales hubo alta estabilidad temporal y una asociación del 83,32 % entre variación de la puntuación por titular y formato. El [análisis de acontecimientos](cobertura_eventos.md) también mostró que un control léxico puede resultar competitivo, aunque el emparejamiento favorecía ese control. Por eso proponemos una medida sobre las 1.536 coordenadas con corrección de iniciales y una comparación simétrica con TF-IDF. Estimar la novedad por proximidad evita usar las 35 excepciones para elegir una dirección. Las pocas excepciones siguen limitando la evaluación financiera.

El [panel VD](vd608.md) contiene 608 fechas, 606 activas y ocho excepciones al 99 %. Se propone priorizar el 95 % y tratar el 99 % como secundario. Las fechas ya examinadas son de desarrollo. Una evaluación confirmatoria necesita un periodo posterior sin uso en el diseño y un registro de disponibilidad histórica que permita reconstruir el corte.

La especificación financiera de referencia se apoya en [Engle y Manganelli (2004)](https://doi.org/10.1198/073500104000000370). La comparación cuantílica fuera de muestra sigue el principio de pérdida asimétrica de [Giacomini y Komunjer (2005)](https://doi.org/10.1198/073500105000000018). El [diseño técnico](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/literatura_novedad/diseno.md) separa valor textual, ventaja sobre el control léxico y aporte incremental del embedding. La revisión no ejecutó esos contrastes.

## Alcance de la conclusión

Esta revisión narrativa dirigida incluyó 20 trabajos con acceso variable a texto completo, resúmenes y extractos. Entre ellos no se identificó una validación conjunta de novedad de Qwen, control léxico equivalente y CAViaR diario de Bitcoin con evaluación de cuantiles realizados. La búsqueda no permite afirmar prioridad mundial. El resultado de interés podría ser favorable, nulo o desfavorable. Los tres resultados serían informativos si se conserva la comparación temporal.
