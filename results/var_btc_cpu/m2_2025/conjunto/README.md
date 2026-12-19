# CAViaR conjunto con y sin el factor residual de Qwen

[Informe](../../../../jbook/caviar_conjunto.md) · [Diseño de enero a agosto de 2026](protocolo.md) · [Punto de partida](../README.md)

## Entradas y alcance

Trabajar en la carpeta privada de la réplica de M2 con las rutas de dependencias del artículo, sus módulos y el directorio actual en PYTHONPATH. Conservar esta subcarpeta como conjunto. Usar Python 3.11 o posterior sin -O. Se necesitan los datos y huellas de la réplica previa, en particular privado.json, factor_diario.csv, factor_2025.csv, pca.json, base_pca.csv, fijo.py, gdelt/mc_calendario_mc.csv y el mercado hasta 2025. No cambiar terminaciones LF de los scripts con huella.

1. MARKET apunta al archivo daily_2020_2025.csv previo. CSV_DIR contiene las 13 exportaciones de 2023 a 2025. CORPUS apunta al CSV privado de la auditoría temporal. Q18_TOKENIZER identifica la revisión local de Qwen.
2. Guardar la [serie de cierres de la auditoría](https://github.com/jassan-bit/MachineLearning_202630/blob/main/results/current_delivery_audit/holdout/daily_target_closes.csv) como cierres.csv, conservando CRLF entre filas y un LF final. El hash esperado está en evaluar26.py. Se usa la columna BTCUSDT de los 243 días completos, incluido el 31 de agosto. [Procedencia](https://github.com/jassan-bit/MachineLearning_202630/blob/main/results/current_delivery_audit/holdout/sources.csv) y [control de tiempos](https://github.com/jassan-bit/MachineLearning_202630/blob/main/results/current_delivery_audit/holdout/quality.csv).
3. En [Media Cloud](https://search.mediacloud.org/search) mantener la consulta Bitcoin OR BTC OR XBT y las diez fuentes de la [auditoría anterior](../../../../jbook/mediacloud_btc.md). Guardar el recuento del 1 de enero al 30 de agosto de 2026 como counts26.csv y las cinco exportaciones de URL en mc26/01.csv a mc26/05.csv. Los periodos son enero–febrero, marzo, abril, mayo–junio y julio–30 de agosto. El 31 de diciembre de 2025 proviene de la última exportación anterior. Véanse insumos.csv y la [referencia de la plataforma](https://doi.org/10.1609/icwsm.v20i1.42778). La réplica exacta depende de las versiones archivadas, pues el portal puede actualizar los metadatos.

## Orden de ejecución

```sh
set -e
umask 077
export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
export PYTHONPATH="$PWD:$PYTHONPATH"
python conjunto/pruebas.py
python conjunto/conjunto.py "$MARKET"
python conjunto/controles.py "$MARKET" 2025
python conjunto/seleccion26.py "$CSV_DIR" "$CORPUS"
python conjunto/extraer26.py
python conjunto/evaluar26.py "$MARKET"
python conjunto/controles.py "$MARKET" 2026
python conjunto/influencia.py
python conjunto/grafica.py
```

Solo extraer26.py carga Qwen. Tras la primera ejecución, conservar test26.npz y ejecucion26.json vinculados. Se pueden repetir las estimaciones sin volver a cargar pesos. No publicar textos, identificadores, vectores individuales o series diarias privadas.

## Lectura de los resultados

Los prefijos r25 y r26 separan desarrollo y contraste posterior. El límite principal de 2026 es 0,95. La rejilla está definida en conjunto.py. El ajuste elige un valor común a ambos cuantiles para cada modelo y mes. No hay una estimación continua de persistencia. La sensibilidad fija impone además el mismo valor a ambos modelos.

- metricas incluye pérdida media QL, excepciones, valores p de Kupiec, independencia, cobertura condicional y DQ, exceso en puntos porcentuales y cruces. cruces_brutos compara sin tolerancia y cruces usa 10⁻⁸. La brecha es el cuantil del 5 % menos el del 1 %.
- cobertura incluye frecuencia de cobertura y prueba binomial bilateral bajo independencia. cobertura26.csv es otra tabla con los recuentos mensuales de titulares.
- ganancias usa 100 por uno menos el cociente entre QL de M2R y QL de M1. Los intervalos son percentiles de 5000 remuestreos emparejados de bloques circulares con semilla 20261218.
- ajustes muestra persistencia, objetivo, coeficientes de retorno absoluto y pendientes del residual en sus unidades antes del recorte. perfil contiene las pérdidas internas para cada persistencia. fija conserva la comparación sin selección mensual de persistencia. trimestres divide por fecha objetivo. El tercer trimestre de 2026 comprende julio y agosto.
