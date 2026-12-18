# M2. ¿Qué representación de Qwen conviene evaluar?

**Artículo textual sobre Bitcoin · 18 de diciembre de 2026 · Revisión dirigida y auditoría local**

La primera opción para un piloto es extraer un vector por titular sin generar texto. Comparar el estado final del último token con el promedio de estados finales de los tokens del titular en la misma pasada. El primero dispone del contexto precedente completo. El segundo puede amortiguar el efecto de una terminación particular, aunque los primeros tokens carecen del contexto posterior. La comparación sigue pendiente.

El [diagnóstico de P3](diagnostico_contextual.md) mostró que 72 de 80 decisiones variaban con las opciones y que el extractor devolvía listas vacías en 24 titulares. La ruta vectorial elimina la elección A/B y evita duplicar la cita. Sigue siendo sensible a redacción, fuente, cifras y puntuación. P3 queda congelado como antecedente. Ninguna propiedad del vector garantiza una reducción de la pérdida cuantílica.

## Antecedentes y alcance de la búsqueda

Revisión narrativa dirigida en fuentes editoriales, ACL Anthology, PMLR, arXiv y documentación del modelo. Se combinaron Bitcoin, news headlines, sentiment, embeddings, VaR, tail risk, quantile forecasting, decoder pooling, option order y look-ahead bias. Se eligieron estudios que identifican el objetivo y el método, separando predicción financiera y evaluación lingüística. Parte de la consulta se basó en los resúmenes disponibles. No se realizó metaanálisis ni búsqueda exhaustiva. Los enlaces conducen a los trabajos, no a datos privados.

| Trabajo | Evidencia y límite para este artículo |
|---|---|
| [ChatGPT-based Sentiment Analysis and Risk Prediction in the Bitcoin Market, 2024](https://doi.org/10.1016/j.procs.2024.08.258) | Antecedente más próximo. Combina titulares BTC, sentimiento de ChatGPT, VaR calculado por Monte Carlo y KNN con y sin sentimiento. Reporta mejora. Predecir una medida simulada y evaluar un cuantil del retorno realizado son tareas distintas. |
| [Zou y Herremans, PreBit, 2023](https://doi.org/10.1016/j.eswa.2023.120838) | Fusiona vectores FinBERT de Twitter y variables de mercado para movimientos extremos de BTC. Motiva comparar modalidades, pero la clasificación de extremos no evalúa cobertura ni pérdida cuantílica. |
| [Cao, Choo y Matemilola, 2025](https://www.sciencedirect.com/science/article/pii/S1059056025005660) | Incorpora sentimiento de titulares a modelos híbridos de VaR en mercados bursátiles. Cambian el mercado y el estimador. |
| [Adämmer, Prüser y Schüssler, 2025](https://doi.org/10.1016/j.ijforecast.2024.05.007) | Investiga el aporte incremental de noticias a cuantiles macroeconómicos frente a indicadores convencionales. Motiva evaluar el contenido sobre controles fuertes. |
| [Chen et al., 2026, prepublicación](https://arxiv.org/abs/2602.12490) | Integra noticias y mercado con un Transformer para CoVaR estadounidense. El condicionamiento al estrés de otro activo cambia el objeto de estudio. |
| [Wei et al., ACL 2024](https://aclanthology.org/2024.findings-acl.333/) | Separa sesgos de token y orden. Da fundamento al contraste de P3, sin cuantificar nuestro sesgo. |
| [Zhao et al., ICML 2021](https://proceedings.mlr.press/v139/zhao21c.html) | Ajusta preferencias con entradas sin contenido. Posible control de calibración si se retoma P3. Depende de cómo se defina la entrada neutra y no restituye por sí solo la discriminación. |
| [Schick y Schütze, EACL 2021](https://aclanthology.org/2021.eacl-main.20/) | Relaciona palabras de respuesta y clases. Un verbalizador semántico requiere controlar frecuencia, longitud y tokenización. Su estudio usa otro régimen de aprendizaje. |
| [Springer et al., Echo Embeddings](https://arxiv.org/abs/2402.15449) | La atención causal limita el contexto disponible al principio de la secuencia. Repetir el texto aporta contexto en la segunda copia. Se reserva por coste y cambio de entrada. |
| [Pooling and Attention, 2024](https://arxiv.org/abs/2409.02727) | Las ventajas dependen de la tarea y el entrenamiento. Justifica contrastar resúmenes simples sin declarar un ganador universal. |
| [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115), [modelo utilizado](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) y [Qwen3 Embedding](https://arxiv.org/abs/2506.05176) | El modelo local es un generador causal ajustado a instrucciones. La familia especializada en vectores usa entrenamiento propio. Sus resultados no se transfieren automáticamente al modelo local. |
| [Jolliffe, 1982](https://academic.oup.com/jrsssc/article/31/3/300/6985100) | Una componente con poca varianza puede tener información predictiva. La primera componente ofrece parsimonia, sin garantía de relevancia para la cola. |
| [Glasserman y Lin](https://arxiv.org/abs/2309.17322) | Advierte sobre conocimiento posterior y distracción al usar modelos en noticias históricas. Separar el calendario de noticias del posible solapamiento con el preentrenamiento. |

No se identificó en estas fuentes una validación directa de Qwen2.5-1.5B-Instruct congelado para el VaR de BTC a un día frente a CAViaR con volumen y diccionario. La contribución defendible sería medir esa diferencia, evitando afirmar prioridad absoluta.

## Auditoría de la copia local

La revisión 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 tiene 28 bloques, ancho 1536, 12 cabezas de consulta y dos de claves y valores. La cabecera de los pesos contiene 338 tensores y la matriz de entrada BF16 tiene 151936 filas por 1536 columnas. Se verificaron las huellas de configuración y pesos y se inspeccionó la implementación local de Qwen2. El modelo base aplica normalización final antes de que la cabeza de lenguaje produzca logits. Se propone leer last_hidden_state del modelo base en modo evaluación, sin gradientes ni caché. No usar las filas de la matriz de entrada como vectores contextualizados.

[Código, huellas y comprobaciones](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_preparacion/representaciones). Se ejecutaron nueve pruebas de reducción con matrices sintéticas. Quedan pendientes la inferencia, la comprobación numérica de lotes reales y el pronóstico.

## Protocolo propuesto para decidir si continuar

1. Reservar 32 titulares adicionales de las 2077 noticias de entrenamiento, excluyendo los 24 examinados. Tomar ocho por cruce de medio (Yahoo o NewsBTC) y presencia de la palabra price. Ordenar por SHA-256 de la cadena M2-REP-1701- seguida del identificador, sin consultar retornos. Comprobar disponibilidad de los cuatro estratos antes de inferir. Es una muestra diagnóstica deliberadamente balanceada.
2. Tokenizar el titular íntegro sin conversación, instrucciones, etiquetas, fecha, EOS añadido ni truncamiento. Registrar padding y longitud. Usar una pasada para ambas reducciones. Convertir a float32, excluir relleno y normalizar cada vector por su norma L2. Detener ante textos vacíos, errores de forma, normas nulas o valores no finitos.
3. Para separar contexto de vocabulario, preparar además ocho grupos artificiales independientes con cuatro variantes de cada enunciado sobre BTC. Mantener sujeto y estilo cambiando caída, recuperación explícita, estabilidad e información sin precio realizado. Separar estos controles del corpus. Variar puntuación y redacción sin cambiar el significado. Conservar los pares y sus relaciones esperadas antes de inferir. Sin calificación humana masiva.
4. Medir distancia coseno. Por grupo comparar la mediana entre variantes de significado distinto con la mediana de paráfrasis del mismo significado. Informar específicamente estabilidad frente a ausencia. Exigir separación positiva en al menos seis de ocho grupos para ambos diagnósticos. Es una regla operativa propuesta, sin interpretación de significancia estadística. En titulares reales revisar norma, similitud por fuente, longitud, cifras, puntuación y estabilidad ante relleno. Comprobar que la variación numérica al procesar por lotes sea menor que la separación semántica. Una prueba fallida bloquea el escalado.
5. Priorizar el último token si pasa los controles. Considerar la media si solo ella los supera. Si ambas fallan, detenerse y documentar el motivo. No buscar retrospectivamente la mejor de 28 capas. No usar 2025 para elegir la reducción.

## Cómo llegaría al VaR si supera el piloto

Para el día UTC t promediar los vectores normalizados de titulares disponibles bajo el filtro temporal de [Media Cloud](mediacloud_btc.md). Agregar antes de ajustar PCA da el mismo peso a cada día con noticias. Ajustar el centrado y la primera dirección principal exclusivamente con días del entrenamiento inicial que tengan noticias. Fijar orientación haciendo positiva la carga de mayor valor absoluto y congelar esa base durante la evaluación. Aplicar la misma proyección al vector diario. El signo es convencional, sin interpretación automática de deterioro. Para días sin titulares usar la proyección del centro, igual a cero, manteniendo el conteo de M1. Una descarga fallida es un error. Evaluar por separado la sensibilidad a los días vacíos.

Con 253 fechas objetivo iniciales, el rango de una matriz diaria centrada es como máximo 252. Añadir 1536 variables directamente sería inviable para el CAViaR actual. Una sola componente iguala la cantidad de regresores textuales de M2 y M1-D. Inspeccionar la asociación de la componente con volumen, diccionario, fuente y longitud. Una componente dominada por el medio de publicación exige cautela. Si falla, solo se habrá evaluado esta reducción concreta.

Conservar la nomenclatura de [preparación M2](preparacion_m2.md). M0 usa mercado, M1 suma volumen y [M1-D](m1d_mc.md) añade el diccionario. Denotar por Q la componente diaria de Qwen.

| Contraste | Pregunta |
|---|---|
| M2 = M1 + Q frente a M1 | ¿Aporta el vector sobre volumen y mercado? |
| M2 frente a M1-D | ¿Conviene sustituir el diccionario por el vector? |
| M1-D + Q frente a M1-D | ¿Queda información incremental después de controlar también el diccionario? |

El tercero es indispensable para sostener la afirmación más fuerte. Mantener CAViaR SAV, pronóstico t+1, mismos orígenes, ventana expansiva y reestimación mensual. Usar los cuantiles inferiores 0,05 y 0,01 del retorno. Para cada fecha restar a la pérdida cuantílica del control la del modelo ampliado. Una media positiva favorece la ampliación. Reportar intervalos emparejados por bloques, excepciones, dependencia de excepciones y cruces de cuantiles. No declarar mejora basándose solo en el signo de la media.

Los 365 objetivos de 2025 ya intervinieron en el desarrollo de los controles. Su uso seguirá siendo retrospectivo. Una evaluación confirmatoria necesitará un periodo nuevo, posterior a la disponibilidad del modelo y sin consulta previa para elegir especificaciones. El piloto propuesto no incluye procesamiento masivo ni uso de Colab.
