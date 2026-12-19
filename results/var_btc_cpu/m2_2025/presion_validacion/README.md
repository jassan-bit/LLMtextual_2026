# Validación interna de presión direccional

[Informe](../../../../jbook/validacion_presion.md) · [Protocolo](protocolo.md) · [AUC](auc.csv) · [Horizonte](horizonte.csv) · [NewsBTC](newsbtc.csv)

![Contrastes de dirección y fuente](contrastes.svg)

Desde una copia de trabajo de M2, usar los titulares y embeddings del [piloto](../presion/README.md) y su tabla retiros.csv. Los módulos regeneran tablas. La selección privada lectura_temporal_btc.txt en la raíz de M2 contiene los 300 códigos del protocolo en orden de muestra, con SHA-256 6c9fa34eb3d59e66390bb12b7412cb399a0beb00ea023735e4e62e53ca28f93d. Sin ella, evaluar solo reproduce soporte y sensibilidad editorial. La figura puede regenerarse directamente desde las tablas públicas. El módulo muestra ejecutado por separado imprime titulares y debe usarse solo en privado.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m presion_validacion.evaluar
python -m presion_validacion.control
python -m presion_validacion.figura
```

Q representa Qwen y T representa TF-IDF. En horizonte.csv, la clase positiva de modal es expectativa y la de past es movimiento vigente o realizado. En newsbtc.csv los percentiles corresponden a retiros aleatorios. En auc.csv corresponden a diferencias pareadas. Las celdas vacías indican métricas sin ambas clases.
