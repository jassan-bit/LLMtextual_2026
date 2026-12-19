# ¿Cuánto aporta el texto cuando se iguala la persistencia?

**Al 99 %, Qwen y Llama redujeron la pérdida estimada en 0,617 % y 0,306 % frente a TF-IDF con la misma persistencia. Gemma aumentó la pérdida en 0,644 %.** Los tres intervalos del 95 % incluyen cero. La ventaja puntual que Gemma mostraba con selección propia depende de tres meses en los que cambió la persistencia.

![Resultados del VaR de Bitcoin al 99 %](../results/var_btc_cpu/m2_2025/persistencia/interaccion.svg)

## Comparación que mantiene fija la dinámica financiera

Se usaron los [pronósticos archivados](comparacion_asx.md) de un día para Bitcoin, desde el 1 de enero de 2025 hasta el 18 de diciembre de 2026. La referencia M2-L incorpora mercado, volumen de noticias, diccionario y TF-IDF. Cada extensión añade una señal de un LLM. Igualar la persistencia significa aplicar el mismo valor de ρ en cada mes, aunque este pueda cambiar de un mes al siguiente. Los demás coeficientes corresponden a los ajustes archivados de cada especificación.

| VaR | LLM | Ganancia con ρ de M2-L | IC del 95 % | Selección adicional de ρ en puntos porcentuales | Ganancia total |
|---|---|---:|---:|---:|---:|
| 95 % | Qwen | −0,014 % | −0,447 a +0,431 % | 0 | −0,014 % |
| 95 % | Llama | +0,008 % | −0,381 a +0,473 % | 0 | +0,008 % |
| 95 % | Gemma | −0,203 % | −0,817 a +0,398 % | +0,328 | +0,125 % |
| 99 % | Qwen | +0,617 % | −0,289 a +1,613 % | 0 | +0,617 % |
| 99 % | Llama | +0,306 % | −0,342 a +1,029 % | 0 | +0,306 % |
| 99 % | Gemma | −0,644 % | −2,095 a +0,812 % | +1,527 | +0,884 % |

Los resultados se redondean después de sumar. La ganancia positiva representa menor pérdida cuantílica. El contraste con ρ compartido estima la contribución predictiva de incorporar la señal y sus coeficientes asociados. No identifica causalidad ni aísla la semántica de todas las demás características del embedding.

## Por qué cambia la conclusión para Gemma

En junio, octubre y noviembre de 2026, Gemma seleccionó 0,50 y el control eligió 0,80. En las otras 626 fechas ambos usaron la misma persistencia. Los archivos guardados incluyen las cuatro combinaciones necesarias en esos 91 días.

| VaR 99 %, 91 días | TF-IDF | TF-IDF con Gemma | Excepciones por modelo |
|---|---:|---:|---:|
| Pérdida media con ρ = 0,50 | 0,057129 | 0,055596 | 0 |
| Pérdida media con ρ = 0,80 | 0,067978 | 0,066820 | 1 |

Gemma redujo ligeramente la pérdida dentro de esos tres meses con ambas persistencias. Cambiar de 0,80 a 0,50 redujo más la pérdida, incluso en el control sin Gemma. En los otros 626 días, Gemma aumentó la pérdida en 0,883 % respecto del control de ese periodo. El resultado de los 91 días se apoya en muy pocas excepciones. No permite recomendar 0,50 como regla universal.

Al 99 % el cambio de persistencia de Gemma aportó +1,180 puntos en junio, −0,090 en octubre y +0,438 en noviembre, relativos a las 717 fechas. Si se retira junio solo del cálculo de pérdidas, la ganancia total de Gemma pasa de +0,884 % a −0,538 %. Esto mide influencia y conserva todos los ajustes originales.

## Dos órdenes para separar señal y persistencia

Sea B la pérdida media de TF-IDF con su calendario, U la del LLM con el calendario de TF-IDF, C la de TF-IDF con el calendario del LLM y T la del LLM con su calendario. Cada diferencia se multiplica por 100/B. El ahorro B−T puede obtenerse cambiando primero el texto, (B−U)+(U−T), o primero la persistencia, (B−C)+(C−T). Para reconstruir C se usó el pronóstico guardado FIJO de TF-IDF en las 91 fechas discordantes y el control habitual en las demás. Se verificó que el calendario de FIJO coincide con el de Gemma en esas 91 fechas.

| Gemma al 99 % | Texto | Persistencia | Total |
|---|---:|---:|---:|
| Texto primero | −0,644 | +1,527 | +0,884 |
| Persistencia primero | −0,593 | +1,476 | +0,884 |
| Promedio de ambos órdenes (Shapley) | −0,618 | +1,502 | +0,884 |

La interacción entre añadir Gemma y pasar al calendario elegido por Gemma es +0,051 puntos, con intervalo de −0,617 a +0,567. Al promediar los órdenes, los intervalos del texto [−2,015, +0,708] y de la persistencia [−0,199, +4,771] incluyen cero. Al 95 %, el reparto es −0,196 y +0,322 puntos, respectivamente. Es una atribución contable condicionada a los ajustes observados. El propio texto puede influir en la selección de ρ.

## ¿Cambia el aporte bajo otro calendario común?

Qwen y Llama eligieron el mismo ρ que el control en los 24 meses. Ello elimina la diferencia por selección propia, pero no demuestra que la señal sea insensible a ρ. Se contrastaron dos calendarios comunes para todos los modelos asimétricos. El primero usa la persistencia elegida por el control asimétrico y el alternativo la elegida por el control simétrico. Difieren en nueve meses. Las pendientes se mantienen asimétricas en ambos diseños.

| Aporte al 99 % en puntos, base común B | Calendario asimétrico | Calendario alternativo | Diferencia e IC del 95 % |
|---|---:|---:|---:|
| Qwen | +0,617 | +0,133 | +0,484 [−0,149 a +1,217] |
| Llama | +0,306 | +0,313 | −0,006 [−0,417 a +0,390] |
| Gemma | −0,644 | +1,041 | −1,685 [−6,340 a +1,349] |

La interacción con el calendario alternativo difiere de la interacción con la selección propia. La primera cambia la persistencia de ambos competidores durante nueve meses. La segunda estudia el cambio de tres meses específico de Gemma. Ninguna interacción ofrece evidencia concluyente al nivel del 5 %.

## Estabilidad y límites

Con la persistencia de M2-L, Qwen pasó de −0,076 % en 2025 a +1,164 % en el tramo observado de 2026. Llama pasó de −0,062 % a +0,597 % y Gemma de −1,173 % a −0,225 %. Al omitir cada mes por separado, el aporte de Qwen al 99 % quedó entre +0,160 % y +0,718 %. El intervalo de omisiones es una sensibilidad descriptiva, no un intervalo de confianza.

Se usaron 5.000 remuestreos circulares pareados con semilla 20261218 y bloques de 14 días, más sensibilidades de 7 y 28 días. Se mantuvieron juntas las pérdidas del mismo día y se recalculó el denominador en cada réplica. Todos los intervalos del componente textual con persistencia común abarcan cero en las tres longitudes. El componente de selección de Gemma al 99 % cuando el texto entra primero excluye cero solo con siete días [0,064, 4,240]. Con 14 días da [−0,063, 4,534] y con 28 días [−0,094, 4,484]. No se corrigió por comparaciones múltiples.

No se reestimaron modelos ni se repitió la selección de persistencia en las réplicas. La incertidumbre se refiere a los pronósticos disponibles. Una implementación independiente reprodujo 324 filas y 36 contrastes históricos. Se preservaron las 717 fechas y la reserva de 2027.

**Decisión científica.** Mantener TF-IDF como referencia y el contraste con persistencia común como medida principal del aporte textual. La estimación puntual más favorable al 99 % bajo ese control corresponde a Qwen, pero su cambio de signo anual y la amplitud del intervalo desaconsejan declarar un ganador. No se modifica el protocolo.

[Código, tablas y reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/persistencia)
