# ¿Aporta información al VaR un diccionario financiero?

**Artículo de la rama textual · BTCUSDT · Validación retrospectiva de 2025**

M1-D añade la densidad de palabras de riesgo al modelo de mercado y volumen. Al 99 % redujo la pérdida cuantílica un 5,24 % frente a M1, con siete excepciones en ambos casos. Al 95 % no hubo mejora y las excepciones subieron de 19 a 25. La ventaja al 99 % es sensible a una palabra y a la composición de medios. No hay evidencia robusta de mejora.

![Cobertura y diferencias de pérdida](../results/var_btc_cpu/lexico_2025/comparacion.svg)

## Contraste emparejado

| VaR | QL M0 | QL M1 | QL M1-D | Ganancia frente a M1 | IC 95 % descriptivo |
|---|---:|---:|---:|---:|---:|
| 95 % | 0,256999 | 0,256723 | 0,256813 | −0,04 % | −3,96 a +3,85 % |
| 99 % | 0,075494 | 0,078740 | 0,074613 | +5,24 % | −2,98 a +12,12 % |

Frente a M0 las ganancias respectivas son 0,07 % y 1,17 %. Una parte de la diferencia favorable frente a M1 al 99 % corresponde al peor desempeño de este control frente a M0. En ese nivel el exceso promedio de pérdida sobre el VaR entre las excepciones bajó de 1,29 a 0,99 puntos porcentuales. Con solo siete excepciones, la precisión de los diagnósticos de cola es limitada. Los valores p asintóticos de cobertura, independencia y DQ están en metricas.csv. No rechazar al 5 % no demuestra calibración.

## Cómo se construyó D

Se reprodujo el [panel alternativo de Media Cloud](mediacloud_btc.md) con sus reglas de indexación y deduplicación, excluyendo el último día sin retorno futuro en 2025. Se exigió igualdad de los conteos diarios de los 5922 titulares respecto a [M0 y M1](m0_m1_mc.md). Se reutilizó protocol/risk_lexicon.csv, sin cambiar expresiones ni ponderar por frecuencias. Se tokeniza en minúsculas con la expresión [a-z]+. Para cada titular se cuentan las coincidencias en la unión de los términos por mil palabras. D es el promedio diario sin ponderar por longitud. D mide presencia léxica. No codifica dirección, negación ni gravedad.

Se utilizó el CAViaR SAV de los controles. M1-D añade exclusivamente D a los regresores de M1, con escala calculada en entrenamiento. Los datos del día anterior se usan para pronosticar el retorno de cierre a cierre. El entrenamiento inicial abarca 253 fechas objetivo desde el 23 de abril de 2024, con 2077 titulares. Se reestima mensualmente con ventana expansiva. Los 365 objetivos de 2025 corresponden a 3845 titulares. En cuatro días sin noticias admisibles se tomó D igual a cero como convención y se evaluó por separado la mediana histórica previa.

## Cobertura del diccionario

| Dimensión | Titulares con coincidencia | Proporción |
|---|---:|---:|
| Mercado | 1513 | 25,55 % |
| Incertidumbre | 136 | 2,30 % |
| Liquidez | 45 | 0,76 % |
| Crédito | 33 | 0,56 % |
| Regulación | 27 | 0,46 % |
| Alguna dimensión | 1698 | 28,67 % |

Las categorías se solapan. La cobertura pasó de 657 de 2077 en entrenamiento a 1041 de 3845 en evaluación. En 2025 hubo 19 días con titulares pero sin coincidencias y un día sin titulares admisibles. La correlación diaria de D con el logaritmo de uno más el conteo fue −0,088 (Pearson) y −0,027 (Spearman) en el panel completo. Una asociación lineal débil no demuestra independencia ni utilidad predictiva.

## Robustez y límites

La ganancia porcentual es 100 por uno menos la razón de pérdidas medias. Los intervalos son percentiles de 5000 remuestreos circulares emparejados de bloques de 14 días, con semilla 20261218 y pronósticos fijos. Los de 7 y 28 días también abarcan cero en ambos niveles. No incorporan la incertidumbre completa de reestimación y no son pruebas confirmatorias ajustadas por multiplicidad.

| Sensibilidad de M1-D frente al volumen equivalente | VaR 95 % | VaR 99 % |
|---|---:|---:|
| Mediana pasada en días vacíos | −0,58 % | +1,02 % |
| Control de fin de semana | −0,93 % | +12,78 % |
| Ordenamiento de cuantiles | −0,02 % | +5,23 % |
| D retrasado siete días adicionales | −2,53 % | −5,38 % |
| Sin NewsBTC | +3,97 % | −6,30 % |
| Sin Yahoo | −11,39 % | +1,54 % |
| Sin la palabra price | −3,52 % | −6,74 % |

En la exclusión de fuentes se recalcularon tanto el conteo como la densidad sobre los titulares restantes, sin rehacer la deduplicación inicial. El rezago adicional usa cero como arranque los primeros siete días. Las ganancias del 99 % por trimestre fueron +8,26 %, −2,36 %, +11,40 % y +4,32 %. Hubo tres cruces de cuantiles en M1-D y cuatro en M1. Los tres inicios del optimizador convergieron en los 288 ajustes de la ejecución principal, incluidas las variantes. La distancia máxima entre objetivos de entrenamiento de M1-D fue 0,015. No hay garantía de óptimo global.

La palabra price aportó 1268 de 1874 menciones. Tras observar esa concentración se retiró únicamente price en un diagnóstico exploratorio. Quedaron 576 titulares con señal. La pérdida al 99 % pasó a 0,084046. Esta sensibilidad no modifica la especificación principal. El resultado no permite concluir que un LLM mejorará el VaR. La pregunta para M2 es si interpretar contexto, dirección y temporalidad añade valor frente a ambos controles en fechas comunes y después en un periodo independiente.

## Reproducción

[Tablas y figura](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/lexico_2025). Ejecutar desde results/var_btc_cpu en una copia local con corpus_btc_v1.csv de acceso controlado. Usar las rutas privadas de la [auditoría de Media Cloud](mediacloud_btc.md), los cierres de Machine Learning y el diccionario del repositorio. El script genera también agregados de comprobación locales. No distribuir las cachés ni las exportaciones individuales.

```sh
export OPENBLAS_NUM_THREADS=1
python lexico_mc.py carpeta_csv previa adicional daily_2020_2025.csv ../../protocol/risk_lexicon.csv
python sensibilidad_precio.py carpeta_csv previa adicional daily_2020_2025.csv ../../protocol/risk_lexicon.csv
python figura_lexico.py
```

El control posterior escribe sin_price.csv en el directorio de ejecución. En el repositorio se incluye junto a las demás tablas de lexico_2025. La comparación es retrospectiva y se limita al diccionario existente. No se ejecutó ningún LLM.
