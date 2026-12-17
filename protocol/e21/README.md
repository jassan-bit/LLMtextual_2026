# E2.1 · Criterio conjunto y dependencia documental

Corte del 17 de diciembre de 2026, base 9838634d971d7d62bdda2755907105cc666e4328. Esta extensión exploratoria fija una propuesta antes de inferir. Cualquier cambio de panel o hipótesis requiere aprobación y nueva versión. Se mantienen [E2](../e2/README.md) y [la selección](../route63/selection_v3.md). No hay salidas E2 ni entrenamiento de modelos lingüísticos.

## Custodia

El [inventario previo](../../results/e2/checks.json) registra 174 filas de V1 y 87 respuestas reproducidas en V2. Para V3.1 y V4-B se cotejó cada objeto de los dos árboles sellados con su identificador Git de contenido. [custody.json](../../results/e21/custody.json) da el SHA-256 del JSON ordenado de rutas y SHA-256 de objetos. Las reservas, resultados y metadatos suman 176 y 350 objetos para 87 y 174 solicitudes. Es una comprobación de bytes. La autenticidad de las etiquetas cifradas sigue sin verificar.

Los seis hashes D1 corresponden a A, registros, paquete B, enlace, formularios y compuerta. La presencia del paquete B no acredita respuestas. No se localizaron las tres claves originales en este entorno. Los formularios fuente se pudieron procesar por separado. El número de 250 calificaciones procede del registro anterior y no se recontó. Sin el material original no se puede autenticar la asociación ni recuperar el contenido. No abrir A para preparar B.

En Windows buscar por nombre A.key, B.key y link.key en Descargas, almacenamiento privado y copias originales. Si existe un sobre RSA anterior, localizar también su clave privada correspondiente en el equipo del custodio. Mantenerlos fuera del repositorio. En una terminal local con Python y cryptography, desde la raíz, el custodio puede usar el siguiente comando sustituyendo la carpeta de ejemplo.

~~~powershell
py scripts/oev_recovery.py verify results/d1 "C:\Custodia\D1"
~~~

El verificador comprueba etiquetas sin interpretar respuestas. Si pasa, el modo wrap permite proteger las tres claves con una clave pública RSA del custodio. El modo restore exige el sobre y la clave privada original. Una nueva pareja no abre un sobre anterior. Para E1 localizar por separado el secreto original usado en la campaña. En ausencia de recuperación, sólo con autorización expresa se podría transcribir una exportación íntegra original, verificar identificadores, fechas, segmentos y literalidad por duplicado y registrar diferencias en un archivo derivado. Conservar los cifrados históricos. Si la permutación se pierde, cualquier nueva aleatorización exige otra versión identificable.

Por enmienda D1 del 17 de diciembre de 2026, mantener B cerrada hasta petición expresa del investigador, sin espera mínima. Documentar el intervalo efectivo. El mismo investigador repetirá la lectura sin consultar A. A recibió asistencia de IA y revisión humana. Usar una conversación sin respuestas ni memoria de A y registrar cualquier exposición en el control de eventos. Preferir otro revisor de relaciones o posponer la inspección de los fragmentos hasta cerrar B. Declarar posible recuerdo y documentar por separado la asistencia en B.

## Adjudicación de contenido

Se recuperaron 17 fuentes inglesas de E1 y se cotejó la extracción de 50 PDF en blanco. Las fechas OP de E1 son las del inventario, no prueba del instante público. El [registro de relaciones](../../results/e21/relations.csv) conserva las 84 alertas (67 externas y 17 internas), los 17 cotejos adicionales del anuario con E1, cuatro con sus vecinos y un posible solapamiento agregado. Se identifica cada par por los documentos y segmentos y se compromete el texto con SHA-256 de ambos segmentos unidos por salto de línea. La columna original indica pertenencia a las 84. peak localiza el máximo coseno de oraciones con TF-IDF de unigramas y bigramas. Este máximo puede señalar una plantilla aunque otro segmento contenga el episodio decisivo. Los recuentos de importes y nombres son coincidencias de patrones, no resolución de identidad.

- A denota duplicado. Versiones y traducciones del mismo original obligan a unión. No se encontró duplicado completo.
- B denota repetición de contenido de un episodio y C actualización sustantiva. Se agrupan ambos por precaución, incluso si la actualización es técnica. No se atribuye identidad de obligaciones financieras sin partes, objeto y fecha compatibles.
- D designa antecedente secundario, E tema común, F plantilla o aviso, G independencia sustentada y H duda abierta. Las clases D a F no implican unión automática ni demuestran independencia.
- Las 72 F, dos B, siete C y tres D iniciales son dictámenes de cribado asistido por IA. El resumen anual comparte diez episodios detectados con E1 y seis con D1. No se adjudicó exhaustivamente cada acontecimiento secundario de las 2.075 parejas. Las coincidencias F de Optech se refieren a secciones de publicación recurrentes. En las tres F regulatorias difieren las partes u operadores y el procedimiento. Las coincidencias institucionales carecen de un nexo contractual identificado.
- Los vínculos B/C alcanzan directamente a seis documentos D1 frente a E1. Otro tiene antecedente D y pertenece a la familia del resumen. Se excluye el grupo completo por cautela. Dos relaciones H quedan pendientes. El registro vincula ASMap reproducible con una operación de comparación, y un informe agregado sobre cajeros con una denuncia individual. El informe carece de identificadores que permitan atribución individual. Mantener H si faltan datos.
- Formulario de revisión en privado por par: identidad, actualización, antecedente, tema distinto o indeterminado, con segmento y fundamento. Registrar revisor, fecha y asistencia. La salida de esta revisión no cambia retrospectivamente los resultados.

La [incidencia](../../results/e21/incidence.csv) representa documentos y episodios, con etiquetas de relación por par. Los nodos de episodio son aproximados. Proyectar sólo B y C en D1 da 44 componentes, frente a 48 por enlace completo y 48 por promedio con distancia binaria y corte 0,25. El agrupamiento comunitario puede partir aristas obligatorias. El de entidades y fechas confundiría comunicados independientes de una agencia y separaría actualizaciones tardías. No se adoptaron esos dos métodos. La agrupación conservadora añade el posible caso agregado y deja 43 grupos. Para tamaños m, correlación intragrupo común r y varianza homogénea, n efectivo = n² / [(1−r)n + r Σm²]. Se informa el extremo r=1, no una estimación empírica de r.

## Propuesta fija de paneles

|Panel|Documentos|Grupos|Equivalente|Segmentos|Ventanas|Solicitudes|Máximo de decisiones|
|---|---:|---:|---:|---:|---:|---:|---:|
|FULL y ROBUST|50|43|26,60|1700|59|354|1500|
|CLEAN|41|41|41|886|41|246|1230|
|DOMAIN|43|42|41,09|942|43|258|1290|
|TEMPORAL candidato|10|4|1,92|829|19|114|300|

CLEAN excluye 001–007, 008 y 027. Es la propuesta principal para transferencia a agencias. No demuestra generalización temporal ni representa mercados completos. FULL conserva la ponderación documental. ROBUST usa los mismos datos y pondera por familia como sensibilidad separada. DOMAIN excluye Optech. TEMPORAL aplica fecha posterior al 26 de octubre de 2024 y queda condicionado a probar disponibilidad temporal. Tres candidatos temporales sobreviven al filtro CLEAN. No hay certificación universal de independencia. Antes de validar un ganador se necesita otra muestra con familias separadas de desarrollo y selección. No adaptar prompts, pesos ni umbrales con estos resultados.

El filtro reuse selecciona vistas de una misma tabla única de ventanas por documento, modelo y configuración. Exigir cierre íntegro antes de filtrar. No sumar presupuestos anidados. [cost.csv](../../results/e21/cost.csv) y [budget.csv](../../results/e21/budget.csv) incluyen horas, referencia y salida de 2048 tokens, por modelo y por uno o tres arranques de cinco minutos por modelo con margen de 25 %. L4 supone 2,5 veces el tiempo y no está habilitada. Falta medir B2 y B3. El bloqueo del cuaderno, el esquema y la reserva previa se mantienen. Una reserva huérfana detiene el flujo. La liberación normal aparece en el código, una excepción en el entorno real aún requiere comprobar cierre y gasto. Antes de operar se requieren versiones exactas, acceso a revisiones, claves, rama prevista, saldo, tope nuevo y autorización.

## Inferencia

Conservar H1 a H6 y sus familias de multiplicidad de E2. Para el criterio por documento remuestrear familias completas y todas sus dimensiones juntas con 10.000 extracciones, recalculando denominadores y anotando fracción indefinida. Usar el módulo src.e2.stats. No convertir ausencia en grado. Los siguientes experimentos son diagnósticos específicos, no garantías sobre todas las hipótesis.

- inference.py simula 10.000 muestras por combinación de 4, 41, 42 y 43 grupos, independencia, soporte del 5 % o shocks duplicados contiguos y diferencia de 0 o 0,15. La discordancia binaria vale 0,30. McNemar bilateral es exacta con signos equiprobables independientes condicionados a discordancias. La inversión por familia coincide para unidades binarias. Con shocks duplicados se retiene un representante por bloque conocido. Holm_first_3 muestra sólo el umbral inicial de tres pruebas. Wilson cubre la probabilidad condicional entre discordancias.
- Los intervalos percentiles, por dos estratos fijos y bloques contiguos de tamaño dos se comparan con BCa mediante 399 sorteos internos comunes por escenario para reducir cómputo. BCa excluye aceleración degenerada. La prueba wild usa signos de Rademacher bajo la nula y exige simetría e independencia de unidades. No usarla ingenuamente con dependencia. Los intervalos de simulación son diagnósticos y no reducen las 10.000 extracciones del análisis futuro. El mínimo detectable se calcula por suma binomial exacta en incrementos de 0,01. Cuatro grupos no alcanzan el umbral. El error estándar Monte Carlo máximo en 10.000 réplicas completas es 0,005.
- joint.py simula otras 32 celdas de 10.000 muestras con cinco dimensiones correlacionadas. Bajo H1 idealizada, acierto de ausencia 0,70 y conjunto 0,30 o 0,50. Promedia límites exactos de Clopper–Pearson con Bonferroni entre diez estratos. La protección simultánea depende de unidades independientes y es muy conservadora. En 41 grupos con 95 % de ausencia, bajo igualdad, faltó al menos un denominador en 41,02 % de muestras. Con prevalencia 40 % una mejora de 0,10 no produjo rechazos en las 10.000 réplicas independientes. No se justifica afirmar equivalencia por falta de significación.

## OEV-V3

Para cada dimensión y texto x, una acción numérica elige grado g y segmento s. Sea V la validez de la respuesta elegida. La utilidad es P(Y=g,V=1|x) dividida por 2(1−π). La alternativa NE usa P(Y=NE,V=1|x) dividida por 2π. Sólo con razón NE siempre válida se reduce su numerador a p_NE. La pérdida es el peso del estrato verdadero por uno menos el indicador de éxito válido. Su esperanza equivale a uno menos el criterio poblacional. Condicionar en x y maximizar separadamente prueba optimalidad para acciones sin restricciones conjuntas y prevalencias interiores conocidas. Con empates usar el primer índice.

Al insertar y restar las dos utilidades estimadas, el arrepentimiento queda acotado por dos veces el máximo error de utilidad esperado. Con ambas prevalencias en [ε,1−ε], la cota es E(error máximo de numerador)/ε + E|π estimada−π|/ε². Si ambos términos convergen a cero hay consistencia de valor dentro del conjunto recuperado. No se garantiza recuperar una cita ausente. La calibración marginal de grados deja sin identificar la validez condicional. La búsqueda con cuatro grados y K segmentos cuesta O(4K) tras codificar. Los resultados de decisión y costos son clásicos. La hipótesis aplicada es vincular la cita al episodio, la gravedad, la explicación de ausencia y una regla auditable del criterio registrado.

trial.py separa soporte, colas, temperatura, validez logística con contradicción observada, prevalencia suavizada, utilidad, selección de cita y revisión. La contradicción es un indicador sintético suministrado. No se entrenó un detector textual. Se asume validez compartida entre grados y razón NE perfecta. El indicador Sproxy es sintético. La revisión perfecta a costo 0,55 se aplica por separado con pérdida unitaria de error y cero crédito automático si se remite.

En cada una de 20 semillas se prueban prevalencias objetivo 5, 10, 20, 40, 60, 80 y 95 %, tamaño reducido, ruido y nueve perturbaciones. Las cinco dimensiones comparten factores. Hay 160/80/80/300 documentos de entrenamiento, calibración, validación y prueba. La muestra pequeña usa 32 para aprender. Los métodos convencionales usan la regla acumulativa del estudio anterior como referencia nativa. El modo, la clasificación al 70 % y la utilidad igualan mecanismos concretos. Los tiempos son diagnósticos de ejecución compartida, no latencias aisladas. Brier, NLL y ECE miden probabilidades de clase. MAE, RMSE y kappa excluyen NE y remisiones. El riesgo selectivo incorpora validez. El experimento multi usa dos vistas correlacionadas del mismo estado. V3 obtiene 0,5822 por máximo, 0,5579 por noisy-OR, 0,5948 con atención fija y 0,6057 con mezcla uniforme. No equivale a entrenar una red MIL jerárquica.

A0 renormaliza las colas sin puerta en la decisión. A1 activa la puerta. A2 añade validez, A3 temperatura, A4 prevalencia, A5 contradicción y A6 revisión. A7 busca dos citas con revisión. full usa V3 sin remisión. El contraste de interacción cruza validez y prior. Los intervalos de diferencias medias son percentiles puntuales de 10.000 remuestreos de semillas. Holm controla 13 pruebas de signos de dirección, no de magnitud media. [Matriz bibliográfica](literature.csv) con inventario heredado y fuentes nuevas. Los DOI no confirmados se dejan abiertos. No se atribuyen cuartiles ni prioridad científica.

## Reproducción en CPU

En un entorno de reproducción desechable con las versiones de [preflight.json](../../results/e21/preflight.json), ejecutar desde la raíz. Se regeneran las salidas sintéticas locales, incluidos tiempos variables. La distribución pública contiene agregados. Los comandos de cotejo de fuentes requieren los insumos privados sin respuestas descritos en E2.

~~~bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m src.e21.trial
python -m src.e21.inference
python -m src.e21.joint
python -m src.e21.plots
python -m pytest -q tests/e21 tests/e2 tests/test_v4b.py tests/test_v4b_budget.py tests/test_v31_preflight.py
~~~

Con insumos autorizados ejecutar src.e21.preflight y src.e21.links como módulos con la ruta privada externa. src.e21.integrity consulta exclusivamente los dos commits históricos. El libro se compila con scripts/build_book_v4b.py y la edición anterior de 200 capítulos como argumento --previous. El PDF incluido conserva la edición pública anterior.
