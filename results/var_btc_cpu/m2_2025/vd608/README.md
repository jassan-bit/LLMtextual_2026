# Serie histórica del control VD

[Informe](../../../../jbook/vd608.md) · [Especificación conjunta](../conjunto/README.md) · [Diccionario y controles](../controles/README.md)

Trabajar en la carpeta privada de M2 con esta subcarpeta vd608. Conservar sus módulos y la carpeta conjunta en PYTHONPATH. Se requiere el mismo entorno CPU de la evaluación original. MARKET identifica las cotizaciones diarias de la réplica y LEX el archivo risk_lexicon.csv. Los archivos privado.json, titulos26.json, privado_panel26.csv, factor_2025.csv, privado_controles.npz, controles/metricas.csv y gdelt/mc_calendario_mc.csv provienen de las fases anteriores. Las huellas fijan la versión exacta de los insumos. Los módulos originales de VaR deben estar disponibles en PYTHONPATH.

```sh
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
export PYTHONPATH="$PWD:$PWD/conjunto:$PYTHONPATH"
python vd608/reconstruir.py "$MARKET" "$LEX"
python vd608/episodios.py
python vd608/verificar.py
python vd608/figura.py
```

Ejecutar sin -O. El archivo local privado_vd608.csv contiene el calendario UTC, variables de control, retornos, cuantiles inferiores, indicadores de excepción, exceso y puntuaciones cuantílicas. Las puntuaciones son alfa menos el indicador de excepción, sin ponderación por severidad. No publicar el archivo diario. integridad.json permite identificar la ejecución. Los CSV públicos tienen solo datos agregados. En la columna cola, 05 significa 5 % y 01 significa 1 %. La tabla concentracion.csv agrupa por meses de comienzo y cierre. Se informa el mayor exceso acumulado de un episodio de cada grupo.

Los coeficientes se estiman de nuevo exclusivamente para VD. No se usan pesos de Qwen ni se entrena PQR. El cálculo de episodios se hace sobre las fechas objetivo. Las tablas anuales reinician la agrupación al cambiar de año, mientras que el total recorre los 608 días sin reinicios.
