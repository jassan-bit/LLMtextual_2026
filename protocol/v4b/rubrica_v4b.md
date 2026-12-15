# V4-B · Codificación entera

El código especial **-1** sustituye a NE. Los códigos de regla originales M-NE, C-NE, L-NE, R-NE y U-NE se conservan como identificadores. Las categorías 0, 1, 2 y 3 representan normalidad acreditada y riesgo bajo, moderado o alto según la dimensión. Ningún error recibe -1.

# Rúbrica de evidencia textual de riesgo financiero en noticias de Bitcoin

**Propuesta v2 para la práctica humano–IA · 11 de diciembre de 2026**

## 1. Qué se califica

La unidad es una **versión de noticia × dimensión**. La pregunta es «¿cuál es el grado de evidencia adversa que esta versión documenta para una exposición identificable a BTC?». Una etiqueta describe el episodio y su alcance. El instrumento distingue observación, advertencia atribuida, proceso pendiente y consecuencia realizada. Su escala es ordinal y específica de cada dimensión. Un 2 de liquidez y un 2 legal describen clases de evidencia diferentes.

Los trabajos académicos fundamentan los conceptos económicos y el procedimiento de anotación. **La conversión de esa evidencia a los grados 0–3 y el código -1 es una propuesta metodológica de esta tesis.** Los artículos citados no validaron en conjunto esta rúbrica ni ofrecen cuatro umbrales universales para noticias de BTC. La validez y reproducibilidad del instrumento siguen abiertas a evaluación.

| Ítem | Base científica | Uso concreto en esta guía | Límite de la transferencia |
|---|---|---|---|
| Mercado | Baur y Dimpfl [1] estudian la variabilidad del precio de Bitcoin. | Identificar precio, rendimiento o valoración de una posición y una comparación temporal. | La volatilidad es bidireccional. Para hablar de pérdida identificamos la dirección o el efecto sobre una exposición. |
| Crédito o contraparte | Moore y Christin [2] estudian los cierres de exchanges y la suerte de los saldos de sus clientes. | Identificar quién debe devolver o entregar qué activo, a quién, y qué pasó con esa obligación. | Un cierre o una investigación por sí solos dejan abierta la situación de los depositantes. |
| Liquidez | Schnaubelt, Rende y Krauss [3] estudian libros de órdenes de BTC. Pickhardt y Nowostawski [4] estudian el desequilibrio de saldos en canales Lightning. | Para compraventa, buscar profundidad, diferencial o deslizamiento. Para pagos, identificar si la capacidad permite ejecutar un importe. | Liquidez de mercado, disponibilidad de retiros de una plataforma y capacidad de un canal son subtipos. Se registra cuál corresponde. |
| Regulatorio o legal | Feinstein y Werbach [5] distinguen medidas regulatorias y acciones de cumplimiento en cripto. | Registrar autoridad, actuación, actividad vinculada a BTC, fase y alcance. | La progresión propuesta–procedimiento–medida efectiva y el tratamiento de causas individuales son reglas de la tesis. Una sanción individual no establece una reacción del precio. |
| Incertidumbre | Lucey, Vigne, Yarovaya y Wang [6] construyen índices de incertidumbre de precio y política a partir de noticias cripto. | Identificar qué desenlace económico o de política está abierto y por qué importa para BTC o una exposición identificada. | El índice publicado es agregado. La clasificación artículo por artículo es propia. Las incógnitas sobre custodia, liquidación o infraestructura solo entran si la noticia vincula la incógnita con una consecuencia financiera u operativa concreta para fondos o pagos en BTC. |

SENTiVENT [7] aporta un antecedente para identificar eventos, participantes, negación y modalidad en prensa económica. ERASER [8] aporta un antecedente para conservar los fragmentos que justifican una decisión. Ambos son antecedentes del método de lectura, independientes de los niveles financieros propuestos.

## 2. Procedimiento que se puede repetir

1. **Delimitar el episodio.** Anotar el sujeto afectado (por ejemplo, titular, custodio, plataforma o mercado) y el vínculo con BTC. En un boletín con varios asuntos, usar el asunto con mayor nivel demostrado por dimensión. No acumular alusiones dispersas para fabricar una consecuencia que ninguna oración sostiene.
2. **Decidir si es evaluable.** Usar **-1** si falta el dato que permite decidir sobre esa dimensión. Usar **0** si el texto sí describe esa dimensión y acredita estabilidad, cumplimiento, normalidad o resolución en el episodio. Una celda vacía representa trabajo pendiente. La falta de noticias pertenece al indicador diario de disponibilidad.
3. **Comparar el hecho con las anclas.** Escoger el nivel más alto cuyas condiciones se cumplan en el texto. Si hay base para 1 pero falta una condición de 2, registrar 1 e indicar qué falta. Si no hay evidencia suficiente para ningún valor y tampoco para 0, registrar -1. No se consultan precios, expedientes posteriores ni artículos científicos para completar una noticia individual.
4. **Registrar trazabilidad.** En el Excel, usar «Asunto y vínculo con BTC» para anotar el sujeto, el hecho y su alcance. En «Nota opcional» se puede consignar el código de regla de esta edición, por ejemplo L2. Para **1–3**, copiar cita literal y número de oración. Para **0**, identificar también la oración que permite descartar deterioro dentro del episodio. Para **-1**, anotar brevemente el dato que falta. El titular T000 puede respaldar un hecho explícito; si el cuerpo lo matiza, conservar el contexto.
5. **Resolver contradicciones.** Distinguir lo ocurrido de lo alegado, condicional o negado. Si el texto informa de una denuncia disputada, la existencia de la denuncia puede ser cierta mientras el incumplimiento alegado sigue sin confirmarse. Si dos fuentes discrepan sobre el mismo hecho, registrar la atribución y elegir únicamente el nivel que la evidencia común o verificable sostenga.

## 3. Anclas por dimensión

Las anclas siguientes son **reglas propuestas por la tesis**. Los códigos permiten reconstruir cómo se llegó a una puntuación.

### Mercado · M · referencia [1]

| Código | Evidencia mínima dentro del documento |
|---|---|
| M0 | Una comparación pertinente documenta estabilidad o evolución favorable de BTC o de la posición observada, sin deterioro descrito en ese episodio. |
| M1 | Se informa de una presión bajista atribuida a un factor concreto, o de un retroceso observado cuya magnitud o comparación no se precisa. |
| M2 | Hay deterioro realizado. El texto identifica el activo o posición y aporta una variación adversa con periodo o referencia de comparación, o una pérdida de valoración directamente atribuida al movimiento de BTC. |
| M3 | Además de M2, el documento vincula el movimiento con una consecuencia grave observada, por ejemplo liquidaciones forzosas extendidas o pérdidas que obligan a cerrar posiciones en varias entidades identificadas. |
| M-NE | Solo aparece una cotización aislada, el equivalente en dólares de bienes incautados, un precio objetivo sin mecanismo, o el precio de las comisiones de la red. |

**Prueba de frontera.** «BTC cayó un 8 % desde el cierre de ayer» sustenta M2. Para M3 se necesita evidencia adicional de la consecuencia grave. El 8 % es un ejemplo ficticio y no constituye un corte calibrado.

### Crédito o contraparte · C · referencia [2]

| Código | Evidencia mínima dentro del documento |
|---|---|
| C0 | Se identifica una obligación con clientes o acreedores y el texto documenta que se cumplió íntegramente o que existe respaldo suficiente para cubrirla. |
| C1 | Hay una obligación identificable y una señal atribuida de posible incumplimiento, como una advertencia concreta sobre deterioro de garantías o reservas. |
| C2 | Se confirma un faltante frente a las obligaciones o una devolución de BTC vencida y pendiente. El perjuicio definitivo para el acreedor sigue abierto. |
| C3 | Se documenta impago declarado, insolvencia de la contraparte con obligaciones identificadas o pérdida efectiva del saldo de los clientes. |
| C-NE | Falta identificar qué debe entregar o devolver el intermediario. Un robo de información personal, una baja de precio o el cierre de una web no bastan para clasificar el saldo de un acreedor. |

**Prueba de frontera.** «La plataforma detuvo retiros por mantenimiento» permite estudiar la disponibilidad del servicio. Para C2 hacen falta una obligación vencida o fondos insuficientes. Para C3 hace falta evidencia adicional del impago, insolvencia o pérdida efectiva.

### Liquidez · L · referencias [3, 4]

Documentar primero el subtipo **mercado**, **retiros** o **canal de pagos**. Una señal de un subtipo se refiere al ámbito que la noticia identifica.

| Código | Evidencia mínima dentro del documento |
|---|---|
| L0 | Se describe ejecución normal a la profundidad o precio esperados, retiros atendidos a tiempo, o capacidad suficiente para el pago concreto. |
| L1 | Se documenta menor profundidad, mayor diferencial o capacidad insuficiente prevista para un importe, con una ruta, mercado o servicio identificado. Todavía falta evidencia de un deterioro material en la ejecución. |
| L2 | Se observa un perjuicio concreto de ejecución: deslizamiento adverso respecto del precio cotizado, retiros demorados o parcialmente limitados, o pagos fallidos por insuficiencia de saldo en la dirección necesaria. |
| L3 | Se acredita suspensión efectiva de todos los retiros del servicio identificado, imposibilidad generalizada de ejecutar órdenes o fallos extendidos de pago por falta de capacidad. Registrar el mercado o plataforma afectada. |
| L-NE | El artículo solo habla de comisiones, congestión genérica, latencia de confirmación, software que admite retiros o apertura de canales. Falta evidencia sobre negociación, acceso efectivo a fondos o capacidad para cursar un pago concreto. |

**Prueba de frontera.** Una caída del precio puede ocurrir con abundante profundidad. Una orden ejecutada muy por debajo de la cotización por escasez de órdenes compradoras sí aporta evidencia de liquidez.

### Regulatorio o legal · R · referencia [5]

Distinguir **norma de alcance general** y **procedimiento individual**. Si BTC solo fue el medio de pago de una actividad ajena y el texto no relaciona la actuación jurídica con una obligación, servicio o activo de BTC, registrar **mención incidental** en la nota y R-NE. Esta delimitación es una propuesta para la rama financiera y requiere confirmación del tutor.

| Código | Evidencia mínima dentro del documento |
|---|---|
| R0 | Consta una autorización aplicable, cumplimiento acreditado o cierre favorable que resuelve la objeción sobre la actividad vinculada con BTC. |
| R1 | Una autoridad identificada comunica una advertencia específica, consulta o propuesta con una posible restricción u obligación futura. |
| R2 | Hay actuación formal en curso vinculada con BTC, por ejemplo investigación abierta, imputación, demanda o declaración de culpabilidad pendiente de sanción. Se consigna el hito exacto. |
| R3 | Se impone una sanción material, se dicta una sentencia con consecuencia concreta o entra en vigor una prohibición o suspensión jurídicamente vinculante. Se indica a quién alcanza. |
| R-NE | Falta la actuación jurídica pertinente o el vínculo sustantivo con BTC. Las reglas internas de un protocolo de software y una imputación por una actividad con BTC puramente incidental quedan fuera del constructo. |

**Prueba de frontera.** Una norma restrictiva publicada con entrada en vigor posterior requiere documentar su situación. Si todavía es una propuesta se usa R1. Si ya fue adoptada pero su efecto adverso sigue pendiente, se usa R2 aclarando el hito. R3 exige un efecto ya impuesto o vigente. Que una noticia describa una sanción no autoriza a señalar una caída del precio.

### Incertidumbre · U · referencia [6]

Registrar el objeto de la incógnita. Los subtipos principales son **precio** y **política**. En el piloto se propone documentar, como ampliación explícita, **fondos, pagos u obligaciones económicas identificadas vinculadas con BTC**. La incertidumbre del lector acerca de una noticia mal escrita pertenece a -1.

| Código | Evidencia mínima dentro del documento |
|---|---|
| U0 | El texto señala que se resolvió una incógnita económica concreta o que ya se conoce el importe, plazo, tratamiento o decisión correspondiente. |
| U1 | Queda abierta una cuestión específica con vínculo económico explícito, pero su magnitud o efecto decisorio sigue sin documentarse. |
| U2 | Se describen desenlaces económicos materialmente diferentes y su consecuencia, o se identifica un dato desconocido que impide valorar una obligación, exposición o plan concreto. |
| U3 | La imposibilidad documentada de determinar el resultado ya bloquea decisiones, pagos u operaciones críticos y el texto describe a quién afecta ese bloqueo. |
| U-NE | Solo hay tono negativo, especulación técnica sin efecto económico identificado, una expresión genérica como «podría», o calendarios procesales sin exposición económica vinculada con BTC. |

**Prueba de frontera.** «Todavía no se conoce la fecha del fallo» puede ser insuficiente. «La plataforma desconoce cuánto BTC es recuperable y por ello no puede calcular cuánto adeuda a cada cliente» contiene una incógnita financiera y un efecto verificable que permite considerar U2. Una suspensión causada por esa imposibilidad requiere su propia evidencia para U3.

## 4. Ejemplo resuelto sin utilizar noticias del piloto

**Texto ficticio.** S001 «Bitcoin closed 8% below yesterday’s close». S002 «The exchange confirmed that it had paid all BTC claims due that day on time». S003 «Several BTC sell orders executed well below the quoted bid because buy-side depth had fallen».

| Dimensión | Resultado | Justificación que dejaría el anotador |
|---|---|---|
| Mercado | M2 • S001 | Caída realizada con base temporal explícita. El episodio no describe liquidaciones forzosas extendidas. |
| Crédito o contraparte | C0 • S002 | El exchange confirma que atendió todas las obligaciones en BTC que vencían ese día. El alcance es la entidad y el día descritos. |
| Liquidez | L2 • S003 | Subtipo mercado. Hay poca profundidad y varias órdenes ya sufrieron deslizamiento frente al precio cotizado. |
| Regulatorio o legal | R-NE | Falta una actuación de una autoridad o un cumplimiento jurídico evaluable. |
| Incertidumbre | U-NE | El texto relata hechos realizados. No plantea ni resuelve una incógnita económica específica. |

S002 describe el pago puntual de obligaciones de la entidad. S003 describe dificultad de ejecución en el mercado. La aparente discrepancia desaparece al registrar el sujeto y el subtipo de cada juicio.

## 5. Cómo evaluar la rúbrica en esta tesis

- **Práctica.** Trabajar únicamente con P-001 a P-005. Jassan y la IA conservan por separado las puntuaciones previas a la discusión. La IA ya conocía estos documentos por la lectura v1. Sus nuevas respuestas son una recodificación metodológica, no una réplica ciega ni una segunda opinión humana. Evitar que las respuestas de la IA se muestren antes de que Jassan entregue las suyas.
- **Revisión de contenido con el tutor.** Verificar especialmente el alcance de los procedimientos individuales, la separación entre liquidez de mercado y de pagos, y la extensión de incertidumbre a custodia y obligaciones. Examinar si cada regla diferencia dos niveles adyacentes con información que suele estar disponible en el corpus. Documentar decisiones, fecha y ejemplos límites. La v1 conserva el historial de selección de la muestra.
- **Congelar antes de la muestra independiente.** Registrar la versión aprobada, la procedencia humana o IA de cada etiqueta y, para IA, el sistema y el texto de instrucciones disponibles. Para estimar estabilidad humanamente reproducible se necesitaría otra lectura humana independiente. Una comparación humano–IA solo estima concordancia para ese par y ese diseño.
- **Evaluación.** En los 40 documentos reservados, si se adopta este diseño, informar por dimensión pares completos, distribución de etiquetas, -1, acuerdo exacto y kappa binario en evaluabilidad. Entre pares mutuamente evaluables calcular el kappa lineal de severidad con pesos de acuerdo 1 − |i−j|/3. Comparar las oraciones citadas entre positivos mediante solapamiento. Con margen constante y acuerdo esperado igual a 1, el kappa queda indefinido. Un acuerdo alto concentrado en -1 o 0 aporta poca información sobre discriminación de niveles positivos. [9, 10]
- **Validez.** El acuerdo cuantifica consistencia. Para estudiar acierto frente a una referencia, reunir una muestra independiente y suficientemente variada con juicios expertos o resolverla mediante adjudicación documentada. La práctica, por sí sola, no permite afirmar mayor exactitud. En el inventario de entrenamiento había 110 familias elegibles en inglés de dos géneros y ninguna de periodismo de mercado con texto reutilizable. Antes de sostener resultados de los niveles 2 y 3 en mercado o liquidez, reunir ejemplos con evidencia de esos niveles y reportar su género y procedencia. [9]

## Referencias académicas

1. Baur, D. G. y Dimpfl, T. (2021). *The volatility of Bitcoin and its role as a medium of exchange and a store of value*. Empirical Economics, 61, 2663–2683. [DOI](https://doi.org/10.1007/s00181-020-01990-5)
2. Moore, T. y Christin, N. (2013). *Beware the Middleman: Empirical Analysis of Bitcoin-Exchange Risk*. Financial Cryptography and Data Security. [DOI](https://doi.org/10.1007/978-3-642-39884-1_3) · [Texto de los autores](https://fc13.ifca.ai/proc/1-2.pdf)
3. Schnaubelt, M., Rende, J. y Krauss, C. (2019). *Testing Stylized Facts of Bitcoin Limit Order Books*. Journal of Risk and Financial Management, 12(1), 25. [DOI](https://doi.org/10.3390/jrfm12010025)
4. Pickhardt, R. y Nowostawski, M. (2020). *Imbalance measure and proactive channel rebalancing algorithm for the Lightning Network*. IEEE International Conference on Blockchain and Cryptocurrency. [DOI](https://doi.org/10.1109/ICBC48266.2020.9169456)
5. Feinstein, B. D. y Werbach, K. (2021). *The Impact of Cryptocurrency Regulation on Trading Markets*. Journal of Financial Regulation, 7(1), 48–99. [DOI](https://doi.org/10.1093/jfr/fjab003)
6. Lucey, B. M., Vigne, S. A., Yarovaya, L. y Wang, Y. (2022). *The cryptocurrency uncertainty index*. Finance Research Letters, 45, 102147. [DOI](https://doi.org/10.1016/j.frl.2021.102147)
7. Jacobs, G. y Hoste, V. (2022). *SENTiVENT: enabling supervised information extraction of company-specific events in economic and financial news*. Language Resources and Evaluation, 56, 225–257. [DOI](https://doi.org/10.1007/s10579-021-09562-4)
8. DeYoung, J., Jain, S., Rajani, N. F., Lehman, E., Xiong, C., Socher, R. y Wallace, B. C. (2020). *ERASER: A Benchmark to Evaluate Rationalized NLP Models*. Proceedings of ACL. [DOI](https://doi.org/10.18653/v1/2020.acl-main.408)
9. Artstein, R. y Poesio, M. (2008). *Inter-Coder Agreement for Computational Linguistics*. Computational Linguistics, 34(4), 555–596. [Artículo](https://aclanthology.org/J08-4004/)
10. Cohen, J. (1968). *Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit*. Psychological Bulletin, 70(4), 213–220. [DOI](https://doi.org/10.1037/h0026256)
