# Corrección residual del VaR de Bitcoin con tres agregaciones

**Evaluación exploratoria · 19 de diciembre de 2026**

Ninguna de las doce comparaciones entre LLM y TF-IDF con la misma agregación mostró una ventaja concluyente. Al 95 % la menor pérdida fue de TF-IDF con Cross. Al 99 % fue de Gemma con Attention. El segundo resultado cambia de signo al retirar algunos meses y mantiene exactamente las mismas seis excepciones del pronóstico base.

[Archivos reproducibles y tablas](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/residual_pool) · [Auditoría de viabilidad](viabilidad_pool.md) · [Dos canales](canales_diarios.md)

## Diseño

Se conservaron los 717 pronósticos diarios de AS_M2-L, el CAViaR asimétrico conjunto que ya incorpora información de mercado, volumen, diccionario y TF-IDF. Se calibraron exclusivamente los correctores durante 365 días de 2025 y se evaluaron sin recalibración del corrector en 352 fechas del 1 de enero al 18 de diciembre de 2026. El periodo ya se usó en diagnósticos y decisiones de diseño. Es una comparación histórica exploratoria, sin acceso a 2027.

La base es idéntica para las nueve combinaciones. Por ello el contraste principal pregunta si reemplazar el corrector léxico por uno semántico mejora el pronóstico sobre una base que ya incluye TF-IDF. No estima el efecto de añadir simultáneamente dos correctores a esa base. Se incluyen como controles la base sin corrección, un corrector con retorno rezagado y las tres correcciones históricas con filtro modal. No se volvieron a ejecutar LLM ni a ajustar los parámetros de CAViaR.

Se verificaron 11.053 titulares. Los 2.077 de 2024 determinan el vocabulario e IDF de unigramas, la transformación de formato, los ejes de dirección y sus desviaciones. Se usaron los vectores archivados de Llama y Gemma. La dimensión de TF-IDF es 3.283, la de Llama 2.048 y la de Gemma 2.304. Los tres ejes reproducen sus series diarias históricas con error máximo menor que 10⁻¹⁵. Hubo 3.845 titulares para calibrar y 5.131 para evaluar, con fecha objetivo igual a publicación más un día.

### Agregaciones y corrector

Sea z la puntuación direccional de cada titular dividida por la desviación del eje en 2024, con signo positivo para deterioro. S es el percentil histórico expansivo de la volatilidad de 20 días hasta la víspera, con referencia desde el 23 de abril de 2024 y rango medio para empates. Se define s = 2S − 1.

| Agregación | Peso diario por titular |
|---|---|
| Mean | Uniforme entre todos los titulares |
| Attention | Softmax de la magnitud de z |
| Cross | Softmax de 2S multiplicado por la magnitud de z |

Todas usan la media ponderada de z y cero en días vacíos. Se mantuvo la intensidad unitaria de la auditoría. Son reglas fijas de atención escalar. La consulta de volatilidad en Cross altera la concentración de los pesos. No se entrenó atención neuronal.

Para cada señal diaria se divide por el mayor valor absoluto de 2025 y se limita el resultado u a [−1, 1]. El pronóstico corregido de ambos cuantiles es

$$
q^*_{t,α}=q_{t,α}(1+a s_t+b u_t+c s_t u_t),\qquad |a|+|b|+|c|\leq 0.10.
$$

Los tres coeficientes minimizan por programación lineal la suma conjunta de las pérdidas cuantílicas de 2025 para α = 0,05 y 0,01, sin ponderaciones adicionales. Para el error e = retorno − cuantil, la pérdida es el máximo de αe y (α−1)e. El multiplicador común está entre 0,90 y 1,10, conserva el orden y no permite variar de forma independiente el cociente entre cuantiles. Se verificaron 13 óptimos mediante el problema dual, con brecha máxima por día de 4,45 × 10⁻¹⁶. No hubo cruces.

## Resultados en las 352 fechas

| Representación y agregación | Pérdida 95 % | Excepciones 95 % | Pérdida 99 % | Excepciones 99 % |
|---|---:|---:|---:|---:|
| Base sin corregir | 0,315335 | 21 | 0,106141 | 6 |
| Financiera | 0,317775 | 21 | 0,111562 | 6 |
| TF-IDF Mean | 0,313915 | 21 | 0,104689 | 8 |
| TF-IDF Attention | 0,313819 | 21 | 0,104320 | 7 |
| TF-IDF Cross | **0,313779** | 21 | 0,104016 | 7 |
| Llama Mean | 0,315898 | 21 | 0,107380 | 6 |
| Llama Attention | 0,315978 | 22 | 0,107698 | 6 |
| Llama Cross | 0,313915 | 21 | 0,104689 | 8 |
| Gemma Mean | 0,315972 | 23 | 0,104716 | 6 |
| Gemma Attention | 0,315687 | 22 | **0,103982** | 6 |
| Gemma Cross | 0,315814 | 21 | 0,103998 | 6 |

### Contraste principal

La ganancia es 100 por uno menos la razón de pérdida media del candidato a la de TF-IDF con idéntica agregación. Valores positivos favorecen al LLM. Entre corchetes se da el intervalo percentil del 95 % en puntos porcentuales de ganancia.

| Corrector | VaR 95 % | VaR 99 % |
|---|---:|---:|
| Llama Mean | −0,632 [−3,017, 1,953] | −2,570 [−10,777, 6,448] |
| Llama Attention | −0,688 [−2,616, 1,410] | −3,238 [−10,830, 4,972] |
| Llama Cross | −0,043 [−0,728, 0,627] | −0,647 [−2,261, 0,488] |
| Gemma Mean | −0,655 [−2,754, 1,550] | −0,026 [−5,805, 6,923] |
| Gemma Attention | −0,595 [−2,116, 1,004] | +0,324 [−4,214, 5,801] |
| Gemma Cross | −0,649 [−2,015, 0,785] | +0,017 [−4,004, 4,482] |

![Comparaciones por representación y nivel](../results/var_btc_cpu/m2_2025/residual_pool/contraste.svg)

Se hicieron 5.000 remuestreos circulares pareados de bloques de 14 días con semilla 20261218, y 5.000 para cada sensibilidad de 7 y 28 días. Los mismos índices se aplicaron a todas las pérdidas. Ninguno de los 36 intervalos principales contando los tres tamaños excluye cero. Los valores p bilaterales aproximados usan la diferencia media de pérdidas centrada en el bootstrap, con corrección de una réplica. Holm se aplica dentro de cada longitud a los doce contrastes principales en conjunto. Todos los valores ajustados principales a 14 días fueron 1. Los intervalos son marginales. La inferencia es condicional a la calibración fija, sin reentrenar en el remuestreo ni corregir la exploración histórica acumulada.

## Interpretación y controles

- **¿Qué aporta la atención?** Frente a Gemma Mean, Gemma Attention mejora 0,701 % al 99 % [−0,381, 1,432]. Frente a la base sin corregir mejora 2,034 % [−0,945, 4,137]. Frente a TF-IDF Attention queda en 0,324 %. Ninguna de esas tres comparaciones excluye cero.
- **¿Depende de un mes?** La ventaja de Gemma Attention al 99 % frente a TF-IDF Attention se vuelve negativa al omitir enero, junio u octubre. Va de −1,295 % sin junio a +2,539 % sin diciembre, que es parcial. El ejercicio omite fechas de evaluación y mantiene la calibración congelada.
- **¿Qué señales utiliza el corrector?** Las nueve soluciones agotan el límite de 0,10. En TF-IDF Mean y Llama Cross solo queda a = 0,10. Como b y c valen cero, ambas series corregidas coinciden y su mejora frente a la base procede del estado financiero. La base conserva su componente léxico. Las tres variantes de Gemma dan b = 0,10 y a = c = 0. Llama Mean concentra el ajuste en c = −0,10. La coincidencia de factores o coeficientes no implica equivalencia entre embeddings.
- **¿Está calibrado el riesgo extremo?** Las nueve variantes tienen 6 a 8 excepciones al 99 % frente a 3,52 nominales. En todas, la prueba dinámica DQ con cuatro rezagos da p asintótico menor que 0,001. Gemma Attention conserva las seis fechas de excepción de la base. A 95 % se observan 21 a 23 frente a 17,6 nominales y DQ no rechaza al 5 %. La escasez de excepciones limita las aproximaciones asintóticas y la interpretación de los contrastes. Se incluyen además cobertura, contraste binomial, Kupiec y pruebas de independencia y cobertura condicional.
- **¿Qué queda demostrado?** Con las reglas fijas y la restricción común, no se detectó superioridad incremental robusta de Llama o Gemma. La incertidumbre no permite afirmar equivalencia. El límite activo y la calibración dinámica al 99 % son problemas compartidos que impiden atribuir el resultado exclusivamente a la representación de texto.

Conservar los resultados completos y el protocolo independiente. Ninguna selección posterior sobre estas mismas fechas convertiría este resultado en confirmatorio.
