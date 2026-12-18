# Protocolo técnico E3.17 · Sin ejecución

## Auditoría y pregunta

Se contrastaron el [lanzador E2](../../src/e2/session.py), [motor de generación](../../src/v4b_session.py), [máscara](../../src/v4b.py), [selección voraz](../../src/structured_v2.py), representaciones [V4-B](../../protocol/v4b/README.md), diagnóstico [E3](../e3/diagnostic.md), [cotas de E3.15](../e315/math.md) y [controles E3.16](../e316/audit.md). La revisión de partida fue c477507642ed6ea5f8ebadafeba511c77007f60f. Se comprobaron manifiestos y tablas, sin volver a abrir respuestas protegidas. Las versiones E1 trabajaban con otros niveles de completitud. No se combinaron como una muestra nueva.

En Qwen B2 la tasa de falsos positivos es 119/169 y la de omisión 21/81. La BA es 51,83 % y su intervalo histórico por familias es 46,97–56,41 %. El contraste histórico con el diccionario es −15,36 puntos con intervalo de −22,97 a −8,85. La diferencia con las reglas es −7,13 puntos con intervalo de −14,25 a −0,48. Son [resultados recuperados](../e2_diagnostic/intervals.csv), sin inferencia nueva. Las 36 falsas alarmas de liquidez proceden de 50 ausencias; las 12 omisiones regulatorias proceden de 44 positivos. Para mercado se perdió el único positivo. No existe base para estimar la sensibilidad de liquidez ni la detección de estabilidad explícita.

El defecto observable es la baja especificidad. No se ha probado que lo cause la longitud, el orden MCLRU, las ventanas, el tokenizador, el vocabulario o los pesos. Antes se decidía E y el grado antes de emitir las citas. B1 permitía −1, pero sus resultados consolidados fueron todos numéricos. B2 separó E dentro de la misma generación. Las 59 salidas de Qwen B2 constan completas. Sus 2.755 cambios de argmax incluyen sintaxis, no se interpretan como 2.755 decisiones financieras. Los 352 avisos de presión no son truncamientos.

## Entrada, evidencia y consultas

Cada X es una versión numerada completa al publicarse. El contexto de cada decisión se limita al activo BTC, fecha, texto, dimensión y criterio. El emisor solo se usa para estratificar. El identificador se conserva en metadatos. El modelo tiene que distinguir evidencia suficiente, no necesariamente adversa, frente a falta de evidencia. La etiqueta humana no se incorpora al prompt.

|Variante|Qué cambia|Salidas por documento elegible|Límite|
|---|---|---|---|
|[P0](prompts/P0.txt)|Plantilla histórica intacta|Una salida conjunta por ventana|Comparación histórica. Cambian varias tareas a la vez.|
|[P1](prompts/P1.txt)|Decisión aislada y binaria sobre texto completo|Cinco preguntas|No genera citas.|
|[P2](prompts/P2.txt)|Añade una [extracción común](prompts/extract.txt) y sus citas|Una extracción y cinco preguntas|La lista puede inducir sesgo de anclaje.|
|[P3](prompts/P3.txt)|Exige enlace económico explícito en la decisión|Igual que P2|Puede perder evidencia implícita. Es la única variante presupuestada.|
|[P4](prompts/P4.txt)|Añade la frontera contrastiva de la rúbrica|Igual que P3|Puede inducir preferencias de redacción.|

Se comparan líneas operativas y caracteres en [prompts.csv](tables/prompts.csv). Las líneas no vacías son una medida reproducible de extensión, no una estimación de carga cognitiva. Los caracteres de la plantilla no incluyen el mensaje renderizado. En los cinco textos se midieron 24.077 caracteres de extracción y un mínimo de 104.590 para las cinco preguntas por documento antes de añadir evidencias y plantilla nativa. P1 requiere 99.715 caracteres en total. Repetir el documento puede ser costoso aunque la salida sea breve. La extracción compartida evita cinco generaciones largas. Las preguntas independientes aíslan la decisión pero no garantizan mejor desempeño. Las comparaciones P1/P2, P2/P3 y P3/P4 se mantienen separadas. P0 no identifica el efecto causal de un cambio.

El [contrato](evidence.schema.json) acepta listas vacías. El programa rechaza claves repetidas, IDs inexistentes, desordenados o duplicados, campos extras y formatos inválidos. Las citas se recuperan mediante identificadores de la versión suministrada. El título es contexto. La verificación estructural no prueba implicación semántica. Una decisión positiva sin campos de vínculo completos, una contradicción explícita o una polaridad mixta requiere revisión. Un texto sin evidencia candidata también se puntúa usando el documento completo para no cerrar prematuramente la puerta. Un fallo de lectura, de formato o de presupuesto es un fallo y nunca se transforma en NE.

|Dimensión|Evidencia que puede satisfacer el ancla|Exclusión y revisión|
|---|---|---|
|M|Presión identificada o comparación explícita de valor, incluida estabilidad|Una cotización aislada no basta. Revisar comparadores contradictorios.|
|C|Partes, obligación y estado de cumplimiento o exposición sustentada|Fraude por sí solo no prueba impago. Revisar obligaciones disputadas.|
|L|Servicio y capacidad de ejecución, profundidad, retiros o pagos|Actualización técnica sin efecto declarado no basta. Revisar alcance del servicio.|
|R|Autoridad, acto o propuesta aplicable y exposición sustantiva|Mención incidental no basta. Revisar jurisdicción.|
|U|Resultado económico concreto abierto o resuelto explícitamente|Texto incompleto o duda del modelo no bastan. Revisar versiones incompatibles.|

Rige la [rúbrica histórica](../e3/anchors.csv), sin recodificar grados. La [rúbrica binaria](rubric.json) se limita a la puerta.

## Extracción de puntuaciones y sesgos

El flujo histórico usa generación greedy de una secuencia, plantilla nativa, mensaje user, encode sin tokens especiales adicionales, máscara de unos para la entrada sin relleno, EOS del modelo y pad configurado o primer EOS. El procesador estructurado decide la continuación legal y enmascara el resto. Una secuencia de IDs elegidos no identifica la probabilidad de los descartados. El código inspeccionado no conserva vectores anteriores a esa restricción. Temperatura de muestreo, top-k y top-p no resuelven el problema con do_sample desactivado.

La ruta bloqueada premask lee el vector final del prefijo por forward directo antes de aplicar la gramática. Se debe verificar la revisión, posición final sin padding, modo de evaluación, dispositivo y coincidencia del prefijo. Cada ruta de longitud m requiere sumar m términos, cada uno igual al logit elegido menos logsumexp sobre el vocabulario completo. Se cachean únicamente prefijos idénticos. Para dos etiquetas de un token basta un forward. Si las rutas tienen distintas longitudes, la normalización por longitud cambia la cantidad estimada y no se usa. Las rutas han de ser disjuntas, terminales y sin prefijo compartido que sea una alternativa completa. Si se usan varias tokenizaciones válidas de una etiqueta se deben sumar sus masas disjuntas antes de normalizar. Esta versión técnica admite una sola ruta canónica por clase.

El margen s es la diferencia entre log-probabilidades de presencia y ausencia. q = expit(s) es una probabilidad condicionada al par de rutas. No se interpreta como probabilidad calibrada de verdad económica, probabilidad sobre todo el vocabulario o confianza autodeclarada. El registro en memoria conserva logits seleccionados originales, rutas, log-probabilidades, decisión, entropía en nats, duración y hash. El prefijo y las evidencias son sensibles. No hay exportación automática. Cualquier futura persistencia exige el circuito cifrado de custodia probado y autorizado.

Las parejas A/B, 0/1, NO/YES, FALSE/TRUE y ABSENT/PRESENT quedan pendientes de prueba exacta. No se encontraron los archivos del tokenizador de la revisión, solo sus huellas. No se descargaron. token_audit exige ambas huellas, comprueba espacio, salto y ausencia de separador, estabilidad del prefijo y longitud por etiqueta. Se propone A/B únicamente si ambas son rutas distintas de un token en cada prefijo real. Ante incumplimiento se detiene el piloto, sin cambiar etiquetas silenciosamente. Probar inversión controlada de nombre y orden en prefijos idénticos, reorientar el signo y comparar márgenes exigiría llamadas adicionales no presupuestadas.

Una constante b obtenida de controles neutrales previamente validados podría restarse al margen si el sesgo aditivo fuera estable. Restar un prior por etiqueta equivale a restar la diferencia de ambos sesgos. Una entrada vacía no demuestra neutralidad. No hay estimación de b. Cambiar el intercepto o aplicar temperatura positiva no altera el ranking. Frente a otro umbral sobre el mismo orden, incrementar el umbral solo quita positivos y reducirlo solo añade positivos. No se pueden disminuir estrictamente ambos errores moviendo un único corte sobre una puntuación fija.

## Riesgo y objetivo matemático

Z=1 si la referencia pertenece a 0–3 y Z=0 para NE. El extractor g(X,k) devuelve E, la evidencia candidata. La pregunta es si q(X,E,k) discrimina Z. Si E es una función determinista de X no incorpora información externa. Puede cambiar la representación usada por un modelo limitado. La decisión es 1[q≥τ]. Para costos positivos de falsa alarma y omisión, el corte bayesiano con probabilidad calibrada es cFP/(cFP+cFN). El riesgo esperado es la esperanza de cFP por falsa alarma más cFN por omisión. Su estimador es la media de las pérdidas por posición, con incertidumbre agrupada por familia. La diferencia entre riesgo externo y empírico no se conoce. No se asignaron costos financieros.

En FULL, VP=t y FP=f. Precisión ≥75 % exige 3f≤t. Sensibilidad ≥75 % exige t≥61. La enumeración reproduce 511 matrices binarias compatibles. El par más cercano exige un descenso neto de 99 FP y de 1 FN. Para conseguirlo con solo 100 cambios se deben conservar los 60 VP y 50 VN originales. Si se pierden a positivos correctos y b negativos correctos, hay que recuperar 1+a y 99+b respectivamente. Los cambios totales aumentan a 100+2(a+b). El objetivo admite un corte solo si 61 positivos y 20 negativos quedan sobre él y los demás por debajo, sin empates incompatibles. Ese punto implica al menos 61×149 pares positivo–negativo ordenados correctamente entre 81×169. La cota no basta para garantizar el punto.

Para puntuaciones continuas fijas, la búsqueda recorre los valores observados y los extremos 0 y 1. Selecciona la mayor BA entre cortes factibles y desempata por especificidad y umbral. FPR y FNR máximas son equivalentes a los mínimos respectivos de especificidad y sensibilidad. Se registran restricciones fallidas y un conjunto vacío devuelve ausencia de solución. BA y J producen el mismo orden. F1, F2, MCC y costo son sensibilidades separadas. El procedimiento devuelve representantes de intervalos de decisión equivalentes. La robustez se examina perturbando τ en desarrollo y variando prevalencia con tasas condicionales fijas. Ningún corte se ajustó aquí.
