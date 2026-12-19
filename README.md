# Cinco señales de riesgo de Bitcoin a partir de noticias

## Historia financiera de Bitcoin y estabilidad de las colas

[Auditoría y propuesta de referencia](jbook/historia_financiera.md) · [Calendarios, código y tablas](results/var_btc_cpu/m2_2025/historia_financiera/README.md)

El calendario continuo permitiría reconstruir 731 fechas financieras en 2024–2025. No se generaron pronósticos nuevos. Las omisiones de eventos muestran sensibilidad de la forma de la Pareto generalizada en 2025.

## Calibración en muestras pequeñas y excesos del VaR

[Resultados e interpretación](jbook/muestra_evt.md) · [Código, figuras y tablas](results/var_btc_cpu/m2_2025/muestra_evt/README.md)

La simulación distingue la prueba con cuatro rezagos de la prueba que incluye el pronóstico. En la base asimétrica, retirar el mayor exceso de 2025 reduce la media relativa un 22,32 %. No se ajustó una nueva arquitectura.

## CAViaR adaptativo, calibración dinámica y valores extremos

[Revisión y decisión metodológica](jbook/revision_calibracion_evt.md) · [Matriz de 16 fuentes y BibTeX](results/var_btc_cpu/m2_2025/revision_calibracion_evt/README.md)

La comparación directa identificada en Bitcoin evalúa CAViaR–EVT al 95 % y al 97,5 %. El capítulo distingue qué puede contrastarse al 99 % con los pronósticos archivados. No se reestimaron modelos.

## Auditoría de la restricción de 0,10 y la calibración dinámica

[Demostración y resultados](jbook/auditoria_limite.md) · [Código, tablas y figuras](results/var_btc_cpu/m2_2025/auditoria_limite/README.md)

En las 352 fechas de 2026, cinco de seis excepciones al 99 % de AS_M2-L son inevitables con un ajuste limitado a ±10 %. Incluso la menor cota de DQ supera el umbral asintótico del 5 %. Se mantuvieron los pronósticos de CAViaR congelados.

## Corrección residual del VaR con nueve combinaciones

[Informe de resultados](jbook/residual_pool.md) · [Código, figuras y tablas](results/var_btc_cpu/m2_2025/residual_pool/README.md)

Sobre 352 fechas, los doce contrastes principales de Llama y Gemma frente a TF-IDF incluyen cero en sus intervalos del 95 %. Las nueve variantes presentan problemas de calibración dinámica al 99 %. Evaluación histórica exploratoria con reserva de 2027 intacta.

## Viabilidad de la agregación diaria · 365 días de calibración

[Auditoría matemática y estadística](jbook/viabilidad_pool.md) · [Código, tablas y figuras](results/var_btc_cpu/m2_2025/viabilidad_pool/README.md)

La media fue la regla menos sensible a eliminar un titular. La atención cruzada escalar se solapa con la atención fija y su interacción con volatilidad. No se entrenaron modelos ni se comparó rendimiento predictivo.

## Dos canales financieros diarios · Piloto semántico

[Informe y limitaciones](jbook/canales_diarios.md) · [Código, agregados y figura](results/var_btc_cpu/m2_2025/canales/README.md)

Llama y Gemma permiten reconstruir la señal histórica y la media libre. Dar el mismo peso a ambos canales no muestra una ventaja consistente frente a la media libre. No se estimó el VaR.

## Geometría y dirección financiera · 19 de diciembre de 2026

[Informe de la auditoría](jbook/auditoria_geometrica.md) · [Código, 14 tablas y 12 figuras](results/var_btc_cpu/m2_2025/geo/README.md)

La proyección escalar conserva menos del 2 % de la varianza corregida de Llama y Gemma en 2024. Mantiene parte de la dirección financiera. La señal diaria también se atenúa al promediar ceros. Para Qwen se verificó la serie diaria. Queda pendiente recuperar la matriz por titular. Esta auditoría no estima ganancias de VaR.

## E3.19 · Piloto de Qwen

**Comparación pareada del extractor.** El cambio redujo los falsos positivos de 12 a 11 y los verdaderos positivos de 9 a 7. La exactitud bajó del 52 % al 48 %. Se conserva el extractor original como referencia. El resultado corresponde a los mismos cinco documentos y no estima generalización.

**Piloto original.** Qwen2.5-1.5B-Instruct completó 5 extracciones y 25 decisiones binarias con P3. La auditoría en CPU confirmó los 25 pares de logits. Hubo 21 decisiones positivas y 4 negativas. Seis positivas carecían de cita del extractor. P3 también recibió el texto completo. La comparación con la referencia humana confirmó 9 verdaderos positivos, 4 verdaderos negativos, 12 falsos positivos y 0 falsos negativos. La precisión fue del 42,86 % y la exactitud del 52 %. El piloto de cinco documentos es descriptivo.

[Registro y estado](results/e319/README.md) · [Protocolo](results/e319/protocol/registry.md) · [Capítulo](jbook/e319.md)

## E3.18 · Verificación técnica de Qwen

[Informe ejecutivo](results/e318/README.md) · [Controles](results/e318/preflight_report.md) · [Artículo](results/e318/paper/paper.pdf) · [12 figuras](results/e318/atlas.pdf) · [Notebook CPU](results/e318/notebooks/E318_CPU_Verification.ipynb) · [Capítulo](jbook/e318.md)

Estado C. Pasaron 65 pruebas de CPU. A y B ocupan un token cada una en la plantilla fijada. La captura real, la custodia externa y el control del gasto todavía necesitan verificación operativa. El piloto sigue bloqueado. Cero inferencias y cero unidades de Colab.

## E3.17 · Detección binaria de evidencia con Qwen

[Informe ejecutivo](results/e317/README.md) · [Artículo](results/e317/paper.pdf) · [Figuras](results/e317/atlas.pdf) · [Cuaderno CPU](results/e317/E317_CPU.ipynb) · [Capítulo](jbook/e317.md)

Qwen B2 produjo 119 falsas alarmas y 21 omisiones en 250 posiciones. P3 separa la extracción de citas de cinco decisiones binarias. Pasaron 17 pruebas en CPU. El piloto permanece bloqueado y no hay estimaciones nuevas de desempeño.

## E3.16 · Factibilidad y generalización

[Decisiones](results/e316/README.md) · [Artículo](results/e316/paper.pdf) · [Figuras](results/e316/atlas.pdf) · [Cuaderno](results/e316/E316.ipynb) · [Capítulo](jbook/e316.md)

La etiqueta final aislada no permite alcanzar la precisión objetivo en el corpus actual. Se mantienen los tres modelos congelados.

## E3.15 · Diagnóstico y corrección de resultados existentes

[Informe ejecutivo](results/e315/README.md) · [Artículo](results/e315/paper.pdf) · [Atlas](results/e315/atlas.pdf) · [Cuaderno](results/e315/E315.ipynb) · [Capítulo](jbook/e315.md)

El cribado se cerró sin aplicar correcciones. Ninguna de las 28 variantes consigue reducir falsas alarmas y conservar la sensibilidad bajo los criterios registrados. Se mantienen las salidas históricas.

## E3 · Diagnóstico y propuesta V5

[Resultados del diagnóstico](results/e3/README.md) · [Manuscrito](results/e3/paper.pdf) · [Cuaderno CPU](results/e3/E3.ipynb) · [Capítulo](jbook/e3-v5.md)

Se revisaron 941 falsas alarmas. V5 propone fijar la evidencia antes de graduar y aún no se ha ejecutado.

## E2 · Diagnóstico retrospectivo

[Análisis y tablas](results/e2_postrun/README.md) · [Capítulo del libro](jbook/d1-cierre.md) · [Cuaderno CPU](results/e2_postrun/support.ipynb) · [Código](src/e2/postrun.py)

[Revisión de las seis condiciones](results/e2_review/README.md) · [Informe científico](results/e2_review/report.md) · [Cuaderno reproducible](results/e2_review/review.ipynb)

Las 354 ventanas se consolidaron en 1.500 comparaciones con 250 decisiones humanas. Qwen V4-B2 logró 64 aciertos de 250. Su detección balanceada fue del 51,83 % frente al 67,19 % del diccionario. El criterio S sigue sin estimarse por falta de soporte. El análisis de controles enlazado arriba corresponde a la etapa previa a la apertura de E2. La revisión actual reproduce los agregados y documenta los límites de autenticación.

## E2.1 · Auditoría y simulaciones en CPU

[Protocolo](protocol/e21/README.md) · [Libro de 225 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Paneles](results/e21/panels.csv) · [Simulaciones](results/e21/means.csv) · [Decisiones documentales](results/e21/relations.csv) · [Código](src/e21)

Durante esta etapa histórica E2 permanecía inactivo. La edición descargable incluye el PDF histórico. Las secciones siguientes documentan etapas anteriores.


## E2 · Generalización fuera de muestra

[Libro de 200 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Artículo](paper/LLM_textual.pdf) · [Protocolo](protocol/e2/README.md) · [Cuaderno inactivo](colab/E2_GENERALIZATION.ipynb) · [Costos](results/e2/budget.csv)

Preparación en CPU. No hay resultados de modelos para E2.

## Auditoría de eventos y OEV-V2

[Libro de 184 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Artículo](paper/LLM_textual.pdf) · [Reproducción](protocol/oev2/README.md) · [Resultados en CPU](results/oev2)

Ningún modelo seleccionado. Los contrastes de reglas de decisión son sintéticos. La certificación de familias queda pendiente.

## Viabilidad del estudio por familias

[Libro de 164 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Artículo](paper/LLM_textual.pdf) · [Protocolo de simulación](protocol/feasibility/README.md) · [Tablas](results/feasibility)

412 grupos provisionales y cero altas en D2 o D3. Los diseños alternativos siguen en estudio.

## Verificación ordinal · 16 de diciembre de 2026

[Protocolo OEV](protocol/oev/README.md) · [Revisión dirigida](protocol/oev/literature.csv) · [Diez versiones](protocol/oev/models.json) · [Cribado](results/oev/screen.csv) · [Potencia simulada](results/oev/power_S.csv)

El prototipo solo se probó con datos artificiales. No se eligió ganador. D2 y D3 permanecen sin completar.

## Calibración retrospectiva · 16 de diciembre de 2026

[Libro actualizado, 154 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Artículo](paper/LLM_textual.pdf) · [Auditoría y reproducción](protocol/c3/README.md) · [Ficha de fuentes](protocol/c3/sources.csv)

Lectura A cerrada con 50 documentos y 250 decisiones, con asistencia de IA y revisión humana. La repetición intraevaluador está pendiente. [Protocolo D1](protocol/d1/README.md) · [Integridad](results/d1/SHA256SUMS). Las versiones anteriores y sus recuentos corresponden a los hitos indicados.

## 16 de diciembre · Validación CPU completada

Los tres tokenizadores oficiales pasaron la verificación de las 174 entradas. [Capítulo 82](jbook/e1-82.md) · [Lanzamiento controlado](protocol/v4b/launch.json) · [Cuaderno](colab/E1_V4B.ipynb). Los recuentos de las secciones fechadas corresponden a cada etapa.


## 15 de diciembre de 2026 · V3.1 cerrada y V4-B en preparación

**348 intentos históricos.** En V3.1 se completaron 87 ventanas y 51 pares de modelo y boletín. Ningún modelo identificó las referencias de evidencia insuficiente. Las dos lecturas solo contienen NE y grado 1. V4-B pregunta si cambia este resultado al usar enteros y, en una segunda condición, una decisión explícita de evidencia. **0 de 174 solicitudes V4-B ejecutadas.**

- [Artículo actualizado de 26 páginas](paper/llm_bitcoin.pdf) · [LaTeX](paper/llm_bitcoin.tex) · [Reconstrucción V3.1 de 22 páginas](paper/v31/llm_bitcoin_v31.pdf)
- [Jupyter Book, índice de fuentes](jbook/_toc.yml) · [Resultados](jbook/e1-69.md) · [Escala](jbook/e1-79.md) · [Diseño](jbook/e1-80.md) · [Límites](jbook/e1-81.md)
- [Libro portátil de resultados y protocolo, capítulos 69 a 81](jbook/Resultados_V31_V4B.zip) · [Fuentes para Overleaf](paper/Overleaf_V4B.zip)
- [Protocolo V4-B](protocol/v4b/README.md) · [Rúbrica](protocol/v4b/rubrica_v4b.md) · [Manifiesto](protocol/v4b/manifest.json) · [Métricas históricas](results/diagnostics/v4b/historical.csv)
- [Abrir cuaderno CPU en Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_V4B.ipynb) · [Código](src/v4b_session.py) · [Pruebas](tests/test_v4b.py)
- [Control y limitaciones](results/diagnostics/v4b/audit.md) · [Respaldo anterior](https://github.com/jassan-bit/LLMtextual_2026/tree/backup/pre-v4b-20261215)

Las fuentes del libro incluyen 81 capítulos numerados. El ZIP histórico Jupyter_Book_Bitcoin.zip de este repositorio conserva la edición anterior. El paquete completo actualizado se reserva para uso privado. Los enlaces y recuentos siguientes pertenecen a las fases que documentan.

## Historial del proyecto


## [V3.1 · Custodia en GitHub](protocol/route63/release_v31.md)

El [cuaderno de Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_estructura_v3.ipynb) funciona sin Drive. Los controles iniciales se ejecutan en CPU y no publican datos. El archivo de la campaña usa [otra rama del mismo repositorio](https://github.com/jassan-bit/LLMtextual_2026/tree/v31-archivo) con cifrado previo. La rama es pública. La clave de recuperación debe mantenerse fuera del repositorio.

[Manifiesto](protocol/route63/release_v31.json) · [Pruebas de recuperación](tests/test_v3_github.py) · [Control remoto sintético](https://github.com/jassan-bit/LLMtextual_2026/blob/46ba62025567f563cce011a55a4d9772b5826a44/tests/fixtures/v31-synthetic.enc) · [Panel de diez candidatos](protocol/route63/panel_preflight.md)

Las dos campañas anteriores suman 261 intentos. El [control en CPU](protocol/route63/control_cpu_v31.md) verificó la recuperación del índice de producción en dos procesos, con 87 posiciones disponibles y cero reservas iniciales. [Diseño experimental de V3.1](jbook/e1-68.md) · [Contrastes preespecificados](protocol/route63/contrastes_v31.md).

## [Diagnóstico de V2 y diseño de V3](results/diagnostics/e1_v3/README.md)

**14 de diciembre de 2026 · Desarrollo exploratorio.** La auditoría cubre las 87 respuestas estructuradas, incluidas las 49 truncadas. En 39 de los 50 ceros de Gemma, ambas lecturas indicaron evidencia insuficiente. La selección entre diez candidatos queda pendiente de nuevas referencias y de la revisión independiente.

V3 selecciona identificadores y recupera las oraciones completas. La representación compacta redujo un 47,8 % los tokens de las 38 respuestas cerradas al volver a codificarlas. El efecto sobre las predicciones sigue abierto. **Cero inferencias V3.** Las 261 solicitudes históricas quedan cerradas.

[Artículo de 14 páginas](paper/llm_bitcoin.pdf) · [Libro portátil](jbook/Jupyter_Book_Bitcoin.zip) · [Capítulos nuevos](jbook/e1-64.md) · [Protocolo y custodia](protocol/route63/structured_v3.md) · [Cuaderno V3](colab/E1_estructura_v3.ipynb) · [Comparación de diez candidatos](protocol/route63/selection_v3.md)

El repositorio es público y el historial contiene las respuestas y trazas que se archivaron cuando era privado. Reservar los originales y salidas futuras para almacenamiento restringido. El libro portátil excluye el archivo de respuestas de V2.

## [Generación estructurada de los tres modelos](protocol/route63/structured_v2.md)

**14 de diciembre de 2026.** En la [corrida estructurada](results/colab/E1-ESTRUCTURA-V2-01/README.md), las ventanas válidas pasaron de 1 a **38 de 87** con los mismos mensajes compactos. Los tres modelos completaron **17 de 51** combinaciones de modelo y boletín. Las 49 salidas truncadas conservan el texto generado. La calidad semántica sigue pendiente de adjudicación.

[Comparación de las nueve condiciones](results/colab/E1-ESTRUCTURA-V2-01/comparison.csv) · [Auditoría de los 87 registros](results/colab/E1-ESTRUCTURA-V2-01/audit.json) · [Comprobación de las trazas](colab/check_traces.py) · [Resultados en el artículo, página 10](paper/llm_bitcoin.pdf)

[Cuaderno de comprobación en Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_estructura_v2.ipynb) · [Código](src/structured_v2.py) · [Verificación en CPU](results/diagnostics/structured_v2_cpu.json)

## [Concordancia de las lecturas y evaluación de los tres modelos](jbook/e1-63.md)

**14 de diciembre de 2026.** A y B coincidieron en 84 de 85 decisiones sobre 17 boletines de validación. El κ conjunto de evaluabilidad fue 0,970. B fue una lectura humano–IA y el cegamiento no está acreditado. Hay una diferencia de crédito con un dictamen técnico provisional. La adjudicación independiente sigue pendiente.

La [primera corrida A100](jbook/e1-62.md) terminó con 174 intentos. La instrucción compacta produjo 44 JSON legibles de 87 y una ventana válida. Ningún modelo completó un boletín. Los fallos se mantienen separados de NE. Con este resultado no se puede elegir un ganador por calidad semántica.

[Informe académico · página 10](paper/llm_bitcoin.pdf) · [Libro sin conexión · 67 capítulos](jbook/Jupyter_Book_Bitcoin.zip) · [Agregados A–B](results/colab/E1-COLAB-VALIDACION-01/agreement_v2.json) · [Programa de comparación](src/colab_agreement.py) · [Guía de reproducción](jbook/README.md)

[Tabla de resultados](results/colab/E1-COLAB-VALIDACION-01/summary.csv) · [Errores de formato](results/colab/E1-COLAB-VALIDACION-01/format_errors.csv) · [Reproducción sin inferencia](colab/README.md) · [Procedimiento de lectura](protocol/annotation/README.md)

![Formato por condición](jbook/figures/validacion_a100.svg)

## Edición anterior del libro

**[Parte 5 · Inferencia y cierre preliminar](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-54.html)** · [Simulación](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-56.html) · [Rúbrica y controles](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-60.html)

**13 de diciembre de 2026 · E1 preliminar.** Ocho páginas generales, 61 capítulos y 29 cuadernos ordinarios. En validación hubo 29 fallos de formato en 17 documentos de B1. La fidelidad, el referente ganador y la DMD empírica siguen sin estimar. Los 62 escenarios de CPU utilizan familias artificiales. El error temporal observado en la simulación requiere recalibración. No usar el tamaño ficticio como objetivo empírico.

1. Instalar las [dependencias de CPU](requirements-inference.txt) con Python 3.12 en una copia limpia sin corpus privado.
2. Seguir el [orden de reproducción](protocol/inference/reproduce.md) y el [manual de compilación](jbook/README.md). Los cuadernos ordinarios no incluyen el 25.
3. Consultar la [matriz de páginas](protocol/inference/pages.csv), los [diez controles](protocol/inference/controls.csv), la [autoevaluación](protocol/inference/rubric.csv) y la [instantánea para E2](protocol/inference/snapshot.json). Las reservas permanecen cerradas. La inferencia futura requiere autorización expresa.

### Edición de partida · 13 de diciembre de 2026

**[Parte 4 · Ruta 6.3](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-46.html)** · [Laboratorio de F1](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-50.html) · [Matriz de las páginas 15–19](protocol/route63/cumplimiento.md) · [Cuaderno de Colab](colab/25_validacion_manual.ipynb)

**13 de diciembre de 2026.** El libro reúne ocho páginas generales y 53 capítulos. En desarrollo, 100 versiones primarias conservan su separación por historia. Siete revisiones inglesas de seis historias cruzaron un límite temporal y siguen excluidas. La agrupación de hechos económicos sigue pendiente. Las 21 comprobaciones de ejemplo utilizan material artificial. El [nuevo evaluador](src/route63.py) conserva la multiplicidad de episodios. Los controles sintéticos muestran cómo una copia injustificada reduce F1 a 2/3. Ningún resultado de esta ampliación clasifica a los tres LLM.

Para reproducir los 24 cuadernos ordinarios usa una copia limpia, sin la carpeta privada data, con Python 3.12 y `python -m pip install -r requirements-route63.txt`. Sigue el [manual de reproducción](jbook/README.md). El cuaderno 03 histórico presupone los ocho archivos si detecta el corpus completo. Para el análisis léxico aislado basta la opción `python -m src.route63_audit --private` con el CSV original. Los paquetes de lectores, los pesos y los textos de inferencia quedan fuera de Git. El [cuaderno 25](colab/25_validacion_manual.ipynb) está desactivado. Esperar confirmación de Jassan antes de usar Colab, pesos o GPU.

### Edición anterior · 12 de diciembre de 2026

**[Parte 3 · Selección y piloto](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-34.html)** · [Tablero de validación](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-43.html) · [Matriz de cumplimiento](protocol/cumplimiento_e1_parte3.md) · [Cómo reproducir el piloto](protocol/run_validation.md)

La tercera parte reunió ocho páginas generales y 45 capítulos de E1. La [búsqueda dirigida](protocol/review/README.md) documenta 191 registros, nueve estudios de extracción transferibles y una matriz de 47 combinaciones de estudio y modelo. Solo B1 se ejecutó en validación con acceso local. Ninguna de sus 29 respuestas cumplió el formato requerido. La comparación de calidad permanece abierta por falta de tres sistemas elegibles y referencias humanas adjudicadas.

[Protocolo de validación](protocol/pilot_e1.json) · [Formularios de doble lectura](protocol/annotation) · [Resultados técnicos](results/pilot) · [Atlas del piloto](jbook/atlas_piloto.pdf) · [20 notebooks](notebooks)

### Comprobación de la edición del 12 de diciembre de 2026

La edición privada 4 conserva los resultados de validación de B1. Pasaron las 41 pruebas y las 72 celdas de código de los 20 cuadernos. Al reconstruir el libro desde las fuentes de [fdc7ceb](https://github.com/jassan-bit/LLMtextual_2026/commit/fdc7ceb08f9e4845ba48bd56b97174ce85b34363) en una carpeta limpia se obtuvo el mismo ZIP de 432 archivos. Su SHA-256 es `4ff10e6f4a22fb8973f4ff399fcb9e56db5ae813776ec9b47332dd1fbad2603d`.

Antes de un reinicio del entorno temporal se verificaron las salidas originales con el analizador. Tras el reinicio se recuperaron la edición portátil y los derivados de GitHub. Se reconstruyeron los capítulos editables y el compilador a partir de esa edición y las fuentes previas. La [bitácora](results/pilot/requests.jsonl) conserva los identificadores, las huellas y los estados de las 29 solicitudes principales y los tres controles. Permite recalcular las tablas y figuras de la edición. Las respuestas íntegras de la corrida ya no están disponibles en la copia de trabajo. Para repetir la verificación literal del nivel 2 se necesita una copia autorizada de los originales. Una nueva generación del nivel 3 constituye una réplica separada y debe conservarse en almacenamiento privado persistente.

**[Abrir el Jupyter Book de avances](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site)** · [Descargar la copia sin conexión](jbook/Jupyter_Book_Bitcoin.zip) · [Fuentes y compilación](jbook/README.md)

[Parte 1 · Fundamentos](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-01.html) · [Parte 2 · Problema y corpus](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-15.html) · [Tablero del EDA](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-31.html)

[Prerregistro interno](protocol/preregistration.md) · [Matriz de la segunda parte](protocol/cumplimiento_e1_parte2.md) · [64 referencias](protocol/literatura_ampliada.csv) · [Atlas de 25 figuras](jbook/figuras_eda.pdf) · [12 cuadernos anteriores](notebooks) · [26 ejercicios sintéticos](protocol/casos_sinteticos.csv)

El enlace de lectura es privado. El libro presenta el estado del estudio, la cobertura mensual, los diez candidatos, el diagnóstico histórico y una demostración del verificador.

[Leer el artículo en PDF](paper/llm_bitcoin.pdf) · [Editar el manuscrito en LaTeX](paper/llm_bitcoin.tex) · [Consultar los modelos](protocol/models.csv) · [Consultar la rúbrica](protocol/rubrica_v2.md)

**Extracting five Bitcoin risk signals from financial news with ten large language models**

Borrador de investigación del 12 de diciembre de 2026. La rama textual de la tesis estudia la evidencia que contiene cada versión de una noticia. La selección del modelo y la evaluación del pronóstico financiero son experimentos separados.

## Estado de la investigación

| Componente | Avance y evidencia |
|---|---|
| Inventario y calendario | [135.940 versiones](replication/results/inventory.csv) de 125.897 historias. En [608 fechas de evaluación](replication/results/availability.csv), 276 tienen algún texto admisible y 168 tienen un documento completo en inglés. |
| Diagnóstico retrospectivo | [36 familias históricas](replication/results/grade_counts.csv) con valoraciones provisionales de IA. En 2022, la regla [siempre NE](replication/results/always_NE.csv) coincide en 65 de 85 decisiones y pierde los 20 casos evaluables. |
| Selección documental | El [manifiesto](protocol/split_manifest.csv) incluye 186 historias inglesas de Bitcoin Optech. Hay 76 para ajuste, 17 para validación, 7 para calibración, 51 reservadas en 2025 y 35 en 2026. Falta revisar familias de eventos entre historias. |
| Exploración | Se estudiaron 223 cuerpos de desarrollo y de la colección auxiliar. Las [800 mediciones de tokens](results/tables/token_summary.csv) usan los 100 cuerpos ingleses de desarrollo con hora verificable. En M9 se excede la capacidad de entrada en 57 casos. |
| Comparación | Se proponen [diez candidatos y tres LLM de referencia](protocol/models.csv) más un control clásico y uno trivial. Los identificadores M1 a M10 indican el orden del registro. Las versiones exactas deben fijarse antes de ejecutar la comparación. |
| Modelo propuesto | El [verificador ordinal](replication/verifier.py) agrupa la evidencia por episodio. Las pruebas comprueban sus operaciones matemáticas con datos artificiales. No hay pesos entrenados con noticias ni un ganador empírico. |
| Pendiente | Completar la revisión de la rúbrica, adjudicar etiquetas, cerrar el protocolo y evaluar con familias nuevas. |

## Qué produce una lectura

El vector sigue el orden **M, C, L, R, U**. Cada componente admite un nivel de 0 a 3 cuando el texto permite juzgar el episodio. NE indica evidencia insuficiente. El cero exige evidencia de normalidad, cumplimiento o resolución. Una fecha sin documentos conserva su propio indicador de disponibilidad.

| Señal | Pregunta para el lector |
|---|---|
| M · Mercado | ¿Qué ocurrió con el precio o la valoración de una exposición a BTC? |
| C · Crédito o contraparte | ¿Qué obligación existía y qué ocurrió con su cumplimiento? |
| L · Liquidez | ¿Era posible negociar, retirar fondos o ejecutar el pago? |
| R · Regulatorio o legal | ¿Qué actuación aplicable a BTC realizó una autoridad y en qué fase estaba? |
| U · Incertidumbre | ¿Qué desenlace económico relevante sigue abierto o se resolvió? |

La [instrucción v2 propuesta](protocol/prompt_v2.txt), con su [contrato JSON](protocol/extraction.schema.json), conserva la cita, el sujeto y el episodio. La sección 6 del artículo define la métrica de selección. La sección 8 distingue el primer lugar en validación de una superioridad confirmada.

## Reproducir los resultados del Entregable 1

La [guía de ejecución](jbook/README.md) distingue la reproducción con derivados de la reconstrucción con los originales autorizados. Las [decisiones de esta edición](protocol/methodology_log.md) y el [diccionario de datos](protocol/data_dictionary.csv) dejan constancia de las unidades, los cortes y las limitaciones. El análisis se realizó sin generar predicciones de LLM. La comparación de desempeño y el pronóstico de riesgo financiero siguen pendientes.

## Reproducir los diagnósticos históricos y el artículo

Desde la raíz del repositorio, con Python 3.12 en un entorno virtual, ejecutar

```bash
python -m pip install -r replication/requirements.txt
cd replication
python audit.py
python -m unittest -v
```

La ejecución predeterminada utiliza [datos derivados](replication/derived) sin prosa de terceros. Reconstruye los conteos, la cobertura, la comparación condicional de Wordscores y los diagnósticos de regresión logística. [Instrucciones para replicar desde los archivos originales](replication/README.md).

Para compilar el artículo con TeX Live y pdfLaTeX, desde la raíz del repositorio ejecutar

```bash
cd paper
latexmk -pdf -interaction=nonstopmode -halt-on-error llm_bitcoin.tex
```

El archivo fuente contiene las figuras vectoriales y las referencias. Se conserva la clase de Elsevier de la plantilla original. La lista de autores es provisional.

---

## Catálogo de fuentes conservado del 11 de diciembre

Revisión del 11 de diciembre de 2026. Este catálogo reúne tres fuentes con acceso gratuito para estudiar noticias relacionadas con Bitcoin (BTC).

### Bitcoin News · artículos en inglés

Repositorio de datos: https://huggingface.co/datasets/edaschau/bitcoin_news
Archivo revisado: https://huggingface.co/datasets/edaschau/bitcoin_news/blob/b436ba3f8af941a3bc125b8cb1d7c5297fd01e13/BTC_match_title.csv

El archivo incluye titular, cuerpo, medio, URL y hora de publicación en UTC. De las 30.626 filas del archivo de titulares, se conservaron 28.781 registros con texto entre el 22 de junio de 2011 y el 3 de junio de 2025. El filtro exige una mención explícita de Bitcoin, BTC o XBT en el titular y excluye menciones exclusivas a bifurcaciones como Bitcoin Cash. Se eliminaron duplicados por URL o por coincidencia de título y día. El cuerpo permite identificar la frase que respalda cada señal de riesgo.

### CryptoPanic · titulares históricos

Vista pública de BTC: https://cryptopanic.com/news/bitcoin
Instantánea de terceros: https://github.com/soheilrahsaz/cryptoNewsDataset/tree/a3cac04997702dd5a05c312647e2038b3629caff/csvOutput

El archivo combinado contiene 31.162 registros distintos etiquetados con BTC entre el 29 de septiembre de 2017 y el 3 de diciembre de 2025. Algunos abarcan varias monedas. Hay 6.803 registros con enlace directo al medio original. La fecha y hora se conservan tal como aparecen en el archivo. Queda pendiente verificar su zona horaria antes de agregarlas por día UTC.

### CriptoNoticias · artículos en español

Medio original: https://www.criptonoticias.com/
RSS: https://www.criptonoticias.com/feed/

El medio publica noticias sobre Bitcoin y otros activos. Para esta rama se seleccionan artículos de acceso abierto relevantes para BTC. El RSS sirve para detectar publicaciones recientes. Para construir un histórico se debe comprobar la cobertura del archivo del medio.

### Cobertura para la tesis

Las dos instantáneas históricas incluyen registros del periodo de desarrollo 2023–2024. Bitcoin News llega a junio de 2025 y la recopilación de CryptoPanic a diciembre de 2025. La cobertura diaria y el histórico de enero a agosto de 2026 quedan por verificar. Para la evaluación temporal conviene registrar por separado la fecha de publicación y la primera disponibilidad verificable de cada versión del texto.
