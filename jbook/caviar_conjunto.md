# VaR conjunto de Bitcoin con y sin el factor residual de Qwen

**18 de diciembre de 2026 · Artículo textual · Horizonte de un día**

La mejora exploratoria al 95 % observada con la estimación separada no se sostuvo al imponer las mismas restricciones. Entre enero y agosto de 2026 el factor residual redujo la pérdida un 0,06 % al 95 % y **un 2,67 % al 99 %**. Esta última diferencia fue favorable en siete de ocho meses, pero cambió de signo respecto de 2025. Ambos modelos eliminaron los cruces en las 608 fechas. La coherencia entre cuantiles es una propiedad de la restricción y no demuestra por sí sola que el riesgo esté calibrado.

![Resultados de la estimación conjunta y persistencia fija](../results/var_btc_cpu/m2_2025/conjunto/comparacion.svg)

[Reproducción y archivos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/README.md) · [Métricas 2025](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/r25_metricas.csv) · [Métricas 2026](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/r26_metricas.csv) · [Intervalos 2026](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/r26_ganancias.csv)

## Contraste principal

M1 incluye mercado y volumen de noticias. M2R añade el primer componente de Qwen una vez descontada la asociación lineal con la cuota de NewsBTC. Una ganancia positiva representa una pérdida menor para M2R. Se mantuvo el límite de persistencia 0,95 y la regla de selección mensual. Las cuatro cotas ensayadas produjeron las mismas puntuaciones.

| Periodo | VaR | Pérdida M1 | Pérdida M2R | Ganancia relativa | Intervalo descriptivo 95 % | Excepciones M1 / M2R |
|---|---:|---:|---:|---:|---:|---:|
| 2025 | 95 % | 0,249300 | 0,256345 | −2,83 % | [−7,36 %, +0,93 %] | 22 / 24 |
| 2025 | 99 % | 0,071759 | 0,079495 | −10,78 % | [−27,92 %, +1,38 %] | 4 / 5 |
| Ene–ago 2026 | 95 % | 0,280253 | 0,280087 | +0,06 % | [−1,30 %, +1,99 %] | 9 / 10 |
| Ene–ago 2026 | 99 % | 0,107023 | 0,104170 | +2,67 % | [+0,33 %, +3,97 %] | 4 / 3 |

Las ganancias son 100 veces uno menos el cociente de pérdidas medias. Se remuestrearon conjuntamente las pérdidas de cada día en 5000 réplicas con bloques circulares de 14 días. Al 99 % en 2026, los intervalos con bloques de 7 y 28 días también quedaron por encima de cero. Son intervalos descriptivos condicionados a los pronósticos, sin repetir la estimación ni ajustar por múltiples comparaciones. No justifican una afirmación general sobre todos los LLM o todos los periodos.

### Calibración y severidad

En 2026, M2R alcanzó cobertura del 95,88 % y 98,77 %. Kupiec y Christoffersen no rechazaron al 5 % en ambos niveles. La prueba DQ con cuatro rezagos rechazó al 95 % tanto para M1 (p = 0,00033) como para M2R (p = 0,00123). Al 99 % rechazó para M1 (p < 0,001) y no rechazó para M2R (p = 0,999). Con solo tres excepciones para M2R, frente a 2,43 esperadas, los contrastes asintóticos son frágiles. Cuando se superó el umbral al 99 %, el exceso medio de M2R fue 3,46 puntos porcentuales frente a 2,71 de M1, calculados sobre conjuntos distintos de días. En 2025 DQ rechazó para M2R al 99 % (p = 0,0257). Las conclusiones dependen de la fecha y de la métrica.

### Persistencia e influencia

En 2025, M1 eligió persistencia cero en nueve meses y 0,8 en tres. M2R eligió cero en once y 0,8 en uno. En 2026 los dos eligieron exactamente los mismos valores, cero en enero y febrero y 0,5 de marzo a agosto. Ninguna cota desde 0,90 hasta 0,997 fue vinculante. Cuando se fuerza un único valor todo el periodo y en ambos modelos, la ganancia de 2026 al 99 % varía de −1,78 % a +5,91 %. Estos ejercicios de sensibilidad no modifican el contraste principal.

Al 99 % la ganancia del contraste principal fue +2,88 % en enero–marzo, +1,78 % en abril–junio y +3,12 % en julio–agosto. Al retirar cada mes por turno de la evaluación se mantuvo entre +2,30 % y +3,26 %. Al retirar un día por turno quedó entre +2,09 % y +3,01 %. Al 95 %, retirar un mes permite tanto −0,35 % como +0,51 %. Se excluyeron observaciones únicamente del cálculo de pérdidas, sin reestimar. Este diagnóstico es posterior al análisis principal.

[Persistencia fija en 2025](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/r25_fija.csv) · [Persistencia fija en 2026](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/r26_fija.csv) · [Influencia](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/influencia.csv) · [Fuentes por mes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/conjunto/cobertura26.csv)

## Qué cambió en la estimación

Los dos modelos comparten el valor absoluto del retorno rezagado y el logaritmo de uno más el conteo de titulares. Solo M2R incorpora el factor residual. El cuantil inferior de retorno tiene la forma

$$
q_{a,t} = \rho q_{a,t-1} + b_a + c_a |r_{t-1}| + d_a N_{t-1} + e_a R_{t-1},
\qquad a\in\{0.05,0.01\}.
$$

Para M1 se fija el último coeficiente en cero. La innovación es la parte de la ecuación que no incluye el cuantil anterior. Se inicializan ambas trayectorias con los cuantiles empíricos de la ventana de ajuste y se minimiza la suma de las dos pérdidas cuantílicas con igual peso. Los cuantiles son porcentajes de retorno y el VaR se expresa cambiando su signo.

- **Orden garantizado.** Se exige que la innovación del 5 % sea no positiva y que la del 1 % no la supere. Se comprueban las esquinas del dominio de los regresores auxiliares. La linealidad extiende las restricciones al interior. Con persistencia común no negativa e inicialización ordenada se conserva el orden en cada actualización. No se reordenan resultados a posteriori.
- **Estabilidad económica.** Se impone que la pendiente del retorno absoluto en el 1 % sea menor o igual que la del 5 %, y esta última no positiva. Un choque mayor no puede reducir el VaR manteniendo todo lo demás fijo. Las restricciones son conservadoras y pueden limitar la capacidad de adaptación.
- **Escala.** Cada mes se divide cada regresor auxiliar por el máximo absoluto de su historia de ajuste. El volumen se limita al intervalo de 0 a 1 y el residual al de −1 a 1. No se limita la magnitud del retorno rezagado. Las garantías para valores extremos dependen de conservar estas reglas.
- **Persistencia.** Se resolvió por programación lineal cada valor de la rejilla 0, 0,5, 0,8, 0,9, 0,95, 0,98 y 0,997. La pérdida del periodo de ajuste decide cuál usar entre los permitidos. Se emplea la misma regla y el mismo límite para M1 y M2R. Se permite que el valor elegido difiera entre modelos. El control complementario impone a ambos exactamente la misma persistencia. El óptimo se refiere a la rejilla considerada.

## Independencia temporal y composición editorial

El [diagnóstico previo](diagnostico_m2.md) utilizó 2025 para proponer la corrección de fuente. Por eso se separa de la comparación de enero a agosto de 2026. Se fijó [el protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/10d359fed2ad1a0cad5bf876a0446f837ff0c43f/results/var_btc_cpu/m2_2025/conjunto/protocolo.md) antes de estimar el resultado de 2026. El archivo local es anterior a la recuperación de titulares y el commit se hizo durante la extracción, antes de estimar el VaR de ese periodo. Es una validación temporal retrospectiva para esta comparación. Los precios ya se habían empleado en un estudio distinto de volatilidad.

Los 365 objetivos de 2025 comienzan después de 253 fechas iniciales de ajuste. El primer ajuste de 2026 usa las 618 fechas previas. Se reestima mensualmente con ventana expansiva. Cada pronóstico usa únicamente el retorno y los titulares disponibles al cierre UTC anterior. Los retornos ya observados del periodo de validación se incorporan a las actualizaciones posteriores.

Se conservaron el Qwen congelado, la media enmascarada y la proyección de 2024. En días con noticias, el residual se calcula restando del factor Q la regresión ajustada en 2024 sobre la proporción de NewsBTC. La recta fijada es aproximadamente 0,09719 − 0,13241 × proporción. En los días sin titulares admisibles, R se fija en cero. No se recalibró con los datos de 2026.

Se contrastaron 15 952 registros nuevos con los totales diarios de [Media Cloud](https://doi.org/10.1609/icwsm.v20i1.42778). Tras reconstruir y verificar los 5922 textos históricos, se aplicaron la deduplicación, el filtro de título en inglés, la indexación el día editorial y el margen de más de 30 minutos. El conjunto de verificación de horas adicionales sigue limitado al corpus anterior disponible. Para los 243 objetivos se incluyen los textos del 31 de diciembre de 2025 al 30 de agosto de 2026. Hubo 3986 titulares en 242 días activos. El 1 de agosto no aportó titulares admisibles para el objetivo del 2 de agosto.

La composición editorial cambió. Yahoo aportó 1618 titulares, NewsBTC 1382 y Bitcoin.com 986. Este último no había aportado titulares válidos en el panel de 2025. La corrección por NewsBTC no distingue Yahoo de Bitcoin.com. Esto limita la interpretación del residual como una medida libre de diferencias entre medios.

Los [cierres de BTCUSDT](https://github.com/jassan-bit/MachineLearning_202630/blob/main/results/current_delivery_audit/holdout/daily_target_closes.csv) proceden del archivo de mercado del proyecto de aprendizaje automático. Se utilizó el cierre del 31 de diciembre de 2025 para el primer retorno y se verificó el enlace de todos los rezagos.


## Verificación y decisión

Se recalcularon recursivamente las trayectorias y se comprobaron pérdidas, excepciones, anidamiento de los modelos y restricciones de signo y orden. Cuatro pruebas con datos artificiales comprobaron también la invariancia de pronósticos pasados a alteraciones futuras y el efecto de un choque. La correlación en días activos entre Q y la cuota de NewsBTC en 2026 fue −0,482, y después del ajuste fue +0,183. La corrección no garantiza independencia de la fuente.

Mantener el modelo con volumen como referencia y documentar el resultado al 99 % como evidencia favorable limitada al periodo de 2026. Antes de atribuirlo solo al contenido semántico, separar el efecto del diccionario y de la nueva mezcla de fuentes en una ventana futura fijada de antemano. No retocar los límites ni la base usando los resultados de 2026. El procesamiento se realizó en CPU, sin Colab y sin publicar series por día o por titular.
