# Decisión sobre la ampliación
## 01   Recomendación ejecutiva
CONDITIONAL GO para construir el marco de muestreo. NO-GO para iniciar inferencias confirmatorias. La decisión inmediata es si se acepta como límite de factibilidad un piloto escalonado de 100 + 50 familias. No se ha admitido ningún texto nuevo ni se han solicitado formularios.
La primera etapa requiere 100 documentos de episodios distintos, elegidos al azar dentro de un marco definido. Solo se añadirían 50 casos dirigidos si la auditoría confirma un conjunto disjunto y viable. El objetivo es medir disponibilidad, rendimiento del cribado y carga humana antes de fijar la muestra definitiva.
## 02   Qué se observó en D1-R1-ADJ-v1
|Dimensión|NE|0|1|2|3|Grados|
|Mercado|49|0|1|0|0|1|
|Contraparte|29|0|0|4|17|21|
|Liquidez|50|0|0|0|0|0|
|Regulación|6|0|9|15|20|44|
|Incertidumbre|35|0|15|0|0|15|
|Total|169|0|25|19|37|81|
Se verificaron la referencia cifrada, la cadena de adjudicación y los manifiestos de D1. Las 54 revisiones y las 196 coincidencias conservadas dan 250 decisiones. D1 comprende 50 textos y 44 familias provisionales. El 32,4 % tiene grado numérico. Ninguna dimensión contiene normalidad explícita adjudicada como cero.
El 90 % de acuerdo anterior a la adjudicación mide repetibilidad de una misma persona. El intervalo global de 17 h 29 min, exposición previa, reconstrucción histórica de A y asistencia de IA limitan la interpretación. Las lecturas y sus justificaciones se conservan sin cambios.
## 03   Por qué la evaluación queda abierta
S = (1/10) Σd (A_NE,d + A_grado,d). Cada cociente exige su propio denominador. El primero mide NE con justificación válida y el segundo exige grado exacto con evidencia verificada. Solo nueve de diez denominadores son positivos. Un único caso numérico de mercado determina por sí solo hasta 0,10 de S. No hay tasa numérica de liquidez en ningún subconjunto de D1.
El control ideal de NE constante vale 0,5 únicamente con soporte completo. Se conserva NE como estado separado, codificado −1. No se imputan ceros, no se suavizan tasas y no se promedian solo las dimensiones disponibles.
# Cuántos episodios hacen falta
## 04   El mínimo depende de la pregunta
Una observación numérica de liquidez cubriría el hueco aritmético si se agregara a D1. D1 permanece cerrado. En un panel nuevo, dos documentos complementarios son el mínimo lógico para observar ambos estratos en cinco dimensiones. Ningún tamaño finito garantiza conseguirlos sin supuestos sobre prevalencia.
Bajo eventos independientes con igual probabilidad p dentro de cada dimensión, X sigue una binomial de parámetros n y p. La probabilidad de alcanzar k casos por lado es q = P(k ≤ X ≤ n−k). Para k = 1 resulta 1−pⁿ−(1−p)ⁿ. El límite inferior simultáneo es máx(0, 1−Σd(1−qd)). El producto de probabilidades exige independencia adicional entre dimensiones.
## 05   Familias para un límite conjunto del 95 %
|p común|≥1 por lado|≥5|≥10|≥20|≥30|≥50|
|1 %|459|1.157|1.874|3.179|4.412|6.781|
|2 %|228|577|935|1.586|2.202|3.386|
|5 %|90|229|371|631|877|1.349|
|10 %|44|113|183|312|435|670|
|30 %|13|35|58|100|140|217|
Cada fila exige al menos k NE y k grados en cada dimensión. Son mínimos para la cota conservadora. La tabla T03 incluye las nueve prevalencias, 13 tamaños y las colas individuales. Con p = 30 %, 35 familias sirven para un diagnóstico muy preliminar de cinco casos por estrato. A 1 % harían falta 1.157 para ese mismo diagnóstico.
Para una proporción bajo muestreo simple, n ≈ 1,96² p(1−p)/e². El peor caso exige 97 familias para ±10 puntos o 385 para ±5, sin corrección finita. D1 no es aleatorio. Para 0 de 50, los límites superiores bilaterales ilustrativos del 95 % son 7,11 % exacto y 7,13 % Wilson. Una frecuencia nula observada admite prevalencias distintas de cero.
## 06   Cobertura de categorías
Con 100 familias, mercado al 2 %, liquidez al 1 % y C/R/U al 42/88/30 %, la probabilidad conjunta de tener todos los denominadores queda entre 50,13 % y 63,40 %. Con independencia entre dimensiones sería 54,99 %. Si L subiera al 5 %, el intervalo sería 86,15–86,74 %. En el escenario uniforme al 30 %, la cota para 20 por lado alcanza 95,56 %.
Con el 5 % de los grados en nivel cero y p = 2 %, la probabilidad de no ver un solo cero en 100 eventos es 0,999¹⁰⁰ ≈ 90,5 %. Estimar S no basta para validar toda la escala.
# Potencia y control del error
## 07   Experimento prospectivo en CPU
Se simularon 10.000 paneles por combinación de tamaño, prevalencia, efecto y dependencia. Hay 245 combinaciones y nueve contrastes por combinación. Las trayectorias se comparten entre tamaños. Las tres posiciones son intercambiables. No corresponden a rendimientos medidos o esperados de Qwen, Llama o Gemma.
H1 compara S de V4-B2 contra 0,5. H2 compara la exactitud balanceada de presencia de V4-B2 frente a V4-B1. H3 compara el acierto exacto respaldado entre casos graduables, con igual peso por dimensión. Se ajustan las nueve pruebas bilaterales mediante Holm al 5 %, exigiendo signo positivo. Una prueba no estimable conserva su posición con p = 1. H4 sigue suspendida. H5 y H6 permanecen exploratorias.
## 08   Ventaja simulada de cinco puntos
|Escenario|Familias|Pot. mín.|Tres H1|Error bilateral|IC cubre|
|Uniforme|100|25,61 %|4,67 %|6,77 %|94,12 %|
|Uniforme|400|95,12 %|88,43 %|5,12 %|94,94 %|
|Uniforme|500|98,69 %|96,54 %|5,27 %|94,83 %|
|L 5 %|700|60,51 %|30,78 %|7,73 %|93,19 %|
|L 1 %|700|28,81 %|5,91 %|15,51 %|88,48 %|
|L 1 %|2.000|84,64 %|66,28 %|7,27 %|93,44 %|
Uniforme supone 30 % por dimensión. Las filas raras fijan M en 2 % y C/R/U en 42/88/30 %. La potencia mínima es la menor marginal de las tres H1. La columna Tres H1 exige éxito simultáneo. Las dos últimas columnas se calculan bajo la nula global. La cobertura del IC de Wald es condicional a que el estadístico exista.
Con 700 familias y L al 1 %, el error familiar con signo favorable alcanza 5,65 %. Aunque en 9.994 paneles se puede calcular S, el promedio de las cotas de supervivencia de todos los estratos en 10.000 remuestreos es 16,44–16,91 %. Con k observaciones de una celda, un remuestreo la omite con probabilidad (1−k/n)ⁿ. Se suprime el intervalo si algún remuestreo queda indefinido.
La potencia aparente puede estar inflada con pocos casos. La aproximación de Wald por familia se usa para planificación. La nula global no prueba control fuerte bajo nulas parciales. El error estándar Monte Carlo de una frecuencia es como máximo 0,005.
# Precisión y límites de extrapolación
## 09   Primer tamaño de la rejilla que logra la meta
|Escenario|Ventaja|Mín. 80 %|Mín. 90 %|Tres 80 %|Tres 90 %|
|Uniforme|3 pp|1.000|1.000|1.000|1.500|
|Uniforme|5 pp|300|400|400|500|
|Uniforme|10 pp|75|100|100|150|
|Uniforme|15 pp|50|50|50|50|
|L 5 %|5 pp|1.000|1.500|1.500|1.500|
|L 1 %|5 pp|2.000|—|—|—|
El guion indica que ninguna cifra probada hasta 2.000 cumplió el objetivo. Las cifras no certifican calibración. Con mayor dependencia entre dimensiones y menor asociación entre formatos, a 400 familias uniformes la potencia mínima cae de 95,12 % a 71,66 %. Con 700 alcanza 96,01 % en esa sensibilidad. La potencia de H1 no equivale a potencia para ordenar los modelos entre sí.
## 10   Variación entre familias y errores adicionales
Con m documentos por episodio e igual correlación intraclase ρ, el efecto de diseño para medias equilibradas es 1+(m−1)ρ. Dos copias idénticas equivalen a un evento. En grupos desiguales se deben remuestrear los episodios completos. Para tasas independientes dentro de los dos estratos, el semiancho aproximado máximo de S por dimensión es 0,49 √(1/n_NE + 1/n_grado). En S global se necesita la covarianza de las cinco dimensiones.
El simulador principal considera los fallos dentro de las tasas de éxito. En una prueba adicional, sobre aciertos que producirían S = 0,55, un 4 % de invalidaciones independientes y otro 8 % de falta de apoyo entre aciertos numéricos reducen la esperanza a 0,51264. Con 8 % y 16 %, cae a 0,47656. Son supuestos de sensibilidad.
## 11   Precisión de la concordancia
En pares sintéticos que coinciden por construcción el 70 % de las veces y se extraen independientemente en el resto, con 100 pares y p = 30 %, las desviaciones estándar de kappa, AC1, kappa cuadrática y AC2 son 0,074, 0,040, 0,133 y 0,033. A p = 2 %, la kappa cuadrática existe solo en 2.732 de 10.000 paneles. La precisión condicional puede ocultar falta de soporte. Las segundas lecturas sirven para auditar el proceso, sin promesa de precisión ordinal por dimensión.
# Evidencia documental y admisión
## 12   Hallazgos de la búsqueda autorizada
Se fijó el diseño antes de buscar. Se registraron 30 URL de diez canales, con 28 capturas con huella de integridad y dos fichas FTC sin cuerpo recuperado. No se asignaron calificaciones. Los recuentos son resultados de búsqueda dirigida. No estiman la población documental ni la frecuencia de los riesgos.
|Canal|URL|Capturas|Canal|URL|Capturas|
|FTC|8|6|DOJ|7|7|
|SEC|6|6|Investor.gov|2|2|
|ECB|2|2|CFTC|1|1|
|BIS|1|1|BoE|1|1|
|NYDFS|1|1|EDGAR|1|1|
## 13   Independencia
Se cruzaron las 28 capturas con 17 cuerpos de desarrollo y 50 de calibración, además de 378 pares nuevos. En 2.254 pares no hubo igualdad de bytes ni de texto normalizado. Hubo ocho alertas internas y cuatro históricas por coseno TF-IDF ≥0,35 o contención de secuencias de nueve palabras ≥5 %. P08 y P15 reproducen publicaciones de D1 con distinta presentación. Tres URL ya figuraban en el registro de fuentes exploradas.
Los 30 registros forman 13 bloques provisionales. Siete contienen más de una URL. Treinta pares de capturas comparten bloque. El bloque de crisis de 2022 agrupa conservadoramente informes amplios y documentos de FTX. Las actuaciones de varias autoridades sobre Celsius o Genesis requieren enlace por procedimiento, fechas y obligaciones. Una coincidencia de fuente no decide independencia.
## 14   Cero admisiones verificadas
Dos publicaciones se excluyen por uso anterior. Dos fichas carecen de texto, una tiene fecha pendiente, 12 requieren resolver vínculos y 13 quedan en revisión de permisos e historial. Estas últimas representan solo ocho bloques potenciales. Ningún expediente cuenta aún como una familia admisible.
Se cotejaron huellas de las particiones disponibles sin abrir los periodos protegidos. Falta el índice íntegro de versiones y episodios del cribado histórico. Se requiere revisar traducciones, derivados, disponibilidad a fecha original, relación económica explícita con BTC y condiciones de uso. Los hashes corresponden a capturas renderizadas. Las carátulas jurídicas llevan títulos descriptivos. Los números de segmentos son provisionales. No se redistribuyen cuerpos.
La suspensión por iliquidez debe distinguirse de bloqueos técnicos, censura, fraude o mantenimiento. También se buscaron estabilidad y cumplimiento. Ningún término permite adjudicar automáticamente el nivel cero.
# Diseño escalonado y trabajo humano
## 15   Selección propuesta
Antes de anotar, enumerar los comunicados originales en inglés de emisores y organismos de 2015–2024 con conexión económica documentada a BTC. Documentar las fuentes efectivamente cubiertas y las omisiones. Congelar versión, permisos y familias. Las fechas de 2025 y 2026 siguen reservadas. D1 sigue como calibración. Los objetivos históricos D2 y D3 y la definición de E2-CLEAN quedan intactos.
Elegir un texto índice por episodio mediante fecha elegible más temprana y desempate por hash. Sortear 100 familias proporcionalmente dentro de fuente y periodo con semilla 1701, registrando las probabilidades. Para estimar tasas del marco con probabilidades desiguales, usar cocientes de totales ponderados por 1/π en un análisis separado. La selección dirigida sin probabilidades conocidas no admite esa extrapolación.
Extraer después, de episodios distintos, hasta 50 casos dirigidos a liquidez y operaciones normales, registrando también oportunidades de mercado. Con 50 familias y prevalencia condicional de 30 %, la probabilidad de diez grados de liquidez sería 95,98 %. Si fuera 10 %, caería a 2,45 %. Conservar el resultado del bloque aun si no alcanza su objetivo.
## 16   Reglas propuestas para reducir carga
Primero cribar elegibilidad sin gravedad. Si no se pueden separar familias y verificar procedencia, detener el reclutamiento. Tras el bloque fijo de 100 revisar únicamente cobertura humana, duración y viabilidad. Si ya hay al menos 20 observaciones de cada estrato por dimensión y no se justifica un diagnóstico adicional, omitir el bloque dirigido. En caso contrario, completar solo un bloque predefinido de hasta 50 si existen episodios suficientes. No prolongarlo hasta obtener un resultado favorable.
Repetir 40 y 20 documentos seleccionados aleatoriamente por estrato. Para acuerdo simple por dimensión en el conjunto finito de 150, 1,96² × 0,25 / 0,10² = 96,04. La corrección finita da 150 × 96,04 / (149 + 96,04) = 58,79. Se redondea a 60 con asignación proporcional. El margen se refiere al promedio de auditoría del piloto. Por separado sería aproximadamente ±12 y ±17 puntos. Con 100 solos, 40 repeticiones implican ±12 puntos.
Mantener rúbrica v2, S001 en adelante, original inglés, apoyo español, orden ciego y justificaciones literales. Ocultar el motivo de búsqueda cuando sea viable. Registrar intervalo, exposición y apoyo de IA. Cifrar originales y verificar manifiestos. Un segundo evaluador independiente permitiría medir concordancia entre personas. Repetir con el mismo investigador mide estabilidad intraevaluador.
# Presupuesto y decisión final
## 17   Simulación de longitudes y tiempos
|Panel|Textos|Formularios|Horas humanas|Llamadas¹|A100²|L4²|
|D1|50|0|0|354|59,1|40,8|
|Aleatorio|100|140|40,1|828|134,2|94,2|
|Dirigido|50|70|49,9|1.307|243,6|172,1|
|Dos nuevos|150|210|89,9|2.135|356,5|252,4|
|D1 y nuevos|200|210|89,9|2.489|415,5|293,2|
¹ Medias redondeadas. Las llamadas reales serán múltiplos de seis. ² Unidades históricas proyectadas. Los dos paneles nuevos comparten carga de modelos y se analizan separados. D1 añade otra sesión. No hay gasto autorizado ni ejecutado.
En 10.000 mezclas se remuestrearon longitudes de 21 textos cortos o medianos y seis documentos jurídicos. Se supusieron 25 jurídicos entre los 50 dirigidos. El informe anual extremo por sí solo requiere unas 62 ventanas de planificación. Se retiraron secuencias contables concatenadas solo para estimar su costo. No se utilizó para la media.
Con 150 documentos se proyectan 356 ventanas por configuración y modelo, 5,53 millones de tokens de entrada y 4,37 millones máximos de salida. El rango P5–P95 de llamadas es 1.980–2.298. A100 demandaría 37,2 h y 325–389 unidades en ese rango de mezcla. L4 demandaría 92,5 h y 230–276 unidades. Con salidas largas las medias suben a 499 y 354 unidades. Las tasas históricas no garantizan disponibilidad, precio ni rendimiento futuro.
Costo medio por texto de 2,38 y 1,68 unidades. Por celda humana graduable se divide el costo total por la suma de grados esperados. Si cada dimensión tuviera 30 %, serían 1,58 y 1,12 unidades. Aproximación humana de 160 palabras/minuto más 10 minutos por formulario, con 85–95 horas según mezcla. Añadir cribado, traducción, revisión de citas y adjudicación. A cinco minutos por candidato y 25 % de rendimiento, cribar 600 añade 50 horas.
## 18   Qué decisión cambia el siguiente paso
A permite describir falsos positivos en D1. B pierde validez si mezcla muestras sin diseño. C identifica transferencia al marco definido. D añade una prueba separada de eventos raros. E aplaza el cómputo. Se recomiendan C y D por etapas, aplicando E mientras falten soporte y control del error. Las tres referencias deben someterse al mismo protocolo. Ningún resultado permite ordenarlas hoy.
Antes de confirmar, exigir familias verificadas, soporte estable en remuestreos, validación del error bajo escenarios plausibles y potencia suficiente para el objetivo elegido. Si el marco no lo permite, declarar la limitación y conservar el alcance exploratorio. Se requiere decisión sobre el diseño y autorización presupuestaria independiente antes de inferir.
