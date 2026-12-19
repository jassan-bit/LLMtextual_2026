# Residualización de formato y PCA

[Informe](../../../../jbook/formato_editorial.md) · [Protocolo](protocolo.md) · [Estabilidad](exclusiones.csv) · [Eventos](eventos.csv)

![Resultados](comparacion.svg)

## Réplica en CPU

Desde M2 con las carpetas editorial, eventos y formato y el entorno de [emparejamiento](../eventos/README.md). Se necesitan los mismos insumos privados de M2, seleccion_privada.txt y la tabla anterior editorial/exclusiones.csv. Las transformaciones se reconstruyen en memoria. Los titulares, vectores individuales y la selección privada se mantienen fuera del repositorio público.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m formato.analisis
python -m formato.verificar
python -m formato.cifras
python -m formato.figura
```

El verificador usa regresión con intercepto explícito por QR, pesos por titular, SVD directa y distancias de SciPy. Comprueba los cinco ejes por su varianza, los 25 escenarios y las medias de similitud y distancia de pares y controles con tolerancia absoluta de 1e-8. Los ajustes se limitan a 2024. Los R² descriptivos de aplicación no alimentan ninguna transformación.

Las tablas variables y ejes describen el entrenamiento. dependencia y estilo distinguen días y titulares. origen mide la identificación retrospectiva de medios. cifras es una sensibilidad posterior con eje fijo.
