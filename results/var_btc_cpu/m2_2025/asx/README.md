# Auditoría de Asymmetric CAViaR-X

[Informe](../../../../jbook/viabilidad_asx.md) · [Resumen](resumen.csv) · [Soporte por mes](soporte.csv) · [Colinealidad](colinealidad.csv) · [Restricciones](restricciones.csv) · [Excepciones históricas](excepciones_previas.csv) · [Diseños](ventanas.csv)

![Soporte y solapamiento](viabilidad.svg)

Se usan los módulos operativo, m2_lq, regimen y el manifiesto de tres sin cambios desde d3c233c6f3def7464b4aa61044c2c708b717176f. Preparar en un directorio privado market.csv, cierres.csv, BTC_transicion_20260901_20261218.zip y CAViaR_BTC_exploratorio_717.npz del [diagnóstico por régimen](../regimen/README.md), más M2-LL.csv, M2-LG.csv y privado_tres.npz de la [comparación de modelos](../tres/README.md). El código comprueba las huellas. No requiere pesos, red ni Colab.

Definir A como ruta absoluta de esta carpeta en una copia de trabajo. Se usaron Python 3.12, NumPy 2.3.5, SciPy 1.17, pandas 2.2.3 y Matplotlib 3.10.8. Ejecutar sin desactivar las comprobaciones.

~~~bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$A/auditar.py"
python "$A/verificar.py"
python "$A/figura.py"
~~~

Las tablas y el SVG se regeneran junto al código. La vista PNG queda en el directorio privado. Ningún paso invoca el ajuste de CAViaR o genera pronósticos.

En ventanas.csv, mes es el primer mes excluido del entrenamiento. k cuenta coeficientes por cuantil, sin la persistencia fijada. condicion es el cociente de valores singulares después de retirar la constante filtrada y normalizar columnas. frac_contraste mide qué proporción de la variación del retorno firmado filtrado permanece al retirar el diseño simétrico, relativa a retirar solo la constante filtrada. frac_llm es el inverso del VIF de la señal adicional. Las celdas vacías de M2-L no aplican. En colinealidad.csv el aumento máximo compara VIF dentro de la misma ventana y persistencia.

Para comprobar la eliminación de meses, U es una base ortonormal de columnas del diseño. Si la norma espectral al cuadrado de las filas de U del mes omitido es menor que uno, el producto de Gram restante en esa base es definido positivo. Esta norma al cuadrado se guarda en peso_max_mes como máximo mensual. La segunda implementación elimina las filas directamente, conservando el historial de los filtros. No simula meses de datos ausentes ni reentrena señales. Las excepciones históricas proceden únicamente de modelos simétricos.
