# Verificación del Entregable 1 · primera parte

Jassan Alberto Arteta Chavarro · Maestría en Matemáticas · Universidad del Norte  
Tutor académico · Lihki Rubio Ortega · 12 de diciembre de 2026

[Edición privada del Jupyter Book](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site/e1-01.html) · [Copia para lectura sin conexión](../jbook/Jupyter_Book_Bitcoin.zip)

El alcance evaluado comprende las cuatro primeras páginas de la guía. El protocolo de comparación sigue en preparación. La calificación siguiente no se extiende a los resultados experimentales del entregable completo.

| Requisito | Implementación | Evidencia | Ubicación | Estado |
|---|---|---|---|---|
| Pág. 1 · Tarea y desempeño que justificaría el costo | Pregunta, objetivos, hipótesis, controles, margen provisional de 0,02 en S y recursos | Tabla de continuidad y [flujograma](../jbook/figures/etapas.svg) | [1–3](../jbook/e1-01.md) y [13](../jbook/e1-13.md) | Diseño completo. El margen y los costos deben cerrarse antes de medir. |
| Pág. 1 · Tres referencias y continuidad | B1–B3, diez candidatos, controles y propuesta posterior | [Panel propuesto](models.csv), [auditoría](../replication/audit.py) y [artículo](../paper/llm_bitcoin.pdf) | [2](../jbook/e1-02.md), [3](../jbook/e1-03.md) y [5](../jbook/e1-05.md) | Selección propuesta. La estimación de la línea base y su incertidumbre sigue pendiente. |
| Pág. 2 · Tokenización, vectores y atención | Construcción matricial con dimensiones, máscara, posiciones, normalización y dos cabezas | Figuras 1–6 y [notebook numérico](../notebooks/01_atencion.ipynb) | [4](../jbook/e1-04.md), [5](../jbook/e1-05.md) y [6](../jbook/e1-06.md) | Implementado y recalculado |
| Pág. 2 · Generación y contexto | Regla de la cadena, entropía cruzada, temperatura, parada y presupuesto común | [Figura 7](../jbook/figures/f7.svg) y ejemplo de tres símbolos | [6](../jbook/e1-06.md) | Implementado con probabilidades sintéticas |
| Pág. 3 · Estímulos y decisiones | 26 casos sintéticos sobre las cinco dimensiones, siete contrastes y cuatro casos históricos | [Casos con citas](casos_sinteticos.csv) y [referencias históricas](../replication/derived/labels.csv) | [7](../jbook/e1-07.md) y [8](../jbook/e1-08.md) | Material de práctica listo. Sin respuestas reales de LLM. |
| Pág. 3 · Instrucción, cita y respaldo | Prompt común, JSON Schema, trazabilidad y decisión separada de suficiencia | [Esquema](extraction.schema.json), [pruebas](../replication/test_extraction.py) y [notebook](../notebooks/02_evidencia.ipynb) | [9](../jbook/e1-09.md) y [13](../jbook/e1-13.md) | Validación de formato y procedencia probada. Revisión semántica independiente pendiente. |
| Pág. 3 · Limitaciones | Doce riesgos, pruebas y controles por pares | [Matriz de robustez](../jbook/e1-10.md) | 10 | Pruebas definidas para la campaña |
| Pág. 4 · Conocimiento y versiones | Once estrategias, distinción entre ajuste e inferencia y fichas por modelo | [Comparación de estrategias](../jbook/e1-11.md) y enlaces a las fichas oficiales | 5 y 11 | Documentado. Faltan revisiones exactas de pesos y tokenizadores. |
| Pág. 4 · Ruta y criterio | Diez rutas. Principal 6.3, auxiliares 6.1, 6.4 y 6.5. S determina el orden. F1 de eventos y demás diagnósticos explican errores. | [Puntuación del manuscrito](../replication/verifier.py) y [matriz de 38 antecedentes](literatura.csv) | [12](../jbook/e1-12.md), [13](../jbook/e1-13.md) y [14](../jbook/e1-14.md) | Definido antes de contrastar los modelos |

## Control de calidad

- Se cotejaron los 45 archivos de la revisión de partida con GitHub. La auditoría desde los insumos originales reprodujo las tablas de resultados sin diferencias. Se conservaron etiquetas, artículo y particiones.
- Compilación con avisos tratados como errores. La edición de 22 capítulos valida 780 referencias a recursos y enlaces locales, 254 expresiones MathML y enlaces a las 38 fichas. Las expresiones incluyen notación en línea.
- Pasaron 10 pruebas del contrato y cinco del verificador. Las diez celdas de código de los dos notebooks se ejecutaron en procesos IPython independientes en el repositorio y en el ZIP extraído. La conexión a un kernel externo de Jupyter no estaba disponible en este entorno.
- Se comprobó la visualización de fórmulas, flujo de extracción, navegación, puntuación interactiva, cuestionario y filtro bibliográfico en la vista previa. Las fuentes externas se contrastaron con páginas editoriales, índices y versiones de autor. Algunas páginas pueden requerir autenticación o verificación del navegador. No se realizó una búsqueda en Scopus o Web of Science.
- El ZIP conserva los recursos de lectura y datos sintéticos. No incluye noticias restringidas, credenciales, pesos de modelos ni etiquetas de la prueba independiente.

## Evaluación simulada

| Criterio | Puntos | Fundamento |
|---|---:|---|
| Rigor matemático | 24/25 | Derivaciones con dimensiones, ejemplos calculados y criterios de estimabilidad. Falta contrastar el instrumento ordinal con juicios independientes. |
| Calidad científica | 22/25 | Se delimitan antecedentes y transferencias. La búsqueda es dirigida, la cobertura de géneros es limitada y la rúbrica permanece en revisión. |
| Reproducibilidad | 18/20 | Compilación, casos, código, contrato y pruebas verificadas. Faltan las revisiones congeladas de los LLM y una ejecución de inferencia. |
| Claridad pedagógica | 15/15 | Ejemplos de frontera con solución razonada, laboratorio numérico y referencias cruzadas. |
| Presentación académica | 14/15 | Figuras editables y navegación temática. Las tablas de seis o más columnas requieren desplazamiento en pantallas estrechas. |
| **Total** | **93/100** | Autoevaluación orientativa de la primera parte. |

La siguiente decisión científica es revisar la rúbrica y la equivalencia en inglés, preservar las lecturas independientes y fijar el protocolo de los tres referentes antes de registrar predicciones. No se ha declarado un modelo ganador.
