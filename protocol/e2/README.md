# E2 · Evaluación de transferencia fuera de muestra

Propuesta registrada el 17 de diciembre de 2026 antes de generar respuestas E2. Preparación en CPU. Ningún brazo autorizado para inferencia. El estudio E1, su registro de selección, la rúbrica y los resultados históricos quedan intactos. Este documento no constituye un registro confirmatorio independiente. Las anotaciones conocidas por el investigador y el historial del chat impiden garantizar desconocimiento retrospectivo.

## Auditoría inicial

La base de esta entrega es el commit 100a4abe7c894c0b75ce66d1059255d858975893. Se cotejaron el árbol Git y las 92 huellas de la entrega anterior en esa revisión. [Recuento por sistema y condición](../../results/e2/history.csv) y [comprobaciones](../../results/e2/checks.json).

| Configuración | Intentos | Qué pudo verificarse |
|---|---:|---|
| V1 original y compacta | 174 | Índice de 174 claves únicas con huellas de petición y respuesta, contadores e inventario de entorno. Sin nuevo cotejo del contenido original. |
| V2 | 87 | Huella del ZIP y repetición de la validación estructural con los 17 originales, sin generar respuestas. |
| V3.1 | 87 | Acta del 14 de diciembre, archivos del kit y árbol de cierre de 176 elementos con 87 pares reserva/resultado. |
| V4-B1 y V4-B2 | 174 | Protocolo del 15 de diciembre, huella del lanzador y árbol de cierre de 350 elementos con 174 pares. Última escritura el 16 de diciembre a las 17:35:20 UTC. |

Los conteos suman 522. La comprobación de nombres, objetos y huellas no reemplaza la autenticación privada de V3.1 y V4-B. No se recuperaron claves en el nuevo entorno. La revisión de metadatos no certifica reproducción idéntica de las respuestas. [Contrato V1](../prompt_v2.txt), [V2](../route63/structured_v2.json), [V3.1](../route63/structured_v3.json), [configuración de lanzamiento V4-B](../v4b/launch.json), [tokenizadores](../tokenizers.csv) y [mediciones de E1](../../results/diagnostics/v4b/closed/performance.csv). El formato compacto antecede a las restricciones de V2. V3.1 identifica oraciones y expande las citas. V4-B1 usa enteros y V4-B2 exige separar evidencia y grado. Se conservan las gramáticas y verificadores originales, decodificación codiciosa, semilla 1701, BF16, lote unitario, límite de 2.048 tokens para las tres condiciones elegibles y fecha histórica de la plantilla Llama. V1 y V2 son controles históricos de 1.024 tokens. No se reentrenó ningún LLM.

## Panel y exposición

El archivo original de 17 boletines tiene SHA-256 2a0a757c53b95f2e0cb938ca4033655b786bfb03c31c3c4cb32748cc9ee42ff6. Los 50 PDF de lectura sin respuestas tienen huellas distintas. Se extrajeron sólo título y texto inglés, con los códigos consecutivos S001 en adelante. Hay 1.700 segmentos, 611 en el tercer bloque. Para los primeros siete títulos se usó el encabezado. En el especial anual se excluyeron guías y licencia y se conservaron los segmentos numerados. El PDF puede introducir espacios o rasgos de edición. Este material necesita cotejo final con las fuentes originales antes de una ejecución. D1-051 queda fuera.

Las marcas de almacenamiento de los formularios van del 16 de diciembre de 2026 a las 19:06:42 a las 23:30:42 UTC. Son posteriores al cierre V4-B y no acreditan la primera exposición. El archivo privado audit.csv conserva las marcas por documento cuando se proporcionan en times.json. [Composición](../../results/e2/composition.csv). E1 contiene sólo Optech 310–326. D1 contiene siete boletines 328–334 posteriores y 43 documentos de agencias entre 2017 y 2024. Una transferencia prospectiva en tiempo sólo es interpretable con fechas ordenadas y disponibilidad demostrada. No hay certificado de ausencia en preentrenamiento para ninguna revisión.

[Matriz de alertas](../../results/e2/flags.csv). Filas D1 en orden numérico y columnas E1 del 1 al 17, correspondientes a los boletines 310–326. Se compararon 850 pares entre paneles y 1.225 internos sin acceder a referencias. Activan revisión el texto idéntico bajo minúsculas, coseno TF-IDF de unigramas y bigramas ≥0,35, coincidencia de al menos 5 % de secuencias de nueve palabras respecto al conjunto más corto, o una referencia al boletín. Son criterios de cribado propuestos, no una prueba de contaminación. El vocabulario común sólo se usó para la auditoría de vínculos, nunca para entrenar controles predictivos.

- No se identificaron duplicados completos. Hay 67 alertas entre paneles para seis documentos y 17 internas para trece documentos. La unión contiene trece. Los 37 restantes carecen de alertas automáticas. Todos conservan incertidumbre sobre independencia.
- Revisar texto estándar, episodios técnicos repetidos, el resumen anual, avisos relacionados y litigios con distintos estados. Exigir revisión bilingüe de traducciones y de hechos equivalentes que el filtro léxico puede omitir. No se estableció repetición económica definitiva.
- Mantener los 50 como descripción. Antes de generar, adjudicar cada vínculo sin consultar calificaciones ni predicciones, asignar una única familia a versiones, traducciones y secuelas, y congelar la muestra independiente por separado. No retirar casos por rendimiento. Actualmente hay cero familias certificadas para confirmar transferencia. Si cambia el panel se requiere un nuevo manifiesto prospectivo y recálculo de costos.
- A fue asistida por IA con revisión humana. B corresponde al mismo investigador a petición expresa, sin espera mínima y con registro del intervalo real según la enmienda D1 del 17 de diciembre de 2026. Las 250 decisiones de A y las 250 previstas en B son mediciones repetidas. Completar B en contexto separado sin acceso a A ni predicciones. La memoria y la asistencia son limitaciones. Las referencias seguirán separadas y una adjudicación posterior deberá evaluar citas y justificaciones a ciegas. No exponer durante B los tiempos, salidas, métricas ni errores por caso. Una campaña anticipada requeriría custodia externa al evaluador y ausencia de acceso a resultados. Se recomienda esperar al cierre. Verificar antes la recuperación de claves D1.

## Magnitudes e hipótesis propuestas

Para una distribución P y regla fija f, el riesgo es la esperanza de la pérdida L. Para n familias con el mismo peso, estimarlo por el promedio de las pérdidas medias de cada familia. Si se pondera por documento cambia la población objetivo. Mantener el [criterio S registrado](../route63/selection_v3.md), que estima razones por documento y agrupa la incertidumbre por familia. En cada señal d, S_d = (A_NE,d + A_grado respaldado,d)/2. S es la media simple de las cinco señales. Una NE requiere razón válida. Un grado exige coincidencia y cita pertinente verificada. Un inválido o remisión no suma acierto. Cero requiere estabilidad explícita. El código −1 nunca entra en distancias ordinales.

La brecha absoluta en puntos es S_desarrollo − S_evaluación. La fracción relativa divide por S_desarrollo sólo si es distinto de cero. Ambas requieren los diez denominadores, referencia comparable, fidelidad adjudicada y ausencia de filtración. En el piloto histórico faltan grados numéricos en dimensiones completas. No se estima hoy la brecha global. La exactitud bruta no la sustituye. Reportar dimensiones estimables sin renormalizar S. Una brecha pequeña puede coexistir con dos resultados malos.

Distinguir cambio en P(X), prevalencia P(Y) y relación P(Y|X). Por fuente y periodo describir S, cobertura y diferencias donde haya denominadores. Estandarizar con pesos fijados antes de observar resultados y soporte común, usando la misma distribución objetivo para cada celda. Sólo Optech está presente en ambos paneles. Los demás dominios permiten descripción separada. No extrapolar una media de agencias al periodo posterior ni atribuir causalidad a la fecha.

| Hipótesis E2 | Contraste por sistema | Nula | Alternativa |
|---|---|---|---|
| H1 | S de V4-B2 menos Always NE ideal | Δ ≤ 0 | Δ > 0 |
| H2 | Exactitud balanceada de presencia/ausencia, V4-B2 menos V4-B1 | Δ ≤ 0 | Δ > 0 |
| H3 | Media por dimensión de acierto exacto con cita entre graduables, B2 jerárquica menos B1 numérica | Δ ≤ 0 | Δ > 0 |
| H4 | Brecha de transferencia de V4-B2 | Δgen ≥ δ | Δgen < δ |
| H5 | Diferencias por fuente dentro del mismo sistema | Todas iguales | Alguna difiere |
| H6 | Diferencias de brecha por dimensión | Todas iguales | Alguna difiere |

H1 es primaria. H2 y H3 son secundarias planificadas. El control ideal Always NE vale 0,5 con soporte completo. En B se mantienen nueve posiciones H1–H3 por tres modelos con Holm familiar al 5 %. Contrastes bilaterales conservadores y signo favorable exigido para cada hipótesis direccional. Sin intercambio justificable, no interpretar el valor p de intercambio como prueba de la nula compuesta. Para H1 contra una constante se prefiere el intervalo de diferencia frente a 0,5 y contraste centrado sólo tras validar su calibración. El simulador de intercambios no valida ese caso. Las hipótesis no estimables conservan su posición. H4 queda suspendida hasta justificar un margen mediante costos financieros externos y precisión de referencia, sin usar resultados D1. H5 y H6 son exploratorias, con diferencias bilaterales e intervalos y Holm dentro de cada familia secundaria si se validan sus supuestos. V3.1, si se añade, será descriptiva. E1 conserva sus contrastes separados.

[Implementación](../../src/e2/stats.py). Las tablas privadas deben incluir doc, family, dim, truth, pred, valid y supported, ordenarse por fecha familiar y conservar las cinco dimensiones de cada documento. Agrupar informes por modelo, brazo, lectura, dimensión, fuente y periodo. La función contrasts exige pares alineados. Las comparaciones independientes usan índices separados. Informar cobertura estructural y semántica, fallos, sensibilidad NE, especificidad, matriz, F1, MCC, kappa y pares ordinales, además de acierto penalizado. En el resumen heredado, abstention describe NE. Las remisiones reales se registran en review. La kappa ordinal lleva ponderación lineal. Una cita literal no acredita pertinencia. Marcar apoyada, contradicha o insuficiente por revisión humana y dejar sin estimar la tasa de afirmaciones sin respaldo si falta adjudicación.

Remuestrear 10.000 veces por familias, semilla 1701, bloques circulares de 1, 2, 4 y 8 con sensibilidad a la ordenación. Si falta una celda, informar fallos y omitir el IC percentil al 95 %. Conservar dependencias entre modelos y señales. McNemar exacto sólo para un par binario por familia independiente y Fisher para proporciones independientes. No tratar cada señal como unidad experimental. Las simulaciones no habilitan afirmaciones confirmatorias.

## Simulación y controles

[Simulación](../../results/e2/simulation.csv). Dos mil paneles por combinación, tamaños 17, 35, 50, 100 y 150, con ventajas de 0, 5, 10 y 15 puntos. Prevalencia numérica uniforme 30 % o (2, 5, 40, 20, 30) %. Una fracción de 45 % comparte el uniforme entre señales. Probabilidades base 0,65 para NE y 0,35 para grado respaldado. Ambos sistemas comparten 50 % de los sorteos de acierto y reciben choques opuestos simétricos de ocho puntos por bloque. Comparar aproximación normal sobre contribuciones por bloque e intercambio de signos con 999 permutaciones y corrección de uno. Estudiar 5 % y 5 %/9 como referencia conservadora, no como simulación del Holm conjunto. Las tasas incondicionales cuentan falta de soporte como no rechazo. Con ganancia se exige dirección positiva.

Con 50 familias y bloques de dos, el error nulo por intercambio es 5,35 % uniforme y 3,65 % escaso, que equivale al 5,95 % entre paneles escasos estimables. El error Monte Carlo cerca de 5 % es aproximadamente 0,49 puntos porcentuales. La potencia para cinco puntos es 16,85 % y 8,30 %. La simulación evalúa un par simétrico bajo nula. No reproduce la familia anterior de 45 contrastes ni demuestra control universal. La aproximación normal previa fallaba con denominadores escasos y varianzas estimadas inestables. Intercambiar bloques sólo si hay simetría o intercambiabilidad bajo la nula y bloques independientes. No descartar réplicas no estimables. Se necesita validación adicional del error conjunto y del bootstrap centrado con la estructura real.

[Controles](../../src/e2/controls.py). Cinco constantes, mayoría, aleatorio según prevalencia de desarrollo, logística TF-IDF, puerta logística y umbrales ordinales monótonos, y regla léxica fija débil. Sin entrenamiento sobre D1. En E1 faltan categorías 0, 2 y 3, por lo que el ordinal completo no es estimable. Entrenables sólo con referencias de desarrollo autorizadas, sin declarar ejecución en datos reales. Las predicciones sin respaldo sólo son diagnósticos de etiqueta. [Once pares artificiales](semantic.csv) separan invariantes, cambios de soporte, revisión de cantidades y conflicto. Registrar la correspondencia de segmentos antes de medir estabilidad. No hay respuestas modelo para estas pruebas.

## Segmentación, ejecución y reproducibilidad

[Costos por brazo](../../results/e2/cost.csv) y [presupuesto](../../results/e2/budget.csv). La preparación usa tokenizers 0.22.2, PyMuPDF, Jinja2, pandas, scikit-learn y SciPy. El tokenizador Qwen y su configuración pasaron los SHA de E1 y se reprodujeron los totales de entrada 70.620, 71.316 y 73.462. Los otros tokenizadores requieren acceso restringido. Se usa una regla nueva de segmentación común E2, sin cambiar instrucciones. Elegir el prefijo máximo de oraciones con hasta 3.200 tokens de entrada Qwen para cada uno de los tres brazos, repetir título y una oración limítrofe. Llama y Gemma se proyectan por razón de tokens histórica por brazo. Antes de inferir verificar todas las ventanas con cada tokenizador nativo. Detenerse si una excede contexto. No adaptar sólo un modelo.

| Diseño | Condiciones | Solicitudes | Predicciones máximas | Utilidad |
|---|---|---:|---:|---|
| A | V4-B2 | 177 | 750 | Diagnóstico jerárquico sin comparación de codificación |
| B | V4-B1 y V4-B2 | 354 | 1500 | Comparación directa recomendada |
| C | V3.1 y ambas V4-B | 531 | 2250 | Añade referencia histórica a mayor costo |

Cuarenta y siete documentos ocupan una ventana, uno dos, uno tres y uno siete. Sumar tiempos históricos por ventana, aumentar si crece la entrada media, añadir cinco minutos por carga y margen del 25 %. Se usa 9,59 unidades/h en A100 y un escenario L4 con 2,5 veces la duración de generación y 2,73 unidades/h. No son tarifas actuales verificadas. El escenario de salida larga escala linealmente con el máximo de 2.048 tokens. Ningún escenario garantiza el costo máximo. Transferencia de pesos, confirmaciones GitHub, interrupciones y espera pueden superar el margen. Los picos de GPU de E1 son referencias de asignación histórica, no requisitos máximos de E2. El cuaderno sólo admite A100.

Con los 50 formularios sin respuestas D1-001.pdf a D1-050.pdf, validation_17.json y los archivos de tokenizador B1 autorizados en un directorio privado externo, ejecutar desde la raíz en un entorno de reproducción separado. Los resultados versionados corresponden a la preparación. No sobrescribirlos al repetir.

~~~sh
python -m src.e2.history RUTA_PRIVADA
python -m src.e2.panel RUTA_PRIVADA
python -m src.e2.budget RUTA_PRIVADA
OPENBLAS_NUM_THREADS=1 python -m src.e2.sim
python -m src.e2.plots
python -m pytest -q tests/e2 tests/test_v4b.py tests/test_v4b_budget.py tests/test_v31_preflight.py
~~~

El procesamiento genera bundle.json en privado. Comparar el SHA-256 con input.sha256 de este commit. El [cuaderno](../../colab/E2_GENERALIZATION.ipynb) permanece apagado. Necesita proyecto congelado, autorización de ejecución, techo y saldo nuevos, credenciales por gestor de secretos, clave E2 aleatoria independiente de 32 bytes en hex y rama e2-archivo del mismo repositorio creada tras autorización. No reutilizar el límite de E1. La instalación y el runtime exigen las versiones de launch.json. Las dependencias y el acceso efectivo en Colab no se probaron en esta preparación. No se abrió Colab ni se descargaron pesos.

El módulo valida entradas, huella de V4-B, revisiones y contextos, usa los generadores históricos, carga secuencialmente y sella por AES-GCM con nombre autenticado y comprobación de lectura. Una reserva sin resultado detiene el proceso. No hay reintento automático. Las ventanas incompletas invalidan el documento. El máximo se toma entre grados numéricos y NE sólo prevalece si todas las ventanas válidas son NE. La comprobación literal precede a la adjudicación semántica. El costo se estima por reloj y debe cotejarse con el saldo externo. Las pruebas usan archivos sintéticos y transporte simulado. Antes del lanzamiento hace falta un ensayo de custodia en el entorno autorizado y probar la recuperación de la clave sin exponerla.

Escalar sólo con panel de familias certificado, lecturas cerradas y asistencia documentada, control del error, soporte de grados, mejora útil con evidencia frente a controles sin colapso a NE y evaluación externa nueva para el ganador. Una muestra confirmatoria debe excluir todo evento de desarrollo y selección, cubrir varias fuentes en periodos comparables y determinar el tamaño por potencia validada y efecto económicamente relevante antes de observar resultados.
