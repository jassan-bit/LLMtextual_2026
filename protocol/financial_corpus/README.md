# C2 · Calibración retrospectiva

Desde la raíz, ejecutar python -m src.financial_corpus.panel RUTA_CSV para auditar la versión original. Solo al constituir un nuevo registro se proporciona una carpeta privada inexistente como segundo argumento. Conservar las claves fuera de Git. Para las simulaciones usar python -m src.financial_corpus.power y para las figuras python -m src.financial_corpus.figures. Verificar con python -m pytest tests/financial_corpus tests/reference_expansion. La reproducción privada del bloque anterior usa python -m src.financial_corpus.stats RUTA_PRIVADA. No divulgar los manifiestos.

## Resultados del primer bloque de calibración

La lectura A de siete boletines de calibración quedó cerrada con 35 decisiones, 25 de evidencia insuficiente y diez de riesgo bajo. Las últimas tres fichas incluyen pasajes adaptados. B sigue pendiente. Las lecturas del piloto histórico no constituyen un segundo juicio independiente sobre estos documentos.

|   grade |   M |   C |   L |   R |   U |
|--------:|----:|----:|----:|----:|----:|
|      -1 |   7 |   7 |   2 |   6 |   3 |
|       0 |   0 |   0 |   0 |   0 |   0 |
|       1 |   0 |   0 |   5 |   1 |   4 |
|       2 |   0 |   0 |   0 |   0 |   0 |
|       3 |   0 |   0 |   0 |   0 |   0 |

## Limitaciones de Bitcoin Optech

El resumen anual contiene referencias a 19 boletines del mismo año, tres del propio bloque. Son indicios de solapamiento. El resumen cuenta para la cobertura descriptiva. Para inferencia habría que identificar cada episodio y agrupar menciones relacionadas o excluir la recapitulación según una regla previa.

## Ampliación del corpus financiero

Se examinaron 384 identificadores únicos de noticia de 2023 y 2024 en el archivo original. El inventario de descubrimiento contiene 360 registros del agregador CDA y 24 comunicados del Departamento de Justicia de EE. UU. Se recuperaron del archivo 24 cuerpos en inglés. El inventario no representa 384 artículos utilizables.

| fuente_id   |   year | reason     |   count |
|:------------|-------:|:-----------|--------:|
| CDA         |   2023 | metadata   |      91 |
| CDA         |   2024 | metadata   |     269 |
| DOJ         |   2023 | admitted   |       5 |
| DOJ         |   2023 | incidental |       2 |
| DOJ         |   2023 | related    |       2 |
| DOJ         |   2024 | admitted   |       8 |
| DOJ         |   2024 | incidental |       1 |
| DOJ         |   2024 | related    |       6 |

## Registro de nuevas fuentes documentales

Se revisaron siete enlaces institucionales adicionales. El registro conserva las URL de la SEC, el DOJ, el regulador de Nueva York y la Reserva Federal. Los textos sobre instituciones con exposición a varios activos requieren comprobar el vínculo específico con Bitcoin. Ninguno se sumó al recuento local. Las fechas editoriales no demuestran disponibilidad histórica.

## Criterios de elegibilidad

Cada registro requiere texto completo, permiso, vínculo con BTC, día editorial, fuente, versión, precedencia dentro de su familia y pertinencia sustantiva. El producto de los ocho indicadores debe ser uno. Su media describe la integridad del registro. Una suma alta no compensa un veto. La predicción financiera exige además prueba de captura anterior al pronóstico.

## Taxonomía de acontecimientos financieros

Los estratos de búsqueda describen mercado, obligaciones de contraparte, ejecución y liquidez, actuaciones jurídicas, desenlaces económicos abiertos y un grupo general. Una demanda puede referirse a varias exposiciones. El estrato no establece gravedad ni sustituye la lectura de las cinco dimensiones.

## Detección de duplicados y noticias sindicadas

Se normalizan mayúsculas, espacios y Unicode antes de calcular SHA-256. Se comparan titulares con titulares y comunicados con comunicados. El coseno TF-IDF de palabras y bigramas usa un umbral de 0,85. MinHash usa 128 permutaciones y umbral de 0,80 sobre trigramas de palabras. Hay 384 entradas normalizadas distintas y 383 grupos superficiales. Revisar también los casos que no comparten vocabulario.

## Agrupamiento de familias económicas

La revisión editorial vincula comunicados sobre el mismo procedimiento, incluidas imputaciones y sentencias posteriores. Los 24 cuerpos corresponden a 16 grupos de casos provisionales. Ocho relatos adicionales no entran como observaciones separadas. Tres casos presentan vínculos incidentales. El resto se limita a desarrollo. Ningún grupo se certifica como independiente de todo acontecimiento futuro.

## Muestreo financiero estratificado

La semilla 1701 determina el sorteo de 60 titulares por estrato de búsqueda y el orden de lectura. Los topes para cuerpos elegibles son ocho por tema y tres generales. El cupo incompleto se deja abierto. El muestreo es intencional y no permite estimar prevalencias poblacionales. No se usaron salidas de modelos ni rendimientos posteriores.

| stratum   |   admitted |   incidental |   metadata |   related |
|:----------|-----------:|-------------:|-----------:|----------:|
| C         |          1 |            0 |         60 |         0 |
| G         |          3 |            0 |         60 |         3 |
| L         |          0 |            0 |         60 |         0 |
| M         |          1 |            0 |         60 |         0 |
| R         |          8 |            3 |         60 |         5 |
| U         |          0 |            0 |         60 |         0 |

## Construcción del segundo bloque de calibración

Se fijaron 13 representantes de casos antes de iniciar la lectura. Cinco son de 2023 y ocho de 2024. Se agrupan en bloques de cinco, cinco y tres. El orden de B es diferente. Faltan 30 documentos para el objetivo de 43 adicionales. No se sustituirán los documentos según la etiqueta que reciban.

## Sistema de formularios bilingües

Cada ficha presenta un título y segmentos estables. El original en inglés prevalece sobre la traducción. La primera ficha financiera conserva 34 segmentos. Las justificaciones deben identificar la exposición y el hecho o dato faltante. Revisar importes, condicionales y negaciones antes de cerrar cada ficha.

## Auditoría de las anotaciones humanas

Los registros de A y B se cifran por separado con AES-GCM. Cada revisión conserva fecha UTC y huella de la entrada anterior. Al reanudar se verifica la secuencia y se toma la última revisión por identificador. El control de formato no adjudica decisiones. La segunda lectura requiere consentimiento y el mismo texto, sin acceso a la primera.

## Medición de la cobertura de evidencia

La proporción de decisiones con grado fue 10/35 en el primer bloque frente a 23/85 en el piloto A. Los denominadores pertenecen a bloques distintos y pueden compartir episodios. Mercado y contraparte carecen de ejemplos graduables en el primer bloque, por lo que S completo está indefinido.

## Diversidad y concentración de etiquetas

Para frecuencias relativas p se utiliza la entropía en bits −Σ p log₂ p, omitiendo ceros, y se divide por log₂ 5 para normalizar. El índice de concentración es Σ p². El primer bloque arroja 0,8631 bits, 0,3717 y 0,5918 respectivamente. Estos indicadores incluyen −1 como clase nominal. No hay todavía estimaciones para las 50 lecturas previstas.

## Eficiencia estadística de la anotación

Los 13 documentos suman 8.657 palabras y 65 decisiones por lector. A 10–20 minutos por documento se estiman 2 h 10 min a 4 h 20 min por lector. Es un supuesto. Registrar minutos efectivos en el primer bloque y revisar soporte de clases sin consultar predicciones. Para reducir carga se propone revisar factibilidad tras cinco y diez documentos, conservando todos los casos. No detener por significancia.

## Simulaciones de potencia para el criterio S

S promedia las cinco dimensiones y asigna igual peso a aciertos en referencias insuficientes y aciertos de grado con respaldo verificado. Se simularon 2.000 paneles por escenario, con probabilidades base de éxito de 0,65 y 0,35 respectivamente. Las ganancias de 0, 0,05 y 0,10 se aplican a ambos estratos. Se comparten sorteos entre sistemas con probabilidad 0,20 o 0,60. La dependencia utiliza un componente común entre dimensiones y pares de familias contiguas. Se recalculan los diez denominadores. Se usa un error estándar por pares y un umbral bilateral de 0,05 dividido por el número de contrastes, además de una diferencia observada superior a 0,02. La ausencia de soporte cuenta como fallo. No se simula la victoria conjunta ni la regla completa de Holm.

La tabla presenta la frecuencia de superar el criterio individual con una mejora de 0,05, probabilidad compartida de 0,60 y 14 contrastes. En even la probabilidad de grado es 0,30 en cada dimensión. En rare es 0,02, 0,05, 0,40, 0,20 y 0,30.

|   n |   even |   rare |
|----:|-------:|-------:|
| 100 | 0.1705 | 0.1205 |
| 150 | 0.283  | 0.1545 |
| 200 | 0.4    | 0.195  |
| 250 | 0.521  | 0.234  |
| 300 | 0.618  | 0.2725 |
| 400 | 0.796  | 0.342  |
| 500 | 0.909  | 0.406  |
| 700 | 0.9815 | 0.536  |
| 900 | 0.997  | 0.669  |

## Limitaciones y próximos experimentos

Las fuentes admitidas en este bloque siguen concentradas en comunicados judiciales. Para ampliar, buscar informes con precios comparables, obligaciones, ejecución de retiros y resoluciones documentadas. Verificar elegibilidad sin mirar etiquetas. Mantener las reservas históricas protegidas. Antes de fijar D2 o D3 se necesitan lectores independientes, cobertura de ambos estratos por dimensión y una simulación del diseño conjunto.