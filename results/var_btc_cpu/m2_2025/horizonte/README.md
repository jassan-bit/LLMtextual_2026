# Horizonte y presión de Bitcoin

[Informe](../../../../jbook/horizonte_presion.md) · [Protocolo](protocolo.md) · [Métricas](metricas.csv) · [Clasificación conjunta](conjunta.csv) · [Soporte](soporte.csv)

Ejecutar en una copia de M2 con los insumos de la [validación previa](../presion_validacion/README.md).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m horizonte.piloto
python -m horizonte.umbral
```

Sin lectura_temporal_btc.txt el primer módulo regenera solo ejes y soporte. La función daily devuelve ambas series en memoria. El segundo módulo requiere la lectura interna y realiza un diagnóstico posterior. Sus cortes no actualizan la serie.

Q identifica la proyección temporal de Qwen, T la de TF-IDF y modal el filtro previo. BA promedia sensibilidad y especificidad. La clase positiva es prospectiva. En conjunta.csv las filas son referencias y las columnas son predicciones. B y D son baja futura y vigente, A y U son alza futura y vigente. Todos mantienen la misma dirección Qwen en esta tabla. Los vacíos indican denominadores nulos.
