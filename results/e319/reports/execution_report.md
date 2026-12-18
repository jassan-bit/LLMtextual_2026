# E3.19 · Comparación pareada del extractor

**Comparación pareada del extractor.** El cambio redujo los falsos positivos de 12 a 11 y los verdaderos positivos de 9 a 7. La exactitud bajó del 52 % al 48 %. Se conserva el extractor original como referencia. El resultado corresponde a los mismos cinco documentos y no estima generalización.

## Resultado del criterio fijado antes de ejecutar

El [registro previo](https://github.com/jassan-bit/LLMtextual_2026/commit/c22a9da71fb852ae3f9c443c15d46a3c805bf517) exigía menos de 12 falsos positivos y conservar los 9 verdaderos positivos. Solo se cumplió la primera condición. Los errores totales pasaron de 12 a 13. Se mantuvieron Qwen2.5-1.5B-Instruct, la revisión de pesos, BF16, A100, el panel, P3 y la decisión positiva con margen B − A ≥ 0. El cambio experimental fue la instrucción de extracción con exclusiones y casos límite.

| Métrica | Original | Corregido |
| --- | ---: | ---: |
| Verdaderos positivos | 9 | 7 |
| Verdaderos negativos | 4 | 5 |
| Falsos positivos | 12 | 11 |
| Falsos negativos | 0 | 2 |
| Precisión | 42,86 % | 38,89 % |
| Exactitud | 52 % | 48 % |
| Sensibilidad | 100 % | 77,78 % |
| Especificidad | 25 % | 31,25 % |
| Exactitud balanceada | 62,50 % | 54,51 % |
| F1 | 0,6000 | 0,5185 |
| MCC | 0,3273 | 0,0965 |
| ROC-AUC | 0,7083 | 0,6181 |
| Área PR trapezoidal | 0,6257 | 0,5420 |
| Precisión promedio (AP) | 0,6318 | 0,5545 |

Cambiaron 5 de 25 decisiones. Dos de los 12 falsos positivos pasaron a verdaderos negativos, 10 persistieron y uno de los cuatro verdaderos negativos pasó a falso positivo. Dos de los nueve verdaderos positivos pasaron a falsos negativos. El [comparador](../../../scripts/e319_compare.py) confirmó la identidad del texto en las dos ejecuciones y comprobó que P3 solo cambió cuando cambió el conjunto de citas. Las nueve posiciones con igual entrada conservaron su margen exacto.

### Qué ocurrió con la evidencia

- Cambiaron los identificadores seleccionados en 16 posiciones. Las posiciones con cita bajaron de 16 a 8, aunque el total de citas subió de 16 a 30. Una sola posición concentró 23 de las 30. No se verificó que esa concentración causara los errores.
- La cobertura con cita de las nueve posiciones positivas humanas cayó de 6 a 4. La coincidencia de al menos una oración con la referencia pasó de 1 a 0. No se presume que la referencia sea la única justificación posible.
- Entre las 16 ausencias humanas, las posiciones con cita bajaron de 10 a 4. Los falsos positivos con cita bajaron de 9 a 4, pero los falsos positivos sin cita aumentaron de 3 a 7. P3 seguía recibiendo el texto completo. La clasificación y la presencia de cita son medidas diferentes.

Se completaron 5 extracciones y 25 decisiones, 252 evaluaciones del modelo, 31.807 tokens de entrada y 227 generados. Pasaron los controles de 6, 18 y 30 solicitudes. La comparación en CPU autenticó ambas cadenas de 60 eventos y la referencia D1. Un conflicto de nombre en el lector de las dos cadenas se corrigió y verificó con tres casos sintéticos antes de la lectura final, sin repetir inferencias. No se ajustaron umbrales ni se entrenaron modelos.

## Piloto original del 18 de diciembre de 2026

Qwen2.5-1.5B-Instruct completó 5 extracciones y 25 decisiones binarias con P3. La auditoría en CPU confirmó los 25 pares de logits. Hubo 21 decisiones positivas y 4 negativas. Seis positivas carecían de cita del extractor. P3 también recibió el texto completo. La comparación con la referencia humana confirmó 9 verdaderos positivos, 4 verdaderos negativos, 12 falsos positivos y 0 falsos negativos. La precisión fue del 42,86 % y la exactitud del 52 %. El piloto de cinco documentos es descriptivo.

| Citas del extractor | Presencia | Ausencia | Total |
| --- | ---: | ---: | ---: |
| Con cita | 15 | 1 | 16 |
| Sin cita | 6 | 3 | 9 |
| Total | 21 | 4 | 25 |

## Comparación con las calificaciones humanas definitivas

La verificación de D1-R1-ADJ-v1 confirmó 50 documentos, 250 decisiones y 54 revisiones. El [evaluador](../../../scripts/e319_compare.py) emparejó por documento y dimensión las 25 posiciones del piloto con las decisiones definitivas. NE indica ausencia y los grados explícitos de 0 a 3 indican presencia. Se conservaron las seis decisiones remitidas a revisión y el umbral original de 0,5 con empate positivo. Las métricas corresponden a las decisiones binarias brutas.

| Referencia humana | Qwen presencia | Qwen ausencia | Total |
| --- | ---: | ---: | ---: |
| Presencia | 9 | 0 | 9 |
| Ausencia | 12 | 4 | 16 |
| Total | 21 | 4 | 25 |

| Indicador | Qwen P3 | Presencia de cita como diagnóstico del extractor |
| --- | ---: | ---: |
| Exactitud | 52 % | 48 % |
| Precisión | 42,86 % | 37,50 % |
| Sensibilidad | 100 % | 66,67 % |
| Especificidad | 25 % | 37,50 % |
| Exactitud balanceada | 62,50 % | 52,08 % |
| F1 | 0,6000 | 0,4800 |
| MCC | 0,3273 | 0,0417 |

El margen B − A obtuvo ROC-AUC de 0,7083, área PR trapezoidal de 0,6257 y precisión promedio (AP) de 0,6318. La prevalencia observada fue 9/25 (36 %). El ROC-AUC equivale a 102 de 144 comparaciones favorables entre positivos y negativos, contando medio punto por empate. Las posiciones de cada documento comparten contexto. Estas cifras no establecen calibración, mejora frente al modelo histórico ni generalización.

### Origen de los errores

Qwen marcó presencia en el 84 % de las posiciones. Detectó las nueve positivas, pero clasificó como positivas 12 de las 16 ausencias. La predicción constante de ausencia habría acertado 16/25 (64 %) y omitido las nueve positivas. El problema observado es la baja especificidad.

- De las 15 decisiones positivas con cita, 6 fueron verdaderas y 9 falsas. De las 6 positivas sin cita, 3 fueron verdaderas y 3 falsas. P3 tuvo acceso al texto completo.
- El extractor devolvió citas en 6 de las 9 posiciones humanas positivas y en 10 de las 16 negativas. Solo 1 de las 9 positivas compartió al menos un identificador de oración con la referencia. Otra oración podría aportar evidencia equivalente. Hace falta revisar el contenido para determinarlo.
- Si se hubieran rechazado las seis positivas sin cita, quedarían 6 VP, 7 VN, 9 FP y 3 FN. La exactitud seguiría en 52 % y el F1 bajaría a 0,50. El único empate fue un falso positivo. Cambiar solo ese desempate dejaría otros 11 falsos positivos. Estos cálculos retrospectivos no modifican el protocolo.

La revisión prioritaria es comprobar el vínculo económico de las citas en los nueve falsos positivos con cita. Después conviene revisar los tres aciertos sin cita para localizar omisiones del extractor. El umbral permanece congelado. No se seleccionó otro corte con estos cinco documentos.

## Cuarto intento y auditoría

Se usó el [Colab existente](https://github.com/jassan-bit/LLMtextual_2026/blob/9134b88e491393e6075729c4c2638f642eb23596/colab/E2_GENERALIZATION.ipynb) con autorización temporal para una ejecución, sin cambiar el umbral, los pesos, los cinco documentos ni el límite de generación. En A100 de 40 GB y BF16 se completaron las 30 solicitudes lógicas sin reintentos y se verificaron las etapas 6, 18 y 30. Hubo 174 evaluaciones del modelo, 149 tokens generados por las cinco extracciones (17 a 33 por documento) y 25 evaluaciones directas de la distribución del token siguiente. La entrada sumó 30.143 tokens, 852 más que los 5.161 + 24.130 de la base sin citas.

Se releyeron 60 eventos cifrados en CPU desde el último commit privado. Se verificaron secuencia, autenticación, huella final, cinco documentos distintos, orden M/C/L/R/U, un paso por clasificación y etiquetas A y B (32 y 33). En los 25 casos, la diferencia de logits B menos A reprodujo el margen y la sigmoide reprodujo q con error absoluto inferior a 10⁻¹². La regla q ≥ 0,5 asignó el único empate a presencia.

| Magnitud | Media | Mediana |
| --- | ---: | ---: |
| Margen | 0,935 | 1,25 |
| q condicional entre A y B | 0,691758 | 0,777300 |
| Masa conjunta de A y B | 0,978691 | 0,989101 |

Hubo 18 márgenes distintos y dos posiciones en el intervalo cerrado de q entre 0,4 y 0,6. La comparación humana posterior utilizó los márgenes originales.

## Historial de intentos anteriores

18 de diciembre de 2026. Escenario F del protocolo. Se ejecutó una única solicitud de extracción y se detuvo la sesión antes de la primera clasificación binaria. Cero reintentos. No se modificaron P3, el extractor, las etiquetas ni la selección. Los datos individuales y el texto original de la respuesta permanecen fuera del repositorio público.

## Preparación y ejecución

El verificador local del investigador confirmó el cierre de 250 decisiones y 54 revisiones, y la disponibilidad de las 25 posiciones seleccionadas. No transfirió las notas a Colab. Se validaron cinco familias, cinco fuentes, 101 oraciones y los prefijos base en CPU y A100. La versión nativa preinstalada no reprodujo los prefijos congelados. Se usaron Transformers 4.57.3 y tokenizers 0.22.2 aislados. Las entradas base sumaron 5.456 tokens del extractor y 24.130 de las preguntas con evidencia vacía. Esas 25 preguntas no se enviaron.

[Revisión ejecutada del notebook E2](https://github.com/jassan-bit/LLMtextual_2026/blob/7bde78a0bce7864a5a2535acce36a23fa74dde45/colab/E2_GENERALIZATION.ipynb). Modelo Qwen2.5-1.5B-Instruct, revisión 989aa7980e4cf806f80c7fef2b1adb7bc71aa306, pesos verificados por SHA-256, BF16, atención SDPA, semilla 1701, lote uno y generación codiciosa. NVIDIA A100-SXM4-40GB.

|Medida|Resultado|
|---|---:|
|Documentos iniciados / previstos|1 / 5|
|Extracciones generadas / válidas|1 / 0|
|Tokens reales de entrada / salida, incluido EOS|706 / 41|
|Pasadas forward observadas de generación|41|
|Decisiones binarias / pares de logits|0 / 0|
|Cobertura de clasificación|0 / 25|
|Comparaciones con humanos o B2|0|
|Reintentos|0|

## Diagnóstico sobre el registro recuperado

El lector estricto rechazó el primer carácter porque el objeto venía envuelto en un bloque Markdown. Se comprobó una copia en memoria sin delimitadores, exclusivamente para diagnóstico en CPU. El objeto interior contenía las cinco claves y cinco listas. Un elemento era una cadena donde el contrato exigía un objeto estructurado. La cadena no coincidió con un identificador válido ni con una oración completa del documento. Quitar los delimitadores por sí solo no resuelve el fallo. El límite de 1.536 tokens no se alcanzó.

La validación impidió que una respuesta defectuosa se convirtiera en ausencia de evidencia. No se calcularon precisión, exactitud, errores de clase, AUROC ni calibración. No hay evidencia para atribuir el problema a los logits, al umbral o a la generalización. El fallo técnico ocurrió antes de medirlos.

## Decisión

La corrección prioritaria propuesta es restringir únicamente la generación del extractor al esquema congelado y a identificadores del documento. La clasificación binaria debe seguir leyendo logits originales sin restricciones. Esta intervención modificaría el procedimiento de generación y requiere aprobación antes de otra ejecución. No se reanuda el piloto ni se reutiliza el registro fallido como una extracción válida.

## Corrección posterior a la parada · Solo CPU

El resultado anterior permanece sin cambios. Se implementó la restricción de la etapa de extracción en el [trabajador existente](../src/pilot19.py). Se reutiliza la búsqueda codiciosa por bytes del proyecto. La restricción admite JSON compacto en orden M, C, L, R, U. Cada lista puede estar vacía o contener objetos con nueve campos. Los identificadores deben corresponder a oraciones no vacías del documento, sin repeticiones y en orden numérico dentro de cada objeto. Se restringen modalidad y polaridad, y se acotan las cadenas a 300 caracteres Unicode. Se exige fin de secuencia después del cierre. Se conserva la validación estricta posterior, sin reparar ni reinterpretar la extracción histórica.

Se aprobaron 25 pruebas, incluidas las dos regresiones de formato, los casos de identificadores incorrectos y el aislamiento de la llamada directa. Otras 100 comprobaciones de recorrido con el tokenizador oficial cubrieron las cinco dimensiones de los cinco textos. En cada posición se ensayaron cuatro respuestas artificiales, dos válidas y dos inválidas. Estas comprobaciones no realizaron inferencia.

La restricción controla el formato. Un objeto bien formado todavía puede carecer de sustento económico, y la generación puede agotar su límite. No se ha probado la nueva ruta con pesos reales. No se modificó la función que obtiene los logits A/B. El estado sigue siendo cero pares reales y cero estimaciones de mejora. El intento previo queda cerrado.

## Ejecución autorizada con extractor restringido · 18 de diciembre de 2026

**Resultado técnico del segundo intento.** Se alcanzó el límite de 1.536 tokens de salida antes de obtener un JSON completo o emitir EOS. Hubo una solicitud real de extracción y ninguna clasificación. El control de parada impidió aceptar una respuesta parcial. Se cerró la A100 y se verificó desde otro proceso de CPU el inicio y el evento de parada mediante las huellas de sus commits, la cadena de hashes y las etiquetas de autenticación.

[Notebook base de la ejecución](https://github.com/jassan-bit/LLMtextual_2026/blob/58d1a8111df2994fede799546eef546cc99647ab/colab/E2_GENERALIZATION.ipynb) y [trabajador corregido](https://github.com/jassan-bit/LLMtextual_2026/blob/22b7083ab290897e501003d1f3e0b9e7089b398b/results/e319/src/pilot19.py). La sesión privada habilitó una única ejecución del código revisado con identidad distinta, conservando el intento anterior. Los parámetros de autorización se retiraron del entorno. Se usaron el mismo panel, revisión de pesos, extractor textual, P3, BF16, SDPA, semilla 1701, A100 de 40 GB y versiones aisladas de Transformers 4.57.3 y tokenizers 0.22.2. La gramática se aplicó solo a la extracción. El manifiesto y las 25 pruebas pasaron antes del lanzamiento.

|Indicador|Intento inicial|Intento corregido|
|---|---:|---:|
|Solicitudes de extracción|1|1|
|Tokens de entrada|706|706|
|Tokens generados|41|1.536|
|Pasadas forward de generación|41|1.536|
|Extracciones válidas|0|0|
|Pares de logits de clasificación|0|0|
|Reintentos automáticos|0|0|

### Qué cambió y qué sigue sin medirse

La salida guardada, recorrida byte a byte por el mismo analizador en CPU, era un prefijo permitido sin envoltura Markdown. Había 30 objetos cerrados y uno sin completar. Se llegó a la quinta dimensión dentro de una cadena. Ninguna cadena cerrada llegó al máximo de 300 caracteres y la mayor tenía 13. El volumen procede de la cantidad de objetos y de sus campos. Se contaron 30 citas de 11 identificadores distintos. No se repitió un mismo conjunto de identificadores dentro de la misma dimensión. Impedir solo duplicados dentro de una dimensión no habría evitado el corte.

Ninguno de los 30 objetos completos tenía simultáneamente valores no vacíos de activo, evento, canal y consecuencia. Son los cuatro campos que comprueba la función reason de E3.17 para una decisión positiva. Esto mide completitud de campos. No determina si existe evidencia humana ni si los objetos son falsos positivos. Tampoco permite saber qué habría contestado el clasificador.

La confirmación local de las 25 posiciones humanas no se usó para seleccionar ni filtrar resultados. No hay decisiones binarias emitidas. Precisión, exactitud, sensibilidad, falsos positivos y negativos de clasificación, AUROC, calibración y diferencias pareadas frente a B2 quedan sin estimar. Las dos ejecuciones conciernen al mismo documento y no son dos observaciones independientes.

### Única intervención propuesta, pendiente de autorización

Reducir la salida generada a cinco listas de identificadores válidos, ordenados y sin duplicados por dimensión. Resolver las citas literales por código y conservar el documento íntegro para la decisión independiente. Haría falta adaptar explícitamente el criterio de revisión que actualmente espera campos semánticos. Un identificador válido por sí solo no acredita un vínculo financiero. No convertir campos faltantes en ausencias.

Como diagnóstico de tamaño en CPU, se serializó cada documento con todos sus identificadores en las cinco listas, usando JSON compacto y el tokenizador oficial. Las representaciones canónicas midieron entre 287 y 862 tokens incluyendo una posición EOS. Con claves fijas, identificadores ASCII de cuatro caracteres y sin espacios, incluso el máximo de 34 oraciones ocupa 1.221 bytes más EOS. Este cálculo no es una nueva inferencia ni una medición de calidad. No se aplicó la propuesta al piloto y no se aumentó el límite.

## Extracción de identificadores · Comprobación en CPU

Después de los dos intentos detenidos se simplificó únicamente la generación del extractor. El código de [preparación de entradas](../src/panel19.py) y el [trabajador](../src/pilot19.py) exigen un objeto compacto de cinco listas en orden M, C, L, R, U. Solo se admiten identificadores de oraciones existentes, no vacías y ordenadas, sin repetir un identificador dentro de una dimensión. Se excluyen los títulos. Una oración puede ser relevante para varias dimensiones. El modelo no tiene que volver a producir el texto ni completar nueve campos por hallazgo.

Python valida la estructura por segunda vez y recupera el texto literal asociado a cada identificador. Cada consulta P3 recibe el documento íntegro y las citas de su propia dimensión. El prompt P3, los logits A/B sin máscara y el corte de 0,5 se mantienen. El formato de la entrada de evidencia cambió. El identificador por sí solo no acredita sustento económico.

**Decisión de implementación.** La respuesta binaria se conserva siempre que se obtenga una puntuación válida. Un positivo sin citas se marca por separado para revisión. No se cuenta como acierto operativo automático. Una lista vacía aún permite puntuar la dimensión y un identificador inválido detiene el proceso. La nueva marca no comprueba la suficiencia semántica de las citas ni reproduce el control histórico de cuatro campos.

### Verificación y límites

La gramática solo permite caracteres ASCII en JSON compacto. Para n oraciones con identificadores de cuatro caracteres, el máximo es 31 + 35n bytes si las cinco listas contienen todos los identificadores. Cada token ordinario admitido consume al menos un byte y EOS usa una posición adicional. Para 34 oraciones la cota es 1.222 tokens, por debajo de 1.536. El programa calcula la cota con los identificadores reales antes de cada extracción y se detiene si no cabe. Esta garantía cubre la longitud de una secuencia admisible, no el coste de ejecución, un fallo del motor o la precisión.

Se aprobaron 36 pruebas y 100 recorridos de respuestas sintéticas con el tokenizador oficial. En la prueba exhaustiva de inclusión se cotejaron literalmente 505 referencias (101 oraciones por cinco dimensiones). Las salidas canónicas completas midieron de 287 a 862 tokens con EOS. La mayor entrada de clasificación medida al insertar todas las citas fue de 3.119 tokens bajo el límite de 6.144. Las cinco entradas del extractor sumaron 5.161 tokens y las 25 preguntas P3 sumaron 24.130 sin citas o 45.290 al incluirlas todas. Son mediciones de tamaño, no decisiones de Qwen.

Se mantiene el tope acumulado de siete unidades, sin restablecerlo. No hubo GPU, generación, entrenamiento ni llamadas adicionales al modelo en esta comprobación. El piloto permanece cerrado. No se recalcularon métricas de calidad.

## Intento con identificadores de oraciones

La comprobación del panel cifrado y del tokenizador pasó con 5.161 tokens de entrada para las cinco extracciones y 24.130 para las preguntas sin citas. Qwen2.5-1.5B-Instruct se cargó en una A100 de 40 GB. Al volver a verificar la custodia privada, la consulta de metadatos devolvió un estado HTTP distinto de 200. El registro solo conservó la excepción y su ubicación. No permite identificar el estado exacto ni la causa.

La parada ocurrió antes de llamar al modelo. Hubo cero extracciones, cero decisiones, cero pares de logits y cero reintentos. No se creó un registro de inicio para este intento. Queda sin evaluar el extractor simplificado. Tampoco se pueden estimar precisión, exactitud, falsos positivos, falsos negativos ni discriminación.

Después del cierre se hicieron tres consultas de metadatos en CPU desde el mismo Colab, con pausas de 3 y 35 segundos. Las tres devolvieron HTTP 200 y verificaron identidad, privacidad y permiso de escritura declarado. No se probó ninguna escritura. El fallo no se reprodujo. El cuaderno ahora informa el estado HTTP inesperado y dos indicadores de límite de solicitudes. Se mantienen las comprobaciones y la parada inmediata. La instrumentación pasó siete casos simulados de GET y PUT. El lanzamiento sigue bloqueado.

## Revisión del selector de evidencia en CPU

El extractor del piloto recibía solo la inclusión de cada dimensión. P3 recibía además la exclusión. El [selector propuesto](../src/evidence_review.py) añade las exclusiones y los casos límite de la rúbrica al extractor. Pide localizar el sujeto, la exposición y la consecuencia específica, admitir estabilidad explícita y no elegir la primera oración por defecto. Señala las citas repetidas entre dimensiones para revisión, sin suprimirlas. Se conserva el formato de identificadores. Se probó por separado en la comparación descrita al inicio y no se adoptó.

En CPU se comprobaron las cinco entradas con el tokenizador oficial. Suman 6.436 tokens frente a 5.161 anteriormente. La mayor tiene 1.913 de 6.144 permitidos. Las 25 preguntas P3 coinciden con las originales tanto con listas vacías como con todos los identificadores. Las 37 pruebas pasaron. Estas comprobaciones no miden el efecto predictivo del cambio.

### Discriminación y validación posterior

De las 144 comparaciones entre clases, 36 enfrentan los 9 verdaderos positivos con los 4 verdaderos negativos. Todas favorecen al positivo por construcción. Al considerar solo las 21 decisiones de presencia, quedan 66 puntos de concordancia sobre 108 comparaciones entre los 9 aciertos y los 12 falsos positivos (61,11 %, medio punto por empate). Esta medida condicionada al corte es exploratoria. El único empate en el corte fue falso positivo. Exigir margen estrictamente positivo eliminaría ese error y dejaría 11 falsos positivos en la muestra.

Antes de validar un corte se debe fijar el extractor y separar familias de documentos independientes para calibración y prueba. Excluir los cinco documentos y sus duplicados o familias relacionadas. Verificar ambas clases en cada partición y la cobertura por dimensión. Acordar el coste de FP y FN o el mínimo de sensibilidad antes de elegir el umbral solo en calibración. Congelar el corte y evaluarlo una vez en prueba, frente a 0,5 con el mismo extractor. Comparar también extractores a 0,5 para aislar su efecto. Reportar cambios pareados de FP, FN, precisión y exactitud e incertidumbre por familia. No se dispone aún de puntuaciones independientes para esa validación.

## Auditoría agregada de las citas y los márgenes

Se recuperaron las 25 puntuaciones originales y se volvió a verificar la referencia adjudicada. Antes del cruce, se agruparon las 101 oraciones por secciones temáticas. Las categorías describen el contexto de la cita. Una sección puede incluir un encabezado, una descripción o una medida de mitigación. El análisis no identifica la causa interna de una decisión ni sustituye una segunda adjudicación humana.

| Contexto de los nueve falsos positivos con cita | Casos | Qué debe verificar el selector |
| --- | ---: | --- |
| Vulnerabilidad técnica y su tratamiento | 4 | Qué capacidad, operación o exposición económica se ve afectada y en qué condiciones. |
| Página informativa | 2 | Si se describe una medida concreta aplicable al activo, más allá de la difusión de información. |
| Fecha | 1 | Qué hecho económico sustantivo está fechado. Una fecha aislada no lo establece. |
| Metadatos judiciales | 1 | Alcance y consecuencia para el activo. La identificación de un expediente es insuficiente por sí sola. |
| Criptomoneda y denuncia | 1 | La relación explícita entre la exposición y la dimensión evaluada. |

Se usaron 10 oraciones distintas para 16 posiciones con cita. En 8 posiciones se reutilizó una oración en varias dimensiones del mismo documento. Cinco de esas ocho fueron falsos positivos, frente a cuatro de las ocho restantes. Ninguna posición citó exclusivamente la primera oración. La reutilización merece revisión, pero prohibirla podría descartar evidencia válida. Los 3 falsos positivos sin cita se analizan aparte porque P3 también leyó el documento.

### Distribución del margen de presencia menos ausencia

| Grupo | n | Media | Mediana | m < 0 | m = 0 | 0 < m ≤ 1 | m > 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Presencia humana (todos VP) | 9 | 1,4444 | 1,375 | 0 | 0 | 4 | 5 |
| Ausencia humana | 16 | 0,6484 | 1,000 | 4 | 1 | 3 | 8 |
| De las ausencias, FP | 12 | 1,1875 | 1,250 | 0 | 1 | 3 | 8 |
| De las ausencias, VN | 4 | −0,9688 | −0,875 | 4 | 0 | 0 | 0 |

La diferencia entre las medianas de VP y FP es 0,125. Ocho de los doce FP tienen margen superior a 1. El error no se concentra en el empate. Como comprobación descriptiva, exigir m > 1 (q > 0,731 aproximadamente) habría dejado 5 VP, 8 VN, 8 FP y 4 FN. La exactitud se mantendría en 52 %, la precisión bajaría a 38,46 % y la sensibilidad a 55,56 %. No se recomienda adoptar ese corte. El piloto conserva m ≥ 0. Con cero FN iniciales solo es posible mantenerlos o aumentarlos en estas mismas posiciones.

La prioridad es comprobar el vínculo financiero específico por dimensión en la selección de citas. El resultado del selector propuesto y el umbral óptimo siguen sin validación independiente.
