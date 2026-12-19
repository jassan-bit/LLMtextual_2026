# ¿Cuánto historial financiero puede recuperarse para el VaR de Bitcoin?

**Auditoría de alcance y sensibilidad · 19 de diciembre de 2026**

La opción más limpia con los datos actuales es reconstruir en una etapa posterior un modelo de mercado M0 para los 731 días de 2024 y 2025. Eso añadiría 366 fechas respecto de los 365 días de calibración actuales. No se han generado esos pronósticos. El calendario está verificado y los parámetros descriptivos de la cola se calcularon exclusivamente con los excesos de 2025 ya disponibles.

[Tablas y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/historia_financiera) · [Diagnóstico anterior](muestra_evt.md) · [Fundamento de CAViaR–EVT](revision_calibracion_evt.md)

## 1. Datos y continuidad

Se verificó el SHA-256 del archivo histórico de mercado y se seleccionó BTCUSDT spot en UTC. Hay un registro de calendario por día entre el 1 de enero de 2020 y el 31 de diciembre de 2025. Se exigió el mismo criterio del archivo original para considerar utilizable un cierre, con indicador completo, 1.440 minutos, cero marcas de cierre inválidas y precio positivo finito. No se rellenaron ausencias ni se calcularon retornos de más de un día como si fueran diarios.

| Año | Días | Cierres válidos | Incompletos | Retornos diarios | Retorno y rezago válidos |
|---|---:|---:|---:|---:|---:|
| 2020 | 366 | 358 | 8 | 349 | 340 |
| 2021 | 365 | 358 | 7 | 351 | 344 |
| 2022 | 365 | 365 | 0 | 365 | 365 |
| 2023 | 365 | 364 | 1 | 363 | 362 |
| 2024 | 366 | 366 | 0 | 366 | 366 |
| 2025 | 365 | 365 | 0 | 365 | 365 |
| Total | 2.192 | 2.176 | 16 | 2.159 | 2.142 |

Cada retorno logarítmico diario utiliza dos cierres consecutivos. El par formado por el retorno y su rezago necesita tres. Las 2.142 filas disponibles se distribuyen en 17 tramos. No se puede aplicar una recursión diaria a todas como si fueran consecutivas. Las 16 exclusiones son del archivo consolidado. No demuestran que el mercado haya permanecido cerrado ni que resulte imposible documentar un cierre por otra vía.

El último día incompleto es el 24 de marzo de 2023. El [inventario existente de datos de Binance del proyecto de Deep Learning](https://github.com/jassan-bit/DeepLearning_202630/blob/main/data/README.md) también registra 80 minutos ausentes y una marca de cierre anómala en marzo de 2023. Su tabla de observaciones no aportó el cierre faltante. No se incorporaron nuevos proveedores.

## 2. Pronósticos existentes y potenciales

El archivo de M0 contiene 717 fechas de 2025 y 2026, con 365 para calibración y 352 para evaluación exploratoria. Se verificó la coherencia de sus 24 orígenes mensuales con 120 filas de selección de persistencia, los tamaños de entrenamiento y la coincidencia de los retornos de 2025 con los cierres UTC. El primer ajuste original tuvo 253 pares desde el 23 de abril de 2024. No se localizaron pronósticos M0 compatibles anteriores a 2025 en los materiales revisados. Estos registros documentan una reconstrucción retrospectiva con cortes temporales. No certifican emisión en tiempo real.

Para comparar calendarios se usaron el mínimo inicial de 253 pares del código anterior y actualizaciones al comienzo de cada mes. El mínimo reproduce el diseño previo. No constituye un umbral de suficiencia estadística.

| Calendario | Primer objetivo | Fechas previas a 2025 | Hasta fin de 2025 | Excepciones nominales 95 % / 99 % |
|---|---|---:|---:|---:|
| M0 archivado, calibración | 01/01/2025 | 0 | 365 | 18,25 / 3,65 |
| Tramo continuo | 01/01/2024 | 366 | 731 | 36,55 / 7,31 |
| Tramos con reinicio | 01/10/2022 | 540 | 905 | 45,25 / 9,05 |
| Reparación hipotética de los 16 cierres | 01/10/2020 | 1.553 | 1.918 | 95,90 / 19,18 |

Las tres últimas filas describen capacidad de calendario y expectativas bajo calibración nominal. No son recuentos de pérdidas observadas ni de episodios independientes. Los intervalos entre excepciones no se pueden reconstruir a partir de estas expectativas.

- **Tramo continuo.** Hay 1.013 cierres válidos desde el 25 de marzo de 2023. El primer par válido es del 27 de marzo. El 1 de enero de 2024 ya habría 280 pares previos. Hay 24 orígenes mensuales completos. Los diseños iniciales de constante y retorno absoluto rezagado tienen rango dos. Se debe reconstruir también 2025 porque la historia inicial habría cambiado.
- **Reinicio.** Se añaden 174 objetivos entre el 1 de octubre de 2022 y el 23 de marzo de 2023. Los parámetros y el estado se reiniciarían tras el hueco. Este tramo serviría para estudiar sensibilidad. No conviene medir distancias entre eventos o pasar bloques de remuestreo a través de la interrupción.
- **Reparación.** Requeriría verificar cada cierre y su procedencia y documentar cualquier cambio en los requisitos de completitud. No se utilizó en los cálculos de cola.

Como sensibilidad, al exigir 365 pares iniciales quedarían 640 fechas continuas o 722 con reinicio. Al exigir 730 quedarían 275 y al exigir 1.000 no quedaría ningún mes elegible antes de 2026 bajo el calendario mensual continuo. No se escogió el inicio en función del desempeño.

![Historia potencial y sensibilidad de la GPD](../results/var_btc_cpu/m2_2025/historia_financiera/historia.svg)

## 3. Estabilidad descriptiva de la Pareto generalizada

Para aislar el efecto de la muestra se mantuvo el umbral de pérdidas U igual al negativo del cuantil del 5 % archivado. Solo en fechas donde la pérdida L supera U se calcula el exceso relativo X = L/U − 1. Se estimaron los parámetros de una Pareto generalizada (GPD) de localización cero mediante momentos L, sin entrenar una arquitectura ni producir pronósticos. La elección es exploratoria. Se usó una única regla de estimación en los tres modelos, sin optimizarla en 2026.

En la convención de forma ξ positiva para una cola de tipo Pareto, la primera medida L₁ es el promedio y L₂ es la mitad de la diferencia absoluta media sobre pares distintos. Con media finita y escala β positiva se cumple

$$
L_1=\frac{β}{1-ξ},\qquad
L_2=\frac{β}{(1-ξ)(2-ξ)},\qquad
\widehat{ξ}=2-\frac{L_1}{L_2},\qquad
\widehat{β}=L_1(1-\widehat{ξ}).
$$

Se verificó la implementación con momentos ponderados por probabilidad y con la función de cuantiles de SciPy. Véanse [Hosking y Wallis (1987)](https://doi.org/10.1080/00401706.1987.10488243) y las [fórmulas de momentos L](https://www.quantargo.com/help/r/latest/packages/lmomco/2.3.6/lmomgpa). En algunas referencias el signo de la forma es el opuesto.

| Base archivada | Excesos 95 % | Forma ξ | Escala β | Rango de ξ al omitir uno | Multiplicador teórico 95→99 |
|---|---:|---:|---:|---:|---:|
| M0, mercado | 16 | −0,182 | 0,481 | [−0,354, −0,101] | 1,670 |
| M2-L, simétrico con controles léxicos | 22 | 0,325 | 0,322 | [−0,111, 0,372] | 1,680 |
| AS_M2-L, asimétrico con controles léxicos | 21 | 0,089 | 0,516 | [−0,341, 0,154] | 1,893 |

El multiplicador descriptivo es uno más el percentil 80 de los excesos relativos bajo el supuesto de excedencia del 5 % y estabilidad de la distribución condicional. No se aplicó a las pérdidas de 2026. Los rangos son extremos de las omisiones, sin interpretación como intervalos de confianza.

**La estimación de la forma cambia de signo en las dos bases léxicas.** En AS_M2-L retirar el exceso más grande lleva ξ de 0,089 a −0,341. La distribución resultante asigna un extremo superior finito por debajo del propio evento retirado. En M2-L ocurre lo mismo al pasar de 0,325 a −0,111. En M0 el signo se conserva ante omisiones individuales, pero puede cambiar al retirar un episodio de eventos conectados por intervalos de hasta siete días. No se identifica de forma robusta si la cola tiene extremo finito. Esto no establece que el mecanismo generador sea distinto entre modelos.

La concentración no se resuelve agrupando los eventos. En AS_M2-L hay 17 grupos con separación máxima de cuatro días consecutivos entre excedencias de un grupo, y 12 con siete días. En ambos casos la omisión de un grupo cambia el signo. Los datos actuales permiten un diagnóstico de influencia. No demuestran ajuste adecuado de la GPD, independencia ni estabilidad entre umbrales.

## 4. Referencia financiera propuesta

1. Mantener M0 como referencia de mercado sin noticias. Conservar intacta la versión archivada y reconstruir, solo si se autoriza, una trayectoria homogénea de 2024–2025 con el calendario continuo. No encadenar datos faltantes ni interpolar precios.
2. En cada origen mensual usar solo objetivos anteriores al mes, evaluando la rejilla histórica de persistencia {0 · 0,5 · 0,8 · 0,9 · 0,95} con el mismo criterio y desempate. El estado se actualizaría diariamente con el retorno hasta la víspera. Registrar los cortes, huellas, parámetros y estado inicial. La información del día objetivo solo se libera después de emitir su pronóstico.
3. Comprobar la causalidad truncando los insumos en fechas de control y exigiendo idénticos pronósticos para el prefijo. Registrar las excepciones y los episodios realmente recuperados, la cobertura y el orden de los cuantiles. No presentar la ejecución retrospectiva como una reserva independiente.
4. Antes de evaluar un ajuste EVT en cada fecha, su estimación debe usar solo excesos ya observados. Para calibrar al cierre de 2025 se podrían usar los 731 residuos que produciría la reconstrucción. No se puede evaluar esa misma corrección como si hubiera estado disponible en 2024.
5. En la comparación textual usar la misma base financiera congelada y las mismas fechas emparejadas. Comparar controles financieros, volumen, diccionario y TF-IDF antes de añadir cada LLM. Los días anteriores al corpus no se codifican como días sin noticias. Las fechas de 2024 usadas para construir las representaciones textuales no son validación independiente del LLM. Qwen requiere recuperar sus vectores por titular para replicar las agregaciones.

**Decisión.** La ampliación financiera es viable sin nuevos datos en el tramo continuo. La reconstrucción histórica y la validación de una referencia predictiva quedan pendientes. No se reestimó CAViaR ni se usó el desempeño de 2026 para seleccionar configuraciones. No se ejecutaron LLM ni Colab. Se mantuvo intacta la reserva de 2027.
