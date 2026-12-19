# Auditoría de M2-LQ

[Informe](../../../../jbook/identificacion_m2_lq.md) · [Ventanas](ventanas.csv) · [Periodos](periodos.csv) · [Sensibilidad](sensibilidad.csv) · [Persistencias previas](persistencias_previas.csv)

![Variación de Qwen al añadirla a M2-L](variacion.svg)

## Reproducción

Usar el directorio m2_lq junto al directorio operativo del mismo repositorio. Python, NumPy, SciPy, pandas y Matplotlib en CPU. Desde una carpeta de trabajo privada, definir LQ como ruta absoluta del directorio m2_lq. Entradas idénticas a las del [diagnóstico por régimen](../regimen/README.md) para market.csv, cierres.csv y el ZIP privado BTC_transicion_20260901_20261218.zip. Añadir [ajustes.csv](../exploratorio/ajustes.csv) sin cambiar los finales de línea. No se necesitan titulares, pesos de Qwen, pronósticos ni resultados de pérdidas. La revisión base es 792a0b5b6108fe8934b8394bfbf73ab2bcdd2b29.

```bash
export OPENBLAS_NUM_THREADS=1
python "$LQ/auditar.py"
python "$LQ/verificar.py"
python "$LQ/figura.py"
```

- ventanas.csv incluye cada inicio mensual y un corte adicional panel. n mide la historia anterior. rango_L se refiere a las cinco columnas de M2-L y rango_conjunto a dos copias de M2-LQ en bloques diagonales.
- kappa y kappa_L son números de condición espectrales tras normalizar cada columna a longitud uno. kappa_centrada excluye el intercepto tras proyectar sobre su complemento ortogonal. correlacion usa esas columnas y parcial descuenta además los controles comunes. VIF usa la diagonal de la inversa de la matriz de correlaciones del diseño proyectado.
- fraccion_Q se refiere a la variación residual relativa a la variación de Q descontando solo el intercepto. fraccion_tras_L mide la proporción de variación que permanece al agregar L después de descontar los demás controles. max_peso_Q es el mayor aporte de una fila a la suma de cuadrados del residual.
- periodos.csv usa las señales sin persistencia. El subgrupo senal excluye ceros conjuntos. sensibilidad.csv retira filas por mes de la matriz ya filtrada, conservando los estados. No simula una historia sin los sucesos de ese mes.
- persistencias_previas.csv cruza los valores de persistencia archivados de los dos modelos separados con la geometría de M2-LQ en esos mismos meses. No son parámetros estimados para el nuevo modelo.
