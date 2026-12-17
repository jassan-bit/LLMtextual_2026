# Fase 3D | Evaluación de factibilidad en CPU

[Informe](Informe_Fase_3D.pdf) · [Notebook](diseno_3D.ipynb) · [Diseño previo](../protocol/phase3d/PLAN.md) · [Datos](../results/phase3d/tables.zip) · [Figuras vectoriales](../results/phase3d/vectors.zip) · [Sensibilidad adicional](../results/phase3d/extra_failures.csv)

## Reproducción desde la raíz del repositorio

Python 3.12.16 en Linux y g++ 14.2.0. Usar entorno aislado con requirements.txt. Para una revisión breve abrir el notebook. La reproducción numérica solo usa los agregados del proyecto, el módulo de concordancia preexistente y recuentos de tokens. Las 25 trayectorias temporales se escriben en ../private/phase3d/sim. No requiere modelos ni claves. Conservar la versión descargada de los resultados para comparación. Verificar las huellas antes de regenerar. El sello de tiempo de los gráficos puede cambiar.

    sha256sum -c phase3d/SHA256SUMS
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
    python -m zipfile -e results/phase3d/tables.zip results/phase3d
    python -m phase3d.reproduce
    python -m phase3d.stress
    python -m phase3d.figures
    python -m phase3d.report
    python -m unittest phase3d.test_design
    jupyter-book build jbook

El libro usa el entorno de documentación existente. El informe tiene texto y cuadros editoriales fijos, y añade las figuras regeneradas. En GitHub, los CSV extensos están comprimidos en tables.zip. Los PNG se generan a 600 dpi. El paquete completo de entrega incluye también los PNG y los CSV extraídos.

## Qué se estima

Las distribuciones observadas de T01 proceden de la revisión autenticada de D1, anterior a la simulación. T02 da intervalos binomiales hipotéticos. T03 y joint usan colas binomiales y cotas de unión. T04 da tamaños por dimensión y mínimos comunes. T05 tiene 245 escenarios × 9 contrastes, con 10.000 réplicas por fila. T06 y T10 comparan propuestas. T07 y T08 describen el cribado, T09 el presupuesto. precision_cost usa aproximaciones de varianza máxima con denominadores esperados, poco informativas si son pequeños. Las columnas de fiabilidad reportan cuantiles de la distribución simulada condicional y el número de estadísticas definidas.

Escenarios 0, 1, 2 = uniforme, L 5 % y L 1 %. El escenario 3 duplica cada evento perfectamente, de modo que se calcula sobre el original y se duplica solo el recuento de textos. El 4 aumenta la probabilidad de choque común de 0,20 a 0,55 y reduce la reutilización del uniforme entre brazos de 0,60 a 0,15. Con probabilidad 0,45 las dimensiones comparten el uniforme que determina presencia. Los grados tienen mezcla condicional 5/60/25/10 por ciento y modificadores de acierto de media cero. Bajo la nula se usa 0,65 para puerta correcta y 0,35 para grado exacto respaldado. El segundo brazo recibe el mismo incremento en ambos. No se asigna rendimiento a modelos reales.

Las tasas integran los errores ordinarios. Las anotaciones del núcleo C++ sobre 4 y 8 puntos describen una posible partición de fallos que no se cuenta por separado. stress.py sí aplica fallos adicionales explícitos de forma independiente mediante adelgazamiento binomial, con independencia entre dimensiones en esa sensibilidad. Los IC se basan en la suma por evento de residuos de celda divididos por su denominador y ponderados por 1/10 o 1/5. La varianza es la suma de cuadrados multiplicada por n/(n−1). No se ha validado la aproximación asintótica para muestras escasas.

En T05, reject y negative son rechazos favorables y desfavorables sobre 10.000. FWER y positive_any son probabilidades de cualquier rechazo y de cualquier rechazo favorable, respectivamente. Solo representan errores familiares bajo la nula completa. all_H1 exige los tres signos positivos ajustados. Sesgo y dispersión condicionan en estimabilidad. La cobertura de Wald condiciona en varianza positiva. bootlo y boothi promedian cotas condicionales. Para probabilidades de omisión r de las diez celdas se elevan a 10.000 las bases max(0,1−Σr) y 1−max(r). assured es la fracción de paneles cuya cota inferior alcanza 0,95. No se ejecutaron 100 millones de remuestreos por escenario.

## Límites de la adquisición

El registro urls.json conserva las búsquedas y los tramos renderizados. corpus.py ingiere capturas autorizadas en ../private/phase3d/Pxx.txt junto a los dos paneles protegidos ya existentes. No distribuye textos. La recuperación se realizó mediante búsqueda web pública en la fecha indicada. Una nueva versión del editor o del extractor puede producir huellas distintas. Los dos enlaces inaccesibles tienen datos faltantes. La detección de palabras BTC no acredita el nexo económico. P22 no tiene fecha confirmada. Para P28 se debe separar la fecha de divulgación de la fecha procesal. P24–P30 usan rótulos de catálogo. Los grupos provisionales son conservadores y no transitivos entre fuentes históricas. Falta contrastar el índice histórico íntegro, versiones lingüísticas y permisos. No se han seleccionado documentos.

tokenize.py es opcional y necesita capturas y tokenizer local B1 verificado. Produce una aproximación con cortes de 80 palabras como máximo, solapamiento de un segmento, tope de 3.200 tokens y verificación de formatos heredados. No fija ventanas experimentales. Los otros tokenizadores se aproximan por razones históricas. Unidades históricas por hora 9,59 y 2,73. Factor de tiempo L4 de 2,5, carga de 300 segundos por modelo y margen de 25 %. El percentil de mezcla no incluye incertidumbre de tarifas o velocidad. Las longitudes de los duplicados solo se usan para costos.

## Referencias metodológicas

- [Cameron y Miller (2015), A Practitioner's Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317).
- [NIST, intervalos para una proporción](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm).
- [Protocolo E2](../protocol/e2/README.md) y [rúbrica](../protocol/rubrica_v2.md).
- Cada fuente primaria está enlazada en [el inventario](../results/phase3d/inventory.csv).
