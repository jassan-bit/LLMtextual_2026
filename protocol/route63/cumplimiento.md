# Entregable 1 · Páginas 15–19

[Libro privado](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-46.html) · [Ejercicio interactivo](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-50.html)

El resultado de cada fila corresponde a su alcance. La comparación empírica permanece abierta.

|Página|Ruta|Requisito|Aplicación al proyecto|Evidencia|Archivo o enlace|Estado|Pendiente|
|---|---|---|---|---|---|---|---|
|15|6.1|Clasificación|Diagnosticar NE, 0–3 y fallo|Matriz de seis columnas y macro-F1 artificial|[notebooks/24_diagnosticos_auxiliares.ipynb](../../notebooks/24_diagnosticos_auxiliares.ipynb)|Ilustrativo|Referencias reales por clase.|
|15|6.2|Sentimiento dirigido|Delimitar su utilidad para BTC|Se distingue tono de estado financiero|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de la comparación principal.|
|16|6.3|Elección de métrica|Separar recuperación de tuplas y decisión de grado|Plan exploratorio y clave exacta|[protocol/route63/plan.json](../../protocol/route63/plan.json)|Ejecutado|Conservar S. Cualquier cambio requiere enmienda.|
|16|6.3|Entrada y referencia|Relacionar por versión, actor, evento, exposición, dimensión y grado|Diccionario y anexo por ocurrencia|[protocol/route63/episodes.csv](../../protocol/route63/episodes.csv)|Preparado|Revisión y adjudicación independiente.|
|16|6.3|Auditar particiones|Revisar las primeras versiones y sus huellas|Tres pares temporales sin cruce documental|[results/route63/crossings.csv](../../results/route63/crossings.csv)|Ejecutado|Verificar familias económicas.|
|16|6.3|Revisiones y señales léxicas|Contar versiones posteriores y marcadores de negación|100 documentos y 197 revisiones en desarrollo|[results/route63/development.csv](../../results/route63/development.csv)|Ejecutado|Adjudicar negación y actores en contexto.|
|16|6.3|Seguimiento temporal|Aislar revisiones que cruzan un corte|Siete revisiones de seis historias, solo auditoría|[results/route63/later_versions.csv](../../results/route63/later_versions.csv)|Ejecutado|Revisar otras fuentes con eventos comunes.|
|16|6.3|Hechos por dimensión|Estimar hechos, campos ausentes y relaciones entre oraciones|Función episode_profile y plantilla de episodios|[src/route63_audit.py](../../src/route63_audit.py)|No estimable|Anotar episodios, incluidos los documentos sin hechos.|
|16|6.3|Lectura independiente|Preparar cinco prácticas y cuarenta documentos por lector|Dos órdenes distintos. Sin dictámenes atribuidos|[protocol/annotation/README.md](../../protocol/annotation/README.md)|Preparado|Designar lectores, revisar grupos y adjudicar.|
|16|6.3|Validar respuestas|Separar sintaxis, esquema, citas y respaldo|29 fallos registrados y tres controles|[results/route63/audit.json](../../results/route63/audit.json)|Ejecutado|La relectura literal requiere originales.|
|16|6.3|Duplicación|Contrastar conjuntos y multiplicidad|Tres escenarios de conteo por procedencia|[results/route63/multiplicity.csv](../../results/route63/multiplicity.csv)|Ilustrativo|Medir su incidencia con episodios reales.|
|16|6.3|Correspondencia uno a uno|Evitar reutilizar referencias|Multiconjuntos y emparejamiento máximo|[src/route63.py](../../src/route63.py)|Ejecutado|Congelar alias y equivalencias al cerrar protocolo.|
|16|6.3|Errores por campo|Distinguir actor, hechos omitidos y atribución|21 controles con respuesta esperada|[results/route63/synthetic.json](../../results/route63/synthetic.json)|Ilustrativo|Revisión ciega de hechos sin pareja.|
|16|6.3|Incertidumbre|Remuestrear con las cinco señales y tres perfiles|10.000 réplicas por esquema y Holm para S|[results/route63/synthetic_bootstrap.json](../../results/route63/synthetic_bootstrap.json)|Ilustrativo|Verificar soporte con familias reales.|
|16|6.3|Fidelidad empírica|Contrastar S y F1 en tres sistemas|Faltan etiquetas, evidencia y dos referentes ejecutados|[jbook/e1-53.md](../../jbook/e1-53.md)|No estimable|Resolver elegibilidad y validación común.|
|16|6.3|Formato y recursos|Proponer variante compacta y control de reanudación|Cuaderno manual bloqueado por defecto|[colab/25_validacion_manual.ipynb](../../colab/25_validacion_manual.ipynb)|Preparado|Aprobación de Jassan antes de pesos, GPU o inferencia.|
|16|6.4|Límites de entidades|Exigir intervalo y clase|Banco del Norte frente a Norte|[tests/test_route63.py](../../tests/test_route63.py)|Ilustrativo|Anotación original con índices de caracteres.|
|17|6.5|Respuestas sustentadas|Verificar respuesta, cita y abstención|Clave artificial y tres casos resueltos|[notebooks/24_diagnosticos_auxiliares.ipynb](../../notebooks/24_diagnosticos_auxiliares.ipynb)|Ilustrativo|Preguntas y evidencia adjudicadas.|
|17|6.6|Resumen|Delimitar alcance|No se evalúa una síntesis.|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de E1.|
|18|6.7|Traducción|Delimitar alcance|Se preserva el inglés original.|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de E1.|
|18|6.8|Generación restringida|Delimitar alcance|JSON es un control de interfaz.|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de E1.|
|19|6.9|Recuperación|Delimitar alcance|Se entrega el documento completo por ventanas.|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de E1.|
|19|6.10|Diálogo|Delimitar alcance|No hay historial de conversación.|[jbook/e1-46.md](../../jbook/e1-46.md)|Delimitado|Fuera de E1.|
