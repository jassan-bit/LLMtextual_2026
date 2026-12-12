# Reproducción y alcance de los datos

## Réplica con datos derivados

Desde esta carpeta y después de instalar los requisitos, ejecutar `python audit.py`. El script lee los datos derivados, ajusta los controles clásicos y guarda los CSV en `results/`. Las columnas de los cinco riesgos siguen el orden M, C, L, R, U.

| Archivo | Unidad y uso |
|---|---|
| [calendar.csv](derived/calendar.csv) | Fecha objetivo. Cada indicador vale 1 si la ventana UTC anterior contiene al menos una versión que satisface el filtro. |
| [labels.csv](derived/labels.csv) | Familia histórica con las cinco valoraciones provisionales del archivo anterior a la rúbrica v2. Hay 19 familias para ajuste y 17 para comprobación. |
| [features.npz](derived/features.npz) | Matrices numéricas de TF–IDF sin vocabulario. Las filas de cada matriz siguen el orden de las filas con `fit=1` o `fit=0` en las etiquetas. |
| [wordscores.csv](derived/wordscores.csv) | Decisiones archivadas de ambos métodos léxicos y la mediana. La réplica recalcula métricas de las predicciones comunes. NE indica que se excluyó el par por falta de evidencia. SE marca falta de soporte léxico. |

El programa reconstruye las tablas del artículo desde estas entradas. El detalle de versiones por fuente en [inventory.csv](results/inventory.csv) requiere el corpus de origen para volver a generarse. Las filas agrupadas por idioma pueden compartir familias. No se deben sumar para obtener el número único de historias.

## Auditoría desde los insumos originales

Desde la raíz del repositorio, ubicar en la carpeta local `data/` las versiones identificadas en [inputs.sha256](inputs.sha256). Los cuatro archivos que consume el programa son `corpus_btc_v1.csv`, `cobertura_diaria_btc.csv`, `anclas_historicas_btc.csv` y `replica_wordscores_historico_btc.zip`. La rúbrica y las condiciones de las fuentes se registran para documentar la procedencia. El ZIP se lee como datos. Ningún programa del ZIP se ejecuta.

```bash
python replication/audit.py data reproduced/results
```

La auditoría verifica las huellas de los cuatro insumos y los pasajes, reconstruye las variables derivadas bajo `reproduced/derived` y guarda tablas en `reproduced/results`. El código excluye metadatos sin permiso de uso textual al calcular la disponibilidad. No utiliza rendimientos, precios posteriores ni juicios sobre la muestra independiente.

## Verificador

[verifier.py](verifier.py) implementa la puntuación, la función de pérdida enmascarada, el ajuste de la red sobre vectores previamente extraídos y la decisión ordinal por episodio. La extracción de vectores de los diez modelos, la anotación independiente y la ejecución comparativa siguen abiertas. [Las pruebas](test_verifier.py) cubren la monotonía, los duplicados, la separación entre episodios, el tratamiento de NE, la diferenciación numérica y un ajuste con matrices artificiales. Sus resultados no estiman la precisión en noticias reales.


## Contrato experimental v2

El [texto en inglés](../protocol/prompt_v2.txt) incorpora las anclas de la rúbrica v2 como borrador operativo sujeto a revisión bilingüe. Mantiene el [borrador inicial](../protocol/prompt.md) en el historial y añade evento y justificación explícitos. El ejemplo de entrada y salida es sintético, sin predicciones de modelos. Desde la raíz del repositorio, con los requisitos de replicación instalados, ejecutar

```bash
python replication/extraction.py protocol/demo.document.json protocol/demo.response.json
cd replication
python -m unittest -v
```

El objeto de origen es un mapa ordenado de identificadores únicos a texto literal. Preservar el orden del original. La función `prompt` compone la solicitud. El validador inspecciona el [esquema](../protocol/extraction.schema.json) y las citas. Una lista ininterpretable, incompleta o con dimensiones desplazadas invalida la solicitud entera. Un fallo localizado invalida su señal y preserva las demás. El estado semántico queda sin informar hasta la revisión independiente. Conservar siempre la respuesta original y los fallos.
