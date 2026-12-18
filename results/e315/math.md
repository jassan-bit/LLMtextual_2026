# Identificación parcial y decisión

Sea Z el indicador humano de evidencia financiera. Para una predicción numérica X y un control binario D, las reglas de intersección y unión actúan sobre los indicadores de presencia, nunca sobre la intensidad de NE. Si los conjuntos positivos de dos sistemas tienen tamaños a y b entre n casos, su intersección está entre max(0,a+b−n) y min(a,b). La unión tiene tamaño a+b menos la intersección. Se usa por separado en positivos y negativos.

## Restricciones simultáneas

CLEAN está contenido en DOMAIN y DOMAIN en FULL. Las diferencias corresponden a 41, 2 y 7 documentos sin solapamiento. En cada bloque y dimensión se crean variables enteras de conteo para estado humano, indicadores de los dos controles y tres estados de salida V4-B2. Si la referencia es NE se distingue NE de número. Si es graduada se distingue NE, grado correcto y grado equivocado. Las variables no contienen identificadores. El algoritmo nunca materializa una imputación documental.

El sistema Ax=b reúne tamaños, llamadas y cruces observados de controles, verdaderos positivos de controles por bloque, VP, FP y grados correctos por modelo y dimensión, aciertos exclusivamente compartidos por dos modelos, errores de los tres y pares numéricos comunes. B1 siempre predice numérico. Para cada operación h con indicadores de celdas verdaderas t y falsas f se minimiza y maximiza 1/2 + tᵀx/(2P) − fᵀx/(2N), con P=81 y N=169 en FULL. Los límites de movimientos se optimizan por separado. No sumar extremos como si debieran ocurrir simultáneamente. Son límites de identificación bajo restricciones parciales, no intervalos estadísticos. Otros datos podrían estrecharlos.

La tabla de movimientos permite obtener aciertos conservados restando pérdidas a los aciertos originales y errores persistentes restando recuperaciones a los errores originales. AND solo cambia positivos a negativos. OR solo cambia negativos a positivos. Para mayoría y unanimidad el número de verdaderos positivos está identificado. En B2 los pares positivos comunes son 55, 52 y 65. Si t es el triple, la unión tiene 60+74+72−55−52−65+t=34+t. Los márgenes por dimensión y bloque fijan t=47. Por tanto la unión vale 81 y la mayoría vale 55+52+65−2×47=78.

## Selectores ideales

En cada formato, restar los fallos simultáneos a 250 da el máximo de coincidencias por selección retrospectiva. Para seis sistemas, sean a los grados recuperables de B1 y b los de B2 por dimensión y bloque. La contribución adicional de B1 está entre max(0,a−b) y min(a,P−b). Se suman cotas conservadoras sobre el total de aciertos posibles de B2. Los controles binarios no inventan grados. El selector ideal de detección que incorpora ambos puede cubrir 250/250 porque el solapamiento de 14 llamadas ocurre en regulación y las reglas no tienen falsos positivos en CLEAN, donde ocurren esas 14. En cualquier negativo al menos un control acierta. B1 siempre cubre el lado positivo. Este selector usa la verdad y no se puede desplegar.

## Costo y frontera

La pérdida de detección es cFP × FP + cFN × FN. La pérdida de intensidad usa distancias absolutas únicamente en pares graduados comunes. Con a falsas alarmas recuperadas y b detecciones correctas perdidas, una intersección mejora el costo si cFN/cFP < a/b. En Qwen B2 con el diccionario, razones menores que 102/39 favorecen necesariamente el filtro y mayores que 115/28 lo desaconsejan. Entre esos límites conservadores falta la alineación exacta. No se presupone una razón monetaria.

La frontera dibujada compara solo sensibilidad y especificidad de puntos observados. Las tres variantes B1 coinciden. Controles y LLM cumplen funciones distintas. No se atribuye MAE a una puerta sin grados. El riesgo selectivo binario de C0 coincide con uno menos su exactitud de detección por cobertura completa. Un cambio de puerta que incorpora positivos sin grado conserva cobertura binaria, pero no garantiza disponibilidad ordinal. La regla conservadora descarta cualquier pérdida observada de sensibilidad o ausencia de reducción de FP.
