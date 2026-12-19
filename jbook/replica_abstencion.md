# Réplica de alertas de deterioro futuro en Bitcoin

**Ninguna regla conservó los aciertos del eje binario en ambos grupos.** El consenso redujo las falsas alarmas con mayor intensidad, pero omitió 13 de 17 expectativas bajistas en la muestra de deterioro. El [piloto inicial](abstencion_temporal.md) había conservado ocho aciertos con Q25. Esa conservación no se replicó.

## Independencia de los casos

Se excluyeron las fechas objetivo de calibración y de las tres lecturas de 130, 241 y 300 registros. Se eligió como máximo un titular por fecha. Se descartó similitud coseno de 0,85 o más con los textos excluidos o ya elegidos, usando TF-IDF de caracteres exclusivamente para deduplicar. Pueden persistir noticias sobre un mismo evento. Se extrajeron al azar 100 titulares entre los elegibles y otros 80 mediante vocabulario de deterioro sin exigir marcadores de futuro. Este segundo grupo contiene tanto caídas ya realizadas como expectativas. No se combinaron las muestras.

El asistente leyó los titulares mezclados sin puntuaciones, fecha, medio ni grupo visibles y registró sus códigos antes del cálculo. Se aplicaron las [reglas de lectura](validacion_presion.md) previas. La referencia es interna. Se trata de casos distintos dentro de un periodo de desarrollo conocido, sin evaluador humano independiente ni prueba temporal prospectiva.

Las fechas objetivo abarcan enero de 2025 a agosto de 2026. El grupo aleatorio tiene 72 casos de 2025 y 28 de 2026, con 69 de NewsBTC y 31 de Yahoo. El grupo de deterioro tiene 60 y 20 por año, con 57 de NewsBTC, 19 de Yahoo y cuatro de Bitcoin.com. La representación editorial es desigual.

## Alertas conjuntas

Los cuatro métodos exigen presión direccional Qwen positiva. Solo varía la regla temporal. Q25 conserva márgenes absolutos superiores a 0,094438 aproximadamente. El consenso exige acuerdo de signo entre Qwen y el filtro modal. Se reutilizaron los 9.908 embeddings y la calibración de 2024. Sin ajustes sobre las nuevas etiquetas.

| Grupo y regla temporal | Aciertos | Falsas alarmas | Bajas omitidas | Precisión | Sensibilidad |
|---|---:|---:|---:|---:|---:|
| Aleatorio · Qwen binario | 7 | 9 | 5 | 43,8 % | 58,3 % |
| Aleatorio · Filtro modal | 8 | 3 | 4 | 72,7 % | 66,7 % |
| Aleatorio · Q25 | 4 | 4 | 8 | 50,0 % | 33,3 % |
| Aleatorio · Consenso | 6 | 2 | 6 | 75,0 % | 50,0 % |
| Deterioro · Qwen binario | 6 | 9 | 11 | 40,0 % | 35,3 % |
| Deterioro · Filtro modal | 8 | 4 | 9 | 66,7 % | 47,1 % |
| Deterioro · Q25 | 4 | 5 | 13 | 44,4 % | 23,5 % |
| Deterioro · Consenso | 4 | 1 | 13 | 80,0 % | 23,5 % |

En los 63 y 64 casos claros respectivos hubo 12 y 17 expectativas bajistas. Las omisiones incluyen abstenciones. En el grupo de deterioro, cuatro de las cinco falsas alarmas de Q25 eran deterioros vigentes. El consenso evitó esas confusiones, pero se abstuvo en ocho de las 17 expectativas bajistas. Su precisión del 80 % depende de cinco alertas. El filtro temporal con la dirección de Qwen superó a Q25 en aciertos y falsas alarmas en ambos grupos.

## Cobertura y límites

Q25 emitió una decisión de horizonte en 73,0 % y 75,0 % de los casos claros. El consenso cubrió 66,7 % y 62,5 %. Entre los 37 casos mixtos o insuficientes del grupo aleatorio, Q25 generó siete alertas y el consenso cuatro. Entre los 16 restantes del grupo de deterioro ambos generaron cuatro. Se excluyeron estas alertas de la precisión por falta de dirección inequívoca. El rendimiento sobre todos los titulares continúa incierto.

En 5.000 remuestreos pareados por fecha, los intervalos percentiles del 95 % para el cambio de precisión de Q25 frente al eje binario incluyeron cero en ambos grupos. Para el consenso fueron de +7,1 a +62,5 puntos porcentuales en el aleatorio y +3,8 a +76,5 en deterioro. Se omitieron una y 22 réplicas del consenso sin alertas, respectivamente. Intervalos exploratorios con pocos positivos, sin ajuste por comparaciones múltiples, eventos compartidos ni incertidumbre de lectura.

**Decisión.** Mantener el filtro modal con dirección Qwen como referencia y el consenso como opción de alta selectividad. El beneficio del eje temporal frente al filtro sigue sin demostrarse. No se modificaron Qwen ni CAViaR y no se utilizaron retornos ni la reserva temporal. Esta evaluación no permite concluir si el texto mejora el VaR.

[Código](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/README.md) · [Muestra](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/muestra.csv) · [Alertas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/bajistas.csv) · [Horizonte](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/horizonte.csv) · [Ambigüedad](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/ambiguos.csv) · [Intervalos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/replica_abstencion/diferencias.csv)
