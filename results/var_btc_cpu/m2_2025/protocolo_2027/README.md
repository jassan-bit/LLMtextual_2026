# Protocolo congelado de contribución textual al VaR de Bitcoin

Cierre documental del 18 de diciembre de 2026. Estado **sin activar**. El [inventario](inventario.csv) describe desarrollo. No hay resultados de modelos en esta entrega. El [diseño](diseno.json) fija calendario, fuentes, variables, comparación y 18 objetos Git de referencia. Los nombres M2 se interpretan únicamente dentro de este protocolo. Se preservan las versiones previas de PCA, novedad y presión.

## 1. Disponibilidad y condiciones de inicio

| Fechas objetivo UTC | Días | Uso |
|---|---:|---|
| 23 abril 2024 a 31 agosto 2026 | 861 | Desarrollo examinado. 856 días activos, 9.908 titulares y 9.908 vectores. |
| 1 septiembre a 31 diciembre 2026 | 122 | Transición exclusiva para ampliar la historia. No consta un panel conjunto completo en el archivo de trabajo. |
| 1 enero a 31 diciembre 2027 | 365 | Reserva prospectiva condicionada. Aún futura al cierre. |

Se verificaron continuidad de cierres, fechas objetivo, recuentos diarios, dimensiones y correspondencia de cantidades. Se revisaron la [reserva anterior](../adversa/reserva.md) y el inventario del repositorio en el commit base. No se certifica la inexistencia de otros archivos externos. No existe una ventana histórica independiente completa identificada en estos insumos. No se verificó acceso futuro en tiempo real a Media Cloud. No se configuraron capturas ni se bloquearon técnicamente los datos.

Antes del 31 de diciembre de 2026 a las 00:00 UTC, equivalente al 30 de diciembre a las 19:00 en Bogotá, se exige dejar registrado un cierre técnico separado con hashes del ejecutor, entorno, parámetros textuales de 2024 y fuentes. Verificar el acceso, las cuotas suficientes para los diez identificadores y la captura completa con sellos de recepción. Comprobar la transición hasta el último cierre disponible, una prueba operativa sin datos reservados y el rango completo de las matrices de predictores, incluido el intercepto y el retorno absoluto rezagado. Completar el resto de transición a medida que cierre cada día, antes de utilizarlo. El primer objetivo requiere 983 días de historia y titulares del 31 de diciembre de 2026. No se necesita una ventana de novedad de 30 días.

La réplica interna no acreditó superioridad semántica ni validación humana externa. El objeto de este contraste es exclusivamente el valor predictivo de puntuaciones fijas. Se mantiene pendiente la condición previa de validación semántica externa para calificar la prueba como confirmatoria. Registrar su cumplimiento antes del cierre técnico sin usar la reserva ni alterar las reglas. Si falta una condición, mantener la reserva sin activar para confirmación. No reemplazar fechas retrospectivamente. Cualquier nueva ventana exigirá otra decisión documentada antes de su inicio.

## 2. Reloj y procedencia

- BTCUSDT al contado de Binance, cierre del último minuto completo del día UTC. Objetivo diario y(t) = 100 ln[cierre(t) / cierre(t−1)]. Cuantiles inferiores de retornos a un día. VaR positivo en puntos porcentuales igual a −q. Mercado rezagado hasta t−1. Ningún precio intradía de t entra al pronóstico.
- Para t usar solo titulares del día UTC t−1. Consulta Media Cloud Bitcoin OR BTC OR XBT sin colección predeterminada y con el conjunto exacto de diez identificadores de diseno.json. Mantener filtro de inglés, URL, título, exclusiones y normalización de conjunto/seleccion26.py y gdelt/gal_btc.py. Orden de primera observación por indexación e identificador, deduplicación acumulada por URL o título normalizado, sin revisar el pasado. Excluir inversiones conocidas de hora. Conservar todos los textos admisibles sin cuotas editoriales ni sustituciones de fuentes.
- Publicación e indexación en el mismo día. Indexación más 30 minutos estrictamente anterior a las 00:00 UTC de t. Para la reserva exigir también recepción efectiva y persistencia privada del titular antes del corte. Congelar metadatos tal como llegaron. Archivar cada respuesta, paginación y recuento. Una revisión posterior no reemplaza el archivo sellado. La transición reconstruida puede usar indexación histórica y debe identificarse como tal.
- Tras recibir el cierre t−1, registrar los doce pronósticos en una sola entrega hasta las 00:05 UTC de t, con sello UTC, hashes de datos, código y parámetros, sin acceso a cotizaciones de t. Este margen operativo permite procesar el cierre y no constituye evidencia de ejecución financiera al precio de cierre. No usar información recibida después del corte salvo la confirmación del cierre anterior. Ningún resultado diario puede reconstruirse como si se hubiera pronosticado en vivo.
- Un día con consulta completa y cero titulares admisibles recibe ceros textuales. Error de acceso, paginación incompleta, discordancia no resuelta, cierre incompleto, falta de vector, pronóstico tardío o fallo de un modelo invalidan esa fecha para todos. No imputar ni recuperar días selectivamente. La conclusión principal requiere los 365 días completos. De faltar alguno, documentar el incidente y limitar la comparación a descripción de fechas comunes válidas. No usar un día faltante como cero en el ajuste siguiente. Suspender si no se puede reconstruir la historia previa documentando el incidente.

## 3. Señales fijas

Se conserva la revisión Qwen2.5-1.5B-Instruct de diseno.json, mean pooling y 1.536 dimensiones. Usar los vectores existentes donde corresponda y la misma canalización para titulares futuros. Transformaciones textuales calibradas solo con los 2.077 títulos de 2024. Preservar el vocabulario e IDF de TF-IDF, normalización, regresión de formato, anclas y pesos por fuente de presion/piloto.py. No reentrenar ni actualizar vocabulario. Para texto sin términos conocidos fijar dirección léxica cero y contar incidencias. Ante un vector residual de norma nula, declarar incidencia de procesamiento.

Por titular i, T y Q son los puntajes continuos de dirección TF-IDF y Qwen, positivos hacia el deterioro. F es el indicador modal de presion/diseno.py. H vale uno si el margen Qh de horizonte/piloto.py es estrictamente positivo. El consenso prospectivo exige F = H = 1. No usar Q25. Las señales conservan magnitud y signo, incluidas expectativas alcistas. El alcance de esta decisión va más allá de la alerta binaria evaluada en la réplica.

| Modelo | Predictores adicionales al mercado |
|---|---|
| M0 | Ninguno |
| M1 | logn = ln(1 + n) |
| M1-D | logn y D |
| M2-L | logn, D y L = suma de F × T dividida por n |
| M2-Q | logn, D y Q diaria = suma de F × Q dividida por n |
| M2-C | logn, D y C = suma de F × H × Q dividida por n |

n es el total diario de titulares válidos, incluso los que no activan el filtro. D es la media por titular de 1.000 veces la fracción de palabras del diccionario protocol/risk_lexicon.csv, con tokenización de novedad_balance/evaluar.py. Los desacuerdos aportan cero a C y se cuentan aparte. Las tres extensiones usan una sola columna adicional. M2-Q frente a M2-L mide sustitución de la dirección léxica por la semántica manteniendo el filtro. No identifica el efecto de añadir Qwen a un modelo que ya contenga simultáneamente L y Q. M2-C frente a M2-Q aísla el cambio de filtro temporal.

## 4. Estimación futura

CAViaR conjunto de valor absoluto simétrico según conjunto/conjunto.py. En cada nivel a de 0,05 y 0,01 se usa

    q(a,t) = b(a) + rho × q(a,t−1) + g(a) × |y(t−1)| + beta(a)' Z(t−1).

Z contiene solo los predictores indicados. Para M0 omitir las columnas textuales y sus esquinas, con solo el intercepto y el retorno absoluto. No duplicar el intercepto. La función histórica fit presupone al menos una columna. El ejecutor futuro debe implementar y probar ese caso vacío antes de la activación. No se alteró el motor.

Reestimar al inicio de cada mes UTC con historia expansiva desde el 23 de abril de 2024 hasta el cierre anterior. Dentro del mes actualizar diariamente estado y rezago sin recalibrar. Usar cuantiles empíricos iniciales de entrenamiento con interpolación lineal. Dividir cada predictor textual por su máximo absoluto de entrenamiento y recortar a su dominio. Para logn y D usar valores entre 0 y 1. Mantener el dominio conservador de restricciones de D entre −1 y 1 como en el motor. Para L, Q y C usar −1 a 1. Escala cero o pérdida de rango implica fallo documentado.

Por modelo y mes elegir una persistencia común a ambos niveles entre 0, 0,5, 0,8, 0,9 y 0,95 minimizando la suma de pérdidas medias de ambos cuantiles sin ponderación. Desempate por menor persistencia. Resolver por programación lineal HiGHS con tolerancias primal y dual de 10⁻⁹. Imponer innovaciones de q05 y de q01−q05 no positivas en todos los vértices y pendientes de ambas respecto al retorno absoluto no positivas. Exigir q01 ≤ q05 ≤ 0. Registrar cruces brutos y detener ante violación mayor que 10⁻⁸, no convergencia o discrepancia de reconstrucción superior a 10⁻⁸. Sin ordenar cuantiles después del ajuste.

## 5. Una lectura principal

Abrir resultados agregados una sola vez, desde el 1 de enero de 2028 UTC tras validar el último cierre. Antes solo se permiten vigilancia de integridad y actualizaciones mecánicas previstas. No consultar pérdidas, clasificación relativa o ganancias parciales para ajustar el diseño.

- Pérdida diaria QL = (a − indicador de y < q) × (y − q). Comparación primaria M2-Q frente a M2-L al 95 %. Ganancia porcentual = 100 × (1 − media QL de M2-Q / media QL de M2-L). Denominador nulo deja la prueba sin conclusión.
- Exigir ganancia observada de al menos 1 % y límite inferior del intervalo bilateral del 95 % estrictamente positivo. El 1 % es una convención de relevancia fijada para este estudio, no un rendimiento monetario. Remuestrear los mismos índices de días para ambos modelos mediante 5.000 réplicas de bloques circulares de 14 días, semilla 20261218, truncadas a 365 observaciones. Percentiles 2,5 y 97,5. Bloques de 7 y 28 solo como sensibilidad. Incertidumbre condicionada en las predicciones archivadas.
- Informar los seis modelos en ambos niveles. Comparaciones secundarias M1/M0, M1-D/M1, M2-L/M1-D, M2-Q/M1-D y M2-C/M2-Q, además del contraste principal al 99 %. Son descriptivas, sin declaraciones adicionales de significación ni selección del mejor resultado. Una sola hipótesis confirmatoria. Publicar también resultados nulos y desfavorables.
- Reportar cobertura, excepciones estrictas, exceso medio, binomial exacta bilateral, Kupiec, independencia y cobertura condicional de Christoffersen, DQ con intercepto, cuantil y cuatro rezagos de excepciones centradas, y cruces. Usar las pruebas de piloto.py. Celdas o matrices insuficientes se declaran no estimables. Si M2-Q falla cobertura condicional o DQ al 5 % al nivel principal, o alguna es no estimable, no recomendarlo como VaR calibrado aunque reduzca QL. No rechazo no prueba calibración. Con 365 días se esperan 18,25 y 3,65 excepciones bajo calibración. El 99 % será exploratorio.
- Diagnósticos descriptivos fijados de antemano. Informar resultados trimestrales y dividir por cuota de NewsBTC superior al 50 % frente al resto, separando días vacíos. Como placebo retrasar siete días adicionales solo la columna semántica de M2-Q en toda la historia, con cero en las siete fechas iniciales y la misma rutina. Este placebo no altera el contraste principal.

## 6. Integridad y reproducción

Desde M2 ejecutar con Python, pandas y NumPy en una copia privada de la réplica.

```bash
python protocolo_2027/auditar.py "$MARKET"
python protocolo_2027/verificar.py
```

MARKET identifica daily_2020_2025.csv. La primera orden regenera el inventario con insumos privados de la réplica anterior. La segunda solo usa el repositorio con terminaciones LF y verifica el protocolo, calendario y objetos de referencia en el checkout congelado. Un cambio posterior exige registrar una enmienda sin reemplazar la versión original. El commit documenta la decisión y no equivale a prerregistro externo, cierre técnico ni autorización para ejecutar.
