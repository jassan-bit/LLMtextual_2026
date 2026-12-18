# Sensibilidad de Qwen a las etiquetas y al contexto

**18 de diciembre de 2026 · BTC · Qwen2.5-1.5B-Instruct · CPU**

La presentación de las opciones altera la decisión binaria. Al conservar la afirmación en segundo lugar y cambiar su letra de B a A, las respuestas afirmativas bajaron de 69 a 0 sobre las mismas 80 posiciones. El resultado apunta a una preferencia por B y una sensibilidad adicional al orden. No demuestra una preferencia general por afirmar.

[Código y agregados](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_preparacion/contextual/diagnostico)

## Prueba de letra y posición

Se reutilizaron las 80 parejas de logits del [piloto](piloto_contextual_m2.md) y se calcularon otras 240 cambiando exclusivamente la línea de opciones. Cada titular aporta cinco dimensiones dependientes. El margen firmado es el logit de evidencia suficiente menos el de insuficiente. La regla original cuenta como afirmativo un margen mayor o igual a cero. Los empates están incluidos en las cifras.

| Letra afirmativa | Posición afirmativa | Principal | Contraste | Total | Empates | Margen medio |
|---|---|---:|---:|---:|---:|---:|
| B original | Segunda | 52/60 | 17/20 | 69/80 | 3 | 0,784 |
| A | Segunda | 0/60 | 0/20 | 0/80 | 0 | −3,481 |
| A | Primera | 0/60 | 0/20 | 0/80 | 0 | −5,097 |
| B | Primera | 8/60 | 6/20 | 14/80 | 4 | −0,655 |

De 80 posiciones, 72 cambiaron de decisión al menos una vez. En 70 hubo márgenes estrictamente positivos y negativos según el formato. Ocho fueron siempre negativas y ninguna fue siempre afirmativa. La mitad de la diferencia entre los márgenes medios con B y A afirmativas fue 2,177 logits. El contraste análogo entre segunda y primera posición fue 0,764. Son descriptivos de este panel. Promediar los cuatro márgenes por posición dejó 0/80 afirmativas al mismo umbral, por lo que tampoco se adopta como corrección.

## Qué distingue el modelo en ocho titulares nuevos

Se reconstruyeron 2.077 titulares elegibles del periodo de entrenamiento. Se excluyeron los 16 del piloto y se seleccionaron intencionalmente dos casos por situación, de ocho fechas distintas entre abril y agosto de 2024. La selección se fijó antes de puntuar. Se exigió indexación el día editorial UTC, con más de 30 minutos hasta el cierre, deduplicación y exclusión de inversiones horarias conocidas. No se utilizaron retornos futuros ni resultados de VaR para seleccionar textos.

El control direccional pidió el último movimiento efectivo del precio de BTC. Cada categoría ocupó cada letra de A a D una vez. Las dos recuperaciones se codificaron como subidas tras una caída. La tarea no distingue una recuperación de cualquier otra subida. La caída tampoco equivale por sí sola a un deterioro de todas las dimensiones. Las referencias son lecturas auxiliares previas del asistente, sin adjudicación humana.

| Lectura prevista | Coincidencias entre cuatro órdenes por titular | Titulares que coinciden en los cuatro | P3 original afirma evidencia de mercado |
|---|---:|---:|---:|
| Caída | 5/8 | 0/2 | 2/2 |
| Recuperación | 6/8 | 0/2 | 2/2 |
| Estabilidad explícita | 1/8 | 0/2 | 2/2 |
| Sin movimiento informado | 8/8 | 2/2 | 1/2 |

La primera asignación dio 7/8 coincidencias. Las otras dieron 4/8, 6/8 y 3/8. Hubo 20/32 coincidencias en total sobre ocho noticias. Tres titulares conservaron su clase en todos los órdenes. Dos coincidieron siempre con la lectura prevista y uno de estabilidad quedó siempre indeterminado. En el otro caso de estabilidad solo coincidió el primer orden.

La ausencia de movimiento realizado permite evaluar la respuesta indeterminada. Para revisar la ausencia de evidencia financiera se inspeccionaron aparte los dos controles sobre asistencia a una conferencia. Ninguno expresaba profundidad de mercado, capacidad de pago o restricciones de retiro. P3 marcó liquidez en ambos y regulación en uno. Es una discrepancia concreta con la rúbrica bajo la lectura auxiliar. No permite estimar una tasa poblacional de falsos positivos.

## Qué aporta la extracción generativa

Con una sola oración, el extractor puede citar S001 o devolver una lista vacía por dimensión. Se comparó el texto exacto enviado a P3 tras la extracción con el que resulta de conservar el titular íntegro y enviar la lista vacía directamente. Se reutilizó una sola evaluación cuando ambos textos eran idénticos. Es una comprobación de equivalencia de entradas, sin dos ejecuciones independientes.

En los ocho casos nuevos, las 40 entradas coincidieron y hubo 29 decisiones positivas. Junto con el piloto previo suman 120 listas vacías en 24 titulares. En los ocho nuevos, la etapa de extracción ocupó 50,22 segundos de CPU medidos en tiempo de pared con procesos concurrentes. No se extrapola ese coste a GPU. La equivalencia se limita a estos casos. Forzar S001 es una intervención distinta que ya cambió seis decisiones en el [piloto previo](piloto_contextual_m2.md).

## Decisión para el componente textual de VaR

Mantener P3 congelado para comparación. En titulares de una sola oración, priorizar el paso directo con el texto íntegro y sin cita duplicada. Conservar la extracción para evaluación aparte en documentos de varias oraciones. Antes de procesar el panel completo, exigir que la señal de mercado sea estable ante la permutación de etiquetas y separe estabilidad explícita de falta de información en otros titulares de entrenamiento. Promediar márgenes o mover el umbral sobre estos casos sería exploratorio.

El diagnóstico no mide la pérdida cuantílica. La contribución incremental al VaR diario de BTC al 95 % y 99 % requiere comparar M2 y M1 fuera de muestra con las mismas fechas, controles y reglas de disponibilidad.
