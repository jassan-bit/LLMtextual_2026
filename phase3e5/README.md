# Fase 3E.5 · 17 de diciembre de 2026

**NO-GO para muestreo e inferencia.** Avance de admisión del 14 al 37 % sobre 100. Faltan al menos 63 familias. Cero selecciones, evaluaciones humanas o inferencias nuevas. Panel dirigido separado. Sin modificación de D1, v2, S o V4-B.

[Permisos y tablas](../results/phase3e5) · [Planes previos](../protocol/phase3e5) · [Manifiesto](SHA256SUMS)

![Selección](../results/phase3e5/selection.svg)

## Conciliación

La base 60ece20 pasó las 17 comprobaciones del manifiesto y 415 controles de huella textual. Se comprobó la integridad externa de tres ZIP y cuatro sobres históricos sin descifrar con clave privada. El respaldo local incremental excluye cuerpos web. La revisión asistida por IA utilizó nueve cortes del registro, metadatos, alias, coincidencias históricas, plantillas y casos relacionados. En 52 comprobaciones focalizadas se contrastó la versión web mediante secuencias de siete palabras. Se revisaron los 16 nodos de articulación en 14 grupos. Persisten huecos históricos y posibles exposiciones de preentrenamiento. La independencia es una decisión documental revisable.

|Origen|Admitido|Pendiente|Cuarentena|Excluido|
|---|---:|---:|---:|---:|
|14 admitidos|14|0|0|0|
|279 pendientes|16|238|9|16|
|77 en cuarentena|7|16|54|0|
|45 excluidos|0|0|0|45|
|3 incorporaciones|0|2|0|1|
|418 total|37|256|63|62|

Los 16 secundarios pertenecen a episodios admitidos. Se conservó la primera publicación elegible y se desempató por SHA. Una incorporación coincide con D1. Se registraron 47 nexos y 45 controles de derechos favorables por pieza, con estados faltantes aún sin resolver. Solo 37 cumplen los once controles. DOJ aporta 33, IRS y SEC dos cada uno.

## Recuperación y uso

De 100 URL únicas en índices, 79 ya constaban. Se recuperaron las 21 nuevas, seis con marcas posteriores al periodo quedaron aparte y 12 sin mención literal quedaron fuera. Tres coincidencias (14,29 %) y cero admisiones nuevas por esta vía. Dos textos británicos requieren resolver atribución y exclusiones. Los límites del índice británico, las consultas FTC, el archivo ECB inaccesible y un hueco de 2015 del Board impiden asumir exhaustividad. Segunda tanda aparte: dos discursos, uno sin Bitcoin y otro ya localizado como PDF. El índice consultado de FEDS Notes no aportó enlaces históricos verificables. Sin ampliar el género.

Se documentaron 14 localizaciones dirigidas, incluidas dos URL ya conocidas, tres fuera de periodo y dos sobre la misma decisión ETF. Se mantienen aparte los 13 registros Kaiko con permisos sin resolver. El texto propio íntegro bilingüe sigue siendo la opción comparable. Enlace externo implica riesgo de cambios, lectura local requiere acceso uniforme, localizadores y extractos reducen contexto, licencia institucional limita replicación y material aportado requiere comprobar alcance. Ningún cambio de instrumento autorizado. No se contactó a editores.

## Diversidad y factibilidad

En 415 y 418 documentos el HHI por editor pasa de 0,185623 a 0,182986, H en nats de 2,247653 a 2,281990, H normalizada de 0,793323 a 0,761747 y 1/HHI de 5,387 a 5,465. Se distinguen los dos ministerios británicos. En admitidos el HHI pasa de 1 a 0,801315 y H de 0 a 0,417476. Diez años representados, HHI temporal de 0,123448 en admisiones.

De 166 grupos provisionales, 130 conservan algún registro abierto o admitido. Se usa un representante por grupo, con agrupación conservadora por actor o emisor y año según el marco previo. El subconjunto federal previo llega a 86 grupos y los británicos aportarían hasta dos. Quedan 42 grupos dependientes de permisos C o D. Los topes de 15, 20, 25, 30 y 40 por editor dejan 19, 24, 29, 34 y 37 admisiones utilizables respectivamente. Incluso sobre 130 grupos permitirían 64, 69, 74, 79 y 89. Son escenarios sin imponer cuotas.

La ventana de 40 palabras detecta M/C/L/R/U en 174/55/52/199/72 registros, frente a 152/37/31/117/9 a 15 palabras y 144/48/37/145/74 por oración. Hay 96 coincidencias de continuidad. En admisiones son 10/2/3/24/2 y una de continuidad. No equivalen a etiquetas ni a normalidad. No se estimó potencia con estas frecuencias.

## Reproducción

Desde la raíz ejecutar python phase3e5/summary.py RUTA/ledger.csv RUTA/matrix.csv en entorno privado con pandas y NumPy. Para figuras, python phase3e5/figure.py con Matplotlib. Verificar la versión publicada con sha256sum -c phase3e5/SHA256SUMS antes de regenerar. La representación binaria de las figuras puede variar. La revisión individual y los registros enlazados permanecen privados.

planning.csv contiene escenarios de longitud con 10 000 simulaciones, semilla 1701, remuestreo con reemplazo de 130 representantes y de 31 longitudes dirigidas. Cinco longitudes aproximadas por proximidad. Se usó el tokenizador B1, dos formatos, tres modelos, tasas históricas, 900 s de inicio, margen del 25 % y factor L4 de 2,5 en tiempo. Lectura de 160 palabras/min más diez minutos por documento y 40 % de relectura. Los percentiles 5 y 95 solo reflejan composición. Para 100+40 formularios se proyectan 37,65 horas y 766 llamadas. Para 150+60, 57,63 horas y 1163 llamadas. No constituyen presupuesto ni autorización.

