# Bitcoin y VaR diario. Viabilidad del componente textual

**18 de diciembre de 2026 · Desarrollo retrospectivo · BTCUSDT spot · CPU**

La pregunta principal sigue abierta. La comparación M2 frente a M1 requiere puntuaciones P3 por historia disponible antes de cada corte. El piloto previo de cinco documentos no constituye una serie diaria. No se ejecutó Qwen. Se estimaron los controles con datos reales sin abrir resultados de evaluación financiera de 2025 o 2026.

## Qué se puede identificar

En 2024 el contador de noticias nuevas admisibles fue cero o uno. Las 52 observaciones positivas pertenecen a un boletín semanal de Bitcoin Optech, con 20 fechas objetivo en jueves y 32 en sábado. El logaritmo de uno más el conteo equivale a un indicador de publicación multiplicado por log(2). Puede capturar el calendario editorial. El control semántico debe distinguir contenido de periodicidad. La extrapolación al conjunto de la prensa financiera carece de sustento.

| Año objetivo UTC | Días del calendario | Retornos de un día disponibles | Días con versión admisible | Días con historia nueva | Historias nuevas |
|---|---:|---:|---:|---:|---:|
| 2023 |365|363|122|51|51|
| 2024 |366|366|140|52|52|
| 2025 |365|365|127|51|51|
| 2026 hasta agosto |243|242|149|112|10 982|

Los 10 947 titulares adicionales de KAT se concentran en 89 fechas objetivo entre el 2 de febrero y el 1 de mayo de 2026. Los otros 35 registros de 2026 son de Optech. KAT representa 98,30 % de las 11 136 historias admisibles de todo el intervalo. Mezclar estas fuentes introduciría una ruptura de cobertura, formato y frecuencia. No usar 2026 como réplica homogénea.

El corpus completo tiene 135 940 versiones, 125 897 familias y 135 858 huellas de versión distintas. Se conservó la primera versión de cada familia marcada para uso académico con hora verificable, desempate por identificador, sin sumar revisiones ni traducciones posteriores. Las 11 136 primeras versiones son inglesas. Se comprobó el conteo contra cada fila de la cobertura diaria. Una versión disponible no implica historia nueva. Cero en N significa ninguna nueva admisible observada en el panel. No garantiza ausencia de noticias en el mercado. No se atribuye evidencia financiera nula a una falla de procesamiento. Las restricciones de uso de KAT exigen revisión antes de cualquier reutilización adicional.

## Diseño ejecutado

Se pronostica el logaritmo del cociente de cierres consecutivos multiplicado por 100. Para el retorno del día d se usan datos de mercado hasta d−1 y documentos cuya primera disponibilidad verificada cae en el día UTC anterior. El pronóstico simula disponibilidad al cierre, sin modelar latencia operativa. No se usa el objetivo de volatilidad de Deep Learning. Hay 2192 fechas de cierre en Machine Learning, 16 incompletas y 1074 coincidencias exactas con los cierres comparables de Deep Learning. El 24 de marzo de 2023 impide calcular dos retornos consecutivos. Falta el cierre del 31 de agosto de 2026. No se interpoló.

El calendario completo de la tesis tiene 1339 fechas frente a 1316 del diseño previo de redes. Para este piloto independiente se usan cierres consecutivos desde abril de 2023. Se recuperaron ocho objetivos de 2024 omitidos en la partición de redes, sin utilizar sus etiquetas. Se estimó inicialmente con 275 retornos de abril a diciembre de 2023. Ventana expansiva, parámetros reestimados el primer día de cada mes de 2024 y estado actualizado con retornos ya observados. Se generaron 366 pronósticos por modelo y nivel. Esta validación retrospectiva sirve al desarrollo. No se registró prospectivamente.

- M0 usa CAViaR SAV con intercepto, cuantil anterior y magnitud del retorno anterior. Se inicializa con el cuantil empírico del entrenamiento. Tres inicios de Powell convergieron en cada ajuste. La máxima dispersión de objetivos fue 0,01407. Se eligió el menor dentro de entrenamiento. Esto no garantiza un óptimo global.
- M1 añade log(1+N). M1-D añade también menciones por mil palabras del diccionario de riesgo ya existente, sin ponderaciones de frecuencia. Se promedian densidades de primeras versiones. El diccionario es exploratorio, no es Loughran–McDonald ni una medición calibrada. Los regresores externos se escalan solo con información del entrenamiento.
- GARCH(1,1) tiene media constante, innovaciones Student-t estandarizadas, varianza inicial de entrenamiento y dos inicios de máxima verosimilitud con persistencia inferior a uno.
- M2 está implementado como entrada opcional de logits, condicionado a cinco pares finitos por versión exacta. Usa la media diaria de la sigmoide de z1−z0 por dimensión. No hay estimación real de M2. La escala mide preferencia relativa, no probabilidad de pérdida. No rellenar puntuaciones faltantes.

## Validación de 2024

QL es pérdida cuantílica media en puntos porcentuales de retorno. Menor es mejor. VaR positivo se expresa como el negativo del cuantil inferior. UC, independencia, CC y DQ muestran valores p asintóticos sin ajustar. DQ incluye intercepto, cuantil y cuatro rezagos de excepciones centradas. Exceso es la pérdida media por encima del VaR en excepciones, en puntos porcentuales.

| Nivel | Modelo | QL | Excepciones | UC | Independencia | CC | DQ | Exceso |
|---|---|---:|---:|---:|---:|---:|---:|---:|
|95 %|GARCH-t|0,315170|27|0,0506|0,1688|0,0574|0,0041|1,600|
|95 %|M0|0,320314|18|0,9425|0,9020|0,9899|0,1978|1,837|
|95 %|M1|0,320537|18|0,9425|0,9020|0,9899|0,0292|2,006|
|95 %|M1-D|0,314381|24|0,1911|0,7285|0,4006|0,0509|1,780|
|99 %|GARCH-t|0,089063|3|0,7204|0,8235|0,9149|0,9897|1,307|
|99 %|M0|0,093401|7|0,1191|0,6008|0,2589|<0,0001|1,532|
|99 %|M1|0,084361|6|0,2604|0,6543|0,4802|0,0063|0,846|
|99 %|M1-D|0,086060|5|0,5049|0,7094|0,7469|0,0008|1,233|

| Cambio | Nivel | Ganancia relativa | IC 95 % descriptivo | Efecto mínimo orientativo |
|---|---:|---:|---:|---:|
|M0 a M1|95 %|−0,07 %|−2,77 a 2,46 %|3,33 %|
|M0 a M1|99 %|9,68 %|−4,41 a 21,76 %|16,84 %|
|M1 a M1-D|95 %|1,92 %|−2,60 a 6,63 %|5,82 %|
|M1 a M1-D|99 %|−2,01 %|−7,80 a 3,79 %|7,33 %|

Los 52 días activos y los 314 restantes tienen perfiles distintos. Al 95 %, QL de M1 es 0,2050 y 0,3397 respectivamente, frente a 0,1878 y 0,3353 de M1-D. Al 99 %, M1 registra 0,0837 y 0,0845 frente a 0,0772 y 0,0875 de M1-D. Son subgrupos descriptivos.

Se calcula 100 × (1 − QL nueva / QL base). IC percentil por 5000 remuestreos circulares emparejados con bloques de 14 días, semilla 20261218 y predicciones fijas. El efecto orientativo es la desviación bootstrap de la ganancia multiplicada por 2,486 para potencia nominal de 80 % y prueba unilateral de 5 %, bajo aproximación normal. No incorpora reestimación, selección ni ajuste múltiple. No es potencia de M2. Al 99 % se esperan 3,66 excepciones y solo 0,52 en días activos bajo calibración condicional. Las pruebas de cola tienen poca información. No interpretar una falta de rechazo como validación.

M0 cruzó sus cuantiles en 20 fechas. Los otros modelos no presentaron cruces. Ordenar los cuantiles de M0 como sensibilidad posterior cambia la ganancia de M1 a −0,46 % y 9,92 %, con ambos intervalos aún compatibles con cero. No se modifican los resultados originales. M1 presenta indicios de dependencia dinámica a ambos niveles según DQ. Ni el volumen ni el diccionario demuestran una mejora estable.

## Decisión y coste

No ampliar inferencia ahora. Primero verificar un histórico de noticias con cobertura comparable, varios días de la semana, permisos y primera disponibilidad trazable. Incluir un control de día de semana idéntico en ambas ramas como sensibilidad. Mantener separadas las series de boletines y titulares. Para el contraste principal reservar un bloque temporal sin selección previa, posterior al modelo y al protocolo, con latencia de inferencia registrada. La disponibilidad histórica del texto por sí sola no descarta conocimiento futuro en Qwen.

El registro E3.19 midió aproximadamente 123 segundos de conexión por cinco documentos a 9,59 unidades/h. Una extrapolación mecánica para 103 boletines de 2023–2024 da 42,2 minutos y 6,75 unidades. Para 11 136 documentos daría unas 730 unidades. Incluye arranque y supone longitudes, lotes y hardware iguales. No es un presupuesto fiable para titulares ni una autorización. Coste adicional de Colab de esta auditoría igual a cero.

Protocolo pendiente de confirmación independiente. Para cada nivel contrastar si la media de pérdida de M1 menos la de M2 es positiva, usando fechas idénticas. Aplicar Holm a los dos contrastes principales si procede. Antes de probar, justificar inferencia para modelos anidados y reestimación expansiva. Se omiten valores p comparativos DM o GW convencionales por falta de justificación para este diseño. El análisis de calibración no reemplaza ese contraste.

## Matriz bibliográfica dirigida

Revisión de alcance, no sistemática. NR indica un dato no verificado en la fuente consultada. La novedad específica de la tesis sigue por demostrar.

| Referencia y enlace | Datos y horizonte | Método y evidencia | Restricción para el piloto |
|---|---|---|---|
| Engle y Manganelli (2004), [CAViaR](https://doi.org/10.1198/073500104000000370), JBES | Cuantiles financieros, periodo NR | Recursión de cuantiles y diagnóstico dinámico | Fundamenta SAV y DQ, sin componente textual |
| Troster et al. (2019), [Bitcoin returns and risk](https://doi.org/10.1016/j.frl.2018.09.014), Finance Research Letters | Bitcoin, VaR 1 %, fechas NR | 45 modelos, ventaja de cobertura de GAS con colas pesadas | GARCH-t es comparador, no frontera universal |
| Buse, Görgen y Schienle (2025), [Predicting value at risk for cryptocurrencies](https://doi.org/10.1016/j.ijforecast.2024.12.002), IJF | 105 criptomonedas, calendarios por activo | Bosques generalizados frente a CAViaR, GARCH y regresión cuantílica. Ventaja en inestabilidad | La comparación financiera no identifica el aporte del lenguaje |
| Fiszeder, Orzeszko y Pietrzyk (2026), [News sentiment analysis using ChatGPT for Bitcoin price dynamics](https://doi.org/10.1186/s40537-026-01392-x), Journal of Big Data | 113 781 titulares de BTC, retornos y volatilidad | Mejora de ajuste sin ganancia predictiva significativa fuera de muestra | Otro modelo y objetivo, no prueba del VaR de Qwen |
| Glasserman y Lin (2023), [Assessing Look-Ahead Bias](https://arxiv.org/abs/2309.17322), prepublicación | Noticias y acciones, periodo NR | Analiza anticipación y distracción en señales GPT | Verificar versión y corte del LLM además del texto |
| Giacomini y White (2006), [Tests of Conditional Predictive Ability](https://doi.org/10.1111/j.1468-0262.2006.00718.x), Econometrica | Marco metodológico | Contraste de capacidad predictiva condicional | No trasladar automáticamente a ventana expansiva |

La brecha investigada es la mejora marginal de cuantiles de BTC al añadir contenido manteniendo los mismos retornos, el mismo conteo, el mismo calendario y el mismo método de estimación.
