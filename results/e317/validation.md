# Validación estadística y presupuesto

## Desarrollo posterior condicionado

No hay márgenes reales nuevos. La etapa actual deja funciones numéricas y criterios. No se entrenó ningún clasificador con los datos de investigación. Las calibraciones en las pruebas son ejercicios de aritmética independientes del corpus.

|Calibrador|Parámetros y pérdida|Complejidad y límites|
|---|---|---|
|Temperatura|T positivo, NLL de s/T|Un parámetro, O(n) por iteración. Conserva orden y signo.|
|Temperatura regularizada|NLL más λ log²(T) con λ previo y no negativo|Un parámetro, contracción hacia la identidad.|
|Platt|sigmoide de a·s+b, NLL, pendiente positiva|Dos parámetros, O(n) por iteración. Puede desplazar el corte.|
|Isotónica|Mínimos cuadrados bajo monotonía|Ordenación O(n log n), niveles adaptativos. Alto riesgo de escalones y empates.|
|Beta|sigmoide de a log p − b log(1−p)+c, a y b positivos|Tres parámetros, NLL, O(n) por iteración. Requiere ambos resultados y soporte suficiente.|

La primera comparación candidata es identidad frente a temperatura regularizada. No se prueban cinco opciones sobre el mismo test para elegir la mejor. El código rechaza valores no finitos, falta de clases, márgenes discretos insuficientes y soluciones en el borde. Se calcula AUROC, precisión media escalonada y área PR trapezoidal por separado. Brier y NLL evalúan calidad probabilística. ECE y MCE usan diez intervalos uniformes con soportes explícitos. Intercepto y pendiente se estiman en regresión logística de verdad sobre logit del pronóstico, sin reutilizarlos para corregir la evaluación. En separación, extremos incompatibles o falta de ajuste se dejan sin estimar. Para pocas familias se omitirán diagnósticos no estables. El piloto no ajusta calibración ni umbral.

La ruta anidada exige puntuaciones de un único checkpoint congelado. Se retienen familias externas completas, se generan calibraciones internas fuera de pliegue, se selecciona el umbral con ellas, se reajusta solo el calibrador en desarrollo y se congela el par antes de evaluar. En tiempo se usa expansión interna y se descarta el periodo sin historia. Un pliegue inviable queda registrado y sin predicción. Reportar siempre posiciones programadas, fallos, revisiones, cobertura y aciertos sobre el total. No descartar casos difíciles. Si hay remisiones, medir cobertura y BA operativa además de métricas condicionadas a emisión. Las rutinas de calibración solo admiten puntuaciones válidas. El código de puerta usa 0 para NE, 1 para evidencia, −1 para revisión y −2 para fallo. No pasar directamente el código de grados histórico.

Se reprodujeron 43 exclusiones de familia, cinco grupos, cinco fuentes purgadas y cuatro bloques cronológicos. Las 57 particiones coinciden en tamaños y solapamiento con E3.16. En DOJ y FTC se purga un registro adicional por fuente. Optech pertenece a una familia. No hay validación de transferencia real. Todas las posiciones de un documento comparten familia. El desarrollo ha visto el corpus. No presentar ningún resultado como generalización externa.

## Contrastes previstos, sin resultados nuevos

H0 principal: diferencia de BA operativa P3 menos diccionario ≤0. H1: diferencia >0. Comparar las mismas posiciones, con reglas de revisión previamente fijadas. Calcular 10.000 remuestreos comunes de familias, semilla 1701, IC percentil bilateral del 95 %. Con soporte perdido se suprime el intervalo y se cuentan los fallos. Solo interpretar un límite inferior positivo tras validar cobertura e independencia entre familias. El bootstrap de predicciones fijas es condicional. Si se estima calibración y corte, la incertidumbre del ajuste requiere repetir el procedimiento dentro de los remuestreos respetando familias y orden temporal.

Familia secundaria con siete posiciones Holm al 5 %: BA frente a B2, reducción de FP, reducción de FN, precisión y MCC frente a B2, AUROC frente a P1 si existieran ambas series continuas y reducción de la dispersión de BA entre fuentes frente a B2. Mantener las posiciones no estimables. Reportar diferencias en puntos y movimientos netos. El piloto P3 no habilita P1. Los controles discretos no se tratan como scores. McNemar exacto solo admite un par binario por unidad independiente. La función de intercambio opera sobre contribuciones aditivas bajo una nula fuerte de intercambiabilidad justificada. No usarla directamente sobre razones no aditivas ni como prueba automática de la nula compuesta. No se fijó margen práctico sin costos externos.

## Selección, unidades de cómputo y límites

[Selección reproducible](tables/pilot.csv) por el registro previo. Los identificadores quedan fuera de los reportes. Solo se publican tamaño, distribución y huella. El piloto técnico de cinco cubre cinco fuentes y familias, 101 oraciones y 25 decisiones. No se condicionó a positivos humanos, por lo que su presencia no está garantizada. Antes de cualquier evaluación individual deben verificarse adjudicación, fecha y versión. Los cuerpos se leyeron localmente solo para contar caracteres. No se usaron para ajustar los prompts.

Hipótesis del presupuesto: un documento completo por ventana, una generación común, cinco puntuaciones independientes sin lote, dos etiquetas canónicas de un token en cada prefijo, sin muestreo, repeticiones ni cambio de orden. Para N documentos y L tokens totales por extracción se cuentan 6N solicitudes lógicas, 5N forward de clasificación y N(L+5) forward totales con generación autoregresiva estándar y caché. La primera pasada de la extracción incluye su primer token. Las puntuaciones no generan texto. Con rutas largas el costo sería el número de prefijos distintos por consulta y este piloto se detendría. No reutilizar el presupuesto para esa variante.

Qwen B2 registró 3.621,28 segundos, 114.846 tokens de entrada y 111.375 de salida, incluyendo 59 ventanas. No hay cronometraje separado de prellenado. Se propone una sensibilidad del reparto histórico, no un perfil de hardware. En cada escenario se asigna una fracción α del tiempo al prellenado, con costo por token α × 3621,28 / 114846. El resto se reparte entre los 111.375 tokens de salida. Cada decisión directa paga el prellenado completo, sin cargarle una respuesta histórica de 1.888 tokens. Se ignoran pequeños costos de lectura de los dos logits, incluidos en el margen global.

|Supuesto|Entrada extracción|Entrada por pregunta|Salida extracción|α|Carga|Margen|
|---|---:|---:|---:|---:|---:|---:|
|Optimista|1.200|1.320|256|5 %|3 min|15 %|
|Central|1.950|2.190|512|10 %|5 min|25 %|
|Estrés|3.200|3.712|1.536|25 %|8 min|50 %|

Los supuestos están anclados a la media de 1.947 y al máximo histórico cercano a 3.200 tokens de entrada. No se midió la tokenización de P3. Una salida de 1.536 tokens se considera evento de parada por posible corte, incluso en el escenario de estrés. La propia recodificación de las cinco preguntas repite gran parte del documento. El máximo de entrada candidato es 6.144 por llamada sin truncar. No se conoce el consumo real de VRAM de P3. Los 3,18 GiB históricos no garantizan cabida. Los parámetros de 16 bits ocupan por sí solos aproximadamente 3,09 GB decimales.

Se usan 9,59 unidades/h de A100 y, para sensibilidad L4, 2,73 unidades/h y factor 2,5 sobre el cómputo, del [protocolo anterior](../../protocol/e2/README.md). No son tarifas vigentes comprobadas. El lanzador histórico requería A100. CPU tiene conteos calculables pero carece de mediciones de velocidad y memoria para estimar una ejecución real. La [tabla](tables/budget.csv) separa costos por documento, decisión y dimensión del panel. Cada tamaño supone una única sesión desde cero. No se deben sumar los tres como etapas independientes. Una reanudación con recarga obligaría a revisar el cálculo.

El gasto autorizado es cero. Como referencia para decidir en otra etapa, se propone un límite de planificación de siete unidades A100 para cinco documentos, redondeando hacia arriba el escenario de estrés. No es una garantía de costo ni un tope operativo implantado. Sin telemetría en vivo y corte preventivo antes de cada solicitud, no ejecutar. Preservar los datos ya procesados al detenerse.

## Compuertas

|Paso|Exigencia para pasar|Estado|
|---|---|---|
|1. Integridad|Revisión y tokenizador exactos, captura real y custodia probada, límites vigilados y permiso explícito|Solo pruebas CPU. Bloqueada|
|2. Representación|Etiquetas verificadas en contexto, cero fallos críticos de esquema o IDs, ausencia separada de estabilidad|Pendiente de modelo real|
|3. Discriminación|Dos clases, concordancia de posiciones y puntuaciones genuinas. Examinar separación y ambas tasas de error|Sin scores|
|4. Calibración|Familias suficientes, calibración externa a cada pliegue y estabilidad frente a identidad|No probar en cinco documentos|
|5. Generalización|Estabilidad entre familias, emisores y fechas, y evaluación realmente independiente|No demostrable en este corpus|
|6. Valor|Contraste frente a controles y costos justificados sin perder cobertura|Sin evidencia nueva|

Un fallo detiene la expansión. Aun si hay éxito técnico, parar tras cinco documentos. No se autorizan automáticamente los otros cinco o diez.
