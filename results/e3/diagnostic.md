# E3.1–2 | Qué explican los registros

## Evidencia comprobada

Se leyeron los archivos agregados de la revisión ad4acb841aa2cebe8ed7d2fdb8e9c9573a215e01. La rutina analyze.py contrasta matrices, márgenes, ventanas, aciertos, errores y controles. FULL conserva 50 documentos en 43 familias, con 47 de una ventana y tres de 2, 3 y 7. Las 59 ventanas de cada condición cubren los mismos 250 pares documento–dimensión. El tamaño informativo no es 1.500 observaciones independientes. Las 354 ventanas constan completas y sin corte por límite. Autenticación y cotejo individual dependen de los originales sellados. Las dos lecturas del mismo evaluador estiman repetibilidad. No prueban acuerdo entre personas.

| Etapa | Mecanismo documentado | Límite de la comparación |
|---|---|---|
| [V1](../../protocol/prompt.md) | Objetos, citas y motivos de insuficiencia | El borrador no garantiza el texto exacto renderizado en cada corrida |
| [V2](../../protocol/prompt_v2.txt) | Cinco objetos ordenados con grados de texto y episodios | Longitud y completitud deben evaluarse antes de la calidad |
| [V3.1](../../protocol/route63/release_v31.md) | Serialización compacta y control de estructura | Una oración recuperada literalmente puede ser irrelevante |
| [V4-B1](../../protocol/v4b/V4-B1.txt) | Grado directo con −1 disponible | Las 750 posiciones terminaron numéricas |
| [V4-B2](../../protocol/v4b/V4-B2.txt) | Indicador E previo al grado dentro de una respuesta | La señal se decide antes de escribir las citas |

[El decodificador](../../src/v4b.py) admite −1 en B1 y lo exige si E vale cero en B2. Así se corrige la hipótesis de que el esquema obliga siempre a asignar un número. Hacen falta trazas por paso para estudiar presión del límite, tokenización, probabilidad de iniciar −1, restricciones en la ruta y efecto del orden. Los contadores de cambios de argmax no indican en qué decisión ocurrió cada cambio.

## Descomposición pareada

B1 produjo 507 falsas alarmas de las 941 (53,88 %). Esta fracción localiza el error. La proporción causada por el formato es desconocida. Como todas las decisiones B1 eran numéricas, de los mismos 507 negativos B2 corrigió exactamente 73 y conservó 434 falsas alarmas. La tasa de falsos positivos bajó de 100 % a 85,60 %. Sobre 243 positivos, B2 perdió 37 y conservó 206. La diferencia neta fue 36 aciertos binarios en 750 posiciones, aunque la exactitud balanceada bajó de 50 % a 49,59 %. Los cambios en severidad se evalúan por separado.

En M y L se acumularon 276 y 278 falsas alarmas, 554/941 (58,87 %). Ambas dimensiones contienen 594/1014 oportunidades negativas (58,58 %). Sus tasas fueron 93,88 % y 92,67 %. El volumen refleja sobre todo la composición del corpus. R concentró 22/37 omisiones y 264/486 oportunidades positivas. Para Qwen B2 los cinco falsos negativos de crédito y doce regulatorios requieren inspección prioritaria. En L faltan positivos y en R hay solo seis negativos por condición. Ningún grado humano es cero. El criterio histórico S permanece sin estimarse.

El diccionario obtuvo 36 VP y 152 VN. Qwen B2 obtuvo 60 VP y 50 VN. El diccionario pierde 24/81 de sensibilidad y gana 102/169 de especificidad frente a Qwen. La semisuma de esas diferencias aporta 15,36 puntos de detección balanceada. La regla más estricta produjo un falso positivo pero omitió 66/81 positivos. Ningún control binario estima por sí mismo gravedad o evidencia. Dado que el corpus mezcla comunicados regulatorios y contenido técnico, hay que contrastar la transferencia por emisor.

Los [estratos](tables/source.csv) muestran en Qwen B2 26/31 falsas alarmas en CFTC y 10/22 en FTC. Cambian también el tema y la distribución. Por longitud se publicaron estratos con al menos cinco documentos. La cola de más de 60 segmentos queda fuera de esa tabla. Solo tres documentos son multiventana. Incluso si el máximo explicara todos sus errores, afectaría como máximo 90/941 falsas alarmas (9,56 %), y 45/434 en B2. El máximo conserva cualquier episodio numérico frente a NE. Con errores independientes de probabilidad p en w ventanas negativas, la probabilidad de alguna falsa alarma sería 1−(1−p)^w. La independencia es ilustrativa.

## Hipótesis y verificación

Que un término técnico active una dimensión, que una acusación se lea como pérdida, que la cercanía a BTC sustituya el vínculo, o que un modelo pequeño no resuelva la negación son hipótesis. La [taxonomía](taxonomy.csv) permite etiquetas múltiples. E01–04 son resultados. E05–18 requieren lectura o trazas. En particular E13 no equivale a cualquier desacuerdo entre cero y NE. [Las citas](../e2_diagnostic/citations.csv) de Gemma B2 coinciden parcialmente en 35/72 pares frente a 16/60 de Qwen B2. Esos conteos no identifican respaldo semántico. No hay ejemplos individuales Sxxx comprobables en las matrices y no se inventaron.

## Procedimiento privado sin llamadas a modelos

1. Seguir [la auditoría local de E2](../e2_review/audit.md) y usar la copia privada autorizada con D1 adjudicado, texto numerado y registros autenticados. La comprobación del sobre por sí sola no reconstruye D1.
2. Desde la raíz, en el mismo proceso privado que ya contiene docs, rows y human, ejecutar el bloque siguiente. Usa el replay en memoria. No escribir la base, los identificadores, las claves ni las respuestas en Git.
3. Interpretar cada fila como dimensiones y condiciones repetidas. Comparar tasas con y sin término dentro de fuente, longitud y dimensión en familias distintas. Si falta soporte, declarar NA. Revisar evidencia y casos sin palabras objetivo con codificación ciega y orden aleatorio. La dependencia causal del término requiere después una intervención controlada con aprobación.

~~~python
from src.e2.replay_closed import recover, replay
from results.e3.local_audit import summarize
frame, windows = replay(docs, recover(docs, rows), rows, human)
summary = summarize(frame, docs)
~~~

El resultado permanece local. El programa cuenta asociaciones con términos exactos en texto inglés, incluidas las menciones del título. No ejecuta inferencias ni adjudica errores semánticos. Se probó la validación de entradas, sin acceso a los objetos privados. El análisis por palabra sigue pendiente.
