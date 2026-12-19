# De hechos adversos escasos a una señal de presión direccional

**Decisión de desarrollo.** La nueva puntuación da variación diaria y aporta una columna linealmente independiente en calibración. Su ventaja frente a TF-IDF sigue siendo incierta en la lectura contextual principal. Se detiene aquí el piloto textual. No se abrieron resultados de la reserva ni se estimó el VaR.

![Discriminación textual y comparación pareada](../results/var_btc_cpu/m2_2025/presion/direccion.svg)

## Cambio de pregunta

La [auditoría anterior](viabilidad_adversa.md) encontró solo dos días de activación automática en 2024 para tres columnas adversas. Se conserva ese detector como registro de hechos graves. El nuevo constructo mide cuán cerca está el lenguaje de un titular de descripciones de presión bajista o alcista sobre Bitcoin. Puede puntuar un titular sin otro texto del mismo día. Una puntuación positiva no garantiza pérdida, deterioro confirmado ni capacidad predictiva. Se abandona la interacción con novedad en este diagnóstico.

El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion/protocolo.md) y las [listas de palabras](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion/diseno.py) se fijaron antes de revisar la muestra y calcular las puntuaciones. El corpus y los resultados de investigaciones anteriores ya se conocían. Es una aproximación de supervisión débil sin usar retornos como etiquetas.

## Construcción

Se reutilizaron 9.908 vectores de 1.536 dimensiones. Solo los 2.077 titulares del bloque objetivo 2024 determinaron el vocabulario TF-IDF, los ajustes y las direcciones. Se identificaron 282 titulares de referencia bajista y 514 alcista por presencia de una sola polaridad en el primer vocabulario. Se concedió el mismo peso a NewsBTC y Yahoo para evitar que el mayor volumen de una fuente determinase el contraste. Bitcoin.com no aportó anclas en ese bloque.

En Qwen y TF-IDF se descontaron mediante regresión el intercepto y los siete indicadores de [formato](formato_editorial.md) y se normalizó cada residuo. En cada espacio se calculó una dirección unitaria a partir del promedio de las diferencias entre los centroides bajista y alcista de cada medio elegible. La proyección de cada residuo unitario sobre esa dirección es un coseno entre −1 y 1. La señal diaria es la media simple de las proyecciones y queda ausente cuando no hay titulares. No se descartan días por falta de una segunda clase. El algoritmo asigna valores también a textos sin dirección clara. Esos valores no son probabilidades ni etiquetas de hechos adversos.

## Contrastes de contenido con palabras distintas

Los titulares evaluados no contienen términos de las listas de entrenamiento. El contraste léxico asigna una de dos polaridades mediante una segunda lista. Es una referencia aproximada, sensible a negaciones y ambigüedad. El AUC mide con qué frecuencia el titular bajista recibe mayor puntuación que el alcista, con medio punto para empates.

| Referencia | Titulares | AUC Qwen | AUC TF-IDF | Diferencia e intervalo descriptivo del 95 % |
|---|---:|---:|---:|---:|
| Segundo vocabulario | 1.146 | 0,795 | 0,666 | +0,129 [0,093 a 0,164] |
| Lectura contextual principal | 71 | 0,831 | 0,726 | +0,105 [−0,029 a 0,232] |
| Subgrupo de lenguaje prospectivo | 23 | 0,838 | 0,631 | +0,208 [0,036 a 0,402] |
| Lectura sin coincidencias en ninguno de los dos vocabularios | 12 | 0,852 | 0,778 | +0,074 [−0,182 a 0,371] |

La muestra de lectura incluyó 26 titulares de cada combinación disponible de medio y año, 130 en total. El asistente los leyó sin puntuaciones visibles y distinguió 37 bajistas, 34 alcistas y 59 sin dirección inequívoca. El AUC principal se refiere únicamente a 71 titulares en 66 fechas. La lectura es interna y el muestreo está enriquecido por términos del segundo vocabulario. No proporciona una estimación de la prevalencia ni sustituye una referencia independiente. Los subgrupos se solapan. Se hicieron 5.000 remuestreos pareados por fecha, sin corrección por comparaciones secundarias ni por dependencia entre días. El subgrupo de 10 titulares bajistas y 13 alcistas sobre el futuro evalúa el texto, no el acierto de esas predicciones.

En la referencia léxica Qwen alcanzó 0,798 en 2025 y 0,781 en 2026. La lectura interna dio 0,881 y 0,778. En una sensibilidad posterior con solo centrado, el AUC contextual de Qwen fue 0,733 y el de TF-IDF 0,717. No cabe atribuir toda la diferencia observada exclusivamente al modelo de lenguaje.

## Viabilidad y sensibilidad editorial

| Bloque | Días con texto | Rango base y ampliado | Correlación diaria con TF-IDF | R² con cuotas de medios |
|---|---:|---:|---:|---:|
| 2024 | 250 | 4 a 5 | 0,764 | 0,12 % |
| 2025 | 364 | 4 a 5 | 0,712 | 5,46 % |
| Enero a agosto de 2026 | 242 | 4 a 5 | 0,662 | 3,87 % |
| Aplicación conjunta | 606 | 4 a 5 | 0,720 | 12,14 % |

La matriz base tiene intercepto, logaritmo de uno más el volumen, densidad del diccionario y señal TF-IDF. Al añadir Qwen el rango aumenta en una unidad. Este control es textual y no certifica la identificación del modelo financiero completo. Ambas especificaciones tienen menos columnas adversas que la propuesta previa. Las 606 fechas activas de las 608 de aplicación tienen puntuaciones distintas. Una señal densa puede contener ruido. Tras descontar controles de la base y cuotas queda un 44,26 % de variación de Qwen. En aplicación, el formato explica linealmente el 1,51 % de la variación de las puntuaciones individuales de Qwen.

Al retirar del promedio de aplicación cada medio, en días afectados con otro medio presente, la concordancia de Lin fue 0,820 al retirar Bitcoin.com, 0,614 al retirar NewsBTC y 0,864 al retirar Yahoo. La dependencia de NewsBTC continúa siendo una limitación.

## Qué queda pendiente

El criterio previo exigía una diferencia favorable con límite inferior positivo en la lectura contextual principal. No se cumplió. El paso razonable es validar la definición sobre titulares distintos, con referencia independiente de las listas y de las puntuaciones, incluyendo negaciones, preguntas y movimientos ya realizados. Mantener separada la descripción de mercado del lenguaje prospectivo. No cambiar los umbrales por los resultados de un subgrupo.

Se verificaron los AUC generales mediante comparación directa de pares, una segunda solución del ajuste de formato y construcción manual del IDF. Se mantuvieron intactos los [resultados económicos](novedad_balance.md) y la [reserva candidata](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/adversa/reserva.md). La ventana futura requiere cierre previo del diseño.

[Datos agregados y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/presion/) · [AUC y remuestreo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion/discriminacion.csv) · [Retiros](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion/retiros.csv)
