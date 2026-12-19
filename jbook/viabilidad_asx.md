# ¿Es viable separar subidas y caídas en CAViaR-X?

**Sí, como especificación exploratoria.** Los 480 diseños distinguen las dos pendientes y admiten restricciones lineales de signo y orden. La información para estudiar la cola del 1 % es limitada. La auditoría no demuestra una mejora predictiva ni garantiza que los coeficientes puedan estimarse con precisión.

## Qué se comprobó

Se reconstruyó el retorno con signo de la jornada anterior a partir de los cierres archivados. Su magnitud coincide exactamente con la columna histórica de retorno absoluto. Se comprobaron las fechas y huellas de entrada. La historia inicial empieza el 23 de abril de 2024. Para cada mes de enero de 2025 a diciembre de 2026 se usaron únicamente las filas anteriores a ese mes y escalas calculadas en ellas.

Las 24 ventanas expansivas se cruzaron con cinco persistencias comunes (0, 0,50, 0,80, 0,90 y 0,95) y cuatro conjuntos de variables. M2-L incluye volumen, diccionario y TF-IDF. Las extensiones añaden una señal por vez. Se verificó que el diseño asimétrico contiene al simétrico en todos los casos, con error absoluto máximo inferior a $3\times10^{-14}$ al recomponer las columnas.

| Diseño | Rango conjunto observado / requerido | Condición máxima normalizada | VIF máximo de la señal LLM | Variación propia mínima del LLM |
|---|---:|---:|---:|---:|
| M2-L | 12/12 | 2,87 | — | — |
| M2-LQ · Qwen | 14/14 | 8,55 | 13,81 | 7,24 % |
| M2-LL · Llama | 14/14 | 9,99 | 18,55 | 5,39 % |
| M2-LG · Gemma | 14/14 | 5,45 | 5,48 | 18,24 % |

La pendiente de las subidas tuvo un factor de inflación de varianza (VIF) máximo de 2,67 y la de las caídas de 1,75. El contraste firmado conservó al menos el 44,31 % de su variación tras descontar el diseño simétrico. Las 9.840 comprobaciones que retiraron un mes de filas cada vez conservaron rango completo. Son comprobaciones sobre ventanas solapadas, no muestras independientes.

![Información en las ventanas y colinealidad por persistencia](../results/var_btc_cpu/m2_2025/asx/viabilidad.svg)

Al fijar la persistencia en 0,95, las medianas del VIF de Qwen, Llama y Gemma fueron 8,86, 6,92 y 3,09. En el diseño simétrico correspondiente eran 8,60, 6,92 y 2,97. El incremento máximo al separar las pendientes fue 0,426 entre todas las comparaciones emparejadas. El solapamiento más fuerte ya existía. El VIF describe geometría lineal y no proporciona errores estándar de regresión cuantílica. Una menor colinealidad tampoco implica mejor pronóstico.

## Soporte de las colas

| Ventana de pronóstico | Historia | Subidas previas | Caídas previas | Excepciones nominales al 95 % | Al 99 % |
|---|---:|---:|---:|---:|---:|
| Enero de 2025 | 253 | 126 | 127 | 12,65 | 2,53 |
| Diciembre de 2026 | 952 | 471 | 481 | 47,60 | 9,52 |

Los conteos nominales son el tamaño de entrenamiento multiplicado por la probabilidad de cola bajo calibración correcta. Al 99 %, en la primera ventana equivalen a 1,26 y 1,27 excepciones por rama, y en la última a 4,71 y 4,81. No son un criterio de rango ni un mínimo formal de observaciones. La pérdida cuantílica utiliza todos los retornos. Con pocos extremos, pequeñas variaciones de la muestra pueden cambiar las pendientes y las restricciones activas. El rango completo excluye dependencia lineal exacta para persistencia fija, sin probar unicidad del óptimo, identificación de la persistencia ni estabilidad estadística.

## Señal histórica que motiva la asimetría

En los 717 pronósticos **simétricos** ya archivados, los cuatro modelos tuvieron 9 excepciones al 99 % tras 365 caídas (2,47 %) y 2 tras 352 subidas (0,57 %). Al 95 %, M2-L registró 27 tras caídas y 15 tras subidas. Los demás registraron entre 26 y 28 tras caídas y entre 16 y 17 tras subidas.

El desglose es posterior a observar los resultados. No controla el tamaño de los movimientos, la volatilidad ni la dependencia temporal y las 11 excepciones al 99 % son compartidas. Motiva estudiar la dirección del retorno, pero no establece causalidad ni permite afirmar que el modelo asimétrico corregirá esos errores.

## Linealidad, estabilidad y no cruce

En la convención del motor, $q_{\alpha,t}$ es el cuantil inferior del retorno y el VaR positivo es su opuesto. La especificación candidata es

$$
q_{\alpha,t}=\rho q_{\alpha,t-1}+c_\alpha+
 b_{\alpha,+}\max(r_{t-1},0)+b_{\alpha,-}\max(-r_{t-1},0)+
 \gamma_\alpha^\top z_{t-1}.
$$

Para $\rho$ fijo, la matriz filtrada satisface $H_t=B_t+\rho H_{t-1}$ desde cero, donde $B_t$ contiene constante, ramas y controles. El cuantil es $H_t\beta_\alpha+\rho^t q_{\alpha,0}$. Con inicialización fija, el residuo se expresa como $u-v$ con $u,v\ge0$. Minimizar la suma de $\alpha u+(1-\alpha)v$ para ambas colas conserva la programación lineal. La búsqueda sobre la rejilla es externa. Estimar libremente la persistencia dentro del mismo programa introduciría productos de incógnitas.

Sea $C$ la matriz que contiene los vértices del dominio textual con ambas ramas a cero y dos filas adicionales correspondientes a las direcciones positivas de las ramas. El volumen escalado está en $[0,1]$ y los demás controles en $[-1,1]$. Con las condiciones iniciales ordenadas basta exigir

$$
C\beta_{0.05}\le 0,\qquad C(\beta_{0.01}-\beta_{0.05})\le 0.
$$

Por afinidad en la caja y por el signo de las pendientes, las innovaciones quedan ordenadas para cualquier magnitud del retorno. Una persistencia común no negativa mantiene por inducción $q_{0.01,t}\le q_{0.05,t}\le0$. Se requieren 20 desigualdades para M2-L y 36 para cada extensión. Un vector algebraico de prueba con pendientes distintas satisface todas estrictamente, con holgura mínima 0,4. La segunda verificación detectó ejemplos que violan el signo o el orden en cualquiera de las ramas. No se estimaron coeficientes.

La discrepancia debida al estado inicial decae como $\rho^h$ dentro de una ventana con los mismos parámetros e insumos. En el extremo de la rejilla, $0,95^{14}\approx0,488$. Esto prueba contracción de la condición inicial, sin garantizar estacionariedad de los retornos ni una reacción suficientemente duradera ante pérdidas sucesivas. La garantía de orden requiere conservar la misma inicialización ordenada y el dominio de escalado en cada actualización.

## Decisión para la investigación

La [revisión bibliográfica](revision_caviar.md) distingue magnitud y persistencia. La prueba futura más informativa sería comparar primero M2-L simétrico y asimétrico con la misma persistencia, y después medir el aporte de cada LLM dentro de la misma arquitectura. Conviene conservar ambos cuantiles conjuntos y tratar con especial cautela el 99 %. El [diagnóstico de excepciones](dq99.md) sigue vigente.

Solo se ejecutaron comprobaciones en CPU. No se ajustaron modelos, no se cambiaron los pronósticos ni el protocolo y la reserva de 2027 permanece intacta.

[Código, tablas y reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/asx)
