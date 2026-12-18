# Ajustes candidatos y estado de ejecución

Todos los componentes están inactivos. La [bibliografía](references.bib) separa publicaciones, preprint y documentación técnica. Los metadatos no sustituyen las revisiones fijadas en el [registro del proyecto](../../protocol/tokenizers.csv).

## Decisión, representación y prompts

|Diseño|Qué conserva o separa|Riesgo y uso|
|---|---|---|
|Multiclase directa|Una decisión por dimensión|Control V4-B1. La posición y el prefijo pueden favorecer etiquetas.|
|Jerárquico|Evidencia y grado|V4-B2 ya usa indicador. Las omisiones iniciales impiden calificar.|
|Ordinal condicionado|Tres comparaciones anidadas|Restringe el orden y requiere puntuaciones fiables y soporte por umbral.|
|Revisión|Conflicto frente a NE|Contabilizar remisiones y pérdidas de cobertura.|
|Evidencia primero|Fija citas antes de fijar intensidad|Identifica la etapa de fallo. Mayor longitud y posibles omisiones.|
|Preguntas binarias|Cada dimensión tiene su propio contexto de decisión|Aumentan las consultas y el riesgo de incoherencia. Sin autorización.|

La [instrucción candidata](prompts/common.txt) es zero-shot, corta, con contrastes entre exposición y mención, insolvencia y pausa operativa, evento condicional y realizado. No contiene documentos evaluados. El control de consistencia es una lista de verificación factual, sin pedir razonamientos extensos. Los ejemplos few-shot y las verificaciones adicionales quedan fuera por contaminación y costo. La compresión puede borrar excepciones. Mantener los mismos anclajes y textos para cada modelo y separar cualquier ensayo de verbalización o de orden. Una salida libre facilita explicar, pero dificulta parsear y controlar alcance. La salida restringida facilita validar el contrato y puede excluir rutas de tokenización. La decisión directa por puntuaciones separaría ambas tareas si existieran los vectores.

- **Qwen.** La ventaja exacta procede de 50 NE y 14 grados, frente a 8 y 23 de Llama. Verificar el vínculo y conservar contraevidencia antes de aceptar señales. En el otro sentido, revisar las 21 omisiones por condición temporal y alcance. Evitar un veto de diccionario. Una mayor precisión debe venir acompañada de recobrado.
- **Llama.** Llama emite grado en 235 de 250 posiciones, 74 VP y 161 FP. Identificar primero la premisa faltante y comparar mención incidental frente a obligación. Mantener la plantilla y fecha históricas en el control. Su sensibilidad no implica buena discriminación.
- **Gemma.** Emitió cero 101 veces, 64 sobre NE y 37 sobre positivos. Calificó como cero 16 de 37 referencias altas. Se propone exigir una afirmación favorable y comparar el ancla de gravedad alta antes de permitir el nivel bajo, controlando el orden. No sumar grados ni sustituir ceros. Estos mecanismos son hipótesis.

## Puntuaciones y calibración

[methods.py](methods.py) recibe vectores anteriores a máscaras junto con las rutas completas de etiquetas. Para cada camino se suma el logit elegido menos logsumexp sobre todo el vocabulario en cada prefijo. Se rechazan caminos idénticos o anidados. Usar un separador terminal común y el mismo prefijo, guardar revisiones, hash, tokens y máscara por separado en custodia cifrada. Si existen varias segmentaciones equivalentes, sumar sus masas disjuntas antes de normalizar. La función admite un camino por alternativa. La normalización condiciona al conjunto de rutas aportadas. Una media por token penaliza menos las rutas largas, pero deja de ser la probabilidad de secuencia. No usar como calibración automática. Los logits de la ruta elegida no bastan para puntuar ramas nunca recorridas. La rutina no se conecta a un modelo.

|Método|Insumo y complejidad|Decisión|
|---|---|---|
|Temperatura|Un margen continuo por decisión, un escalar T positivo|Implementación inactiva con penalización de log(T)² hacia T=1. Primera opción si hubiera datos.|
|Platt|Pendiente e intercepto|Puede corregir desplazamiento, requiere validación independiente.|
|Isotónica|Función monótona por tramos|Muchos grados de libertad y empates para este soporte.|
|Beta|Dos logaritmos de probabilidades y constante|Requiere probabilidades en el interior del intervalo y ambas clases.|
|Vectorial|Escala y sesgo por clase|Falta la clase de estabilidad.|
|Histogramas|Frecuencia por intervalo|Solo diagnóstico si hay soporte. No fijar bins aprovechando el test.|
|Dirichlet|Matriz sobre logaritmos multiclase|Demasiados parámetros para las clases ausentes.|

Los métodos de Guo, Kull y Niculescu-Mizil se consideran alternativas condicionadas, sin estimación en E2. El código calcula Brier, NLL, ECE, máximo error, datos para fiabilidad, AUROC y precisión media escalonada como resumen PR. No se trazan curvas ni se simulan puntuaciones de los modelos. El umbral puede maximizar BA, J, F-beta o minimizar costo declarado con restricciones. Se prefiere un umbral por modelo global entre dimensiones si hay puntuaciones, con regularización hacia la identidad y selección interna. La condición por dimensión es inviable en liquidez y muy inestable en mercado.

## Regularización y supervisión

|Disponibilidad|Técnicas|Razón|
|---|---|---|
|Inmediata|Parsimonia, límites de información, cribado, particiones|No requiere modificar respuestas.|
|Puntuaciones y calibrador|L1, L2, Elastic Net sobre coeficientes auxiliares, contracción de umbrales, monotonía|Requiere ajustar solo dentro de desarrollo y comparar con identidad.|
|Ajuste de pesos|Dropout, weight decay, early stopping, label smoothing, pesos de clase, focal loss, pérdida ordinal, aprendizaje sensible a costos|No actúan sobre etiquetas ya emitidas. Pesos extremos y focal loss pueden degradar calibración.|
|Nueva inferencia|Cambios de plantilla, contexto, códigos, recuperación, máscara, puntuación de alternativas|La configuración no produce información nueva sin ejecutar.|
|Sin soporte actual|Calibración multiclase completa, estimación de umbral de liquidez y estabilidad|No hay referencias positivas en esas categorías.|

El enlace acumulativo de odds proporcionales comparte pendiente y ordena cortes. CORAL comparte parámetros para ordenar tareas binarias. CORN factoriza colas condicionales y necesita datos en cada subconjunto. Son alternativas de entrenamiento, no recodificaciones. El código valida monotonía y calcula RPS si se suministran colas. No activa dropout de inferencia ni aprende clasificadores.

## Parámetros y costo de entrenamiento hipotético

[adapters.py](adapters.py) produce [configuración deshabilitada](training.disabled.json) y aborta cualquier llamada de entrenamiento. No importa frameworks de modelos. La especificación es una propuesta de implementación, sin un entrenador ejecutable. No se ha seleccionado LoRA. En una capa lineal de forma m × n, la actualización de rango r añade r(m+n) parámetros. Para query y value con atención agrupada, el total es Lr[2h+d(Hq+Hkv)]. Las cifras de [adapters.csv](tables/adapters.csv) son aproximaciones sobre configuraciones públicas, con referencias indirectas para Llama y Gemma. Volver a comprobar dimensiones y nombres contra cada revisión antes de cualquier uso.

|Alternativa|Parámetros y memoria|Supervisión y riesgo|
|---|---|---|
|PEFT / LoRA|Solo factores de rango bajo, pesos base congelados, activaciones aparte|Requiere ejemplos de mecanismos y grados. Incluso r=8 implica entre 0,85 y 1,60 millones de parámetros. Alto riesgo con 43 familias.|
|QLoRA|Mismos adaptadores, base cuantizada. 0,5 bytes por peso es un suelo ideal antes de escalas y buffers|Menor memoria de base, más operaciones de cuantización. No aporta diversidad documental.|
|SFT completo|Todos los parámetros. Referencia de 16 bytes por parámetro con estados y gradientes, sin activaciones|Costo elevado, riesgo de memorizar emisores. Sin justificación.|
|Instruction tuning|Completo o con adaptadores. Ajuste de respuesta enmascarando tokens de instrucción|Exige variedad de instrucciones y casos, manteniendo test separado.|
|Adaptación de dominio|Completa o parcial, requiere texto financiero representativo|No identifica por sí sola el criterio humano, posible deriva.|
|Cabezas de clasificación|Con representaciones congeladas, 5(h+1) para presencia o 15(h+1) para tres colas por dimensión|Las representaciones no se archivaron. El soporte no permite validar todas las salidas.|
|Multitarea|Cabezas conjuntas y en su caso adaptadores compartidos|Pérdida de puerta más pérdida de grado en positivos. Riesgo de transferencia negativa y de optimizar la dimensión más frecuente.|

Hu y colaboradores justifican actualizaciones de rango reducido y Dettmers y colaboradores estudian cuantización, rangos y dropout. El intervalo r=8–16 y dropout 0–0,05 toma el extremo de baja complejidad de los diseños publicados. Como hipótesis de ingeniería, estudiar una sola configuración por revisión, alpha/r de 1–2, AdamW, tasa 0,00005–0,0002 alrededor de la escala de ajuste de adaptadores, microbatch 1–2 y acumulación hasta 8–16 ejemplos, 1–3 épocas, decaimiento 0–0,01, warmup 0–5 %, programación constante o lineal y recorte 0,3–1. Estos límites no son óptimos ni una recomendación empírica para los tres modelos. Cancelar si no hay soporte. No agotar una cuadrícula. Si se llegara a autorizar, seleccionar con familias internas y detener por ausencia de mejora durante una época. Las cifras de memoria no incluyen activaciones, longitud, cachés ni fragmentación. No se extrapola tiempo de inferencia a entrenamiento.

La suficiencia depende de familias independientes, clases cubiertas, errores tolerables y curvas de aprendizaje. No se infiere un tamaño universal. Hoy no hay base para ajustar pesos, descargar modelos ni reservar GPU. Ninguna técnica queda habilitada.
