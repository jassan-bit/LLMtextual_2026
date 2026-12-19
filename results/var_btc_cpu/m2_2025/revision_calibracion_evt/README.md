# Revisión sobre CAViaR adaptativo, calibración dinámica y EVT

[Capítulo del Jupyter Book](../../../../jbook/revision_calibracion_evt.md) · [Matriz de evidencia](evidencia.csv) · [BibTeX](referencias.bib) · [Auditoría previa](../auditoria_limite/README.md)

## Alcance de la búsqueda

Revisión dirigida del 19 de diciembre de 2026. Se consultaron publicaciones, repositorios institucionales, manuscritos de autores, fichas editoriales y referencias cruzadas. Se priorizaron estudios de Bitcoin con pronóstico diario fuera de muestra, contrastes de calibración para eventos infrecuentes y trabajos que especifican la construcción de los excesos. No es una revisión sistemática ni un metaanálisis.

Entre las consultas en inglés se incluyeron las siguientes expresiones.

- “adaptive CAViaR” Bitcoin, asymmetric slope, dynamic quantile, out of sample
- “CAViaR-EVT” Bitcoin, CAViaREVT, cryptocurrency, Pareto, 1%
- “quantile-EVT” dynamic threshold, standardized quantile residuals
- “dynamic quantile test” small sample, Monte Carlo, violations, duration
- “conditional coverage” multilevel, backtesting, quantile regression
- “conditional quantile forecasts” encompassing, out of sample

Se unificaron versiones de un mismo estudio. El año corresponde al volumen cuando existe diferencia con la publicación electrónica. Se usó la versión de trabajo del BCE de 2001 para el desarrollo original del híbrido y se distingue la prepublicación de Cipollini y colaboradores. Para los resultados numéricos se indican las tablas de las versiones consultadas. La matriz distingue resúmenes de textos con resultados inspeccionados. No se infirió validación al 99 % a partir de otros niveles, de Expected Shortfall o de mercados diferentes.

La revisión conserva 16 referencias, 14 artículos de revista, un documento del BCE y una prepublicación. Los identificadores del CSV coinciden con las claves BibTeX. Para el documento del BCE se proporciona la URL institucional. No se distribuyen copias de los artículos.

La revisión utilizó únicamente resultados agregados. No se generaron pronósticos ni se reestimaron modelos. No se usó Colab. La base de la revisión es el commit c38f81ad80bb9de8ae45fb3a3ae49a51d1e48f1a.
