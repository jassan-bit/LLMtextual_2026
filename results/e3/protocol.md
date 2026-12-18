# E3.7–11 | Protocolo candidato sin activar

## Muestreo, disponibilidad y separación

Los 50 originales quedan en desarrollo. [El inventario de fuentes](sources.csv) contiene candidatos para cribado, no documentos admitidos. Los comunicados de emisores son declaraciones atribuidas. Una atestación no equivale a prueba de estabilidad para cualquier activo. Una suspensión técnica se compara con retiros efectivamente restringidos. Una desvinculación de USDC no se etiqueta automáticamente como riesgo de BTC. Buscar profundidad, insolvencias, liquidaciones, atrasos y restablecimiento explícito, junto con menciones incidentales, consultas y episodios negados.

Construir un marco de fuentes con publicaciones originales en inglés de 2023–2024. Registrar URL canónica, hash, licencia, publicación inicial, primera disponibilidad acreditada en UTC, revisiones y activo. Antes de admitir un texto, excluir todo solapamiento con E1, D1, E2, material de prompts y pruebas futuras. Excluir fechas dudosas y reservar 2025 y enero–agosto de 2026 para la evaluación financiera. Los documentos posteriores o anteriores del inventario solo orientan búsquedas. Si no hay suficientes familias no invadir periodos reservados.

Agrupar por evento, actor, expediente, fecha y versiones, revisar manualmente pares similares. Conservar juntas traducciones, referencias cruzadas y menciones multiactivo. Ordenar familias por primera disponibilidad. Separar piloto inicial, validación posterior y prueba externa posterior sin cruces. Excluir del piloto una fuente destinada a transferencia. Dentro de cada periodo seleccionar al azar por emisor y activo con probabilidades conocidas y semilla 1701. El panel representativo respeta el marco, documenta no respuesta y pondera por inversa de inclusión cuando proceda. El panel enriquecido independiente usa metadatos anteriores a la lectura y tipos de incidente para buscar M, L, estabilidad y negativos difíciles. No seleccionar según salidas LLM. Publicar su desempeño por separado.

|Total con E2|Nuevos|Piloto|Validación|Prueba representativa|Enriquecido|Formularios por persona|Horas por persona a 10–20 min|
|---:|---:|---:|---:|---:|---:|---:|---:|
|100|50|5|7|30|8|50|8,3–16,7|
|150|100|10|15|60|15|100|16,7–33,3|
|250|200|20|30|120|30|200|33,3–66,7|
|550|500|50|75|300|75|500|83,3–166,7|

Son objetivos por familias sin fragmentarlas, sujetos a redondeo. Si se aprueba el escenario de 250, empezar por sus 20 de piloto. Cada persona completaría 20 formularios en esa fase, 40 entre ambas, más adjudicación. Medir duración real. Antes del cierre fijar reglas y estimar prevalencia y discordancia sin mirar resultados de prueba.

## Potencia y precisión

La [rejilla](tables/power.csv) estima para una dimensión la diferencia pareada de aciertos dentro de un estrato de referencia, por ejemplo sensibilidad entre positivos. No equivale a potencia exacta del estimando macro. Se usa una aproximación normal de McNemar bilateral con discordancia d=0,30, potencia 80 %, alfa 0,05/K (cota conservadora de planificación), señal δ de 0,10 o 0,15, tamaño medio familiar m=1,25 y correlación ρ. n efectivo = n de prueba × prevalencia / [1+(m−1)ρ]. Para tasas de referencia alteradas se presenta una sensibilidad estilizada que invierte aleatoriamente el signo pareado con probabilidad e, de modo que δ efectiva = δ(1−2e). No mide el error humano real ni modela todos los efectos de reclasificar el estrato.

La semiamplitud orientativa máxima normal es 0,98/√n efectivo. Los valores mayores de uno y los estratos con muy pocos casos indican fallo de la aproximación. No son intervalos utilizables. Para ±10 puntos se necesitan aproximadamente 97 positivos y 97 negativos efectivos por dimensión para cada tasa. Si la prevalencia es cero, aumentar una muestra idéntica no resuelve la falta de soporte.

Con prevalencia 20 %, ρ=0,30, K=3, δ=0,15 y e=0, los tamaños efectivos positivos son 5,6, 11,2, 22,3 y 55,8. Ningún escenario asegura precisión suficiente. La aproximación exige 736 documentos de prueba, alrededor de 1.227 nuevos si se mantiene el 60 % para prueba, más 50 históricos. Es una ilustración condicionada, no una cuota universal. Recalcular tras el piloto con prevalencias por activo y dimensión, distribución de tamaños y covarianza de diferencias por familia. Validar mediante remuestreo de familias piloto y simulación de estadísticos bajo efectos prefijados antes de fijar el tamaño definitivo. Con soporte escaso usar límites binomiales y potencia exacta condicional cuando haya independencia. Evitar prometer conclusiones por activo cuando solo alcance para estimaciones globales.

## Registro estadístico propuesto

La propuesta E3 no modifica el contraste histórico S. Se congelarán código, revisiones, marco y estimandos antes de examinar la prueba. Comparación principal propuesta: Qwen V5-B frente al diccionario fijo en detección. Se elige Qwen por el diagnóstico E2 ya expuesto. Evaluar una sola vez en nuevas familias. Para d en MCLRU estimar la semisuma de sensibilidad y especificidad de cada sistema, ponderada por diseño dentro de clase. Promediar las cinco semisumas con igual peso. El efecto Δ es la diferencia entre promedios. La unidad de remuestreo es la familia completa. Si algún denominador es cero el global es no estimable, sin renormalización silenciosa.

H0 Δ≤0 frente a H1 Δ>0. IC bilateral de 95 % por 10.000 remuestreos pareados de familias dentro de estratos de muestreo, semilla 1701. Solo declarar evidencia favorable si el límite inferior supera cero y el procedimiento tiene cobertura comprobada. Margen práctico candidato de 0,10 por justificar antes de congelar con costos de omisión y revisión. Para afirmar beneficio práctico exigir límite inferior sobre ese margen. Registrar remuestreos sin soporte y suprimir el intervalo si falla el soporte. Para series relacionadas repetir por bloques temporales 2, 4 y 8 y ponderación equitativa por familia.

Secundarias: B frente a V4-B2 en tres modelos, y B frente a reglas en tres modelos, familia de seis con Holm al 5 % y posiciones no estimables conservadas. Prueba de permutación por intercambio de sistemas dentro de familia completa solo bajo intercambiabilidad justificable, 10.000 permutaciones y corrección más uno. McNemar exacto solo para un par binario por unidad independiente. Friedman requiere bloques independientes completos con tres o más sistemas, una medida comparable por bloque y corrección por empates. No calcular exactitud balanceada familiar sin ambas clases. Usar fracción de decisiones exactas por familia para esa comparación exploratoria. Informar diferencias absolutas y soporte por activo, fuente y dimensión.

Registrar fallos de entrada, esquema, tiempo, falta de datos, NE y revisión por separado. Conservar todas las posiciones programadas con referencia adjudicada. Una remisión o fallo no suma acierto en el estimando principal, independientemente de la clase. Publicar sensibilidad y especificidad operativas, precisión, F1 y MCC en salidas válidas, junto con cobertura y límites extremos de faltantes. No transformar una abstención en negativo. Excluir referencias irresolubles según reglas previas, documentar el flujo y análisis extremo. AUROC, AUPRC, Brier, ECE con diez intervalos predefinidos y diagramas de fiabilidad solo si existen puntuaciones adecuadas. Omitir celdas sin soporte.

Para intensidad reportar MAE, RMSE, kappa cuadrático, Spearman y grado exacto en pares numéricos, con recuento y subconjunto común. Además reportar aciertos exactos sobre todos los graduables, incluidas omisiones como fallos. Para evidencia usar precisión, recobrado y F1 por conjuntos de IDs y una auditoría ciega de implicación económica. Admitir evidencia alternativa válida por adjudicación independiente. Reportar proporción apoyada y proporción sin respaldo entre afirmaciones revisadas, con indecidibles separados. Publicar fracción de casos con detección, grado y cita correctos junto a sus componentes. Para revisión medir cobertura, error condicionado, curva riesgo–cobertura y carga humana. Ninguna suma ponderada retrospectiva decide la selección.

## Ablación E3 independiente de las simulaciones E2.1

|Paso|Único cambio planeado|Medida de diagnóstico|
|---|---|---|
|A0|V4-B2 congelado|Referencia reproducida en los nuevos textos|
|A1|Separar llamada de puerta y grado|Omisiones antes del grado|
|A2|Fijar citas antes de decidir|Recobrado de evidencia|
|A3|Campo y comprobación explícita del mecanismo ya exigido por la rúbrica|Falsas alarmas con mención incidental|
|A4|Verificador ciego|Apoyo semántico|
|A5|Permitir revisión|Cobertura y costo|
|A6|Reglas fijas como contraste|Desacuerdos con reglas|
|A7|Deduplicación y resolución de eventos|Errores por longitud|
|A8|Integración y pruebas de retirar un componente|Sensibilidad a interacción|

A8 reproduce A7 si todo está activado y no cuenta como evidencia adicional. Además del recorrido acumulativo, retirar una pieza a la vez del sistema completo en desarrollo. Mantener pesos, revisión, orden, ventanas, información, temperatura, semilla, decodificación y tope de tokens. Comparar bajo dos regímenes predefinidos: mismo presupuesto total y costo natural. Para separar el número de llamadas, usar una condición de reconsideración genérica con igual número de pasadas y tokens disponibles. No sumar llamadas vacías como trabajo útil. Informar diferencias de contexto y tiempo. Sin presupuesto equiparable limitar conclusiones a la estrategia completa.

## Cómputo

[Recursos](tables/resources.csv) y [presupuesto](tables/budget.csv). Se usó la media por ventana de los tres V4-B2 de E2, 177 ventanas en total. Máximos observados de asignación de 3,18, 2,59 y 6,07 GiB. No predicen el máximo de diez modelos. El escenario bajo, central y alto supone 1, 1,18 o 1,6 ventanas por documento, 25 %, 50 % o 100 % de ventanas activas y multiplicadores de longitud y tiempo 0,8, 1 y 1,5. Redondeo hacia arriba antes de multiplicar por modelos. Se añade una carga de cinco minutos por modelo y 25 % de margen, según el [protocolo E2](../../protocol/e2/README.md). Se extrapola el costo de cada pasada como una ventana B2. Los datos no permiten medir aún la duración del segundo paso, búsqueda NLI, memoria de modelos nuevos ni tiempo de interrupción.

A100 usa tiempo base y 9,59 unidades/h históricas. L4 usa 2,5 veces el tiempo de generación y 2,73 unidades/h como sensibilidad heredada sin medición E2 en L4. El lanzador E2 exigía A100. [Colab](https://research.google.com/colaboratory/faq.html) puede cambiar disponibilidad y condiciones. No son cotizaciones actuales. Diez modelos representan diez equivalentes al promedio, sin garantía de cabida en memoria. Los costos por documento cubren el panel entero y por posición dividen por documentos × modelos × cinco. La tabla estima cada candidato por separado, sin incluir A0 ni una campaña completa de ablación en su precio. Para E falta el costo de NLI. La tabla de potencia y el presupuesto son independientes, ejecutar el piloto no autoriza evaluar la prueba.
