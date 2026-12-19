# Qué limita la corrección del VaR de Bitcoin

**Auditoría de la restricción, la dependencia entre cuantiles y la calibración · 19 de diciembre de 2026**

Con los cuantiles archivados de AS_M2-L, ninguna corrección multiplicativa acotada a ±10 % puede evitar el rechazo al 5 % de la prueba DQ asintótica al 99 % en las 352 fechas de 2026. Esto incluye reglas que cambien libremente de peso cada día. El resultado describe este conjunto histórico y esta prueba. No establece un tope óptimo ni un límite universal para los LLM.

[Tablas, figuras y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/auditoria_limite) · [Comparación original](residual_pool.md)

## Alcance y separación temporal

Se mantuvieron los pronósticos de CAViaR congelados. Se usaron 365 fechas de 2025 para 182 problemas auxiliares de programación lineal de los correctores. Se reconstruyeron los 13 ajustes originales a radio 0,10 y se verificaron sus pérdidas y coeficientes. Los nueve centrales corresponden a tres representaciones por tres reglas. Los otros cuatro son el corrector financiero y tres señales históricas con filtro modal.

En las 352 fechas del 1 de enero al 18 de diciembre de 2026 se diagnosticaron los pronósticos ya existentes y los límites matemáticos de los ajustes. No se evaluaron nuevos radios ni se seleccionó una alternativa por su pérdida en 2026. El diagnóstico retrospectivo de cruces para radios hipotéticos es una cota algebraica. No se accedió a 2027, ni se ejecutaron LLM, Colab o una nueva estimación de CAViaR.

El modelo M0 usa mercado. M2-L añade volumen, diccionario y TF-IDF al diseño simétrico. AS_M2-L es la base asimétrica con esas variables léxicas de la comparación residual. El contraste entre M0 y AS_M2-L cambia tanto el diseño financiero como los controles textuales y no identifica un efecto causal del texto.

## 1. Cuál es el coste del límite de 0,10

Con s como estado de volatilidad rezagada, u como señal escalada y limitada a [−1,1] y H = (s,u,su), el corrector multiplica ambos cuantiles negativos por 1 + Hθ. El vector θ = (a,b,c) satisface |a|+|b|+|c| ≤ r. La función V(r) es la pérdida cuantílica conjunta mínima de calibración, sumada en los dos niveles y dividida por 365. La pérdida de un error e es max(αe,(α−1)e), con α igual a 0,05 o 0,01.

**Una solución en el borde no prueba por sí sola que ampliarlo resulte útil.** Se calculó también el precio sombra. Si B tiene filas qH, e es el error base y v es la variable dual con α−1 ≤ v ≤ α, el dual maximiza (eᵀv − r‖Bᵀv‖∞)/365. Por convexidad, V es no creciente y convexa. El ahorro marginal es ‖Bᵀv‖∞/365 donde existe derivada. Se comprobó la igualdad de objetivos primal y dual y se contrastaron las pendientes por ambos lados de 0,10 con paso 0,00001.

Todas las restricciones están activas y los precios son positivos. El optimizador todavía puede reducir la pérdida de ajuste moviéndose hacia fuera. El radio limita la norma de los coeficientes. No obliga a modificar cada pronóstico un 10 %.

| Corrector | Precio sombra | Ahorro a 0,11 | Ahorro a 0,20 | Norma sin límite |
|---|---:|---:|---:|---:|
| TF-IDF Mean | 0,01035 | 0,030 % | 0,285 % | 1,031 |
| TF-IDF Attention | 0,00903 | 0,027 % | 0,191 % | 0,585 |
| TF-IDF Cross | 0,00967 | 0,029 % | 0,063 % | 0,189 |
| Llama Mean | 0,01181 | 0,035 % | 0,348 % | 1,139 |
| Llama Attention | 0,01676 | 0,050 % | 0,463 % | 0,936 |
| Llama Cross | 0,01035 | 0,030 % | 0,287 % | 1,028 |
| Gemma Mean | 0,04195 | 0,125 % | 1,161 % | 0,860 |
| Gemma Attention | 0,03896 | 0,106 % | 0,776 % | 1,187 |
| Gemma Cross | 0,02039 | 0,060 % | 0,604 % | 0,901 |

Los ahorros son reducciones relativas de V frente a 0,10 **en los mismos datos de calibración**. El precio está en unidades de pérdida por unidad de radio. La solución libre solo sirve de referencia matemática. Cuatro de las nueve normas libres exceden uno, lo que elimina la garantía general de factor positivo. La variante histórica de TF-IDF incluso alcanza un factor negativo en 2025. No se recomienda eliminar la restricción.

![Perfil del radio](../results/var_btc_cpu/m2_2025/auditoria_limite/limite.svg)

## 2. Qué implica compartir el mismo ajuste

La razón de los cuantiles corregidos permanece idéntica a la de los cuantiles base cuando el factor es común. Se mantuvo r = 0,10 y se comparó el mínimo conjunto con dos mínimos separados en 2025. La separación permite seis coeficientes en lugar de tres. Una mejora dentro de muestra es esperable por anidamiento.

| Representación | Agregación | Ahorro al 95 % | Ahorro al 99 % | Ahorro conjunto |
|---|---|---:|---:|---:|
| TF-IDF | Mean | 0,817 % | 0,000 % | 0,628 % |
| TF-IDF | Attention | 0,574 % | 0,584 % | 0,576 % |
| TF-IDF | Cross | 0,544 % | 0,495 % | 0,532 % |
| Llama | Mean | 0,006 % | 2,536 % | 0,608 % |
| Llama | Attention | 0,000 % | 2,717 % | 0,649 % |
| Llama | Cross | 0,834 % | 0,000 % | 0,641 % |
| Gemma | Mean | 0,000 % | 0,957 % | 0,226 % |
| Gemma | Attention | 0,000 % | 1,696 % | 0,403 % |
| Gemma | Cross | 0,000 % | 1,758 % | 0,417 % |

![Pérdida por nivel](../results/var_btc_cpu/m2_2025/auditoria_limite/separacion.svg)

**La mejora al 99 % procede de la variable financiera de la corrección.** Los nueve ajustes individuales de esa cola tienen a = 0,10 y b = c = 0. El corrector usa solo s. La base conserva TF-IDF. Para Gemma al 95 %, las tres soluciones tienen a = c = 0 y b = 0,10. Ocho de nueve productos internos entre los gradientes de las dos pérdidas en el origen son negativos. Las direcciones de descenso iniciales entran en conflicto en esos casos. En todos, la distancia L1 entre las dos soluciones individuales es 0,20, máxima posible al radio definido.

Se certificó el vértice al 99 % por la desigualdad −g_a > max(|g_b|, |g_c|) para el gradiente de la pérdida en dicho punto, sin empates de residuos. Así, cualquier desplazamiento factible no nulo tiene derivada positiva. Al retirar individualmente cada fecha de 2025, ocho de las nueve variantes mantienen este certificado en las 365 omisiones. Gemma Mean pierde la optimalidad al retirar una de las seis excepciones base. El diagnóstico mantiene fijos escalado y diseño.

### Condición para evitar cruces

Para magnitudes A = |q₉₉| y B = |q₉₅| con A > B, dos ajustes independientes en [1−r,1+r] conservan el orden si A(1−r) ≥ B(1+r). El radio seguro por fecha es (A−B)/(A+B). El mínimo de AS_M2-L fue 0,115823 en 2025 y 0,143068 en 2026. Por tanto, 0,10 permite separar cuantiles sin cruces en las fechas observadas. Con 0,20 se perdería esa garantía en 74 de 717 fechas. Son fechas vulnerables, no cruces observados. Con un factor común positivo el orden se conserva automáticamente. Para otras fechas se debe verificar o imponer el orden.

## 3. Qué problema existía antes de la corrección

| Base | Periodo | Excepciones 95 % | p DQ 95 % | Excepciones 99 % | p DQ 99 % |
|---|---|---:|---:|---:|---:|
| M0 | 2025 | 16 | 0,927 | 4 | 0,999 |
| M0 | 2026 | 17 | 0,251 | 5 | 0,00293 |
| M2-L | 2025 | 22 | 0,932 | 5 | 0,306 |
| M2-L | 2026 | 20 | 0,000118 | 6 | 0,000020 |
| AS_M2-L | 2025 | 21 | 0,497 | 6 | 0,295 |
| AS_M2-L | 2026 | 21 | 0,486 | 6 | 0,000050 |

El modelo exclusivo de mercado también presenta rechazo DQ al 99 % en 2026. El problema precede a la corrección residual. En las 717 fechas juntas, M0 da p = 0,110 y AS_M2-L da 0,0183 al 99 %. La conclusión depende del periodo.

**Cantidad y concentración de las excepciones.** AS_M2-L presenta seis excepciones al 99 % en cada periodo. En 2026 se esperaban 3,52. La cobertura observada fue 98,30 %. El test binomial bilateral da p = 0,173, Kupiec 0,227, independencia de primer orden 0,081 y cobertura condicional 0,105. La prueba DQ incluye constante, cuantil y cuatro rezagos de las excepciones centradas. El estadístico de 29,47 se descompone por proyecciones sucesivas en 1,84 de constante, 2,84 adicionales del cuantil y 24,78 adicionales de los rezagos. El reparto depende del orden. En 2025 los rezagos añaden 0,44.

En 2026 hubo dos pares de excepciones con distancia entre uno y cuatro días frente a ninguno en 2025. Condicionando a seis posiciones uniformes sin reemplazo bajo independencia, la probabilidad de dos o más pares es 0,03421. Con n fechas y k excepciones, las configuraciones con cero pares son C(n−4(k−1), k). Las de un solo par son (k−1) por la suma de C(n−j−4(k−2), k−1) para j de 1 a 4. Se resta la proporción de ambas clases de uno. El cálculo exacto concuerda con la simulación de 100.000 secuencias (0,03317). Es un diagnóstico exploratorio de agrupamiento, distinto del valor p de DQ y sin ajuste por búsquedas múltiples. La escasez de excepciones aconseja cautela con las distribuciones asintóticas.

## 4. Por qué el margen de ±10 % impide resolver DQ en 2026

Para q negativo y r = 0,10, cualquier pronóstico admisible está entre 1,10q y 0,90q. Si el retorno es inferior a 1,10q, la excepción es inevitable. Si es mayor o igual que 0,90q, no puede aparecer una excepción. Para un diseño particular el radio realizable puede ser aún menor, acotado por 0,10 por la norma infinita de la fila de covariables.

De las seis excepciones al 99 %, cinco son inevitables y una podría desaparecer. En otros dos días podría aparecer una excepción adicional. Con solo tres fechas variables hay como máximo ocho secuencias. Se enumeraron todas, incluso las que podrían ser inalcanzables con un único vector de coeficientes. No se optimizaron pronósticos con retornos de evaluación.

Para cada secuencia se proyectan los indicadores centrados de los últimos 348 días sobre constante y cuatro rezagos. Dividimos la suma de cuadrados proyectada por 0,01 × 0,99. Añadir la columna del cuantil al espacio de proyección nunca disminuye ese estadístico. Así se obtiene una cota inferior válida aunque cambien todos los cuantiles admisibles.

**La menor cota fue 15,716.** Supera el valor crítico 12,592 de una χ² con seis grados de libertad al 5 %. El mayor p asintótico posible queda acotado por 0,01537. Usar menos grados de libertad por deficiencia de rango no eleva ese valor crítico. Esta demostración corresponde a la regla DQ archivada, con cuatro rezagos y reinicio anual. No sustituye una calibración exacta de su distribución en muestras pequeñas.

![Cotas para las ocho secuencias](../results/var_btc_cpu/m2_2025/auditoria_limite/envolvente.svg)

## Decisión científica

Mantener intactos los resultados y distinguir dos objetivos. Separar cuantiles elimina una restricción de forma y reduce la pérdida de calibración. Por sí solo, con ±10 %, no puede resolver el rechazo DQ observado. Elevar el radio tampoco garantiza generalización. La prioridad metodológica es revisar la respuesta financiera a agrupamientos de pérdidas y la amplitud admisible de la corrección bajo un protocolo futuro, con un control financiero explícito por cuantil. Solo después resultaría interpretable volver a medir el valor adicional del texto. Ningún radio nuevo queda seleccionado en esta auditoría.
