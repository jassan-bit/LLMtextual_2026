# Calibración en muestras pequeñas y diagnóstico de excesos de Bitcoin

**Dos comprobaciones con pronósticos archivados · 19 de diciembre de 2026**

La concentración de excepciones al 99 % de 2026 merece atención, pero la aproximación asintótica exagera la evidencia que se puede atribuir a los indicadores. En la base asimétrica, el contraste de cuatro rezagos sin cuantil da p = 0,02735. Ajustado por los dos niveles de esa base en 2026 da 0,05470. El valor p finito del DQ completo no queda identificado por los pronósticos archivados. Los excesos de 2025 tampoco ofrecen una base sólida para afirmar que una extrapolación con Pareto generalizada sería estable.

[Tablas, código y versiones](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/muestra_evt) · [Revisión bibliográfica](revision_calibracion_evt.md) · [Cota anterior](auditoria_limite.md) · [Experimento residual](residual_pool.md)

## Alcance

Se usaron los 717 pronósticos existentes. El modelo principal es AS_M2-L, la base asimétrica con TF-IDF de las correcciones. Se incluyen M0 de mercado y M2-L simétrico con controles léxicos. Se reiniciaron los rezagos en cada año, igual que en la auditoría previa. La evaluación de calibración cubre 365 días de 2025 y 352 días hasta el 18 de diciembre de 2026. El estudio de magnitudes extremas usa solo 2025. Se mantuvieron congelados CAViaR, los correctores y los LLM. No se estimó una GPD, no se usó Colab y se preservó 2027.

## 1. Distribución finita de los contrastes

Sea I el indicador de retorno inferior al cuantil pronosticado y α la probabilidad de cola. Bajo calibración condicional correcta, continuidad en el cuantil y una información que incluye los indicadores pasados, la probabilidad condicional de I = 1 es α. Por la regla de la cadena, la secuencia de indicadores tiene ley Bernoulli independiente con ese parámetro. Esta es una hipótesis nula de calibración de los pronósticos emitidos, sin modelar por separado la incertidumbre de su estimación.

Se generaron 100.000 secuencias por combinación de longitud y nivel, 400.000 en total. Se reconstruyeron los rezagos dentro de cada secuencia. Para DQ4 se proyectó I−α de las fechas 5 a n sobre la constante y los cuatro indicadores rezagados. El estadístico es la suma de cuadrados de esa proyección dividida por α(1−α). Centrar los rezagos no cambia el espacio porque se incluye constante. Para secuencias degeneradas se usó la pseudoinversa, sin descartar las simulaciones sin eventos. El valor p de Monte Carlo cuenta empates en la cola superior y aplica (1 + conteo)/(1 + réplicas).

| Periodo | Nivel | Percentil 95 de DQ4 | Rechazo usando χ² con 5 grados | Rango menor que 5 |
|---|---:|---:|---:|---:|
| 2025 | 95 % | 11,72 | 5,88 % | 0,00 % |
| 2025 | 99 % | 23,44 | 12,98 % | 2,72 % |
| 2026 | 95 % | 11,75 | 5,93 % | 0,00 % |
| 2026 | 99 % | 23,41 | 12,64 % | 3,18 % |

![Frecuencia de rechazo bajo la nula](../results/var_btc_cpu/m2_2025/muestra_evt/tamano.svg)

La distorsión es particularmente grande al 99 %. El 12,64 % corresponde a DQ4 usando siempre el corte de cinco grados de libertad. Para el DQ completo, incluso el estadístico reducido por sí solo supera el corte de seis grados de libertad de 12,592 en 12,37 % de las réplicas de 352 días al 99 %. Esto proporciona una cota inferior de la frecuencia de rechazo con ese corte fijo y la convención de proyección indicada.

### Resultados sobre pronósticos reales

| Base | Periodo | Excepciones al 99 % | p binomial | p MC de DQ4 | p de pares cercanos dado el conteo |
|---|---|---:|---:|---:|---:|
| AS_M2-L | 2025 | 6 | 0,1874 | 0,2515 | 1,0000 |
| AS_M2-L | 2026 | 6 | 0,1731 | 0,0273 | 0,0339 |
| M0 | 2025 | 4 | 0,7886 | 0,7954 | 1,0000 |
| M0 | 2026 | 5 | 0,4104 | 0,0695 | 0,2092 |
| M2-L | 2025 | 5 | 0,4224 | 0,4555 | 1,0000 |
| M2-L | 2026 | 6 | 0,1731 | 0,0273 | 0,0339 |

Al 95 %, los valores p de DQ4 de AS_M2-L fueron 0,6931 y 0,3407. M2-L simétrico da 0,0091 en 2026. El CSV incluye también la razón de verosimilitudes de independencia de primer orden, cuya referencia simulada usa la nula completa con probabilidad α fijada. Para contrastar agrupamiento al margen de la tasa, se sortearon posiciones sin reemplazo preservando el número de excepciones. Se contó cada par separado por uno a cuatro días. El resultado de 2026 para AS_M2-L concuerda con el cálculo combinatorio previo de 0,03421. Las pruebas comparten eventos y no constituyen réplicas independientes.

Para AS_M2-L al 99 % en 2026 el intervalo binomial del 95 % sobre la probabilidad de cola simulada de DQ4 es [0,02634, 0,02837]. Cuantifica error de simulación. No mide incertidumbre predictiva. Como sensibilidad a la multiplicidad, Holm da 0,05470 al agrupar los dos niveles de AS_M2-L de 2026 y 0,30085 al agrupar las doce pruebas DQ4. Ambos agrupamientos son exploratorios. No corrigen toda la selección histórica.

## 2. Qué inferencia admite el DQ completo

El DQ completo añade el cuantil pronosticado a los instrumentos del reducido. En cada trayectoria la proyección en el espacio ampliado tiene norma al menos igual a la anterior. Por tanto, para cualquier umbral t,

$$
P_0(DQ_{completo} \ge t) \ge P_0(DQ_4 \ge t).
$$

Esta desigualdad permite estimar una **cota inferior del valor p** en el estadístico completo observado, incluso cuando no se conoce la ley conjunta de cuantiles e indicadores. No permite sustituir el valor p completo por el reducido.

| Base al 99 %, 2026 | DQ completo | p asintótico completo | Cota inferior estimada del p completo | IC 95 % de la cota por simulación |
|---|---:|---:|---:|---:|
| AS_M2-L | 29,471 | 0,000050 | 0,02696 | [0,02596, 0,02797] |
| M0 | 19,859 | 0,002934 | 0,05615 | [0,05472, 0,05758] |
| M2-L | 31,515 | 0,000020 | 0,02542 | [0,02444, 0,02640] |

Para M0, incluso el extremo inferior de la incertidumbre Monte Carlo de esta cota supera 0,05. Para AS_M2-L y M2-L la cota no decide de qué lado de 0,05 cae el valor p completo.

**Por qué no basta con fijar la columna de cuantiles.** Un cuantil de hoy puede depender de pérdidas de ayer. Condicionar a toda la trayectoria de cuantiles puede revelar información sobre indicadores pasados. Para mostrar la dependencia del estadístico respecto de los instrumentos, se compararon las mismas secuencias sintéticas con dos columnas predecibles hipotéticas, una tendencia determinista negativa y −1 menos el indicador de hace cinco días, inicializado en cero. Los percentiles 95 completos simulados fueron 24,50 y 25,48. Son ejemplos matemáticos, no estimaciones para CAViaR. Ni las simulaciones ni sus valores de cola son pronósticos de Bitcoin.

Un contraste finito del DQ completo necesitaría justificar una nula para la trayectoria conjunta de retornos, covariables y cuantiles, reproducir las actualizaciones del pronóstico y tratar la estimación de parámetros en consonancia con la hipótesis. Los archivos actuales permiten simular exactamente la ley nula de los indicadores y acotar el contraste completo. No justifican asignarle un p exacto.

### Qué cambia respecto al límite de ±10 %

La restricción impide evitar cinco de las seis excepciones de la base. En las ocho secuencias que resultan de variar los tres indicadores modificables, las cotas DQ4 van de 15,716 a 28,274. Todas superan el umbral asintótico anterior. **Cuatro de las ocho** quedan por debajo de 23,41, el percentil 95 simulado del reducido. La envolvente incluye posibilidades que podrían ser inalcanzables con coeficientes comunes. No se eligió ninguna secuencia ni se cambiaron pronósticos. La imposibilidad demostrada para el criterio asintótico no se extiende automáticamente al criterio finito.

Los nueve correctores textuales efectivamente archivados producen valores p reducidos entre 0,02735 y 0,04273 al 99 % en 2026. Son contrastes nominales altamente dependientes que reutilizan las mismas pérdidas. No prueban superioridad de un agregador.

## 3. Excesos de 2025 y viabilidad de CAViaR–EVT

Se usa la pérdida L = −r y el umbral positivo U = −q al 95 %. Cuando L supera U se calculan el exceso absoluto L−U, en puntos porcentuales de retorno logarítmico, y el exceso relativo Y = L/U − 1. El estudio no usa las excepciones del 99 % para estimar su propia cola.

| Indicador | AS_M2-L | M0 | M2-L |
|---|---:|---:|---:|
| Excesos positivos | 21 | 16 | 22 |
| Exceso absoluto medio, puntos porcentuales | 1,610 | 1,542 | 1,307 |
| Exceso relativo medio | 56,63 % | 40,65 % | 47,67 % |
| Mediana relativa | 44,02 % | 32,63 % | 25,32 % |
| Percentil 90 relativo | 98,34 % | 83,19 % | 87,01 % |
| Peso del mayor en la suma relativa | 26,02 % | 17,32 % | 32,45 % |
| Peso de los tres mayores | 44,60 % | 42,90 % | 50,35 % |
| Cambio de la media al retirar el mayor | −22,32 % | −11,81 % | −29,23 % |

Una media relativa del 56,63 % significa que en las fechas de excepción la pérdida fue, en promedio, 1,5663 veces el umbral. No equivale a una caída del precio del 56,63 %. El inverso de la suma de los pesos al cuadrado equivale a 9,10 contribuciones iguales para AS_M2-L. Es una medida de concentración y no un tamaño muestral estadístico.

![Sensibilidad a omitir un exceso](../results/var_btc_cpu/m2_2025/muestra_evt/influencia.svg)

### Tiempo, magnitud e influencia

- **Llegadas.** En AS_M2-L hubo cuatro pares de excepciones del 95 % a distancia de hasta cuatro días en 2025. El contraste condicional da p = 0,6854. La mediana del intervalo entre eventos es 9,5 días. No hay evidencia clara de exceso de pares cercanos en este umbral y periodo.
- **Magnitudes.** Con 100.000 permutaciones bilaterales de los rangos, la autocorrelación de primer orden por secuencia de eventos es −0,168 (p = 0,443). La asociación de Spearman con el umbral es −0,113 (p = 0,624), con el tiempo −0,018 (p = 0,939) y con la espera previa −0,157 (p = 0,507). Las permutaciones presuponen intercambiabilidad bajo cada nula y son diagnósticas, en especial cuando el umbral responde a pérdidas previas. La baja potencia impide afirmar independencia u homogeneidad.
- **Episodios.** Uniendo eventos consecutivos separados como máximo por 1, 4 o 7 días se obtienen 20, 17 o 12 grupos. Con separación de 4 días el grupo más influyente reúne 29,72 % de la suma. Al omitir grupos completos, la media varía entre 0,440 y 0,607. El cuarto trimestre concentra 8 de 21 excesos y 49,47 % de su suma.
- **Alcance.** Las señales de concentración de magnitud en el umbral del 95 % de 2025 no explican por sí mismas el agrupamiento de excepciones del 99 % de 2026. Son dos objetos diferentes. La sensibilidad de la media tampoco estima la sensibilidad del parámetro de forma de una Pareto generalizada.

## 4. Decisión para el componente textual

| Hipótesis | Conclusión que permiten los datos |
|---|---|
| La muestra pequeña distorsiona la inferencia | Sí. El corte asintótico rechaza demasiado a menudo bajo la nula simulada del 99 %. La evidencia para M0 cambia materialmente |
| Existe concentración temporal | Hay indicios nominales en la base asimétrica al 99 % de 2026. Son sensibles al ajuste por comparaciones. No hay una señal comparable en el umbral del 95 % de 2025 |
| La restricción impide corregir los fallos | Impide mover cinco excepciones y superar el criterio asintótico usado. La imposibilidad no queda demostrada para cualquier referencia finita |
| Los excesos sostienen una extrapolación estable | La magnitud está concentrada y hay poca información para identificar la forma. No se ha validado una GPD |
| Los LLM aportan valor incremental | Estas pruebas de calibración no estiman esa ganancia. La comparación de pérdidas anterior sigue vigente |

Conservar el modelo y el límite como referencias históricas. Antes de estimar una cola extrema conviene recuperar más episodios financieros genuinamente fuera de muestra y contrastar estabilidad entre umbrales generados con información pasada. La ventana de 2027 sigue reservada. No se seleccionó un nuevo modelo, radio ni umbral.
