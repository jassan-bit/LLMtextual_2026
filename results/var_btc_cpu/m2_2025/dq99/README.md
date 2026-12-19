# Auditoría del VaR al 99 % de Bitcoin

[Informe](../../../../jbook/dq99.md) · [Descomposición DQ](descomposicion.csv) · [Simulación](simulacion.csv) · [Influencia](influencia.csv) · [Respuesta](respuesta.csv)

Usar el árbol de results/var_btc_cpu/m2_2025 con las dependencias del commit 5edf01f9f093f740faf23f1ff3a1cf38340e2dde. Ejecutar en un directorio privado con market.csv, cierres.csv, BTC_transicion_20260901_20261218.zip y CAViaR_BTC_exploratorio_717.npz del [diagnóstico por régimen](../regimen/README.md), más privado_tres.npz de la [comparación anterior](../tres/README.md). Definir D como ruta absoluta a esta carpeta. Solo se necesitan Python 3.12, NumPy 2.3.5, Pandas 2.2.3, SciPy 1.17 y Matplotlib 3.10.8. No usar python -O.

~~~bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$D/diagnostico99.py"
python "$D/respuesta.py"
python "$D/simular.py"
python "$D/figura.py"
~~~

Las salidas se regeneran en esta carpeta salvo una vista PNG en el directorio de trabajo. El código verifica huellas, fechas, coincidencia de excepciones, rango y reproducción del DQ archivado usando proyección SVD. La simulación compara los estadísticos observados con una segunda implementación por matrices de Gram y complemento de Schur. No hay estimación de CAViaR ni inferencia textual.

En pares.csv cada rezago tiene su propia muestra de 717 menos el rezago. En frecuencia.csv el cálculo de ventanas utiliza 713 respuestas tras cuatro rezagos. En regimen.csv la volatilidad alta corresponde al percentil histórico expansivo desde 2024-04-23 mayor o igual a 0,75 de la desviación típica de 20 retornos anteriores. El exceso es el cuantil menos el retorno, condicionado a excepción. En respuesta.csv se utiliza la magnitud positiva del VaR en puntos de retorno logarítmico porcentual. En influencia.csv se conserva el calendario completo de instrumentos. En rezagos.csv el inicio es común y varía el número de rezagos. Los p de simulacion.csv usan la corrección de una unidad en numerador y denominador.

Para la comprobación condicional de frecuencia se distribuyen K excepciones uniformemente entre n posiciones sin reemplazo. Con C como coeficiente binomial, hay C(n−4(K−1),K) configuraciones sin brechas internas de cuatro días o menos. Hay (K−1)·[C(n−4(K−2),K)−C(n−4(K−1),K)] configuraciones con exactamente una. Se suman y se toma el complemento sobre C(n,K). El código verifica la identidad por enumeración en un ejemplo pequeño.
