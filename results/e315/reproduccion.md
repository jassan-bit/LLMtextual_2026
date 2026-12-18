# Reproducción y límites

Ejecutar desde la raíz de la copia del proyecto con Python 3.12 y [dependencias](requirements.txt). No se requiere conexión para ejecutar si están instaladas. El verificador Windows requiere únicamente Python, Tk y cryptography del entorno anterior.

~~~sh
sha256sum -c results/e315/SHA256SUMS
cd results/e315
python bounds.py
python report.py
python transitions.py
python package.py
python test_e315.py
python draw.py
pdflatex paper.tex
pdflatex paper.tex
~~~

El [cuaderno](E315.ipynb) cubre la ruta en CPU con agregados. La lectura opcional con python corpus.py RUTA_PRIVADA usa los 50 PDF originales D1-001.pdf a D1-050.pdf. Los textos y registros individuales no forman parte de esta entrega. Verificar los manifiestos antes de regenerar. La versión local de TeX, las fuentes y los finales de línea pueden modificar los bytes sin alterar la aritmética. [Tiempos observados](runtime.json) incluyen arranque del intérprete. Generador privado Random de Python con semilla 1701. Las optimizaciones públicas no muestrean. El solucionador minimiza ambos signos de cada objetivo hasta brecha relativa cero. Git conserva las revisiones de entrada y salida.

## Mapa de tablas

- [Originales](tables/binary.csv), [confusión](tables/confusion.csv), [matriz agrupada](tables/matrix.csv), [intensidad](tables/ordinal.csv), [evidencia](tables/evidence.csv).
- [Errores simultáneos y exclusivos](tables/shared.csv), [estratos](tables/strata.csv), [cola de longitud](tables/long_documents.csv), [palabras](tables/keywords.csv) y [cruces de controles](tables/control_calls.csv).
- [Cotas por panel](tables/limits.csv), [transiciones](tables/transitions.csv), [selectores ideales](tables/selectors.csv), [decisiones](tables/decisions.csv) e [intervalos históricos](tables/archived_CI.csv). Hay versiones TeX junto a los CSV. Las tablas anchas requieren seleccionar columnas antes de incluirlas en una página estrecha.
- En etiquetas como B1/B2, la primera componente identifica el modelo (B1 Qwen, B2 Llama, B3 Gemma) y la segunda el formato. ALL usa los tres modelos y compara contra Qwen. La quinta clase no tiene soporte completo. El F1 macro disponible se restringe a etiquetas presentes en la referencia. La precisión y el recobrado separados de evidencia requieren tamaños de ambos conjuntos. Solo se identifican Jaccard y F1 micro con las intersecciones y uniones publicadas.
- Las diferencias relativas en decisions.csv dividen la diferencia de BA por la BA de origen. Los cambios absolutos se expresan como proporciones. Las comparaciones son binarias. Si una unión añade positivos sin grado, el MAE posterior global, las citas y los fallos graves nuevos no se inventan. En intersecciones se mantienen los grados de los casos retenidos y la diferencia de MAE de esos mismos pares es cero por construcción.

## Visualización

[Atlas](atlas.pdf) y [versiones individuales](figures). Se mantienen los números originales. Las figuras 10 y 16 muestran límites. La 12 usa solo puntos observados en sensibilidad y especificidad. La 13 reutiliza intervalos emparejados históricos de familias para las condiciones originales. No se dibuja una curva de rendimiento para nuevos sistemas. La 14 se omite porque no hay correcciones elegibles para una ablación combinada, la 15 porque no hay medidas de costo por regla aplicada y la 17 porque falta la alineación necesaria para comparar particiones. No se inició ninguna fase nueva.
