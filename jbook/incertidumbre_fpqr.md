# ¿Qué estabilidad permiten 35 excepciones de Bitcoin?

**Resultado principal.** Con la corrección de iniciales, dos réplicas del panel alcanzaron el coseno de 0,80 en el 15,00 % de las comparaciones. El acuerdo entre periodos fue superior a la mediana de los placebos, pero inferior al umbral de estabilidad. Se mantiene fPQR fuera de CAViaR. Esta evaluación no calcula ganancias predictivas de VaR.

![Estabilidad remuestreada y recuperación simulada](../results/var_btc_cpu/m2_2025/fpqr_incertidumbre/incertidumbre.svg)

## Muestra y objetivo

Se conservaron las direcciones y representaciones del [piloto de formato](fpqr_formato.md). Los 606 días activos entre enero de 2025 y agosto de 2026 contienen 7.831 titulares y 35 excepciones de los pronósticos VD guardados. En 2025 hubo 24 excepciones agrupadas en 12 episodios y en enero–agosto de 2026 hubo 11 en 6 episodios. Los episodios se separan por más de siete días entre excepciones. La dirección es el contraste normalizado entre las medias de los días sin y con excepción. Se conserva su signo. Se conocían los resultados previos al fijar el [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_incertidumbre/protocolo.md).

## Incertidumbre por episodios

Dentro de cada periodo se asignó cada fecha activa a la excepción más cercana en el calendario, con preferencia por la anterior en empates. Se muestrearon bloques completos con reemplazo dentro de cada periodo, 12 y 6 respectivamente, volviendo a estimar las medias en cada réplica. El número de episodios sorteados es fijo. La longitud y el número de excepciones pueden cambiar. Los percentiles describen la distribución empírica de los cosenos y no son intervalos de confianza sobre una dirección verdadera.

| Representación | Mediana frente al panel observado | Mediana entre réplicas | Percentiles 2,5 a 97,5 entre réplicas | Fracción ≥ 0,80 entre réplicas |
|---|---:|---:|---:|---:|
| Original | 0,871 | 0,750 | 0,183 a 0,946 | 38,36 % |
| Iniciales | 0,767 | 0,595 | 0,030 a 0,905 | 15,00 % |
| Tres variables | 0,764 | 0,595 | 0,042 a 0,900 | 14,32 % |

Las dos réplicas se sortean independientemente sobre los mismos datos y pueden compartir episodios. Comparar una sola con el panel del que procede da mayor similitud. Al remuestrear los dos años por separado y comparar sus direcciones entre sí, ninguna de las 10.000 realizaciones con iniciales alcanzó 0,80. Con solo seis episodios en el segundo bloque, esta distribución depende mucho de los episodios disponibles.

## Placebo temporal

Se rotó circularmente el indicador de excepción contra los vectores diarios, de forma independiente en cada periodo. Las 364 × 242 combinaciones incluyen la alineación observada. Se mantiene el recuento anual y la secuencia circular en días activos. La cola es la fracción que iguala o supera el coseno temporal observado. La última columna toma el máximo de los tres cosenos por rotación antes de compararlo con el observado de cada fila.

| Representación | Coseno observado | Rotaciones que lo igualan o superan | Cola superior | Cola del máximo |
|---|---:|---:|---:|---:|
| Original | 0,604 | 1.304 / 88.088 | 1,48 % | 1,50 % |
| Iniciales | 0,308 | 5.577 / 88.088 | 6,33 % | 19,41 % |
| Tres variables | 0,239 | 10.304 / 88.088 | 11,70 % | 28,47 % |

La representación original destaca bajo esta referencia. La rotación puede romper relaciones de calendario y regímenes de cobertura. Los 88.088 alineamientos son dependientes. La cola del máximo solo considera las tres variantes actuales. La asociación puede incluir composición editorial o tendencias y tampoco prueba una mejora frente al mercado o al diccionario.

## Recuperación de una dirección conocida

Para cada episodio se obtuvo la suma negativa de los vectores diarios de excepción centrados en el panel. Se restó la contribución media por excepción multiplicada por el número de excepciones del episodio. El ruido se generó sorteando estos residuos por episodio con reemplazo y signo simétrico. La intensidad es la norma media del desplazamiento inyectado dividida por la raíz de la media de las normas cuadradas del ruido por episodio. La contribución de señal varía proporcionalmente al número de excepciones del episodio. Se usaron PC1 de 2024 y una dirección aleatoria unitaria. Los escenarios suponen una señal fija, episodios independientes, centro fijo y la geometría del ruido observado.

La tabla usa la corrección de iniciales y PC1 de 2024 como verdad conocida. Se sortean 10.000 pares de muestras en cada escenario. Se comprueba el coseno frente a la verdad para la primera muestra y el coseno entre las dos estimaciones. Las últimas columnas dan el primer tamaño ensayado con al menos 80 % de éxitos. El umbral de coseno es 0,80 en ambos casos.

| Intensidad | Recuperación con 18 episodios | Acuerdo con 18 por bloque | Episodios para recuperación | Episodios por bloque para acuerdo |
|---|---:|---:|---:|---:|
| 0,00 | 0,01 % | 2,03 % | Sin alcanzar | Sin alcanzar |
| 0,10 | 5,16 % | 3,61 % | 288 | 576 |
| 0,25 | 48,24 % | 17,73 % | 48 | 96 |
| 0,50 | 94,68 % | 74,29 % | 12 | 24 |
| 1,00 | 100,00 % | 99,55 % | 6 | 6 |

La dirección aleatoria dio los mismos primeros tamaños para la variante de iniciales. En el escenario nulo con seis episodios, cinco de las 20.000 estimaciones por escenario dieron un vector nulo por cancelación. Se registró similitud cero y se contaron como fallos. Las simulaciones con señal no presentaron esa degeneración.

La intensidad real es desconocida. La geometría de ruido se aprende de solo 18 episodios y no cubre patrones inéditos. El tamaño mínimo explorado fue seis y el máximo 1.152. Las cifras de la tabla son condicionales a los escenarios. En el panel real se dispone de 12 y 6 episodios por periodo, no de 18 en cada uno. No se puede fijar una meta única de recolección a partir de esta simulación.

## Implicación para el módulo textual

Conviene priorizar episodios independientes y conservar las representaciones actuales como referencias. La comparación no separa completamente escasez de episodios y cambios de régimen. Una regularización necesitaría su propia evaluación de estabilidad y una ventana temporal reservada antes de atribuirle una mejora financiera. No se ejecutaron nuevas inferencias ni se modificó CAViaR.

[Código y tablas agregadas](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/fpqr_incertidumbre/) · [Bootstrap](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_incertidumbre/bootstrap.csv) · [Rotaciones](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_incertidumbre/placebo.csv) · [Escenarios](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_incertidumbre/umbrales.csv)
