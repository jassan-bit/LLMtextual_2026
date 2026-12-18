# E3.4–6 | Propuesta V5 para revisión

## Variables y decisión

La entrada X contiene activo, emisor, instante de publicación verificable, texto numerado, familia y corte. Para cada dimensión k se observa Z=1 si existe evidencia que satisface algún ancla, incluida estabilidad. Sea G el grado definido solo para Z=1. El estado final T pertenece a {NE,0,1,2,3}. Ni un fallo de lectura ni la revisión constituyen clases de T.

Con q=P(Z=1|X,k) y r_j=P(G=j|Z=1,X,k), la regla del producto da P(T=j|X,k)=q r_j y P(T=NE|X,k)=1−q. Los sucesos son exhaustivos y disjuntos, y la suma es 1−q+qΣr_j=1. No se supone independencia. Si q=0 la distribución condicional no es identificable y la masa de cada grado es cero. Para j=1,2,3 definir u_j=P(G≥j|Z=1,X,k). Requerir 1≥u₁≥u₂≥u₃≥0. Entonces r=(1−u₁,u₁−u₂,u₂−u₃,u₃). Una distribución ordinal no puede recuperarse de un único grado generado.

La pérdida de evaluación probabilística por ejemplo es −log(1−q) para NE y −log q−log r_g para grado g. Como alternativa ordinal reportar la media de (u_j−1[g≥j])² sobre umbrales. Usar estos cálculos solo con puntuaciones disponibles y normalizadas. Para etiquetas discretas, reportar matrices y errores. No entrenar en E3.

| Acción / verdad | NE | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| NE |0|m0|m1|m2|m3|
| 0 |f0|0|a|2a|3a|
| 1 |f1|b|0|a|2a|
| 2 |f2|2b|b|0|a|
| 3 |f3|3b|2b|b|0|
| Revisión |c|c|c|c|c|

m son costos de omisión, f de falsa alarma, a de subestimación y b de sobreestimación. La acción minimiza la suma sobre t de C(acción,t)P(T=t|X). Se remite si c es menor que el riesgo mínimo automático o si hay contradicción material no resuelta. Sin costos externos se informa la frontera cobertura–riesgo, sin optimizar en prueba. Para detección binaria aislada con costos constantes, elegir evidencia si q>f/(f+m). Para gravedad y pérdida absoluta simétrica, usar la mediana condicional. El óptimo conjunto no siempre coincide con esas dos reglas aisladas.

La entropía de T se descompone en entropía binaria de q más q veces la entropía condicional. No separa por sí sola incertidumbre del modelo y del evento. Si se autorizan probabilidades, sumar las rutas legales de cada etiqueta, considerar etiquetas de varios tokens y registrar la máscara. Ajustar temperatura solo en validación con soporte suficiente. Una respuesta verbal de confianza no es una probabilidad.

## Matriz multicriterio de diseño

W son ventanas y H ventanas con al menos un candidato. Las llamadas agrupan las cinco dimensiones por ventana. Cada pasada del modelo cuesta C(L,O), dependiente de tokens y arquitectura. El costo de atención completa en prellenado crece cuadráticamente con L para ancho fijo. Se conservan el mismo contexto y las mismas anclas. Todos devuelven estados documentales y referencias o revisión. Consultar [proyecciones](tables/budget.csv).

| Variante y flujo | Regla | Llamadas | Datos y ajuste | Ventaja, riesgo y contraste | Base bibliográfica |
|---|---|---:|---|---|---|
| A · texto → puerta → grado | q seguido de r | W+H | Sin ajuste, etiquetas de puerta | Compacta para modelos pequeños. Una omisión bloquea el grado. Auditar recobrado | Silla y Freitas |
| B · texto → citas → decisión | T condicionado a X y a evidencia congelada | W+H | Sin ajuste, IDs y vínculos | Trazable y apta para modelos pequeños. Omisión al recuperar. Medir cobertura de oraciones y comparar con A | ERASER, Xing |
| C · B → verificación → revisión | Minimizar costo con rechazo | W+2H | Verificador ciego y casos conflictivos, umbral validado | Detecta conflictos, pero el mismo modelo puede repetir el sesgo. Comparar a igual cobertura | SelectiveNet |
| D · texto → LLM y reglas → acuerdo | Si discrepan, revisar | W más búsqueda lineal | Reglas congeladas sin entrenamiento | Compatible con modelos pequeños. Sesgo léxico y baja cobertura. Comparar con ambas reglas solas | Cecchini |
| E · texto → pasajes → NLI | Máximo soporte de afirmación con control de contradicción | W más hasta 5K verificaciones por ventana | Índice local y verificador independiente, requiere validación de dominio | Reduce contexto, riesgo de excluir contraejemplos. Medir recall@K y errores NLI | Lewis, FinNLI |
| F · evidencia → umbrales acumulados | u monótonas y revisión si incoherente | W+H si las tres preguntas se agrupan | Requiere puntuaciones válidas para calibración, alternativa discreta sin entrenamiento | Respeta orden, falla con clases escasas. Evaluar MAE y pérdida ordinal | Cao, Guo |

Se propone B primero porque mantiene el presupuesto de A y permite verificar si el fallo ocurre antes de graduar. B2 ya incluía una puerta. La diferencia de B es fijar los identificadores antes de emitir el grado en una llamada separada. D es un comparador prioritario si el presupuesto solo admite una pasada. No se asignan puntos de rendimiento a diseños sin evaluar. Un filtro léxico nunca debe eliminar definitivamente un documento en la comparación principal.

## Agregación

Conservar versiones y deduplicar por familia, actor, obligación y fecha. Una cita sin vínculo no sube el grado. Reunir pasajes que crucen ventanas, resolver actualizaciones según el corte y marcar conflictos contemporáneos. Para estados vigentes distintos conservar el máximo respaldado con su evento. Si todos los tramos son negativos y completos devolver NE. Si faltan tramos marcar incompleto y revisar. Comparar con el máximo original manteniendo ventana y orden. Cada activo exige un vínculo documentado, sin propagar un hecho de BTC a ETH, BNB o SOL.
