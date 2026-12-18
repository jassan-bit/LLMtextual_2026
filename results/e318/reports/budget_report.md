# Presupuesto de planificación

La [tabla](../tables/gpu_budget_scenarios.csv) combina conteos de entrada medidos con supuestos de salida. El panel de un documento representa la media del panel de cinco con carga completa. Los demás paneles son alternativas de una sesión. No sumarlos. Un coste por dimensión distribuye una quinta parte del extractor, preparación y cierre. Una decisión media reparte el total entre 5N. Una consulta adicional sin repetir extracción tiene otro coste.

La [referencia histórica](../../e317/validation.md) contiene 3.621,28 segundos, 114.846 tokens de entrada y 111.375 de salida. La fracción de tiempo dedicada a prefill, α, se desconoce. Para I tokens de entrada y O tokens de salida, los minutos de cómputo se aproximan con 3621,28/60 × [α I/114846 + (1−α) O/111375]. La memoria, el rendimiento por longitud y la latencia del primer token no se midieron. El tiempo de GPU proyectado de cómputo es prefill más decodificación. La sesión facturable estimada añade carga, otros gastos y margen. Se usa la tarifa A100 histórica de 9,59 unidades/h. No se consultó tarifa actual ni saldo.

|Escenario|α|Salida por extracción|Extra por pregunta|Entorno y carga min|Otros min|Margen|
|---|---:|---:|---:|---:|---:|---:|
|Optimista|5 %|256|64|3|1|15 %|
|Central|10 %|512|160|5|1,5|25 %|
|Conservador|17 %|1.024|320|7|2|35 %|
|Estrés|25 %|1.536|768|8|3|50 %|
|Topes de tokens|25 %|1.536|Hasta 6.144 totales por llamada|8|3|50 %|

Otros gastos agrupan tokenización, resolución, lectura de logits, verificación, cifrado, guardado y desconexión. No hay mediciones aisladas de esas tareas en GPU. El margen multiplicativo de planificación y los tres minutos reservados por el controlador son protecciones distintas. La proyección central usa 1,765 minutos de prefill y 1,249 de generación. Carga y preparación suman cinco. Se añade 1,5 y se aplica 25 %. En el escenario de topes se supone que las 30 llamadas alcanzan 6.144 tokens de entrada, aun cuando los cinco extractores son más cortos. Es una envolvente dimensional conservadora sin paradas. Agotar el límite de generación produce una parada por posible truncamiento. Ninguna proyección es una cota superior garantizada de tiempo o dinero.

Cada documento implica una generación y cinco decisiones directas de un token por clase. Con caché y L tokens generados, el primer token se obtiene durante prefill. Se presupuestan N(L+5) pasadas. Los forwards de clasificación no añaden tokens generados. No hay inversiones ni reintentos presupuestados.

El [simulador](../budget_controller.py) exige presupuesto y tarifa válidos y conserva el mayor valor entre consumo observado y estimado mediante reloj monotónico. Antes de cada operación suma su tiempo máximo y una reserva de tres minutos. Cualquier fallo detiene nuevas operaciones. El plan de 43 minutos incluyendo reserva representa 6,87 unidades a tarifa histórica. Las operaciones individuales tienen límites de 300 y 30 segundos. El límite conjunto puede interrumpir el panel antes del final. El simulador no recibe facturación real. Si se pierde telemetría, no se inicia una operación. La memoria y la disponibilidad de custodia deben provenir de comprobaciones externas reales. El callback solo puede interrumpir entre pasos. Es imprescindible un supervisor independiente para bloqueos, guardado de emergencia y cierre. Sin él, no arrancar.

El presupuesto vigente es cero. Siete unidades constituyen un límite propuesto razonable solo si se acepta una posible parada parcial. La [información del proveedor](https://research.google.com/colaboratory/intl/es/faq.html) no sustituye la comprobación del entorno concreto.
