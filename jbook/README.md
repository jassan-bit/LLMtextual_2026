# Jupyter Book de avances

El [capítulo 68](e1-68.md) documenta el diseño de V3.1 y el control en CPU. La versión portátil descrita a continuación corresponde al corte previo.

La edición del 14 de diciembre añade el [diagnóstico de los cortes de V2](e1-64.md), el [ensayo de V3 en CPU](e1-65.md), la [revisión semántica de Gemma](e1-66.md) y el [protocolo de selección](e1-67.md). El ZIP contiene el artículo y los agregados de la auditoría. El sitio privado conserva una edición anterior.

[Abrir la edición privada](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site) · [Descargar el ZIP](Jupyter_Book_Bitcoin.zip)

Para leer el libro sin conexión, extrae el ZIP y abre `index.html` en tu navegador. Incluye ocho páginas generales y los 67 capítulos del Entregable 1. Funcionan las tablas, la búsqueda, los dos tableros, el artículo y las figuras. Los enlaces a GitHub y a las fichas externas requieren conexión.

## Validación en Colab y lecturas

La ejecución de `python -m src.colab_report` verifica los seis registros de la campaña sin generar respuestas. La salida de `python -m src.colab_agreement ../validacion_privada` se contrasta con el [resumen de concordancia](../results/colab/E1-COLAB-VALIDACION-01/agreement_v2.json). Se necesitan archivos privados externos para esta última comprobación. Los comandos y las limitaciones se detallan en el [capítulo 63](e1-63.md). El [manuscrito de 14 páginas](../paper/llm_bitcoin.pdf) resume esta validación en la página 10.

## Entregable 1 · Inferencia y cierre preliminar

Los capítulos [54](e1-54.md) a [61](e1-61.md) distinguen la información observada de la simulación. Se conservan 29 cuadernos ordinarios, numerados del 01 al 24 y del 26 al 30. El cuaderno 25 está fuera del directorio de ejecución. Ver la [guía estadística](../protocol/inference/reproduce.md). Las tablas completas ya están en el repositorio.

## Entregable 1 · Ruta 6.3

Los capítulos [46](e1-46.md) a [53](e1-53.md) distinguen la extracción por ocurrencia de la puntuación por grado. Los cuatro cuadernos nuevos se ejecutan con los derivados compartidos del proyecto. El [cuaderno 25](../colab/25_validacion_manual.ipynb) queda aislado en colab y bloqueado por defecto. Antes de usar cualquier modelo, revisar el [manual](../protocol/route63/README.md) y solicitar autorización a Jassan. La compilación nunca accede a un acelerador.

## Entregable 1 · Selección de referentes y piloto

Los capítulos 34 a 45 cubren desde el [registro de búsqueda](e1-34.md) hasta la [matriz de requisitos](../protocol/cumplimiento_e1_parte3.md). Los cuadernos 13 a 20 reproducen la revisión dirigida, el diagnóstico de B1 y las pruebas de evaluación. La [guía por niveles](../protocol/run_validation.md) separa la reproducción de la bitácora del uso de los originales y de una nueva generación. [Atlas del piloto](atlas_piloto.pdf).

## Entregable 1 · Definición del problema y análisis exploratorio

La [segunda parte](e1-15.md) cubre las páginas 4 a 7 de la guía. Los capítulos 15 a 17 presentan el problema, la métrica y el registro interno. Los capítulos 18 a 25 examinan inventario, calidad, lenguaje y soporte de los juicios históricos. Los capítulos 26 a 30 documentan tokenización, control de fugas, deriva y anotación. El [tablero](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-31.html), las [conclusiones](e1-32.md) y la [ampliación bibliográfica](e1-33.md) cierran el recorrido.

[Atlas de figuras 9 a 33](figuras_eda.pdf) · [Matriz de cumplimiento](../protocol/cumplimiento_e1_parte2.md) · [Historial de decisiones](../protocol/methodology_log.md) · [Prerregistro](../protocol/preregistration.md)

## Entregable 1 · Fundamentos y formulación del problema

Las 14 secciones nuevas se pueden abrir desde [la introducción](e1-01.md). La edición HTML incorpora ecuaciones renderizadas como MathML, los [diagramas SVG editables](figures), una matriz de 38 trabajos y 26 decisiones sintéticas interactivas. El [registro de cumplimiento](../protocol/cumplimiento_e1.md) delimita lo que queda fuera de esta primera parte.

## Capítulos anteriores

| Capítulo | Consulta |
|---|---|
| [Avance general](index.md) | Estado de cada etapa y distribución mensual de días con texto |
| [Señales de riesgo](senales.md) | Rúbrica v2 y caso de Voyager |
| [Corpus y cobertura](corpus.md) | Disponibilidad por periodo y diferencias entre versiones |
| [Diez candidatos](modelos.md) | Consulta por familia y separación entre candidatos y referencias |
| [Diagnóstico histórico](piloto.md) | Exactitud de los controles y casos evaluables que se pierden |
| [Modelo propuesto](verificador.md) | Simulación de dos episodios con umbral ajustable |
| [Validación](validacion.md) | Puntuación, criterio de selección y prueba independiente |
| [Artículo y bitácora](manuscrito.md) | PDF, LaTeX, historial y siguiente hito |

## Regenerar la edición

Usa Python 3.12 y un entorno virtual separado para Jupyter Book. Desde la raíz del repositorio, con el entorno activo, ejecuta

```bash
python -m pip install -r requirements-inference.txt
python book_figures.py
python -m src.visualization
python -m src.review_flow
python -m src.pilot_replay
python -m src.pilot_figures
python -m src.route63_audit
python -m src.route63_examples
python -m src.inference_audit
python run_notebooks.py
python -m unittest discover -s replication -v
python -m unittest discover -s tests -v
python build_book.py
python verify_inference_book.py
```

Los cuadernos se ejecutan por separado con IPython sin servicios externos. En la raíz del ZIP extraído también funcionan la instalación desde `requirements-inference.txt`, la ejecución de `run_notebooks.py`, las 25 figuras del corpus con `python -m src.visualization`, las ocho del piloto con `python -m src.pilot_figures` y las pruebas de `tests`. Para compilar de nuevo el libro y ejecutar las pruebas de `replication` usa el repositorio completo. La copia alojada sirve material estático y ejercicios en el navegador.

La compilación de esta edición usó FontTools 4.69.1 para incrustar fuentes en los PDF. Con la versión 4.61.1 se observaron archivos PDF de distinto tamaño. Para comprobar la reproducción exacta, compara el ZIP generado con la copia de `jbook` antes de sustituirla.

El programa compila el libro con Jupyter Book 1, lee los archivos CSV de la investigación, valida los enlaces locales y crea la versión navegable en `book-dist/index.html`. El HTML intermedio de Sphinx todavía no incluye la transformación a MathML, las fichas ni la copia de los recursos, por lo que se utiliza siempre la carpeta de salida final. El ZIP queda en `book-dist/Jupyter_Book_Bitcoin.zip`. Para actualizar la copia descargable del repositorio, sustituye el ZIP de esta carpeta por el nuevo archivo.

## Reconstruir desde archivos originales autorizados

Los derivados incluidos bastan para los pasos anteriores. Para repetir desde el origen se necesitan los ocho archivos enumerados en [input_hashes.sha256](../protocol/input_hashes.sha256) en la carpeta local `data`. El [catálogo](../protocol/sources.csv) documenta la procedencia y las restricciones. El código de descarga solo solicita metadatos, plantillas y configuraciones de tokenización públicas. No envía textos a los proveedores ni descarga pesos. En un entorno de réplica separado, con los archivos locales disponibles, ejecutar desde la raíz en el orden indicado.

```bash
sha256sum -c protocol/input_hashes.sha256
python -m src.inventory
python -m src.dictionary
python -m src.language
python -m src.review
python -m src.evaluation
python -m src.fetch_tokenizers
python -m src.tokens
python -m src.checks
python -m src.visualization
python -m unittest discover -s tests -v
```

Las revisiones y huellas esperadas se encuentran en [tokenizers.csv](../protocol/tokenizers.csv). Los escenarios de los cinco modelos con acceso restringido solo describen el presupuesto. Una diferencia de revisión o de hash requiere comparar el insumo en una copia separada. El [registro experimental](../protocol/preregistration.json) fija el diseño de esta edición y se conserva para contrastar la reproducción. Las figuras vectoriales quedan en `results/figures`. El ZIP y la edición web las incorporan junto a las tablas.

## Mantener los avances

- El gráfico mensual y la tabla por periodos se calculan a partir de los [datos derivados](../replication/derived) y los [resultados del análisis](../replication/results).
- La rúbrica y el registro de candidatos se leen desde [protocol](../protocol). El PDF proviene de [paper](../paper).
- Actualiza el relato de cada capítulo y la [bitácora](manuscrito.md) cuando cambie la evidencia. Los hitos de la portada se definen en [reader.js](_static/reader.js) y la fecha de edición en [layout.html](_templates/layout.html).
- Cada edición publicada es una copia del libro compilado. Un cambio en GitHub requiere regenerar el libro y actualizar el sitio privado para que aparezca en el enlace de lectura.

La edición del 12 de diciembre de 2026 conserva los resultados provisionales del piloto separados de la comparación de los diez LLM.
