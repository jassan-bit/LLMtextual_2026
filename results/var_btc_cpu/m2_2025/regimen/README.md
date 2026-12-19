# Diagnóstico de volatilidad con pronósticos fijos

[Informe](../../../../jbook/regimen_volatilidad.md) · [Revisión de diez estudios](Revision_CAViaR_Qwen_Bitcoin.md) · [Contrastes](contrastes.csv) · [Atribución](atribucion.csv)

![Ganancia por régimen](regimen.svg)

## Reproducción

Usar una carpeta de trabajo privada con Python 3, pandas, NumPy y Matplotlib. Desde esa carpeta, indicar en REGIMEN la ruta absoluta de este directorio del repositorio. Los programas regeneran únicamente los agregados y la figura junto al código. No requieren acceso a modelos, optimizadores, claves, Colab o datos futuros.

- market.csv corresponde a [cierres de 2020 a 2025](https://github.com/jassan-bit/MachineLearning_202630/blob/main/data/processed/daily_2020_2025.csv).
- cierres.csv corresponde a [enero a agosto de 2026](https://github.com/jassan-bit/MachineLearning_202630/blob/main/results/current_delivery_audit/holdout/daily_target_closes.csv). Conservar CRLF entre filas. El lector normaliza el último salto.
- prev.csv es una copia de [las métricas anteriores](../exploratorio/metricas.csv) de la revisión 90e4e466967909d803485ffa544eb2989ad7e524.
- CAViaR_BTC_exploratorio_717.npz y BTC_transicion_20260901_20261218.zip son los archivos privados ya archivados. Se comprueban las huellas del NPZ y de los miembros utilizados del ZIP. Mantenerlos fuera del repositorio.

```bash
export OPENBLAS_NUM_THREADS=1
python "$REGIMEN/diagnostico.py"
python "$REGIMEN/verificar.py"
python "$REGIMEN/figura.py"
```

En regimenes, vol_media es la desviación estándar diaria media en puntos porcentuales. Las columnas dias_Q, dias_L y dias_C cuentan señales diarias distintas de cero. En contrastes, ganancia es la reducción porcentual de pérdida del candidato frente a la base. d es la pérdida de la base menos la del candidato. contraste_d y contraste_pp restan el resto al estrés en unidades de pérdida y puntos porcentuales respectivamente. pendiente_d es covarianza de d con el estado dividida por la varianza del estado. No hay ajuste de CAViaR.

En periodos, desde2020 solo cambia el inicio de la referencia de volatilidades, usando los días de mercado disponibles con 20 retornos consecutivos. En episodios cada intervalo agrupa fechas consecutivas de estrés. aporte_d da la suma de diferencias, y ganancia_sin_episodio compara los restantes días de estrés sin recalcular estados. En atribucion los grupos se conocen después del retorno y solo explican la pérdida. La composición editorial de medios_transicion cubre exclusivamente los últimos 109 días.
