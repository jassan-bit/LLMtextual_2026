# Novedad semántica de titulares de Bitcoin frente a TF-IDF

**Resultado principal.** En 606 fechas con noticias, la novedad de Qwen a 30 días tuvo correlación 0,562 con la novedad léxica y −0,003 con el diccionario financiero. La composición de las fuentes explica una parte importante de la variación observada en 2026. El indicador merece una prueba de robustez editorial antes de evaluar su contribución al VaR.

![Contrastes entre ventanas y efecto de Bitcoin.com](../results/var_btc_cpu/m2_2025/novedad/comparacion.svg)

## Cobertura y orden temporal

El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad/protocolo.md) desarrolla la [revisión bibliográfica](novedad_semantica.md). Se comprobaron las huellas de los 9.908 vectores existentes de 1.536 coordenadas y su orden por fecha. Los 2.077 titulares del bloque objetivo 2024 se usaron para calibrar el formato, el centro de los vectores y TF-IDF, y como historia inicial. El bloque de aplicación contiene 3.845 titulares de 2025 y 3.986 de enero a agosto de 2026. Los dos días sin noticias de las 608 fechas objetivo quedaron sin señal.

Para los 9.908 titulares se confirmó una coincidencia por fecha editorial, medio y texto con una entrada de Media Cloud indexada el mismo día y con más de 30 minutos hasta el cierre UTC. No se encontraron títulos idénticos después de normalizar el texto. El archivo ya había pasado por una selección de títulos y URL. La comprobación acredita el sello de indexación registrado, sin garantizar la latencia histórica de cada descarga ni la ausencia de versiones previas.

Para cada titular publicado en t se buscó el mayor coseno con los titulares de los W días naturales anteriores, desde t−W hasta t−1. Se excluyeron todas las noticias del día t. El promedio diario de uno menos ese máximo se asignó a t+1. La ventana principal de 30 días quedó fijada antes de calcular las series. Solo se evaluaron los bloques posteriores a la calibración. Todas las ventanas tuvieron historia para todos los titulares de aplicación.

Se descontó el efecto lineal de las iniciales mayúsculas antes de restar el promedio de las medias diarias de entrenamiento y normalizar los vectores. El control usa TF-IDF de palabras en minúsculas, con cifras y tokens de un carácter, frecuencia directa, IDF suavizado y normalización euclidiana. El vocabulario de 3.283 términos cubrió los 9.908 titulares sin vectores vacíos. Ambos métodos comparten fechas y candidatos.

## Resultados de las tres ventanas

| Historial | Mediana de candidatos por día | Media Qwen | Media TF-IDF | Pearson Qwen y TF-IDF | Spearman | Pearson Qwen y D |
|---|---:|---:|---:|---:|---:|---:|
| 7 días | 82 | 0,512 | 0,774 | 0,603 | 0,605 | 0,050 |
| 30 días | 346 | 0,445 | 0,704 | 0,562 | 0,549 | −0,003 |
| 90 días | 1.041 | 0,406 | 0,654 | 0,538 | 0,533 | 0,003 |

Los espacios tienen escalas diferentes. Una media mayor no indica mejor calidad. Al ampliar el archivo, el máximo coseno solo puede subir o mantenerse. Esta propiedad se verificó para cada titular y método. Qwen a 30 días se correlacionó 0,879 con la ventana de 7 y 0,917 con la de 90. Para TF-IDF fueron 0,778 y 0,764.

A 30 días, el intervalo descriptivo central del 95 % de la correlación entre métodos fue [0,396, 0,650] con 3.000 remuestreos circulares de bloques de 30 días naturales. Tras descontar linealmente cuotas de medios, logaritmos de uno más los conteos del día y del archivo y proporción de repeticiones, la correlación parcial fue 0,297. Al incluir además TF-IDF y D como explicadores de Qwen, quedó un 53,29 % de varianza residual. Esta fracción puede contener información semántica, variación no lineal o ruido. No mide valor financiero incremental.

## El cambio de fuentes importa en dos momentos

| Periodo objetivo | Días | Correlación Qwen y TF-IDF | R² de Qwen con cuotas por medio | R² de TF-IDF con cuotas por medio |
|---|---:|---:|---:|---:|
| 2025 | 364 | 0,221 | 1,43 % | 2,49 % |
| Enero a agosto de 2026 | 242 | 0,603 | 40,03 % | 18,10 % |
| Total | 606 | 0,562 | 38,96 % | 32,83 % |

Cada R² corresponde a una regresión descriptiva con intercepto y proporciones diarias de titulares. Los resultados agrupados mezclan cambios dentro de cada periodo y diferencias entre periodos. Bitcoin.com pasó de cero titulares en 2025 a 986 en 2026. Para aislar el papel del archivo se añadió una sensibilidad posterior sobre las mismas 240 fechas de 2026 que conservan otro medio.

| Tratamiento de Bitcoin.com | Media Qwen | R² con cuotas | Correlación Qwen y TF-IDF |
|---|---:|---:|---:|
| Presente en ambos | 0,415 | 39,21 % | 0,604 |
| Retirado solo del día actual | 0,420 | 14,57 % | 0,710 |
| Retirado solo del historial | 0,437 | 11,79 % | 0,494 |
| Retirado de ambos | 0,430 | 10,54 % | 0,680 |

La diferencia al retirar solo el historial aparece aun conservando intactos los titulares del día y sus cuotas. Al retirar el medio del día también cambia la definición de las cuotas. Estos contrastes no identifican un efecto causal de estilo. El tamaño del archivo y los hechos disponibles cambian simultáneamente.

## Volumen, concentración y repeticiones

- A 30 días la novedad Qwen se correlacionó −0,246 con el logaritmo del volumen diario y −0,440 con el del tamaño del archivo. Este último osciló entre 188 y 636 candidatos. Al fijar 30 candidatos y promediar 20 sorteos por día la correlación con la serie original fue 0,866, pero la media aumentó de 0,445 a 0,584.
- El vecino más cercano de Qwen pertenecía al mismo medio en el 72,75 % de los casos frente al 51,48 % esperado al elegir un antecedente al azar. Para TF-IDF fue 66,01 %. La coincidencia puede reflejar estilo o especialización temática.
- Solo cinco titulares de aplicación alcanzaron un coseno TF-IDF de al menos 0,90 con el archivo de 30 días. Al excluirlos del promedio, la correlación con la serie inicial fue 0,998. La regla detecta repetición léxica muy próxima y no todas las reformulaciones de un hecho.
- Dar igual peso a los medios presentes produjo una correlación de 0,940 con Qwen de referencia. Limitarse al historial propio dio 0,961 y dejó cuatro titulares sin antecedente. El ajuste de tres variables dio 0,979 y la representación sin corrección, 0,751. Con un día adicional de retraso hubo 603 pares de fechas y correlación 0,459.

## Decisión para la rama textual

Conservar 30 días como referencia y efectuar una prueba de archivo comparable por medio y número de antecedentes. Comparar sobre fechas idénticas la historia efectiva frente a una historia de tamaño y composición prefijados para Qwen y TF-IDF. Documentar los días sin soporte suficiente y separar la entrada de nuevas fuentes de la aparición de acontecimientos nuevos. La señal mide novedad relativa al archivo. No clasifica incertidumbre, gravedad ni dirección del precio.

Se verificaron por una segunda implementación el ajuste de iniciales, los vectores TF-IDF, las medias y desviaciones de las tres ventanas y las correlaciones principales. Se usó solo CPU y se leyeron fecha, conteo y diccionario del panel financiero. No se estimaron pronósticos ni se modificaron Qwen o CAViaR. El periodo ya fue explorado y no constituye una reserva independiente.

[Código y tablas agregadas](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/novedad/) · [Contrastes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad/contrastes.csv) · [Cobertura editorial](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad/composicion.csv) · [Sensibilidad](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad/sensibilidad.csv)
