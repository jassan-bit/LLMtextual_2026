# ¿Se conserva la señal de Qwen cuando falta un medio?

Ninguna de las diez variantes superó las cinco exclusiones. El peso igual por medio redujo la asociación lineal entre la composición editorial y los vectores diarios. Al retirar Yahoo la señal cambió de forma marcada incluso con ese ajuste. Conviene mantener suspendida la incorporación de fPQR al modelo de riesgo.

## Diseño temporal

Se reutilizaron 9.908 embeddings normalizados de 1.536 dimensiones. Las fechas corresponden al día objetivo, con noticias del día UTC anterior. Los 2.077 titulares de 250 días activos de 2024 permitieron estimar y congelar las transformaciones y PC1. NewsBTC aportó 1.498, Yahoo 567 y Bitcoin.com apenas 12 en diez días. Esta última media tiene poco respaldo empírico.

La aplicación cubre 364 días activos de 2025 con 3.845 titulares y 242 de enero a agosto de 2026 con 3.986. Ambos periodos ya se habían explorado. Este diagnóstico reutiliza los vectores existentes sin consultar retornos ni estimar VaR.

Para cada periodo se retiró un medio a la vez, se recalcularon las medias y cuotas y se conservó el eje aprendido. Solo cuentan para el criterio principal las fechas que tenían ese medio y conservan otro. En 2025 hubo 288 días comparables por exclusión de NewsBTC o Yahoo. Sin NewsBTC se perdieron 76 días. Bitcoin.com estuvo ausente. En 2026 quedaron 156, 199 y 239 días afectados al retirar respectivamente Bitcoin.com, NewsBTC y Yahoo, con pérdidas de 2, 1 y 0 días.

El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/editorial/protocolo.md) exige simultáneamente 0,80 en el coseno global de las matrices diarias centradas respecto al entrenamiento, la correlación de Pearson de las señales y la concordancia de Lin, sensible también a cambios de escala y nivel. Es un criterio operativo exploratorio. Los cinco escenarios comparten observaciones.

![Menor valor de las tres medidas en cada exclusión](../results/var_btc_cpu/m2_2025/editorial/estabilidad.svg)

## Qué cambia al corregir antes de PCA

El centrado resta a cada titular la media de entrenamiento de su medio. Una regresión con solo indicadores de fuente da el mismo residuo. Para distinguir la segunda alternativa se estimaron diferencias entre medios dentro de cada día mediante efectos fijos de fecha, con Yahoo como referencia. Se descontó únicamente el efecto de fuente. La equiponderación promedia primero dentro de cada medio y luego entre los presentes. Cada variante previa aprende PC1 con igual peso por día, sin normalizar nuevamente los residuos.

Los porcentajes indican la parte de variación asociada linealmente con las cuotas observadas de NewsBTC y Bitcoin.com, con intercepto, sobre los 606 días activos. Para el vector se suman las sumas de cuadrados de las coordenadas. Son diagnósticos descriptivos del periodo de aplicación. Las correcciones posteriores conservan el vector original.

| Método | R² señal | R² vector | Mínimo Lin | Superadas |
|---|---:|---:|---:|---:|
| Media original | 28,85 % | 14,51 % | 0,078 | 0/5 |
| Después de PC1, cuota NewsBTC | 13,34 % | 14,51 % | 0,244 | 0/5 |
| Después de PC1, dos cuotas | 0,27 % | 14,51 % | 0,130 | 0/5 |
| Centrado por medio | 2,23 % | 14,46 % | 0,153 | 1/5 |
| Residualización con efectos de fecha | 2,29 % | 15,37 % | 0,140 | 1/5 |
| Peso igual por medio | 2,52 % | 3,36 % | 0,048 | 0/5 |
| Centrado y peso igual | 0,97 % | 7,06 % | 0,082 | 2/5 |
| Residualización y peso igual | 0,94 % | 7,52 % | 0,082 | 2/5 |
| Antes de PCA, cuota NewsBTC | 11,49 % | 8,19 % | 0,215 | 1/5 |
| Antes de PCA, dos cuotas | 0,08 % | 20,78 % | 0,114 | 1/5 |

Con eje fijo y los mismos regresores, proyectar y retirar la parte lineal explicada por las cuotas conmutan por asociatividad del producto matricial. La diferencia máxima fue inferior a 5 × 10⁻¹⁶. Como sensibilidad adicional se volvió a estimar el eje sobre las coordenadas corregidas en entrenamiento. Las correlaciones con la corrección posterior fueron 0,9972 y 0,9969 con una y dos cuotas. Cambiar el orden por sí solo aporta poco. El R² agregado puede ocultar inestabilidad temporal. Con dos cuotas previas, el R² vectorial en 2026 alcanzó el 33,25 %.

## Por qué importa Yahoo

Las dos combinaciones superaron únicamente las retiradas de NewsBTC. Al retirar Yahoo después de centrar por medio, la concordancia fue de 0,267 en 2025 y 0,153 en 2026. En fechas compartidas la correlación de las medias diarias de PC1 original de Yahoo y NewsBTC fue 0,055 y −0,085.

Como diagnóstico adicional se calculó la desviación estándar al elegir uniformemente un día compartido y luego un titular por medio dentro del día. Se usaron los momentos exactos de esa distribución. La varianza es la media de los segundos momentos diarios menos el cuadrado de la media de las medias diarias.

| Periodo | Días compartidos | Titulares diarios NewsBTC / Yahoo | Razón de desviaciones Yahoo / NewsBTC | Con un titular por medio |
|---|---:|---:|---:|---:|
| 2025 | 288 | 7,52 / 4,17 | 7,84 | 4,47 |
| Enero a agosto de 2026 | 199 | 6,91 / 7,00 | 3,39 | 3,65 |

Dar el mismo peso a cada medio conserva diferencias importantes de dispersión. Retirar un medio también elimina las noticias que solo él cubre. Para separar estilo y selección temática conviene contrastar titulares de distintos medios sobre el mismo acontecimiento y ventana UTC, conservando controles de eventos diferentes. Estos resultados aún no permiten atribuir la diferencia a estilo editorial ni medir utilidad predictiva.

[Tablas y código de reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/editorial/) · [Resultados por exclusión](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/editorial/exclusiones.csv) · [Control de volumen](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/editorial/volumen.csv)
