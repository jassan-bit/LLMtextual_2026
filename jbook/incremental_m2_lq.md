# ¿Añade Qwen información al VaR cuando TF-IDF ya está incluido?

**No se observó una mejora incremental en las 717 fechas históricas.** Al añadir Qwen, la pérdida cuantílica media aumentó un 0,065 % al 95 % y un 0,043 % al 99 %. Los intervalos incluyen cero. La evidencia tampoco demuestra que Qwen empeore sistemáticamente el pronóstico.

![Cambio al añadir Qwen con controles fijos](../results/var_btc_cpu/m2_2025/incremental/comparacion.svg)

## Diseño

Se mantuvieron mercado, volumen, diccionario, señal léxica L y el filtro temporal del [estudio previo](caviar_exploratorio.md). M2-LQ añade la señal de Qwen Q al modelo M2-L. Con persistencia fija se recupera el modelo restringido al anular los dos coeficientes de Q. La [auditoría de rango](identificacion_m2_lq.md) mostró que la variación de Q no queda completamente explicada por L y los controles. La presente comparación evalúa si esa variación ayuda a anticipar pérdidas.

Se usaron 970 fechas, 253 para la historia inicial. Los pronósticos de un día cubren del 1 de enero de 2025 al 18 de diciembre de 2026. En cada inicio mensual se minimizó la suma de pérdidas de los cuantiles del 5 % y del 1 % con historia expansiva. Se preservaron la rejilla de persistencias 0, 0,50, 0,80, 0,90 y 0,95, las restricciones conjuntas y el escalamiento con datos de entrenamiento. Los regresores del día anterior y el estado del cuantil se actualizaron diariamente. Se estimó únicamente M2-LQ en CPU. Los tres comparadores y las representaciones textuales proceden de los archivos congelados.

## Pérdida y excepciones

| Modelo | QL 95 % | Excepciones | QL 99 % | Excepciones |
|---|---:|---:|---:|---:|
| M1-D | 0,286874 | 46 | **0,094425** | 10 |
| M2-L | **0,284933** | 42 | 0,096969 | 11 |
| M2-Q | 0,286362 | 45 | 0,096350 | 10 |
| M2-LQ | 0,285118 | 44 | 0,097011 | 11 |

Una pérdida menor es preferible. La ganancia incremental es 100 por uno menos el cociente entre QL media de M2-LQ y QL media de M2-L. Se remuestrearon conjuntamente los mismos días para ambos modelos en 5.000 réplicas de bloques circulares de 14 días.

| Fechas | Días | Ganancia al 95 % e intervalo del 95 % | Ganancia al 99 % e intervalo del 95 % |
|---|---:|---:|---:|
| 2025 | 365 | −0,184 % [−0,601 a +0,166] | −0,155 % [−0,445 a +0,097] |
| Enero a agosto de 2026 | 243 | +0,034 % [−0,281 a +0,343] | +0,079 % [−0,475 a +1,473] |
| Septiembre al 18 de diciembre de 2026 | 109 | +0,025 % [−0,791 a +0,576] | −0,055 % [−0,289 a +0,208] |
| **Total** | **717** | **−0,065 % [−0,325 a +0,154]** | **−0,043 % [−0,304 a +0,389]** |

Los intervalos totales con bloques de 7 y 28 días también contienen cero. Sus límites superiores quedan por debajo de la referencia práctica del 1 % del protocolo previo. Esta extensión es exploratoria y la referencia no constituye un nuevo contraste confirmatorio. En los 124 días de estrés la ganancia puntual fue +0,205 % al 95 % y −0,321 % al 99 %. Se trata de un desglose secundario.

## Persistencia y contribución observable

Los dos modelos seleccionaron la misma persistencia en cada uno de los 24 meses. Imponer a M2-LQ la persistencia de M2-L reprodujo exactamente sus pronósticos. En las soluciones obtenidas la pendiente de Q fue prácticamente nula en 13 meses al 95 % y nueve al 99 % (tolerancia absoluta de 10⁻⁸). M2-L y M2-LQ coincidieron en 337 y 275 fechas, respectivamente, con esa tolerancia. Los coeficientes corresponden a la solución encontrada por el optimizador. No se certificó unicidad ni se realizó inferencia individual sobre pendientes.

## Calibración de M2-LQ

| Nivel | Cobertura | Kupiec p | Independencia p | Cobertura condicional p | DQ p |
|---|---:|---:|---:|---:|---:|
| 95 % | 93,86 % | 0,177 | 0,017 | 0,023 | 0,011 |
| 99 % | 98,47 % | 0,183 | 0,155 | 0,149 | 0,003 |

Al 95 % M2-LQ conservó las 42 excepciones de M2-L y agregó dos. Al 99 % ambos tuvieron las mismas 11 excepciones, lo que limita la precisión de las pruebas de cola. DQ rechaza la calibración dinámica al 5 % en ambos niveles. No hubo cruces de cuantiles. Tampoco debe darse por validado M2-L por ocupar el primer lugar al 95 %. En ese nivel su prueba de independencia obtuvo p = 0,039.

## Verificación y decisión

Los 120 programas lineales cumplieron el control de anidamiento en entrenamiento frente a M2-L y M2-Q. El error máximo al reconstruir la recursión fue inferior a 10⁻¹⁴. Una segunda implementación verificó las ganancias e intervalos para los tres tamaños de bloque y ambos cuantiles. Se reprodujeron las pérdidas, excepciones y pruebas históricas de los comparadores.

No hay fundamento en esta muestra para sustituir M2-L por M2-LQ. La conclusión se limita al valor adicional de esta señal de Qwen en el CAViaR aditivo. El diseño fue informado por análisis previos sobre estos periodos. Se preservaron el protocolo original y la reserva de 2027.

[Código reproducible](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/incremental/README.md) · [Cobertura y pérdida](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/incremental/metricas.csv) · [Contrastes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/incremental/contrastes.csv) · [Control de fechas y pendientes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/incremental/control.csv) · [Ajustes mensuales](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/incremental/ajustes_lq.csv)
