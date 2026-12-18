# ¿Qué puede demostrar la evaluación de Bitcoin?

## Diagnóstico retrospectivo E2

El archivo experimental contiene 354 pares de reserva y resultado, 118 por modelo. Se cotejaron los 715 objetos añadidos con GitHub. Se verificaron las 250 decisiones adjudicadas y sus referencias a segmentos. Falta autenticar las respuestas de los modelos y cruzarlas con esas decisiones. El inventario permite comprobar la cobertura esperada de archivos. La tasa de respuestas válidas sigue pendiente.

![Distribución de las 250 decisiones de referencia](e2-support.svg)

El control constante 2 obtiene un error absoluto medio de 0,765 en los 81 pares numéricos y genera 169 falsas alarmas. El diccionario marca cinco casos de liquidez, todos falsos positivos, y omite las 15 referencias numéricas de incertidumbre. Estos controles ilustran por qué la evaluación distingue detección, gravedad y respaldo documental.

En el panel principal CLEAN, el diccionario detectó 35 de 75 casos con evidencia y generó 10 falsas alarmas. Las reglas detectaron 15 de 75 sin falsas alarmas observadas. La exactitud balanceada fue 69,49 % y 60,00 %, respectivamente. La diferencia exploratoria fue de 9,49 puntos porcentuales (IC 95 % de 3,83 a 15,72, con 10 000 remuestreos pareados por familia). El [análisis emparejado](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/e2_postrun/paired_controls.csv) evalúa detección binaria. La clasificación de la gravedad requiere una comparación separada.

[Tablas, matrices y límites por dimensión](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/e2_postrun) · [Cuaderno de reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/e2_postrun/support.ipynb)

CLEAN conserva 41 documentos como vista principal. FULL permite describir los 50. Cada vista se obtiene de la misma ejecución. En liquidez se podrán contar falsas alarmas, pero falta evidencia humana graduada para estimar cuántos riesgos reales se detectan. Tampoco se observó el grado cero en ninguna dimensión. Por eso S quedará indefinido y el diagnóstico no podrá determinar un ganador global. La exactitud de responder siempre NE en FULL es 169 de 250, equivalente al 67,6 %. Esta estrategia omite todos los casos graduables.

La [comprobación previa de E2](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/e2_readiness/retrospective.md) detalla las pruebas, el presupuesto y los límites de interpretación. La ampliación académica queda en pausa.

## Evaluación externa posterior

La pregunta es si cada modelo distingue un riesgo respaldado, la normalidad documentada y la insuficiencia de evidencia al cambiar de acontecimiento, fuente y periodo. El [piloto](piloto.md) aporta experiencia con boletines. La prueba externa todavía requiere 34 familias adicionales como mínimo. Los resultados del piloto no permiten elegir un ganador para este dominio.

## Cómo leer un documento

Las [cinco dimensiones](senales.md) describen mercado, crédito y contraparte, liquidez, regulación e incertidumbre económica. La rúbrica estricta v2 requiere evidencia explícita para 0. NE se almacena como −1 y se excluye de las distancias ordinales. Cada decisión conserva su justificación literal y los identificadores de los segmentos del original inglés. El español sirve de apoyo. Las discrepancias pasan a adjudicación humana.

## De la fuente al panel

El [corpus](corpus.md) de descubrimiento cubre textos institucionales en inglés de 2015–2024. La publicación de varias versiones de un litigio puede elevar el número de textos sin añadir acontecimientos. De 493 registros, 66 familias están admitidas y 52 proceden del DOJ. La concentración de Estados Unidos alcanza 63 de 66. La referencia de 100 familias se limita al marco enumerado.

![Capacidad y cobertura temática bajo las reglas de extracción](frame38.svg)

Las palabras próximas a Bitcoin sirven para auditar cobertura. De las 94 investigaciones, 46 presentan términos de liquidez y solo 11 de las 84 secciones candidatas conservan esa señal. Una expresión puede aludir al diseño técnico o al costo de negociar. Solo la lectura contextual permite decidir. Los artículos se mantienen separados de las noticias.

## Del formulario al contraste

A requiere 100 eventos y 40 relecturas aleatorias. B enriquece la cobertura financiera. C examina la transferencia a secciones académicas. Se propone repartir las 50 plazas secundarias por igual, con diez relecturas en cada estrato. Esta alternativa sigue sin adoptar. Cada bloque contiene cinco formularios. El cegamiento impide mostrar predicciones, decisiones previas o motivos de selección. Una relectura por la misma persona mide concordancia intraevaluador. La memoria, la asistencia de IA y la exposición anterior pueden inflarla.

Qwen, Llama y Gemma se estudiarán por separado con V4-B1 y V4-B2. Los controles de abstención y las reglas congeladas permiten medir la utilidad de cada sistema frente a estrategias sencillas. Los controles aprendidos solo pueden ajustarse con datos independientes de desarrollo.

$$
S=\frac{1}{10}\sum_{d=1}^{5}(A_{\mathrm{NE},d}+A_{\mathrm{grado\ respaldado},d}).
$$

El primer término mide aciertos en referencias NE. El segundo exige un grado exacto y evidencia confirmada en las referencias numéricas. Una salida inválida permanece en su denominador. Si falta un estrato o una revisión necesaria, S queda indefinido. Las diferencias pareadas se remuestrean por familia con 10 000 réplicas. La precisión ordinal se informa con su cobertura numérica.

## Qué incertidumbre permanece

![Potencia, soporte y costos proyectados](sensitivity38.svg)

En la simulación con 100 familias independientes, una mejora de 0,10 se detectó en el 60,03 % de las réplicas. La dependencia y los errores de respaldo redujeron la potencia al 12,98 % en un escenario conjunto. Las tasas dependen de supuestos y no describen el desempeño de ningún modelo. Una diferencia no significativa tampoco demuestra equivalencia.

[Informe y métodos reproducibles](https://github.com/jassan-bit/LLMtextual_2026/tree/main/phase3e8) · [Tablas y notebook de CPU](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/phase3e8) · [Auditoría previa](d1-internacional.md)
