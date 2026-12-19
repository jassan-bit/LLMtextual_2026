# Piloto de abstención temporal

[Informe](../../../../jbook/abstencion_temporal.md) · [Protocolo](protocolo.md) · [Métricas](metricas.csv) · [Alertas bajistas](conjunta.csv) · [Cobertura](diario.csv)

Desde una copia de M2 con las dependencias y los insumos del [piloto de horizonte](../horizonte/README.md), ejecutar en CPU.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m abstencion.piloto
python -m abstencion.verificar
```

La proyección se reconstruye en memoria sin escribir en el piloto previo. Sin la lectura privada solo se generan bandas y diario. La verificación requiere esa lectura. Las tablas son agregadas.

Q0 es el eje Qwen original. Q10, Q25 y Q40 indican percentiles de la distancia absoluta al corte. Q_T y Q_modal retienen solo el acuerdo de signo con TF-IDF o el filtro modal. En metricas.csv, omitidas incluye FN decididos y abstenciones sobre expectativas. La exactitud selectiva considera decisiones emitidas y la total divide aciertos por todos los casos claros. La precisión queda vacía si no hubo alertas. En ambiguos.csv, M identifica mezcla y X dirección insuficiente. En contrastes.csv, prob_cola_azar usa la distribución hipergeométrica condicionada al número de alertas retenidas, sin ajuste por dependencia temporal.
