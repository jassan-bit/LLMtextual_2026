# Diagnóstico histórico

<div class="intro">La muestra reúne 36 familias de eventos de 22 fuentes. Las 19 familias anteriores a 2022 se usaron para ajuste y las 17 de 2022 para comprobación.</div>

<div class="notice"><strong>Etiquetas provisionales</strong>Una IA calificó los fragmentos históricos. Estos datos sirven para diagnosticar errores. La evaluación de los diez LLM requiere otra muestra con juicios independientes.</div>

## ¿Qué se pierde con la exactitud global?

<div id="diagnostic"></div>

En las 85 decisiones de comprobación, la regla que responde siempre NE coincide en 65. Su 76,47 % de exactitud oculta que pierde los 20 casos cuya severidad sí se podía evaluar. El clasificador en dos etapas detectó un caso evaluable, pero calificó el riesgo de mercado con 3 cuando la referencia indicaba 2.

## Distribución por dimensión

<div id="grades"></div>

## Severidad en casos compartidos

En este ejercicio se informó de antemano a los métodos qué casos podían calificarse. De las 20 decisiones evaluables, solo 11 permitían comparar los tres métodos. Ninguna de las cuatro decisiones evaluables de incertidumbre entró en ese subconjunto.

<div id="lexical"></div>

El error absoluto medio mide la distancia al nivel de referencia. La mediana consiguió más coincidencias exactas, mientras que Wordscores sintético presentó la menor distancia media. La diferencia entre ambos criterios explica por qué conviene reportar los dos.

[Consultar las decisiones históricas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/replication/derived/labels.csv) · [Reproducir el diagnóstico](https://github.com/jassan-bit/LLMtextual_2026/tree/main/replication)
