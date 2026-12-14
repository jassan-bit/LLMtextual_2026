# Comparación prospectiva de V3.1 con V2

14 de diciembre de 2026 · [Versión de partida](https://github.com/jassan-bit/LLMtextual_2026/tree/2e4ea9d0927439d50333abf022e82cdc26ba1aa3) · [Acta de V3.1](release_v31.md) · [Control en CPU](control_cpu_v31.md)

Este suplemento especifica los contrastes exploratorios solicitados después de estudiar V2 y antes de observar predicciones de V3.1. El protocolo de generación, sus huellas y el criterio de selección se conservan. La [tabla de escenarios](../../results/diagnostics/e1_v3/design_power_v31.csv) se calcula con los recuentos publicados de V2 y supuestos explícitos sobre transiciones. Contiene cero observaciones de V3.1.

## Pregunta principal y unidades

¿En cuántos de los mismos 17 boletines completa cada modelo las cinco dimensiones bajo cada procedimiento? Para el modelo $m$, el documento $i$, su ventana $w$ y la versión $v$, sea $W_{imwv}$ el indicador de validez estructural de la ventana según su protocolo. En V3.1 se exigen JSON nativo, identificadores admitidos, contrato expandido y terminación EOS. Las alarmas de presupuesto se informan por separado. Con $D_{imv}=\prod_w W_{imwv}$, la diferencia principal es

$$
\Delta_m=\frac{1}{17}\sum_{i=1}^{17}(D_{im,3.1}-D_{im,2})=\frac{g_m-\ell_m}{17}.
$$

Aquí $g_m$ cuenta boletines recuperados y $\ell_m$ boletines perdidos. Cada ventana permanece unida a su documento. Una respuesta fallida registrada cuenta como fallo. Una posición de estado incierto exige auditar el registro y aplazar el contraste hasta disponer de los pares completos. Las cifras agregadas por versión por sí solas no identifican qué documentos cambiaron.

## Siete preguntas y denominadores

| Pregunta | Comparación de V3.1 menos V2 | Interpretación |
|---|---|---|
| H1. Completitud | Diferencia de proporciones de documentos completos sobre 17 | Un aumento indica mejora estructural. Se informan ganancias y pérdidas |
| H2. Truncamiento | Diferencia de truncamientos confirmados sobre 29 ventanas por modelo | Una caída es favorable. Las excepciones y el mero alcance del límite en V1 se separan |
| H3. Cobertura por dimensión | Por cada dimensión, proporción de ventanas con registro válido y fracción de tokens de salida utilizados | La primera cuenta 29 oportunidades. La segunda usa todos los tokens, incluidos los prefijos incompletos. Se distingue si la dimensión se inició. El orden y la atribución de tokens cambian la interpretación |
| H4. Evaluabilidad | F1 binario de la clase numérica sobre predicciones válidas, más la tasa de ceros sobre todas las referencias NE | Presentar también inválidos y abstenciones. Un descenso de ceros provocado por más fallos no demuestra mejora |
| H5. Coincidencia | Aciertos exactos sobre 85 oportunidades por lectura y sobre 17 por dimensión. Comparación secundaria sobre casos válidos en ambas versiones | Los fallos reciben cero aciertos. Se publica también la exactitud condicionada de cada versión con su propio denominador |
| H6. Eficiencia | Segundos de generación de las 29 ventanas divididos por documentos completos. Unidades estimadas a tarifa común y facturación observada por separado | Se incluyen los intentos fallidos en el numerador. Con cero documentos completos el cociente queda indefinido. Carga, cifrado, escritura y espera se informan aparte si se miden |
| H7. Estructura y semántica | Tabla conjunta del cambio de H1 y H5, errores entre documentos comunes y errores entre documentos recuperados | Diagnóstico de coexistencia de mejoras y errores, sin prueba adicional de superioridad |

La consolidación respeta el contrato de cada versión. Para H3, si falta un indicador comparable, se presenta como indeterminado. Para H4 y H5 se mantienen matrices de cinco filas y seis columnas con una columna de inválidos. Se cuantifica también cuántas referencias NE hay entre los ceros emitidos, una pregunta distinta de la tasa de ceros entre los NE de referencia. MAE y kappa lineal usan solo pares mutuamente numéricos. Los kappas sin variación suficiente y el macro-F1 de cinco clases sin soporte se dejan vacíos.

Se evalúan A y B por separado. La asistencia de IA y la exposición de B a A limitan la interpretación del acuerdo. La literalidad mecánica y el respaldo económico se evalúan por separado. La adjudicación independiente, la puntuación $S$ y el micro-F1 de episodios quedan sujetos a los [requisitos de selección](selection_v3.md).

## Inferencia y sensibilidad

1. Emparejar por versión documental y familia, en orden de primera fecha e identificador. Verificar las 17 familias distintas. Comparar los tres referentes sobre las mismas claves. Las 87 combinaciones de modelo y ventana no constituyen 87 noticias independientes.
2. Para H1, contrastar simetría de discordancias con McNemar exacto bilateral por modelo. Si $n=g+\ell$, el valor es $\min(1,2\Pr[X\leq\min(g,\ell)])$ con $X\sim\mathrm{Binomial}(n,1/2)$. Sin discordancias se informa 1 por convención. Aplicar Holm a los tres contrastes de H1 con nivel familiar de 0,05. Es una familia exploratoria distinta de la comparación futura del verificador. La interpretación exacta supone independencia entre familias y simetría bajo la hipótesis nula.
3. Usar 10.000 remuestreos de familias con semilla 1701. Cada extracción conserva todas las ventanas y dimensiones, ambos lectores y todas las condiciones. Recalcular los cocientes como razón de sumas en cada réplica. Usar percentiles 2,5 y 97,5 para los intervalos marginales de las diferencias. Omitir el intervalo cuando alguna réplica carezca de denominador e informar el recuento. Evaluar bloques temporales circulares de 2, 4 y 8 familias como sensibilidad.
4. Presentar las diferencias de tasas en puntos porcentuales. Los cambios relativos usan la medida de V2 como denominador únicamente si es positiva. Una diferencia nula observada o un intervalo amplio no acreditan equivalencia. Para H2–H7 se informan estimaciones descriptivas y limitaciones. Una caída del costo o del truncamiento es favorable.
5. La comparación cambia a la vez representación, gramática y límite de salida. Una ablación futura repetiría V3.1 a 1.024 tokens preservando las mismas ventanas, entradas, pesos, precisión y reglas. Su contraste con V3.1 a 2.048 aislaría el cambio de límite dentro de ese procedimiento. Compararla con V2 a 1.024 dejaría agrupados los cambios restantes. Esta propuesta requiere autorización independiente.

## Qué se puede detectar con 17 familias

Si no se pierde ningún boletín, seis ganancias dan un valor bilateral de 0,03125 y siete dan 0,015625. Siete son suficientes para superar el primer umbral de Holm de 0,05/3. Los siguientes umbrales dependen del orden de los tres valores.

| Referente | Completos en V2 | Máxima ganancia posible | Probabilidad de detectar mejora en el escenario ilustrativo |
|---|---:|---:|---:|
| Qwen | 1/17 | 16 boletines | 77,28 % |
| Llama | 0/17 | 17 boletines | 83,38 % |
| Gemma | 16/17 | 1 boletín | 0 % |

El escenario de la tabla supone que se recupera cada fallo con probabilidad 0,50 y se conserva cada acierto. Para $k$ boletines válidos en V2 y probabilidades hipotéticas $p$ de recuperación y $q$ de pérdida, se enumeran $G\sim\mathrm{Binomial}(17-k,p)$ y $L\sim\mathrm{Binomial}(k,q)$ independientes. Se suma la probabilidad de los pares con $G>L$ y valor bilateral inferior o igual a 0,05/3. Es un umbral conservador por modelo. Estimar la potencia conjunta de Holm requeriría modelar la dependencia entre modelos. Los escenarios no predicen los resultados.

En Gemma, pasar de 16 a 17 sería una ganancia de 5,88 puntos porcentuales con una sola discordancia y valor bilateral 1. Este panel no permite probar una mejora de completitud de Gemma mediante ese contraste. Sigue siendo útil para medir pérdidas de cobertura y examinar la confusión entre NE y cero. La selección entre diez candidatos requiere otras familias.

## Reproducción

El [módulo](../../src/v31_contrasts.py) lee el [resumen cerrado de V2](../../results/colab/E1-ESTRUCTURA-V2-01/comparison.csv) para los escenarios. La función `compare_documents` recibe los indicadores emparejados una vez que existan. La función `paired_ratio` admite totales de familia y pesos comunes para cocientes. Las [pruebas](../../tests/test_v31_contrasts.py) emplean controles sintéticos y comparan las colas exactas con el cálculo binomial de SciPy.

```bash
python -m src.v31_contrasts
python -m unittest discover -s tests -p 'test_v31_contrasts.py'
```
