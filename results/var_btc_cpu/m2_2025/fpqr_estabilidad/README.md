# Primera dirección por puntuación de excepciones de VD

[Protocolo anterior al cálculo](protocolo.md) · [Informe](../../../../jbook/estabilidad_fpqr.md)

Usar la carpeta privada de M2 con los archivos originales privado.json, titulos26.json, test.npz, test26.npz, base_pca.csv y privado_vd608.csv. Las huellas identifican las copias concretas. Se necesitan NumPy, pandas, SciPy y Matplotlib. No se carga un LLM. Desde la carpeta de M2 ejecutar

```sh
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python fpqr_estabilidad/piloto.py
python fpqr_estabilidad/verificar.py
python fpqr_estabilidad/figura.py
```

direccion.csv contiene el centro y la dirección de la muestra histórica, en el orden de las 1536 coordenadas. No usar para evaluar retornos en esas fechas. No publicar privado_fpqr.csv. integridad.json registra las huellas de ambas salidas. El verificador usa diferencias de medias, acumulación por índice entero de fecha y descomposición en valores singulares, en contraste con la suma por puntuaciones, las medias agrupadas y la descomposición de la matriz de Gram del cálculo principal.

En los CSV, cos mide el coseno entre pesos y angulo se expresa en grados. corr_comun mantiene la misma matriz de entradas. corr_final compara la puntuación original y la obtenida tras recomponer los titulares por día. Fuera de la prueba por fuente ambas entradas son idénticas, por lo que las dos correlaciones coinciden. F es la dirección adaptada y PC es PC1 reestimado sobre los mismos días. En fuentes.csv, cos_solo_fechas mantiene todos los medios pero restringe las fechas a las conservadas y cos_composicion compara en esas fechas antes y después de retirar el medio. La etiqueta total de temporal.csv designa las entradas comunes de ambos bloques. Los ponderadores se estiman por separado en cada bloque. 
