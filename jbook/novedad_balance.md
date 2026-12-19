# ¿Aporta la novedad de Qwen información adicional al VaR de Bitcoin?

**Resultado exploratorio.** Al añadir Qwen al modelo con TF-IDF, la pérdida cuantílica aumentó un 0,63 % al 95 % y un 1,79 % al 99 % en 608 días. Ambos intervalos de la diferencia incluyen cero. El efecto cambia de signo entre periodos. La evidencia disponible no respalda incorporar esta señal al modelo operativo.

![Contraste entre M2-QT y M2-T](../results/var_btc_cpu/m2_2025/novedad_balance/contraste.svg)

## Control del tamaño y la composición del archivo

Se conservó el horizonte de 30 días anteriores del [piloto](piloto_novedad.md). Cada titular se compara únicamente con días anteriores a su publicación. Los 2.077 titulares del bloque inicial sirvieron para ajustar las iniciales de Qwen, centrar sus vectores y fijar el vocabulario e IDF. Se conservaron los tres medios en los titulares del día. Bitcoin.com quedó fuera del historial balanceado porque no tenía continuidad en 2025. NewsBTC y Yahoo tuvieron al menos nueve antecedentes cada uno en las ventanas completas. La disponibilidad histórica ya era conocida al [fijar las cuotas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_balance/protocolo.md).

Se calcularon todas las probabilidades de forma exacta, sin seleccionar un subconjunto aleatorio. Para un titular, ordenar de menor a mayor las similitudes de sus antecedentes. Si hasta la posición r hay a y b candidatos de los dos medios y hay A y B en total, la probabilidad de que el máximo de una selección de k titulares por medio no supere esa posición es

$$
F(r)=\frac{\binom{a}{k}\binom{b}{k}}{\binom{A}{k}\binom{B}{k}}.
$$

Se suman las similitudes multiplicadas por los incrementos de F y se resta el resultado de uno. Los empates aportan la misma similitud. La esperanza se comprobó por enumeración exhaustiva en ejemplos pequeños con empates. Se eligió k = 5 como análisis principal y k = 9 como sensibilidad textual. Esta normalización fija el número de oportunidades de encontrar un vecino cercano, aunque el conjunto de candidatos sigue cambiando con el tiempo.

| Archivo de comparación | Correlación Qwen con logaritmo del tamaño original más uno | R² Qwen con cuotas del día | Pearson Qwen y TF-IDF | Variación residual de Qwen |
|---|---:|---:|---:|---:|
| Completo | −0,440 | 38,96 % | 0,562 | 53,30 % |
| Diez sin cuotas entre todos | −0,135 | 37,73 % | 0,466 | 56,47 % |
| Diez sin cuotas entre dos medios | −0,014 | 18,50 % | 0,431 | 70,60 % |
| Cinco por medio | −0,116 | 25,18 % | 0,454 | 66,51 % |
| Nueve por medio | −0,127 | 24,96 % | 0,497 | 64,62 % |

Las 606 fechas activas aportan 7.831 titulares. La variación residual se calcula tras descontar linealmente cuotas del día, logaritmos de uno más los volúmenes actual e histórico, TF-IDF y el diccionario D. Es una medida descriptiva que también puede contener ruido. El piloto anterior incluía además una variable de repetición. Aquí se usa el mismo conjunto de controles para todas las filas.

**La dependencia editorial persiste.** Con cinco antecedentes por medio, el R² con cuotas fue 0,03 % en 2025 y 45,70 % entre enero y agosto de 2026. En este segundo periodo el archivo completo daba 40,03 %. Los pesos iguales redujeron la asociación agregada, pero rindieron peor en este indicador que restringir el universo a dos medios sin cuotas. Al retirar de la media actual Bitcoin.com, NewsBTC o Yahoo en días afectados y conservar el archivo fijo, la concordancia de Lin de Qwen fue 0,855, 0,524 y 0,854, respectivamente. La correlación Qwen y TF-IDF varió de 0,150 en 2025 a 0,607 en 2026. Por ello la evaluación se interpreta como diagnóstico retrospectivo.

## Comparación econométrica

El motor conjunto de CAViaR se reutilizó sin modificarlo. Se estimaron los dos cuantiles de forma conjunta con persistencia compartida entre 0 y 0,95 en la misma rejilla de cinco valores, restricciones de orden y logaritmo del volumen como primera covariable cuando procede. M0 usa una columna constante que se absorbe en el intercepto, sin señal adicional. Para los modelos con novedad se centró cada media diaria respecto a las 221 fechas activas de calibración con archivo completo. Las primeras 30 fechas sin historia completa y las fechas sin noticias recibieron el valor centrado neutro. La transformación dentro de 2024 utiliza el bloque de calibración completo. Los pronósticos evaluados empiezan después de ese bloque.

Se realizaron 120 ajustes mensuales con ventana expansiva y actualización diaria, desde enero de 2025 hasta agosto de 2026. Se reprodujeron los 608 pronósticos de referencia M1-D en ambos cuantiles sin diferencia numérica. El error máximo de la comprobación recursiva fue inferior a 0,00000000000002. No hubo cruces. La pérdida se calculó contra retornos logarítmicos diarios en porcentaje. Menor pérdida es mejor.

| Modelo | Variables | Pérdida 95 % | Excepciones | Pérdida 99 % | Excepciones |
|---|---|---:|---:|---:|---:|
| M0 | Mercado | 0,263018 | 23 | 0,085065 | 7 |
| M1 | Mercado y volumen | **0,261671** | 31 | 0,085853 | 8 |
| M1-D | M1 y diccionario | 0,262956 | 35 | **0,083531** | 8 |
| M2-T | M1-D y TF-IDF | 0,266157 | 37 | 0,087956 | 9 |
| M2-Q | M1-D y Qwen | 0,262609 | 37 | 0,085688 | 8 |
| M2-QT | M1-D y ambas novedades | 0,267827 | 37 | 0,089530 | 8 |

## Aporte incremental de Qwen

La mejora se define como cien veces uno menos el cociente de pérdidas medias entre M2-QT y M2-T. Los valores positivos favorecen a Qwen. Se usaron 5.000 remuestreos pareados por bloques circulares de 14 días. Los intervalos son descriptivos del 95 % y no incluyen el rediseño de la señal ni una nueva estimación del modelo en cada réplica.

| Periodo | Días | Mejora al 95 % e intervalo | Mejora al 99 % e intervalo |
|---|---:|---:|---:|
| 2025 | 365 | −1,25 % [−3,16, 0,57] | −5,71 % [−11,38, −1,43] |
| Enero–agosto de 2026 | 243 | +0,25 % [−1,03, 1,37] | +2,40 % [0,87, 4,81] |
| Total | 608 | −0,63 % [−1,94, 0,51] | −1,79 % [−5,65, 0,73] |

Los intervalos totales también incluyen cero con bloques de 7 y 28 días. M2-Q mejora un 1,33 % frente a M2-T al 95 %, pero solo un 0,13 % frente a M1-D, con intervalo de −1,16 % a +1,43 %. Sustituir una representación y añadirla a otra son preguntas diferentes.

La prueba dinámica DQ con cuatro rezagos de excepciones da valores p de 0,00105 para M2-T y 0,00041 para M2-QT al 95 %. Aunque ambos tienen 37 excepciones, hay indicios de mala calibración condicional. Al 99 % M2-QT registra ocho excepciones y un valor p de 0,0344. La escasez de excepciones limita la interpretación de las pruebas asintóticas. Las tablas incluyen cobertura incondicional, independencia, cobertura condicional y exceso medio.

## Conclusión para la rama textual

La señal conserva variación distinta de la medida léxica, pero la comparación primaria no muestra una reducción consistente de pérdida. El cambio de signo al 99 % coincide con un cambio de cobertura editorial y pocos eventos extremos. No se puede asignar causalidad al medio ni atribuir una mejora estable a Qwen. Conviene conservar estos resultados como evidencia exploratoria, evitar optimizar sobre los mismos años y reservar un periodo posterior para cualquier confirmación.

[Tablas y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/novedad_balance/) · [Señales](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_balance/senal.csv) · [Pruebas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_balance/metricas.csv) · [Intervalos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_balance/contrastes.csv) · [Trimestres](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_balance/trimestres.csv)
