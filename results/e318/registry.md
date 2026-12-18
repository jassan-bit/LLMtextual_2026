# Registro de alcance · 18 de diciembre de 2026

Base de GitHub verificada en main, a9a4b96d60486d4fbf458a6767f18f66cec330f6, con padre 6b6bc7aef88814445c084bba19defdc1dd993039. El diseño previo se conserva en [E3.17](../e317/registry.md). Este registro documenta la implementación posterior. No constituye un nuevo prerregistro de desempeño.

La configuración principal sigue siendo P3. Se conserva la asignación provisional A/B después de comprobar la segmentación. Sin ajuste al corpus, entrenamiento, inferencia ni grado de intensidad. El control primario sigue siendo el diccionario congelado. Se preservan las referencias históricas de Qwen, Llama, Gemma y las reglas.

La selección utiliza únicamente la tabla de pertenencia y la semilla 1701. Los primeros cinco documentos de cinco familias y fuentes suman 101 oraciones. La huella de los identificadores coincide con E3.17. La [huella conjunta](config/panel_digest.json) liga esta medición a los cinco originales. Las preguntas de un documento comparten familia. No se presentan posiciones como observaciones independientes. No se han abierto los archivos de respuestas privadas en esta etapa.

El esquema de autorización es una descripción de campos futuros. No acepta permisos ni verifica firmas. No hay material de firma ni cargador. Una revisión nueva deberá verificar procedencia, firma, vigencia y uso único, vincular el conjunto y cada límite a la revisión exacta y rechazar cambios. La comprobación real de la ruta del modelo solo puede ocurrir tras permiso para el arranque. La primera tanda termina obligatoriamente al quinto documento, antes si falla un control.
