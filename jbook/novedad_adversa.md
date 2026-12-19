# ¿Una noticia adversa y novedosa anticipa pérdidas de Bitcoin?

**Rama textual de la tesis · Revisión focalizada del 18 de diciembre de 2026**

La literatura justifica estudiar si la novedad de un hecho adverso añade información a la que ya da su gravedad aparente. La evidencia más cercana documenta reacciones de Bitcoin, deterioro de liquidez y aumentos de volatilidad. De estos resultados no se deduce que la cola inferior del retorno del día siguiente sea más negativa.

[23 estudios y método de revisión](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_adversa/README.md) · [Matriz de evidencia](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_adversa/evidencia.csv) · [Diseño candidato](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_adversa/propuesta.md)

## Punto de partida congelado

En [608 pronósticos históricos](novedad_balance.md), la mejora de M2-QT frente a M2-T fue −0,63 % al 95 % y −1,79 % al 99 %. Ambos intervalos descriptivos incluyeron cero. El contraste al 95 % cambió de −1,25 % en 2025 a +0,25 % entre enero y agosto de 2026. El protocolo y los resultados favorables y desfavorables quedan vinculados al [commit anterior](https://github.com/jassan-bit/LLMtextual_2026/tree/619343be6eed911f4e1e15d83200bf17eee65486/results/var_btc_cpu/m2_2025/novedad_balance).

La hipótesis direccional surgió después de observar esos resultados. Cualquier reanálisis de esos años es exploratorio. Esta revisión no añadió una nueva serie a CAViaR.

## 1. Noticias adversas y riesgo bajista

[Milunovich y Lee (2022)](https://doi.org/10.1016/j.econlet.2022.110893) estiman una caída cercana al 1,51 % en Bitcoin durante las fechas de ciberataques de su muestra de 2012 a 2021. En 2019–2021 el efecto se debilita y pierde significación. Una noticia publicada después de la caída puede describirla con precisión y aportar poco para mañana.

[Lyócsa et al. (2020)](https://doi.org/10.1016/j.jedc.2020.103980) encuentran efectos especialmente intensos de los ataques en la parte alta de la distribución de volatilidad. El cuantil alto de la varianza realizada admite saltos de ambos signos. Nuestro objetivo es el cuantil bajo del retorno. [Galati et al. (2025)](https://doi.org/10.1016/j.jeconbus.2024.106196) observan deterioro de liquidez y mayores costes durante la congelación de retiros en FTX. Ese mecanismo da una razón económica para registrar el evento, con cautela al trasladar una dislocación local a BTCUSDT.

En otro diseño, [Anastasiou et al. (2021)](https://doi.org/10.1016/j.frl.2021.101928) relacionan sentimiento de crisis con riesgo de desplome en criptoactivos. En acciones internacionales, [Liu et al. (2023)](https://doi.org/10.1016/j.jempfin.2023.04.007) documentan que una mayor cobertura de malas noticias puede asociarse con menor riesgo posterior de desplome. El efecto de revelar información no tiene por qué coincidir con el daño económico del hecho revelado.

## 2. Novedad semántica negativa

[Glasserman y Mamaysky (2019)](https://doi.org/10.1017/S0022109019000127) relacionan la combinación de noticias inusuales y tono adverso con mayor volatilidad bursátil posterior. Con tono favorable cambia el signo de la relación. [Calomiris y Mamaysky (2019)](https://doi.org/10.1016/j.jfineco.2018.11.009) estudian frecuencia, tono por tema y rareza del lenguaje en 51 economías e incluyen caídas acumuladas entre sus resultados. Son los antecedentes conceptuales más próximos a la interacción propuesta. El activo, la métrica de novedad y el horizonte son distintos de los de esta investigación.

[Humann et al. (2026)](https://doi.org/10.1016/j.frl.2026.110475) cuantifican distancia semántica frente a comunicaciones previas del FOMC. Su evidencia separa magnitud y dirección de la reacción. En criptomonedas, [Rognone et al. (2020)](https://doi.org/10.1016/j.irfa.2020.101462) ya ponderan sentimiento por novedad con datos intradía. La aportación que queda por evaluar es más estrecha. ¿Añade la novedad semántica de los hechos adversos información sobre el cuantil siguiente después de controlar tanto su frecuencia como su novedad léxica?

## 3. Asimetría entre información favorable y adversa

[Kumar Kulbhaskar y Subramaniam (2023)](https://doi.org/10.1016/j.econmod.2023.106397) encuentran mayor incidencia de noticias negativas que positivas sobre los retornos de Bitcoin. [Kreuzer et al. (2026)](https://doi.org/10.1007/s11147-025-09223-6) también identifican una relación asimétrica en futuros de BTC. En cambio, [Rognone et al. (2020)](https://doi.org/10.1016/j.irfa.2020.101462) encuentran respuestas positivas en Bitcoin bajo ambos signos en su diseño intradía. Las diferencias de instrumento, fuente y momento de observación impiden trasladar un signo fijo al cuantil diario.

[Auer y Claessens (2018)](https://www.bis.org/publ/qtrpdf/r_qt1809f.htm) muestran por qué importa distinguir una prohibición de una aclaración regulatoria. La palabra regulación por sí sola no indica deterioro. También conviene separar una entidad que suspende retiros de otra que anuncia su reanudación.

## 4. Incertidumbre financiera textual

[Lucey et al. (2022)](https://doi.org/10.1016/j.frl.2021.102147) distinguen incertidumbre sobre el precio y sobre la política de criptomonedas. [Audrino et al. (2024)](https://www.snb.ch/en/publications/research/working-papers/2024/working_paper_2024_12) aportan una vía contextual para medir incertidumbre mediante modelos de lenguaje. [Manela y Moreira (2017)](https://doi.org/10.1016/j.jfineco.2016.01.032) vinculan lenguaje periodístico con volatilidad implícita y preocupación por desastres. En conjunto motivan medir la duda explícita por separado. Una pérdida confirmada puede ser grave y estar fuera de duda. Una decisión pendiente puede aumentar la incertidumbre sin identificar todavía al perjudicado.

[Loughran y McDonald (2011)](https://doi.org/10.1111/j.1540-6261.2010.01625.x) justifican revisar la semántica financiera de las palabras. En este proyecto el diccionario D mide densidad de términos de riesgo. Reutilizarlo como etiqueta de deterioro sin validar el contexto confundiría exposición temática, negación y dirección económica.

## 5. Indicadores para la cola de retornos

[Kang et al. (2024)](https://doi.org/10.1016/j.procs.2024.08.258) encuentran mejoras al usar sentimiento de ChatGPT para aproximar un VaR de Bitcoin simulado. [Kwon (2021)](https://doi.org/10.1186/s40854-021-00297-3) relaciona factores de incertidumbre con el VaR de Bitcoin bajo una extensión de CAViaR. Ambos trabajos son relevantes para el objetivo financiero, aunque ninguno identifica la interacción concreta que proponemos. [Fiszeder et al. (2026)](https://doi.org/10.1186/s40537-026-01392-x) encuentran que el mejor ajuste del sentimiento de titulares de Bitcoin no se traduce en mejoras significativas fuera de muestra para retornos y volatilidad.

[Bernardi et al. (2017)](https://doi.org/10.1080/1351847X.2015.1106959) evalúan noticias y VaR en sectores europeos. [Adämmer et al. (2025)](https://doi.org/10.1016/j.ijforecast.2024.05.007) estudian información textual incremental en pronósticos cuantílicos macroeconómicos. En petróleo, el documento de trabajo de [Abeyie (2026)](https://doi.org/10.2139/ssrn.7320536) atribuye las ganancias principalmente al volumen de cobertura. Son razones para mantener controles fuertes. La comparación mediante pérdida cuantílica condicional se apoya en [Giacomini y Komunjer (2005)](https://doi.org/10.1198/073500105000000018).

## Cómo interpretar un titular

Ejemplos hipotéticos. El grado de novedad solo se determina al comparar el titular con el historial disponible.

| Texto resumido | Hecho adverso | Qué información queda abierta |
|---|---|---|
| Un exchange suspende retiros de BTC por un déficit de reservas | Sí, dificultad operativa y posible deterioro de solvencia | Exposición del resto del mercado y momento de la reacción |
| El exchange niega haber suspendido retiros | No hay confirmación de la suspensión | Credibilidad y posible incertidumbre |
| Tras el ataque, la plataforma restablece todos los retiros | La novedad principal es recuperación | El ataque puede ser información antigua |
| Bitcoin pierde 12 % y toca un mínimo mensual | Movimiento de precio ya realizado | Falta un hecho adverso adicional que explique persistencia |
| El regulador aplaza una decisión sobre un ETF | Incertidumbre posible | No equivale automáticamente a rechazo |
| Bitcoin marca un máximo histórico | Hecho de precio, sin deterioro explícito | No permite asignar riesgo bajo al día siguiente |

## Recomendación

Primero verificar que la clasificación automática separa deterioro, recuperación, negación y movimiento ya realizado. Después comprobar en datos de desarrollo cuántos días y acontecimientos independientes sostienen la interacción. Antes de observar la reserva, fijar una sola comparación principal, la regla de disponibilidad y la fecha de cierre. El [diseño candidato](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/novedad_adversa/propuesta.md) especifica esa comparación y sus límites.

La revisión aporta fundamento para una hipótesis nueva. No establece que Qwen supere a TF-IDF ni identifica una dirección de riesgo a partir de la novedad por sí sola.
