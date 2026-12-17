# 3E.4 · Cobertura y admisibilidad de acontecimientos

**17 de diciembre de 2026 · Fase abierta · NO-GO para muestreo y evaluación.** De 415 registros de inventario, 14 acontecimientos superaron la revisión aplicada hasta la fecha. Todos proceden del DOJ. La revisión asistida por IA sigue sujeta a la conciliación histórica conservadora. Ningún registro ha sido sorteado, anotado o evaluado por los modelos en esta ampliación.

## Del índice a la revisión

Se verificó la base 52147e9. El [plan](../protocol/phase3e4/PLAN.md) se publicó en 3b4ed00 antes del procesamiento. Se fijaron 41 URL de cinco archivos con huella de lista 9d38260b80ad4bbaf3e74683783cc8c4b9469f7490b6d8d3db5af27b1f98cecd. Las 41 páginas se recuperaron. Pasaron 18 publicaciones periódicas. Doce no contenían una mención independiente, cinco eran breves y seis informes tabulares quedaron pendientes por el filtro de idioma. Un par idéntico de avisos breves entre rondas ya quedaba fuera por longitud. Ningún aviso operativo nuevo pasó. Las tablas extensas pueden requerir un extractor específico. La fecha en la URL se utilizó solo para ordenar la recuperación.

| Estado | Anterior | Actual |
|---|---:|---:|
| Inventario por índice | 397 | 415 |
| Pendientes | 368 | 279 |
| Cuarentena preventiva dentro del inventario | 29 | 77 |
| Descartes de relevancia en esta auditoría | 0 | 45 |
| Familias admitidas al marco abierto | 0 | 14 |
| Editores | 17 | 17 |
| HHI | 0,1993 | 0,1856 |
| Entropía natural | 2,1997 | 2,2477 |
| Entropía normalizada | 0,7764 | 0,7933 |
| Efectivos de Simpson y Shannon | 5,02 y 9,02 | 5,39 y 9,47 |

Se verificaron las huellas de los 415 textos y sus fuentes de captura. La revisión de 25 comunicados de un subconjunto de expedientes cotejó fecha, organismo, datos de la API y cuerpo normalizado en la publicación oficial. Se distinguieron coincidencias de vocabulario jurídico, lugares y personal institucional de las relaciones entre actores y hechos. Se aplicaron las [condiciones del DOJ](https://www.justice.gov/legalpolicies) al texto institucional, excluyendo adjuntos y componentes de terceros. La selección de expedientes a revisar fue deliberada y favorece los casos con procedencia clara. Las 14 admisiones abarcan nueve años de publicación. No representan una muestra aleatoria ni una certificación externa. El alcance de la independencia es el historial experimental accesible. La cobertura de versiones históricas no es exhaustiva y la exposición en preentrenamiento es desconocida.

Los 29 registros previamente en cuarentena permanecen en ese estado. Se apartaron otros 48, incluidos 36 por similitud entre rondas, diez por conexiones de actor o episodio y dos por actualización editorial. Las alertas no demuestran duplicación. El grafo presenta 16 vértices de articulación entre los registros del inventario, en 14 grupos de revisión. Se descartaron 23 avisos por una mención limitada al nombre de firma, dominio o producto y 22 anuncios por una mención limitada al perfil institucional. Se conservan los descartes anteriores fuera de este denominador.

## Diagnóstico temático

![Cobertura y capacidad](../results/phase3e4/screening.svg)

| Término | ±15 | Oración | ±40 | Fuentes a ±40 | HHI a ±40 |
|---|---:|---:|---:|---:|---:|
| Mercado |151|143|173|14|0,100|
| Crédito |37|48|55|9|0,145|
| Liquidez |31|37|52|11|0,186|
| Regulación |116|144|198|11|0,395|
| Incertidumbre |9|74|72|10|0,173|

Se usaron los diccionarios exploratorios de 3E.3. Las oraciones se separaron por puntuación y espacio. Las tablas, las abreviaturas y los avisos legales introducen ruido. Se observaron 96 coincidencias de continuidad o recuperación a ±40 palabras. Ninguna equivale por sí sola a normalidad. Hubo 140 documentos con vocabulario de varias dimensiones y 33 con términos de mercado y liquidez. La columna de incertidumbre es especialmente sensible al contexto. Los conteos por fuente y año están en [coverage.csv](../results/phase3e4/coverage.csv). El archivo [overlap.csv](../results/phase3e4/overlap.csv) recoge conteos y Jaccard. Los índices sin observaciones quedan sin estimar. H normalizada requiere al menos dos categorías.

**Búsqueda dirigida separada.** Se cotejó la fecha en las 13 publicaciones de Kaiko. Once contienen vocabulario de liquidez a ±40 palabras en el fragmento del artículo. Las nueve coincidencias anteriores correspondían a la misma línea, otra unidad. En [15 pistas adicionales](../results/phase3e4/discovery.json) hubo tres fallos, una publicación fuera del periodo, una URL previa y diez pistas recuperadas para revisión. Cuatro comunicaciones de Mt. Gox documentan una misma secuencia de restitución. Las referencias bibliográficas o extractos no prueban que existan textos íntegros autorizados para traducción y evaluación. No se incorporaron al marco representativo.

## Independencia y capacidad

La elegibilidad exige que los once criterios de procedencia, integridad, fecha, idioma, uso, nexo, duplicación, separación, exposición, compatibilidad temporal y versión estén verificados. Una condición desconocida impide admitir y se conserva separada del incumplimiento. La agrupación de sensibilidad por actor previo o emisor y año produjo 163 grupos iniciales. Al apartar exclusiones y cuarentenas y volver a elegir la primera fecha con desempate por huella quedaron 121 grupos, 14 admitidos y 107 con expedientes pendientes. Los grupos que contienen a la vez filas pendientes y en cuarentena requieren revisión conjunta. No se trataron como episodios independientes para la inferencia.

De los 121 grupos, 74 corresponden al DOJ. Al suponer que todos calificaran, los límites por editor del 15, 20, 25, 30 y 40 % permitirían 62, 67, 72, 77 y 87 plazas. Sin filtros de elegibilidad se habrían calculado 87, 92, 97, 102 y 112. Esta diferencia impide usar la capacidad bruta para justificar un sorteo. Son escenarios de sensibilidad. El déficit comprobado para 100 es de 86. Una selección limitada a los organismos iniciales dispondría de 82 grupos abiertos como máximo bajo esa agrupación. La modalidad bilingüe de uso íntegro requiere además aclarar las condiciones de los editores privados o ampliar series con permisos compatibles.

La selección propuesta sigue siendo proporcional por fuente y periodo dentro del marco final, una publicación por familia. Un sorteo simple usaría probabilidad 100/N. Bajo estratificación sin reemplazo se usarían n_h/N_h y pesos inversos. Un diseño no proporcional o con límites requiere recalcular esas probabilidades. Mantener varios documentos del mismo episodio exige tratar el conglomerado como unidad de remuestreo. El tamaño efectivo por ponderación sería el cuadrado de la suma de los pesos dividido entre la suma de sus cuadrados. El efecto de diseño y la potencia empírica quedan pendientes de muestra y referencias.

## Planificación sin inferencia

Se simularon longitudes 10 000 veces, semilla 1701, con reemplazo sobre los 121 grupos abiertos y, por separado, 31 fragmentos previos para el escenario dirigido. Se aplicaron el tokenizador local B1, 3 200 tokens de entrada, seis llamadas por ventana, 160 palabras por minuto, diez minutos adicionales por formulario y 40 % de relectura. Se mantuvieron los tiempos históricos, margen del 25 %, 900 segundos de inicio, factor L4 de 2,5 y tarifas supuestas de 2,73 y 9,59 unidades por hora. Los fragmentos pueden subestimar la longitud. Se excluyó la adjudicación.

| Escenario | Formularios | Horas humanas | Llamadas medias | Percentiles 5–95 | L4 | A100 |
|---|---:|---:|---:|---:|---:|---:|
| Principal |140|38,28|779|714–852|88,71|126,45|
| Máximo conjunto |210|58,24|1 176|1 098–1 260|133,48|189,35|

El segundo escenario suma cargas exclusivamente para planificación. Los análisis permanecen separados. No se consumieron unidades. No se ejecutó ninguna de las seis configuraciones ni los diez candidatos.

## Reproducción

Desde la raíz, ejecutar `sha256sum -c phase3e4/SHA256SUMS`. La figura se reconstruye con `python phase3e4/figure.py` usando las tablas originales. El resumen estadístico se genera con `python phase3e4/summary.py LEDGER MATRIX` sobre insumos privados autorizados. La reproducción pública no contiene los textos ni los vínculos de exposición. La siguiente prioridad es resolver permisos y dependencia en series de negociación, depósitos, retiros y pagos. La muestra y los formularios siguen cerrados.
