# E3.19 · Detención técnica del piloto

18 de diciembre de 2026. Escenario F del protocolo. Se ejecutó una única solicitud de extracción y se detuvo la sesión antes de la primera clasificación binaria. Cero reintentos. No se modificaron P3, el extractor, las etiquetas ni la selección. Los datos individuales y el texto original de la respuesta permanecen fuera del repositorio público.

## Preparación y ejecución

El verificador local del investigador confirmó el cierre de 250 decisiones y 54 revisiones, y la disponibilidad de las 25 posiciones seleccionadas. No transfirió las notas a Colab. Se validaron cinco familias, cinco fuentes, 101 oraciones y los prefijos base en CPU y A100. La versión nativa preinstalada no reprodujo los prefijos congelados. Se usaron Transformers 4.57.3 y tokenizers 0.22.2 aislados. Las entradas base sumaron 5.456 tokens del extractor y 24.130 de las preguntas con evidencia vacía. Esas 25 preguntas no se enviaron.

[Revisión ejecutada del notebook E2](https://github.com/jassan-bit/LLMtextual_2026/blob/7bde78a0bce7864a5a2535acce36a23fa74dde45/colab/E2_GENERALIZATION.ipynb). Modelo Qwen2.5-1.5B-Instruct, revisión 989aa7980e4cf806f80c7fef2b1adb7bc71aa306, pesos verificados por SHA-256, BF16, atención SDPA, semilla 1701, lote uno y generación codiciosa. NVIDIA A100-SXM4-40GB.

|Medida|Resultado|
|---|---:|
|Documentos iniciados / previstos|1 / 5|
|Extracciones generadas / válidas|1 / 0|
|Tokens reales de entrada / salida, incluido EOS|706 / 41|
|Pasadas forward observadas de generación|41|
|Decisiones binarias / pares de logits|0 / 0|
|Cobertura de clasificación|0 / 25|
|Comparaciones con humanos o B2|0|
|Reintentos|0|

## Diagnóstico sobre el registro recuperado

El lector estricto rechazó el primer carácter porque el objeto venía envuelto en un bloque Markdown. Se comprobó una copia en memoria sin delimitadores, exclusivamente para diagnóstico en CPU. El objeto interior contenía las cinco claves y cinco listas. Un elemento era una cadena donde el contrato exigía un objeto estructurado. La cadena no coincidió con un identificador válido ni con una oración completa del documento. Quitar los delimitadores por sí solo no resuelve el fallo. El límite de 1.536 tokens no se alcanzó.

La validación impidió que una respuesta defectuosa se convirtiera en ausencia de evidencia. No se calcularon precisión, exactitud, errores de clase, AUROC ni calibración. No hay evidencia para atribuir el problema a los logits, al umbral o a la generalización. El fallo técnico ocurrió antes de medirlos.

## Decisión

La corrección prioritaria propuesta es restringir únicamente la generación del extractor al esquema congelado y a identificadores del documento. La clasificación binaria debe seguir leyendo logits originales sin restricciones. Esta intervención modificaría el procedimiento de generación y requiere aprobación antes de otra ejecución. No se reanuda el piloto ni se reutiliza el registro fallido como una extracción válida.
