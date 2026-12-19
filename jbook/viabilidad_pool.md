# ¿Qué agregación de noticias es viable con 365 días?

**Auditoría matemática y estadística del componente textual de Bitcoin · 19 de diciembre de 2026**

La media diaria sobre el eje congelado es la referencia más estable frente a retirar un titular. La ponderación por magnitud es calculable con el mismo número de coeficientes si se fija de antemano. La atención cruzada escalar concentra el peso durante el estrés y se solapa en gran parte con una interacción simple. No se justifica entrenar una capa densa con estos 365 días. No se estimó ningún efecto sobre el VaR.

[Resultados y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/viabilidad_pool) · [Piloto de dos canales](canales_diarios.md) · [Geometría y referencias](auditoria_geometrica.md)

## Qué se evaluó

Se estudia la agregación de titulares por día. El promedio de tokens dentro de cada titular permanece intacto. Se verificaron las huellas de matrices, corpus, predictores y pronósticos originales. Se reprodujo la transformación tipográfica y el eje direccional de 2024 con las fórmulas congeladas, sin optimizar pesos ni usar respuestas financieras. La señal modal histórica se reconstruyó con error máximo por debajo de 10⁻¹⁵. Se usaron los 2.077 titulares de referencia de 2024 y los 3.845 de 2025 para las 365 fechas objetivo de enero a diciembre de 2025. La fecha objetivo es publicación más un día. Las comprobaciones de integridad incluyen archivos multianuales, pero ninguna estadística del piloto usa la evaluación de 2026 o la reserva de 2027.

Los cálculos empíricos corresponden a Llama y Gemma. Para Qwen solo se comparan dimensiones y costes teóricos. La serie agregada no permite variar los pesos por titular. Se usan las noticias de ambos canales previos y se controla la proporción modal. La media histórica filtrada y la media de todos los titulares son distintas.

### Tres reglas sin entrenamiento

Sea zᵢ la proyección del titular dividida por la desviación típica poblacional de su eje en 2024 (0,12073 Llama y 0,13342 Gemma). Se conserva el origen y el signo positivo indica deterioro. Sₜ es el percentil histórico de la desviación típica móvil de 20 retornos logarítmicos hasta t−1, calculado frente a ventanas anteriores desde el 23 de abril de 2024, con rango medio en empates. Se define sₜ = 2Sₜ − 1.

Para los tres métodos, la señal es la suma ponderada de zᵢ. En días sin noticias se asigna cero y se registra volumen nulo.

| Regla | Pesos normalizados por día | Interpretación |
|---|---|---|
| Mean Pooling | 1/N | Un voto por titular |
| Attention Pooling fija | softmax(β por valor absoluto de zᵢ) | Mayor peso a movimientos textuales de ambos signos |
| Cross-Attention escalar fija | softmax(2Sₜ por β por valor absoluto de zᵢ) | Consulta financiera 2Sₜ, clave de magnitud y valor con signo |

Se eligió β = 1 como escala descriptiva y 0,5 y 2 para sensibilidad, sin seleccionar por rentabilidad. En Cross, S = 0 da la media, S = 0,5 da Attention y S = 1 duplica la intensidad de Attention. Esta formulación de una consulta cambia la concentración, pero nunca invierte el orden de relevancia. Una red entrenada podría aprender otras claves. Los resultados empíricos se limitan a estas reglas.

## Soporte estadístico de las colas

Se contaron excepciones en los pronósticos ya archivados de AS_M2-L mediante retorno inferior al cuantil. Las expectativas nominales son días por probabilidad de cola. No se calcularon nuevos pronósticos ni pérdidas de candidatos.

| Grupo | Días | Con dos o más titulares | Excepciones 95 % | Excepciones 99 % |
|---|---:|---:|---:|---:|
| Total | 365 | 362 | 21 de 18,25 esperadas | 6 de 3,65 esperadas |
| Estrés, S ≥ 0,75 | 50 | 49 | 3 | 2 |
| Resto | 315 | 313 | 18 | 4 |

Un día carece de noticias y dos tienen una sola. En esos tres días las tres reglas coinciden necesariamente. De las excepciones, 19 al 95 % y 5 al 99 % permiten variar los pesos. En estrés son solo 2 y 1, respectivamente. Las excepciones de ambos niveles se superponen. No se suman como episodios independientes. El percentil es expansivo, por lo que el grupo de estrés no tiene que contener una cuarta parte exacta de 2025.

Toda la muestra contribuye a la pérdida cuantílica. Estos conteos describen la escasez de realizaciones de cola, sin definir un tamaño mínimo universal ni una potencia estadística. El remuestreo no crea episodios nuevos.

## Identificación y coste

| Variante hipotética | Qwen | Llama | Gemma |
|---|---:|---:|---:|
| Agregación fija y un coeficiente textual | 1 | 1 | 1 |
| Atención con intensidad libre y coeficiente textual | 2 | 2 | 2 |
| Media de vectores y lectura lineal de dimensión d | 1.536 | 2.048 | 2.304 |
| Attention con vectores de puntuación y lectura, 2d | 3.072 | 4.096 | 4.608 |
| Cross con ancho 8, dos mapas d×8, consulta escalar y lectura, 16d + 16 | 24.592 | 32.784 | 36.880 |

Los recuentos excluyen seis controles comunes y sesgos adicionales. Son alternativas de diseño, no parámetros entrenados. Las reglas fijas tienen cero parámetros de agregación. Con el eje disponible cuestan O(N) por día y O(N) de memoria al materializar las puntuaciones. Con vectores originales, la media y Attention densa cuestan O(Nd) y Cross de consulta única O(Nd·8). Guardar p pesos FP32 requiere 4p bytes, sin activaciones ni optimizador. La evaluación de todas las eliminaciones por fuerza bruta cuesta O(N²) sobre escalares.

La matriz de medias de vectores originales en los 364 días con noticias tiene rango 364 en ambos modelos. Por rango y nulidad hay al menos 1.684 direcciones indistinguibles de lectura en Llama y 1.940 en Gemma. En Attention densa, incluso fijando los pesos de agregación, una lectura libre de d componentes sigue subidentificada. En Cross lineal, la consulta y las claves admiten reescalas recíprocas y los valores y la lectura admiten cambios de base. El número de parámetros nominales no equivale a grados efectivos. Una penalización elegiría una solución bajo supuestos adicionales.

### Diseños pequeños

Se incluyeron constante, estado s, log(1+N), proporción modal, diccionario financiero y TF-IDF. Se estandarizaron las columnas no constantes únicamente para medir condicionamiento. Para un futuro factor común de corrección de los dos cuantiles, cada fecha produce dos filas proporcionales al mismo vector de covariables. La matriz de Gram equivale a ponderar cada fila por la norma euclídea de los dos cuantiles base. Esto deja el rango intacto y evita contar 730 días. Una corrección común estrictamente positiva preservaría su orden.

| Diseño con controles | Rango / columnas | Condición Llama | Condición Gemma |
|---|---:|---:|---:|
| Mean | 7/7 | 1,67 | 1,61 |
| Attention | 7/7 | 1,64 | 1,59 |
| Cross | 7/7 | 1,64 | 1,62 |
| Attention y derivada respecto a β | 8/8 | 4,00 | 3,84 |
| Cross y derivada respecto a β | 8/8 | 3,73 | 3,21 |
| Mean, Attention y Cross | 9/9 | 6,72 | 7,57 |
| Attention, s por Attention y Cross | 9/9 | 12,48 | 12,96 |

El rango se sostuvo al omitir cada trimestre. Se informa también el condicionamiento ponderado y la palanca máxima en rango.csv. Una palanca ponderada de aproximadamente 0,27 en las versiones fijas con siete columnas, frente a 7/365 de promedio, advierte que el rango completo no garantiza influencia uniforme.

Para F = Σwᵢzᵢ, la derivada respecto a β es la covarianza ponderada entre z y su magnitud multiplicada por la consulta. Se verificó con diferencias centrales. Si la contribución fuese bF(β), la derivada respecto a β sería b por esa derivada. **Cuando b = 0, β no está identificado.** La tabla estudia la geometría local a β = 1 con b distinto de cero. No prueba unicidad de una solución de pérdida cuantílica ni justifica aprender la intensidad seleccionándola sobre 2025.

## ¿Qué añade condicionar por volatilidad?

Se proyectó la columna Cross estandarizada sobre el espacio de los controles, un comparador y el producto del comparador por s. Se usó una base QR sin respuesta financiera. La razón entre la energía ortogonal restante y la energía total mide variación linealmente diferenciada.

| Comparador con interacción | Llama | Gemma |
|---|---:|---:|
| Mean | 19,92 % | 14,84 % |
| Attention | 3,51 % | 2,99 % |

Con Attention y su interacción, al excluir un trimestre queda entre 2,47 % y 4,72 % en Llama y entre 2,40 % y 3,51 % en Gemma. La proximidad tiene una explicación matemática. Alrededor del estado de referencia s = 0, Cross equivale en primer orden a Attention más s por la sensibilidad de la atención a su intensidad, para β = 1. Esa sensibilidad no tiene por qué ser proporcional a Attention. El solapamiento observado no es una identidad ni mide la proporción de información útil para el VaR.

![Solapamiento con interacciones](../results/var_btc_cpu/m2_2025/viabilidad_pool/solapamiento.svg)

## Concentración y sensibilidad

Para cada día con varios titulares se retiró cada uno por turnos, se normalizaron otra vez los pesos y se conservó el mayor cambio absoluto. Se resume la mediana de ese máximo diario en unidades de desviación típica del eje de 2024. El número efectivo es 1/Σwᵢ². No es un número de observaciones independientes.

| Modelo y método | Titulares efectivos, mediana | Peso máximo mediano | Cambio típico | Cambio en estrés |
|---|---:|---:|---:|---:|
| Llama Mean | 10,00 | 10,0 % | 0,169 | 0,201 |
| Llama Attention | 7,18 | 23,9 % | 0,366 | 0,422 |
| Llama Cross | 8,00 | 18,2 % | 0,261 | 0,621 |
| Gemma Mean | 10,00 | 10,0 % | 0,174 | 0,205 |
| Gemma Attention | 7,42 | 22,2 % | 0,363 | 0,389 |
| Gemma Cross | 8,25 | 16,5 % | 0,263 | 0,520 |

![Influencia de un titular](../results/var_btc_cpu/m2_2025/viabilidad_pool/sensibilidad.svg)

Al aumentar β de 0,5 a 2, la mediana de titulares efectivos de Attention baja de 9,12 a 3,98 en Llama y de 9,26 a 4,42 en Gemma. A intensidad uno Cross cambia el signo de la media en 22 y 24 de 362 días. En estrés el titular dominante recibe una mediana del 35,3 % y 34,7 % del peso. Esto puede amplificar un acontecimiento importante o un error de interpretación.

Se hicieron 5.000 remuestreos circulares pareados de los 365 días por longitud de bloque. En cada réplica se promedia la diferencia de máximos diarios solo sobre los días con varios titulares. Con bloques de 14 días, los intervalos percentiles del 95 % para la sensibilidad adicional frente a Mean se resumen en la tabla siguiente.

| Método | Llama | Gemma |
|---|---:|---:|
| Attention | +0,248 [0,221, 0,275] | +0,234 [0,215, 0,254] |
| Cross | +0,181 [0,118, 0,247] | +0,156 [0,109, 0,203] |

Los intervalos siguieron por encima de cero con bloques de 7 y 28 días. Describen sensibilidad de la agregación bajo la dependencia aproximada por bloques. No son intervalos de desempeño predictivo.

## Decisión

1. Mantener Mean sobre todos los titulares como referencia y conservar recuentos y cobertura modal. Es la regla menos sensible de las tres en esta muestra.
2. Si se autoriza después una comparación predictiva, contrastar la atención fija con la media y con el mismo tratamiento para TF-IDF. Mantener el mismo presupuesto de coeficientes y separar explícitamente el efecto del estado.
3. Reservar Cross escalar como contraste secundario frente a Attention y su interacción. No entrenar las versiones densas con este panel. Para estudiar el 99 % bajo estrés se necesitan más episodios independientes antes de atribuir valor a la ponderación adaptativa.

Esta auditoría no selecciona un ganador predictivo. No usó Colab, no ejecutó modelos de lenguaje, no reestimó CAViaR y no inició otro experimento.
