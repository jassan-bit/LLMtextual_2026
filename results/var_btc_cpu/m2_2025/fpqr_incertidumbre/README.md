# Incertidumbre de la dirección fPQR al 95 %

[Informe](../../../../jbook/incertidumbre_fpqr.md) · [Protocolo](protocolo.md) · [Bootstrap](bootstrap.csv) · [Placebo](placebo.csv) · [Simulación](simulacion.csv) · [Umbrales](umbrales.csv)

![Incertidumbre y simulación](incertidumbre.svg)

Desde M2, con el entorno, insumos privados y tablas del [piloto de formato](../fpqr_formato/README.md).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m fpqr_incertidumbre.estudio
python -m fpqr_incertidumbre.verificar
python -m fpqr_incertidumbre.figura
```

El cálculo principal usa QR para conservar los productos internos. El segundo cálculo comprueba las cuatro distribuciones resumidas por representación con contrastes de medias en coordenadas originales, los recuentos de cola con índices de excepción rotados, la cola del máximo y las dos tasas simuladas de las 450 combinaciones mediante matrices de Gram. Tolerancia absoluta 1e-9. Las frecuencias son proporciones. Las celdas vacías de umbrales corresponden a objetivos no alcanzados. Los archivos públicos no incluyen textos ni señales individuales.
