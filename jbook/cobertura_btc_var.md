# Cobertura diaria de titulares de Bitcoin para el VaR

**18 de diciembre de 2026.** Auditoría descriptiva. Se conserva intacta la serie anterior y se separan los titulares de mercado de los boletines de Optech. No se seleccionaron fuentes por su rendimiento predictivo.

## Ventana con datos diarios

La muestra [Katelabs, Crypto News Scored](https://huggingface.co/datasets/katelabs/crypto-news-scored) está identificada como [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Para la investigación académica se filtraron y agregaron titulares de BTC del corpus histórico. La selección, agregación y controles son propios. No se redistribuyen titulares, textos, direcciones de artículos ni registros individuales. No se usan las puntuaciones de Katelabs.

| Indicador | Resultado |
|---|---:|
| Ventana de ingesta UTC | 1 febrero a 30 abril de 2026 |
| Objetivos a un día UTC | 2 febrero a 1 mayo de 2026 |
| Fechas consecutivas con retorno y titulares | 89 de 89 |
| Familias candidatas | 10 947 |
| Inversión temporal en cuarentena | 1 |
| Titulares retenidos | 10 946 |
| Medios distintos | 47 |
| Titulares diarios, mínimo / mediana / máximo | 55 / 132 / 237 |
| Medios diarios, mínimo / mediana / máximo | 17 / 30 / 37 |
| Retraso entre publicación e ingesta, mediana / percentil 95 | 11,88 / 18,18 min |
| Titulares con prefijo repetido en 48 horas | 82 |
| Mínimo diario al retirar el mayor medio | 50 |

Se exigió una versión con testigo temporal, uso académico marcado en el corpus y primera aparición por familia. Se descartó la inversión de fechas antes de eliminar titulares normalizados coincidentes en las 48 horas previas. Esta segunda regla no retiró registros adicionales. Las coincidencias de las seis primeras palabras se señalan para sensibilidad. No identifican necesariamente el mismo suceso. La cantidad de titulares no equivale a la de eventos independientes.

La variable N cuenta primeras apariciones durante el día UTC anterior al objetivo. El instante de ingesta declarado por el proveedor reemplaza la fecha retrospectiva de publicación como criterio de disponibilidad. No prueba que un suscriptor recibiera el titular inmediatamente. Al reservar 30 minutos hipotéticos de procesamiento se desplazan 103 registros y cambia el conteo neto en 68 de 88 fechas comparables. El primer día queda sin conteo alternativo por falta de información de arrastre. En una prueba operativa, usar la hora efectiva de entrega y finalización del procesamiento.

## Interpretación

Los objetivos de lunes y domingo tienen en promedio 65,7 y 76,4 titulares, frente a 149,5 los martes. Incluir controles semanales idénticos en M1 y M2. No medir cobertura por el mero número de filas. Las 89 fechas aportan 4,45 y 0,89 excepciones esperadas a los niveles de 95 % y 99 % bajo calibración condicional. Esta ventana permite auditar el flujo de información, pero no ofrece una validación independiente convincente del VaR extremo.

## Recuperación histórica

En el corpus disponible, CoinDesk Data y CryptoPanic presentan 366 días con fecha declarada de publicación en 2024. Ninguno cuenta allí con testigo contemporáneo de versión. GDELT conserva evidencia de 26 días en 2025 en la muestra dirigida, con uso limitado a metadatos. Las coberturas por fuente se solapan. No sumarlas. Los días con versiones incluyen revisiones. Los boletines Optech tienen 51, 52 y 51 primeras familias entre 2023 y 2025. No se han identificado series admisibles de titulares de mercado que cubran todo ese periodo.

El [archivo histórico de Katelabs](https://katelabs.io/docs) comienza el 4 de octubre de 2024 y contempla acceso de investigación bajo solicitud. No se presume concedido. El proveedor informa en su nota de investigación 4 de una recomposición en junio de 2025. Antes de usar el archivo, contrastar con la muestra común, comprobar licencia y tiempos por versión, medir huecos por día y medio y reportar por separado los periodos anterior y posterior al cambio. Verificar estabilidad con medios presentes en ambos periodos. Reservar evaluación futura tras congelar el protocolo. No rellenar 2023 ni las demás fechas no cubiertas con ceros. No confundir fecha de ingesta con fecha de disponibilidad de una puntuación.

## Reproducción y diccionario

[Carpeta con código y tablas agregadas](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu). Ejecutar python cobertura_btc.py salida desde una carpeta con corpus_btc_v1.csv de acceso controlado y observations.csv del [panel financiero](https://github.com/jassan-bit/DeepLearning_202630/blob/bb1bb3e98be858c6cc203ffe6422356038a4c7ed/data/e3_dashboard_v1/observations.csv). El código verifica ambas huellas antes de leer. La fecha de los precios es feature_date. Solo se comprueba la existencia de retornos consecutivos.

- panel_diario.csv contiene fecha objetivo, conteo n, medios outlets, mediana del retardo en minutos, repeticiones potenciales de prefijo, concentración HHI como suma de participaciones al cuadrado, cuota máxima, logaritmo natural de uno más n, conteo con 30 minutos adicionales, conteo sin NewsBTC y día de semana del objetivo desde lunes igual a cero. La exclusión del mayor medio usa todo el periodo y es únicamente descriptiva.
- fuentes.csv diferencia días declarados de publicación, días de captura verificable y días de captura con permiso marcado, por año natural. CDA corresponde a CoinDesk Data, CP a CryptoPanic, GD a GDELT, OP a Optech, KAT a Katelabs, KAG a Kaggle, MOU a la colección de Mouad, YAH a Bitcoin News, DOJ al Departamento de Justicia de EE. UU., BS a Bluesky y WEB a consulta editorial. La tabla se limita al corpus disponible.
