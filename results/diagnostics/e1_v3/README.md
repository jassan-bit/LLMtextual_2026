# E1 · Auditoría de V2 y controles de V3

**17 boletines de desarrollo · 29 ventanas por modelo · 87 respuestas históricas · 0 predicciones V3**

[Protocolo](../../../protocol/route63/structured_v3.md) · [Colab en CPU](../../../colab/E1_estructura_v3.ipynb) · [Artículo](../../../paper/llm_bitcoin.pdf)

| Archivo | Contenido |
|---|---|
| [diagnostic.json](diagnostic.json) | Controles de longitud, terminación, indicadores de revisión, consumos y remuestreo emparejado |
| [by_dimension.csv](by_dimension.csv) | Distribuciones en respuestas válidas, truncadas y totales por modelo y dimensión |
| [agreement.csv](agreement.csv) | Comparaciones exploratorias con cada lectura, por dimensión y agrupadas |
| [confusion.csv](confusion.csv) | Matrices de cinco filas de referencia y seis columnas de salida, incluidos los inválidos |
| [cpu.json](cpu.json) | Mediciones nativas de Colab, controles artificiales y retokenización de 38 registros cerrados |
| [scenarios.csv](scenarios.csv) | Proyecciones condicionales, sin importes facturados |

## Resultados observados en V2

| Modelo | Ventanas válidas, IC del 95 % | Documentos completos, IC del 95 % | Segundos | Memoria pico | Tokens de salida |
|---|---|---|---:|---:|---:|
| Qwen | 8/29 [14,8 %, 40,0 %] | 1/17 [0 %, 17,6 %] | 873,1 | 3,19 GiB | 27.859 |
| Llama | 2/29 [0 %, 16,7 %] | 0/17 [0 %, 0 %] | 528,7 | 2,61 GiB | 29.040 |
| Gemma | 28/29 [89,3 %, 100 %] | 16/17 [82,4 %, 100 %] | 415,6 | 6,28 GiB | 8.878 |

Se remuestrearon las 17 familias provisionales 10.000 veces con las ventanas de cada familia juntas, usando los mismos índices por modelo y semilla 1701. El intervalo degenerado de Llama refleja que la muestra no contiene ningún boletín completo. No permite afirmar una probabilidad poblacional nula. Los tres modelos no tienen un solo boletín completo en común. La diferencia pareada de completitud de Gemma frente a Qwen fue de 88,2 puntos porcentuales [70,6, 100]. Frente a Llama fue de 94,1 [82,4, 100].

## Lectura de las métricas

La coincidencia literal de las citas de las ventanas que pasaron el filtro fue 144/144 por construcción. En Gemma, 51 de 51 decisiones numéricas por ventana dejaron el campo de exposición en signos o un marcador vacío y 84 de 89 NE carecieron de un dato faltante léxico. La revisión automática detecta texto sin letras ni dígitos y los marcadores null, none y n/a. En 32 de 50 ceros detectó lenguaje de ausencia. Estas alertas pueden coincidir. Un nombre ausente de la oración citada admite paráfrasis o referencias indirectas. No se traduce automáticamente en alucinación.

Tras consolidar, Gemma cubrió 80 de 85 decisiones. En 39 asignó cero donde ambas lecturas marcaron NE y en otras 11 asignó cero frente al grado 1 de ambas. El único grado 1 predicho fue una señal de Mercado frente a NE en ambas. Los 19 o 20 aciertos condicionados proceden exclusivamente de NE. La lectura B fue asistida por IA y estuvo expuesta a A. Estos contrastes no constituyen una validación independiente.

La categoría positiva de evaluabilidad agrupa los grados 0–3. Los índices condicionados omiten la columna de inválidos y muestran el denominador. La exactitud penalizada conserva las 85 decisiones. La cobertura numérica y la abstención se calculan sobre todas las oportunidades. El micro-F1 de etiqueta única equivale a la exactitud condicionada. La macro sobre la unión usa solo clases presentes en la predicción o la lectura y no sustituye la macro de las cinco clases. Un valor vacío indica falta de soporte o de adjudicación. El kappa lineal requiere variación en ambos lados y se restringe a pares numéricos. MAE también excluye NE. Los intervalos se omiten si alguna réplica carece de denominador y se informa cuántas fallaron.

El [script de auditoría](../../../src/v3_diagnostic.py) usa las lecturas locales confirmadas. Las versiones públicas de los resultados contienen agregados. La puntuación primaria, el micro-F1 de episodios adjudicados, la fidelidad semántica y la tasa de alucinaciones siguen pendientes. La [guía de selección](../../../protocol/route63/selection_v3.md) separa este diagnóstico de la evaluación de los diez candidatos.

