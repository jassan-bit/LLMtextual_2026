# Jupyter Book de avances

[Abrir la edición privada](https://btc-llm-jassan-2026.info-fapinco.chatgpt.site) · [Descargar el ZIP](Jupyter_Book_Bitcoin.zip)

Para leer el libro sin conexión, extrae el ZIP y abre `index.html` en tu navegador. Los ocho capítulos, las tablas interactivas, la búsqueda y el artículo en PDF funcionan con los archivos incluidos. Los enlaces a GitHub y a las fichas de los modelos requieren conexión.

## Capítulos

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
python -m pip install -r jbook/requirements.txt
python build_book.py
```

El programa compila el libro con Jupyter Book 1, lee los archivos CSV de la investigación, valida los enlaces locales y crea la versión navegable en `book-dist/index.html`. El ZIP queda en `book-dist/Jupyter_Book_Bitcoin.zip`. Para actualizar la copia descargable del repositorio, sustituye el ZIP de esta carpeta por el nuevo archivo.

## Mantener los avances

- El gráfico mensual y la tabla por periodos se calculan a partir de los [datos derivados](../replication/derived) y los [resultados del análisis](../replication/results).
- La rúbrica y el registro de candidatos se leen desde [protocol](../protocol). El PDF proviene de [paper](../paper).
- Actualiza el relato de cada capítulo y la [bitácora](manuscrito.md) cuando cambie la evidencia. Los hitos de la portada se definen en [reader.js](_static/reader.js) y la fecha de edición en [layout.html](_templates/layout.html).
- Cada edición publicada es una copia del libro compilado. Un cambio en GitHub requiere regenerar el libro y actualizar el sitio privado para que aparezca en el enlace de lectura.

La edición del 12 de diciembre de 2026 conserva los resultados provisionales del piloto separados de la comparación de los diez LLM.
