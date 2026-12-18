# E3.16 | Model Optimization, Calibration and Generalization

**Resultado.** La información de la etiqueta final de cada modelo, por sí sola, no alcanza para llegar al 75 % de precisión positiva. No se modificaron pesos, etiquetas ni decisiones. No se autoriza gasto ni se recomienda entrenar sobre este panel. Se conservan E1, E2, E3 y E3.15.

[Artículo](paper.pdf) · [LaTeX](paper.tex) · [Atlas de 15 figuras](atlas.pdf) · [Cuaderno CPU](E316.ipynb) · [Criterios previos](criteria.md) · [Auditoría](audit.md) · [Demostración](mathematics.md) · [Diseño](design.md) · [Prompts](prompts/README.md) · [Bibliografía](references.bib)

## Matriz de objetivos y resultados

La precisión positiva es VP/(VP+FP). La exactitud de estado exige acertar NE o el grado concreto. Los mínimos de cambios comparan conteos binarios factibles y obligan a reducir estrictamente ambos tipos de error. No son pronósticos.

|V4-B2|Estado exacto|Precisión positiva|Sensibilidad|Especificidad|BA|MAE|FP y FN originales|FP y FN factibles más cercanos|Cambios mínimos|
|---|---:|---:|---:|---:|---:|---:|---|---|---:|
|Qwen|25,60 %|33,52 %|74,07 %|29,59 %|51,83 %|0,983|119 y 21|20 y 20|100|
|Llama|12,40 %|31,49 %|91,36 %|4,73 %|48,05 %|1,000|161 y 7|25 y 6|137|
|Gemma|10,80 %|31,86 %|88,89 %|8,88 %|48,88 %|1,625|154 y 9|24 y 8|131|

|Modelo|Componente y problema|Ajuste candidato y justificación|Riesgo y costo|Resultado posterior y estado|
|---|---|---|---|---|
|[Qwen](prompts/Qwen.json)|Puerta, 119 falsas alarmas|Exigir vínculo e inspeccionar omisiones. Su ventaja de exactitud depende de 50 NE correctos.|Alto riesgo de sobreseleccionar el formato. 60,35 min históricos.|Sin ejecutar, sin mejora comprobada.|
|[Llama](prompts/Llama.json)|Solo 8 VN|Separar mención de exposición y registrar premisa ausente. Proteger sus 74 VP.|Alto riesgo por prevalencia. 36,32 min históricos.|Sin ejecutar, sin mejora comprobada.|
|[Gemma](prompts/Gemma.json)|58 de 72 pares subestimados|Contrastar ancla alta y estabilidad. El cero explica 16 de las 37 referencias de grado alto.|Alto riesgo sin ceros humanos. 61,89 min históricos.|Sin ejecutar, sin mejora comprobada.|

## Respuestas ejecutivas

|N.º|Decisión|
|---|---|
|1–3|No se ha demostrado la causa de una falla de generalización externa. Se verificaron tasas de error, desbalance, diferencias por fuente y sesgo ordinal descriptivo. Sobreajuste, tokenización y sensibilidad al orden siguen como hipótesis.|
|4–6|Se pueden mejorar medición, separación de familias y controles de factibilidad. Ninguna corrección de etiquetas superó el criterio anterior. Cambiar plantilla, decodificación, evidencia o parámetros del modelo requiere otra ejecución.|
|7–8|La ruta inspeccionada no registró logits de alternativas. No hay calibración ni umbral optimizable legítimamente con las respuestas actuales.|
|9–10|Se prepararon instrucciones de evidencia previa. Su utilidad y la necesidad de cambiar arquitectura permanecen indeterminadas.|
|11–13|No se justifica fine-tuning. LoRA y QLoRA no suplen las clases ausentes. Las 43 familias no permiten demostrar desempeño en cero o liquidez positiva.|
|14–16|Para reducir FP y FN se necesita separar mejor los casos. Un único umbral sobre el mismo orden no reduce ambos. Una precisión del 75 % exige como máximo un FP por cada tres VP.|
|17–18|Para 75 % de exactitud nominal hacen falta 188 aciertos. Corregir todos los grados sin cambiar la puerta solo llevaría a 44 %, 32,8 % y 34,8 %. Se propone separar detección y colas ordinales.|
|19–21|Qwen requiere distinguir vínculos y preservar detecciones. Llama necesita distinguir ausencias. Gemma requiere revisar el uso de cero y anclas altas. Ver matriz superior.|
|22|Una función de una sola etiqueta V4-B2 tiene techos de precisión de 47,14 %, 50 % y 37,50 %. El selector que escoge entre seis respuestas existentes tiene un techo histórico de 129/250 aciertos exactos. Son dos problemas distintos.|
|23|511 de las 13.940 matrices binarias enteras satisfacen simultáneamente los objetivos binarios. También existe compatibilidad matemática con intensidad perfecta. Eso no predice resultados.|
|24–25|No hay mejora de desempeño comprobada. Se validaron aritmética, cotas, funciones y separación de grupos. Cualquier ajuste del modelo sigue pendiente.|
|26–27|Se comprobaron 57 particiones sin familias compartidas. La validación cruzada no elimina la exposición previa. El futuro ajuste debe reservar familias no exploradas y comparar contra controles antes de afirmar transferencia.|
|28–29|La revisión usó CPU. No se ejecutaron modelos, Colab ni servicios de pago. El presupuesto autorizado es cero. No se justifica una nueva ejecución con el objetivo de calibrar salidas discretas.|
|30|Conservar el registro original, descartar la recodificación simple y detener la fase. No se recomienda ampliar modelos ni entrenar sin resolver soporte y medición.|

## Registro de decisión

- **A, inviable bajo las restricciones.** Alcanzar las metas mediante recodificación de la etiqueta individual o reducir simultáneamente ambos errores por un mero cambio de umbral global.
- **B, faltan insumos.** Calibración, optimización por márgenes, gravedad probabilística y ajuste supervisado.
- **C y D, mejoras retrospectivas.** Ningún modelo ajustado entra en estas categorías.
- **E, pendiente de evaluación.** Instrucciones candidatas y decisiones de evidencia previa. Primero se requeriría validación interna legítima.
- **F, descartado.** No se reabren las 28 variantes rechazadas en E3.15.

## Archivos y reproducción

- [Métricas](tables/metrics.csv), [límites por etiqueta](tables/information.csv), [metas](tables/targets.csv), [frontera de conteos](tables/envelope.csv), [Pareto binario](tables/pareto.csv).
- [Estratos por fuente](tables/source_influence.csv), [escenarios de prevalencia](tables/prior.csv), [particiones](tables/splits.csv), [tiempos originales](tables/resources.csv), [estimaciones de adaptadores](tables/adapters.csv). Cada CSV tiene versión TeX. Las tablas anchas permiten elegir columnas antes de incluirlas.
- [Funciones numéricas](methods.py), [registro de hiperparámetros](training.disabled.json), [especificación de adaptación bloqueada](adapters.py), [pruebas](test_e316.py), [tiempos de reproducción](runtime.json), [PDF y SVG](figures).
- Las figuras 1–5 y 11 usan datos observados. Las 6–9 y 13 muestran diseños inactivos. Las 10 y 14 son restricciones matemáticas. La 12 presenta particiones. La 15 usa tiempo observado y disponibilidad de información. No se estimó una ganancia esperada sin datos que la respalden.

Desde la raíz de una copia del proyecto con Python 3.12 y las [dependencias](requirements.txt), verificar primero el manifiesto y luego regenerar. No se requiere ninguna operación del usuario para consultar estos resultados.

~~~sh
sha256sum -c results/e316/SHA256SUMS
cd results/e316
python evaluate.py
python information.py
python folds.py
python adapters.py
python test_e316.py
python draw.py
pdflatex paper.tex
pdflatex paper.tex
~~~

El cuaderno se comprobó con IPython y se conserva sin salidas. El programa de adaptadores solo calcula tamaños y emite una especificación deshabilitada. Los casos artificiales de las pruebas son controles de aritmética, no datos de los modelos. Las herramientas de compilación y las fuentes pueden alterar los bytes de una compilación posterior. [Manifiesto](SHA256SUMS).
