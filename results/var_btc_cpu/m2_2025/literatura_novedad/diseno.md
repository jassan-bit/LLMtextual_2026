# Propuesta de medición previa a cualquier pronóstico

Estado de esta revisión al 18 de diciembre de 2026. Es una especificación candidata sin ejecutar. Las ventanas y las reglas siguientes son decisiones propuestas para el proyecto. No proceden de una estimación de sus resultados.

## Hipótesis primaria

En el origen UTC del día t, ¿mejora la novedad semántica el pronóstico del cuantil inferior del 5 % del retorno de BTCUSDT del día siguiente una vez incluidos el mercado, el volumen de noticias, el diccionario y una medida de novedad léxica? El cuantil del 1 % queda como análisis secundario.

## 1. Disponibilidad y preprocesamiento

- Conservar la convención UTC y los criterios de admisión de la réplica financiera. Registrar fecha editorial y primera disponibilidad verificable. La fecha de publicación por sí sola no prueba que un titular fuera observable. Si solo hay fecha diaria, separar la serie retrospectiva de cualquier prueba de disponibilidad estricta. Usar un retraso adicional de un día como sensibilidad y cuantificar las exclusiones.
- Asignar cada familia de duplicados a su primera versión observable en orden temporal. Nunca sustituirla retrospectivamente por una edición posterior. Reportar repeticiones y textos sindicados. Mantener titulares repetidos entre días en una sensibilidad para estudiar su efecto.
- Reutilizar los vectores de 1.536 coordenadas con el ajuste de iniciales estimado en 2024. Centrar respecto a la media de entrenamiento congelada y normalizar a norma uno para calcular cosenos. Marcar normas nulas. Repetir como sensibilidad con vectores originales y corrección de tres variables. Conservar precios, porcentajes y montos. Auditar la relación de la novedad con formato, presencia de cifras y medio.
- Registrar versión del modelo y fecha de publicación de sus pesos. Una prueba histórica anterior a la disponibilidad del modelo se etiquetará como retrospectiva. No deducir el corte de los datos de preentrenamiento únicamente de la fecha de publicación.

## 2. Novedad histórica

Para cada titular elegible i del día t, definir \(\mathcal H_t\) como los titulares admitidos durante los 30 días naturales anteriores, desde t−30 hasta t−1. Excluir todo el día actual de la referencia cuando no existe orden horario fiable. Las ventanas de 7 y 90 días son sensibilidades previamente declaradas. El primer día necesita historia previa suficiente.

$$
n_{it}^{Q}=1-\max_{j\in\mathcal H_t} u_{it}^{\top}u_j,\qquad
N_t^{Q}=\frac{1}{m_t}\sum_{i=1}^{m_t} n_{it}^{Q}.
$$

Los vectores u son unitarios. La distancia puede estar entre 0 y 2. Un valor alto significa menor parecido con el archivo observado. No proporciona el signo de una variación de precios. Si el archivo está vacío, la novedad no se puede calcular. Si no hay noticias ese día, conservar un indicador de ausencia y separar los casos de fallos de captura. Alinear todos los modelos sobre el mismo calendario. Si se necesita una entrada numérica, usar cero tras estandarización de entrenamiento junto con el indicador de ausencia compartido.

Calcular la versión léxica con TF-IDF, vocabulario e IDF ajustados solo al entrenamiento. Aplicar exactamente las mismas familias, fechas y regla del vecino máximo. Medir cobertura de vocabulario y marcar vectores vacíos. El máximo esperado aumenta cuando el archivo contiene más candidatos. Incluir tamaño del archivo y cuotas de medios en la auditoría, y repetir con igual número de antecedentes por fecha o solo dentro del mismo medio cuando haya soporte. Si se incluye un control en el pronóstico, mantenerlo en ambos lados de la comparación.

## 3. Incertidumbre y dispersión

Como control separado, predefinir dos vocabularios de contexto, precio y política regulatoria, y una regla de duda explícita. Registrar términos, negaciones, ventana de coincidencia y ejemplos ambiguos antes del análisis. Para cada categoría calcular la fracción de titulares con evidencia conjunta sobre el total de titulares admisibles. Validar que la regla reconoce incertidumbre futura y no solo negatividad. Conservar el nombre de indicador léxico experimental hasta verificar su especificidad. No requiere nuevas inferencias para esta propuesta.

La diversidad de contenidos puede resumirse cuando hay al menos dos titulares distintos mediante

$$
S_t=\frac{2}{m_t(m_t-1)}\sum_{i<j}(1-u_{it}^{\top}u_{jt}).
$$

Con menos de dos titulares queda indefinida. Se presenta como dispersión temática. Medir desacuerdo requeriría emparejar el mismo hecho y disponer de valoraciones comparables. Una interacción de novedad con tono negativo necesita un indicador de tono validado. El diccionario de riesgo existente no determina por sí solo esa polaridad.

## 4. Comparaciones futuras sin alterar el modelo actual

| Contraste | Pregunta |
|---|---|
| VD frente a VD + novedad léxica | ¿Ayuda detectar lenguaje nuevo con un método sencillo? |
| VD frente a VD + novedad Qwen | ¿Aporta la señal semántica respecto al control histórico? |
| VD + novedad léxica frente a VD + novedad Qwen | ¿Qué representación rinde mejor con igual número de entradas? |
| VD + novedad léxica frente a VD + ambas | Contraste primario del aporte incremental de Qwen |
| Añadir incertidumbre de precio o política por separado | Sensibilidad secundaria, declarada antes de evaluar |

VD designa el control conjunto existente con mercado, volumen y diccionario. Una futura ejecución requeriría las mismas restricciones de persistencia y orden de cuantiles, ventanas, fechas, inicialización y presupuesto de optimización en ambos lados. Mantener sin cambios el archivo histórico de pronósticos. No seleccionar la ventana ni la representación por el resultado de la reserva.

Con retornos firmados y cuantil inferior q, evaluar

$$
L_{\tau}(r,q)=(\tau-\mathbf 1\{r<q\})(r-q),\qquad
d_t=L_{\tau}(r_{t+1},q^B_t)-L_{\tau}(r_{t+1},q^A_t).
$$

B añade Qwen y A es el control léxico. Una media negativa de d favorece B. Informar también la reducción relativa de pérdida, intervalo por bloques temporales, número de excepciones, cobertura, independencia y prueba DQ cuando exista soporte. Mantener un contraste primario y reportar todas las sensibilidades. Examinar el resultado al retirar una fuente, por subperiodo y tras desplazar las fechas de la señal. Una mejora frente a VD que desaparece frente al control léxico solo apoya el valor del texto en ese diseño.

## 5. Orden recomendado

Auditar primero cobertura, duplicados, sesgo por tamaño del archivo, variación editorial y vecinos recuperados, sin consultar retornos. Fijar después la definición y la reserva temporal. Solo entonces evaluar pronósticos en una etapa separada. La escasez de excepciones al 1 % exige cautela con pruebas de cobertura de baja potencia.
