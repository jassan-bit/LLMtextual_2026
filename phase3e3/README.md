# Cobertura temática en noticias de Bitcoin · 3E.3

El [plan](../protocol/phase3e3/PLAN.md) se fijó en 9d96e86 y la [lista de adquisición](../results/phase3e3/queue.csv) en 8267921. Se recuperaron 100 páginas de cinco emisores. El archivo de CME no estuvo disponible y Gemini quedó fuera al cierre por el intervalo de acceso del sitio. No se completó el universo de emisores. Las fechas en las URL sirvieron para formar la lista inicial.

Pasaron el filtro 52 páginas de Bitwise (17), Bitstamp (15), Kraken (12) y CoinShares (8). Quedaron aparte 17 sin mención explícita, 15 por longitud, 12 informes tabulares sin suficientes palabras funcionales en inglés para el detector, dos por fecha, uno por extracción y uno por cuota. Los doce requieren revisión de formato e idioma. Los dos pares de textos idénticos se encontraron entre avisos breves fuera del filtro.

## Proximidad de términos

Cada celda cuenta documentos con al menos una expresión del vocabulario de búsqueda a un máximo de 40 palabras de Bitcoin, bitcoins o BTC. Un texto puede contribuir a varias columnas. El análisis a 15 palabras evalúa sensibilidad al contexto. Los diccionarios se fijaron para exploración y no validan el significado financiero. El vocabulario jurídico o corporativo repetido puede producir falsas coincidencias.

| Inventario | n | Mercado | Crédito | Liquidez | Regulación | Incertidumbre |
|---|---:|---:|---:|---:|---:|---:|
| Índices previos | 345 | 122 | 47 | 47 | 177 | 62 |
| Series añadidas | 52 | 34 | 5 | 3 | 16 | 10 |
| Ampliado | 397 | 156 | 52 | 50 | 193 | 72 |
| Tras apartar alertas | 368 | 142 | 50 | 43 | 176 | 69 |
| Ampliado, radio de 15 palabras | 397 | 134 | 35 | 29 | 113 | 9 |

El HHI por emisor pasó de 0,258 a 0,199 antes de apartar las alertas. La fracción de textos con vocabulario de liquidez pasó del 13,62 % al 12,59 %. Aumentó el número de emisores que lo mencionan de ocho a once. El resultado para incertidumbre depende especialmente del contexto. No se pueden extraer prevalencias de riesgo ni inferir grados a partir de estas frecuencias.

Las alertas de título y de similitud textual entre rondas dejan 29 registros en cuarentena preventiva dentro de este inventario. No se han declarado nuevas familias independientes. Las comprobaciones de versión, episodio, contrapartes, traducciones, exposición y permiso de uso siguen abiertas. El cálculo descriptivo sobre 368 registros solo mide sensibilidad a esas alertas. No reemplaza el marco de muestreo.

El [registro exploratorio adicional](../results/phase3e3/directed.json) conserva 13 referencias de Kaiko sin incorporarlas al índice. En nueve aparece una mención de Bitcoin o BTC en la misma línea renderizada que una expresión sobre profundidad, diferencial, deslizamiento o liquidez. Esta búsqueda depende de la presentación de la página y difiere del conteo por radio. Hay que contrastar versiones y episodios antes de cualquier uso.

## Reproducción

Desde la raíz, ejecutar `sha256sum -c phase3e3/SHA256SUMS`. La lógica de enlace y los registros de revisión permanecen fuera de esta entrega pública. Las tablas [coverage.csv](../results/phase3e3/coverage.csv) y [sensitivity.csv](../results/phase3e3/sensitivity.csv) separan los análisis. El siguiente paso es revisar las alertas y ampliar los índices de operaciones cotidianas y ejecución de órdenes. Ningún resultado de modelo interviene en la selección.
