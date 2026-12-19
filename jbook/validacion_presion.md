# ¿Distingue la presión textual una caída ocurrida de una expectativa?

**Decisión. Mantener congelada la señal y aplazar la evaluación del VaR.** Qwen ordena razonablemente bien la dirección de los relatos claros. La ventaja sobre TF-IDF sigue siendo incierta en la muestra principal. El filtro de horizonte pasa por alto 18 de 40 expectativas.

![Ventaja de Qwen en AUC y concordancia tras retirar NewsBTC](../results/var_btc_cpu/m2_2025/presion_validacion/contrastes.svg)

## Cómo se construyó la referencia

Se verificaron las huellas del [piloto](presion_textual.md) y se reutilizaron 9.908 representaciones. La calibración se mantuvo en los 2.077 titulares de 2024. Se usaron 7.831 de desarrollo de 2025 y enero a agosto de 2026 según fecha objetivo. El [protocolo](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/protocolo.md) precede a la lectura. Quedaron fuera de la nueva lectura los dos conjuntos revisados anteriormente de 130 y 241 registros.

El asistente leyó los titulares mezclados sin puntuaciones, fecha, medio ni estrato visibles. La muestra principal incluyó 40 por cada una de cinco combinaciones de medio y año sin exigir palabras concretas. La lectura se registró antes del contraste. Es una referencia interna con conocimiento del estudio previo. Falta una evaluación humana externa y el periodo ya fue explorado. Los recuentos estratificados no estiman la prevalencia del corpus.

De 200 titulares, 42 expresaron deterioro vigente o realizado, 34 avance vigente, 12 expectativa bajista y 28 alcista. Hubo 13 mixtos y 71 sin dirección suficiente. La AUC mide la probabilidad de ordenar un relato bajista por encima de uno alcista, dando medio crédito a empates. Solo se aplica a los casos claros. No mide acierto sobre el retorno posterior.

## Dirección expresada

| Subgrupo principal | Casos | Qwen | TF-IDF | Diferencia e intervalo del 95 % |
|---|---:|---:|---:|---:|
| Dirección clara | 116 | 0,830 | 0,766 | +0,063 [−0,024 a 0,151] |
| Sin palabras de calibración | 65 | 0,777 | 0,614 | +0,163 [0,013 a 0,313] |
| Sin términos de ninguna lista | 51 | 0,792 | 0,658 | +0,133 [−0,042 a 0,296] |
| Vigente o realizado | 76 | 0,779 | 0,734 | +0,045 [−0,085 a 0,181] |
| Expectativa | 40 | 0,890 | 0,798 | +0,092 [−0,056 a 0,244] |
| Sin NewsBTC | 68 | 0,806 | 0,763 | +0,043 [−0,089 a 0,178] |

Las diferencias se calcularon antes de redondear. En 5.000 remuestreos pareados por fecha se conservaron juntos los titulares de cada día. La muestra principal abarcó 106 fechas con dirección clara. Los intervalos condicionan en la lectura interna y no recogen desacuerdo entre evaluadores ni dependencia entre días. Los subgrupos se solapan y no se ajustó por multiplicidad. El límite inferior fue positivo sin anclas, pero el protocolo exigía que también lo fuera en la muestra principal. Ese criterio quedó incumplido.

## Horizonte

El filtro de modalidad detectó 22 expectativas, confundió 9 relatos vigentes con expectativas y clasificó correctamente 67 vigentes. Su sensibilidad fue del 55,0 % y su precisión del 71,0 %. El marcador de movimiento pasado detectó 29 de 76 relatos vigentes con 3 falsos positivos. Una AUC favorable dentro de las expectativas presupone que se conoce el horizonte.

El complemento de 100 titulares con modalidad y sin anclas incluyó 45 expectativas claras, 10 relatos vigentes, 6 mixtos y 39 insuficientes. En las 45 expectativas la diferencia de AUC fue +0,034 [−0,086 a 0,174]. Seleccionar por modalidad impide usar este complemento para estimar la sensibilidad del filtro.

## ¿Cuánto cambia la serie al retirar NewsBTC?

NewsBTC aportó 4.026 titulares. En 77 de los 606 días activos fue la única fuente, 76 de ellos en 2025. En otros 42 días estuvo ausente. Para los 487 compartidos se comparó la señal completa con la restante. En cada una de 2.000 simulaciones se retiró al azar sin reemplazo la misma cantidad por día.

| Periodo | Días compartidos | Lin tras retiro | Rango central del 95 % al azar | Lin entre NewsBTC y los demás | Lin tras retiro con peso igual por medio |
|---|---:|---:|---:|---:|---:|
| 2025 | 288 | 0,541 | 0,423 a 0,574 | 0,283 | 0,806 |
| 2026 hasta agosto | 199 | 0,781 | 0,736 a 0,836 | 0,245 | 0,823 |
| Conjunto | 487 | 0,614 | 0,513 a 0,634 | 0,285 | 0,815 |

La concordancia de Lin observada está dentro del rango simulado en ambos periodos. La cuota media diaria de NewsBTC en días compartidos bajó del 67,6 % al 40,6 %. El control por volumen no garantiza equivalencia editorial. Comparar directamente los grupos sin titulares compartidos arroja una concordancia baja que puede reflejar diferencias de cobertura o de estilo. Equiponderar medios fue un diagnóstico adicional. La serie completa y la reducida comparten observaciones, lo que favorece la concordancia. Se conservó la ponderación original.

Se verificaron por separado las AUC mediante rangos y la concordancia mediante el error cuadrático y la tabla del piloto. Al conservar k de n titulares al azar, el error cuadrático esperado de la media diaria es la varianza muestral multiplicada por (1/k − 1/n). La razón entre el error observado y el esperado fue 0,741 en 2025 y 1,142 en 2026. El resultado agregado de 0,780 oculta esa diferencia.

## Alcance

La prioridad es contrastar por separado dirección y horizonte con otra lectura ciega de una muestra acotada, incluyendo casos ambiguos. Se preservaron la reserva temporal, Qwen y CAViaR. No se usaron retornos para seleccionar titulares o parámetros. La contribución incremental al VaR continúa abierta.

[Lectura](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/lectura.csv) · [AUC](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/auc.csv) · [Horizonte](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/horizonte.csv) · [Cobertura](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/soporte.csv) · [Concordancia](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/newsbtc.csv) · [Volumen](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/volumen.csv) · [Reproducción](https://github.com/jassan-bit/LLMtextual_2026/blob/main/results/var_btc_cpu/m2_2025/presion_validacion/README.md)
