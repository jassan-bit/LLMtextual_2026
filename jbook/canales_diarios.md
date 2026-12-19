# Dos canales diarios para la dirección financiera de Bitcoin

**Piloto semántico en CPU · 19 de diciembre de 2026**

Los dos canales se pueden calcular y conservan la señal anterior. La media de todos los titulares es un control esencial. Dar el mismo peso a los canales mejora algunos resultados frente al filtro histórico, pero la comparación con ese control no muestra una ventaja consistente. No hay aquí una prueba de predicción de pérdidas futuras.

[Auditoría previa](auditoria_geometrica.md) · [Código, tablas y reproducción](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/canales) · [Referencia inicial](validacion_presion.md) · [Réplica interna](replica_abstencion.md)

## Construcción y controles

Se reutilizaron las matrices verificadas de Llama y Gemma para 11.053 titulares. Se mantuvieron la corrección de formato y el eje direccional calibrados en 2024. El signo positivo indica lenguaje de deterioro. La fecha objetivo es la fecha de publicación más un día. Las noticias se clasifican por la regla lingüística congelada, idéntica para ambos modelos.

- M es la media del eje en titulares con palabras de modalidad, previsión o riesgo.
- C es la media de los demás titulares. Incluye tanto acontecimientos vigentes como expectativas sin marcador.
- π es la fracción de titulares modales. Cada canal vacío se codifica con cero y una bandera de ausencia. Se conserva el recuento de cada grupo.

Se reconstruyó la señal histórica H = πM y la media libre F = πM + (1−π)C. El error máximo fue inferior a 1,1 × 10⁻¹⁶ en las dos identidades. Conocidas las coberturas se recupera H, pero H por sí sola no determina C. Por eso la serie diaria de Qwen archivada no permite incluirlo en el piloto completo. No se regeneraron vectores ni se alteraron los LLM, CAViaR o la reserva de 2027.

| Periodo objetivo | Días | Ambos | Solo M | Solo C | Sin noticias |
|---|---:|---:|---:|---:|---:|
| 2024 | 253 | 224 | 4 | 22 | 3 |
| 2025 | 365 | 333 | 0 | 31 | 1 |
| 2026 hasta el 18 de diciembre | 352 | 314 | 0 | 37 | 1 |
| Total | 970 | 871 | 4 | 90 | 5 |

De los 11.053 titulares, 2.750 activaron M. En 187 días M dependió de un único titular. En 871 fechas con ambos grupos el rango centrado es dos en los dos modelos. Spearman entre M y C fue 0,195 en Llama y 0,065 en Gemma. Los signos fueron opuestos en 397 y 428 fechas. Hay variación diferenciada, que también podría incluir ruido o diferencias de cobertura.

## Qué se validó

Las dos lecturas internas previas del asistente se recuperaron por SHA-256 y se reprodujo el muestreo a partir de los primeros 9.908 titulares. De la primera se usa la muestra principal de 200, sin su refuerzo. La segunda excluyó las fechas de las lecturas iniciales, filtró textos muy similares y seleccionó un titular por fecha. Se mantienen separados 100 elegidos al azar entre elegibles y 80 seleccionados por vocabulario de deterioro. La segunda selección favorece textos negativos. No representa prevalencia poblacional.

De 380 casos, 243 tenían dirección clara. Los 137 mixtos o insuficientes quedan fuera de la AUC. Las lecturas se hicieron sobre titulares individuales de 2025 y hasta agosto de 2026. No constituyen una evaluación humana externa ni un juicio de todo el flujo diario. La validación compara el resumen de la fecha con el sentido de un titular de referencia. Por lo tanto, un desacuerdo puede reflejar otras noticias válidas del día. Las fechas ya habían participado en estudios exploratorios.

### ¿Los canales corresponden al futuro y al presente?

| Muestra | Claros | Expectativas captadas | Precisión de M para futuro | Expectativas bajistas fuera de M |
|---|---:|---:|---:|---:|
| Inicial | 116 | 22/40 | 71,0 % | 3/12 |
| Azar | 63 | 21/27 | 91,3 % | 2/12 |
| Deterioro | 64 | 15/23 | 83,3 % | 6/17 |

La regla identifica parte del lenguaje prospectivo. En la muestra de deterioro deja seis de las diecisiete expectativas bajistas en C. El par conserva esas noticias sin corregir la clasificación temporal original. Estos porcentajes caracterizan la regla, no diferencias entre LLM.

### ¿Se distingue deterioro de mejora?

Se añadió como diagnóstico exploratorio una media equilibrada E que da la mitad del peso a cada canal presente cuando hay dos, el peso completo al único canal presente y cero en días vacíos. Es una regla fija para resumir el par sin entrenar pesos. No agota las posibles formas de usar M y C por separado.

| Modelo | Muestra | AUC histórica H | Media libre F | Equilibrada E | E − F con intervalo del 95 % |
|---|---|---:|---:|---:|---:|
| Llama | Inicial | 0,466 | 0,665 | 0,573 | −0,092 [−0,160, −0,030] |
| Llama | Azar | 0,573 | 0,672 | 0,636 | −0,037 [−0,112, 0,025] |
| Llama | Deterioro | 0,489 | 0,652 | 0,591 | −0,061 [−0,165, 0,037] |
| Gemma | Inicial | 0,596 | 0,657 | 0,667 | +0,009 [−0,055, 0,074] |
| Gemma | Azar | 0,594 | 0,716 | 0,720 | +0,004 [−0,070, 0,083] |
| Gemma | Deterioro | 0,581 | 0,580 | 0,565 | −0,015 [−0,128, 0,110] |

![Diferencia respecto de la media libre](../results/var_btc_cpu/m2_2025/canales/contraste.svg)

La AUC mide la probabilidad de asignar una puntuación mayor al deterioro que a la mejora, con medio crédito por empates. En la réplica aleatoria Gemma mejora frente a H en 0,126 [0,036, 0,224], pero solo en 0,004 frente a F. La distinción importa porque H anula titulares que F recupera directamente. En los 27 casos prospectivos de esa réplica, la AUC de M frente a C fue 0,661 frente a 0,700 para Llama y 0,678 frente a 0,606 para Gemma. Ambos intervalos de la diferencia incluyen cero.

Los intervalos percentiles se obtuvieron con 5.000 remuestreos pareados por fecha dentro de cada subconjunto, semilla 602. Se excluyeron réplicas sin ambas clases y se registró el número válido. Si la muestra original tiene una sola clase, la AUC se deja vacía. El procedimiento preserva la dependencia intradía, pero no la dependencia entre fechas ni corrige las comparaciones múltiples. Los intervalos son descriptivos.

### ¿Cuánto pesa el propio titular?

En la réplica aleatoria, 59 de los 63 casos claros tienen al menos otro titular en su canal. Se comparó la media del canal al que pertenece cada titular con esa misma media excluyéndolo. En Llama la AUC pasó de 0,668 a 0,468 y en Gemma de 0,735 a 0,651. Los intervalos de la media sin el propio titular fueron [0,316, 0,616] y [0,498, 0,796]. Esta prueba mide concordancia con las demás noticias del grupo. El canal propio depende del titular consultado y no es una señal única por día.

## Decisión

Conservar las dos series, sus recuentos y la media libre como referencia. No imponer pesos iguales ni identificar modalidad con futuro. La siguiente evidencia necesaria sería una lectura externa del conjunto diario, incluyendo días con señales opuestas y expectativas bajistas sin marcador. Solo una evaluación financiera independiente frente a controles léxicos y financieros permitiría atribuir una mejora incremental del VaR. No se generaron pronósticos en este piloto.
