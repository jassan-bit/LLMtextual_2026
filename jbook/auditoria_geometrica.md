# Qué se pierde al resumir las noticias de Bitcoin

**Auditoría del componente textual · 19 de diciembre de 2026**

La reducción a un eje cambia casi todos los vecinos del titular. Aun así, el eje ordena parte de la dirección financiera. El filtro que intenta aislar el futuro y el promedio que incluye ceros introducen pérdidas adicionales. **Ninguna de estas medidas cuantifica información predictiva sobre el retorno siguiente.** Propongo conservar el eje como control y separar dirección y cobertura antes de invertir en otro modelo.

[Datos agregados, código y figuras](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/geo) · [Referencia contextual original](validacion_presion.md) · [Comparación anterior](tres_llm.md)

## 1. Qué se pudo reconstruir

Se verificaron las tres partes del corpus por SHA-256 y el orden de las fechas objetivo (publicación + un día). Hay 11.053 titulares únicos tras normalizar Unicode, caja y apóstrofos. Hay noticias en 965 de 970 días entre el 23 de abril de 2024 y el 18 de diciembre de 2026. Las fechas objetivo distribuyen 2.077, 3.845 y 5.131 titulares entre 2024, 2025 y 2026. La fecha diaria por sí sola no verifica la hora de disponibilidad intradía.

| Modelo | Material comprobado | Alcance |
|---|---|---|
| Qwen2.5-1.5B-Instruct | Columna Q de 970 días, 95 ceros y tablas históricas | 1.536 dimensiones documentadas. No se localizó la matriz por titular en los archivos disponibles, GitHub o Drive. Sin espectro, geometría o agregación alternativa reproducibles |
| Llama-3.2-1B-Instruct | 11.053 × 2.048 y 970 medias | Error máximo de norma 1,22 × 10⁻⁷ |
| Gemma-2-2b-it | 11.053 × 2.304 y 970 medias | Error máximo de norma 1,39 × 10⁻⁷ |

Ambas matrices coinciden byte a byte con las huellas de la ejecución original. No hay faltantes, infinitos ni filas duplicadas. El código histórico restituye los índices después de ordenar por longitud. Las medias reconstruidas coinciden con los CSV históricos verificados con un error máximo de 9,98 × 10⁻¹⁷. Esto respalda la alineación. Sin identificadores firmados por fila, las medias por sí solas no descartan permutaciones intradía.

El código de Llama y Gemma promedia los estados finales de tokens válidos, sin plantilla de chat, tokens especiales añadidos ni relleno en la suma. Luego normaliza a longitud uno (X). Solo se conserva este promedio, no los estados por token. No podemos medir la pérdida anterior a X. Sobre 2024 se ajusta por mínimos cuadrados una constante y siete rasgos tipográficos estandarizados (mayúsculas iniciales excluida la primera palabra, longitud, proporciones de puntuación y dígitos, cantidad de números, presencia de % y de dólar). R denota el residuo, Y su normalización por fila. Esto controla formato, sin garantizar neutralidad editorial.

El eje unitario w normaliza el promedio de las diferencias de centroides bajista menos alcista de NewsBTC y Yahoo en 2024. Por titular se calcula z = Yw. El filtro histórico da g = z si hay un marcador modal y cero en otro caso. La señal diaria es la suma de g dividida por **todos** los titulares del día. Se asigna cero a días vacíos. No se volvieron a ejecutar los LLM.

Se fijan la base PCA, los centros, la escala de saliencia y el eje con 2024. Se describe 2025 como desarrollo y 2026 como diagnóstico histórico ya explorado, sin optimizar una dimensión con sus resultados. No se leyeron retornos ni excepciones para calcular estas métricas ni se abrió 2027. Los 717 pronósticos y la división residual 365/352 se conservan como contexto.

## 2. Dimensión y geometría

Para la matriz centrada C, la SVD delgada da C = U diag(s) Vᵀ y los autovalores de CᵀC/(n−1) son s²/(n−1). El CSV contiene todos los valores singulares de la SVD delgada. En Gemma se añaden conceptualmente 227 ceros para completar el espectro de la covarianza. Se normalizan los autovalores por su suma para formar p. El rango efectivo es exp(−Σ p log p), PR = 1/Σp² y rango estable = 1/max(p). Esta variante de entropía pondera energía, a diferencia de normalizar directamente s. Dos tolerancias para el rango numérico son max(n,d) por épsilon FP64 y 10⁻⁶, ambas relativas a s máximo.

| Modelo y etapa en 2024 | Rango numérico | Efectivo | PR | Estable | PC1 | k para 90 % |
|---|---:|---:|---:|---:|---:|---:|
| Llama X | 2.048 | 137,7 | 25,8 | 6,1 | 16,36 % | 338 |
| Llama Y | 2.048 | 211,4 | 52,1 | 10,4 | 9,60 % | 403 |
| Gemma X | 2.076 | 64,3 | 12,8 | 4,4 | 22,79 % | 196 |
| Gemma Y | 2.069 | 138,0 | 31,1 | 7,9 | 12,66 % | 289 |

![Espectro](../results/var_btc_cpu/m2_2025/geo/fig01.svg)
![Varianza](../results/var_btc_cpu/m2_2025/geo/fig02.svg)
![Rangos](../results/var_btc_cpu/m2_2025/geo/fig03.svg)

La corrección reduce el coseno medio de 0,803 y 0,889 a valores próximos a cero. La dispersión relativa de las distancias cae de 0,198 y 0,308 a 0,070 y 0,091. Hay menos dirección común y mayor concentración de distancias. Se eliminarían filas idénticas antes de buscar vecinos. No hubo duplicados ni empates entre las dos primeras distancias en 2024. TwoNN usa el inverso de la media de log(r₂/r₁). Levina–Bickel agrupa los logaritmos de rₖ/rⱼ para j menor que k y toma el inverso de su media. En R, TwoNN da 17,96 y 17,07. En Y da 16,65 y 15,64, mientras LB10 da 20,30 y 19,04 y LB20 da 22,20 y 19,82. Son estimaciones sensibles a la escala local y a la hipótesis de densidad local uniforme. Ninguna identifica el número de predictores del VaR.

![Dimensión local](../results/var_btc_cpu/m2_2025/geo/fig04.svg)

### Comparación sobre la misma representación corregida

Para una base ortonormal V, los residuos y la proyección son ortogonales. Por Pitágoras el error cuadrático relativo es 1 − ‖CV‖²/‖C‖² en norma de Frobenius. Incluye el caso V = w. Para el filtro se reconstruye sobre w con la puntuación filtrada y la media de entrenamiento, sin atribuirle optimalidad PCA. En periodos posteriores se mantiene el centro de 2024. La retención entonces mide energía respecto de ese centro.

| Y en 2024 | Retención Llama / Gemma | Vecinos compartidos Llama / Gemma |
|---|---:|---:|
| Eje | 1,46 / 1,78 % | 3,42 / 4,05 % |
| Eje filtrado | 0,44 / 0,52 % | 2,78 / 2,43 % |
| PCA 4 | 22,17 / 30,53 % | 19,98 / 21,17 % |
| PCA 16 | 40,71 / 48,82 % | 45,28 / 44,10 % |
| PCA 64 | 62,80 / 69,47 % | 67,63 / 68,23 % |
| Completa | 100 / 100 % | 100 / 100 % |

El error usa todos los titulares. Las comparaciones por pares usan una muestra aleatoria común de 600 por año, 179.700 pares dependientes por año. Se comparan las distancias euclídeas con estrés relativo y Spearman, los cosenos centrados con error absoluto y Spearman, y las matrices de Gram doblemente centradas con CKA lineal (producto interno normalizado). La confianza penaliza intrusiones según su rango original y la continuidad penaliza vecinos perdidos según su rango proyectado, con 10 vecinos. El eje da Spearman de distancias de 0,121 y 0,237 y CKA de 0,200 y 0,360. El coseno unidimensional solo distingue signos. Con filtro apenas el 8,57 % de pares tiene coseno definido en 2024. Los empates en el décimo vecino superan el 71 % tras filtrar. Su desempate por orden estable hace frágil esa fila.

![Reconstrucción](../results/var_btc_cpu/m2_2025/geo/fig05.svg)
![Coseno](../results/var_btc_cpu/m2_2025/geo/fig06.svg)
![Vecinos](../results/var_btc_cpu/m2_2025/geo/fig07.svg)

## 3. Qué contenido sobrevive

Se reprodujo el muestreo anterior sobre los primeros 9.908 titulares y se verificó la huella de la lectura mezclada del asistente anterior al contraste. Se excluye el refuerzo de 100. En el estrato principal de 200 hay 116 casos claros en 106 fechas, 13 mixtos y 71 sin dirección. Los claros incluyen 42 deterioros vigentes o realizados, 34 avances, 12 expectativas bajistas y 28 alcistas. Es una lectura interna sin puntuaciones visibles, no una validación humana externa. Los estratos por fuente y año no representan prevalencias poblacionales.

| AUC de ordenar deterioro por encima de mejora | Llama | Gemma |
|---|---:|---:|
| Eje, 116 | 0,749 | 0,677 |
| Eje sin vocabulario de calibración, 65 | 0,685 | 0,552 |
| Filtro, 116 | 0,587 | 0,559 |
| Eje, 40 prospectivos | 0,771 | 0,690 |
| Filtro, 40 prospectivos | 0,743 | 0,689 |

La referencia histórica para Qwen da 0,830 en los 116 y 0,777 en los 65. El contraste original con TF-IDF en 116 daba +0,063 con intervalo [−0,024, 0,151]. Son resultados recuperados, sin recalcular ni probar superioridad entre modelos.

Se remuestrearon 5.000 veces las fechas de lectura con reemplazo, conservando juntas las noticias del día y el emparejamiento entre métodos. Los intervalos percentiles del 95 % para filtro menos eje son [−0,249, −0,076] y [−0,208, −0,023] en 116. En los 40 prospectivos son [−0,157, 0,091] y [−0,149, 0,138]. El filtro busca un horizonte específico y suprime deliberadamente muchos casos realizados. La caída global no demuestra que perjudique a la población prospectiva. Los intervalos son descriptivos, sin corrección por búsqueda ni dependencia entre días.

![Dirección](../results/var_btc_cpu/m2_2025/geo/fig08.svg)

**Colisiones.** Entre titulares de signo contrario, el filtro produce un empate exacto en 53,76 % de pares. Antes no hubo empates exactos, pero el vecino escalar más próximo tenía sentido opuesto en 35,34 % y 48,28 % de casos. Para horizonte, el vecino de Y discrepa en 25,86 % y 23,28 % frente a 34,48 % y 35,34 % en el eje. Los empates de primer vecino se promedian.

Para comparar espacios sin entrenar clasificadores usamos además la AUC de distancia, probabilidad de que un par entre grupos esté más lejos que un par del mismo grupo, con medio crédito por empates. Esta prueba no orienta un eje. En dirección, PCA 4 da 0,497 y 0,493 frente a 0,561 y 0,524 en el eje. Recuperar geometría global no garantiza recuperar dirección.

En 2025–2026, excluidas las palabras semilla, se emparejaron marcadores con igual número de controles por año y medio. Se hallaron 157 coincidencias de deterioro, 176 de recuperación, 60 de estabilidad, 19 de incertidumbre, 598 prospectivas, 290 de pasado, 75 de liquidaciones, 2 de crisis de liquidez, 107 regulatorias, 9 de posibles ventas institucionales, 41 de ataques, 95 tecnológicas y 155 macroeconómicas. Son expresiones inglesas imperfectas y solapadas. Para macro la AUC de distancia pasa de 0,635 a 0,523 al proyectar Llama y de 0,519 a 0,506 en Gemma. No inferimos discriminación fiable con dos coincidencias de liquidez. Las reglas no validan hechos, negaciones ni causalidad.

## 4. Cuánto se diluye en el día

Se separó la suma de cuadrados centrada en variación dentro de cada fecha y entre fechas. La fracción entre fechas es Σ nₜ‖mediaₜ − media‖² / Σ‖xᵢ − media‖². La identidad se obtiene al anularse en cada día la suma de desviaciones respecto de su media. Da el mismo peso a cada titular. Esta descomposición y la razón de extremos siguiente usan denominadores distintos.

| Etapa en 2026 | Llama | Gemma |
|---|---:|---:|
| Variación de Y entre días | 7,50 % | 7,66 % |
| Variación de Y sobre el eje, centrado anual | 1,11 % | 1,79 % |
| Variación del eje entre días | 10,64 % | 9,00 % |
| Eje y promedio sin filtro respecto de Y | 0,118 % | 0,161 % |
| Energía sin centrar de g respecto de z | 21,07 % | 20,26 % |
| Variación de g entre días | 7,28 % | 6,82 % |

El filtro es una máscara y cambia la media. Por ello se informa su energía aparte. Los porcentajes de variación dentro del año no se multiplican por esa energía. La fecha de cada observación y la máscara pueden aportar información adicional al eje.

En 314 días con señal en 2026, la mediana de |media|/máximo absoluto fue **8,31 % y 7,76 %**, frente a 12,88 % y 12,50 % en 2024. Con m valores activos entre n, la razón diaria se factoriza exactamente en (m/n) × (Σ|g|/(m max|g|)) × (|Σg|/Σ|g|). Las medias geométricas de esos factores en 2026 fueron 0,201 × 0,641 × 0,502 para Llama y 0,201 × 0,658 × 0,469 para Gemma. Sus productos dan 6,45 % y 6,19 %, respectivamente. El primer factor cuantifica el efecto directo del denominador.

![Agregación](../results/var_btc_cpu/m2_2025/geo/fig09.svg)

De las 12 expectativas bajistas de la referencia, pasan 9. La media diaria tiene menor magnitud que el titular en 9 de 9 casos para Llama y 8 de 9 para Gemma. El signo cambia en 2 y 3. Esto documenta dilución de puntuaciones en casos interpretables. El titular más extremo no es necesariamente el más pertinente ni el más acertado.

| Agregación de g en 2026 | Mediana de la razón Llama / Gemma | Precaución |
|---|---:|---|
| Media de medias por fuente | 7,26 / 7,19 % | Igualar medios no elimina ceros |
| Máximo con signo | 100 / 100 % | Favorece deterioro por construcción. Invierte el signo dominante en 23 / 27 % |
| Mediana | 0 / 0 % | Más del 99 % de días activos da cero |
| Percentil 90 | 8,97 / 7,49 % | Asimétrico |
| Saliencia fija | 17,82 / 19,08 % | Amplifica también errores extremos |

La saliencia usa softmax de |g| dividido por la desviación del eje en 2024. Es un contraste simétrico de magnitud sin etiquetas ni parámetros ajustados para relevancia. No equivale a atención aprendida. El archivo de agregaciones también conserva las variantes sin máscara. No se seleccionó un ganador con 2026.

## 5. Qué respalda la literatura

[Referencias verificadas en BibTeX](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/geo/referencias.bib). Se registra el DOI editorial donde se verificó y la ficha o el artículo en los demás casos. La revisión distingue qué variable se predijo y qué se validó.

| Fuente | Hallazgo y límite de transferencia |
|---|---|
| [Teng y Chiou, 2026](https://doi.org/10.1016/j.frl.2026.110976), Finance Research Letters | Volatilidad realizada de Bitcoin en intervalos de 30 minutos. Una rama recurrente financiera recibe una corrección residual por atención cruzada con opción de omitir noticias. Las mejoras fuera de muestra son pequeñas y significativas en h = 2. La fusión directa perjudica el resultado y hay un control Text-HAR. Motiva separar rutas y permitir corrección nula. No valida VaR diario |
| [Kang et al., 2024](https://doi.org/10.1016/j.procs.2024.08.258), Procedia Computer Science | Sentimiento de titulares con ChatGPT, VaR simulado y regresión KNN. Reportan mejora con sentimiento. La predicción de un VaR simulado no verifica cobertura y pérdida sobre retornos observados |
| [Sapkota, 2022](https://doi.org/10.1016/j.irfa.2022.102183), IRFA | HAR con diccionarios y 17.490 noticias. Encuentra efectos a distintos horizontes sobre volatilidad. Justifica mantener controles léxicos |
| [Buse, Görgen y Schienle, 2025](https://doi.org/10.1016/j.ijforecast.2024.12.002), IJF | Bosques cuantílicos en 105 criptomonedas, con ventajas especialmente en inestabilidad. Evidencia sobre VaR, sin atribución a embeddings |
| [Tishby et al., 1999](https://mlanthology.org/misc/1999/tishby1999misc-information/) y [Bengio et al., 2013](https://doi.org/10.1109/TPAMI.2013.50) | Marco teórico de compresión respecto de un objetivo y revisión de aprendizaje de representaciones. El espectro no estima información mutua con la cola |
| [Roy y Vetterli, 2007](https://infoscience.epfl.ch/entities/publication/f3c74b8f-1cad-43ed-8696-04b318d58703), [Facco et al., 2017](https://doi.org/10.1038/s41598-017-11873-y) y [Levina y Bickel, 2004](https://proceedings.neurips.cc/paper/2004/file/74934548253bcab8490ebd74afed7031-Paper.pdf) | Entropía espectral, cocientes de vecinos y verosimilitud local. Miden propiedades diferentes de nubes de puntos, sin determinar suficiencia predictiva |
| [Ethayarajh, 2019](https://doi.org/10.18653/v1/D19-1006), [Venna y Kaski, 2001](https://doi.org/10.1007/3-540-44668-0_68) y [Kornblith et al., 2019](https://proceedings.mlr.press/v97/kornblith19a.html) | Anisotropía empírica de estados contextuales, evaluación de vecindarios y CKA para similitud de representaciones. Una geometría parecida puede ocultar desacuerdo local |
| [Ilse et al., 2018](https://proceedings.mlr.press/v80/ilse18a.html) y [Tsai et al., 2019](https://doi.org/10.18653/v1/P19-1656) | Atención en conjuntos con etiqueta global y atención cruzada en secuencias multimodales. Evidencia empírica en clasificación de bolsas y tareas multimodales ajenas al VaR. Los pesos no prueban causalidad |
| [Méndez-Civieta et al., 2022](https://doi.org/10.1016/j.chemolab.2022.104533) | fPQR extiende PLS a cuantiles mediante reducción supervisada. Su validación metodológica no demuestra estabilidad de direcciones con pocas excepciones financieras |

## 6. Viabilidad matemática

Son diseños comparables sobre representaciones congeladas, no recuentos de los artículos. Sea N el número diario de titulares, d el ancho, h = 8, r = 4, k = 4 y una consulta financiera escalar. Salvo la última fila se omiten sesgos. Se cuenta una salida compartida. La tabla da parámetros entrenables en orden Qwen / Llama / Gemma. No se entrenó ninguna alternativa.

| Diseño | Parámetros | Coste por día tras fijar bases | Riesgo con 365 días |
|---|---:|---|---|
| PCA k y cabeza lineal | 4 / 4 / 4 | O(Ndk) | Pocos coeficientes, componentes ajenos al objetivo |
| Proyección lineal penalizada | 1.536 / 2.048 / 2.304 | O(Nd) | Sin penalización hay direcciones no identificadas. La regularización reduce grados efectivos |
| Atención lineal y lectura | 3.072 / 4.096 / 4.608 | O(Nd) | Dos vectores de d, pesos sensibles a extremos |
| Cruzada, claves y valores d×h, consulta y salida h | 24.592 / 32.784 / 36.880 | O(Ndh) | Capacidad alta, simetrías entre factores |
| MIL con codificador d×h y dos vectores h | 12.304 / 16.400 / 18.448 | O(Ndh) | Una etiqueta por día para muchos titulares |
| Cruzada con base compartida d×r y dos mapas r×h | 6.224 / 8.272 / 9.296 | O(Ndr + Nrh) | Menor coste, aún más parámetros que días |
| Residual 4→8→1 con sesgos | 49 / 49 / 49 | O(Ndk + kh) | No linealidad con pocos episodios de cola |

El CSV de costes informa p/365 y bytes FP32 por modelo. El corpus completo requeriría 64,8 / 86,4 / 97,1 MiB para una matriz. Los pesos ocupan 4p bytes más 4dk cuando se retiene la base PCA, excluido el centro. La columna de entrada y salida aproxima un búfer por titular de d más k, d, d, 2h, h, r+2h u h valores respectivamente. Es un presupuesto de trabajo, no un pico medido. No incluye gradientes, optimizador, parámetros del LLM ni la SVD inicial. El cociente p/n no certifica potencia. Bajo calibración nominal se esperarían 18,25 y 3,65 excepciones en 365 días al 95 y al 99 %. La pérdida usa todos los días, con poca información directa sobre episodios raros.

![Complejidad](../results/var_btc_cpu/m2_2025/geo/fig10.svg)
![Dimensiones y días](../results/var_btc_cpu/m2_2025/geo/fig11.svg)

Cada diseño admite pérdida cuantílica mediante una salida común que multiplique ambos cuantiles base por 1 + 0,10 tanh(f). El factor es estrictamente positivo y conserva el orden inicial, incluso para cuantiles negativos. Permite corrección nula, pero restringe cambios del cociente entre cuantiles. Es una propuesta, sin reestimar el modelo anterior.

## 7. Decisión para el componente textual

**Candidata mínima de dos dimensiones.** Conservar por separado la media del eje en titulares modales y en los demás. Si falta un grupo usar cero y registrar su ausencia. Controlar en todas las ramas el volumen y la proporción modal π. Así se puede reconstruir exactamente la serie anterior como π por la primera media y el promedio libre como π por la primera más (1−π) por la segunda. La separación representa lenguaje modal y complementario, sin equipararlo a futuro y pasado verdaderos. Con un coeficiente por canal habría 2/365 parámetros por día además de controles comunes. La motivación es recuperar una descomposición identificable, no haber encontrado una dimensión óptima.

![Arquitectura propuesta](../results/var_btc_cpu/m2_2025/geo/fig12.svg)

| Pregunta | Decisión |
|---|---|
| ¿Se pierde geometría? | Sí. El eje descarta más del 98 % de varianza corregida en ambos modelos disponibles en 2024 |
| ¿Queda contenido financiero? | Sí, ordenación descriptiva de dirección, más débil sin anclas. Falta referencia externa y no se infiere poder predictivo |
| ¿Se diluyen extremos? | Sí, por ceros, magnitudes diferentes y compensación de signos. Falta medir qué extremos importan para el VaR |
| ¿Cuántas dimensiones? | Dos canales como candidata mínima. PCA 4 sería un control geométrico de baja capacidad, sin garantía financiera |
| ¿Qué adaptar? | La ruta residual de Teng y Chiou con corrección positiva y posibilidad de ignorar texto. La adaptación lineal aún carece de validación |
| ¿Ampliar el corpus? | Para confirmar estabilidad al 99 % conviene ampliar días y episodios independientes. Más titulares de los mismos días no aumentan la muestra diaria |
| ¿CryptoBERT? | Aplazar. El diagnóstico muestra pérdidas posteriores al encoder que cambiarlo no resuelve por sí solo |
| ¿Conservar los tres? | Sí, congelados. Recuperar el archivo original de Qwen antes de compararlo por titular |
| ¿Qué demostraría aporte incremental? | Congelar antes de observar un periodo intacto los controles financieros, diccionario, volumen, cobertura y TF-IDF. Comparar adición de cada LLM frente al mismo control y una alternativa léxica de capacidad equivalente. Exigir menor pérdida cuantílica pareada, incertidumbre por bloques, control de multiplicidad, cobertura y calibración dinámica aceptables. Distinguir sustitución léxica de adición genuina |

Los coeficientes históricos iguales (0, 0,10, 0) sitúan la corrección en el límite común. Con predictores diferentes producen factores diferentes. No identifican por sí solos la causa del resultado. Mantener los resultados desfavorables y reservar 2027. El siguiente paso defendible es validar externamente los dos canales y su cobertura, antes de decidir sobre otra estimación.
