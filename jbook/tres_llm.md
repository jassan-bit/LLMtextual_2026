# ¿Qué añaden Qwen, Llama y Gemma al VaR de Bitcoin?

**Ninguno de los tres modelos mostró una reducción concluyente de la pérdida cuantílica frente al control con TF-IDF.** Al 95 %, el control obtuvo la menor pérdida. Al 99 %, Llama obtuvo la menor pérdida, con una mejora estimada del 0,454 %. Su intervalo del 95 % abarca desde un deterioro del 0,163 % hasta una mejora del 1,478 %.

![Ganancia e incertidumbre de cada modelo](../results/var_btc_cpu/m2_2025/tres/comparacion.svg)

## Resultados emparejados

La referencia M2-L incluye mercado, volumen de noticias, diccionario financiero y TF-IDF. Cada extensión añade una sola señal al mismo conjunto de controles. La ganancia equivale a cien veces uno menos el cociente entre la pérdida media de la extensión y la de M2-L. Un valor positivo favorece al LLM. Los intervalos entre corchetes se expresan en porcentaje.

| VaR | Extensión | Pérdida media | Excepciones | Ganancia e IC del 95 % |
|---|---|---:|---:|---:|
| 95 % | M2-L · referencia | **0,284933** | 42 | — |
| 95 % | M2-LQ · Qwen | 0,285118 | 44 | −0,065 [−0,325, +0,154] |
| 95 % | M2-LL · Llama | 0,285158 | 42 | −0,079 [−0,408, +0,245] |
| 95 % | M2-LG · Gemma | 0,285755 | 44 | −0,288 [−1,231, +0,484] |
| 99 % | M2-L · referencia | 0,096969 | 11 | — |
| 99 % | M2-LQ · Qwen | 0,097011 | 11 | −0,043 [−0,304, +0,389] |
| 99 % | M2-LL · Llama | **0,096529** | 11 | +0,454 [−0,163, +1,478] |
| 99 % | M2-LG · Gemma | 0,097523 | 11 | −0,571 [−2,360, +0,700] |

**Cobertura y dinámica.** Al 99 % se observaron 11 excepciones frente a 7,17 esperadas en 717 días. Todos alcanzaron una cobertura del 98,47 %. La prueba de cuantiles dinámicos con cuatro rezagos rechazó la especificación en los cuatro casos al nivel nominal del 5 % (valores p inferiores a 0,004). Al 95 %, la cobertura osciló entre 93,86 % y 94,14 % y la prueba de independencia detectó agrupamiento de excepciones en los cuatro modelos. Las pruebas son diagnósticas, con pocas excepciones especialmente al 99 %. Una menor pérdida puede reflejar una mejor ubicación del cuantil incluso con el mismo número de excepciones.

**Sensibilidad.** Los seis intervalos frente a M2-L incluyen cero con bloques de 7, 14 y 28 días. En la comparación secundaria al 99 %, Llama reduce la pérdida un 0,497 % frente a Qwen. El intervalo excluye cero con 14 y 28 días, pero lo incluye con 7 días [−0,003 %, +1,221 %]. Es un contraste exploratorio entre extensiones, sensible al bloque y sin ajuste por comparaciones múltiples.

## Qué se mantuvo constante

Se recuperaron los 11.053 titulares y se comprobaron las huellas de los tres archivos de entrada. Los 2.077 titulares iniciales definen el vocabulario de TF-IDF, los controles de formato y la dirección semántica. Los 8.976 restantes se transforman con esas reglas. Los 253 días iniciales preceden a los 717 pronósticos diarios desde el 1 de enero de 2025 hasta el 18 de diciembre de 2026. La señal se asigna al día siguiente de la publicación.

Se conservaron el [control y los pronósticos de Qwen2.5-1.5B-Instruct](incremental_m2_lq.md). Se procesaron en CPU Llama-3.2-1B-Instruct y Gemma-2-2b-it con los pesos originales congelados. Cada modelo usa su tokenizador nativo. Se promedian los estados finales de los tokens válidos y se normaliza el vector. Las dimensiones son 1.536, 2.048 y 2.304 respectivamente. El procedimiento descuenta siete rasgos de formato, estima una dirección bajista menos alcista con igual peso de NewsBTC y Yahoo, aplica el filtro de lenguaje prospectivo y promedia sobre todos los titulares del día. Los días sin titulares reciben cero. El filtro depende de expresiones modales y puede omitir riesgo implícito.

El CAViaR conjunto selecciona mensualmente la persistencia entre 0, 0,50, 0,80, 0,90 y 0,95 con historia expansiva. Conserva las restricciones de signo y orden y la escala calculada con datos previos. No se detectaron cruces con tolerancia de 10⁻⁸. El control reproducido de Qwen coincide con los pronósticos archivados dentro de esa tolerancia. El bootstrap circular empareja las fechas de todos los modelos y usa 5.000 réplicas por longitud, con 14 días como referencia. Los intervalos percentiles condicionan en los pronósticos obtenidos y no incorporan la incertidumbre de elegir la arquitectura. Una segunda implementación verificó las ocho pérdidas y los treinta contrastes.

## Alcance para la investigación

La evidencia corresponde a esta señal prospectiva y esta forma de incorporarla al CAViaR. La ausencia de mejora clara se repite en las tres familias. Sigue abierta la posibilidad de que otra representación aporte información. Las fechas ya se utilizaron durante el desarrollo, por lo que el resultado es exploratorio. Se mantiene intacta la reserva de 2027. La decisión prudente es conservar M2-L como referencia y documentar las deficiencias de calibración compartidas antes de interpretar la ventaja puntual de Llama.

[Código y reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/tres) · [Métricas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/tres/metricas.csv) · [Intervalos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/tres/contrastes.csv)
