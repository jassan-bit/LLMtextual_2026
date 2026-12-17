---
title: "Cierre de la referencia humana"
subtitle: "LLM Textual 2026 · D1-R1-ADJ-v1"
date: "17 de diciembre de 2026"
geometry: margin=18mm
fontsize: 10pt
colorlinks: true
urlcolor: teal
---

## Cierre de la adjudicación humana

El 17 de diciembre de 2026 se congeló D1-R1-ADJ-v1. El investigador resolvió los 54 casos de 35 documentos. Se conservaron 196 coincidencias de grado y segmentos con ambas justificaciones. Los 54 casos incluyen 25 desacuerdos de etiqueta y 29 coincidencias que requirieron revisar evidencia o citas. En un caso se escogió una categoría distinta de ambas propuestas. Ninguna decisión sustituyó registros de las lecturas originales.

|Dimensión|NE|0|1|2|3|Con grado|Revisiones|
|---|---:|---:|---:|---:|---:|---:|---:|
|Mercado|49|0|1|0|0|1|2|
|Crédito y contraparte|29|0|0|4|17|21|15|
|Liquidez|50|0|0|0|0|0|5|
|Regulación|6|0|9|15|20|44|20|
|Incertidumbre|35|0|15|0|0|15|12|
|Total|169|0|25|19|37|81|54|

Los datos permiten describir 81 decisiones con grado (32,4 %). En liquidez se podrían medir falsos positivos sobre NE, pero no recuperación de casos positivos. Mercado tiene una única observación numérica. En incertidumbre no hay variabilidad de intensidad. En crédito solo hay grados 2 y 3. Regulación concentra 44 de los 81 casos numéricos. No se observó normalidad explícita de grado cero. Estas frecuencias describen las decisiones sobre textos seleccionados, no la prevalencia de los riesgos ni la culpabilidad de las personas mencionadas.

\newpage

## Viabilidad de E2

La regla [S congelada](https://github.com/jassan-bit/LLMtextual_2026/blob/main/protocol/route63/selection_v3.md) exige dos denominadores positivos por dimensión. Solo nueve de diez son positivos. Falta todo el estrato numérico de liquidez, de modo que el promedio de cinco dimensiones es indefinido en este panel y en cualquier subconjunto. No se reemplaza por cero ni por una media de cuatro dimensiones. Las 59 ventanas por modelo y configuración permiten presupuestar 354 llamadas, pero no subsanan el problema de identificación.

**NO-GO para una comparación confirmatoria de los tres modelos mediante S en este panel.** La referencia queda como calibración. Antes de plantear otra campaña hace falta validar las familias, fijar prospectivamente un panel independiente con soporte suficiente en ambos estratos de cada dimensión y revisar la pertinencia de la evidencia con un segundo evaluador independiente. Los objetivos de potencia deben definirse antes de elegir casos. No se ejecutaron inferencias. La utilidad descriptiva de la referencia no implica que pueda demostrar generalización.

El respaldo cifrado completo se verificó con claves activas. La prueba independiente de la nueva versión con el sobre RSA en Windows sigue pendiente al cierre. Las transcripciones y las comprobaciones mecánicas asistidas por IA no sustituyen una revisión semántica externa.

## Trazabilidad y límites

Se mantuvieron las dos lecturas, las justificaciones, los motivos y los segmentos seleccionados. Los 54 formularios contienen 176 referencias principales a segmentos. Los promedios de concordancia iniciales siguen congelados. Las 225 coincidencias de 250 pares se calcularon antes de resolver discrepancias. No se estimó fiabilidad entre personas.

Se documentaron las comparaciones externas y las diferencias tipográficas por separado. El mismo investigador realizó las dos lecturas y la adjudicación. El intervalo de 17 h 29 min, la reconstrucción asistida de A, las referencias cruzadas y la posible memoria limitan la independencia de las decisiones. El orden aleatorio de las alternativas reduce indicios de procedencia, pero no garantiza cegamiento completo.

[Plan previo al análisis](https://github.com/jassan-bit/LLMtextual_2026/commit/cf9a48a9768861b912d0e50cab941b7ca7cc4238) · [Estimaciones originales](https://github.com/jassan-bit/LLMtextual_2026/commit/00cd08b3f19e1ea41820576bbaff36648b919492) · [Registros de adjudicación](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/d1-r1/phase3)
