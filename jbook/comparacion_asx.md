# ¿Mejora el aporte de los LLM al separar subidas y caídas?

**Al 99 %, los cuatro modelos redujeron su pérdida cuantílica media con pendientes asimétricas. Al 95 %, la pérdida aumentó en los cuatro.** Ningún intervalo principal del 95 % excluyó cero. La evidencia histórica tampoco permite atribuir una mejora incremental concluyente a Qwen, Llama o Gemma una vez incluido TF-IDF.

![Ganancias frente al modelo simétrico y al control léxico](../results/var_btc_cpu/m2_2025/comparacion_asx/comparacion.svg)

## Efecto de la arquitectura financiera

Cada fila compara dos modelos con idéntica información. Una ganancia positiva indica menor pérdida con la especificación asimétrica. Los intervalos entre corchetes utilizan bloques de 14 días y están expresados en porcentaje.

| Modelo | VaR | Pérdida simétrica | Pérdida asimétrica | Ganancia e intervalo del 95 % |
|---|---:|---:|---:|---:|
| M2-L | 95 % | 0,284933 | 0,286830 | −0,666 [−5,366 a 2,915] |
| M2-LQ | 95 % | 0,285118 | 0,286869 | −0,614 [−5,420 a 3,012] |
| M2-LL | 95 % | 0,285158 | 0,286806 | −0,578 [−5,294 a 3,144] |
| M2-LG | 95 % | 0,285755 | 0,286470 | −0,250 [−4,721 a 3,408] |
| M2-L | 99 % | 0,096969 | 0,093257 | +3,828 [−13,560 a 14,751] |
| M2-LQ | 99 % | 0,097011 | 0,092682 | +4,463 [−13,556 a 15,939] |
| M2-LL | 99 % | 0,096529 | 0,092971 | +3,686 [−14,459 a 15,225] |
| M2-LG | 99 % | 0,097523 | 0,092433 | +5,220 [−10,265 a 15,184] |

Al mantener la persistencia del modelo simétrico correspondiente, las ganancias al 99 % se reducen a 1,777 % para TF-IDF, 1,947 % para Qwen, 1,631 % para Llama y 3,330 % para Gemma. El cambio de persistencia influye en la comparación. Estos controles también tienen intervalos que abarcan cero.

## Aporte incremental al control asimétrico

M2-L ya contiene mercado, volumen, diccionario y TF-IDF. Aquí la base es el mismo M2-L asimétrico para todas las extensiones. El último campo fuerza a la extensión a usar la persistencia mensual de esa base.

| LLM | VaR | Ganancia con selección propia | Intervalo del 95 % | Ganancia con persistencia común |
|---|---:|---:|---:|---:|
| Qwen | 95 % | −0,014 % | −0,447 a 0,431 % | −0,014 % |
| Llama | 95 % | +0,008 % | −0,381 a 0,473 % | +0,008 % |
| Gemma | 95 % | +0,125 % | −0,921 a 1,231 % | −0,203 % |
| Qwen | 99 % | +0,617 % | −0,289 a 1,613 % | +0,617 % |
| Llama | 99 % | +0,306 % | −0,342 a 1,029 % | +0,306 % |
| Gemma | 99 % | +0,884 % | −1,639 a 4,917 % | −0,644 % |

**Por qué cambia Gemma.** En junio, octubre y noviembre de 2026 eligió 0,50 frente al 0,80 de M2-L. En los otros 21 meses coincidieron. Al fijar esa decisión desaparece la ventaja puntual en ambas colas. Qwen y Llama eligieron la misma persistencia que M2-L en los 24 meses. En 2025 las tres extensiones tuvieron mayor pérdida al 99 % que M2-L y en el tramo de 2026 las tres tuvieron menor pérdida.

Para comprobar si la asimetría cambia el valor de la señal textual se calculó también la diferencia entre los ahorros absolutos de pérdida de ambas arquitecturas. Al 99 % fue +0,000617 para Qwen, −0,000154 para Llama y +0,001378 para Gemma. Los tres intervalos incluyen cero. Este contraste separa la pregunta sobre la interacción de las comparaciones individuales.

## Calibración y pérdidas extremas

| Variante asimétrica | Excepciones 95 % | p DQ 95 % | Excepciones 99 % | p DQ 99 % | Referencia simulada 99 % |
|---|---:|---:|---:|---:|---:|
| TF-IDF | 42 | 0,5453 | 12 | 0,0183 | 0,0967 |
| Qwen | 42 | 0,4704 | 12 | 0,0190 | 0,0976 |
| Llama | 42 | 0,4764 | 12 | 0,0186 | 0,0972 |
| Gemma | 42 | 0,2412 | 12 | 0,0175 | 0,0958 |

Al 95 % la cobertura fue 94,14 %. Los pares de excepciones consecutivas bajaron de seis o siete a cuatro. La prueba de independencia dio p = 0,335 en las cuatro variantes y la prueba DQ dejó de rechazar al nivel del 5 % donde antes rechazaba. Esto coexiste con una pérdida cuantílica algo mayor.

Al 99 % la cobertura pasó de 98,47 % a 98,33 %, con 12 excepciones frente a 7,17 esperadas. Sin embargo, el exceso medio sobre el límite bajó de 2,42–2,51 a 2,01–2,05 puntos de retorno logarítmico porcentual. Puede disminuir la pérdida aunque suba el conteo, porque también importan la distancia al cuantil y los días sin excepción. En M2-L, las excepciones posteriores a caídas siguieron siendo nueve y las posteriores a subidas pasaron de dos a tres.

La referencia asintótica de DQ sigue rechazando al 99 %. Como control de sensibilidad se repitió el [diagnóstico de eventos raros](dq99.md) con 100.000 secuencias Bernoulli al 1 %, semilla 20261219 y cuantiles fijos. La referencia simulada no rechaza al 5 %. Este ejercicio no reproduce la retroalimentación de los retornos sobre el VaR. La discrepancia impide declarar resuelta la calibración.

## Diseño y controles

Se reutilizaron las señales de los 11.053 titulares y los [pronósticos simétricos](tres_llm.md). Las 253 fechas iniciales preceden a 717 pronósticos de un día entre el 1 de enero de 2025 y el 18 de diciembre de 2026. Se aplicó el [diseño auditado](viabilidad_asx.md), separando las magnitudes de retornos positivos y negativos. Cada mes se minimizó la suma de pérdidas medias de las colas del 5 % y 1 % con historia expansiva. La escala y la inicialización se calcularon con historia previa. La persistencia es común a las colas dentro de cada ajuste y se selecciona entre 0, 0,50, 0,80, 0,90 y 0,95. Se conservaron restricciones de signo y orden en todos los vértices y ambas ramas.

Se resolvieron 480 programas asimétricos y 480 controles simétricos en CPU. Los controles reprodujeron exactamente los pronósticos archivados. El error máximo de la recursión directa fue inferior a 1,4 × 10⁻¹⁴. No hubo cruces con tolerancia de 10⁻⁸.

Se aplicaron 5.000 remuestreos circulares pareados por longitud de bloque, con semilla 20261218, referencia de 14 días y sensibilidades de 7 y 28. Los intervalos se condicionan a los pronósticos existentes, sin reestimar en cada réplica. Una segunda implementación verificó las pérdidas, el DQ, 84 contrastes y 18 interacciones. Todos los intervalos de ganancia e interacción incluyen cero. Las fechas ya se habían explorado y los resultados no son confirmatorios.

**Decisión.** Conservar ambas especificaciones como evidencia exploratoria, sin sustituir el protocolo congelado ni seleccionar un LLM por su mejor cifra puntual. La reserva de 2027 sigue intacta.

[Código, tablas y reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/comparacion_asx)
