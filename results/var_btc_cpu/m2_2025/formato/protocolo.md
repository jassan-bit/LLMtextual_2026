# Residualización del formato antes de PCA

Diagnóstico exploratorio sobre periodos conocidos. Se fija la especificación antes del cálculo. No usar retornos ni cambiar Qwen o CAViaR.

- Ajustar mínimos cuadrados por titular con intercepto en los 2.077 ejemplos del bloque 2024, restar solo la parte explicada por covariables centradas y congelar. Sin renormalizar residuos antes de PCA. Regresión simultánea para las 1.536 coordenadas, sin indicadores del medio.
- Principal, formato completo. Fracción de palabras con inicial mayúscula según el estudio de eventos, longitud en caracteres, proporción de puntuación Unicode y de dígitos, número de expresiones numéricas, presencia de porcentaje y dólar. Sensibilidades, solo iniciales, formato sin las cuatro variables numéricas y formato completo con peso igual por medio. Referencia sin corrección.
- Reestimar PC1 de las medias diarias de entrenamiento por variante, con peso igual por fecha. Aplicar sin reajustar. Medir por separado la asociación de formato con la señal y con la composición por medios.
- Repetir cinco exclusiones en días afectados con otra fuente. Exigir simultáneamente 0,80 en similitud matricial centrada, correlación y concordancia de Lin por escenario. No relajar el criterio.
- Conservar los 80 pares revisados y los controles léxicos originales. Contrastar cosenos centrados, distancia en PC1 y concordancia. Calcular el cambio respecto al original con remuestreo pareado de 5.000 réplicas por día. Incluir los 126 candidatos y el subconjunto de solapamiento moderado. No inferir equivalencia ni utilidad para el VaR a partir de estas medidas.
