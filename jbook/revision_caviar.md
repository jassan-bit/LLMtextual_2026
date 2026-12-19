# VaR de Bitcoin tras una pérdida extrema

**La primera alternativa que conviene evaluar es el CAViaR de pendiente asimétrica con persistencia común.** Permite averiguar si una caída debería modificar el pronóstico más que una subida del mismo tamaño. Si la pregunta es cuánto dura esa reacción, hay que evaluar la persistencia por separado. La literatura no permite asegurar una mejora de antemano.

## Qué necesitamos explicar

La [auditoría del VaR al 99 %](dq99.md) encontró 11 excepciones comunes a los cuatro modelos en 717 fechas. En cada variante, el VaR aumentó en magnitud después de las 11 excepciones y retrocedió al segundo día en 10 ocasiones. En enero de 2026 hubo otra excepción al moderarse el ajuste. En diciembre hubo otra al día siguiente, aun con un límite ampliado.

Dos episodios influyentes justifican investigar el mecanismo, pero no bastan para elegir un régimen. La tasa de excepciones fue parecida en volatilidad previa alta (2/124) y en el resto (9/593). El conteo de brechas cortas tampoco fue concluyente por sí solo. Seleccionar ahora un umbral que separe esos dos episodios introduciría sesgo de selección.

## Evidencia que más se aproxima al proyecto

En Bitcoin denominado en yuanes entre 2013 y 2017, [Li y colaboradores (2022)](https://doi.org/10.1080/1540496X.2021.1873127) reservaron 300 observaciones para prueba. La tabla 1, panel A, del [manuscrito](https://researchportal.port.ac.uk/files/26917731/Re_examining_Bitcoin_volatility.pdf) presenta estos resultados para la cola del 1 %.

| CAViaR | Excepciones fuera de muestra | p de la prueba DQ |
|---|---:|---:|
| Valor absoluto simétrico | 1,333 % | 0,842 |
| Pendiente asimétrica | 1,333 % | 0,816 |
| GARCH indirecto | 2,000 % | 0,194 |
| Adaptativo | 12,000 % | 0,000 según redondeo |

El empate de las dos primeras variantes equivale a cuatro excepciones por modelo. Una tasa idéntica puede ocultar fechas y pérdidas cuantílicas distintas. La tabla no permite elegir por pérdida cuantílica, y un valor p mayor no establece superioridad predictiva. El activo cotiza en otra moneda y el periodo precede al nuestro.

[Kwon (2021)](https://doi.org/10.1186/s40854-021-00297-3) estudia 30 factores del VaR de Bitcoin al 95 % y 99 % con especificaciones simétricas y asimétricas. Sus ecuaciones 2 y 3 muestran cómo incorporar covariables rezagadas. Es un precedente para conservar los controles económicos mientras se cambia la respuesta del mercado. No evalúa el aporte de embeddings frente a TF-IDF.

## Tres mecanismos diferentes

Sea $r_t$ el retorno logarítmico porcentual y $q_{\alpha,t}$ su cuantil inferior previsto al cierre anterior. Expresamos el riesgo como magnitud positiva $V_{\alpha,t}=-q_{\alpha,t}$, con $\alpha$ igual a 0,01 o 0,05. El vector $x_{t-1}$ reúne controles disponibles antes del pronóstico. Omitimos el subíndice del cuantil en las ecuaciones siguientes.

### 1. Pendiente asimétrica y tamaño de la reacción

El [motor vigente](https://github.com/jassan-bit/LLMtextual_2026/blob/d4bf148eb9012825ae666635be8bef13f919217d/results/var_btc_cpu/m2_2025/operativo/motor.py) emplea el valor absoluto del retorno previo. Una adaptación de [Engle y Manganelli (2004)](https://doi.org/10.1198/073500104000000370) al diseño textual sería

$$
V_t=c+\rho V_{t-1}+b_+ \max(r_{t-1},0)+b_-\max(-r_{t-1},0)+\gamma^\top x_{t-1}.
$$

La igualdad $b_+=b_-$ recupera la respuesta simétrica. Para movimientos de igual magnitud $u$, la diferencia entre caída y subida al día siguiente es $(b_--b_+)u$. Si todo lo posterior se mantiene igual, al segundo día queda $\rho(b_--b_+)u$. Cambia la amplitud, mientras la fracción que permanece es la misma. No conviene imponer de antemano cuál pendiente es mayor.

**Compatibilidad matemática.** Con $\rho$ fijo en la rejilla actual, la recursión sigue siendo lineal en los demás parámetros. Se añade una pendiente por cuantil. El diseño necesitaría el retorno con signo, porque el valor absoluto almacenado no permite recuperarlo. Para preservar $V_{1\%}\ge V_{5\%}\ge0$ con persistencia común no negativa bastaría ordenar las condiciones iniciales, imponer las restricciones de nivel en los vértices del dominio textual y ordenar las pendientes de cada rama por separado, con pendientes no negativas. Son condiciones suficientes. La identificación requiere verificar rango y soporte de ambas ramas en cada ventana.

### 2. Adaptive CAViaR y memoria de las excepciones

En la convención de pérdidas positivas, una forma equivalente de la regla suavizada original es

$$
V_t=V_{t-1}+\eta\left[\frac{1}{1+\exp\{G(r_{t-1}+V_{t-1})\}}-\alpha\right],\qquad \eta,G>0.
$$

En el límite de transición abrupta, una excepción aumenta el VaR en $0{,}99\eta$ al 99 % y un día sin excepción lo reduce en $0{,}01\eta$. Sin otras excepciones, hacen falta 99 reducciones para compensar una subida en esa versión límite. Un exceso pequeño y uno enorme reciben el mismo salto en el límite. La versión suave modifica esta aritmética.

El modelo original fija en uno el coeficiente del nivel previo y la actualización depende del propio pronóstico. No equivale a elegir otra persistencia de la rejilla actual. Su implementación exigiría revisar la optimización y el orden entre cuantiles. En el estudio original, la variante adaptativa también rindió peor al 1 % en los activos analizados. Su utilidad aquí sería contrastar la memoria de los errores. Los datos actuales no establecen que falte reacción inicial.

### 3. Cuantiles que cambian con el estado del mercado

| Familia | Estado y evidencia | Implicación para Bitcoin |
|---|---|---|
| Umbral observable | [Chen y colaboradores (2012)](https://doi.org/10.1016/j.ijforecast.2011.12.004) combinan CAViaR por umbrales y rango intradía en índices y divisas. | Cambiar a la vez el régimen y la información intradía impediría aislar el efecto del régimen. |
| Transición suave | [Hubner y Čížek (2019)](https://doi.org/10.1093/ectj/utz009) ponderan dos regímenes mediante una función continua y estudian DAX y USD/GBP. | Permite investigar duración sin imponer un salto brusco al cruzar un percentil. |
| Estado latente | [Liu (2016)](https://doi.org/10.1111/stan.12091) modela cambios de localización y escala en autorregresión cuantílica e incluye retornos del S&P 500. | Exige inferir el estado con la información disponible al pronosticar. Las probabilidades suavizadas con datos futuros contaminarían la evaluación. |
| Evidencia indirecta en Bitcoin | [Ardia, Bluteau y Rüede (2019)](https://doi.org/10.1016/j.frl.2018.08.009) encuentran ventajas de MSGARCH sobre GARCH de régimen único para VaR a un día. | Cambia la dinámica de volatilidad. El resultado no demuestra superioridad de un CAViaR con estados latentes. |

Una alternativa restringida para investigar la duración sería $\rho_t=(1-w_{t-1})\rho_0+w_{t-1}\rho_1$, con $w_{t-1}$ entre cero y uno calculado solo con datos pasados. Es una propuesta para este proyecto. Si pesos y persistencias se fijan previamente, se conserva la linealidad en las pendientes mediante recursión, aunque el filtro actual de coeficiente constante tendría que cambiar. Una persistencia común a ambos cuantiles, acotada por debajo de uno y no negativa, facilita conservar el orden y el decaimiento. Si se estiman umbral y velocidad, hay mayor complejidad y esos parámetros dejan de estar identificados cuando ambos regímenes coinciden.

## Cómo proteger la pregunta sobre el LLM

1. **Aislar la respuesta de mercado.** Comparar en el futuro M2-L simétrico con M2-L asimétrico. Mantener controles, calendario, límites, selección mensual y función de pérdida. Para aislar la pendiente, contrastar también con la misma persistencia.
2. **Separar la duración.** Si persiste una deficiencia tras pérdidas próximas, estudiar una sola variación de persistencia predefinida. Evitar seleccionar umbrales por los episodios de enero y diciembre.
3. **Medir la contribución textual dentro de cada arquitectura.** La diferencia relevante es la pérdida de M2-L menos la de cada extensión con Qwen, Llama o Gemma bajo idéntica dinámica. Si todos mejoran por igual al cambiar CAViaR, esa mejora pertenece al componente financiero.
4. **Mantener la evaluación temporal.** Usar pérdida cuantílica pareada como criterio principal, cobertura, independencia y DQ como diagnósticos. Con once excepciones, revisar la sensibilidad de los valores p y evitar interpretar cuatro secuencias idénticas como réplicas. Cualquier modificación posterior debe documentarse por separado del protocolo congelado antes de consultar la reserva.

Esta revisión no cambia el protocolo, los pronósticos ni los modelos. La ventana de 2027 permanece reservada.

## Fuentes y alcance

[Procedimiento de búsqueda y matriz](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/revision_caviar) · [BibTeX](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/revision_caviar/referencias.bib)

- Engle, Robert F. & Manganelli, Simone (2004). [CAViaR: Conditional Autoregressive Value at Risk by Regression Quantiles](https://doi.org/10.1198/073500104000000370). *Journal of Business & Economic Statistics*.
- Li, Zhenghui & Dong, Hao & Floros, Christos & Charemis, Athanasios & Failler, Pierre (2022). [Re-examining Bitcoin Volatility: A CAViaR-based Approach](https://doi.org/10.1080/1540496X.2021.1873127). *Emerging Markets Finance and Trade*.
- Kwon, Ji Ho (2021). [On the factors of Bitcoin’s value at risk](https://doi.org/10.1186/s40854-021-00297-3). *Financial Innovation*.
- Chen, Cathy W. S. & Gerlach, Richard & Hwang, Bruce B. & McAleer, Michael (2012). [Forecasting Value-at-Risk using nonlinear regression quantiles and the intra-day range](https://doi.org/10.1016/j.ijforecast.2011.12.004). *International Journal of Forecasting*.
- Hubner, Stefan & Čížek, Pavel (2019). [Quantile-based smooth transition value at risk estimation](https://doi.org/10.1093/ectj/utz009). *The Econometrics Journal*.
- Liu, Xiaochun (2016). [Markov switching quantile autoregression](https://doi.org/10.1111/stan.12091). *Statistica Neerlandica*.
- Ardia, David & Bluteau, Keven & Rüede, Maxime (2019). [Regime changes in Bitcoin GARCH volatility dynamics](https://doi.org/10.1016/j.frl.2018.08.009). *Finance Research Letters*.
