# Archivo de tamaño fijo y evaluación retrospectiva de VaR

[Informe](../../../../jbook/novedad_balance.md) · [Protocolo](protocolo.md) · [Señales](senal.csv) · [Métricas](metricas.csv) · [Comparaciones](contrastes.csv)

![Diferencias de pérdida](contraste.svg)

Desde M2 con el entorno y los datos privados del [piloto de novedad](../novedad/README.md), el módulo conjunto/conjunto.py, sus dependencias originales, gdelt/mc_calendario_mc.csv y privado_panel26.csv. Incluir en PYTHONPATH M2, el directorio que contiene m0_m1_mc.py y piloto.py de la rama financiera y la carpeta conjunto. El código comprueba las huellas de los insumos. Usar Python sin optimizaciones que desactiven los controles.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m novedad_balance.archivo
python -m novedad_balance.evaluar "$RUTA/daily_2020_2025.csv" "$RUTA/risk_lexicon.csv"
python -m novedad_balance.figura
```

La columna archivo usa base para todo el historial, diez para diez observaciones de cualquier medio, dos para diez de NewsBTC y Yahoo sin cuotas, 5 y 9 para la cuota por cada uno de estos dos medios. En retiros.csv las fuentes 0, 1 y 2 son Bitcoin.com, NewsBTC y Yahoo. En todos los casos se retira el medio del día actual manteniendo la misma historia. Los conteos solo incluyen días afectados con otra fuente activa. En contrastes.csv las mejoras e intervalos se expresan en porcentaje. Las demás asociaciones y valores p son proporciones. Los títulos y pronósticos individuales quedan fuera del repositorio público.
