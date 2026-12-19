# Piloto de los dos canales financieros diarios

[Informe científico](../../../../jbook/canales_diarios.md) · [Contrastes](direccion.csv) · [Figura PDF](contraste.pdf) · [Registro](registro.json)

![Comparación de AUC](contraste.svg)

## Reproducción

Con las versiones del registro se puede ejecutar python verificar.py en CPU sobre las tablas públicas para verificar sumas, rangos, reconstrucción y diferencias de AUC, y regenerar la figura y el registro. Usar una copia de trabajo.

Para repetir el piloto desde los vectores, conservar las carpetas hermanas geo y tres del commit 9e85ffc13e7c51a4591b56e401328af5a99f7f21. Reunir en un directorio privado externo a Git los insumos descritos en [la auditoría](../geo/README.md) y lectura_replica.txt. Definir CANALES como ruta absoluta a esta carpeta de código. Desde ese directorio privado ejecutar con aserciones activas:

```bash
umask 077
export OPENBLAS_NUM_THREADS=1
python "$CANALES/piloto.py"
python "$CANALES/verificar.py"
```

Los dos archivos canales_M2-LL.csv y canales_M2-LG.csv se guardan en el directorio privado actual y se sobrescriben al repetir el cálculo. No incorporarlos al repositorio. Las salidas públicas se escriben junto al código. No se necesita acceder a los pesos ni a Colab.

- cobertura y diario resumen disponibilidad y variación. Periodo 0 indica toda la muestra.
- horizonte compara la modalidad con la lectura temporal. La clase positiva es prospectiva.
- direccion incluye los tamaños, la cantidad de casos bajistas, réplicas válidas y percentiles. La columna auc en filas con menos representa la diferencia pareada. M y C son las medias por grupo, libre pondera por número de titulares y equilibrada por grupo disponible. El canal propio se elige según el marcador del titular de referencia. La tarea sin_titular exige al menos dos titulares en su canal.
- pruebas conserva errores máximos y huellas de las dos series privadas. Pueden cambiar los últimos decimales con la biblioteca numérica.
