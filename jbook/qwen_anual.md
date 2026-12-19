# ¿Por qué Qwen mejora el VaR de Bitcoin en 2026?

**Dos días de pérdidas extremas explican la ventaja puntual de 2026.** En junio y diciembre, Qwen situó el cuantil más cerca de la pérdida observada en dos jornadas que también rebasaron el límite de TF-IDF. Al retirar esas dos jornadas, la reducción anual de pérdida cuantílica pasa de +1,164 % a −0,258 %. Es una prueba de influencia elegida después de observar los resultados. El análisis principal conserva los 717 días.

![Concentración mensual de la ganancia de Qwen](../results/var_btc_cpu/m2_2025/qwen_anual/concentracion.svg)

## 1. La diferencia anual y su incertidumbre

Se compara el CAViaR asimétrico de mercado, volumen, diccionario y TF-IDF con la misma especificación ampliada con Qwen. Ambos emplearon la [misma persistencia mensual](persistencia_llm.md) en las 24 ventanas. La persistencia puede cambiar entre meses. Se reutilizaron las predicciones y las señales archivadas. No hubo inferencias ni reestimaciones.

| Periodo | Días | Pérdida TF-IDF | Pérdida con Qwen | Ganancia | IC del 95 % |
|---|---:|---:|---:|---:|---:|
| 2025 | 365 | 0,080831 | 0,080893 | −0,076 % | −0,683 a +0,549 % |
| 2026 hasta el 18 de diciembre | 352 | 0,106141 | 0,104906 | +1,164 % | −0,414 a +2,596 % |
| Diferencia 2026 menos 2025 | | | | +1,240 pp | −0,466 a +2,778 pp |

Se usaron 5.000 remuestreos circulares por año con bloques de 14 días, emparejando los modelos dentro de cada año y remuestreando los años por separado. Se calculó la brecha en cada réplica, semilla 20261219. Tanto con 7 como con 28 días, el intervalo de la brecha sigue incluyendo cero. Estos intervalos condicionan en los ajustes archivados y no reproducen la dependencia inducida por reentrenamientos compartidos. Al terminar ambos años el 18 de diciembre, la cifra de 2025 es −0,083 %. La diferencia de duración explica poco.

## 2. El mecanismo está en la magnitud del error

En cada año hubo seis excepciones, en fechas idénticas entre los dos modelos. Si B y Q son los cuantiles inferiores de TF-IDF y Qwen, e I indica una excepción común, la diferencia diaria de pérdida es exactamente (0,01 − I) × (Q − B). En una excepción, un cuantil más negativo y próximo al retorno observado reduce la pérdida con peso 0,99. En un día sin excepción, desplazar ese mismo cuantil hacia abajo cuesta con peso 0,01. Esta identidad se comprobó en todas las fechas.

| Contribución al ahorro anual, en puntos porcentuales | 2025 | 2026 |
|---|---:|---:|
| Seis días con excepción | −0,207 | +1,488 |
| Resto del año | +0,132 | −0,324 |
| Total antes del redondeo | −0,076 | +1,164 |

En 2025 los seis días de excepción anularon la pequeña ventaja del resto del año. En 2026 ocurrió lo contrario. Solo tres de las seis excepciones de 2026 mostraron una reducción de pérdida superior a la tolerancia numérica. No disminuyó el número de rebasamientos.

Junio aportó +0,308 puntos y diciembre +0,853. Sin diciembre, la mejora es +0,399 %. Sin ambos meses queda en +0,004 %. Sin el mejor día queda en +0,196 %. El contraste de meses completos evita seleccionar únicamente dos observaciones extremas.

## 3. Cambió la cobertura editorial

Los 8.976 titulares de evaluación se asignaron al día posterior a la publicación. Los 2.077 iniciales quedaron fuera de los recuentos. El filtro prospectivo archivado marcó 1.043 titulares en 2025 y 1.083 en 2026, pese al mayor volumen total del segundo año.

| Fuente | Titulares 2025 | Titulares 2026 | Marcados 2025 | Marcados 2026 |
|---|---:|---:|---:|---:|
| NewsBTC | 2.644 | 1.552 | 788 | 403 |
| Yahoo | 1.201 | 1.747 | 255 | 404 |
| Bitcoin.com | 0 | 1.832 | 0 | 276 |
| Total | 3.845 | 5.131 | 1.043 | 1.083 |

NewsBTC bajó del 68,8 % al 30,2 % de los titulares. Bitcoin.com apareció en el panel en marzo de 2026 y alcanzó el 35,7 % anual. Yahoo figura solo en cinco días de octubre al 18 de diciembre de 2026. Se trata de cobertura del archivo. La ausencia de registros no demuestra que un medio dejara de publicar.

En 130 días de 2026 Bitcoin.com aportó más de la mitad de los titulares. Esos días contribuyeron +0,800 puntos al resultado anual. La ganancia dentro de ese grupo pasó de +2,039 % a −0,490 % al retirar la jornada influyente que le corresponde. No existe un grupo equivalente en 2025. Entre categorías de fuente principal presentes ambos años, el cambio de pesos explica aritméticamente +0,071 puntos y el cambio dentro de los grupos +0,369. Los restantes +0,800 corresponden a la categoría sin comparación histórica.

Los días con titulares prospectivos de Bitcoin.com, NewsBTC y Yahoo tuvieron ganancias respectivas de +2,435 %, +1,962 % y +0,692 % en 2026. Sin los dos días más influyentes se vuelven −0,556 %, −0,170 % y −0,064 %. Los medios coinciden en muchas fechas. Excluir días no equivale a retirar una fuente del modelo.

## 4. Qué acontecimientos describían los titulares previos

En los titulares previos al episodio de junio aparecieron ventas de bitcoin por parte de Strategy y dudas sobre ventas adicionales. En diciembre coincidieron advertencias de caídas, riesgos de computación cuántica y posibles subidas de tasas. En febrero también hubo advertencias sobre nuevas caídas y capitulación. En marzo y abril de 2025 aparecieron, entre otros temas, la reserva estratégica y los aranceles. Se describen temas del corpus, no causas verificadas de los movimientos ni pruebas de que Qwen anticipara esos hechos.

Se aplicaron seis diccionarios exploratorios a los titulares que pasaron el filtro prospectivo original. La tabla muestra ganancias relativas dentro de grupos de días que pueden superponerse.

| Tema | Días 2025 / 2026 | Ganancia 2025 | Ganancia 2026 | 2026 sin los dos días |
|---|---:|---:|---:|---:|
| Caídas y alertas | 164 / 179 | +0,156 % | +1,760 % | −0,323 % |
| Empresas y tesorería | 35 / 75 | −0,024 % | +7,286 % | −0,508 % |
| Macro y política | 44 / 50 | −0,081 % | +4,024 % | +0,571 % |
| Tecnología y seguridad | 3 / 38 | +0,083 % | +9,759 % | −0,142 % |
| Fondos y flujos | 30 / 48 | −0,084 % | −0,581 % | −0,581 % |
| Recuperación | 152 / 92 | +0,029 % | +1,490 % | +0,242 % |

El grupo tecnológico de 2026 contiene una sola excepción y el corporativo dos. Las grandes ganancias temáticas no se sostienen al retirar esas observaciones. Las categorías se eligieron retrospectivamente y los filtros léxicos admiten ambigüedad. La diferencia entre pronósticos también recoge la memoria del cuantil y cambios de coeficientes. No puede asignarse a un titular concreto.

## 5. ¿Hay una ventaja durante el estrés?

Se conservó la regla previa de estrés. La desviación típica de los 20 retornos anteriores se compara con su distribución histórica expansiva desde el 23 de abril de 2024. El día se clasifica como estrés si alcanza el percentil 75. El retorno del día previsto no interviene en la clasificación.

| Régimen | Días 2025 / 2026 | Ganancia 2025 | Ganancia 2026 | 2026 sin los dos días |
|---|---:|---:|---:|---:|
| Estrés previo | 50 / 74 | −0,163 % | +4,158 % | −1,168 % |
| Resto | 315 / 278 | −0,049 % | +0,457 % | −0,078 % |

Solo uno de los dos días influyentes de 2026 estaba en estrés previo. La jornada de diciembre sí lo estaba y la de junio quedó por debajo del umbral. Una pérdida extrema realizada puede llegar tras volatilidad moderada. Al ampliar la historia del percentil hasta 2020, la ganancia de 2026 en estrés cambia a −0,765 %. La evidencia no respalda una ventaja general durante alta volatilidad.

## Conclusión

El cambio anual se explica contablemente por el tamaño del error en unas pocas excepciones. La composición de medios y temas cambió, y los episodios influyentes aparecen simultáneamente en varios grupos. Estos pronósticos no permiten identificar qué fuente, acontecimiento o propiedad semántica fue responsable. La evidencia recomienda conservar la comparación con persistencia común y evitar seleccionar un medio o régimen por estos resultados retrospectivos. Se mantiene intacta la reserva de 2027.

[Código, tablas y reglas de clasificación](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/qwen_anual)
