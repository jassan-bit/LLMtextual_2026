# E3.15 · Registro de decisiones previo al cálculo de correcciones

18 de diciembre de 2026. Base b40a779cfcb75b9eb0897ea65af18f17ed1433bd. Diagnóstico retrospectivo tras conocer los resultados históricos, sin registro confirmatorio externo. Se conserva S. No se ajustan parámetros ni se eligen dimensiones por desempeño.

## Familia finita

C0 conserva las seis salidas, las constantes NE y numérica, diccionario y reglas. C1 verifica identificadores, formato y literalidad. C2, C3 y C4 marcan posibles vínculos ausentes, ceros y modalidad para revisión sin cambiar etiquetas por palabras. C5 comprueba el máximo con y sin duplicados exactos. No se elimina un episodio por falta de revisión. C6 y C7 aplican intersección y unión binarias con diccionario y reglas respectivamente a cada una de las seis salidas. C8 compara mayoría y unanimidad positiva de los tres modelos dentro de cada formato. No se asigna grado cuando un control introduce un positivo. C9 queda sin ajuste por el escaso soporte ordinal y la ausencia de ceros humanos. C10 solo procedería si al menos dos componentes superan todos los filtros por separado y se pueden auditar sus interacciones. No se buscan combinaciones alternativas.

## Criterio y límites

Unidad de evaluación: posición documento–dimensión. Unidad de incertidumbre: familia documental. FULL primario descriptivo, CLEAN y DOMAIN para sensibilidad. Estimando diagnóstico, diferencia de la semisuma de sensibilidad y especificidad frente al modelo de origen. C8 usa Qwen del mismo formato como referencia descriptiva. Para retener se exige mejora estricta de detección balanceada, reducción de FPR y ausencia de deterioro observado en sensibilidad, cobertura, exactitud graduada sobre todos los positivos y MAE de pares comunes. Comparar además con el diccionario y las reglas. Un margen que cruce cero, falta de soporte o ausencia de comprobación ordinal impiden declarar superioridad. Cobertura binaria y disponibilidad de grado son distintas. Intervalos de identificación no son intervalos de confianza.

Solo ante datos alineados, calcular IC pareado por familia (10.000 sorteos, semilla 1701) y sensibilidad por fuente y familia excluida. Si falta soporte en alguna réplica se omite el IC y se informa el número de fallos. Sin intercambio justificado no se reporta p de permutación. Si se justificara, reservar 28 posiciones para 24 operaciones C6–7 y cuatro C8, Holm bilateral al 5 %. Sin selección entrenable no procede validación anidada. Los diagnósticos con datos históricos conocidos no prueban generalización.

## Detención

Sin evidencia suficiente, conservar C0 y registrar las pérdidas. No ampliar la búsqueda, generar predicciones, modificar E2, consumir recursos de Colab, iniciar anotaciones ni activar otros experimentos. Toda información individual permanece en memoria privada.
