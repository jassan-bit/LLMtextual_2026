# 3E.6 · Diversificación y potencia prospectiva

17 diciembre 2026 · **NO-GO para selección, anotación e inferencia.** Admisión al marco 57/100. Sin sorteo. Sin consumo GPU o Colab. Se mantienen v2, S y V4-B1/B2. [Plan anterior a la lectura](../protocol/phase3e6/PLAN.md) · [Tablas e imágenes](../results/phase3e6) · [Manifiesto](SHA256SUMS).

## Auditoría

La verificación de la base 0fbd52b cubrió 25 archivos públicos, 418 huellas de texto y los estados de las 37 admisiones. Cuatro ZIP locales pasaron CRC, y las huellas de cinco sobres coincidieron con sus recibos. El nuevo respaldo cifrado complementa los anteriores. No se probó la recuperación externa con clave privada.

| Indicador | 3E.4 | 3E.5 | 3E.6 |
|---|---:|---:|---:|
|Documentos|415|418|436|
|Editores|17|20|30|
|Admitidos|14|37|57|
|Ajenos al DOJ|0|4|5|
|Pendientes|279|256|195|
|En cuarentena|77|63|99|
|Excluidos|45|62|85|
|HHI del inventario|0,185623|0,182986|0,168410|
|Entropía en nats|2,247653|2,281990|2,449295|
|HHI de admisión|1|0,801315|0,835026|

![Flujo](../results/phase3e6/review.svg)

Los índices aportaron 66 referencias. Se consultaron páginas correspondientes a 31 entradas GOV.UK y una SEC, incluidas las dos páginas HTML de informes enlazadas desde sus fichas. En 34 referencias se conservaron solo metadatos. Los 18 textos con mención literal y longitud suficiente proceden del Reino Unido. Hay nueve discursos, cuatro comunicados, tres noticias y dos informes. Se conservaron en espera los dos informes sobre el mismo movimiento de mercado por solapamiento, integridad de tablas y posibles derechos de terceros. Las siete búsquedas dirigidas devolvieron 51 coincidencias y 44 URL distintas antes de verificar fechas, pertinencia y permisos. El buscador devolvió falsos positivos y fechas fuera de rango. Esta lista se excluye del muestreo.

De 256 pendientes, pasaron 19 a admisión, 27 a cuarentena y 16 a exclusión (14 secundarios en seis familias y dos exposiciones). Los 194 restantes siguen abiertos. Se conservaron las 63 cuarentenas previas, 43 de ellas con clases C o D. La revisión por fuente no resuelve cada episodio. De 18 nuevos textos pasó uno, nueve quedaron en cuarentena, siete se excluyeron y uno sigue pendiente. No se alteró el original histórico.

La revisión asistida por IA combinó reglas de grupo, control de fecha, siete palabras consecutivas contra páginas oficiales y 49 verificaciones focalizadas con alias. Para los textos nuevos se compararon 1.412 entradas, incluidas 335 versiones históricas inglesas. Entre las alertas hubo dos pares léxicos y cero coincidencias exactas o normalizadas nuevas. El inventario tiene 436 huellas de texto distintas. Los indicios de vocabulario común en casos judiciales se contrastaron con actores y hechos. Persisten incertidumbre histórica, posible exposición de preentrenamiento y riesgo de agrupación incorrecta. Los controles no prueban independencia estocástica.

![Alcance](../results/phase3e6/scope.svg)
![Relaciones sin identificadores](../results/phase3e6/events.svg)

## Permisos y alcance

[Condiciones por actividad](../results/phase3e6/permissions.csv) según la [leyenda previa](../results/phase3e5/README.md). De 28 regímenes hay 4 A, 8 B, 13 C y 3 D. La clasificación es operativa. Se mantiene el bloqueo de transmisión externa sin permiso comprobado. La [OGL 3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) queda autorizada en su alcance. Contains public sector information licensed under the Open Government Licence v3.0. Registrar emisor, título y URL de cada texto cubierto y marcar toda traducción como no oficial. El proyecto de ley de 2024 ya aparecía en un titular histórico. El texto de incautación sigue retenido por declaraciones atribuidas y datos personales. No se recortaron los originales. Pendientes de decisión la [RBA](https://www.rba.gov.au/copyright/) y el [FSB](https://www.fsb.org/terms_conditions/). No se aceptaron obligaciones adicionales.

![Actividades](../results/phase3e6/permissions.svg)

La población accesible comprende textos ingleses de 2015–24 enumerables en los archivos registrados, con nexo económico BTC y derechos compatibles. No hay marco exhaustivo mundial. Se distinguen ministerios, con posible dependencia entre editores. La región es la del emisor. 243 registros conservan género histórico mixto sin desagregar. El inventario alcanza 5,938 fuentes efectivas por HHI, pero las admisiones solo 1,198. La divergencia Jensen-Shannon por emisor es 0,4013 bits entre inventario y admitidos. Hay 56 admisiones estadounidenses y una británica en diez años.

## Factibilidad

De 179 grupos provisionales, 118 conservan un registro admitido o abierto. Hay 69 del DOJ. Incluso incluyendo todos los grupos A y B quedarían 76 bajo la agrupación actual. La optimización entera maximiza la suma de representantes por editor con límites entre cero y el menor de su disponibilidad y el tope. Para topes de 10 a 40 en pasos de cinco se obtienen 15, 20, 25, 30, 35, 40 y 45 plazas admisibles. Los máximos optimistas son 59, 64, 69, 74, 79, 84 y 89. Esta restricción relajada ya es inviable. Ninguna cuota se ha impuesto.

![Cobertura](../results/phase3e6/mix.svg)

La ventana de 40 palabras registra 178/56/54/205/72 coincidencias M/C/L/R/U y 98 de continuidad. En admitidos son 13/3/3/33/3 y tres de continuidad. No permiten imputar normalidad ni severidad. Cuando se cierre el marco, el muestreo aleatorio simple de familias daría probabilidades 100/N, o n_h/N_h por estrato con asignación fijada previamente. No se atribuyen probabilidades de inclusión al descubrimiento web. El enriquecimiento conserva la regla 3E.4 y se analizará aparte. Ni la selección ni el enriquecimiento se ejecutaron.

## Simulación

![Potencia](../results/phase3e6/power.svg)

Semilla 1701, 10.000 réplicas por escenario, nueve tamaños y diez prevalencias hipotéticas aplicables a cada dimensión. Se contrastó la binomial con 2.000 familias finitas y dos estratos de 1.000 a tasas 0,5p y 1,5p. Wilson_width estima la anchura media del intervalo binomial de Wilson al 95 %. La sensibilidad de S conserva el [criterio registrado](../protocol/route63/selection_v3.md). La tasa de acierto NE es 0,70. En grados se varían el peso de cero, el acierto exacto y el respaldo. Un choque común comparte los indicadores de evidencia en cero o la mitad de las familias. Los aciertos se simulan por recuentos condicionados. No se generaron etiquetas documentales. Los percentiles condicionan a S definida y no son intervalos de resultados observados.

La potencia de McNemar bilateral exacta condiciona al número de discordancias binomiales. Se estudian tres tasas, cinco diferencias y cuatro niveles de significación con sensibilidad Bonferroni. El resultado no da potencia conjunta de S. Para 100 y 40 % de discordancia, el efecto necesario al 80 % es 18,18 puntos y al 90 % es 20,64 puntos. No se autoriza combinar paneles para mejorar potencia. Con cinco discrepancias en 100, una relectura aleatoria de 40 puede omitirlas todas con probabilidad 7,25 %. Con tres en 50 y relectura de 20 es 20,71 %. Mantener 40 % sin reducción por ahora.

Controles futuros bajo la misma separación de familias: abstención NE, categoría mayoritaria, azar estratificado y reglas existentes. TF-IDF lineal, regresión logística y modelos ordinales solo con datos de desarrollo y autorización posterior. Ningún ajuste ni comparación de rendimiento en esta fase.

## Presupuesto y reproducción

planning.csv usa 118 representantes provisionales, 31 longitudes dirigidas históricas y el método 3E.5. Intervalo entre percentiles 5 y 95 condicionado a longitudes y tasas históricas. La estimación de 160 palabras por minuto más diez minutos de justificación por documento excluye adjudicación. Añadir D veces los minutos por discrepancia divididos por 60 cuando exista una tasa observada. No se presupone que 150 documentos representen la población.

Desde la raíz ejecutar python phase3e6/design.py y python phase3e6/validate.py. El segundo contrasta cada capacidad con programación entera y la cobertura con suma combinatoria directa. Para reproducir las tablas desde registros privados usar python phase3e6/summary.py RUTA/ledger.csv RUTA/matrix.csv. Para figuras ejecutar plots.py, rights.py y strata.py desde la raíz con el prefijo phase3e6/. Los PNG publicados se redujeron a paleta indexada a 600 dpi. Verificar el manifiesto antes de regenerar. Las relaciones privadas y cuerpos restringidos permanecen fuera de GitHub.
