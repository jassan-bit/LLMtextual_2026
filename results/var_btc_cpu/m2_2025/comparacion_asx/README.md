# Comparación histórica de CAViaR-X con pendientes asimétricas

[Informe](../../../../jbook/comparacion_asx.md) · [Métricas](metricas.csv) · [Contrastes](contrastes.csv) · [Interacción](interaccion.csv) · [Sensibilidad DQ](sensibilidad_dq.csv) · [Subgrupos](subgrupos.csv)

![Estimaciones e intervalos](comparacion.svg)

## Reproducción en CPU

Conservar los módulos de la revisión 9268760f3738f2e36dd3b40ec4be1147aa9869fc y los insumos privados de la [auditoría de identificación](../asx/README.md). Se verifican las huellas de los archivos de mercado, predictores y pronósticos. No se necesitan pesos ni inferencias. Definir D como ruta absoluta de esta carpeta en una copia de trabajo. Ejecutar en el directorio privado con Python 3.12, las versiones de ejecucion.json y Matplotlib 3.10.8, sin desactivar las aserciones.

~~~bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$D/estimar_as.py"
python "$D/evaluar_as.py"
python "$D/verificar.py"
python "$D/sensibilidad.py"
python "$D/figura.py"
~~~

El primer paso regenera BTC_ASX_717.npz en el directorio privado, junto al que se genera la vista PNG del último paso. Cada matriz contiene 717 fechas diarias en orden desde el 1 de enero de 2025, con columnas q05 y q01. Las tablas y el SVG se escriben junto al código. Los archivos diarios no se publican.

- SIM identifica el pronóstico simétrico archivado. La reproducción del ajuste se usa para recuperar la persistencia mensual y verificar coincidencia.
- AS elige persistencia propia con pendientes separadas. FIJO conserva la persistencia mensual de la contraparte simétrica. BASE usa la persistencia de AS M2-L. Las series auxiliares reutilizan la misma rejilla de soluciones.
- En ajustes.csv se documentan las pendientes sobre magnitudes positivas de subidas y caídas, expresadas para cuantiles inferiores negativos. En perfil.csv constan los objetivos de entrenamiento, suma de pérdidas medias de ambas colas.
- En metricas.csv UC, IND, CC y DQ indican cobertura incondicional, independencia de primer orden, cobertura condicional y cuantiles dinámicos. El exceso se promedia sobre excepciones en puntos de retorno logarítmico porcentual. Los pares cuentan coincidencias a uno o dos días.
- En contrastes.csv la ganancia porcentual es 100 por uno menos el cociente de pérdidas medias del candidato y la base. En interaccion.csv se resta al ahorro absoluto por añadir el LLM en AS el ahorro en SIM. Las cifras positivas favorecen el aporte adicional del LLM bajo asimetría. Se usan intervalos percentiles pareados del 95 % sin ajuste por multiplicidad.
- La comprobación independiente usa índices circulares en lugar de multiplicidades, proyección QR para DQ y una expresión alternativa de la pérdida. El control de eventos raros adapta la [auditoría DQ](../dq99/README.md) para permitir diferentes secuencias de excepciones entre modelos.
