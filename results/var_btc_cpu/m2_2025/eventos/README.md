# Emparejamiento de acontecimientos entre medios

[Informe](../../../../jbook/eventos_entre_medios.md) · [Protocolo](protocolo.md) · [Contrastes](contrastes.csv) · [Origen](origen.csv) · [Estilo](estilo.csv)

![Contrastes y mayúsculas](eventos.svg)

## Réplica privada en CPU

Ejecutar desde M2 con las carpetas editorial y eventos y los insumos privados originales que comprueba editorial.estudio.read. El entorno utilizado tenía NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 y Matplotlib.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m eventos.estudio_eventos
python -m eventos.comprobar
python -m eventos.figura
```

Para la réplica completa se requiere seleccion_privada.txt en M2, con las posiciones de base cero aceptadas en el orden de pares.select, separadas por espacios y con salto LF final. La huella está en el protocolo. Sin esa selección, ejecutar solo los dos primeros módulos en una copia de trabajo para reconstruir el análisis automático y el estilo por medio. Los módulos regeneran sus CSV. El verificador usa SVD directa y distancias de SciPy para comprobar los resultados con centrado global. Los insumos individuales permanecen privados.
