# VaR diario de BTC con Qwen y CAViaR

[Informe](../../../jbook/m2_btc.md) · [Diseños](diseno.json) · [Controles de ejecución](verificacion.json)

## Réplica

Usar Python 3.11 o posterior sin -O en una carpeta privada. Copiar aquí los scripts del directorio y diseno.json. Seguir el entorno del [piloto](../m2_preparacion/representaciones/validacion/README.md) con los módulos de results/var_btc_cpu, su carpeta gdelt y m2_preparacion/representaciones en PYTHONPATH. También se requieren results/e319/src, results/e318 y results/e317. Las dependencias financieras son [m0_m1_mc.py](../m0_m1_mc.py) y [piloto.py](../piloto.py).

Copiar desde la validación anterior base_pca.csv, factor_diario.csv y pca.json. Conservar las rutas relativas gdelt/mc_calendario_mc.csv y lexico_2025/metricas.csv del repositorio. Se requieren las 13 exportaciones de Media Cloud en CSV_DIR, el corpus local en CORPUS, el archivo daily_2020_2025.csv en MARKET, el diccionario risk_lexicon.csv en LEX y la revisión local de Qwen en Q18_TOKENIZER. Las huellas impiden cambiar silenciosamente la base, el panel y la revisión del modelo. No publicar privado.json ni test.npz.

```sh
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5 HF_HUB_OFFLINE=1
python panel_m2.py "$CSV_DIR" "$CORPUS" gdelt/mc_calendario_mc.csv
python estimar.py base "$MARKET" "$LEX"
python evaluar.py "$MARKET" base
python extraer.py
python estimar.py qwen "$MARKET" "$LEX"
python evaluar.py "$MARKET"
python verificar_m2.py "$MARKET"
python figura_m2.py
```

Solo extraer.py carga pesos. Las dos ramas de estimación se pueden ejecutar por separado. El archivo ejecucion.json identifica el archivo privado de vectores de esta ejecución. El tiempo excluye la carga de pesos y los ajustes econométricos.

## Archivos de la réplica

Los archivos factor_2025.csv, pronosticos.csv y perdidas.csv se generan localmente y se excluyen de la publicación pública.

- factor_2025.csv usa target_utc como fecha del retorno. day_utc identifica el día del texto. No desplazar de nuevo. S es la proporción de NewsBTC, D es la densidad del diccionario por mil palabras, Q es la proyección y Q_std usa la escala fija anterior.
- pronosticos.csv contiene cuantiles inferiores de retornos logarítmicos en puntos porcentuales. Para VaR expresado como pérdida cambiar el signo. Los sufijos 0.05 y 0.01 indican las colas inferiores correspondientes a 95 % y 99 %. perdidas.csv conserva el mismo orden.
- metricas.csv contiene los resultados originales. p_UC corresponde a Kupiec, p_ind y p_CC a independencia y cobertura condicional de Christoffersen, p_DQ a Dynamic Quantile con cuatro rezagos y el pronóstico. p_binomial es bilateral exacta bajo independencia. exceso_medio mide la distancia media desde el cuantil en las excepciones. Cada cruce se cuenta una vez por modelo y se muestra en ambas filas.
- comparaciones.csv usa diferencias control menos ampliado. El porcentaje es 100 por uno menos el cociente entre la pérdida media ampliada y la del control. Valores positivos favorecen al ampliado. Los intervalos se calculan sobre ese porcentaje. ordenadas.csv y ganancia_ordenada_pct muestran la sensibilidad al ordenar los dos cuantiles dentro de cada fecha.
- periodos.csv separa trimestres y el subconjunto de días con noticias. ajustes.csv registra los inicios que convergieron y la dispersión de sus objetivos. Las soluciones son numéricas y no hay garantía de óptimo global.
