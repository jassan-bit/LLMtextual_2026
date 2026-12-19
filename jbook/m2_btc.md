# ¿Mejora Qwen el VaR diario de Bitcoin?

**18 de diciembre de 2026 · Evaluación retrospectiva de 2025 · BTCUSDT**

El factor de Qwen no redujo la pérdida cuantílica anual de M1 a ninguno de los dos niveles. Al 95 % M2 dejó 44 retornos por debajo del cuantil, frente a 19 con M1. Al 99 % la pérdida quedó casi empatada y solo hubo tres excepciones de M2. Los resultados desaconsejan sustituir los controles por esta especificación de M2. No permiten descartar otras representaciones textuales.

[Material reproducible](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/README.md) · Las series por fecha se generan en la réplica privada.

![Ganancia de Qwen frente a cada control con intervalos descriptivos](../results/var_btc_cpu/m2_2025/comparacion.svg)

## Resultados anuales

Una pérdida menor es mejor. Una excepción ocurre cuando el retorno realizado cae por debajo del cuantil previsto. Se esperaban 18,25 y 3,65 excepciones, respectivamente, bajo cobertura nominal.

| Modelo | Pérdida 95 % | Excepciones | Cobertura | Pérdida 99 % | Excepciones | Cobertura |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 0,256999 | 19 | 94,79 % | 0,075494 | 4 | 98,90 % |
| M1 | 0,256723 | 19 | 94,79 % | 0,078740 | 7 | 98,08 % |
| M1-D | 0,256813 | 25 | 93,15 % | 0,074613 | 7 | 98,08 % |
| M2 | 0,286124 | 44 | 87,95 % | 0,078775 | 3 | 99,18 % |
| M1-D + Q | 0,271058 | 23 | 93,70 % | 0,076255 | 4 | 98,90 % |

### Ganancia porcentual de añadir Q manteniendo los controles

| Control conservado | VaR 95 % [intervalo 95 %] | VaR 99 % [intervalo 95 %] |
|---|---:|---:|
| M1 | −11,45 [−25,35 a 0,33] | −0,04 [−14,78 a 10,16] |
| M1-D | −5,55 [−17,20 a 3,23] | −2,20 [−11,84 a 6,18] |
| M1 y fuente | −27,16 [−52,04 a −6,46] | −7,27 [−19,46 a 1,40] |
| M1-D y fuente | −4,29 [−23,88 a 10,83] | −1,41 [−10,31 a 6,97] |

La correlación entre Q y el peso de NewsBTC en días activos pasó de −0,451 en entrenamiento a −0,515 en 2025. Con volumen, diccionario y fuente en ambos modelos, los dos intervalos incluyen cero. La incorporación de Q no produjo una ventaja anual robusta. Solo el contraste frente a M1 con fuente al 95 % tiene aquí un intervalo enteramente negativo. Comparar M2 y M1-D como sustitutos también favoreció al diccionario en pérdida anual en ambos niveles.

### Cobertura, dependencia y sensibilidad

Al 95 % M2 incumplió cobertura incondicional de Kupiec (p = 1,28 × 10⁻⁷), independencia de Christoffersen (p = 0,000162), cobertura condicional (p = 7,10 × 10⁻¹⁰) y calibración dinámica DQ con cuatro rezagos (p < 0,001). La prueba binomial exacta también rechazó cobertura nominal bajo independencia. En octubre y noviembre sumó 20 de las 44 excepciones. Al 99 % los valores p de Kupiec, independencia, cobertura condicional y DQ fueron 0,724, 0,823, 0,917 y 0,998. Tres excepciones dan poca potencia para interpretar la ausencia de rechazo. El exceso medio cuando se superó el VaR fue 2,25 puntos porcentuales con M2 y 1,29 con M1 al 99 %.

Hubo 17 fechas en que el cuantil inferior del 1 % de M2 excedió al del 5 %, frente a cuatro en M1. Al ordenar los dos pronósticos de cada modelo por fecha, la ganancia de M2 frente a M1 fue −11,21 % y −0,20 %. El diseño con diccionario, fuente y Q tuvo 60 cruces. Tras ordenar, su ganancia frente al mismo control sin Q al 95 % quedó en +0,03 %, una diferencia muy pequeña y sensible a la especificación. Los resultados sin ordenar son los principales.

| Ganancia de M2 frente a M1 | T1 | T2 | T3 | T4 | Solo días con noticias |
|---|---:|---:|---:|---:|---:|
| 95 % | −5,62 % | +4,38 % | −9,19 % | −31,82 % | −11,73 % |
| 99 % | +12,58 % | +1,12 % | +2,50 % | −17,28 % | −0,05 % |

El cuarto trimestre revirtió la ventaja acumulada al 99 %. Se conserva el año completo. La concentración temporal motiva revisar el comportamiento del ajuste en octubre y noviembre antes de proponer cambios. No se atribuye una causa a partir de esta descomposición.

## Cómo se hizo la comparación

La unidad de evaluación es el día. En los 365 objetivos de 2025 se utilizaron 3845 titulares, de los cuales 2644 proceden de NewsBTC y 1201 de Yahoo. Las fechas del texto van del 31 de diciembre de 2024 al 30 de diciembre de 2025. El día de texto t alimenta el pronóstico del retorno de cierre a cierre del día siguiente. La fecha objetivo del 31 de octubre carece de noticias admisibles. Se fijaron Q y D en cero y S en la media de proporciones de los días activos del entrenamiento inicial. Los 618 conteos diarios de entrenamiento y evaluación se cotejaron con el calendario de [Media Cloud](mediacloud_btc.md).

Se verificaron las huellas de Qwen2.5-1.5B-Instruct, su tokenizador, el código de reducción y la [base PCA de entrenamiento](validacion_mean_pca.md). Se agruparon los textos por longitud en lotes de hasta 32, restaurando el orden original. Se empleó la media de la última capa sobre tokens válidos, normalización L2 por titular y promedio por día. Q es la proyección centrada sobre la primera dirección de 2024. Se reprodujo el factor diario proyectando cada titular antes del promedio y se exigió igualdad con tolerancia de 10⁻¹². No se volvió a ajustar PCA, ni se eligieron capas o componentes en 2025.

**Diseño.** M0 usa CAViaR de valor absoluto simétrico con intercepto, cuantil anterior y magnitud del último retorno. M1 añade logaritmo de uno más el conteo. M1-D incluye además el diccionario. M2 añade Q a M1. Sustituir D por Q y añadir Q conservando D son hipótesis diferentes. Para controlar el peso editorial se añadió la proporción S de NewsBTC a ambos miembros de los contrastes con y sin D. S controla composición observable. No elimina todo efecto de estilo, selección editorial o cambios de cobertura.

El entrenamiento inicial consta de 253 objetivos del 23 de abril al 31 de diciembre de 2024. Se mantuvo el procedimiento existente con ventana expansiva, actualización diaria, reestimación mensual, tres inicios de Powell y escalado de regresores con la historia disponible al inicio de cada mes. El escalado econométrico no altera la dirección ni el centro de PCA. Ningún retorno del mes a pronosticar entra en la optimización de ese mes. Los cuantiles se expresan como retornos logarítmicos porcentuales en las colas inferiores de 0,05 y 0,01.

La ganancia es 100 × (1 − pérdida media del ampliado / pérdida media del control). Valores positivos indican menor pérdida. Se remuestrearon pares de pérdidas diarias en bloques circulares de 14 días, 5000 veces con semilla 20261218. Se repitió con 7 y 28 días. Los intervalos percentiles son descriptivos, condicionados a los pronósticos obtenidos y sin ajuste por comparaciones múltiples. La prueba de 2025 es retrospectiva porque el periodo se utilizó anteriormente para examinar los controles. No se seleccionó una especificación ganadora con estos resultados.


## Integridad

Qwen se ejecutó en CPU local durante 351 segundos de procesamiento sin Colab. Los tres inicios convergieron en los 216 ajustes. Se reprodujeron las métricas previas de M0, M1 y M1-D y se comprobaron las 6570 predicciones, sus pérdidas y el calendario. La convergencia numérica no garantiza un óptimo global. Los controles basados en titulares y vectores individuales permanecen fuera del repositorio público.

[Métricas y pruebas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/metricas.csv) · [Intervalos y bloques](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/comparaciones.csv) · [Periodos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/periodos.csv) · [Cuantiles ordenados](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/ordenadas.csv) · [Diagnósticos de ajuste](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/ajustes.csv) · [Verificación](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/verificacion.json)
