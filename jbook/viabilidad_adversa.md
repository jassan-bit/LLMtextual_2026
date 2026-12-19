# Viabilidad de la novedad adversa de Bitcoin

**Decisión.** Detener la incorporación de la interacción adversa al CAViaR actual. Además de errores de clasificación, hay una limitación de identificación en la primera ventana de ajuste. El diagnóstico se realizó en CPU con los vectores existentes. No se leyeron retornos, excepciones ni pérdidas para construir o evaluar las etiquetas.

[Protocolo y reglas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/adversa/protocolo.md) · [Tablas y réplica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/adversa/README.md) · [Reserva](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/adversa/reserva.md)

## 1. Detección automática

Se revisaron 9.908 titulares en inglés, con 856 fechas activas. La regla exige una mención de Bitcoin o una entidad vinculada y un patrón adverso de liquidez, insolvencia, seguridad o prohibición. Da prioridad a expresiones de negación, recuperación y modalidad. La coexistencia de palabras en un titular aproxima el vínculo económico con errores. El [commit de reglas](https://github.com/jassan-bit/LLMtextual_2026/commit/7e1a1c65b69dfad909c63c3f79bc1b7cfdcbde79) precedió a la inspección contextual de esta auditoría. Ya se conocían los conteos preliminares y se habían visto ejemplos del corpus en otros estudios.

| Etiqueta principal de la regla | Titulares |
|---|---:|
| Negación | 18 |
| Recuperación | 27 |
| Incertidumbre o modalidad | 3.518 |
| Alerta adversa | 29 |
| Ambiguo | 52 |
| Lenguaje de mercado | 1.508 |
| Otros | 4.756 |

Son activaciones de patrones, sin calibración de probabilidades. Las 29 alertas se descomponen en 15 de seguridad, 7 de solvencia, 5 de regulación y 2 de liquidez. Como comprobación cualitativa posterior se inspeccionaron las 18 negaciones, las 27 recuperaciones y 30 casos de modalidad sorteados con semilla 191226. Ninguna de las 27 recuperaciones identificó inequívocamente una restauración operativa de custodia o retiros. Se confundieron reanudación de compras, tendencias de precio y acontecimientos ajenos. También hubo negaciones de identidad y preguntas retóricas. El uso de signos de interrogación y términos como will explica por qué la etiqueta de incertidumbre es tan amplia.

## 2. Comprobación contextual y tamaño de muestra

Un segundo filtro léxico amplio reunió 191 textos, incluidas las 29 alertas. Se añadieron 50 titulares aleatorios del complemento. El asistente leyó los 241 en orden mezclado sin la columna de predicción. El estándar interno pidió una acción vigente o recién comunicada, un sujeto y un daño explícito. Se incluyeron, entre otros, pérdidas directas de BTC, insolvencias de operadores vinculados y restricciones de retiros. El alcance económico de una pérdida individual para BTCUSDT es incierto. Se trataron como dudosas las atribuciones insuficientes, denuncias sin confirmar y vínculos temporales o económicos inciertos.

| Detector | Compatible | Dudoso | Descartado | Total |
|---|---:|---:|---:|---:|
| Activado | 15 | 1 | 13 | 29 |
| Sin activar | 3 | 23 | 186 | 212 |
| Total | 18 | 24 | 199 | 241 |

La fracción compatible entre alertas fue 15/29 (51,72 %). Dentro de esta selección se detectaron 15 de los 18 compatibles. No es una estimación de sensibilidad del corpus. La muestra se enriqueció por vocabulario, el propio asistente diseñó las reglas y no hubo revisión humana independiente. Ninguno de los 50 controles aleatorios resultó compatible, pero eso no demuestra ausencia de otras omisiones. Los 18 hallazgos son casos localizados, no un censo definitivo.

Las falsas alertas incluyen usos figurativos del verbo robar, prohibiciones que afectan a otros activos, una negación contraída y noticias judiciales sobre hechos antiguos. Entre las omisiones hubo un cierre de red de cajeros y una referencia a un ataque todavía en curso. No se retocaron los patrones tras leer estos resultados.

Los 18 casos compatibles se agruparon tentativamente en 10 familias según entidad y hecho. Seis se refieren a una misma crisis de un operador de cajeros. Yahoo aportó 13, Bitcoin.com cuatro y NewsBTC uno. Estas agrupaciones son interpretativas, no eventos independientes verificados. Varias noticias de una familia pueden corresponder a etapas diferentes.

## 3. Soporte matemático

La [propuesta anterior](novedad_adversa.md) requiere titulares adversos y no adversos el mismo día. Se reconstruyó la novedad de Qwen con corrección de iniciales y TF-IDF con archivo balanceado de cinco antecedentes de NewsBTC y cinco de Yahoo durante los 30 días naturales anteriores. Se reprodujeron las medias anteriores. Hubo 827 días activos con historia completa, 221 de calibración y 606 de aplicación. Los otros 29 días activos pertenecen al inicio del archivo. Los días sin titulares quedan sin señal.

| Escenario | Titulares marcados de 9.908 | Días mixtos de 827 | Calibración 2024 | 2025 | Enero–agosto 2026 | Aplicación sobre 606 |
|---|---:|---:|---:|---:|---:|---:|
| Regla congelada | 29 | 24 | 2 | 6 | 16 | 22 (3,63 %) |
| Solo compatibles localizados | 18 | 12 | 1 | 1 | 10 | 11 (1,82 %) |
| Compatibles más dudosos | 42 | 34 | 2 | 10 | 22 | 32 (5,28 %) |

En las sensibilidades, los titulares no revisados se dejaron sin activación. Incluir todos los dudosos ilustra sensibilidad y no constituye una cota superior poblacional. Los 11 días mixtos estrictos forman siete bloques al abrir uno nuevo tras más de siete días de separación. El criterio es temporal, no una prueba de independencia. Diez de los 11 días se concentran en el segundo periodo.

Se calculó la covarianza diaria con denominador poblacional tanto por productos centrados como por la identidad siguiente, con a igual a la proporción adversa y las barras correspondientes a las medias por clase.

$$
C_t^r=a_t(1-a_t)(\bar n_{1,t}^r-\bar n_{0,t}^r).
$$

En todos los días mixtos ambas covarianzas fueron distintas de cero. En los otros 595 días de aplicación del escenario estricto la covarianza es mecánicamente cero. En los 11 mixtos los signos de Qwen y TF-IDF coincidieron siete veces. El tamaño no permite concluir que una representación supere a la otra.

### Por qué el primer ajuste no identifica el aporte incremental

Las tres columnas propuestas son la proporción adversa, la covarianza TF-IDF y la covarianza Qwen. Todas se anulan en días sin activación. Si solo hay h filas con activación, el rango de estas tres columnas no supera el mínimo entre h y tres. En el bloque inicial de 2024 la regla automática tiene dos días activos de señal, y el escenario estricto uno. Por tanto, sus rangos máximos son dos y uno. En el escenario estricto la limitación persiste hasta el cierre de 2025. Centrar columnas con intercepto no aumenta su contribución independiente. Bajo la misma persistencia compartida, aplicar a todas el mismo filtro lineal tampoco elimina una dependencia exacta.

Este límite corresponde a la especificación y al inicio histórico propuestos. No prueba que toda representación direccional sea imposible. Una penalización puede escoger una solución numérica, pero no crea información que permita atribuir efectos separados en esas filas.

## 4. Reserva y decisión

Se conserva como candidata la ventana objetivo del 1 de enero al 31 de diciembre de 2027, condicionada a que el protocolo quede cerrado antes del inicio del 31 de diciembre de 2026 UTC. Septiembre–diciembre de 2026 se mantiene como transición. No se abrió ninguna ventana nueva ni se activó un bloqueo de datos. Véanse las [condiciones de reserva](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/adversa/reserva.md).

La siguiente decisión es si merece la pena validar de forma independiente una definición más precisa de deterioro. Antes de estimar pérdidas habría que confirmar en desarrollo el soporte y rango de la especificación elegida y evitar confundir una ampliación de vocabulario con una mejora de detección. Los [resultados económicos previos](novedad_balance.md) permanecen congelados.
