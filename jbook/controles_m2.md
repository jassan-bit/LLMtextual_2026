# ¿Se puede atribuir a la información semántica la mejora del VaR?

**BTCUSDT · Enero a agosto de 2026 · Análisis exploratorio posterior a la evaluación conjunta**

El resultado original de +2,67 % al 99 % se reproduce, pero la evidencia no permite atribuirlo al contenido semántico de los titulares disponibles el día anterior. El diccionario presentó menor pérdida, la mayor parte de la ganancia puntual persistió al excluir Bitcoin.com y la señal alineada quedó por debajo de la mayoría de las versiones retrasadas. El efecto del ajuste de los parámetros y de la historia del modelo sigue siendo una explicación posible.

![Contrastes por modelo y sensibilidad a la fecha](../results/var_btc_cpu/m2_2025/controles/figura.svg)

Se mantuvieron las 243 fechas de la [evaluación conjunta](caviar_conjunto.md), el límite de persistencia 0,95, la rejilla, la reestimación mensual y las restricciones económicas y de orden. Se verificaron las dos trayectorias originales con tolerancia absoluta de 10⁻⁹. Las ganancias son 100 por uno menos el cociente entre pérdida cuantílica media ampliada y de referencia. Se informan intervalos descriptivos del 95 % con 5000 remuestreos emparejados en bloques circulares de 14 días. Se incluyen en los archivos sensibilidades de 7 y 28 días. Estos controles se diseñaron después de conocer el resultado. No constituyen una nueva prueba confirmatoria.

## 1. Control léxico

Se aplicó el [diccionario de M1-D](m1d_mc.md) sin modificar su vocabulario. Se incluyen todas las noticias admisibles. Para cada titular se contó la densidad por mil palabras y se tomó la media diaria. Los predictores auxiliares siguen el mismo escalado máximo absoluto calculado en cada ventana de ajuste. La restricción original trata a cada variable adicional al volumen en el intervalo de −1 a 1, aunque la densidad léxica solo toma valores no negativos.

| Mercado y volumen más | Pérdida 95 % | Pérdida 99 % | Excepciones 95 % / 99 % | Cruces |
|---|---:|---:|---:|---:|
| Ningún otro predictor | 0,280253 | 0,107023 | 9 / 4 | 0 |
| Residual de Qwen | 0,280087 | 0,104170 | 10 / 3 | 0 |
| Diccionario | 0,278996 | 0,099541 | 11 / 4 | 0 |
| Diccionario y residual | 0,280191 | 0,103660 | 12 / 3 | 0 |

| Contraste al 99 % | Ganancia | Intervalo descriptivo |
|---|---:|---:|
| Añadir Qwen al volumen | +2,67 % | +0,33 a +3,97 % |
| Añadir diccionario al volumen | +6,99 % | −1,53 a +12,18 % |
| Sustituir el diccionario por Qwen | −4,65 % | −10,41 a +4,03 % |
| Añadir Qwen conservando el diccionario | −4,14 % | −10,52 a +4,62 % |

El último contraste es el más directo para el contenido incremental. Al 95 % también fue desfavorable (−0,43 %, intervalo −3,31 a +3,60 %). Los intervalos incluyen cero en ambos niveles. El diccionario consiguió la menor pérdida puntual, pero al 99 % su prueba DQ rechazó calibración dinámica (p < 0,001). Solo hubo tres o cuatro excepciones por especificación al 99 %. La clasificación por pérdida no establece por sí sola la validez del modelo de riesgo.

## 2. Dependencia de Bitcoin.com

Se retiraron los 986 titulares de Bitcoin.com de los 3986 de 2026, dejando intactos el ajuste anterior a enero, el centro y la dirección de PCA y la corrección por NewsBTC entrenada en 2024. Se recalcularon volumen, densidad, mezcla de medios y factor residual antes de cada reestimación. Se conservan tres días vacíos con conteo, diccionario y residual cero. La exclusión estudia la incorporación de este medio en 2026, no borra sus 12 noticias históricas del entrenamiento inicial.

La ganancia frente al volumen pasó de +2,67 % a +2,23 % al 99 % (intervalo −0,30 a +3,60 %). La diferencia emparejada entre ganancias fue de 0,43 puntos porcentuales (intervalo −1,24 a +2,30). Retirar el medio solo del factor y mantener el conteo original produjo +2,14 %. Al conservar el diccionario y retirar Bitcoin.com de ambos modelos, añadir Qwen produjo −4,92 %. Al 95 % la ganancia sobre volumen pasó de +0,06 % a −0,64 %.

La ventaja puntual original al 99 % fue +2,39 % en las 158 fechas con Bitcoin.com y +2,85 % en las otras 85. Las fechas corresponden a periodos y condiciones de mercado diferentes. No hay una identificación causal del efecto editorial.

## 3. Pruebas de desalineación temporal

Se retrasó el factor residual diario ya proyectado, sin adelantar noticias, permutar retornos ni cambiar volumen o diccionario. Retrasar el residual completo mueve también la corrección por fuente. Se estudia la fecha de la señal diaria usada por CAViaR, no el significado de cada coordenada del embedding.

**Parámetros fijos durante el mes.** Para cada retraso adicional de 1 a 90 días se conservaron los parámetros y el estado inicial de cada mes del ajuste alineado. Desde el primer pronóstico del mes se actualizó recursivamente el cuantil con el residual retrasado. La tabla compara cada variante con el control sin R.

| Control | VaR | Alineado | Mediana retrasada | Retrasos que igualan o superan al alineado |
|---|---:|---:|---:|---:|
| Volumen | 95 % | +0,06 % | +0,42 % | 79/90 |
| Volumen | 99 % | +2,67 % | +3,74 % | 79/90 |
| Volumen y diccionario | 95 % | −0,43 % | −0,04 % | 81/90 |
| Volumen y diccionario | 99 % | −4,14 % | −2,75 % | 76/90 |

Al 99 % sobre volumen, los 90 retrasos mantuvieron una ganancia positiva y el intervalo de resultados fue de +1,42 % a +5,52 %. Los retrasos comparten datos y son dependientes. Estos conteos no son valores p. La ruta con el diccionario no mostró ganancias positivas en ninguno de los 90 retrasos al 99 %.

**Anulación.** Al poner R en cero durante cada mes, conservando el ajuste y estado inicial originales, quedó una ganancia del 3,26 % sobre volumen al 99 %. El modelo alineado perdió 0,61 % frente al anulado, con intervalo de −3,43 a +1,89 %. Los dos conservan el efecto histórico de haber ajustado el modelo con R. Esto permite que la ganancia frente al control de volumen persista aunque falte el dato textual corriente.

**Reestimación completa.** Se repitió el ajuste con retrasos de 0, 1, 7, 14, 28 y 56 días, descartando las primeras 56 fechas de ajuste para todos, incluido el control. Se mantuvieron las 243 fechas evaluadas. Al 99 % el alineado dio −0,71 % frente al nuevo control y los retrasos dieron −2,73 %, −1,10 %, −4,15 %, +0,10 % y −0,53 %. Los cinco intervalos emparejados de la ventaja alineada frente a cada retraso incluyeron cero. El cambio en la historia de entrenamiento altera el punto de partida y no debe compararse directamente con +2,67 %.

## Conclusión para el artículo

La comparación original mide la diferencia entre dos modelos ajustados por separado. La señal diaria alineada no mostró una ventaja específica sobre las versiones desplazadas y no redujo la pérdida una vez incorporado el diccionario. La evidencia disponible no establece que la información semántica contemporánea de Qwen aporte valor incremental para este VaR. Tampoco permite generalizar ese resultado a otros modelos o representaciones. Mantener los resultados y reservar cualquier contraste posterior para datos no utilizados en estas decisiones.

[Código y reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/README.md) · [Comparaciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/comparaciones.csv) · [Efecto editorial](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/dependencia.csv) · [Retrasos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/retardos.csv) · [Anulación](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/anulacion.csv) · [Reestimación](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/controles/reestimacion.csv)
