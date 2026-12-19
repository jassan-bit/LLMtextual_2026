# ¿Cómo evaluar y corregir la dinámica del VaR de Bitcoin?

**Revisión bibliográfica del componente textual · 19 de diciembre de 2026**

La primera prioridad es comprobar la calibración dinámica con una referencia de muestra finita y mantener un control financiero por cuantil. Hay evidencia directa de CAViaR–EVT en Bitcoin al 95 % y al 97,5 %. En las fuentes revisadas no se verificó una ventaja fuera de muestra del híbrido al 99 % en Bitcoin. El CAViaR adaptativo clásico tampoco tiene una ventaja empírica general en ese mercado.

[Fuentes y método de búsqueda](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/revision_calibracion_evt) · [Auditoría matemática](auditoria_limite.md) · [Comparación residual](residual_pool.md) · [Revisión anterior](revision_caviar.md)

## 1. Qué debe explicar la próxima arquitectura

El objetivo sigue siendo identificar si las noticias procesadas por un LLM mejoran el pronóstico diario de la cola inferior de Bitcoin después de controlar por mercado, volumen, diccionario y TF-IDF. Una mejora del componente financiero por sí sola no acreditaría una contribución del texto.

En la auditoría anterior, la base asimétrica con TF-IDF registró seis excepciones al 99 % tanto en los 365 días de 2025 como en los 352 días disponibles de 2026. La frecuencia fue parecida, pero en 2026 hubo dos pares separados por hasta cuatro días. El valor p asintótico de la prueba de cuantiles dinámicos (DQ) pasó de 0,295 a 0,000050. El modelo de mercado M0 también presentó rechazo en 2026. Son resultados ya archivados, no estimaciones de esta revisión.

La demostración anterior acotó DQ por debajo en 15,716 para cualquier ajuste multiplicativo de ±10 % sobre esa base en 2026. El valor crítico asintótico era 12,592. **Se demostró una imposibilidad bajo una regla de contraste concreta.** Cambiar la referencia finita puede cambiar el valor crítico. No modifica las excepciones, la cota ni el pronóstico original.

## 2. CAViaR adaptativo y retroalimentación

Se adopta el retorno diario r y su cuantil inferior q, por lo general negativo. Una excepción ocurre cuando r < q. Para probabilidad de cola α, definimos H = indicador de excepción menos α. En esta convención, una versión de la actualización adaptativa de [Engle y Manganelli (2004), secciones 3 y 6](https://simonemanganelli.org/Simone/Research_files/caviarPublished.pdf) es

$$
q_{t,α}=q_{t-1,α}-η\left[\frac{1}{1+\exp\{G(r_{t-1}-q_{t-1,α})\}}-α\right],\qquad η,G>0.
$$

En el límite de indicador, una excepción hace el cuantil más negativo en η(1−α). Un día sin excepción lo devuelve hacia arriba en ηα. Al 99 %, el primer movimiento equivale a 99 movimientos ordinarios de signo contrario si η permanece fijo. Eso ilustra la persistencia que puede introducir un solo evento. Con G finito el movimiento es suave y depende de la escala del retorno. Cambiar entre decimales y porcentajes exige ajustar G y η. La regla tampoco distingue bien la magnitud entre dos pérdidas muy por debajo del cuantil cuando la función logística se satura.

### Evidencia empírica directa

[Li, Dong, Floros, Charemis y Failler (2022), sección 4, tabla 1](https://researchportal.port.ac.uk/files/26917731/Re_examining_Bitcoin_volatility.pdf) reservaron las últimas 300 observaciones de Bitcoin. El manuscrito informa las siguientes tasas de excepción fuera de muestra y valores p de DQ.

| Especificación | Excepciones al 95 % | p DQ | Excepciones al 99 % | p DQ |
|---|---:|---:|---:|---:|
| Valor absoluto simétrico | 5,000 % | 0,388 | 1,333 % | 0,842 |
| Pendiente asimétrica | 4,667 % | 0,803 | 1,333 % | 0,816 |
| GARCH indirecto | 6,667 % | 0,584 | 2,000 % | 0,194 |
| Adaptativo | 19,000 % | <0,001 | 12,000 % | <0,001 |

El estudio usó G = 10 y reportó resultados semejantes con otros valores. En su muestra la regla adaptativa tuvo una frecuencia de excepciones muy superior a la nominal. No se puede trasladar el nivel de error a nuestra muestra. Tampoco se deben ordenar las variantes solo por el mayor valor p. En los 500 pronósticos fuera de muestra del trabajo original de Engle y Manganelli, el adaptativo también tuvo dificultades en la cola del 1 %.

Tres alternativas permiten formular controles más específicos.

- [Kwon (2021)](https://doi.org/10.1186/s40854-021-00297-3) documenta diferencias entre los factores asociados a los cuantiles de Bitcoin del 5 % y del 1 %. Esto da una razón para comprobar coeficientes distintos. El trabajo no demuestra que separar nuestras correcciones mejore su desempeño predictivo.
- [Liu et al. (2020)](https://doi.org/10.1016/j.ribaf.2020.101259) evalúan controles financieros en Bitcoin, Ethereum y Litecoin incluyendo el 99 % y el 99,5 %. La especificación GAS con Laplace destaca en la mayoría de niveles. La actualización por el gradiente de una distribución es distinta de reaccionar a un indicador de incumplimiento.
- [Cipollini, Gallo y Palandri (2023)](https://arxiv.org/abs/2305.20067) estudian la actualización cuando la frecuencia de excepciones sale de una banda. Es una prepublicación sobre carteras Fama–French. Sirve para plantear una alternativa de actualización menos frecuente, pendiente de validación en Bitcoin.

## 3. Calibración dinámica con pocas excepciones

El objetivo ideal es que la probabilidad de excepción dada la información disponible al emitir el pronóstico sea α. Ningún contraste finito verifica todas las variables del conjunto de información.

| Pregunta | Herramienta y fuente | Aplicación al proyecto |
|---|---|---|
| ¿Cuántas veces se excedió el VaR? | Cobertura marginal y condicional de [Christoffersen (1998)](https://doi.org/10.2307/2527341) | Informar conteo, intervalo binomial, cobertura e independencia de primer orden. La distribución binomial presupone la nula de indicadores independientes |
| ¿Se anticipan los fallos con el cuantil o los rezagos? | DQ de [Engle y Manganelli (2004)](https://doi.org/10.1198/073500104000000370) | Conservar constante, cuantil y cuatro rezagos para reproducir la prueba histórica |
| ¿La aproximación asintótica es fiable? | [Herwartz (2009)](https://doi.org/10.1016/j.econlet.2009.03.008) propone inferencia Monte Carlo | Simular una nula que reproduzca los instrumentos y el estadístico realmente usado |
| ¿Los eventos llegan demasiado juntos? | [Christoffersen y Pelletier (2004)](https://doi.org/10.1093/jjfinec/nbh004) estudian duraciones | Seis excepciones dan cinco intervalos interiores. Las duraciones inicial y final deben tratarse como censuradas cuando corresponda |
| ¿El sesgo cambia con el nivel pronosticado? | Regresión cuantílica de validación de [Gaglianone et al. (2011)](https://doi.org/10.1198/jbes.2010.07318) | Estudiar intercepto y pendiente respecto del cuantil emitido. La baja densidad de cola limita la precisión |
| ¿Hay coherencia entre niveles? | Pruebas multinivel de [Leccadito, Boffelli y Urga (2014)](https://doi.org/10.1016/j.ijforecast.2013.07.014) | Conservar el anidamiento de eventos. Con cuantiles ordenados las probabilidades de las tres regiones son 1 %, 4 % y 95 % |

### Qué puede comprobarse sin volver a estimar CAViaR

1. Para un estadístico de **solo indicadores y rezagos**, generar secuencias Bernoulli independientes de probabilidad α bajo la nula. Reconstruir siempre los rezagos, el corte inicial, la regla de rango y el estadístico. Definir de antemano qué hacer con secuencias sin eventos. Si se condiciona al conteo y se permutan las posiciones, se evalúa la organización temporal y se deja de contrastar la tasa marginal.
2. Para el **DQ que incluye el cuantil pronosticado**, no basta con sortear indicadores y dejar fija toda la trayectoria de cuantiles para afirmar exactitud. Los cuantiles posteriores dependen de la historia financiera anterior. Habría que justificar esa ley condicional o reconstruir coherentemente los pronósticos recursivos bajo una nula explícita. Esta segunda vía queda fuera de la revisión. La prueba de pares ya archivada no es una versión exacta del DQ completo.
3. Presentar ambos diagnósticos con interpretaciones distintas. La probabilidad condicional de pares de la auditoría anterior fue 0,03421. No se debe comparar directamente con el valor p de DQ para elegir la prueba más favorable. También importa la búsqueda retrospectiva de rezagos y periodos.

Los 5.000 remuestreos anteriores comparaban diferencias de pérdida entre pronósticos emparejados. No generaban la distribución nula de calibración. Una ganancia de pérdida cuantílica y una buena calibración son resultados separados.

## 4. Qué hace un híbrido CAViaR–EVT

La teoría de valores extremos (EVT) permite extrapolar una cola a partir de excesos sobre un umbral. En [McNeil y Frey (2000)](https://www.sciencedirect.com/science/article/pii/S0927539800000128) se filtra la volatilidad antes de tratar los extremos. En [Manganelli y Engle (2001), documento 75 del BCE, ecuación 12](https://www.ecb.europa.eu/pub/pdf/scpwps/ecbwp075.pdf) el umbral se obtiene directamente con CAViaR. Sus simulaciones muestran que el rendimiento relativo cambia con el proceso generador.

Usando pérdidas L = −r y un umbral pronosticado positivo u con probabilidad de excedencia θ mayor que α, los excesos relativos son Y = L/u − 1 cuando L > u. Si esos excesos siguen aproximadamente una Pareto generalizada con escala β positiva y forma ξ, el cuantil extremo de pérdida es

$$
V_{t,α}=u_{t,θ}\left[1+\frac{β}{ξ}\left\{\left(\frac{θ}{α}\right)^ξ-1\right\}\right].
$$

Para ξ = 0 se usa el límite 1 + β log(θ/α) como multiplicador. El cuantil de retorno es −V. Los excesos relativos requieren escala adimensional y un umbral estrictamente positivo. Si se usan excesos absolutos L−u se debe cambiar a una fórmula aditiva y revisar la escala.

**Implicación para nuestra arquitectura.** Si θ, β y ξ son constantes y se extrapolan dos niveles desde un mismo umbral, el cociente entre los dos VaR también es constante. La dinámica proviene de u. La etapa EVT estática puede corregir la magnitud de la cola, pero no introduce por sí misma una reacción nueva a la proximidad de excepciones. Esta deducción algebraica es importante para interpretar el problema que encontramos en 2026.

### Evidencia en Bitcoin y en otros mercados

[Trucíos y Taylor (2023), sección 2.7 y tabla 3 del manuscrito](https://users.ox.ac.uk/~mast0315/ImprovingCrypto_JF.pdf) comparan directamente CAViaR y CAViaR–EVT. Usan la especificación simétrica, θ = 7,5 %, ventana móvil de 1.000 días y 800 pronósticos diarios. Excluyen la cola del 1 % porque consideran insuficiente su periodo para extraer conclusiones estadísticas a ese nivel.

| Bitcoin | Nivel VaR | Excepciones | p DQ | Pérdida cuantílica |
|---|---:|---:|---:|---:|
| CAViaR | 95 % | 5,8 % | 0,199 | 0,446 |
| CAViaR–EVT | 95 % | 6,1 % | 0,154 | 0,447 |
| CAViaR | 97,5 % | 2,9 % | 0,262 | 0,279 |
| CAViaR–EVT | 97,5 % | 2,8 % | 0,768 | 0,277 |

La variación de pérdida cambia de signo según el nivel. Al 97,5 %, el híbrido supera DQ al 5 % pero falla en la validación por regresión cuantílica de la misma tabla. Tampoco figura entre los procedimientos que satisfacen toda la batería conjunta de VaR y ES de los autores. Los valores son propios de esa muestra y escala. No se comparan numéricamente con nuestras pérdidas.

[Bee y Trapin (2018), secciones 3.2 y 4.2](https://doi.org/10.3390/risks6020045) sí estudian el 99 % con un umbral del 90 %, 2.000 observaciones por ventana y 1.743 pronósticos en el S&P 500. Las dos variantes cuantílicas con EVT superan los contrastes que reportan. El trabajo evalúa dependencia extrema residual y observa una mejora al incluir medidas realizadas. [Bee, Dupuis y Trapin (2018)](https://doi.org/10.1002/jae.2615) desarrollan el modelo de cuantil extremo realizado con una ecuación de medición. Estas aplicaciones sustentan la arquitectura y la necesidad de diagnosticar los excesos, sin trasladar su validación a Bitcoin.

## 5. ¿Qué permiten los datos existentes?

| Cola empleada como umbral | Excesos nominales en 365 días | Interpretación |
|---|---:|---|
| 10 % | 36,50 | Candidato de la literatura. No consta aquí un pronóstico congelado al 90 % |
| 7,5 % | 27,38 | Umbral de Trucíos y Taylor. Con 1.000 días se esperarían 75 |
| 5 % | 18,25 | El AS_M2-L archivado tuvo 21 en 2025. Permite una inspección descriptiva sin recalcular el umbral |
| 1 % | 3,65 | Nivel objetivo. Las seis excepciones observadas en 2025 no son el conjunto adecuado para extrapolar desde un umbral intermedio |

Estos recuentos son expectativas bajo calibración, salvo los dos conteos expresamente observados. No fijan un mínimo universal de datos. Con 21 excesos de la base al 95 %, el parámetro de forma puede depender de muy pocos episodios. Antes de estimarlo conviene verificar que los excesos sean comparables entre regímenes, inspeccionar distancias entre eventos y estudiar la sensibilidad al retirar episodios. Un análisis de estabilidad a distintos umbrales exigiría pronósticos históricos válidos para cada uno. No corresponde interpolarlos sin justificar una distribución.

Para ampliar la historia del componente puramente financiero pueden aprovecharse precios anteriores a las noticias, sujetos a disponibilidad y controles. Eso no crea días emparejados adicionales para evaluar el LLM. Las 352 fechas de 2026 ya están exploradas. No deben reutilizarse como confirmación de una arquitectura elegida después de verlas.

## 6. Recomendación para la tesis

| Prioridad | Decisión | Evidencia que justificaría avanzar |
|---|---|---|
| 1 | Mantener los cuantiles existentes y contrastar la dinámica de los indicadores en muestra finita | Resultados separados para frecuencia, dependencia, pares y DQ, con instrumentos y rezagos fijados antes del cálculo |
| 2 | Auditar los excesos relativos del VaR 95 % en 2025, también para M0 | Estabilidad frente a episodios y ausencia de agrupamiento residual grave. Documentar la incertidumbre, sin escoger umbrales mirando 2026 |
| 3 | Si se autoriza una estimación futura, incluir un control financiero por cuantil y el adaptativo clásico como comparador | Orden de cuantiles por construcción, mecanismo de respuesta a pérdidas consecutivas y evaluación temporal independiente |
| 4 | Considerar CAViaR–EVT como candidato condicionado a la evidencia anterior | Umbral genuinamente fuera de muestra, soporte de cola defendible y mejora frente al mismo CAViaR sin EVT |
| 5 | Volver al contraste textual con la arquitectura financiera fijada | Comparar mercado, mercado más controles léxicos y adición de LLM con capacidad comparable, mismos días, cobertura y pérdida pareada |

Para la última etapa, [Giacomini y Komunjer (2005)](https://doi.org/10.1198/073500105000000018) ofrecen una vía para estudiar si un pronóstico ya engloba la información del otro. Su validez depende de respetar los supuestos de la prueba y contar con información suficiente en la cola. Un modelo textual que solo sustituye otro corrector responde a una pregunta distinta de la contribución incremental de añadirlo.

**Decisión actual.** Conservar la base y no cambiar el límite por selección retrospectiva. El siguiente trabajo más informativo sería una comprobación de muestra finita de los indicadores y una inspección de los excesos ya archivados. La revisión termina aquí. No se ejecutaron esos diagnósticos, no se reestimó CAViaR ni se consumió Colab.
