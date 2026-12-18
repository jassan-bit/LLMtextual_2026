# Media Cloud y disponibilidad histórica de titulares BTC

18 de diciembre de 2026. [Código, huellas de exportaciones y agregados](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/gdelt).

## Conclusión

El cruce de las 110 523 familias con Media Cloud recupera 4577 coincidencias inequívocas por URL y título normalizados. Para 1573 coinciden el día inicial de la familia, el día editorial de Media Cloud y el día de indexación UTC, con título en inglés admisible y sin inversión conocida de la hora. Reservar media hora de procesamiento deja 1569 familias en 333 fechas. Este subconjunto no sostiene una serie homogénea para 2023–2025. No se evaluó el rendimiento de Qwen.

## Procedencia y control

Se consultó [Media Cloud](https://search.mediacloud.org/search) con Bitcoin OR BTC OR XBT entre el 1 de enero de 2023 y el 31 de diciembre de 2025 inclusive, sin la colección predeterminada estadounidense. Se seleccionaron los identificadores 19027, 294531, 297880, 726893, 792636, 793983, 1183304, 1207118, 1291418 y 1912653. Son diez entradas del directorio, incluidas dos de Yahoo. La consulta general admite menciones fuera del titular. El recuento por dominio fue Yahoo 25 402, NewsBTC 12 565, Bitcoin.com 710 y Coinpedia 1.

Se leyeron 13 CSV sin superposición, once trimestres, octubre–noviembre de 2025 y diciembre de 2025. Se excluyó la descarga de comprobación de junio. Los 38 678 identificadores son únicos. Los recuentos coinciden en cada uno de los 1096 días con la serie agregada del portal. Se conservan solo código y agregados en GitHub.

| Año editorial | Resultados | Indexados el mismo día | Pares con el corpus por año de la familia | Concordantes con 30 minutos | Fechas concordantes |
|---|---:|---:|---:|---:|---:|
| 2023 | 11 306 | 0 | 1571 | 0 | 0 |
| 2024 | 10 956 | 5588 | 2508 | 1439 | 249 |
| 2025 | 16 416 | 10 627 | 498 | 130 | 84 |

La [guía de Media Cloud](https://www.mediacloud.org/documentation/story-guide) distingue la fecha editorial estimada de la captura e indexación. La mediana del desfase en días de calendario en 2023 fue 257. No retrotraer una indexación posterior. La ausencia de confirmación tampoco implica que el medio no hubiera publicado ya. La indexación es una referencia operativa y no prueba la hora de entrega a un usuario ni los permisos para procesar el texto.

## Concordancia con las familias originales

Se contrastaron tanto enlaces originales como de registro con el mismo normalizador que en la auditoría GDELT. Hubo 5677 familias con URL coincidente y 5510 con titular coincidente. Se exige que ambos atributos coincidan en una misma versión y apunten a una sola familia. Se toma la primera coincidencia indexada. De las 4577, 40 precedían al día declarado por el corpus, 2874 fueron posteriores y 1663 coincidieron en el día. Se aplicaron además los controles editoriales, de idioma y de hora descritos arriba. Cuando falta hora de publicación, la concordancia solo se respalda a escala diaria. Para evitar anticipación se toma el día UTC posterior como objetivo y se exige que la hora de indexación más 30 minutos sea estrictamente anterior al corte.

GDELT y Media Cloud coinciden en 17 familias. La unión contiene 4588 pares distintos sin filtrar por antigüedad. La unión de concordantes de Media Cloud sin margen y las trazas de GDELT del mismo día reúne 1598 familias en 346 días. Los dos métodos de archivo tienen precisiones distintas.

## Panel alternativo para estudiar la cobertura

Sin exigir pertenencia al corpus original, se seleccionaron 13 906 registros en inglés con Bitcoin, BTC o XBT en el titular y las exclusiones previas. De ellos, 6082 se indexaron el mismo día. Se ordenaron las candidatas por indexación y se excluyeron URL o titulares normalizados repetidos, inversiones conocidas, algunos homónimos y promociones. Se exigió el margen de media hora. Quedan 5937 titulares candidatos, de los cuales 4154 proceden de NewsBTC, 1771 de Yahoo y 12 de Bitcoin.com. No constituyen eventos independientes ni se suman a las 1573 familias confirmadas.

| Año | Titulares | Días con candidatos |
|---|---:|---:|
| 2023 | 0 | 0/365 |
| 2024 | 2079 | 251/366 |
| 2025 | 3858 | 364/365 |

El primer día cubierto es el 22 de abril de 2024. El 30 de octubre de 2025 no supera el filtro. En los 38 días originalmente vacíos de 2025 hay 510 candidatos, incluidos 9, 11, 8, 15 y 5 los días 19, 24, 26, 27 y 28 de junio respectivamente. Son hallazgos nuevos. No validan familias ausentes del corpus. Los ceros significan que ningún registro cumple las reglas en la muestra, sin garantía de cobertura del proveedor.

Para el siguiente diagnóstico, separar por fuente y día de semana, verificar continuidad e investigar el faltante de octubre. Si se adopta este panel, documentar el cambio antes de evaluar M1 y M2, reservar un periodo independiente y revisar las condiciones de uso de los contenidos de terceros. El filtro por día editorial requiere comprobar estabilidad de esa fecha frente a revisiones.

## Reproducción

Desde la carpeta local con los scripts de gdelt y las entradas restringidas, ejecutar python cruce_mediacloud.py carpeta_csv carpeta_gdelt_previa carpeta_gdelt_adicional. La primera carpeta debe contener las trece exportaciones mc_20*.csv identificadas en mc_manifest.csv y la serie mc_atencion.csv. Las otras dos contienen las cachés privadas de las auditorías anteriores. El script escribe agregados_mc. En el repositorio se añade el prefijo mc_ a sus tablas. En mc_calendario_mc.csv las fechas corresponden al día editorial o de referencia del corpus, no al día objetivo. mc_unicos_30 describe el panel alternativo y margen_30 las familias originales con concordancia estricta.
