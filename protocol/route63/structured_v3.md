# V3 · Selección de oraciones y presupuesto de salida

**14 de diciembre de 2026 · E1-ESTRUCTURA-V3-01 · Desarrollo exploratorio**

[Colab en CPU](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_estructura_v3.ipynb) · [Configuración bloqueada](structured_v3.json) · [Resultados agregados](../../results/diagnostics/e1_v3/) · [Selección de candidatos](selection_v3.md)

Las dos campañas anteriores consumieron 174 y 87 solicitudes. V3 registró **cero llamadas a modelos entrenados**. Los 17 boletines de julio a octubre de 2024 y sus 29 ventanas quedan en desarrollo. La comparación siguiente es descriptiva.

## Diagnóstico antes de intervenir

Se cotejaron las marcas de los 87 intentos, los mensajes originales, el hardware, las versiones, los tokens y las huellas de salida. El reanálisis con las oraciones originales reprodujo el resumen de V2. El filtro exigía JSON, orden, consistencia de máximos y citas contiguas del texto. Una lista de identificadores podía abarcar toda la ventana. El cierre de la lista no reservaba espacio para escribir las citas correspondientes ni las dimensiones pendientes.

| Medida en V2 | Qwen | Llama | Gemma |
|---|---:|---:|---:|
| Truncadas / 29 | 21 | 27 | 1 |
| Truncadas durante Mercado | 10 | 22 | 0 |
| Truncadas durante una cita | 15 | 13 | 1 |
| Truncadas con alguna lista de al menos diez identificadores | 15 | 24 | 1 |
| Episodios cerrados repetidos exactamente en fragmentos truncados | 0 | 16 | 0 |
| P95 de longitud de justificación cerrada, caracteres | 263,0 | 107,0 | 138,5 |
| Mediana de identificadores por lista iniciada | 2 | 18 | 1 |
| Proporción de caracteres en campos de cita abiertos o cerrados | 51,5 % | 52,3 % | 18,5 % |

Las filas se superponen. El umbral de diez identificadores es un diagnóstico posterior, no un criterio de exclusión. Cuarenta de las 49 respuestas truncadas lo alcanzaron y ninguna de las 38 completas lo hizo. Nueve truncamientos tuvieron otra configuración. La salida de Mercado consumió 16.147 de 27.859 tokens en Qwen, 25.454 de 29.040 en Llama y 2.368 de 8.878 en Gemma. Las justificaciones de Qwen fueron más largas, pero las de Llama fueron cortas incluso en respuestas fallidas. Limitar solo su longitud dejaría intacta la expansión de listas y citas.

Los marcadores de la clave de dimensión se verificaron en los tokenizadores nativos. Los identificadores 42539, 43639 y 40676 corresponden a esa clave en B1, B2 y B3. Cada transición se asigna al comienzo del token de la clave siguiente. El prefijo inicial se asigna a M y el cierre al último registro iniciado. El número de marcadores debe coincidir con las aperturas del texto. Se conserva la suma de tokens por ventana. Se cuentan las cadenas completas, los identificadores visibles y los episodios cerrados, sin reparar prefijos. Las repeticiones se calculan dentro de cada dimensión y ventana. La misma cita puede repetirse de forma legítima. Los grupos de 16 tokens repetidos incluyen sintaxis fija.

## Qué cambia la intervención

El [motor](../../src/structured_v3.py) usa una lista compacta por dimensión. Los campos posicionales son dimensión, grado, justificación, dato faltante y episodios. Cada episodio contiene actor, evento, exposición, grado e identificadores. El contrato conserva los cinco niveles, incluidos NE y cero, los episodios múltiples y las reglas de orden y máximo. El texto libre debe contener al menos una letra o dígito y superar un filtro de marcadores vacíos. Esto no garantiza su pertinencia.

1. Se valida la sintaxis durante la selección voraz. El decodificador solo considera continuaciones admisibles. La prueba del fin de secuencia es independiente.
2. Para presupuesto B y D dimensiones, el techo acumulado de la dimensión d es floor[d(B−1)/D], con d desde uno. Se retiene una posición final de parada. El remanente se acumula. Una cota conservadora contabiliza delimitadores, identificadores, texto obligatorio y un episodio adicional si todavía falta alcanzar el máximo. La base de cálculo es un token por byte ASCII. La reserva limita también las justificaciones sin fijar una longitud idéntica para todos los idiomas.
3. Un candidato rechazado por falta de espacio activa una marca de presión. No se inserta un grado de oficio, no se completa una respuesta interrumpida y no se recortan episodios ya emitidos. Un máximo de longitud puede influir en las selecciones posteriores. Los casos con presión, episodios repetidos, títulos como único respaldo, listas largas o un cero acompañado de lenguaje de ausencia se conservan para revisión. Se informarán por separado la completitud y la aceptación sin marcas.
4. La proyección recupera la oración completa de cada ID seleccionado, con su propia versión. El texto que produjo el modelo permanece separado. Ninguna cita se incorpora por búsqueda de una oración alternativa. La coincidencia literal de V3 es mecánica y pierde valor como prueba de pertinencia. La revisión debe confirmar los participantes, la consecuencia, la negación, el alcance y el vínculo económico.
5. La gramática admite una consulta por dimensión como alternativa separada. En CPU, la instrucción conjunta consumió 210.316 tokens de entrada y la separada 1.050.855. Esta última requeriría 435 llamadas, fuera de la campaña propuesta. No se reserva ninguna de ellas.

## Pruebas de CPU y decisión de presupuesto

La [versión fijada](https://github.com/jassan-bit/LLMtextual_2026/tree/8f70ad4751fc97872fb6d0404ab98b3d4309b3dd) se ejecutó en un proceso sin CUDA y sin acceso al Hub, dentro de una sesión de Colab que ya tenía GPU asignada. Los controles usaron los tres tokenizadores de las revisiones registradas y ninguna ponderación del modelo. En CPU local se repitió el control nativo de Qwen. Los textos de las pruebas son artificiales.

| Secuencia de control admitida | 1.024 | 2.048 | 4.096 |
|---|---:|---:|---:|
| Ejemplo de formato | 87/87 | 87/87 | 87/87 |
| Justificación repetida 260 veces por dimensión | 0/87 | 87/87 | 87/87 |
| Justificación repetida 480 veces por dimensión | 0/87 | 0/87 | 87/87 |

Las pruebas repiten una palabra de control, sin asumir que la distribución sea representativa. Las 87 entradas admitían los tres tamaños por contexto. Ninguna tasa de esta tabla estima el rendimiento de los modelos entrenados. Retokenizar las 38 salidas V2 terminadas produjo 14.600 tokens en JSON canónico, 11.222 al omitir las citas y 7.624 al compactar los campos. La prueba conserva los textos inválidos en sentido semántico y no intenta reconstruir las 49 salidas restantes. El efecto sobre las truncadas aún se desconoce.

Se propone **2.048** como punto intermedio para el primer ensayo conjunto. Para distinguir serialización y presupuesto se deberá registrar por separado una ablación a 1.024 antes de atribuir un efecto a la gramática. La comparación a 4.096 queda como sensibilidad. Cada condición adicional necesita su propia autorización.

| Límite | Minutos a longitud completa | Unidades al ritmo histórico |
|---|---:|---:|
| 1.024 | 47,69 | 10,41 |
| 2.048 | 95,38 | 20,82 |
| 4.096 | 190,75 | 41,65 |

El escenario usa 29 veces el límite por modelo multiplicado por los segundos de V2 por token de salida. Se aplica la referencia previa de 13,1 unidades/h. No constituye una tarifa vigente ni un techo de facturación. La longitud efectiva, el procesador de logits, la preparación, la asignación y las esperas pueden cambiar el costo. La referencia de hardware es A100 con BF16. No se autoriza sustituir el dispositivo.

## Ejecución y custodia

La versión actual exige una nueva liberación explícita de la configuración además del permiso de campaña. No hay autorización disponible. Los chequeos usan procesos aislados y los secretos de Colab bajo demanda. El programa no sube predicciones. El registro futuro requiere una única carpeta persistente privada, ajena al repositorio, con la marca PRIVATE_PERSISTENT y soporte de enlaces físicos. El responsable debe preservar esa misma carpeta entre sesiones. Cambiar de carpeta podría duplicar intentos. El motor verifica identidad de entradas, manifiesto y huellas. Las reservas se crean en modo exclusivo. Un intento interrumpido debe auditarse manualmente antes de cualquier continuación. El módulo exporta solo conteos de 87 registros completos.

**Exposición existente.** El repositorio fue convertido en público después del respaldo V2. Su historial contiene respuestas, citas e identificadores de tokens. Separar un árbol público limpio de un archivo privado con control de acceso es la opción recomendada. Mantener los manifiestos, las pruebas, la documentación y los agregados en la copia pública. Conservar los originales, anotaciones, referencias y trazas bajo acceso restringido. Una eliminación ordinaria del árbol actual dejaría las revisiones anteriores. Cambiar visibilidad o sanear el historial requiere autorización aparte. El ZIP del libro no incluye el respaldo literal.

## Reproducción

Con las dependencias del proyecto, desde la raíz de una copia autorizada y sin ejecutar inferencia:

~~~bash
python -m unittest discover -s tests -v
python -m src.structured_audit --validation-dir /ruta/privada
python -m src.v3_diagnostic /ruta/privada --output /tmp/diagnostico_v3
python -m src.v3_tables
python colab/pack_v3.py /tmp/kit_nuevo_v3.zip
~~~

La comparación con A y B exige las dos lecturas privadas confirmadas junto al archivo de validación. El cálculo de longitud de las tres representaciones se reproduce con la función serializations de src/v3_tables.py y el tokenizador nativo local. Las tablas públicas se reconstruyen sin las lecturas individuales.
