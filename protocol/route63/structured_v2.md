# Generación estructurada para las cinco señales

**14 de diciembre de 2026 · Experimento de desarrollo E1-ESTRUCTURA-V2-01**

[Cuaderno de Colab](../../colab/E1_estructura_v2.ipynb) · [Configuración](structured_v2.json) · [Controles de CPU](../../results/diagnostics/structured_v2_cpu.json) · [Resultados históricos](../../results/colab/E1-COLAB-VALIDACION-01/summary.csv)

La intervención cambia la selección de tokens durante la decodificación. La [corrida en A100](../../results/colab/E1-ESTRUCTURA-V2-01/README.md) elevó el número de ventanas válidas de 1 a 38 entre 87 respuestas con los mismos mensajes compactos. Se completaron 17 de 51 combinaciones de modelo y boletín. La campaña inicial conserva sus 174 intentos, incluidas las respuestas inválidas. La autorización de esa campaña se agotó.

## Comprobación en Colab del 14 de diciembre

La [salida de CPU comunicada por el responsable](../../results/diagnostics/structured_v2_colab_cpu.json) confirmó el acceso a los tres tokenizadores oficiales y la coincidencia de los mensajes con la instrucción compacta. Se cotejaron los prefijos de revisión y los totales de entrada con el [registro anterior](../../results/colab/E1-COLAB-VALIDACION-01/preflight_tokens.csv). Las 29 ventanas proceden de 17 boletines y se reutilizan en los tres modelos.

| Tokenizador | Mensajes coincidentes | Tokens de entrada | Pruebas de ida y vuelta | Primeras opciones inválidas rechazadas |
|---|---:|---:|---:|---:|
| Qwen2.5-1.5B-Instruct | 29/29 | 75.521 | 30 | 7.395 |
| Llama-3.2-1B-Instruct | 29/29 | 71.919 | 30 | 7.267 |
| Gemma-2-2B-IT | 29/29 | 77.579 | 30 | 7.897 |
| **Total** | **87/87** | **225.019** | **90** | **22.559** |

Cada tokenizador procesó un ejemplo de demostración y 29 secuencias artificiales de control. En cada paso de las 29 secuencias se asignó la puntuación máxima a una opción inválida. Los recuentos dependen de la longitud de la secuencia tokenizada y no indican errores cometidos por los modelos. Llama reprodujo los mensajes con la fecha del 13 de diciembre. La comprobación finalizó con cero solicitudes de inferencia. La corrida posterior se contabiliza por separado.

## Revisión 2.2 · Repetir la comprobación en Colab

La primera celda puede repetirse en una sesión que ya tenga módulos del estudio en memoria. Cada etapa abre un proceso aislado de Python y comprueba la ruta de los módulos cargados. Las variables del intérprete de Colab quedan disponibles. La carpeta de validación y la caché de los tokenizadores se reutilizan si siguen presentes y pasan sus comprobaciones de integridad.

El cuaderno lee el paquete y los tres archivos de la [revisión verificada](https://github.com/jassan-bit/LLMtextual_2026/tree/405accb62e45c2bdd3b75b25fb685636c4408643). Los argumentos de acceso se pasan por la entrada estándar del proceso. La comprobación en CPU mantiene desactivada la inferencia. Una prueba del registro histórico se omite dentro del paquete reducido y se ejecuta en el repositorio completo.

## Revisión 2.1 · Fecha reproducible de Llama

El piloto de referencia se ejecutó el 13 de diciembre de 2026. La plantilla de Llama incorpora la fecha de la sesión en el mensaje de sistema. Con la misma plantilla y el mismo boletín, cambiar el día modifica el texto que recibe el modelo. La comprobación del día siguiente se detuvo antes de generar respuestas.

El motor pasa `date_string="13 Dec 2026"` exclusivamente a la plantilla de B2. Conserva el reloj real para las marcas de auditoría, los textos de los boletines, las huellas de la plantilla y los mensajes de referencia. Si una huella difiere, la ejecución se detiene e identifica el modelo. B1 y B3 mantienen sus parámetros originales.

En la prueba local se reconstruyó el formato de un turno y se comparó cada mensaje con su huella de la campaña cerrada. B2 coincidió en 29 de 29 entradas con la fecha original y en 0 de 29 con el 14 de diciembre. B3 coincidió en 29 de 29 sin fijar una fecha. Este cotejo comprueba los mensajes. La comprobación de los vocabularios oficiales de B2 y B3 se realiza con los permisos de la cuenta de Colab.

Abre el cuaderno actualizado desde GitHub y ejecuta las secciones 1 a 3. La sección 3 reutiliza el archivo temporal `validation_17.json` si aún está disponible y coincide con la huella prevista. La generación sigue desactivada.

## Qué falló en el primer piloto

Los [errores por ventana](../../results/colab/E1-COLAB-VALIDACION-01/format_errors.csv) describen el primer problema detectable de cada respuesta. Una misma respuesta podría contener más de un problema.

| Modelo | Observación en las 29 ventanas compactas | Control introducido |
|---|---|---|
| Qwen2.5-1.5B-Instruct | 29 respuestas con delimitadores | El primer byte debe abrir una lista. Tras el cierre solo se admite fin de secuencia. |
| Llama-3.2-1B-Instruct | 15 raíces distintas de lista, 10 finales incompletos, 3 errores de sintaxis y 1 de orden | El filtro exige cinco objetos en orden y bloquea el fin anticipado. Si se agotan los tokens, el fragmento incompleto sigue contando como fallo. |
| Gemma-2-2B-IT | 26 errores de orden o dimensión, 1 delimitador, 1 episodio o cita ausente y 1 ventana válida | Cada posición fija una dimensión y un grado numérico requiere al menos un episodio con prueba literal. |

## Qué cambia al generar

El [procesador de logits](../../src/structured_v2.py) se conecta a la llamada de generación de Transformers. Para cada paso comprueba el token preferido por el modelo. Si infringe el contrato, busca el de mayor puntuación finita que pueda continuar el prefijo. Considera cada token completo, incluidos los que atraviesan varios campos. La búsqueda recorre los candidatos compatibles hasta encontrar uno válido o declarar el fallo. El filtro se ejecuta en CPU y puede aumentar la latencia por token.

1. El arreglo conserva M, C, L, R y U en ese orden. Las claves son fijas. Los grados son cadenas. La decisión entre NE y los grados 0 a 3 pertenece al modelo.
2. NE exige justificación, un dato faltante y cero episodios. Los números exigen justificación, dato faltante nulo y episodios con actor, evento y exposición. El grado del objeto debe coincidir con el máximo de sus episodios.
3. Los identificadores se toman de la ventana actual, sin repeticiones dentro de un episodio y en el orden del texto. Los episodios conservan el orden de la primera oración, incluidos los empates. Cada identificador admite una cita contigua de su propia oración. El modelo elige el fragmento. El filtro respeta mayúsculas, comillas y saltos de línea.
4. Los dos adaptadores convierten los tokens de ByteLevel y de Gemma con ByteFallback a bytes. Se admiten caracteres UTF-8 repartidos en varios tokens. El formato compacto usa Unicode directo y escapes JSON breves para texto libre. Cada salida completa se coteja con la decodificación nativa.
5. La [auditoría anterior](../../src/route63.py) vuelve a validar la salida literal y consolida las ventanas. El nuevo proceso no rellena grados, elimina delimitadores ni convierte fallos en NE. Ningún filtro de forma acredita por sí solo que la cita respalde el juicio. Una cita corta o descontextualizada puede pasar el control literal.

## Cómo se probó

Las pruebas locales se hicieron en CPU con Transformers 4.57.3, Tokenizers 0.22.2 y PyTorch 2.8.0+cpu. El piloto histórico usó otras versiones. El cuaderno registra las efectivamente instaladas y exige coincidencia de plantillas y mensajes antes de permitir una comparación.

- Las pruebas unitarias cubren sintaxis, fin de secuencia, límites, ramas NE y numéricas, máximos, orden, duplicados, citas, UTF-8 y aislamiento del registro de GitHub.
- Las tres clases de Transformers se ejercitaron con redes diminutas de una capa y pesos aleatorios. Una primera prueba impone un límite de ocho tokens. Otra da la primera posición a una opción ilegal y la segunda a la continuación de una respuesta artificial. Se verifica el rechazo del fin prematuro y del texto sobrante. Los vocabularios de estas pruebas son artificiales.
- Con el tokenizador oficial de Qwen se reprodujeron las 29 entradas compactas, 75.521 tokens de entrada, 30 pruebas de ida y vuelta y 7.395 rechazos deliberados de primera opción en las 29 ventanas. El ensayo se hizo con secuencias de control. No se generaron predicciones financieras.
- Los tokenizadores oficiales de Llama y Gemma requieren acceso autenticado. Su comprobación se ejecuta en Colab con el secreto de la cuenta autorizada. El cuaderno se detiene si no se verifican las tres revisiones y los mensajes originales.

Desde la raíz del repositorio, las pruebas de CPU se ejecutan con los requisitos del proyecto y una instalación de PyTorch compatible. Las tres de integración se omiten si faltan sus dependencias.

~~~bash
python -m unittest discover -s tests -p 'test_structured*.py' -v
python -m unittest discover -s tests -p 'test_*colab*.py' -v
python colab/pack_structured.py /tmp/paquete_estructurado_nuevo.zip
~~~

El empaquetador genera una copia local para pruebas y requiere un destino nuevo. En Colab, la revisión 2.1 mantiene el ZIP base de la edición anterior. Comprueba su SHA-256 y el de tres archivos actualizados por separado. El motor, la configuración y la prueba de sesión se cargan en la carpeta temporal antes de importar el código. Cualquier diferencia de huella detiene la carga. Los datos de validación se aportan solo en la sesión privada.

## Ejecución y custodia de la evidencia

El nuevo procedimiento conserva el texto de la instrucción compacta, las revisiones, el orden, los 17 documentos de validación, sus 29 ventanas por modelo y el máximo de 1.024 tokens por salida. Cualquier diferencia en la plantilla o en la secuencia de mensajes detiene el procedimiento. Comprobar también las versiones del entorno al interpretar las diferencias.

El [motor](../../src/structured_session.py) arranca en modo de comprobación. La segunda campaña agotó las 87 solicitudes autorizadas en una A100 compatible con BF16 y quedó cerrada en un registro separado. Cada modelo se reserva por creación exclusiva antes de su primera solicitud. Un bloque interrumpido queda pendiente de revisión. El programa no reintenta ni sobrescribe archivos anteriores. El límite es de 29 solicitudes por modelo.

El programa de inferencia creó únicamente reservas y resúmenes en GitHub. El responsable autorizó por separado conservar las 87 respuestas originales con sus trazas, incluidas las salidas incompletas. El repositorio era privado al guardar la copia. Después pasó a ser público. La [auditoría posterior](../../results/colab/E1-ESTRUCTURA-V2-01/audit.json) cotejó las huellas y reprodujo los resultados con los 17 boletines autorizados. Se excluyen documentos fuente completos, pesos, formularios y credenciales. El ZIP tiene la misma visibilidad que el repositorio.

La comparación prioriza los boletines completos por modelo sobre 17. La salida técnica también recoge JSON legible, ventanas válidas y truncadas, número de intervenciones, NE y grados numéricos por ventana, tiempo y memoria. El incremento de validez podría coexistir con más abstenciones o peor respaldo semántico. Para evaluar fidelidad y micro-F1 se mantienen los requisitos de adjudicación. El conjunto ya expuesto es de desarrollo y la confirmación requiere una evaluación independiente.
