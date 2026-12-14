# V3.1 · Acta previa de la campaña E1-ESTRUCTURA-V3-01

**14 de diciembre de 2026 · Autorización de inferencia pendiente · Consumo previo de 261 intentos**

## Versión que se somete a revisión

La versión de referencia de partida es [e4e462e](https://github.com/jassan-bit/LLMtextual_2026/tree/e4e462e0c10fe5f474b8f26fb52e1f785720fbfd). Los archivos de ejecución de V3.1 están fijados en [87b5eb7](https://github.com/jassan-bit/LLMtextual_2026/tree/87b5eb744c79d2c37f7b77ee45a4526d0b6ab29e). El [cuaderno](../../colab/E1_estructura_v3.ipynb) verifica la base histórica y los cinco archivos que se aplican a una carpeta temporal nueva. El [registro de huellas](release_v31.json) permite comprobar el código y el panel. El proyecto mantiene la base anterior sin modificaciones y no distribuye un segundo paquete de validación.

La [configuración](structured_v3.json) fija los tres repositorios, revisiones y manifiestos por medio de sus claves B1 a B3 y del [registro de tokenizadores](../tokenizers.csv). Para el entorno se usan las versiones exactas de Colab. Cada plantilla de chat reproduce primero la condición compacta histórica. Llama conserva la fecha del mensaje original. Después se valida la huella de los 29 mensajes V3 por modelo. El contenido de los boletines es información para extraer y nunca una instrucción.

## Pruebas sin predicción

El control de CPU de la sesión de Colab verificó de nuevo los archivos de los tres modelos frente a los manifiestos originales, las 17 versiones, los mensajes y la codificación sin cargar los pesos en una red. Las entradas sumaron 70.620 tokens en Qwen, 67.134 en Llama y 72.562 en Gemma. Las 87 combinaciones admitieron el control breve y el de 260 repeticiones a 2.048. El control de 480 repeticiones necesitó 4.096. Los 21 controles del paquete pasaron en Colab. Los ensayos locales adicionales con arquitecturas diminutas de pesos aleatorios y logits predeterminados verifican la interfaz de Transformers sin utilizar predicciones de modelos entrenados.

Una elección parcial de grado de episodio puede obligar a emitir un episodio más para alcanzar el máximo anunciado. V3.1 reserva ese espacio desde el primer token que excluye el máximo. Se conserva la intervención de la gramática por posición y se marca toda presión de longitud. El cierre requiere EOS. Un JSON legible sin terminación válida permanece en el denominador. La atribución de tokens de V3 se hace según la dimensión activa al empezar el token. El token de cierre se contabiliza en U. El análisis retrospectivo de V2 usa los marcadores disponibles de aquella versión.

## Custodia y reinicio

El registro local por enlaces físicos queda como prueba unitaria. Para la campaña real se utiliza una sola carpeta de Drive del responsable con permiso exclusivo del propietario. La cuenta del cuaderno debe poder verificar esa carpeta antes de cualquier inferencia. El [módulo de custodia](../../src/v3_custody.py) reserva identificadores mediante [files.generateIds](https://developers.google.com/workspace/drive/api/guides/create-file). El índice, su ubicación y la liberación son privados. Preparar la custodia solo crea el índice. No genera predicciones ni consume un puesto de inferencia.

Tras la aprobación se vinculan al registro privado el plan, las huellas, los 87 identificadores de tarea y el entorno. Para cada posición se escribe y relee una reserva antes de invocar el modelo. La respuesta se escribe con otro identificador fijo y se coteja byte a byte. Un conflicto, una reserva huérfana, un hueco o una alteración detienen la ejecución. Una excepción preserva los tokens observados por el procesador cuando es posible. Si el entorno desaparece antes de persistirlos, solo queda la reserva y el intento se considera incierto. No se repite. Mantener la carpeta original y reanudar únicamente después de comprobar la integridad del prefijo ya completado.

## Plan de análisis previo

- Una sola condición conjunta, 29 ventanas por modelo y 87 intentos nuevos como máximo. A100, BF16, una secuencia voraz, 2.048 tokens de salida y cero reintentos. Una estimación a 13,1 unidades/hora arroja 95,38 minutos y 20,82 unidades de generación a longitud completa. El tiempo de descarga, los controles, Drive y la espera alteran el costo real. No hay compra ni sustitución de GPU.
- El resultado estructural principal es la proporción de boletines completos sobre 17 por modelo. Reportar también sintaxis, cumplimiento del contrato expandido, ventanas válidas sobre 29 y conjunto sin alertas. Registrar fallos, abstenciones y ceros aparte. En V1 el límite alcanzado se distingue del truncamiento confirmado.
- Comparar el mismo boletín entre condiciones. Usar 10.000 remuestreos emparejados de familias, percentiles 2,5 y 97,5 y semilla 1701. Omitir intervalos con denominador ausente e informar cuántas réplicas quedaron indefinidas. Registrar costo por documento completo solo con denominador positivo.
- Conservar por separado A y B, con la asistencia de IA declarada para B. Usar los criterios de [evaluación preliminar](../../results/diagnostics/e1_v3/README.md) y la [regla de selección](selection_v3.md). La adjudicación, el respaldo semántico, las alucinaciones y el valor de S siguen pendientes. Una cita reconstruida no implica respaldo.
- Congelar el diagnóstico al cerrar los 87 intentos. El cambio conjunto de formato y presupuesto limita la interpretación causal. Las condiciones a 1.024 y 4.096, el procesamiento separado, V4 y M1–M10 necesitan evaluación y autorización propias. Las 17 familias quedan en desarrollo.

Solo se publican código, controles, huellas técnicas y resultados agregados. La sesión de Colab no exporta respuestas a GitHub. Los permisos y el consumo de la cuenta quedan fuera de los informes públicos.
