# PCA multicomponente y estabilidad de fPQR

[Informe](../../../../jbook/pca_fpqr.md) · [Protocolo](protocolo.md) · [Resultados](resumen.csv) · [Rotaciones](placebo.csv) · [Recuperación](umbrales.csv)

![Estabilidad y réplicas](comparacion.svg)

## Réplica en CPU

Desde M2, con el entorno, los datos privados validados por huella y las tablas de [formato](../fpqr_formato/README.md) e [incertidumbre](../fpqr_incertidumbre/README.md). Mantener iguales los directorios de los estudios anteriores. Se necesita la carpeta pca_fpqr en M2.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pca_fpqr.estudio
python -m pca_fpqr.simular
python -m pca_fpqr.verificar
python -m pca_fpqr.control_sim
python -m pca_fpqr.figura
```

Los coeficientes agregados se expresan en la base de 2024 con la mayor carga absoluta de cada eje orientada positivamente. El centro de coeficientes.csv se calcula sobre las medias diarias proyectadas sin restar previamente el centro de 2024. El centrado posterior absorbe esa constante. Las bases se reconstruyen con datasets(). Los pesos de diagnóstico utilizan todo el periodo de aplicación, por lo que no deben emplearse para pronosticar dentro de ese periodo.

En resumen.csv los mínimos de episodios y medios toman el menor de cosenos y correlaciones de fPQR. Las columnas PC de episodios, fuentes y anual corresponden al PC1 reestimado sobre las entradas de cada comparación dentro del espacio congelado. Las probabilidades son proporciones. En umbrales.csv una celda vacía indica que no se llegó al objetivo en la rejilla. Las curvas simuladas completas están separadas por representación. No se publican puntuaciones diarias ni titulares.
