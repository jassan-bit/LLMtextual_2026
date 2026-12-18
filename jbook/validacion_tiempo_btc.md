# Disponibilidad de titulares de Bitcoin antes del pronóstico

Auditoría del 18 de diciembre de 2026. [Tablas agregadas y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/gdelt).

## Decisión para el VaR

Se identificaron 28 familias con coincidencia inequívoca de URL y titular normalizados en un mismo registro de GDELT. Corresponden a 15 fechas objetivo. El muestreo dirigido sirve para verificar versiones específicas. No estima el volumen diario ni la tasa de disponibilidad de todo el corpus. Las demás 110 495 familias quedan sin confirmación conjunta en la muestra. Ninguna de estas coincidencias implica permiso para procesar o redistribuir el texto. El panel financiero se mantiene separado.

## Integridad de las 110 523 familias de 2023 a 2025

Las 117 813 filas seleccionadas corresponden a familias deduplicadas con el filtro original. En 6533 familias hay versiones de varios proveedores y en 969 hay desacuerdo de día declarado entre versiones. Conservar la marca temporal de la versión observada por separado de la primera fecha que un proveedor le atribuye.

| Propiedad presente en al menos una versión | Familias |
|---|---:|
| Hora de publicación con zona UTC | 9748 |
| Campo de URL original informado | 95 952 |
| Ambos campos en la familia, posiblemente en versiones distintas | 2602 |
| Ninguno de los dos | 7425 |

Las fechas de las copias retrospectivas son el 5 de junio de 2025 para YAH, el 4 de diciembre para CP y el 30 de diciembre para CDA. Cada fuente registra una sola marca de archivo. El campo de fecha editorial no demuestra qué versión era observable antes de un pronóstico. No se asigna UTC a las horas sin zona explícita.

## Contraste adicional

Se tomaron los 30 meses con publicaciones YAH fechadas en UTC. Para cada mes se eligió la media hora de mayor actividad editorial, con desempate a favor del primer intervalo. Se leyeron lotes GKG a los 30, 60 y 90 minutos desde su inicio. Se recuperaron 90 de 90 archivos. Es una búsqueda retrospectiva que depende de la actividad del mes completo y no debe formar parte de los predictores.

| Muestra | Filas candidatas de archivo | Familias por enlace | Por título | Por ambos | Días objetivo |
|---|---:|---:|---:|---:|---:|
| Previa | 240 | 4 | 16 | 1 | 1 |
| Adicional | 416 | 42 | 86 | 27 | 14 |
| Unión | 656 | 46 | 102 | 28 | 15 |

La normalización conserva las palabras y los números del titular. Elimina signos y diferencias de mayúsculas. Para cada familia se toma la primera traza del par exacto normalizado en la muestra. La marca operativa es el máximo entre el instante nominal del lote y la fecha de modificación del objeto archivado. No prueba la hora de entrega a un suscriptor. Las 28 trazas corresponden al día declarado por la familia. En 11 se pudo contrastar además la hora editorial UTC de la misma combinación. Ninguna de esas 11 capturas la precede. Para las otras 17 solo se verificó el día declarado frente al archivo. Sumar 30 minutos no desplaza el día objetivo de las 28 trazas.

## Media Cloud

Esta entrega incluye un lector de exportaciones, sin resultados autenticados de Media Cloud. La [guía del archivo](https://www.mediacloud.org/documentation/story-guide) distingue la fecha estimada de publicación de la indexación. Se exige indexed_date con hora y zona explícita, URL y título en la misma fila. Se reserva la fecha del día siguiente en UTC. Una indexación tardía nunca se retrotrae al día editorial. Una captura a las 00:00 UTC queda fuera del corte de ese instante. Deben revisarse los [términos de uso](https://www.mediacloud.org/legal/media-cloud-terms-of-use) y derechos de terceros antes de utilizar texto.

## Reproducción

Usar los scripts de la carpeta gdelt junto al corpus controlado y una carpeta nueva para la ampliación. La ruta previa contiene la caché original de la auditoría GDELT. Si no está disponible, se puede reconstruir con las instrucciones de la carpeta. Comparar huellas de lotes antes de interpretar diferencias.

```sh
python ampliar.py adicional
python test_tiempo.py adicional
python validar_tiempo.py adicional previa
```

El tercer argumento opcional de validar_tiempo.py es la ruta de un CSV privado de Media Cloud con columnas url, title e indexed_date. El programa solo produce tablas agregadas. Los siete controles del lector y los cortes se probaron con ejemplos sintéticos. Mantener las cachés privadas fuera del repositorio.
