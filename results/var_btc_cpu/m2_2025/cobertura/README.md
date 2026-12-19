# Cobertura, sustituciones y contenido financiero

[Informe](../../../../jbook/cobertura_eventos.md) · [Protocolo](protocolo.md) · [Sustituciones](sustitucion.csv) · [Operaciones](operaciones.csv)

![Estabilidad y operaciones](comparacion.svg)

Desde M2, con los insumos y el entorno de [formato](../formato/README.md), las tablas de esa etapa y revision_cobertura.txt en la raíz de trabajo M2. Este último fichero privado contiene una línea por día de muestra.py, con las posiciones locales desde cero de hechos compartidos y aparentemente exclusivos separadas por una barra vertical. El resto queda incierto. La selección de pares y la auditoría individual se conservan fuera del repositorio público.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m cobertura.estudio
python -m cobertura.verificar
python -m cobertura.figura
```

La verificación usa intercepto explícito, SVD y sustituciones en copias de los valores de cada día. Reproduce las distancias diarias de sustitución y retirada, el coseno y Lin históricos y los aportes absolutos. Las permutaciones y el control auditado son análisis adicionales. En descomposicion los medios 0, 1 y 2 son Bitcoin.com, NewsBTC y Yahoo respectivamente. La fracción cuadrática es la suma de productos de cada aporte firmado por el cambio total, dividida por la suma de cuadrados del cambio. Puede incluir cancelaciones. Las fracciones brutas se calculan sumando valores absolutos por categoría antes de normalizar.
