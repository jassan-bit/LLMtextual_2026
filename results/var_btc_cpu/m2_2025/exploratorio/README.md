# Comparación exploratoria del VaR de Bitcoin

[Informe](../../../../jbook/caviar_exploratorio.md) · [Resultados](metricas.csv) · [Contrastes](contrastes.csv) · [Diagnósticos](subgrupos.csv) · [Protocolo](../protocolo_2027/README.md)

![Ganancias de Qwen frente a TF-IDF](ganancias.svg)

## Reproducción en CPU

Desde una copia de trabajo privada de M2 con los datos de [transición](../operativo/README.md) y la versión base 157b049d37b84e7c2d44c3225e5e65b40b254f3e. Usar el piloto.py de results/var_btc_cpu para las pruebas. MARKET debe apuntar al archivo diario de 2020 a 2025. La estimación requiere cierres.csv, privado_transicion/control.csv y privado_transicion/predictores.csv. La evaluación por fuente usa privado.json, titulos26.json y privado_transicion/textos.json. El control histórico requiere privado_vd608.csv y novedad_balance/metricas.csv. Las versiones de las bibliotecas están en ejecucion.json. No se invoca Qwen.

```bash
set -e
umask 077
export PYTHONPATH="$PWD:$PWD/..:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m exploratorio.estimar "$MARKET"
python -m exploratorio.evaluar "$MARKET"
python -m exploratorio.verificar "$MARKET"
python -m exploratorio.figura
```

El primer módulo regenera un NPZ privado de matrices con 717 filas diarias desde el 1 de enero de 2025 inclusive. Columnas q05 y q01. La versión archivada tiene SHA-256 9c16485c8ab816d91d1a11e65a1a09540dd513b00f9a3596ce6fc55a8c0a2ddc. Solo se publican agregados y código.

En metricas, alfa es la probabilidad de cola, cobertura equivale a uno menos la frecuencia de excepciones y n11 cuenta pares consecutivos de excepciones. Los p-valores de UC, IND, CC y DQ son asintóticos. Se omiten pruebas sin filas de transición o sin rango suficiente. Los ceros de celdas individuales se tratan mediante límites de verosimilitud. Interpretar con cautela las celdas escasas. En contrastes, una ganancia positiva favorece al candidato. Los intervalos se calculan en cada tramo cronológico. Las cuotas de fuente y trimestres solo tienen descripción puntual. Los dos contrastes adicionales de M2-Q con M0 y M1 son descriptivos. En perfil se conservan los objetivos de toda la rejilla, y ajustes registra la selección mensual y los días con recorte.
