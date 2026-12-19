# Diagnóstico de M2. Cobertura, fuente y estabilidad de los cuantiles

**BTCUSDT · Evaluación retrospectiva de 2025 · 18 de diciembre de 2026**

El deterioro del VaR al 95 % en octubre y noviembre y los 17 cruces de cuantiles ocurrieron en meses diferentes. Ambos coinciden con ajustes muy persistentes del cuantil del 5 %. La dependencia editorial también importa, pero retirar su componente lineal solo da una pequeña ventaja incierta frente al control de volumen. La [evaluación original](m2_btc.md) permanece intacta.

![Excepciones, diferencias de pérdida y cruces mensuales](../results/var_btc_cpu/m2_2025/diagnostico/diagnostico.svg)

## 1. El problema de octubre y noviembre se concentra en el VaR al 95 %

| Mes | Desviación diaria del retorno | Cuantil medio M1 | Cuantil medio M2 | Excepciones M1 / M2 |
|---|---:|---:|---:|---:|
| Septiembre | 1,26 % | −2,95 % | −3,79 % | 1 / 0 |
| Octubre | 2,27 % | −3,40 % | −1,87 % | 1 / 9 |
| Noviembre | 2,29 % | −3,09 % | −1,68 % | 4 / 11 |
| Diciembre | 1,92 % | −3,33 % | −3,69 % | 1 / 1 |

En octubre y noviembre los retornos se dispersaron más mientras M2 acercó su límite de pérdida a cero. En esos 61 días acumuló 20 excepciones frente a cinco de M1. La diferencia acumulada de pérdida fue 8,19 sobre 10,73 en el año, equivalente al 76,3 % del exceso neto anual. En noviembre la media diaria del retorno fue −0,64 %. El análisis caracteriza los errores del modelo sin asignarlos a noticias concretas.

El coeficiente del retorno absoluto rezagado fue positivo en ambos meses (0,111 y 0,082). Manteniendo lo demás fijo, un movimiento mayor elevaba el cuantil inferior y reducía el VaR expresado como pérdida. La persistencia fue 0,99689 y 0,99700. Con estos parámetros los efectos se acumulan durante muchos días. Al descomponer la recursión completa, la contribución media de Q al cuantil fue +3,53 y +2,94 puntos porcentuales. Son términos que se compensan con intercepto, volumen e historial, sin interpretación causal.

Con los demás coeficientes intactos, anular toda la trayectoria de Q habría reducido las excepciones de esos dos meses a tres. Mantener los parámetros estimados hasta septiembre durante el trimestre habría dejado 29 en esos dos meses. Son ejercicios mecánicos posteriores a la observación de los resultados. No equivalen a reestimar M1.

Al 99 % la lectura cambia. M2 redujo la pérdida de octubre y noviembre en conjunto un 6,82 % frente a M1. En diciembre su cuantil medio fue −11,28 % frente a −5,39 % de M1, sin excepciones en ninguno. Mantener un límite tan profundo también tiene un coste en pérdida cuantílica.

[Detalle mensual](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/mensual.csv) · [Sensibilidades](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/sensibilidad.csv) · [Coeficientes](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/parametros.csv)

## 2. Composición por fuente y rasgos de escritura

La regresión diaria de PC1 sobre la proporción de NewsBTC con intercepto explica el 20,3 % de la variación de los días activos de entrenamiento y el 26,5 % de los de 2025. Fijando pendiente e intercepto en 2024 se obtiene un R² de 26,4 % en 2025 frente a la media de entrenamiento. No puede atribuirse ese porcentaje exclusivamente al estilo editorial.

En 2025 hubo 288 días con ambos medios y 3367 titulares en esos días. Tras restar las medias de cada fecha, la diferencia estimada NewsBTC menos Yahoo fue −0,152 unidades de PC1. Al ajustar además por número de palabras, dígitos, presencia de price, interrogación y proporción de mayúsculas, quedó en −0,076. El R² parcial de fuente fue 8,5 % sobre la variación que quedaba tras esos controles. Las diferencias de temas y de acontecimientos dentro del día pueden persistir. La unidad de este análisis es el titular, distinta de la regresión diaria.

Para el contraste predictivo se restó de Q su valor estimado según la cuota diaria de NewsBTC, con parámetros fijos de entrenamiento y residual cero en días vacíos. La media y la pendiente no se actualizaron en 2025. Esta transformación restringe el coeficiente implícito de fuente, a diferencia de añadir S por separado al CAViaR.

[Descomposición de fuente](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/fuente.csv)

## 3. ¿Se pierde señal al conservar solo PC1?

Se recalculó la base con los 250 días activos originales, verificando centro y PC1. Las variantes mantienen volumen, fechas, escalado con historia disponible y reestimación mensual. El signo positivo indica que disminuye la pérdida frente a M1.

| Representación | Ganancia 95 % | Ganancia 99 % | Excepciones 95 % / 99 % | Cruces |
|---|---:|---:|---:|---:|
| PC1 original | −11,45 % | −0,04 % | 44 / 3 | 17 |
| PC1 residual por fuente | +0,93 % | −3,81 % | 21 / 7 | 6 |
| PC1 a PC3 | −19,85 % | −26,58 % | 35 / 12 | 92 |
| PC1 a PC5 | −20,15 % | −17,72 % | 31 / 8 | 55 |

El intervalo descriptivo del 95 % para la ganancia del residual frente a M1 fue de −4,59 % a +6,95 % al 95 %, y de −18,36 % a +6,26 % al 99 %. Se usaron 5000 réplicas emparejadas en bloques circulares de 14 días. Al 99 % la prueba dinámica DQ del residual rechazó calibración (p = 0,0023). Añadir componentes de mayor varianza no recuperó valor incremental anual en este diseño. Queda abierta la posibilidad de señal en otras direcciones. Más regresores también aumentan la dificultad de estimación.

[Variantes y pruebas](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/variantes.csv)

## 4. Cruces y optimización

Hubo nueve cruces en febrero y ocho en septiembre. El cuantil del 1 % superó al del 5 % en 0,298 puntos porcentuales en promedio durante esos 17 días, con máximo de 0,806. El ajuste separado carece de una restricción de orden. En ambos meses la persistencia al 95 % llegó prácticamente al máximo de 0,997, frente a 0,249 y 0,800 al 99 %. Al anular únicamente la contribución acumulada de Q en ambos cuantiles desaparece uno de los cruces iniciales y aparecen 45 nuevos. La anulación deja 61 cruces, por lo que no basta para corregirlos.

Se reprodujeron los pronósticos originales de M1 y M2 con tolerancia absoluta de 10⁻¹⁰. En junio, agosto y septiembre al 99 %, Powell devolvió para M2 una pérdida de entrenamiento mayor que para M1 pese a que M2 puede replicar M1 fijando a cero el coeficiente textual. Esto confirma que la convergencia declarada no asegura el mínimo global.

Se fijó la persistencia mensual elegida por Powell para cada modelo y nivel y se resolvió por programación lineal el resto de coeficientes con los mismos límites e inicialización del cuantil. La recursión pasa a ser afín en esos coeficientes. La mejora mediana de entrenamiento para M2 fue 0,37 % al 95 % y 1,81 % al 99 %. Frente a M1 calculado con el mismo procedimiento, la ganancia de evaluación fue −8,14 % y −44,67 %. M2 acumuló 36 cruces. Este control aísla el ajuste condicional y no optimiza globalmente la persistencia.

[Conteo de cruces](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/cruces.csv) · [Ajustes internos](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/optimizacion.csv) · [Evaluación condicional](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/condicional.csv)

## Decisión

Mantener M1 como control de volumen y conservar el resultado negativo de M2. Priorizar una estimación conjunta que respete el orden de los cuantiles y auditar la persistencia con los mismos criterios para los modelos con y sin texto. La corrección de fuente es una sensibilidad exploratoria. No elegir una variante con 2025 y tratar ese mismo año como confirmación. No se realizaron inferencias nuevas ni se usó Colab.

[Código y condiciones de reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/diagnostico/README.md)
