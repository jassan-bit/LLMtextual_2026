# Diagnóstico posterior a la evaluación de M2

[Informe](../../../../jbook/diagnostico_m2.md) · [Experimento original](../README.md)

Se ejecuta en CPU sin cargar Qwen. Se conserva la estructura del directorio privado de M2 y su entorno. En el directorio superior a M2 se necesita training.npz del piloto PCA. En M2 se requieren los archivos de la réplica original, incluidos privado.json, test.npz, los agregados por día, verificacion.json, ejecucion.json y los módulos descritos en el README de M2. MARKET es el archivo diario de cotizaciones ya utilizado. Desde el directorio privado de M2 con esta subcarpeta diagnostico ejecutar sin la opción -O.

```sh
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
export PYTHONPATH="$PWD:$PYTHONPATH"
python diagnostico/reconstruir.py "$MARKET"
python diagnostico/analisis.py "$MARKET"
python diagnostico/optimo.py "$MARKET"
(cd diagnostico && python figura.py)
```

No publicar diagnostico_privado.npz ni los registros originales. Se verifican huellas, coordenadas de PCA, pronósticos de referencia y descomposición por regresor. En cruces.csv mes 0 representa el total. En sensibilidad.csv septiembre significa parámetros estimados con datos hasta septiembre y utilizados desde octubre. sin_Q_sin_reajuste anula el coeficiente de Q manteniendo los demás valores y la recursión. optimizacion.csv compara objetivos dentro de muestra y condicional.csv resume la evaluación posterior. Las ganancias porcentuales positivas indican menor pérdida que el modelo de referencia.
