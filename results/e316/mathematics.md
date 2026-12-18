# Factibilidad, información y calibración

## Dos niveles de exactitud

Hay 81 referencias positivas y 169 NE. Con t verdaderos positivos y f falsas alarmas, la exactitud binaria es (169−f+t)/250 y la de cinco estados es (169−f+h)/250, donde h cuenta solo grados exactos. La segunda nunca supera a la primera. Para alcanzar 75 % hacen falta al menos 188 aciertos y por tanto h ≥ 19+f. El MAE en los t pares graduados exige suma de errores absolutos ≤ piso(0,75t). Para kappa nominal ≥0,60 se necesita además exactitud ≥0,60+0,40 pₑ, donde pₑ es el producto escalar de las proporciones marginales. El valor binario no sustituye al nominal.

La precisión t/(t+f) ≥0,75 implica 3f≤t. La sensibilidad exige t≥61. La enumeración de las 13.940 matrices binarias posibles confirmó que para estos márgenes esas dos condiciones equivalen al conjunto de metas binarias especificado, incluidos F1, MCC y kappa binarios. Hay 511 matrices compatibles. Son conteos posibles y no probabilidades de éxito. En particular, f nunca puede exceder 27. Con t=61 solo se admiten 20 falsas alarmas. Tener 75 % de sensibilidad y especificidad simultáneas daría una precisión teórica de solo 58,98 % con la prevalencia de 32,4 %.

La compatibilidad conjunta de las metas binarias, nominales y ordinales se puede demostrar sin simular predicciones. Para cualquier matriz binaria admisible, el caso límite de todos los grados detectados correctos tendría MAE cero y exactitud nominal igual a la binaria, al menos 84 %. El acuerdo esperado nominal está acotado por (169×169+81×37)/250²=0,504928. En consecuencia kappa nominal sería al menos (0,84−0,504928)/(1−0,504928)>0,67. Esto prueba existencia matemática, no desempeño. No se hace exigible recobrado de una clase ausente. El F1 objetivo es positivo binario y el macro histórico se reporta sobre clases con referencia.

## Límite para reglas que solo leen la salida

Sea j una de las cinco etiquetas emitidas y sean aⱼ y bⱼ los conteos de positivos y negativos humanos dentro de esa columna. Una regla que recibe solamente j puede marcarla positiva con frecuencia wⱼ entre 0 y 1. La precisión de cualquier unión no vacía de columnas es una media ponderada de aⱼ/(aⱼ+bⱼ). No puede superar el máximo de esos cocientes. En la relajación aleatoria esto vale para la razón de conteos esperados. La BA máxima es

    1/2 + (1/2) Σ max(0, aⱼ/81 − bⱼ/169).

Para exactitud nominal, cada columna aporta a lo sumo la mayor celda de esa columna. La suma es 169 en los tres V4-B2, el mismo resultado que siempre NE. Para acotar las falsas alarmas a recobrado fijado se asigna primero masa a las columnas con menor bⱼ/aⱼ, permitiendo una fracción de la última columna. Es una relajación optimista. Ninguna de sus cotas de FP es compatible con el máximo de 27. Estos resultados retrospectivos de [information.csv](tables/information.csv) no restringen un clasificador con información adicional de texto, dimensión o contexto.

Al exigir simultáneamente FP y FN estrictamente menores, la cantidad neta mínima de cambios binarios es el mínimo de (t−VP original)+(FP original−f). Los cambios documentales reales podrían ser mayores si se pierden aciertos. La [tabla de objetivos](tables/targets.csv) los distingue del máximo de FP posible a cualquier sensibilidad. La cota anterior de 129 aciertos por selección entre seis etiquetas existentes queda 59 por debajo de 188. No equivale a una cota sobre futuras arquitecturas.

## Decisión y estimación

Z indica evidencia suficiente. Con q=P(Z=1|X) y rⱼ=P(G=j|X,Z=1), P(NE)=1−q y P(T=j)=qrⱼ. Las colas u₁≥u₂≥u₃ en [0,1] generan r=(1−u₁,u₁−u₂,u₂−u₃,u₃). Para pérdidas absolutas resulta óptima la mediana condicional. El Ranked Probability Score promedia errores cuadrados acumulados. La distancia de transporte unidimensional usa diferencias absolutas de acumuladas para niveles equiespaciados. Solo hay grados duros, de modo que no se estiman distribuciones. El sesgo medio firmado B2 fue −0,283, −0,676 y −1,542 en muestras de 60, 74 y 72 pares, respectivamente. Comparar MAE futuro también en pares comunes y sobre todos los graduables mediante aciertos exactos evita que omitir casos difíciles parezca mejorar la intensidad.

Con el mismo vector de puntuaciones y la regla q≥τ, subir τ solo elimina positivos predichos, bajar τ solo añade positivos. Por inclusión de conjuntos ningún umbral global puede reducir estrictamente ambos errores respecto a otro umbral de esa misma puntuación. Una transformación estrictamente creciente conserva el orden. Con temperatura positiva sobre margen binario y umbral 0,5 ni siquiera cambia el signo. Se necesitaría mejorar el orden o aportar información diferenciada. No se presupone que el decodificador histórico fuera un umbral probabilístico simple.

La función objetivo minimiza FPR, FNR, MAE, pérdida de cobertura y complejidad. En ausencia de costos comparables solo se muestra la frontera de dos tasas. Las restricciones epsilon se aplican sobre desarrollo. Youden J=2 BA−1 produce el mismo orden que BA. Los costos de omisión y falsa alarma deben venir de una decisión externa. En la [sensibilidad a prevalencia](tables/prior.csv), precisión = prevalencia × sensibilidad dividida por esa cantidad más (1−prevalencia) × FPR. La estabilidad de tasas es un supuesto condicionado.
