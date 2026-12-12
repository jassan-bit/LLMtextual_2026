# Modelos candidatos

<div class="intro">El panel propuesto incluye diez candidatos de siete familias y tres LLM de referencia. Todavía no hay puntuaciones de validación para establecer un orden de rendimiento.</div>

<div id="panel"></div>

Las claves M1 a M10 identifican a los candidatos. B1 a B3 corresponden a modelos de referencia con menos parámetros. Cada enlace abre la ficha del modelo. Se debe fijar la revisión de los pesos y del tokenizador antes de la comparación.

## Dos controles adicionales

| Control | Qué hace | Qué permite comprobar |
|---|---|---|
| C · Clásico | Convierte el texto a vectores TF–IDF y ajusta clasificadores logísticos. | Si un LLM aporta una mejora sobre una alternativa sencilla. |
| T · Trivial | Declara evidencia insuficiente para las cinco señales. | Cuánto acierto aparente produce la frecuencia de NE. |

En conjunto, el protocolo inicial compara **15 sistemas**. El modelo con verificador se evalúa en una etapa posterior.

## Condiciones de comparación

Se mantienen la versión documental, las ventanas de texto, la numeración de oraciones y el criterio de revisión. Para las entradas largas se proponen segmentos comunes con una oración compartida y una reserva de 1.024 tokens de salida por solicitud. Se registran fallos, costo por mil documentos y latencia.

[Registro de modelos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/protocol/models.csv) · [Instrucción v2](e1-09.md) · [Borrador anterior](https://github.com/jassan-bit/LLMtextual_2026/blob/main/protocol/prompt.md) · [Criterio de selección](validacion.md)
