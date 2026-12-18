# Contraste histórico de noticias de Bitcoin con GDELT

18 de diciembre de 2026. Auditoría de metadatos para el VaR diario. [Código, calendario y manifiesto](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/gdelt).

## Resultado

Se reprodujeron las 110 523 familias candidatas. Las fechas declaradas cubren 365 días en 2023, 366 en 2024 y 327 en 2025, con 26 546, 76 347 y 7630 familias respectivamente. La muestra de archivos GDELT permitió localizar nuevas pistas en 33 de los 38 días vacíos. La evidencia sobre las familias originales fue mucho menor. Solo una coincidió por URL y titular normalizados en una misma fila del archivo consultado, el 1 de septiembre de 2023. Esta coincidencia apoya la existencia del titular ese día. No acredita el cuerpo, la hora editorial, la licencia, ni su disponibilidad antes de una hora intradía concreta.

| Evidencia independiente en la muestra | Recuento |
|---|---:|
| Lotes solicitados | 273 |
| Lotes legibles GAL / GKG | 64 / 122 |
| Respuestas HTTP 404 | 87 |
| Fechas UTC con algún lote leído | 101 |
| Filas revisadas antes del filtro | 280 218 |
| Pares distintos URL y título candidatos | 240 |
| Familias con enlace coincidente | 4 |
| Familias con título coincidente | 16 |
| Familias con ambos en la misma fila, coincidencia inequívoca | 1 |

Los recuentos se solapan. La falta de coincidencia es inconclusa porque el muestreo es parcial. El enlace puede redirigir, el título puede cambiar o el archivo puede omitir el medio. Los archivos de 2026 sirven para explorar cobertura adicional. El conjunto de candidatas termina en 2025.

## Huecos dirigidos

De 84 enlaces con la palabra Bitcoin en las fechas vacías, quedaron 76 títulos normalizados distintos tras excluir homónimos, algunas promociones y duplicados. Cubren 33 fechas. El filtro es exploratorio, multilingüe y posterior a la revisión de la muestra. No demuestra que sean 76 eventos financieros independientes ni que satisfagan el requisito de idioma inglés. No se incorporan automáticamente al conjunto de modelación.

El 19, 24, 26, 27 y 28 de junio de 2025 quedaron sin lote legible. Esas fechas caen en la interrupción descrita por [Klimin, ReGKG-2025](https://arxiv.org/abs/2611.11316). La [reconstrucción en Zenodo](https://doi.org/10.5281/zenodo.23964265) no se incorporó. La consulta devolvió HTTP 403. Para usar una reconstrucción, registrar el instante real de captura de la versión y distinguirlo de la fecha asignada posteriormente. Nunca imputar ceros por una caída del proveedor.

## Procedimiento

Se seleccionan CDA, CP y YAH del corpus de partida. Se exige inglés y Bitcoin, BTC o XBT en el título, excluyendo Bitcoin Cash, SV y Gold. Se conserva la primera fecha declarada por familia. El campo de día se representa en UTC para ordenar etiquetas de calendario sin convertirlo en hora comprobada. Para el cruce se consideran versiones candidatas de esas familias y los enlaces originales y de registro, sin seguir redirecciones. Se retiran www, barra final y parámetros de rastreo comunes. Se normalizan mayúsculas, caracteres Unicode, entidades HTML y puntuación. Se comprueba URL y título conjuntamente en una misma versión.

Se consultó [GDELT Article List](https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/) a las 12:01 UTC los días 1 y 15 de cada mes entre enero de 2023 y agosto de 2026 y en los 38 huecos. Se complementó con [GKG](https://blog.gdeltproject.org/gkg-2-0-now-includes-page-titles/) el primer día de cada mes a las 15:00 UTC. En los huecos se buscaron hasta cinco franjas GKG, con ampliación dirigida el 9 de agosto y el 12, 21 y 31 de diciembre de 2025. La inspección posterior de falsos positivos motivó parte de la ampliación. Las frecuencias obtenidas no son una medida comparable del volumen diario de prensa.

Se toma el máximo del instante nominal del lote y Last-Modified del objeto como referencia operativa de archivo, sin garantía de la primera entrega. No se emplea el campo date de GAL como fecha de ingesta. Los lotes históricos pueden haberse reconstruido. Para el VaR el día de observación precede al objetivo y debe añadirse la latencia de procesamiento.

## Decisión

Mantener separados inventario editorial, coincidencias de archivo y versiones autorizadas para análisis. No mezclar sus recuentos ni entrenar M1 con el muestreo dirigido. La vía complementaria es [Media Cloud](https://www.mediacloud.org/documentation/story-guide), que distingue indexed_date de publish_date. Su [cliente oficial](https://github.com/mediacloud/api-client) requiere clave. No se hizo extracción autenticada. Exigir el título observado y el momento de indexación de esa versión, además de permisos de procesamiento. La [documentación de acceso](https://www.mediacloud.org/documentation/faqs) advierte restricciones de texto completo. No se ejecutaron inferencias ni se consultaron retornos para escoger registros.
