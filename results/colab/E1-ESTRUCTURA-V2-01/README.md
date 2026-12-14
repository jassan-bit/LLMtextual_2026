# Cinco señales de riesgo de Bitcoin · Generación estructurada

**14 de diciembre de 2026 · E1-ESTRUCTURA-V2-01 · Estudio exploratorio**

El filtro aumentó las ventanas válidas de 1 a **38 de 87** (43,7 %). Los modelos completaron **17 de 51 combinaciones de modelo y boletín**. Las 49 respuestas incompletas alcanzaron el límite de 1.024 tokens. Un JSON bien formado puede atribuir riesgos sin respaldo económico. La validez técnica por sí sola no permite elegir un ganador.

[Tabla con las nueve condiciones](comparison.csv) · [Auditoría](audit.json) · [Protocolo](../../../protocol/route63/structured_v2.md) · [Piloto inicial](../E1-COLAB-VALIDACION-01/summary.csv) · [Informe académico](../../../paper/llm_bitcoin.pdf)

## Comparación con la instrucción compacta

Cada flecha muestra el recuento del piloto compacto seguido del recuento con el filtro. Cada modelo recibió las mismas 29 ventanas de los mismos 17 boletines. Los totales repiten esos documentos entre modelos. Un boletín se considera completo cuando todas sus ventanas cumplen el contrato en las cinco dimensiones.

| Modelo | JSON legible / 29 | Esquema / 29 | Ventanas válidas / 29 | Boletines completos / 17 | Truncadas con filtro / 29 |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B-Instruct | 0 → 8 | 0 → 8 | 0 → 8 | 0 → **1** | 21 |
| Llama-3.2-1B-Instruct | 16 → 2 | 0 → 2 | 0 → 2 | 0 → **0** | 27 |
| Gemma-2-2B-IT | 28 → 28 | 1 → 28 | 1 → 28 | 0 → **16** | 1 |
| **Total** | 44 → 38 | 1 → 38 | 1 → **38** | 0 → **17** | **49** |

La cantidad de JSON legibles bajó de 44 a 38, mientras que las respuestas que pasaron todas las reglas aumentaron de 1 a 38. Llama ilustra la diferencia. Antes producía 16 JSON legibles y ninguno se ajustaba al esquema. Con el filtro generó dos JSON legibles y ambos fueron válidos.

El control de sintaxis exige que el contenido completo se pueda leer como JSON. El esquema exige estructura, tipos y campos. La validación añade reglas de orden, coherencia del grado y coincidencia literal de cada cita con su oración. Una salida truncada se conserva sin completar ni corregir.

## Decisiones por ventana

| Bloque | NE | Grado numérico | Inválidas | Citas | Autorización del bloque |
|---|---:|---:|---:|---:|---|
| [B1](B1_summary.json) | 0 | 40 | 105 | 63 | [Reserva](B1_reservation.json) |
| [B2](B2_summary.json) | 0 | 10 | 135 | 30 | [Reserva](B2_reservation.json) |
| [B3](B3_summary.json) | 89 | 51 | 5 | 51 | [Reserva](B3_reservation.json) |
| **Total** | 89 | 101 | 245 | 144 | 87 intentos |

Las tres primeras columnas numéricas suman 145 decisiones por modelo, cinco por ventana. NE indica que el modelo declaró evidencia insuficiente. Una respuesta inválida queda fuera de esa categoría. Las citas son ocurrencias antes de consolidar los solapamientos. Las lecturas A y B se realizaron a nivel de documento. La puntuación S y el micro-F1 adjudicado permanecen pendientes.

## Qué limita el resultado

De las 49 interrupciones por longitud, **32 ocurrieron durante la primera dimensión, Mercado**. En 29 de las 49, el decodificador aún escribía una cita. Los dos grupos se superponen. El próximo ensayo debería reservar espacio para las cinco dimensiones y medir si la reducción de texto sacrifica evidencia. Los datos actuales no permiten anticipar ese efecto.

Tras consolidar las ventanas de Gemma, sus 16 boletines completos reúnen 80 decisiones. De ellas, 50 fueron de grado 0, una de grado 1 y 29 de tipo NE. El boletín incompleto aporta cinco decisiones inválidas. La concentración de ceros exige revisar si cada cita acredita normalidad, ya que el silencio no la demuestra. Las lecturas A y B solo utilizaron el grado 1 entre sus decisiones numéricas.

## Recursos y comparabilidad

| Bloque | Tokens de entrada | Tokens de salida | Selecciones cambiadas | Segundos de generación, compacta → filtro | s/ventana con filtro | Pico en GiB |
|---|---:|---:|---:|---:|---:|---:|
| B1 | 75.521 | 27.859 | 718 | 528,8 → 873,1 | 30,11 | 3,19 |
| B2 | 71.919 | 29.040 | 1.509 | 121,6 → 528,7 | 18,23 | 2,61 |
| B3 | 77.579 | 8.878 | 995 | 370,0 → 415,6 | 14,33 | 6,28 |

Los tres bloques usaron NVIDIA A100-SXM4-80GB, BF16, selección voraz y semilla 1701. Se comprobaron las revisiones, las versiones registradas de las bibliotecas y las huellas de los 87 mensajes compactos. Para reproducir la plantilla de Llama se mantuvo la fecha del piloto inicial. Cada cambio de selección indica que el filtro sustituyó el token mejor puntuado por otro permitido. Estos recuentos dependen de la longitud de salida.

La generación acumuló 1.817,3 segundos. Esta medida excluye la preparación, las descargas, las esperas y el tiempo de GPU asignada fuera de la generación. El consumo facturado no se puede deducir de la tabla. En el CSV, los campos vacíos corresponden a medidas que no se registraron con esa definición o que aún requieren anotación.

## Custodia y reproducción

El archivo de evidencia conserva los 87 registros JSON originales, incluidos los truncados, y 87 marcas de intento. Cada registro contiene la respuesta literal, los identificadores de los tokens generados, la causa de parada, los tiempos y las huellas de ejecución. La copia se guardó cuando el repositorio era privado. Después, el repositorio pasó a ser público. El nombre del ZIP no restringe el acceso. El archivo se mantiene separado del Jupyter Book. El ZIP excluye credenciales, pesos, documentos fuente completos y formularios de lectura. En Colab se decodificaron las trazas de salida con los tres tokenizadores originales, omitiendo el token final de parada cuando correspondía. Las 87 coincidieron con las respuestas guardadas.

**SHA-256 del ZIP** `cf874f8b37f308223705ec0224016a07e894c57b9d97224b3be9c7428e57bd4e`

Desde la raíz del repositorio, con las dependencias de CPU instaladas, el primer comando comprueba el archivo sin extraerlo. El segundo requiere la carpeta privada que contiene `validation_17.json` para cotejar cada cita y reproducir las métricas. Ninguno ejecuta modelos.

~~~bash
python -m src.structured_audit
python -m src.structured_audit --validation-dir /ruta/privada
~~~

Para repetir el [cotejo de trazas](../../../colab/check_traces.py), instala la versión de `tokenizers` indicada en los resúmenes y usa la caché local de la corrida. Cada subcarpeta B1, B2 y B3 debe contener su `tokenizer.json`. Si se conserva también `manifest.json`, el programa comprueba las huellas del manifiesto y del tokenizador. Con solo el tokenizador, el cotejo comprueba el texto sin acreditar la procedencia de la copia. El programa no accede a la red ni requiere pesos.

~~~bash
python colab/check_traces.py /ruta/a/la/cache
~~~

El [empaquetador](../../../colab/pack_evidence.py) excluye campos ajenos al contrato y compara cada miembro con su original. El [verificador](../../../src/structured_audit.py) coteja las huellas de los registros y bloques con los resúmenes de Colab. En la auditoría, `end_states` identifica la posición de la dimensión y la transición del decodificador al detenerse. Las posiciones 1 a 5 corresponden a M, C, L, R y U.

La campaña original se cerró con 174 intentos. Esta segunda campaña consumió 87 intentos adicionales, sin reintentos. Cualquier prueba posterior deberá conservar ambos resultados y separarse de la evaluación independiente.
