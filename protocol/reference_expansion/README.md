# Ampliación de referencias

## Limitaciones del conjunto piloto

De 85 decisiones por lectura solo 23 en A y 22 en B fueron graduables. Todas tenían grado 1. La ausencia de 0, 2 y 3 impide estimar su sensibilidad. Los 17 boletines siguen en D0 y las 522 inferencias permanecen cerradas.

## Auditoría de disponibilidad documental

La huella del CSV coincide con el registro original. Las 135.940 versiones representan 125.897 identificadores de noticia y 135.858 huellas textuales. Hay 10.043 versiones adicionales. De las 815 con cuerpo permitido, 779 tienen corte temporal. En inglés quedan 224 historias únicas y 219 grupos de similitud. El filtro temporal admite 189 y el calendario original admite 186. El campo dated identifica 20.967 marcas de publicación UTC, distintas de una prueba de captura histórica.

|   year |   versions |   body |
|-------:|-----------:|-------:|
|   2022 |         51 |      0 |
|   2023 |      33408 |    301 |
|   2024 |      82226 |    221 |
|   2025 |       8442 |    176 |
|   2026 |      11813 |    117 |

## Diversidad de fuentes

Bitcoin Optech aporta 189 historias completas y el Departamento de Justicia de EE. UU. otras 35 con día reportado pero sin captura histórica certificada. Para 135.125 versiones solo hay título y metadatos locales. En origen, 2.884 registros indican resumen o descripción y 99.657 mezclan cuerpo o extracto. No se conoce cuántos de estos últimos eran fragmentos. En títulos, 135.174 versiones mencionan BTC o Bitcoin o XBT y 19.751 otras monedas del diccionario, con 19.527 coincidencias compartidas. Una mención no demuestra exposición.

| fuente_id   |   versions |   stories |   body |   timed |
|:------------|-----------:|----------:|-------:|--------:|
| BS          |         25 |        25 |      0 |      25 |
| CDA         |      95756 |     95164 |      0 |       0 |
| CP          |      13614 |     13608 |      0 |       0 |
| DOJ         |         36 |        35 |     36 |       0 |
| GD          |        175 |       175 |      0 |     175 |
| KAG         |       4118 |      4103 |      0 |       0 |
| KAT         |      10947 |     10947 |      0 |   10947 |
| MOU         |        644 |       559 |      0 |       0 |
| OP          |        779 |       189 |    779 |     779 |
| WEB         |          2 |         2 |      0 |       0 |
| YAH         |       9844 |      9779 |      0 |       0 |

## Taxonomía financiera ampliada

El vector X=(M,C,L,R,U) representa mercado, crédito o contraparte, liquidez, regulación e incertidumbre económica. El código −1 separa evidencia insuficiente de los grados 0 a 3. La búsqueda léxica marca 145 de las 224 primeras versiones inglesas, incluidas 111 de Optech. Los términos pueden aparecer en contextos técnicos. Solo un lector puede confirmar el vínculo económico.

| fuente_id   |   M |   C |   L |   R |   U |   hit |   n |
|:------------|----:|----:|----:|----:|----:|------:|----:|
| DOJ         |  11 |   0 |   2 |  34 |   6 |    34 |  35 |
| OP          |  11 |   4 |  81 |  15 |  57 |   111 | 189 |

## Diseño del muestreo estratificado

Antes de sortear, consolidar versiones, traducciones y eventos. Para el componente representativo, definir estratos por periodo, fuente y género. Fusionar estratos demasiado pequeños mediante una regla previa. Sortear sin reemplazo una noticia índice por familia. Para N_h familias y n_h sorteadas, la probabilidad es n_h/N_h y el peso N_h/n_h. El estimando es la media por familia del marco elegible. Reservar por separado una muestra de desafío con términos de estabilidad, tensión, incumplimiento o sanción. No mezclar resultados ni filtrar por etiquetas observadas.

## Justificación del tamaño muestral

Para una proporción con p=0,5 y 95 % de confianza, n₀=1,96²p(1−p)/e². Se requieren 97, 196 y 385 familias para errores de 10, 7 y 5 puntos. Para estimar solo el marco cerrado de 189, la corrección N n₀/(N+n₀−1) da 65, 97 y 127. No extrapolar esa corrección a noticias futuras. Con cinco decisiones correlacionadas, el efecto de diseño aproximado es 1+4ρ. Con prevalencia de 1 %, 200 familias aportarían en promedio dos casos por dimensión y la probabilidad de ninguno sería 13,4 % bajo independencia.

## Simulaciones de potencia estadística

Se simularon 20.000 experimentos por escenario con semilla 1701. La unidad es una familia, con un acierto binario emparejado en una dimensión predefinida. Para discordancia d y ganancia δ, el número discordante sigue Bin(n,d) y las victorias condicionales Bin(m,(d+δ)/(2d)). Se aplicó una prueba exacta bilateral con alfa 0,05 y, como escenario conservador, 0,05/45. No es una simulación del criterio S ni de macro-F1. Para d=0,40 y δ=0,10 el primer tamaño ensayado que alcanza 80 % fue 400 o 700 según el escenario. Para 90 % fue 500 o 900.

|   families |      1 |     45 |
|-----------:|-------:|-------:|
|        100 | 0.3008 | 0.0318 |
|        150 | 0.4486 | 0.0746 |
|        200 | 0.5742 | 0.1318 |
|        250 | 0.6816 | 0.2016 |
|        300 | 0.759  | 0.2788 |
|        400 | 0.8748 | 0.4372 |
|        500 | 0.9387 | 0.5968 |
|        600 | 0.968  | 0.7208 |
|        700 | 0.986  | 0.8105 |
|        800 | 0.994  | 0.8837 |
|        900 | 0.9968 | 0.9302 |
|       1000 | 0.999  | 0.9577 |

Las columnas 1 y 45 indican el número de comparaciones previstas.

## Construcción de conjuntos independientes

D0 retiene 17 familias. D1 comienza con el censo de siete boletines de calibración, sujeto a revisión de episodios compartidos. Se proponen 50 familias para calibrar, 700 representativas en D2 para selección y 400 posteriores en D3 para un contraste primario. Con 90 % serían 50, 900 y 500. Son referencias de planificación. Un suplemento enriquecido de 50 familias separado de los contrastes principales sería exploratorio. Los 51 y 35 documentos de prueba históricos siguen protegidos y son insuficientes. D2 y D3 ampliados no están congelados.

## Prevención de contaminación experimental

Usar el primer corte acreditado, excluir revisiones posteriores y separar periodos por familias completas. El coseno TF-IDF de caracteres de 3 a 5 con umbral 0,85 produce grupos de similitud superficial. Revisar además entidad, operación, fecha efectiva y expediente, incluidas noticias con varias historias. Poner en cuarentena todo vínculo entre conjuntos. Congelar manifiesto, huella y reglas antes de predecir. Verificar la exclusión de noticias ya vistas y el corte de entrenamiento declarado de cada modelo. Sin acta de revisión no se presume independencia.

## Manual de anotación humana

Aplicar la rúbrica V4-B íntegra. Elegir el mayor grado acreditado por un único episodio dentro de cada dimensión. No sumar alusiones inconexas. Separar alegación, resolución, consecuencia realizada y negación. En contradicciones registrar la atribución y aceptar solo el nivel común documentado. Una celda pendiente no equivale a −1.

Ejemplos pedagógicos abreviados, sujetos a las anclas completas.

|Dimensión|−1|0|1|2|3|
|---|---|---|---|---|---|
|M|cotización aislada|comparación favorable|presión bajista atribuida|caída medida frente al cierre|caída con liquidaciones generalizadas|
|C|sin obligación identificable|devolución completa|advertencia de impago|devolución vencida|insolvencia con saldos perdidos|
|L|comisión aislada|retiro puntual|profundidad en descenso|deslizamiento observado|retiros totalmente suspendidos|
|R|sin autoridad vinculada|autorización efectiva|propuesta de la autoridad|expediente abierto|sanción material firme|
|U|duda meramente técnica|importe ya confirmado|duda sobre recuperación|dos escenarios de devolución cuantificados|incertidumbre que paraliza pagos|


## Sistema interactivo de anotación

Los siete textos suman 17.583 palabras en inglés. El primer bloque es parcial. Cada ficha muestra título, día y segmentos S001 en adelante, incluidos encabezados. Responder M, C, L, R y U con grado, citas y justificación. Para −1 se admite una lista vacía. Cada revisión crea un registro nuevo con hora UTC y huella anterior. La reanudación reconstruye el último estado por identificador. No se muestran sugerencias.

## Independencia de los evaluadores

A y B reciben órdenes distintos y archivos independientes. B requiere consentimiento, una sesión separada sin acceso al diálogo de A y un registro de exposición. No se envía el paquete hasta designar al lector. El texto puede revelar su fuente. El anonimato se refiere al identificador y a la ausencia de respuestas de otros lectores. La traducción se usa como apoyo y se contrasta con el original.

## Concordancia entre evaluadores

Calcular acuerdo nominal y de puerta, kappa nominal, kappa con pesos lineales y alfa nominal y ordinal de Krippendorff. Las métricas de gravedad se restringen a pares graduables por ambos lectores. Informar denominadores, matrices y resultados por dimensión. Remuestrear 10.000 veces familias completas para los percentiles 2,5 y 97,5. Si alguna réplica es indefinida, publicar el conteo y omitir ese intervalo. No hay todavía dos lecturas nuevas.

## Adjudicación de desacuerdos

Cerrar y sellar A y B antes de comparar. Una tercera persona registra primero su decisión sin acceso al modelo y después revisa desacuerdos de evidencia o grado. Conservar el registro J, las dos versiones originales y el motivo del arbitraje. Los casos sin resolución quedan pendientes y no se convierten en −1.

## Control de calidad del conjunto de referencia

Controlar cobertura por fuente y clase, familias duplicadas, identificadores de evidencia, registros incompletos y modificaciones. Si faltan categorías, ampliar el marco antes del siguiente estudio. Nunca descartar textos de prueba según el resultado. El avance actual es de cero anotaciones nuevas. El paso inmediato es completar el primer bloque de desarrollo.

[Manual](manual.md) · [Candidatos sin incorporar](candidates.csv)
