# ¿Qué información de Qwen puede perderse al usar PCA para el VaR?

**Rama textual de Bitcoin · Revisión bibliográfica dirigida · 18 de diciembre de 2026**

**Decisión.** Conservar PC1 como referencia. Priorizar para diseño una sola dirección supervisada de la familia PQR, orientada al retorno del día siguiente y evaluada sobre mercado, volumen y diccionario. El antecedente más afín a los datos es el modelo de factores textuales dirigidos de Wei, Lima y Godeiro. Una dirección supervisada es una hipótesis de trabajo. Ninguna de las fuentes revisadas demuestra que mejore el VaR diario de BTC con estos embeddings.

La revisión no modificó pesos, vectores, predicciones ni resultados del repositorio. No se ajustó ningún estimador ni se utilizó Colab.

## 1. Qué habría que demostrar

El [piloto de PCA](validacion_mean_pca.md) conserva el 30,41 % de la varianza de las medias diarias de 1536 coordenadas. El 69,59 % restante es varianza fuera de PC1. Se desconoce cuánta tiene relación con el cuantil del retorno. Una dirección de baja varianza puede resultar predictiva y una dirección dominante puede representar el estilo de una fuente. [Jolliffe (1982)](https://doi.org/10.2307/2348005) explica por qué la varianza de una componente no basta para decidir su utilidad en regresión.

Sea \(x_t\) el vector diario de titulares disponibles antes del cierre, \(z_t\) el conjunto de controles disponibles y \(r_{t+1}\) el retorno de BTCUSDT. Para una posición larga, los niveles de VaR de 95 % y 99 % corresponden a los cuantiles inferiores \(\tau=0,05\) y \(\tau=0,01\). PCA elige una dirección por variabilidad de los predictores.

$$
w_{\rm PC1}=\arg\max_{\|w\|_2=1} w^\top\widehat\Sigma_x w.
$$

La investigación evalúa la reducción de pérdida predictiva al ampliar un control, con el mismo conjunto de fechas y la misma regla de ajuste. Si \(\rho_\tau(u)=u(\tau-\mathbf 1\{u<0\})\), la cantidad relevante es

$$
\Delta_\tau=\frac{1}{T}\sum_t\left[
\rho_\tau(r_{t+1}-\widehat q^C_{\tau,t+1})-
\rho_\tau(r_{t+1}-\widehat q^{C+X}_{\tau,t+1})
\right].
$$

Un valor positivo favorece al modelo ampliado. Para probar **pérdida de información por PCA**, además hay que comparar la proyección supervisada contra PC1 bajo los mismos controles. Vencer a PC1 sin superar al control sin embeddings no acredita valor incremental.

Los [controles de 2026](controles_m2.md) son decisivos para definir el comparador. Al 99 %, añadir Qwen sobre volumen produjo +2,67 %, pero añadirlo sobre volumen y diccionario dio −4,14 % con intervalo de −10,52 % a +4,62 %. En 79 de 90 retrasos se igualó o superó al factor alineado sobre volumen. Estos resultados son compatibles con varias explicaciones, entre ellas redundancia léxica, composición editorial, estimación inestable o falta de señal incremental. No identifican a PCA como causa.

## 2. Qué cambia entre las tres alternativas

| Familia | Qué utiliza para decidir la representación | Encaje en el proyecto | Principal límite |
|---|---|---|---|
| PQR y fPQR | Asociación de los predictores con la respuesta en un cuantil concreto | Primer candidato para un único índice y comparación de igual dimensión con PC1 | Alta variabilidad de los pesos si el cuantil depende de pocos días |
| Reducción suficiente para cuantiles | El subespacio más pequeño que retiene el cuantil condicional bajo los supuestos del método | Permite plantear dependencia no lineal de uno o varios índices | La estimación clásica requiere pasos previos y supuestos difíciles de defender con este panel |
| Factores cuantílicos clásicos | Estructura común en los cuantiles de las series del panel de predictores | Posible diagnóstico de estructura textual fuera de la media | La cola de las coordenadas del texto y la del retorno son objetos distintos |
| Factores cuantílicos dirigidos | Información específica de la variable objetivo, del cuantil y del horizonte | Referencia conceptual más cercana para noticias y pronóstico | Hay que justificar la adaptación desde variables textuales a estados latentes de Qwen |

### 2.1. Regresión cuantílica parcial

El término PQR abarca métodos diferentes. [Dodge y Whittaker (2009)](https://doi.org/10.1007/s00184-008-0177-4) extienden la lógica de mínimos cuadrados parciales al contexto cuantílico. [Giglio, Kelly y Pruitt (2016), sección 4.2.2 y tabla 5](https://stefanogiglio.org/papers/giglio-kelly-pruitt-jfe-2016.pdf) desarrollan una variante predictiva en tres pasos. Estiman pendientes cuantílicas por predictor, resumen cada fecha a partir de las pendientes y el corte transversal de los predictores, y usan el factor para pronosticar el cuantil. La aplicación original relaciona riesgo sistémico y actividad macroeconómica.

[Méndez Civieta, Aguilera-Morillo y Lillo (2022)](https://doi.org/10.1016/j.chemolab.2022.104533) presentan fPQR. En la [formulación de la ecuación 9](https://arxiv.org/pdf/2110.07998), para respuesta escalar y predictores centrados, una primera dirección se relaciona con \(X^\top\psi_\tau(y-\widehat Q_\tau(y))\), donde \(\psi_\tau(u)=\tau-\mathbf1\{u<0\}\). La convención en empates debe fijarse antes del ajuste. Una dirección así puede obtenerse sin invertir la matriz de covarianzas completa. Su aplicación de alta dimensión no valida automáticamente series financieras.

**Una advertencia para BTC.** Si las columnas de X suman cero, el término constante de la puntuación desaparece. En esa versión marginal, el vector de pesos es proporcional, salvo signo y normalización, a la suma de los vectores de los días por debajo del cuantil muestral. Una sola noticia extrema puede dominar la orientación. Esta identidad no se traslada sin cambios a todas las variantes de PQR. Tampoco implica que fPQR minimice conjuntamente la pérdida de un CAViaR dinámico.

### 2.2. Reducción suficiente supervisada para cuantiles

La expresión inglesa *Quantile Supervised Dimension Reduction* se utiliza aquí como descripción de una familia. El referente formal es el *Central Quantile Subspace* de [Christou (2020)](https://doi.org/10.1007/s11222-019-09915-8). Para el proyecto interesaría una matriz \(B_\tau\) que permitiera escribir

$$
Q_\tau(r_{t+1}\mid z_t,x_t)=g_\tau(z_t,B_\tau^\top x_t).
$$

La inclusión explícita de controles y el desfase temporal son adaptaciones propuestas. El [artículo metodológico](https://arxiv.org/pdf/1906.00694) estudia condiciones de linealidad, reducción inicial, estimación de cuantiles condicionales y regresiones auxiliares con observaciones independientes e idénticamente distribuidas en su desarrollo clásico. Los días de mercado presentan dependencia temporal. Con rango 249 para 1536 predictores, el paso ordinario de regresión completa no identifica una solución única sin estructura adicional. Una reducción inicial por PCA podría descartar justo las direcciones que se intenta rescatar. No hay base aquí para aplicar la garantía teórica original sin justificar esas modificaciones.

### 2.3. Modelos de factores cuantílicos

[Chen, Dolado y Gonzalo (2021)](https://doi.org/10.3982/ECTA15746) estiman factores y cargas específicos del cuantil para paneles de alta dimensión. Si se aplica el método a la coordenada j del vector textual, el modelo explica \(Q_\tau(x_{jt}\mid f_t)\). La ecuación predictiva del retorno requiere un paso adicional. El cuantil inferior del 1 % de una coordenada de Qwen no representa por construcción un desplome de Bitcoin. La orientación de esas coordenadas depende de la base interna del modelo. También habría que examinar la dependencia entre coordenadas frente a los [supuestos de la teoría original](https://arxiv.org/pdf/1911.02173).

[Wei, Lima y Godeiro (2026)](https://doi.org/10.1002/jae.70047) incorporan atención orientada al objetivo, horizonte y cuantil en un modelo factorial textual. Encuentran mejoras en retornos cambiarios y crecimiento de la producción industrial. Esta es la referencia más próxima por combinar texto y pronóstico de cola. En el artículo de BTC, la adaptación tendría que justificar cómo se asignan pesos a coordenadas latentes que no se identifican directamente con palabras. La atención del artículo econométrico y la autoatención interna de Qwen cumplen funciones distintas.

Como extensión, [Chavez-Lopez y Lee (2026)](https://economics.ucr.edu/repec/ucr/wpaper/202605.pdf) estudian un filtro supervisado de tres pasos basado en covarianza cuantílica con múltiples factores. Es un documento de trabajo con aplicación a crecimiento en riesgo. Su teoría de paneles grandes y el mayor número de grados de libertad aconsejan reservarlo para una fase posterior.

## 3. Cuánta información tenemos realmente

Los 9908 titulares se agregan por día. El tamaño pertinente para aprender la relación con el retorno es el número de fechas objetivo, incluidas las que siguen la convención de día sin noticias. Los recuentos siguientes son referencias nominales \(n\tau\), no excepciones observadas ni tamaños efectivos independientes.

| Corte de referencia | Fechas | Cola del 5 % | Cola del 1 % |
|---|---:|---:|---:|
| Ajuste inicial de 2025 | 253 | 12,65 | 2,53 |
| Ajuste inicial de 2026 | 618 | 30,90 | 6,18 |
| Histórico hasta agosto de 2026, ya examinado | 861 | 43,05 | 8,61 |

El ajuste inicial de PCA utilizó 250 días activos, sin los tres vacíos. Su rango centrado de 249 consta en el [registro de PCA](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_preparacion/representaciones/validacion/pca.json). Cualquier representación supervisada debe usar una regla explícita para días vacíos. No deben convertirse en 1536 observaciones textuales nulas que puedan confundirse con evidencia económica.

La alta dimensión no invalida toda regresión cuantílica. [Belloni y Chernozhukov](https://arxiv.org/abs/0904.2931) estudian penalización bajo esparsidad, condición que no cabe dar por supuesta en embeddings densos. Para BTC, [Lawuobahsumo, Algieri y Leccadito](https://doi.org/10.1007/s11135-023-01761-1) aportan una referencia de pronóstico y evaluación de cola con indicadores financieros y macroeconómicos. No prueban el valor incremental de los embeddings.

## 4. Decisión para el artículo y condiciones de una futura prueba

**Prioridad de diseño.** Conservar la agregación diaria, Qwen congelado y el CAViaR conjunto. Comparar una sola dirección supervisada con una sola componente PCA. La primera prueba debería investigar el 5 % como diagnóstico de estabilidad por su mayor soporte. El 1 % conserva interés científico, pero una dirección elegida al 5 % y evaluada al 1 % mediría transferencia entre cuantiles. No sería una dirección estimada específicamente al 1 %.

**Adaptación propuesta, todavía sin estimar.** Para medir novedad más allá del diccionario, se podría usar la puntuación de las excepciones de un control predecible en cada origen, en lugar del cuantil marginal. Sea \(\widehat q^C_{\tau,t+1|t}\) el pronóstico del control producido únicamente con información disponible hasta t. Como exploración inspirada en fPQR se consideraría

$$
\widetilde w_\tau \ \propto\
\sum_{t\in \mathcal T_{\rm activa}}
\widetilde x_t\,[\tau-\mathbf1\{r_{t+1}<\widehat q^C_{\tau,t+1|t}\}].
$$

Los vectores se centrarían con estadísticas de la ventana de ajuste. La dirección tendría norma unitaria si existe. La ausencia de una dirección identificable o una gran inestabilidad son motivos para detener el análisis. Esta expresión mide asociación con errores del control. No es la fórmula original de Giglio et al., ni una prueba de causalidad ni una garantía de ortogonalidad a los controles. Usar pronósticos históricos genuinos requiere un periodo inicial de ajuste y reduce aún más el número de días útiles.

| Comparación futura | Pregunta que responde |
|---|---|
| Control con mercado, volumen y diccionario frente al mismo control más PC1 | ¿Aporta información la proyección actual? |
| Mismo control más índice supervisado frente al control solo | ¿Hay valor predictivo adicional sobre señales sencillas? |
| Índice supervisado frente a PC1, con iguales controles y un factor en ambos | ¿Cambiar el criterio de reducción mejora la predicción? |
| Índice alineado frente a desplazado y anulado | ¿Importa el contenido disponible en la fecha correcta? |

1. Reservar un periodo sin inspeccionar después del último corte utilizado. Antes de consultar su rendimiento, fijar hipótesis primaria, nivel, horizonte, método, regla de actualización, márgenes de interés y controles. Los resultados de 2025 y enero–agosto de 2026 ya condicionaron esta elección.
2. Recalcular todas las transformaciones supervisadas dentro de cada partición cronológica, usando solo pares cuyo retorno ya se conoce. No repetir el retorno de un día por cada titular. Separar validación interna y evaluación final. La selección de direcciones y regularización debe quedar dentro de la validación interna.
3. Aplicar el mismo tratamiento editorial a PC1 y al candidato. Incorporar la mezcla de fuentes de manera idéntica en ambos controles y repetir el análisis sin Bitcoin.com. Mantener el diccionario, el calendario y el tratamiento de días vacíos.
4. Conservar el orden de cuantiles y los límites del CAViaR. En una prueba de un índice, usar esa misma columna en ambas ecuaciones, con pendientes propias. Si se proponen dos direcciones cuantílicas, incluir ambas en el dominio conjunto y comparar con dos predictores de referencia para no confundir objetivo y dimensión.
5. Examinar la estabilidad de la dirección al omitir meses y episodios extremos de entrenamiento, alineando su signo. Comparar proyecciones en fechas comunes, cobertura, dependencia de excepciones, DQ y pérdida emparejada por bloques. Reestimar también la dirección en los placebos de aprendizaje. Conservar una prueba separada de anulación durante el pronóstico.
6. No concluir que PCA descartó señal útil si el nuevo índice solo supera a PC1. Para atribuir información al contenido del día se requiere mejora frente al control léxico, sensibilidad a la alineación temporal, estabilidad ante composición editorial y calibración aceptable, con incertidumbre explícita.

**Resultado de la revisión.** PCA sigue siendo útil como referencia no supervisada. La primera alternativa metodológica para este panel es la PQR de un índice, condicionada a comprobar su estabilidad. El modelo textual dirigido es la referencia de arquitectura para una investigación posterior. Las tres familias siguen sin evaluar en este corpus. El resultado empírico publicado se mantiene.

## Alcance bibliográfico

Revisión narrativa dirigida, no sistemática. Se consultaron registros editoriales, artículos completos disponibles, versiones de trabajo y repositorios académicos con búsquedas sobre partial quantile regression, quantile covariance, central quantile subspace, sufficient dimension reduction, quantile factor models, textual data, Bitcoin y Value-at-Risk. Se priorizaron trabajos metodológicos originales y aplicaciones con una variable objetivo y un horizonte identificables. Para fPQR, subespacio central, PQR predictiva y factores cuantílicos se revisaron formulaciones en texto completo. Para el artículo de pronóstico textual de 2026 se utilizaron la ficha editorial y su resumen. Los vínculos en cada sección distinguen aplicaciones, teoría y propuestas propias. No se identificó en estas fuentes una comparación directa de las tres familias sobre Qwen2.5-1.5B-Instruct y el VaR diario de Bitcoin.
