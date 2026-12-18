# 3E.7 · Diversificación internacional y sensibilidad de S

17 de diciembre de 2026 · **NO-GO para muestreo, anotación e inferencias**. El avance es 66/100 por cantidad y 39/100 bajo el escenario de 25 por fuente. No se ha impuesto un tope ni se ha elegido muestra. [Plan](../protocol/phase3e7/PLAN.md) · [Resultados](../results/phase3e7) · [Manifiesto](SHA256SUMS).

|Indicador|3E.4|3E.5|3E.6|3E.7|
|---|---:|---:|---:|---:|
|Inventario|415|418|436|493|
|Editores|17|20|30|34|
|Familias admitidas|14|37|57|66|
|Fuera del DOJ|0|4|5|14|
|Capacidad con tope 25|14|29|30|39|
|Pendientes|279|256|195|192|
|Retenidos|77|63|99|101|
|Excluidos|45|62|85|134|
|HHI inventario|0,1856|0,1830|0,1684|0,1378|
|HHI admitidos|1|0,8013|0,8350|0,6327|

![Evolución](../results/phase3e7/review.svg)

## Qué se examinó

Se verificaron los 46 archivos del manifiesto de 65cab4d, las 436 huellas de texto y los once controles de las 57 admisiones. Los cinco ZIP previos pasaron CRC y los seis sobres coincidieron con los recibos. El complemento cifrado 3E.7 incluye decisiones, matrices, huellas y procedimientos privados sin cuerpos de artículos. Se probó el cifrado autenticado antes de descartar la clave simétrica. Falta prueba independiente de restauración RSA. Sin publicación de correspondencias experimentales.

En 2015–24 se examinaron las 21 referencias iniciales (18 FSB, 3 RBA) y otras 110 (1 RBA, 24 ASIC, 35 SEC y 50 CFTC). Los índices incluyeron boletines anuales RBA, mapa ASIC, discursos y declaraciones SEC y búsquedas de comunicados CFTC. Se usaron términos de criptoactivos y nombres específicos de operadores para localizar noticias financieras. Se limitaron a doce páginas las consultas paginadas. Los filtros y límites de los archivos impiden inferir exhaustividad. Se recuperaron 126 páginas. Se detuvo la captura CFTC por HTTP 429, con cinco faltantes sin sustituir. Cuatro fechas UTC de índice se conciliaron con la fecha editorial visible. De las primeras 21 referencias pasaron tres al inventario y una a admisión. Las búsquedas dirigidas separadas aportaron 58 enlaces con 52 URL distintas, aún sin certificación y con falsos positivos.

La revisión asistida por IA contrastó 57 textos nuevos en una matriz de 1.469 entradas con 335 cuerpos históricos, similitud TF-IDF, contención de secuencias de nueve palabras, entidades, comprobación de alias y títulos históricos. Se detectaron 85 alertas léxicas entre 744 relaciones para revisión. Cero igualdades exactas o normalizadas nuevas. La coincidencia económica excluye también textos con distinto formato. De los 57 registros pasaron nueve, 33 quedaron excluidos y 15 en cuarentena. Se excluyeron por exposición histórica 13 de los 99 retenidos y tres de los 195 pendientes. Se mantuvieron las decisiones de los demás sin afirmar que se agotó la revisión individual. Hay 219 agrupaciones provisionales y 125 abiertas o admitidas. El criterio de episodio sigue siendo revisable. El historial disponible no descarta exposición durante preentrenamiento.

## Permisos y géneros

[Registro de 29 regímenes](../results/phase3e7/permissions.csv) y [leyenda](../results/phase3e5/README.md). Cuatro A, nueve B, trece C, tres D. Cuarenta grupos abiertos de clase C y dos D siguen condicionando la factibilidad. Los otros 83 incluyen solo 66 admitidos. Revalidar cada versión y actividad. No se enviaron documentos a modelos externos. El material de terceros, sellos, datos y fotografías se revisan por separado.

Source: Reserve Bank of Australia 2021. [Tony Richards, 18 November 2021](https://www.rba.gov.au/speeches/2021/sp-so-2021-11-18.html). [RBA](https://www.rba.gov.au/copyright/) y [ASIC Newsroom](https://www.asic.gov.au/about-asic/dealing-with-asic/copyright-and-linking-to-our-websites) dentro de [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Citar al titular, obra, fuente y cambios. Para [FSB](https://www.fsb.org/terms_conditions/), mantener el original sin modificaciones, atribuir y declarar traducción no oficial y uso no comercial. Se conservaron los términos de OGL v3 y las restricciones institucionales. Los enlaces de screen.csv documentan la procedencia. No se distribuyen originales.

![Diversidad](../results/phase3e7/context.svg)

**Registro académico separado.** Consulta Europe PMC TITLE_ABS:bitcoin AND FIRST_PDATE:[2015-01-01 TO 2024-12-31] AND OPEN_ACCESS:Y. Se localizaron 344 registros. Se filtró por título, identificadores, fecha, acceso y licencia preliminar. Se omitieron dos prefijos de preprints y se usaron prefijos DOI como aproximación editorial para la rotación. Frente a errores del servicio XML, se recuperaron los 98 XML de versión 1 en [PMC Open Access](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/). Se verificó el DOI y año y se examinó la licencia en cada XML. De 95 CC BY 4.0 y un CC0, 94 contienen una mención en el cuerpo. El resto incluye dos textos sin mención y dos sin licencia identificada por el filtro. En 93 de 94 hay figuras o tablas. Mediana de 7.208 palabras. No se verificó todavía la independencia de sus intervalos, bases de precios y acontecimientos. Ningún artículo suma al inventario institucional. Incluir fragmentos o sustituir imágenes por texto cambiaría el instrumento.

![Artículos](../results/phase3e7/academic.svg)

## Límites de diversidad

El DOJ aporta 52, la CFTC seis, la SEC tres, el IRS dos y cada uno de los otros tres editores una familia. La región del emisor no identifica la ubicación del suceso. Entre las 66 admisiones, 63 proceden de EE. UU., dos de Australia y una del Reino Unido. El Gini editorial es 0,7143 en admitidos y 0,6517 en inventario. La divergencia Jensen-Shannon baja de 0,4013 a 0,3487 bits. La diversidad efectiva en admisiones sigue siendo de 1,581 fuentes por HHI. Los grupos corporativos emisor-año son aproximaciones conservadoras.

Con los topes 10, 15, 20, 25, 30, 35 y 40, los máximos son 24, 29, 34, 39, 44, 49 y 54. Sobre los 125 grupos provisionales abiertos serían 68, 73, 78, 83, 88, 93 y 98. Para 25 faltan 61 admisiones adicionales fuera del DOJ, y aun admitiendo todos los grupos se requieren 17 grupos adicionales. Estas cotas suponen capacidad suficiente en cada emisor. El límite independiente de diversidad es de 34 admisiones. La optimización minimiza palabras con tamaño fijo, un representante por familia y mínimos léxicos simultáneos. Para 39 casos y tope 25, pasar de dos a tres coincidencias mínimas por dimensión eleva el mínimo de 20.803 a 21.155 palabras. Cuatro es inviable. Ninguna solución se utiliza como muestra.

![Cobertura](../results/phase3e7/coverage.svg)

Las coincidencias de M/C/L/R/U son 196/79/61/249/76 en inventario y 18/8/3/40/4 en admisiones. Continuidad registra 107 y cuatro. Son indicadores de recuperación. Para el escenario de diez coincidencias faltan al menos dos de crédito, siete de liquidez y seis de incertidumbre. Un texto puede cubrir varias dimensiones. Ningún conteo identifica por sí solo normalidad o grados. El panel enriquecido sigue sujeto a las reglas 3E.4. Ambos paneles permanecen sin sortear.

## Sensibilidad prospectiva y costos

![Simulación](../results/phase3e7/sensitivity.svg)

El [criterio S](../protocol/route63/selection_v3.md) se mantiene. Se simulan diferencias pareadas de diez proporciones condicionadas con idéntico peso. Las familias son independientes. Con probabilidad rho una familia comparte el indicador de evidencia entre dimensiones. Los errores pareados son independientes condicionados a los denominadores y se supone verificación completa de citas. Para discordancia 0,40 y ganancia delta, la probabilidad de victoria condicionada a discordancia es (1+delta/0,40)/2. Con 10.000 réplicas nulas y 10.000 por alternativa se compara el valor absoluto de la diferencia con un cuantil nulo bilateral. Las réplicas sin denominador no rechazan. Menos de 1.000 nulas definidas impiden calibrar. El escenario 0,05/3 es conservador. No reemplaza los contrastes preespecificados. No se modelan en esta extensión errores correlacionados por emisor o longitud, ni prevalencias empíricas. Se conservan los análisis 3E.6 de respaldo y nivel cero.

Con 100 familias, ganancia 0,10 en todos los estratos, rho 0,5 y alfa 0,05, la potencia simulada es 25,03 %, 51,41 % y 79,39 % con prevalencias de 5 %, 10 % y 20 %. Con 10 % de prevalencia y alfa 0,05/3 baja a 32,60 %. No son resultados de los tres modelos. Se conserva el diseño de relectura 40/100 y hasta 20/50. Se mantienen controles convencionales y comparaciones por fuente sin ajuste sobre el panel. Las fuentes con uno o dos casos impiden conclusiones particulares estables.

Planificación por longitudes con los supuestos históricos, 125 representantes provisionales y 31 longitudes dirigidas anteriores, 10.000 réplicas con reemplazo. Las ventanas se estiman con el tokenizador B1 y los dos formatos. El rango p05–p95 de planning.csv refleja composición. Lectura y justificación 37,76 o 57,72 h antes de adjudicación. Añadir el producto de discrepancias y minutos por caso dividido por 60. Sin GPU, Colab, ajustes ni inferencias.

## Reproducción desde la raíz

En CPU ejecutar python phase3e7/score.py, python phase3e7/validate.py, python phase3e7/figures.py y python phase3e7/supplement.py. Para summary.py y capacity.py pasar las rutas privadas de ledger.csv y matrix.csv en ese orden. Verificar sha256sum -c phase3e7/SHA256SUMS antes de regenerar. Las figuras en PNG se redujeron a paleta indexada conservando 600 dpi. Los archivos de adquisición y enlace permanecen con los registros privados. Los filtros dirigidos, las consultas limitadas, el acceso desigual y la agrupación de casos reducen la validez externa. El marco aún no permite extrapolar resultados a todas las noticias financieras sobre Bitcoin.
