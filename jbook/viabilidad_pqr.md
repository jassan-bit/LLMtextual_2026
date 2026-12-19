# ¿Hay suficiente información para estimar un factor cuantílico de Qwen?

**Auditoría matemática y estadística · Rama textual de BTC · 18 de diciembre de 2026**

**Decisión actual.** No iniciar una estimación confirmatoria de PQR. Los registros permiten diseñar una prueba exploratoria de una sola dirección al 5 %, pero su estabilidad aún no está demostrada. Al 1 % faltan observaciones de cola para defender una dirección propia con este diseño. No se ajustaron modelos, no se estimó ninguna dirección nueva ni se usó Colab.

[Datos agregados y código](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/README.md) · [Reserva propuesta](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/reserva.md) · [Revisión de métodos](reduccion_cuantil.md)

## 1. Tres tamaños de muestra que conviene separar

El objeto de pronóstico es el retorno diario de BTCUSDT a un día. Los titulares del día t se agregan antes de emparejarlos con el retorno de t+1. Los niveles VaR de 95 % y 99 % corresponden a los cuantiles inferiores del 5 % y del 1 %. Las filas siguientes son acumulativas.

| Último objetivo | Titulares | Retornos | Días con texto | Rango máximo centrado | Días bajo los cuantiles empíricos 5 % / 1 % |
|---|---:|---:|---:|---:|---:|
| Diciembre de 2024 | 2077 | 253 | 250 | 249 | 13 / 3 |
| Diciembre de 2025 | 5922 | 618 | 614 | 613 | 31 / 7 |
| Agosto de 2026 | 9908 | 861 | 856 | 855 | 43 / 9 |

Los cinco días sin texto se mantienen en la serie de mercado. El cálculo geométrico solo usa días activos. Para 856 filas centradas y 1536 columnas hay al menos 681 direcciones en el espacio nulo. La regresión completa sin restricciones no identifica un vector único. Una dirección por covarianza cuantílica puede calcularse sin invertir esa matriz, aunque puede depender de muy pocos días.

Como medida descriptiva de concentración se usó la razón de participación tr(G)² / tr(G²), con G igual a la matriz de productos internos de las medias diarias centradas. Dio 8,75, 8,39 y 8,16 en los tres cortes. Eso sugiere concentración de la variabilidad. No determina cuántos factores predicen pérdidas, ni es un tamaño de muestra efectivo. No se recalculó PCA.

### Soporte del objetivo condicional

Para buscar valor incremental se necesitan pronósticos históricos del control que se quiere superar. Las violaciones se contaron comparando cada retorno con su pronóstico archivado. El control conjunto VD incluye mercado, volumen y diccionario. No se mezcló con las previsiones del modelo anterior de cuantiles separados.

| Control conjunto | Días evaluados | Activos | Excepciones al 95 % / 99 % | Meses con al menos una excepción |
|---|---:|---:|---:|---:|
| M1 con volumen, 2025 | 365 | 364 | 22 / 4 | 11 / 4 de 12 |
| M1 con volumen, enero–agosto 2026 | 243 | 242 | 9 / 4 | 3 / 3 de 8 |
| M1 combinado | 608 | 606 | 31 / 8 | 14 / 7 de 20 |
| VD con diccionario, enero–agosto 2026 | 243 | 242 | 11 / 4 | 4 / 3 de 8 |

Todas las excepciones de estos controles ocurrieron en días con texto. Al omitir el mes con más excepciones en cada nivel, VD conservaría ocho al 95 % y dos al 99 %. Esto es un recuento sin recalcular predicciones. Las 861 fechas no equivalen a 861 pronósticos previos de VD. Para la formulación incremental preferida, el insumo que falta es una serie más larga de errores históricos del mismo control conjunto. Los pronósticos de 2025 de M1 no sustituyen a los de VD.

[Geometría](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/geometria.csv) · [Colas marginales](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/colas.csv) · [Excepciones condicionales](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/excepciones.csv)

## 2. Formulación que merece estudiarse

La primera candidata es una dirección de covarianza cuantílica inspirada en [fPQR, ecuación 9](https://arxiv.org/pdf/2110.07998), dirigida a las excepciones históricas de VD. Es una adaptación predictiva, distinta de aplicar fPQR directamente al retorno bruto. Para el origen t, definir el error de puntuación con un pronóstico del control construido antes de observar el retorno. Sea A el conjunto de días activos ya realizados en el periodo de desarrollo.

$$
s_{t+1}=\tau-\mathbf{1}\{r_{t+1}<\widehat q^{VD}_{\tau,t+1|t}\},
\qquad g_{\tau}=\sum_{t\in A}(x_t-\bar x_A)s_{t+1}.
$$

El vector candidato se normalizaría solo si su norma es distinta de cero y su orientación es estable. Al centrar sobre los mismos días de la suma se obtiene exactamente

$$
g_{\tau}=-\sum_{t\in A:\,r_{t+1}<\widehat q^{VD}_{\tau,t+1|t}}(x_t-\bar x_A).
$$

Esta identidad explica el riesgo. Para VD al 1 %, cuatro vectores centrados aportarían directamente a la suma y dos pertenecen al mismo mes. Los demás días intervienen en la media. Con retornos marginales se dispondría de nueve días, pero cambiaría la pregunta científica. La fórmula tampoco garantiza independencia de las fuentes o del diccionario. La teoría de [regresión cuantílica extrema](https://arxiv.org/abs/math/0505639) distingue el comportamiento de los cuantiles de cola según su orden. No hay aquí una cota universal de observaciones que demuestre estabilidad.

**Prioridad.** Estudiar primero una dirección al 5 %. Mantener el 1 % como contraste secundario de transferencia de esa misma dirección. Si se quisiera una dirección propia al 1 %, debería justificarse en un protocolo distinto y con más historia. El ajuste conjunto del VaR no obliga a aprender dos direcciones textuales.

## 3. Control del sobreajuste y de la fuga temporal

1. Reconstruir en una fase posterior solo los pronósticos históricos faltantes de VD, con su mismo calendario, restricciones y coeficiente de persistencia elegido dentro de cada ventana. Guardar origen, último retorno conocido y fecha objetivo. No usar residuos de un ajuste sobre toda la muestra.
2. En cada corte exterior, separar cronológicamente una etapa para producir errores del control, otra para definir la dirección y otra para evaluar el pronóstico. Si se usan predictores generados por bloques, cada bloque debe recibir una dirección aprendida solo con fechas previas. Fijar una regla de signo y de escala. Como alternativa más transparente, congelar la dirección tras una primera etapa y ajustar CAViaR en el tramo posterior. Ambas opciones reducen el soporte utilizable.
3. Recalcular dentro de cada ventana el centrado, las escalas y las correcciones editoriales. Impedir que el retorno de un día ayude a construir su propio predictor. Aplicar los mismos controles de mezcla de medios a todas las ramas. No usar selección aleatoria de titulares. Con horizonte de un día, verificar que cada etiqueta ya esté disponible al origen y ampliar la separación si cambia el horizonte.
4. Antes de evaluar la ganancia, medir estabilidad al omitir periodos de desarrollo. Revisar el ángulo entre direcciones y la concordancia de sus proyecciones en fechas comunes. Una dirección nula, dependiente de un episodio o con cambios sistemáticos de signo impediría defenderla. Los recuentos actuales no sustituyen esa futura comprobación.
5. Fijar de antemano la pérdida primaria, diferencia mínima de interés, tratamiento de vacíos, calendario, criterio de estabilidad, política de actualización y reglas de parada. Desplazar la señal en el aprendizaje y en la evaluación de los placebos. Mantener la anulación de la señal corriente como contraste separado.

## 4. Integración con el CAViaR conjunto

Conservar el [modelo conjunto](caviar_conjunto.md). La columna adicional sería la proyección diaria del embedding centrado, normalizada con historia disponible y tratada de forma idéntica a PC1 en cuanto a fuente y recorte. Utilizar una sola columna compartida en los dos cuantiles y una pendiente propia por nivel. Para días sin texto, proyectar al centro y mantener volumen cero. Una falla de descarga exige corregir la captura.

| Comparación | Qué puede concluirse |
|---|---|
| VD más índice supervisado frente a VD | Información adicional sobre volumen y diccionario |
| VD más índice supervisado frente a VD más PC1 | Efecto de cambiar la dirección de reducción a dimensión igual |
| Alineado frente a retrasado y anulado | Dependencia de la fecha correcta de la noticia |

Aplicar la misma rejilla con límite 0,95, suma de pérdidas, reestimación mensual y restricciones de signo. Incluir la nueva coordenada en todas las esquinas de las restricciones de no cruce. Para una comparación equitativa, usar el mismo inicio efectivo y las mismas fechas para todos. Si las ramas eligen persistencias diferentes, añadir la sensibilidad con persistencia idéntica. No elegir la mejor después de observar los resultados. La combinación de esos controles es necesaria porque en la [evaluación anterior](controles_m2.md) 79 de 90 retrasos igualaron o superaron al índice alineado al 99 % sobre volumen.

## 5. ¿Qué precisión permitiría un año nuevo?

**Cobertura.** Con 365 días, suponiendo independencia y cobertura nominal, se esperarían 18,25 excepciones al 95 % y 3,65 al 99 %. La probabilidad de observar menos de cinco al 99 % es del 69,72 %. Incluso con 1095 días la probabilidad de acumular al menos diez sería aproximadamente 65,51 %. Son escenarios binomiales para planificación. No son garantías ni pruebas de potencia de la pérdida cuantílica, que utiliza todos los días.

**Pérdida predictiva.** Se emplearon únicamente las diferencias observadas entre VD y VD más el residual de PC1 en 2026 como referencia de ruido, sin simular una PQR. Para el diferencial de pérdidas dividido por la pérdida media de VD se calculó la varianza de largo plazo con ponderaciones de Bartlett, siguiendo la lógica de [Newey y West](https://www.nber.org/papers/t0055) y de [comparación de pérdidas predictivas](https://users.ssc.wisc.edu/~behansen/718/DieboldMariano1995.pdf). Con 14 rezagos, aproximación normal bilateral, nivel de 5 % y potencia de 80 %, el cambio detectable orientativo es 100 veces la suma de los cuantiles normales 0,975 y 0,80 multiplicada por la raíz de la varianza de largo plazo dividida por el número de días futuros.

| Días de evaluación | VaR 95 % | VaR 99 % |
|---:|---:|---:|
| 365 | 4,36 % | 13,40 % |
| 730 | 3,08 % | 9,48 % |
| 1095 | 2,52 % | 7,74 % |

Al cambiar de 7 a 28 rezagos, el cálculo anual oscila entre 4,06 % y 4,36 % al 95 % y entre 12,61 % y 14,67 % al 99 %. El 2,67 % previo se obtuvo frente a volumen. No es un efecto estimado frente a VD. La incertidumbre del cálculo es grande porque se infiere el ruido de solo 243 días y la señal futura puede tener otra dispersión. No se ha demostrado que un año baste para detectar una mejora pequeña.

[Planificación binomial](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/plan.csv) · [Sensibilidad a referencia y rezagos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/sensibilidad.csv)

## 6. Reserva y decisión operativa

El [documento de reserva](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/auditoria_pqr/reserva.md) propone como primera opción prospectiva los objetivos de 2027. Es una reserva metodológica condicional. Si el protocolo no queda cerrado antes del 31 de diciembre de 2026 UTC, debe fijarse otro inicio posterior sin abrir los resultados. No se ha hecho un prerregistro externo, bloqueo técnico ni recopilación de datos futuros.

El siguiente paso defendible, si se autoriza más adelante, es completar la serie histórica comparable de VD y volver a contar las excepciones utilizables por corte. Todavía no se justifica entrenar otra arquitectura. La falta de evidencia sobre estabilidad no equivale a demostrar que ningún método supervisado pueda funcionar.
