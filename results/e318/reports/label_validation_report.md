# Tokenización contextual

La [revisión oficial](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306) se fijó por SHA. Coincidieron las dos huellas previas del tokenizador y de su configuración. La tercera, de config.json, se registró en esta etapa. Se utilizaron tokenizers 0.21.4 y Jinja2 3.1.6 en entorno aislado, sin código remoto. El archivo JSON ya contiene el vocabulario y las fusiones. No se redistribuyen esos archivos.

El mensaje user usa la plantilla oficial con apertura de assistant y salto final. El render vacío cuenta 29 tokens, cinco especiales. Se codifica sin añadir otros tokens especiales. La medición completa siempre se hace sobre el texto concatenado. La longitud aislada de un fragmento puede cambiar en el límite. El campo delimiter heredado no se concatena literalmente. Añadir otro salto rompe la estabilidad de esta frontera.

|Ausencia / Presencia|IDs sin separador adicional|Coste de clasificación|
|---|---|---|
|A / B|32 / 33|Una pasada|
|0 / 1|15 / 16|Una pasada|
|NO / YES|8996 / 14004|Una pasada|
|FALSE / TRUE|30351 / 20611|Una pasada|
|ABSENT / PRESENT|1867 y 30658 / 74799|Dos prefijos distintos, descartada|
|N / Y|45 / 56|Una pasada|

La [matriz completa](../tables/label_candidates.csv) cubre 55 combinaciones de mayúsculas, minúsculas y cinco separadores, diez contextos por fila. Se usaron las cinco dimensiones con evidencia vacía y con un objeto artificial. Se sustituyó la asignación en la propia instrucción de cada pareja. Se verificaron los sufijos mediante decodificación exacta. En un prefijo inestable las rutas quedan sin definir. Con un espacio A y B pasan a 362 y 425. Con dos puntos y espacio ambas rutas comparten el primer token. Se conserva A/B sin añadidos por el orden previo y la reversibilidad, sin usar aciertos para elegir.

La [tabla de plantillas](../tables/templates.csv) mide archivos con marcadores literales, sin documento. La [tabla de entradas](../tables/lengths.csv) usa parámetros sustituidos y el texto completo. P0 se reconstruye con la serialización histórica sin ventanas adicionales. P1 suma cinco preguntas. P2–P4 suman cinco preguntas por documento con arreglos de evidencia vacíos y excluyen el extractor común. En los 20 documentos se verificaron en contexto las rutas de A y B de cada variante P1–P4. Los originales permanecen bajo custodia. Se publican sumas, intervalos y extremos, sin filas de documentos.

Para cinco documentos las preguntas P3 suman 4.801, 4.851, 4.831, 4.816 y 4.831 tokens en M, C, L, R y U. El máximo base es 1.596 y deja 4.548 hasta el tope local de entrada. La extracción más larga tiene 1.717 y deja 4.427. El contexto declarado es 32.768 y el límite operativo conjunto es 7.680. Las citas resueltas podrían ampliar el texto más que la propia salida. Recontar siempre después de resolverlas. No truncar, sustituir o aceptar marcadores especiales dentro de los datos.
