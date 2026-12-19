# Abstención temporal en los titulares de Bitcoin

**La regla principal eliminó 12 falsas alarmas y perdió dos detecciones.** Cumplió el criterio de mejora frente al eje binario, aunque todavía duplicó las falsas alarmas del filtro lingüístico. Se mantiene el piloto fuera de CAViaR.

## Regla y alcance

El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/protocolo.md) se fijó localmente antes de calcular el piloto, con conocimiento de los resultados [anteriores](horizonte_presion.md). La regla Q25 se abstiene cuando el valor absoluto del margen temporal de Qwen es menor o igual a 0,094438, percentil 25 de los 2.077 titulares de 2024. Un margen superior a la banda indica expectativa y uno inferior indica movimiento realizado o vigente. La abstención expresa duda del clasificador. Un titular mixto puede quedar lejos del umbral.

Se reutilizaron los 9.908 embeddings y la lectura interna del asistente. Dentro de los 200 titulares principales, los 116 claros incluyen 40 expectativas y 76 relatos vigentes. Los 84 restantes se analizan por separado. El periodo ya se exploró y falta una referencia externa.

## Comparación temporal

| Regla | Detecciones | Falsos positivos | Abstenciones | Cobertura | Precisión | Sensibilidad |
|---|---:|---:|---:|---:|---:|---:|
| Qwen binario | 31 | 30 | 0 | 100 % | 50,8 % | 77,5 % |
| Filtro modal | 22 | 9 | 0 | 100 % | 71,0 % | 55,0 % |
| **Q25** | **29** | **18** | **22** | **81,0 %** | **61,7 %** | **72,5 %** |
| Q10 | 30 | 25 | 11 | 90,5 % | 54,5 % | 75,0 % |
| Q40 | 23 | 11 | 38 | 67,2 % | 67,6 % | 57,5 % |
| Acuerdo Qwen y TF-IDF | 24 | 13 | 33 | 71,6 % | 64,9 % | 60,0 % |
| Acuerdo Qwen y filtro modal | 19 | 5 | 44 | 62,1 % | 79,2 % | 47,5 % |

La sensibilidad incluye las 40 expectativas en el denominador. Q25 omitió 11, seis clasificadas como vigentes y cinco sin decisión. De las 22 abstenciones, 17 correspondían a casos vigentes. La exactitud entre decisiones emitidas fue 70/94 (74,5 %). Al contar las abstenciones como casos sin acierto, la proporción baja a 70/116 (60,3 %), frente a 77/116 del eje binario.

La precisión aumentó 10,88 puntos porcentuales frente al eje binario. El intervalo del 95 % fue de +4,16 a +19,05 puntos en 5.000 remuestreos pareados por fecha. Al conservar al azar 47 de las 61 alertas originales se esperarían 23,1 falsos positivos. Q25 dejó 18. El contraste por azar supone intercambio entre alertas. Los intervalos no incorporan incertidumbre de la lectura ni dependencia entre fechas. Las variantes son exploratorias.

Q25 retuvo el 93,5 % de las detecciones originales y superó el mínimo de cobertura del 70 %. Ninguna variante logró simultáneamente 22 detecciones o más y nueve falsas alarmas o menos. La precisión de Q25 fue del 68,0 % en 2025 y del 54,5 % en 2026. Yahoo concentró 13 de los 18 falsos positivos. En el complemento seleccionado por modalidad, Q25 obtuvo 31 detecciones y cuatro falsas alarmas en 55 casos claros. Ese complemento se mantuvo separado.

## Alertas bajistas y ambigüedad

Al exigir simultáneamente perspectiva futura y presión bajista según el signo original, Q25 conservó ocho de las doce expectativas bajistas reales de la referencia interna. Las falsas alarmas bajaron de 19 a 11 y la precisión subió del 29,6 % al 42,1 %. El filtro modal con la misma dirección obtuvo siete aciertos y siete falsas alarmas. El acuerdo entre Qwen y el filtro dio siete aciertos y tres falsas alarmas. Diez alertas son insuficientes para elegir esta variante por su precisión observada.

Q25 se abstuvo en 20 de 84 casos mixtos o insuficientes (23,8 %) frente a 22 de 116 claros (19,0 %). Solo detectó como dudoso uno de los 13 mixtos. La banda deja pasar buena parte de la ambigüedad.

## Efecto en la serie

En 7.831 titulares de aplicación de 2025 y enero a agosto de 2026, Q25 asignó 3.257 a futuro, 2.708 a vigente y dejó 1.866 sin decisión. La cobertura fue del 76,2 %. De 606 días activos, 573 conservaron ambos horizontes y tres quedaron sin decisión. Se comprobó que las contribuciones futura, vigente y abstención, divididas por el total diario de titulares, reconstruyen la presión original con tolerancia absoluta de 10⁻¹².

La verificación independiente reprodujo los recuentos por margen y las alertas bajistas. El siguiente contraste útil sería replicar la regla fija en titulares independientes, incluyendo casos mixtos y suficientes expectativas bajistas. Este piloto no mide el aporte al VaR.

[Código y reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/README.md) · [Métricas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/metricas.csv) · [Contrastes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/contrastes.csv) · [Alertas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/conjunta.csv) · [Ambigüedad](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/ambiguos.csv) · [Cobertura](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/abstencion/diario.csv)
