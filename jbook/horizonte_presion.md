# Presión realizada y prospectiva de Bitcoin

**El eje temporal recuperó nueve expectativas adicionales a costa de 21 falsas alarmas adicionales.** No cumple las condiciones del [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/protocolo.md). Se conserva la señal previa como referencia. El piloto no evalúa el VaR.

## Diseño

Se reutilizaron 9.908 embeddings y la [lectura interna anterior](validacion_presion.md). Se verificó por cálculo directo que la proyección direccional coincide con la original. Para el horizonte se usaron 623 ejemplos prospectivos y 383 de movimiento vigente de NewsBTC y Yahoo dentro de los 2.077 titulares de 2024. Son etiquetas aproximadas definidas por palabras. Se mide la perspectiva del relato, sin comprobar el desenlace.

Tras la corrección de formato original y la normalización, se calculó el vector unitario que va del centroide vigente al prospectivo, dando igual peso a cada medio dentro de la clase. Se asignó a futuro cuando la proyección superó el punto medio de ambos centroides. El coseno entre ejes de Qwen fue −0,104 y la correlación entre sus puntuaciones de aplicación fue −0,214. Separar tareas no garantiza independencia estadística.

## Comparación de horizontes

De 200 titulares aleatorios estratificados por medio y año, 116 claros aportaron 40 expectativas y 76 movimientos vigentes en 106 fechas. La referencia procede de una lectura interna del asistente, sin validación humana externa. El periodo ya se había explorado.

| Método | VP | FP | FN | VN | Sensibilidad | Precisión | Exactitud balanceada | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Filtro modal | 22 | 9 | 18 | 67 | 55,0 % | 71,0 % | 71,6 % | 0,620 |
| Qwen | 31 | 30 | 9 | 46 | 77,5 % | 50,8 % | 69,0 % | 0,614 |
| TF-IDF | 27 | 19 | 13 | 57 | 67,5 % | 58,7 % | 71,3 % | 0,628 |

En 5.000 remuestreos pareados por fecha, la diferencia de exactitud balanceada de Qwen frente al filtro fue −2,57 puntos porcentuales con intervalo del 95 % de −13,70 a +7,90. Frente a TF-IDF fue −2,24 puntos, de −12,06 a +7,25. La AUC de horizonte fue 0,788 para Qwen y 0,784 para TF-IDF. La sensibilidad mejoró en ambos años, pero cayó la precisión. En los 85 casos sin marcador modal, Qwen recuperó 12 de 18 expectativas y produjo 25 falsas alarmas. Yahoo concentró 18 de los 30 falsos positivos totales.

Los 100 casos adicionales se seleccionaron por modalidad. En sus 55 casos claros la exactitud balanceada fue 62,2 % para Qwen y 79,4 % para TF-IDF. Se mantienen separados. En la muestra principal, Qwen asignó a futuro 8 de 13 casos mixtos y 41 de 71 insuficientes. Estos 84 casos quedaron fuera de las métricas binarias.

## Deterioro futuro

Con dirección bajista conocida, Qwen reconoció el horizonte de 11 de las 12 expectativas y confundió 14 de 42 deterioros vigentes con expectativas. El filtro reconoció 9 y confundió 5. Cuando también hay que estimar la dirección mediante el signo del puntaje original, Qwen acertó 8 de 27 alertas bajistas futuras y el filtro 7 de 14. En las cuatro categorías conjuntas hubo 56 aciertos de 116 con el nuevo eje y 62 con el filtro. El signo es un diagnóstico exploratorio.

## ¿Bastaría con cambiar el umbral?

Como diagnóstico posterior se recorrieron todos los cortes distintos en la muestra principal. Admitiendo como máximo los 9 falsos positivos del filtro, el mejor corte de Qwen recupera 21 expectativas, frente a las 22 originales. En 2025 el máximo fue 13 frente a 9 con igual presupuesto de errores. En 2026 fue 9 frente a 13. Al usar el punto medio entre las medias por clase de 2025 como corte para 2026 se obtuvieron 12 aciertos prospectivos y 11 falsas alarmas frente a 13 y 5 del filtro. Esta comparación histórica no constituye una prueba independiente.

## Construcción diaria

Para cada horizonte se sumó la presión original de sus titulares, positiva hacia el deterioro, y se dividió por el total de titulares del día objetivo. Se verificó que la suma de ambas series reproduce la presión diaria original con tolerancia absoluta de 10⁻¹². Entre 7.831 titulares de aplicación de 2025 y enero a agosto de 2026, 4.248 fueron asignados a futuro. De 606 fechas activas, 591 contienen ambas clases, 5 solo prospectiva y 10 solo realizada. La correlación diaria fue 0,217. Los días sin noticias quedan ausentes. Las series incluyen casos ambiguos y no se recomiendan como regresores todavía.

La prioridad es separar los relatos mixtos o insuficientes y evaluar las alertas bajistas conjuntas en otra muestra ciega. Se preservaron Qwen, CAViaR y la reserva temporal.

[Código](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/README.md) · [Resultados](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/metricas.csv) · [Contrastes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/contrastes.csv) · [Alertas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/conjunta.csv) · [Límites](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/limites.csv) · [Transferencia](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/transferencia.csv) · [Soporte](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/horizonte/soporte.csv)
