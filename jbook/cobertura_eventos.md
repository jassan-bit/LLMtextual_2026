# ¿Qué mide la estabilidad cuando se retira un medio?

Retirar una fuente altera a la vez la cobertura, los pesos y la redacción. Para evaluar la comparabilidad editorial es más informativo sustituir un titular por otro sobre el mismo hecho y mantener fijo el volumen. La retirada completa sigue siendo una prueba útil de resistencia ante la pérdida de datos. Conservamos el umbral previo de 0,80 y registramos las dos pruebas por separado.

Se reutilizaron los 9.908 vectores de Qwen y las transformaciones de 2024. La variante principal descuenta la proporción de iniciales mayúsculas. La comparación de tres variables añade longitud y puntuación. Ambas conservan el texto original y evitan descontar explícitamente las cifras. El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/cobertura/protocolo.md) se fijó después de revisar los titulares y antes de estos cálculos. Los periodos y los pares ya se habían explorado.

![Sustituciones entre medios y recuperación de operaciones](../results/var_btc_cpu/m2_2025/cobertura/comparacion.svg)

## Cobertura visible en los titulares

Se sortearon 16 días con dos o más medios, cuatro por combinación de año objetivo y presencia o ausencia de alguna coincidencia retenida. Se revisaron los 290 titulares de esas fechas. El asistente clasificó una vez los hechos a partir del titular. No se consultaron los textos completos. Un hecho aparentemente exclusivo puede aparecer fuera de los medios, fechas y titulares observados. La muestra estratificada no estima la proporción del corpus completo.

En cada una de las 36 retiradas se dividió la suma de las diferencias entre cada puntuación retirada y la media de los titulares restantes por el número original de titulares del día. Estos aportes firmados por categoría suman exactamente el cambio de PC1. Se normalizó la suma de sus magnitudes para medir la participación bruta. El control adicional permutó las categorías 5.000 veces dentro de cada medio y día con los mismos conteos.

| Categoría | Titulares | Aporte bruto con iniciales | Media permutada | Aporte con tres variables |
|---|---:|---:|---:|---:|
| Hecho compartido | 27 | 6,48 % | 7,25 % | 6,54 % |
| Aparente exclusiva | 135 | 45,99 % | 45,51 % | 45,64 % |
| Incierto | 128 | 47,54 % | 47,24 % | 47,82 % |

Al retirar únicamente las aparentes exclusivas, el cambio absoluto medio fue 0,01038 frente a 0,02500 al retirar todo el medio, incluyendo ceros donde faltaba la categoría. Estas magnitudes no son aditivas porque cambia el denominador. El 45,99 % observado cae dentro del intervalo central de las permutaciones [40,57 %, 50,70 %]. El volumen y la distribución por medio y fecha son compatibles con ese peso. No se identificó una contribución extraordinaria de la exclusividad.

## Sustituir el titular sin cambiar el número de noticias

En los 80 pares compatibles de 60 fechas se sustituyó un titular por su contraparte. El desplazamiento absoluto del promedio es la distancia de sus puntuaciones dividida por el número de noticias de esa fecha. El control cambia un titular por otra noticia del medio alternativo y día, con similitud léxica por debajo del umbral anterior. Se promedian las direcciones disponibles. La retirada completa promedia ambos medios de cada par y puede quitar muchos titulares.

| Variante | Lin entre titulares | Sustitución del mismo hecho | Control | Retirada completa |
|---|---:|---:|---:|---:|
| Original | −0,014 | 0,00920 | 0,00854 | 0,05903 |
| Iniciales | 0,624 | 0,00272 | 0,00420 | 0,01463 |
| Tres variables | 0,612 | 0,00284 | 0,00427 | 0,01638 |

Compare cada sustitución con su propio control porque los ejes tienen distintas escalas. Con iniciales, el desplazamiento medio fue 35,2 % menor en el mismo hecho y hubo ventaja en 56 de 80 pares. La diferencia media a favor fue 0,00148, con intervalo descriptivo del 95 % [0,00084, 0,00219] en 5.000 remuestreos por fecha. En los 126 candidatos automáticos la diferencia fue 0,00150 y en los 52 de solapamiento moderado, 0,00093.

Lin fue 0,707 entre Bitcoin.com y NewsBTC, 0,725 entre Bitcoin.com y Yahoo y 0,372 entre NewsBTC y Yahoo. Para este último par de medios el intervalo de la ventaja incluyó cero [−0,00041, 0,00151]. El promedio diario amortigua diferencias importantes entre titulares. Solo ocho pares corresponden a 2025.

En un control adicional con hechos específicos aparentemente exclusivos del medio alternativo se eligió el más cercano por TF-IDF del mismo día. En 22 comparaciones dirigidas de ocho fechas, el vector centrado con iniciales favoreció el hecho compatible 20 veces y PC1 solo 11. Las comparaciones comparten titulares y fechas.

## Reconocer una operación entre otras de la misma empresa

Se cruzaron ocho pares de Bitcoin.com y Yahoo sobre operaciones de Strategy en ocho fechas. Para cada titular se buscó la pareja del otro medio entre ocho alternativas, en ambos sentidos. Se comparó por coseno de vectores centrados, distancia absoluta de PC1 y coseno TF-IDF. Las 16 consultas y los 112 contrastes comparten ejemplos.

| Representación | Primera posición | Victorias contra cada alternativa |
|---|---:|---:|
| TF-IDF | 11/16 | 106/112 |
| Vector original | 7/16 | 84/112 |
| Vector con iniciales | 7/16 | 85/112 |
| Vector con tres variables | 7/16 | 85/112 |
| PC1 original | 2/16 | 63/112 |
| PC1 con iniciales | 3/16 | 71/112 |
| PC1 con tres variables | 5/16 | 86/112 |

La selección inicial por TF-IDF favorece el control léxico. Este contraste pequeño no establece superioridad general ni capacidad para interpretar cantidades. En siete operaciones ambos titulares contienen el signo de dólar. Ninguna contiene el signo de porcentaje. Entre los 80 pares, 25 contienen dólar en ambos titulares y solo uno incluye porcentaje en ambos. Con dólar en ambos, la sustitución con iniciales desplazó PC1 en 0,00209 frente a 0,00476 en el control. El signo por sí mismo no distingue precio de monto ni comprueba que las cifras coincidan.

## Decisión para el módulo textual

Mantener la retirada como prueba de pérdida de una fuente y la sustitución como medida de estabilidad ante otra redacción. La corrección de iniciales ofrece una mejora relativa en el segundo contraste, con una debilidad persistente entre NewsBTC y Yahoo. Los datos aún no justifican elegir PC1 como representación suficiente de acontecimientos financieros. Quedan pendientes casos de porcentajes y precios con magnitud y dirección verificables y selección independiente del criterio léxico. No se estimó el aporte predictivo al VaR ni se incorporó fPQR.

[Datos agregados y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/cobertura/) · [Sustituciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/cobertura/sustitucion.csv) · [Permutaciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/cobertura/permutaciones.csv) · [Operaciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/cobertura/operaciones.csv)
