# Dependencia editorial de los embeddings de Qwen

[Informe](../../../../jbook/dependencia_editorial.md) · [Protocolo](protocolo.md) · [Resumen](resumen.csv) · [Exclusiones](exclusiones.csv)

![Estabilidad ante la retirada de fuentes](estabilidad.svg)

## Reproducción en CPU

Desde la carpeta de trabajo privada M2 de las réplicas anteriores, con NumPy, SciPy, pandas y Matplotlib, colocar esta carpeta como editorial y ejecutar en orden.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python editorial/estudio.py
python editorial/verificar.py
python editorial/volumen.py
python editorial/figura.py
```

Se requieren los metadatos y matrices originales de entrenamiento y aplicación descritos en read() y las tablas de referencia de la réplica. Los datos individuales permanecen fuera de esta publicación. El verificador recalcula las 50 exclusiones con ponderación por titular y una implementación alternativa de PCA y de los efectos fijos. La sensibilidad al volumen y la reestimación de PC1 con cuotas previas son exploratorias.

Las tablas cobertura, pares y dispersion describen el soporte y la variabilidad. dependencia mide la asociación con cuotas observadas. ejes y equivalencia comparan proyecciones. volumen evalúa la dispersión con una noticia por fuente y fecha en esperanza.
