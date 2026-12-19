# Auditoría de viabilidad previa a PQR

[Informe](../../../../jbook/viabilidad_pqr.md) · [Reserva temporal propuesta](reserva.md)

Desde la carpeta privada de [M2](../README.md), después de las réplicas de [CAViaR conjunto](../conjunto/README.md) y [controles](../controles/README.md), incluir las rutas de los módulos financieros y la carpeta actual en PYTHONPATH. MARKET es el archivo de cotizaciones original. El subdirectorio auditoria_pqr contiene estos scripts. Conservar training.npz en la carpeta superior, las representaciones de 2025 y 2026 y los archivos de predicción originales. Las huellas identifican la ejecución concreta. La réplica íntegra requiere los insumos privados originales.

```sh
export PYTHONPATH="$PWD:$PYTHONPATH"
python auditoria_pqr/auditar.py "$MARKET"
python auditoria_pqr/verificar.py
```

Ejecutar sin -O. Los scripts no calculan pesos PQR, no reestiman PCA ni CAViaR y no cargan Qwen. Los resultados se limitan a tablas agregadas.

- geometria.csv contiene las cotas de rango y nulidad y la razón de participación de la matriz diaria centrada.
- colas.csv cuenta días por debajo del cuantil empírico de los retornos con interpolación lineal. No son violaciones de un modelo.
- excepciones.csv usa pronósticos ya registrados. M1 incorpora volumen. VD incorpora además diccionario en la arquitectura conjunta. Los tres renglones temporales de M1 se solapan con el total y no deben sumarse.
- plan.csv contiene probabilidades binomiales condicionales al supuesto de independencia y calibración nominal. Los recuentos 5, 10 y 20 son escenarios descriptivos, sin carácter de umbral de aprobación.
- sensibilidad.csv usa la dispersión histórica de diferencias de pérdida emparejadas con rezagos de Bartlett. El cálculo orientativo supone estabilidad, alternativa local, escala histórica del control, contraste bilateral al 5 % y potencia del 80 %. No incorpora búsqueda de modelos ni garantiza potencia para PQR.
