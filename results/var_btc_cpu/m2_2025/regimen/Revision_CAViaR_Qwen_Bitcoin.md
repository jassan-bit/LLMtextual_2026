# ¿Cambia el aporte de las noticias al VaR de Bitcoin cuando aumenta la volatilidad?

**Revisión dirigida del componente textual · 18 de diciembre de 2026**

La hipótesis de un efecto dependiente del mercado es plausible. El resultado histórico también es compatible con una dinámica de volatilidad insuficiente, una señal textual ruidosa o información ya recogida por el precio. La evidencia actual no permite elegir entre esas explicaciones.

## Punto de partida

En la [comparación de 717 fechas](https://github.com/jassan-bit/LLMtextual_2026/blob/90e4e466967909d803485ffa544eb2989ad7e524/jbook/caviar_exploratorio.md), M2-Q tuvo una ganancia frente a M2-L de −0,50 % al 95 % y +0,64 % al 99 %. Los dos intervalos incluyeron cero. En los 109 días finales, incluso M0 tuvo diez excepciones al 95 %, frente a 5,45 esperadas. El problema compartido de cobertura exige controlar primero la dinámica financiera.

El [motor utilizado](https://github.com/jassan-bit/LLMtextual_2026/blob/90e4e466967909d803485ffa544eb2989ad7e524/results/var_btc_cpu/m2_2025/operativo/motor.py) ya admite persistencia y una respuesta al valor absoluto del retorno. El coeficiente del texto se reestima cada mes y puede diferir por cuantil. Dentro del mes, para una unidad de señal escalada y dentro de los límites de recorte, su efecto directo es constante. La especificación tampoco distingue una subida de una caída de igual tamaño en el término de mercado.

## Qué respalda la literatura

Revisión narrativa dirigida de artículos, resúmenes editoriales y manuscritos accesibles. Se buscaron combinaciones de Bitcoin, news sentiment, conditional quantiles, smooth transition, volatility regimes, VaR forecasting y conditional predictive ability. Se priorizaron estudios de Bitcoin, métodos de cuantiles y comparaciones predictivas. No se estimó un efecto conjunto ni se realizó una revisión sistemática exhaustiva.

| Fuente | Resultado o método pertinente | Límite para esta investigación |
|---|---|---|
| [Engle y Manganelli (2004), CAViaR](https://doi.org/10.1198/073500104000000370) | La dinámica del cuantil admite pendientes distintas para retornos positivos y negativos. | La asimetría de precios es una explicación competidora de cualquier mejora atribuida al texto. |
| [Hubner y Čížek (2019), The Econometrics Journal](https://doi.org/10.1093/ectj/utz009) | Combinan dos regímenes del cuantil mediante una transición suave y una medida de volatilidad. | Ofrece un precedente metodológico. La interacción simple propuesta abajo es una adaptación propia. |
| [Ardia, Bluteau y Rüede (2019), Finance Research Letters](https://doi.org/10.1016/j.frl.2018.08.009) | En Bitcoin, su GARCH con cambios de régimen mejora el VaR a un día frente a especificaciones de régimen único. | La ganancia puede proceder enteramente del mercado. |
| [Maciel (2021), International Journal of Finance & Economics](https://doi.org/10.1002/ijfe.2043) | Compara GARCH de uno y varios regímenes en seis criptomonedas y encuentra ventajas para VaR y ES. | Ni el método ni el contraste aíslan información de titulares. |
| [Lyócsa et al. (2020), Journal of Economic Dynamics and Control](https://doi.org/10.1016/j.jedc.2020.103980) | Los ataques a plataformas tienen especial relevancia en cuantiles altos de la volatilidad de Bitcoin. | Un cuantil alto de volatilidad es distinto de una pérdida futura en la cola inferior del retorno. |
| [Rognone, Hyde y Zhang (2020), International Review of Financial Analysis](https://doi.org/10.1016/j.irfa.2020.101462) | La reacción intradía de Bitcoin al sentimiento cambia según el tipo de noticia y los periodos de burbuja. | Una reacción contemporánea puede haberse incorporado al precio antes del corte diario. |
| [Shi, Ho y Liu, International Review of Economics & Finance](https://doi.org/10.1016/j.iref.2015.12.003) | En acciones del S&P 100 el sentimiento específico de empresa resultó más relevante para la persistencia de volatilidad en calma. | El signo de la interacción con estrés debe quedar abierto. La frecuencia y el mercado son distintos. |
| [Kang et al. (2024), Procedia Computer Science](https://doi.org/10.1016/j.procs.2024.08.258) | Usan ChatGPT con titulares de Bitcoin y reportan mejoras de predicción de riesgo con KNN y VaR simulado. | Estiman un objetivo distinto del cuantil observado validado por pérdida cuantílica. El resultado no establece superioridad frente a TF-IDF. |
| [Oliveira, Felix y Rodrigues (2026), Brazilian Review of Finance](https://doi.org/10.12660/rbfin.v24n1.2026.97569) | En Bitcoin, la selección retuvo una escala no lineal basada en retornos y descartó sentimiento. La menor pérdida conjunta VaR–ES no implicó superioridad estadística sobre GARCH. | La pérdida conjunta y las señales difieren de las nuestras. Es evidencia para reforzar el control de mercado. |
| [Giacomini y White (2006), Econometrica](https://doi.org/10.1111/j.1468-0262.2006.00718.x) | La capacidad predictiva relativa puede depender de información conocida al emitir el pronóstico. | El resultado clásico con ventana de estimación acotada requiere revisión antes de aplicarse a nuestra ventana expansiva. |

## Primera comprobación propuesta sin reestimar modelos

Para cada fecha t usar las pérdidas ya archivadas al 5 %. Definir d(t) = QL de M2-L menos QL de M2-Q. Un valor positivo favorece a Qwen. Como indicador observable de estrés propongo la desviación estándar muestral de los 20 retornos cerrados hasta t−1. Convertirla en S(t−1), su rango percentil respecto a las volatilidades anteriores hasta t−2, entre cero y uno. Para empates usar medio peso. La ventana de 20 días es una decisión metodológica propuesta y no se ha optimizado.

1. Describir d(t) frente a S(t−1), preservando los días sin noticias. Mostrar por separado el cuartil superior del estado y los tres inferiores, con fechas, excepciones, días con señal, concentración por medio y aporte de los episodios extremos. Determinar el estado por información pasada, nunca por el retorno que se pronostica.
2. Calcular la diferencia media de pérdidas en estrés y fuera de estrés, y su contraste directo. Remuestrear conjuntamente series y etiquetas en bloques cronológicos de 14 días, con sensibilidades de 7 y 28. Presentar incertidumbre descriptiva dada la reutilización de datos. Una diferencia significativa en un grupo y no significativa en otro no prueba que los efectos difieran.
3. Revisar si el resultado cambia al retirar cada episodio por separado, si refleja la concentración de Bitcoin.com o NewsBTC y si aparece también con el placebo de siete días. Verificar el comportamiento de M0 antes de atribuir el patrón al lenguaje.

El diagnóstico mide cuándo ganaron los modelos aditivos ya estimados. Una interacción todavía podría mejorar la predicción aunque las diferencias históricas aparezcan planas. No usar este diagnóstico para escoger retrospectivamente la mejor ventana, la fuente o el sentido del efecto.

## Segunda comprobación propuesta si se justifica explorar otra especificación

Sea B el componente común con intercepto, cuantil rezagado, retorno absoluto, volumen y diccionario. Sea X la señal prospectiva de TF-IDF o de Qwen construida con el mismo filtro. Probar la ecuación

    q(a,t) = B(a,t) + δ(a) S(t−1) + β(a) X(t−1) + γ(a) X(t−1) S(t−1).

El efecto marginal sobre el cuantil de retorno es β + γS. Como la puntuación positiva representa deterioro y el VaR se expresa como −q, un γ negativo intensificaría el efecto adverso al subir el estrés. No imponer el signo. Para distinguir componentes, la secuencia propuesta es la siguiente.

| Comparación | Qué permite atribuir |
|---|---|
| B + S frente a B | Mejora obtenida solo por modelar el estado del mercado. |
| B + S + X frente a B + S | Contribución de la señal aditiva con el mismo control de volatilidad. |
| B + S + X + SX frente a B + S + X, por separado para cada representación | Ganancia de permitir una pendiente dependiente del estado. |
| Qwen interactivo frente a TF-IDF interactivo | Ganancia relativa de sustituir la representación con igual complejidad. |
| B + S + L + SL + Q + SQ frente a B + S + L + SL | Aporte incremental de Qwen cuando se retiene TF-IDF. Solo plantearlo con rango y soporte suficientes. |

Con S observable y prefijado, el producto es una columna conocida. Puede conservarse la programación lineal para cada persistencia. Definir X escalada y recortada antes del producto. Para impedir cruces, comprobar las restricciones conjuntas de q05 y q01−q05 en los vértices de S en {0,1} y X en {−1,1}, imponiendo SX = S por X en cada vértice. La función es afín en cada variable por separado. Mantener también los demás vértices y restricciones de pendiente. Revisar la condición numérica y la variación de SX tras controlar S y X. La columna de interacción no debe recortarse ni reescalarse independientemente sin adaptar las restricciones.

## Decisión

La bibliografía respalda investigar la dependencia del estado y exige un control financiero comparable. La evidencia revisada no permite afirmar que Qwen funcione mejor durante crisis. Priorizar el diagnóstico de pérdidas previamente registradas. Mantener intactos el [protocolo congelado](https://github.com/jassan-bit/LLMtextual_2026/blob/c9e824fcf3c5d8f32a4594a23a1822d261a98e09/results/var_btc_cpu/m2_2025/protocolo_2027/README.md), la reserva de 2027 y las estimaciones anteriores. La propuesta es exploratoria y no añade pruebas confirmatorias a ese protocolo.
