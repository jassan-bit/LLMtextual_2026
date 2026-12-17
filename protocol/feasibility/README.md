# Viabilidad de un panel de acontecimientos sobre Bitcoin

Estudio de planificación del 16 de diciembre de 2026. Ninguna alternativa modifica el [criterio vigente](../route63/selection_v3.md), los [diez candidatos](../oev/models.json) ni el [protocolo del verificador](../oev/README.md). Se requiere aprobación antes de cambiar el diseño. Las simulaciones no acceden a las lecturas D1.

## Procedencia y selección

[Consultas](search.csv) en 32 dominios, cinco pistas por búsqueda, con posibles repeticiones. Las 160 pistas no se suman al marco. Sólo se descargaron dos colecciones mediante sus índices, con el [régimen de reproducción del Federal Register](https://www.ecfr.gov/current/title-1/chapter-I/subchapter-A/part-2/section-2.6) y la [licencia del proyecto Optech](https://github.com/bitcoinops/bitcoinops.github.io/blob/master/LICENSE). Las demás fuentes quedan pendientes de revisar por documento. Se excluyen adjuntos y material de terceros de la distribución. Esta búsqueda no representa todo el mercado ni todos los idiomas.

Se buscaron publicaciones federales con Bitcoin entre enero de 2015 y el 16 de diciembre de 2026 y boletines ingleses de Optech anteriores a 2023 para evitar las reservas históricas. Se registran la fuente y hora de captura y se comprueba el SHA-256 de cada cuerpo antes de procesarlo. Las fechas de publicación se cotejan con el texto. Se eliminan elementos de navegación y se normaliza Unicode. Los controles de inglés, longitud mínima de 100 palabras e integridad son aproximaciones. Las reglas de entidades y eventos producen pistas. Los segmentos numerados permanecen fuera del repositorio.

Se comparan 977 capturas con 658 textos previos. Se unen coincidencias exactas, de título normalizado o expediente, coseno TF-IDF ≥ 0,85 o similitud estimada ≥ 0,80 mediante MinHash con 128 permutaciones de trigramas. El coseno ≥ 0,90 en 96 componentes latentes y las correcciones o resúmenes anuales activan revisión. Una cadena de similitudes puede fusionar eventos distintos. Las traducciones, secuelas y noticias distintas del mismo evento también pueden escapar al filtro.

Del total, 909 pasan controles iniciales, 835 pasan el filtro temático y 412 son primeros representantes. Los 423 restantes de ese subconjunto comparten grupo. Hay 312 revisiones de vínculos y 100 editoriales. Revisar fuente original, derecho de uso, fecha y hora de primera disponibilidad, eventos múltiples, traducciones, exposición previa, probabilidad de inclusión y separación temporal antes de aplicar la puerta de admisión de src/oev/eligibility.py. Ninguno ha sido admitido. No se suman las diez familias pendientes del lote anterior. Las 105 candidatas de 2025–2026 son federales. Se necesitan fuentes contemporáneas comparables en todos los cortes. La fecha de captura impide inferir disponibilidad histórica para VaR.

## Cuatro alternativas de selección

S conserva diez celdas de igual peso, una de NE y otra de grado exacto con evidencia por dimensión. Las salidas inválidas y remisiones no ganan crédito. NE exige motivo y queda fuera de toda distancia ordinal. Un denominador vacío suspende la comparación. Desempates exactos por costo medido por documento, latencia p95 e identificador. Las 45 diferencias se estimarán por familia con 10.000 remuestreos pareados, IC del 95 %, contraste centrado, Holm y sensibilidad temporal con bloques de 1, 2, 4 y 8.

| Diseño | Presupuesto D2 en pares modelo-documento | Alcance y riesgo |
|---|---|---|
| A | 10n | Holm en 45 pares. Preserva el panel, con alto costo. |
| B | 10f + 3(n−f), f = piso(n/3) | El primer tercio retiene tres, con desempate aleatorio sólo en simulación. Holm entre tres pares en datos nuevos. La eliminación inicial puede perder al mejor. Sin soporte se detiene. |
| C | 10n | Cribado barato y segunda fase aleatoria por estrato. Razones de sumas ponderadas para cada celda. Un indicador mal calibrado puede aumentar la varianza. |
| D | 10n como máximo | Dos análisis a mitad y al final, Holm al 2,5 % por análisis. Se detiene si un líder supera a todos. Las miradas adicionales invalidarían esta garantía. |

C supone un estrato observable del 20 %. Con prevalencia p por dimensión se simula h = min(4p, 0,70) y l = (p−0,2h)/0,8. Neyman asigna n_j proporcional a W_j σ_j para costos iguales, o W_j σ_j dividido por la raíz del costo unitario. La varianza de planificación es proporcional a la suma de q/p² + (1−q)/(1−p)² por dimensión, con q igual a h o l. En el escenario escaso se asigna cerca de 44 % al estrato alto. Se pondera cada familia por W_j/n_j. El supuesto de enriquecimiento conocido es optimista. Un suplemento de conveniencia sin probabilidades conocidas debe analizarse aparte del panel representativo.

En D, para intervalos simultáneos conservadores usar nivel individual 1−0,05/(2×45) en las dos miradas prefijadas con intervalos marginalmente válidos. No se simularon secuencias de confianza continuas. Nueve contrastes frente a un control reducen multiplicidad pero no identifican necesariamente al mejor. No inferioridad exige margen económico externo, dirección y control prefijados. No se ha adoptado ninguna de estas modificaciones.

## Cómo leer las simulaciones

En [designs.csv](../../results/feasibility/designs.csv) hay 5.000 repeticiones por escenario, efecto y tamaño. Los tamaños comparten trayectorias. Las familias y dimensiones se simulan independientes. Prevalencia numérica uniforme de 30 % o vector (2, 5, 40, 20, 30) %. Las probabilidades de acierto son 65 % en NE y 35 % en grado con respaldo. El 60 % de los ensayos se comparte entre sistemas. Un candidato convierte una fracción de sus errores en aciertos para aumentar ambas tasas en 0, 5, 10 o 15 puntos.

La aproximación normal usa la varianza nula conocida de discordancia 0,4 × 2 × 0,65 × 0,35, multiplicada por la suma de los pesos individuales normalizados al cuadrado en cada celda y dividida por 100. FWER es la probabilidad de al menos un rechazo bajo nula completa. Potencia exige al líder real superar a todos los rivales retenidos con ajuste y diferencia observada superior a 0,02. No se contrasta una nula de margen 0,02. El fallo operativo incluye falta de soporte. El error Monte Carlo máximo es 0,71 puntos porcentuales. En el escenario escaso a n=100 el contraste D3 alcanza 6,38 % de error tipo I. La aproximación necesita validación con el procedimiento registrado.

[grid.csv](../../results/feasibility/grid.csv) informa el primer punto con 80 % marginal. Para cinco puntos de ventaja, A exige 500 y 150 en el escenario uniforme, 2.300 y 700 en el escaso. B reduce el primer valor uniforme a 400 y C el escaso a 1.200. La columna D3 representa un único par fijo, sin multiplicidad ni selección en prueba. El protocolo completo de rivales puede exigir más. No son garantías conjuntas ni sustituyen las simulaciones previas de 700/400 y 1.600/700 con otra dependencia. La potencia de las dos fases independientes sería el producto de las potencias condicionales si se mantienen los supuestos.

La probabilidad condicional de conservar ambas clases en B remuestreos ordinarios es [1−(k/n)^n−(1−k/n)^n]^B. Promediando sobre k binomial se obtiene una cota superior para todas las dimensiones. Para p=0,02 y B=10.000, [support.csv](../../results/feasibility/support.csv) da 9,41 % a n=300. No eliminar réplicas vacías ni reemplazarlas por ceros.

## Piloto de 300 familias como máximo

Propuesta exploratoria pendiente de aprobación. Reservar 100 familias de desarrollo distintas de las 100 de D2 y las 100 posteriores de D3. En desarrollo separar 60 para ajuste, 20 para hiperparámetros y 20 para calibración, sin repetir eventos. Son presupuestos tentativos, sujetos a soporte. Dos lecturas deben delimitar episodios, segmentos, dimensión, evidencia suficiente, grado condicional, contraejemplos y contradicciones con adjudicación ciega posterior. No propagar etiquetas del documento a episodios. Registrar identidad del evaluador y ayuda de IA. Si repite la misma persona, documentar concordancia intraevaluador y separación.

Comparar en D2 los diez modelos congelados. Tras fijar el candidato de trabajo, ajustar el OEV sólo con desarrollo y congelar transformaciones y umbrales antes de D3. Reutilizar las mismas propuestas del modelo en todas las ablaciones A0–A5. Conservar las ocho comparaciones secundarias de incrementos y retiradas con Holm. En D3 estimar la diferencia pareada de S junto con cobertura, fidelidad, alucinaciones, Macro-F1, calibración y error ordinal condicionado. Con este presupuesto los resultados son descriptivos y no justifican proclamar un ganador.

## Auditoría sintética del verificador

La regresión ordinal logística es un modelo acumulativo. Se incluye probit como segundo enlace, CORAL con pendientes compartidas y umbrales ordenados, CORN y el prototipo. Véase la [bibliografía](../oev/literature.csv). La integración de procedencia, episodio, gravedad, contradicción y revisión es la propuesta que se debe evaluar. Los enlaces, productos condicionales y ajuste de temperatura tienen antecedentes. No se atribuye novedad a cada pieza.

Cinco semillas, cuatro atributos, 800 episodios de ajuste, 200 de calibración y 1.000 por condición. El ajuste sin penalización alcanzó el límite de iteraciones. El diagnóstico con 32 unidades añade penalización cuadrática de 0,001 al ajuste condicional para CORN y OEV. Se conserva intacto el original. Ante grados ausentes se detiene el ajuste. La contradicción sintética cambia el objetivo a NE sin entregar el indicador salvo en la sensibilidad con oráculo. No prueba detección real de contradicciones ni agregación multiepisodio. Se perturban rasgos o se invalidan extracciones y se alteran prevalencias y umbrales.

Los productos de factores en [0,1] no pueden crecer al añadir factores. Todos los ensayos preservaron ese orden. La decisión usa el umbral 0,5 y revisión por distancia inferior a 0,10. ECE usa la clase de mayor masa y diez intervalos entre extracciones válidas, incluso revisadas. Esa clase puede diferir de la decisión por umbrales. En la base CORN obtiene 43,06 % de aciertos y el OEV 22,74 % con 36,96 % de cobertura. Comparar a igual cobertura en desarrollo antes de atribuir el efecto a la arquitectura.

## Carga y reproducción en CPU

[budget.csv](../../results/feasibility/budget.csv) ofrece máximos programados y designs.csv medias con parada. En whole se presupuestan n en cada etapa D2 y D3 y 100 en desarrollo, once cargas de cinco minutos. Se reservan 1.024 tokens de instrucción y 1.024 de generación en 4.096, con 128 de solapamiento, 1,5 tokens por palabra y 768 generados por ventana. La mezcla de fuentes domina el costo. Con 160 palabras/minuto y diez minutos por formulario se suman 493,57 horas para 600 lecturas. Dos episodios por dimensión a dos minutos cada uno en dos pasadas de desarrollo añaden 66,67 horas. No incluye traducción, adjudicación ni pausas.

Supuestos A100 y L4 de 650/240 tokens por segundo de entrada y 20/8 de salida, respectivamente. Tasas históricas de referencia de 9,59/2,73 unidades por hora, margen de 25 %. Los rendimientos observados de modelos menores se separan en reference.csv. La memoria presupone seis GB adicionales y 20 % extra de pesos cuantizados. La velocidad relativa supuesta en 8 y 4 bits es 0,85 y 0,70. Verificar antes de ejecutar. Cuantizar puede modificar el orden, la calibración y la precisión. Fijar una política común y evitar cambiar sólo M5 para encajar en L4. No se abrió Colab.

Desde la raíz, ejecutar en un entorno de reproducción con NumPy, SciPy, pandas, scikit-learn, Matplotlib, pytest, datasketch, requests, BeautifulSoup y python-dateutil. Los comandos regeneran tablas, por lo que se recomienda un entorno de prueba limpio.

~~~sh
export OPENBLAS_NUM_THREADS=1
python -m src.feasibility.power
python -m src.feasibility.stress
python -m src.feasibility.budget
python -m src.feasibility.figures
python -m pytest -q tests/feasibility tests/oev tests/financial_corpus tests/reference_expansion
~~~

Para repetir la adquisición, usar python -m src.feasibility.harvest RUTA_PRIVADA/frame2 y luego python -m src.feasibility.extract RUTA_PRIVADA/frame2 RUTA_PRIVADA/corpus_btc_v1.csv con los insumos históricos autorizados raw, frame.csv y oev_sources en el directorio padre. No se distribuyen las capturas, registros individuales ni archivos privados. Los índices en vivo pueden cambiar. La reproducción pública desde agregados no certifica cada captura original.
