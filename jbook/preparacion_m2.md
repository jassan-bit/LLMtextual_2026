# M2. Evidencia financiera contextual y VaR de Bitcoin

**Artículo de la rama textual · Revisión dirigida y auditoría de CPU · 18 de diciembre de 2026**

Se propone mantener Qwen2.5-1.5B-Instruct y P3 congelados como extractor de evidencia. CAViaR estimará los cuantiles. El objetivo es medir la contribución marginal de la lectura contextual con el mismo historial financiero, los mismos titulares y el mismo horizonte que [M1-D](m1d_mc.md). No se han generado puntuaciones M2.

## Evidencia bibliográfica

Se buscaron trabajos sobre Qwen y criptomonedas, sentimiento de noticias BTC, riesgo de cola textual, clasificación por logits y contaminación temporal. Se priorizaron estudios con método identificable y fuentes primarias en ACL Anthology, PMLR, arXiv, Springer y Elsevier. Es una revisión dirigida, sin protocolo de revisión sistemática. Los trabajos de negociación y clasificación solo aportan antecedentes de arquitectura. No se identificó entre estas fuentes una prueba directa de que el Qwen de 1,5B con P3 mejore el VaR diario de Bitcoin.

| Fuente | Arquitectura y evidencia | Decisión para el artículo |
|---|---|---|
| [Qwen Team, informe técnico](https://arxiv.org/abs/2412.15115) y [ficha del modelo](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) | Transformer causal ajustado a instrucciones. La variante estudiada tiene 1,54 mil millones de parámetros, 28 capas, 12 cabezas de consulta y dos de clave/valor, GQA, RoPE, RMSNorm y SwiGLU. | Fijar versión, plantilla y tokenizador. La arquitectura general no garantiza competencia financiera. |
| [Wang, Wei y Ye, FinNLP 2025](https://aclanthology.org/2025.finnlp-1.47/) | Ajuste de Qwen2.5-7B y Llama-3.1-8B con información temporal de FinMem para negociación de BTC y ETH. | Es el antecedente más cercano por familia de modelos. Cambian tamaño, ajuste, entradas y objetivo. La rentabilidad no mide calibración del VaR. |
| [Li et al., CryptoTrade, 2024](https://arxiv.org/abs/2407.09546) | Agente de negociación con información de cadena, señales externas y reflexión. | Mantener las variables de mercado fuera del prompt para aislar la aportación del titular. |
| [Zhang, Yang y Liu, Instruct-FinGPT, 2023](https://arxiv.org/abs/2306.12659) | Adaptación supervisada a sentimiento financiero mediante instrucciones. | Distinguir sentimiento de evidencia económica. No introducir entrenamiento adicional en el contraste. |
| [Fiszeder, Orzeszko y Pietrzyk, Journal of Big Data, 2026](https://doi.org/10.1186/s40537-026-01392-x) | ChatGPT procesa 113 781 titulares para modelar retornos y volatilidad de BTC. El mejor ajuste histórico no se traduce en una mejora significativa fuera de muestra. | Evaluar pérdidas futuras emparejadas. El artículo no resuelve el caso de cuantiles extremos. |
| [Pele et al., Expert Systems with Applications, 2026](https://doi.org/10.1016/j.eswa.2025.128676) | Estimación directa de VaR y ES con modelos GPT sobre series financieras. | Separar la tarea de procesar texto de la estimación econométrica del riesgo. |
| [Chen et al., Transformer-based CoVaR, prepublicación 2026](https://arxiv.org/abs/2602.12490) | Embeddings de Reuters y mercado estadounidense para modelar CoVaR sistémico. | Justifica controlar por sentimiento y datos de mercado. CoVaR de activos condicionados y VaR marginal BTC son objetivos distintos. |
| [Zhao et al., ICML 2021](https://proceedings.mlr.press/v139/zhao21c.html) | Sensibilidad de las respuestas de clasificación a etiquetas y contexto. | Registrar margen y masa total A+B. No interpretar una preferencia binaria como probabilidad calibrada de caída. |
| [Glasserman y Lin, prepublicación 2023](https://arxiv.org/abs/2309.17322) | Memoria de eventos y conocimiento previo en análisis de noticias bursátiles. | Separar prueba retrospectiva y confirmación prospectiva, incluso con hora de indexación verificada. |
| [Engle y Manganelli, JBES 2004](https://doi.org/10.1198/073500104000000370) | Recursión del cuantil condicional y prueba de cuantiles dinámicos. | Reutilizar el estimador y los controles del artículo para todos los contrastes. |

## Auditoría del Qwen existente

Referencia del repositorio [3ff9d9d](https://github.com/jassan-bit/LLMtextual_2026/tree/3ff9d9d3c5df0ad0a14b110c80cc5d07724e1f0a). Revisión de Qwen 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. Se comprobaron las 20 huellas de frozen.json y las tres del tokenizador y su configuración. No se cargaron pesos. Pasaron 37 pruebas de E3.19, 20 de puntuación y tokenización de E3.18 y 11 pruebas de agregación con datos artificiales. Una primera ejecución sin transformers falló en la prueba del vocabulario. La repetición con la dependencia local completó la suite.

1. El extractor restringido elige identificadores de frases. P3 recibe el texto completo más las citas de la dimensión. El paso de logits queda libre de las restricciones de generación, pero su entrada depende de las citas. No es una prueba de independencia entre los módulos.
2. A (32) corresponde a evidencia insuficiente y B (33) a suficiente. El código toma los logits del último token del prefijo con lote unitario y verifica la equivalencia entre la sigmoide del margen B menos A y el softmax binario. Una decisión positiva sin cita se marca, no se anula.
3. El [piloto de cinco documentos](e319.md) obtuvo 9 VP, 12 FP, 4 VN y 0 FN. Seis de 21 positivos carecían de cita. El margen alcanzó ROC-AUC 0,7083 y AP 0,6318. El extractor alternativo perdió dos VP para evitar un FP y bajó a ROC-AUC 0,6181. Son 25 posiciones agrupadas en cinco documentos. No hay evidencia de generalización a titulares ni de mejora del VaR.
4. En un titular representado por S001, cada dimensión solo puede devolver esa frase o ninguna. Citarla vuelve a exponer la misma oración al clasificador. La rúbrica de mercado excluye un precio aislado. P3 permite estabilidad y resolución explícitas. Una puntuación alta indica presencia de evidencia y no necesariamente un evento adverso ni mayor severidad.
5. El ejecutor de E3.19 limita su orden y controles a cinco documentos, 30 solicitudes, BF16 y GPU. No es un ejecutor del panel completo y no debe reutilizarse alterando el límite o anulando sus controles. No se modificó.

## Prueba de entradas sin inferencia

Se reconstruyeron las 5922 filas y se comprobó el conteo exacto por fecha objetivo con el calendario publicado. Se usó S001 como única oración y la fecha editorial del titular. Cada entrada se procesó con la plantilla local y el tokenizador fijado. Se simularon por separado los casos sin cita y con cita, sin asignar resultados a los titulares. Se validó la longitud y el token final de los 65 142 prefijos. Para el primer titular de cada bloque de hasta 64 se verificó también la plantilla y la continuación A/B con el verificador original.

| Entrada | Prefijos | Mediana de tokens | Máximo |
|---|---:|---:|---:|
| Extractor | 5922 | 284 | 319 |
| P3 sin cita | 29 610 | 218 | 257 |
| P3 con cita | 29 610 | 245 | 319 |

La carga efectiva prevista es una extracción y cinco evaluaciones por titular, 35 532 operaciones lógicas. Solo una de las dos entradas P3 se utilizaría por posición. El intervalo de entrada es 8 141 742 a 8 969 977 tokens, sin salida generada ni costes de almacenamiento. Los límites de 6144 tokens de entrada y 1536 de generación se conservan. El tiempo del piloto anterior incluía arranque, archivos y documentos largos. Extrapolarlo linealmente no permite establecer un coste fiable. Para dimensionar el uso futuro, multiplicar la tarifa observada por (segundos fijos + 5922 por segundos medidos por titular completo) / 3600. El presupuesto anterior no se renueva.

## Especificación propuesta antes de ver resultados M2

Para cada titular i y dimensión k de M, C, L, R, U, registrar logits crudos, margen, masa A+B, identificadores de cita y estado técnico. Calcular q = 1/(1+exp(−(zB−zA))). La decisión a 0,5 se conserva para auditoría. El predictor principal propuesto Q es la media simple de las cinco puntuaciones y de los titulares de cada día. La ponderación igual evita seleccionar dimensiones con los retornos de 2025. Puede diluir eventos raros y combinar evidencias de signo opuesto. No equivale a sentimiento ni a probabilidad de pérdida.

Mantener los 2077 titulares de entrenamiento inicial y los 3845 de evaluación. El corte exige indexación más 30 minutos antes de medianoche UTC. Para una prueba en vivo registrar finalización efectiva. Cuando el calendario tenga cero titulares usar Q igual a cero y mantener el indicador de ausencia. Si falta una puntuación o hay una extracción inválida detener el cruce. No reemplazar errores por ceros. Los titulares sin coincidencias del diccionario también deben procesarse.

| Contraste previsto | Qué se estima |
|---|---|
| M2 = M1 + Q frente a M1 | Información incremental sobre mercado y volumen |
| M2 frente a M1-D | Sustitución del diccionario por Q, con un regresor textual por modelo |
| M1-D + Q frente a M1-D, secundario | Información adicional de Q una vez controlado también el contenido léxico |

El segundo contraste por sí solo no identifica el valor de Q condicionado al diccionario. Mantener CAViaR SAV, fechas idénticas, escala solo en entrenamiento, actualización diaria y reestimación mensual. Publicar diferencias de pérdida cuantílica al 95 % y 99 %, intervalos emparejados por bloques, excepciones, calibración y cruces. Tratar 2025 como desarrollo retrospectivo ya consultado. No escoger el mejor umbral ni declarar confirmación independiente. Registrar por separado el efecto de fuente y de los titulares con y sin coincidencia léxica.

## Decisión operativa

Antes de solicitar GPU, revisar las condiciones de procesamiento de titulares, dejar fijada la especificación y estimar costes con un piloto autorizado. Para ese piloto se propone seleccionar solo titulares de entrenamiento, estratificados por medio y presencia o ausencia de la palabra price, sin observar retornos. Verificar que se obtienen las cinco puntuaciones por titular y comparar los márgenes con y sin cita en los mismos ejemplos como diagnóstico de repetición. No extrapolar su exactitud a todo el panel. No hay permiso implícito para ejecutar el piloto o la campaña.

[Material reproducible y controles](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_preparacion)
