# Estabilidad de fPQR tras corregir el formato editorial

**Decisión del piloto al 95 % de Bitcoin.** Las tres direcciones son calculables. Ninguna cumple simultáneamente los criterios de estabilidad. Se conserva CAViaR sin cambios. La prueba evalúa cuánto varía una dirección supervisada cuando cambian los datos. El aporte incremental al VaR sigue sin estimarse.

![Coseno de fPQR al omitir episodios y comparar periodos](../results/var_btc_cpu/m2_2025/fpqr_formato/comparacion.svg)

## Datos y cálculo

Se aplicó el [protocolo de réplica](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_formato/protocolo.md) con las reglas del [piloto original](estabilidad_fpqr.md). Las correcciones se estimaron exclusivamente sobre los 2.077 titulares del bloque inicial de 2024. La principal descuenta linealmente la proporción de palabras con inicial mayúscula. La alternativa añade longitud y proporción de puntuación. Ambas conservan el nivel medio de entrenamiento y omiten una segunda normalización. Se mantuvo la representación original como referencia.

Los 7.831 titulares de aplicación se promediaron por fecha objetivo con igual peso por día activo. De los 608 pronósticos VD ya guardados, 606 tienen noticias. Hubo 24 excepciones en 2025 y 11 entre enero y agosto de 2026. Se mantuvieron sus indicadores fijos en todas las comparaciones. No se consultaron nuevos resultados de mercado ni se estimaron coeficientes de VaR.

Para el cuantil inferior del 5 %, la adaptación de la primera dirección de fPQR usa el vector diario centrado multiplicado por 0,05 menos el indicador de excepción. La suma de estos productos equivale a la suma negativa de los vectores centrados en fechas de excepción. Al normalizar se obtiene la dirección del contraste entre la media de días sin excepción y la de días con excepción. Se conserva su signo. El signo de PC1 se alinea para las comparaciones. La separación en la muestra está incorporada en esta definición y no mide desempeño predictivo.

## Resultados principales

| Representación | Episodios aprobados | Coseno mínimo | Correlación mínima al excluir episodios | Medios aprobados | Coseno entre periodos | Máxima correlación absoluta con D |
|---|---:|---:|---:|---:|---:|---:|
| Original | 18/18 | 0,908 | 0,984 | 1/3 | 0,604 | 0,201 |
| Iniciales | 17/18 | 0,717 | 0,712 | 1/3 | 0,308 | 0,342 |
| Tres variables | 17/18 | 0,739 | 0,727 | 0/3 | 0,239 | 0,368 |

Las normas antes de normalizar fueron 0,8571, 0,5415 y 0,5272, respectivamente. La referencia reprodujo el centro, dirección y tablas previas. Los umbrales son exploratorios. Los periodos y episodios ya se conocían.

### Episodios extremos

Se inicia un episodio después de más de siete días sin otra excepción entre dos fechas de excepción. Se recalcularon los pesos y el centro al excluir cada intervalo completo, exigiendo coseno firmado y correlación de las proyecciones de al menos 0,90. El episodio 2 abarca 14 días activos de febrero y marzo de 2025 con cinco excepciones. Fue el único incumplimiento de ambas correcciones. Al retirar solo esas cinco excepciones, el coseno fue 0,904 en la referencia, 0,701 con iniciales y 0,728 con tres variables. El cambio persiste aun conservando los días intermedios.

### Retirada de medios

Se exigió al menos 0,80 tanto en coseno de pesos como en correlación de las series recompuestas sobre las fechas comunes. Cada celda muestra coseno / correlación.

| Medio retirado | Días restantes | Excepciones | Original | Iniciales | Tres variables |
|---|---:|---:|---:|---:|---:|
| Bitcoin.com | 604 | 35 | 0,932 / 0,867 | 0,904 / 0,806 | 0,901 / 0,795 |
| NewsBTC | 529 | 32 | 0,915 / 0,733 | 0,770 / 0,531 | 0,783 / 0,546 |
| Yahoo | 606 | 35 | 0,586 / 0,082 | 0,788 / 0,695 | 0,771 / 0,630 |

Con iniciales, quitar Yahoo eleva la correlación respecto a la versión original, pero queda bajo 0,80. No se pierde ninguna fecha al excluirlo. Con NewsBTC desaparecen 77 fechas y tres excepciones. Si se eliminan solo esas fechas conservando todos los medios restantes en los días comunes, el coseno es 0,840. Al comparar sobre esas mismas fechas la composición completa con la reducida, es 0,802. Son dos contrastes distintos y no se suman. Retirar un medio combina pérdida de información y cambios de redacción.

### Tiempo, PC1 y diccionario

La estabilidad temporal exige coseno firmado de al menos 0,80 entre direcciones estimadas por separado en 2025 y enero–agosto de 2026. Para el PC1 reestimado por bloque los cosenos absolutos fueron 0,976, 0,630 y 0,811. Las tres direcciones supervisadas fueron menos estables que sus respectivos PC1. Incluso en la referencia, una correlación de proyecciones de 0,945 sobre las mismas entradas coexistió con un coseno temporal de 0,604.

Como sensibilidad adicional se repitió la comparación temporal omitiendo cada episodio por separado. Los máximos fueron 0,703, 0,385 y 0,301. Al retirar el episodio 2 los cosenos cayeron a 0,472, −0,021 y 0,057. Ninguna exclusión aislada resolvió la inestabilidad. La muestra no permite separar con certeza la escasez de excepciones, el cambio de fuentes y los cambios en la relación económica.

Las tres representaciones superaron el control de redundancia con el diccionario financiero D. Se exigió que Pearson y Spearman en valor absoluto quedaran por debajo de 0,80 en cada bloque y en conjunto. Tras descontar linealmente D, volumen y composición por medio quedó el 80,55 %, 58,39 % y 60,97 % de la varianza de la señal, respectivamente. Esta variación residual puede incluir ruido.

El verificador independiente reprodujo el cálculo mediante contraste de medias, regresión de formato con intercepto y SVD directa. Los datos supervisados de aplicación no constituyen una ventana independiente. No corresponde interpretar la dirección agregada como señal disponible en tiempo real.

[Resultados y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_2025/fpqr_formato/) · [Resumen](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_formato/resumen.csv) · [Episodios de la variante principal](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_formato/iniciales_episodios.csv) · [Sensibilidad temporal](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/fpqr_formato/sensibilidad.csv)
