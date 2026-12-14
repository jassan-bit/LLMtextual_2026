# Diez candidatos · reglas para una validación independiente

**Versión de desarrollo del 14 de diciembre de 2026.** El resultado actual permite diseñar la comparación. La ejecución queda pendiente de comprobar V3 con predicciones reales, disponer de referencias suficientes y cerrar el registro de pesos y tokenizadores. Ningún candidato tiene puntuación.

## Panel y separación temporal

El [registro de modelos](../models.csv) identifica los diez candidatos. M1 y M2 son Qwen, M3 es Llama, M4 es Mistral, M5 y M6 son Gemma, M7 y M8 son Phi, M9 es OLMo y M10 es Granite. B1, B2 y B3 son referencias. El control clásico C y la regla T de abstención no participan en la selección.

1. Congelar para cada modelo la revisión de pesos y de tokenizador, plantilla de chat, preparación de mensajes, licencia aplicable, acceso, precisión, versión de bibliotecas, dispositivo, contexto y costo. Verificar que la gramática sea compatible con cada vocabulario mediante codificación y decodificación nativa. La implementación probada de B1–B3 no acredita compatibilidad con las otras arquitecturas. Si falta un candidato, registrar el motivo y aplazar la selección del panel completo.
2. Asignar por familia de hechos todas las traducciones, duplicados y secuelas. Fijar cronológicamente desarrollo, nueva validación de selección, calibración y evaluación final. Excluir de selección y prueba los 17 boletines ya inspeccionados, las prácticas y las familias que cruzan fronteras. La selección requiere evidencia numérica y NE en las cinco dimensiones. Fijar tamaño por potencia y frecuencia de estratos antes de puntuar. No reutilizar como prueba independiente un periodo cuyo contenido ya se inspeccionó.
3. Antes de ver resultados, congelar ventanas comunes con solapamiento de una oración, contrato, límite, orden, semillas, tratamiento de empates y registro de infraestructura. Calcular las ventanas con el menor contexto admisible entre los diez. Mantener idéntica la evidencia visible. Registrar por separado cualquier variación en la plantilla nativa. No sustituir un modelo sin documentar una nueva versión del panel.
4. Realizar lectura doble independiente, con versiones barajadas y lectores ciegos a las predicciones. Un tercero adjudica grados y episodios, verifica actor, evento, exposición, atribución, alcance, negación y consecuencia económica. Cada predicción numérica recibe un juicio de respaldo en una segunda pasada ciega a identidad y formato. Los desacuerdos y las abstenciones se conservan. Una opinión de IA debe declararse y no se presenta como adjudicación humana.

## Puntuación, aceptación y selección

Se mantienen las ecuaciones del artículo. Para cada dimensión d, S_d promedia con pesos 1/2 la fracción de NE recuperados en los NE adjudicados y la fracción de grados exactos con respaldo confirmado en los casos numéricos. Cada denominador contiene todos sus casos, incluso salidas inválidas. S promedia las cinco dimensiones. Si falta un estrato o una revisión de respaldo exigida, S se deja vacío. No se sustituye por exactitud condicionada a las respuestas fáciles. El micro-F1 de episodios requiere las cinco claves canónicas y emparejamiento uno a uno por ocurrencia según la [ruta 6.3](plan.json).

El criterio primario es S medio en validación nueva. Deben constar la cobertura técnica, el porcentaje de citas pertinentes y el análisis de robustez antes de seleccionar. Los empates exactos se resuelven por menor costo medido por documento, menor latencia p95 y finalmente ID de candidato. Se conserva el criterio publicado. Una prueba posterior no puede cambiar el ganador elegido en validación.

Como diagnóstico, reportar por dimensión matrices con NE y 0–3, una columna adicional de inválidos, cobertura, precisión, sensibilidad y F1 de evaluabilidad, micro-F1 y macro-F1 de etiquetas, kappa nominal y binario. Calcular MAE y kappa ponderado linealmente solo para pares numéricos con soporte suficiente. Registrar la proporción de proposiciones apoyadas, contradichas e insuficientes. Una referencia ausente o en desacuerdo no prueba una invención. Las citas recuperadas mecánicamente requieren revisión de contenido.

Comparar por pares usando las mismas 10.000 extracciones de familias, con semilla 1701. Informar intervalos al 95 %, réplicas sin denominador, sensibilidad a dependencia temporal, estabilidad por familia y por fuente, variación de semillas cuando exista aleatoriedad, picos de memoria, preprocesamiento, tokens y costo por documento. Las pruebas de robustez no alteran de forma retrospectiva el criterio de desempate. Para el verificador ordinal posterior aplicar los contrastes frente a los 14 rivales, el ajuste de Holm y la potencia conjunta definidos en el artículo.

## Decisión actual

Se pospone la clasificación. Los niveles 2 y 3 carecen de casos de referencia en estas lecturas, Mercado y Regulación carecen de ejemplos numéricos y las cinco dimensiones presentan decisiones que requieren revisión. La utilidad para VaR requiere otro estudio con alineación UTC, información disponible al origen y evaluación temporal intacta.

