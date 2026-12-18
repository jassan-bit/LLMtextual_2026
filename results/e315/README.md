# E3.15 — Error Analysis and Post-processing Correction Framework

**Decisión de cierre.** Conservar las seis series originales y detener la búsqueda. Las 28 comparaciones binarias incumplen al menos un criterio necesario. No se produjo ninguna nueva respuesta de modelo ni se modificó una calificación.

[Informe científico](paper.pdf) · [LaTeX](paper.tex) · [Atlas de 15 figuras](atlas.pdf) · [Cuaderno](E315.ipynb) · [Criterios registrados](criteria.md) · [Matemáticas](math.md) · [Auditoría](audit.md) · [Reproducción](reproduccion.md) · [Verificador para Windows](E315_Windows.zip) · [Instrucciones](LOCAL.txt)

## Cuánto se recupera y cuánto se pierde

Las siguientes cifras indican cambios binarios respecto de Qwen V4-B2 en las mismas 250 posiciones. Son cotas de identificación retrospectiva. El punto original son 60 VP, 50 VN, 119 FP y 21 FN, con detección balanceada del 51,83 %. Las puertas no asignan intensidad a nuevos positivos.

|Regla|Errores que corregiría|Aciertos que perdería|BA posible|Motivo de descarte|
|---|---:|---:|---:|---|
|Confirmar con diccionario|102–115|28–39|57,93–68,57 %|Reduce sensibilidad|
|Aceptar si cualquiera de los dos detecta|4–15|0–13|50,45–61,09 %|No reduce falsas alarmas|
|Confirmar con reglas|118–119|45–58|50,94–59,26 %|Reduce sensibilidad|
|Aceptar modelo o reglas|0–13|0–1|51,53–59,85 %|No reduce falsas alarmas|
|Mayoría de tres modelos B2|18–20|44–47|49,04–50,52 %|Aumenta falsas alarmas|
|Unanimidad positiva B2|15–20|13|48,24–49,72 %|Reduce sensibilidad|

Todas las comparaciones figuran en [decisiones](tables/decisions.csv) y [movimientos](tables/transitions.csv). Para cualquiera de los modelos B1 la intersección con el diccionario corrige exactamente 152 falsas alarmas y pierde 45 positivos por condición. La subida de 50 % a 67,19 % equivale a aplicar el diccionario solo. El IC histórico puntual de la diferencia es +12,52 a +22,58 puntos. No demuestra un aporte del LLM.

## Respuestas ejecutivas

|Pregunta|Resultado|
|---|---|
|1. Problema principal|941 falsas alarmas en 1.014 oportunidades negativas, 92,80 %.|
|2. Causa|Se conoce la conducta de salida. Todos los B1 terminaron en número y B2 mantuvo 434 falsas alarmas. La gramática sí admite NE. Los motivos internos siguen sin identificarse.|
|3. Errores explicados|Se clasificaron aritméticamente 1.322 desaciertos exactos. No se confirmó una causa semántica individual. No se confunde recuento con causalidad.|
|4–6. Correcciones, pérdidas y pendiente|Cero cambios adoptados, cero aciertos eliminados. El 100 % de los 1.322 desaciertos permanece en la referencia de comparación. Las pérdidas contrafactuales se muestran arriba.|
|7. Código|No se encontró una discrepancia numérica que obligue a recalcular E2. Se documentó la orientación distinta de los errores de NE y la numeración histórica de la taxonomía.|
|8. Metodología|La exposición previa, la dependencia por familia, la ausencia de referencia externa y la selección de pares numéricos restringen las conclusiones.|
|9. Escala|NE y cero son distintos. Sin ceros humanos no se puede validar estabilidad. Reemplazar todos los ceros por NE recuperaría 138 ausencias y perdería 86 positivos. No se hizo.|
|10–12. Mejor corrección, modelo e híbrido|Ningún reemplazo cumple los criterios. Qwen B2 conserva la mayor exactitud original entre LLM, 25,6 %. La detección balanceada es otra métrica.|
|13–14. Controles|Ningún híbrido demuestra una ventaja aceptable frente al diccionario (67,19 %) ni a las reglas (58,96 %). Ningún LLM original supera estos controles en BA.|
|15–17. Sensibilidad, especificidad e intensidad|No hay mejora simultánea adoptada. El error ordinal se descompone en 105 coincidencias, 161 distancias de un grado, 144 de dos y 39 de tres. Las 39 son grado tres leído como cero.|
|18. Significancia|Se recuperaron IC históricos. No hay prueba nueva de superioridad. Las cotas no son IC ni valores p.|
|19. Estabilidad|Las tablas contienen CLEAN, DOMAIN y FULL. La sensibilidad por familia excluida y fuente excluida necesita la ruta privada.|
|20. Sobreajuste|Existe riesgo por conocimiento del corpus. No se estima su magnitud. No se ajustaron pesos ni umbrales.|
|21–22. Defensa científica|Se sostienen la aritmética, las cotas condicionadas y el rechazo bajo el criterio fijado. No se demuestra causalidad, superioridad externa ni generalización financiera.|
|23. Límites|Al menos 20 de 81 grados correctos son inalcanzables eligiendo solo entre las seis salidas existentes. La semántica individual no se deduce de agregados.|
|24–26. Modelos, V5 y corpus|Ninguno se necesita para terminar esta revisión. La ausencia de clases limita afirmaciones futuras y no autoriza nuevas actividades.|
|27. Recursos|La ruta pública y la verificación privada son CPU. Cero inferencias nuevas y cero unidades de Colab.|
|28. Artículo|Hay material para una nota metodológica retrospectiva, pendiente de revisión. No es una validación de mejora predictiva.|
|29. Aporte matemático|Se combinan márgenes anidados y restricciones enteras para descartar combinaciones sin atribuir predicciones a documentos. No se reivindica prioridad teórica.|
|30. Recomendación|Cerrar el cribado de reglas. Solo el cotejo local existente podría precisar cruces y ejemplos. No se recomienda gasto.|

## Registro de correcciones

|Componente|Magnitud y cambio|Evidencia y estado|
|---|---|---|
|C0|178/1.500 coincidencias exactas, sin cambio|[Matrices](tables/matrix.csv)|
|C1|36.432/36.432 expansiones literales, cero rechazos por literalidad en la auditoría histórica|[Citas](tables/evidence.csv). El respaldo financiero sigue abierto|
|C2–4|12 términos contados en los 50 textos. No se corrige por mera mención o ausencia|[Palabras](tables/keywords.csv). Revisión semántica pendiente|
|C5|Eliminar duplicados idénticos deja invariable el máximo, cambio cero|[Justificación](audit.md). Falta evidencia para eliminar eventos diferentes|
|C6–8|24 operaciones y cuatro votos descartados|[Límites](tables/limits.csv). Las columnas lo y hi son extremos factibles por separado|
|C9|299 subestimaciones y 45 sobreestimaciones|[Intensidad](tables/ordinal.csv). Sin transformación global defendible|
|C10|No hay dos componentes elegibles|No se ensayaron combinaciones adicionales|

## Custodia y detención

Los dos sobres de revisión no se descifraron aquí. El respaldo original permite una verificación privada distinta con la frase de D1 y la clave de E2. No compartirlas. La ruta de Windows se entrega para precisar transiciones, no se requiere para la conclusión de descarte. El paquete no contiene los archivos cifrados ni etiquetas individuales. El criterio S de E2 sigue sin estimarse.

El presupuesto adicional autorizado para modelos es cero. No se calcula potencia de un nuevo experimento ni probabilidad de éxito porque no se propone financiarlo. [Manifiesto SHA-256](SHA256SUMS).
