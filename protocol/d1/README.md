# D1 · Cierre de A y repetición intraevaluador

Corte del 16 de diciembre de 2026. Las cadenas de 7, 13 y 30 documentos contienen 50 identificadores únicos y 250 decisiones. El registro 51 queda fuera. El investigador declaró uso de IA para calificar o justificar, con revisión humana. El inglés prevalece sobre la traducción de apoyo. La rúbrica de esta repetición es [v2](../rubrica_v2.md), fijada por SHA-256. La terminología V4-B en manuales anteriores describe la codificación experimental. Se conserva cada juicio recibido.

## Custodia y auditoría

Desde la raíz del repositorio, en CPU y con las dependencias del protocolo C3 y Jupyter Book en entornos separados si procede:

    (cd results/d1 && sha256sum -c SHA256SUMS)
    python -m pytest -q tests/financial_corpus tests/reference_expansion
    python -m src.financial_corpus.d1_benchmark

Los archivos en results/d1 están ligados al commit por sus huellas. Los contenidos privados usan AES-256-GCM, nonce aleatorio de 12 bytes y nombre de archivo autenticado. Mantener las claves en custodia separada. La comprobación de SHA-256 es pública. La recuperación autenticada requiere las claves originales. El repositorio no permite recuperarlas. Verificar una restauración privada antes de retirar el entorno original.

- A.enc contiene las huellas por ficha, los registros originales cifrados, el examen de citas y los descriptivos reservados. records.enc consolida los registros recuperados sin reclasificar. Las cadenas conservan fecha UTC y SHA-256 de la entrada previa.
- Los primeros 20 registros permiten inspeccionar campos estructurados. En los últimos 30 se cotejaron también las justificaciones con el mensaje completo. Las marcas de revisión distinguen citas literales, atribuciones agrupadas, menciones de otras fichas y fragmentos que requieren lectura manual. Las diferencias tipográficas, los puntos suspensivos y las referencias a otras fichas limitan el cotejo automático. La integridad no resuelve la suficiencia semántica.
- Se calcularon por dimensión y fuente las frecuencias, cobertura, grados ausentes, concentración, proporción mayoritaria y entropía de Shannon en bits. Los resultados permanecen cifrados hasta cerrar B. Las menciones de otros casos y las discrepancias entre referencias se revisarán después de B.
- B.enc contiene solo los documentos en el nuevo orden. forms.zip reúne 50 PDF individualmente cifrados y codificados en base64 dentro de valores JSON antes del cifrado. link.enc usa otra clave y conserva la semilla privada y el mapa. El orden global resulta de ordenar SHA-256 de semilla hexadecimal, separador vertical e identificador inicial. Esta permutación sustituye en la entrega B los órdenes parciales sin modificar los paquetes de origen.
- Enmienda del 17 de diciembre de 2026, anterior al inicio de B. El investigador sustituyó la espera de 28 días por apertura a petición expresa para adaptar la fecha a su disponibilidad. gate.json se conserva como registro histórico y su fecha ya no habilita ni impide el acceso. No hay apertura automática.

## Procedimiento de B

El investigador aceptó repetir la lectura sin consultar A. Sin plazo mínimo, la primera entrega registra en privado la fecha UTC y el tiempo real desde el cierre de A en B-opening.json. Conservar este recibo y declarar el intervalo observado junto con el riesgo de recuerdo. El historial del chat y los resúmenes previos siguen siendo accesibles. El cegamiento es parcial. Registrar memoria de casos, exposición accidental y tipo de asistencia por ficha. No atribuir a estas lecturas independencia entre evaluadores. No usar A ni predicciones para proponer decisiones. Mantener las cinco dimensiones, usar NE con S___ o un entero 0 a 3 con los identificadores de evidencia y una justificación literal.

En el entorno privado original, d1_lock.freeze ya se ejecutó una vez y prepare verificó la permutación y los PDF. No repetir el sorteo. Para una restauración, verificar primero el manifiesto, copiar B.enc y gate.json y extraer solo los 50 archivos D1-B-XXX.enc de forms.zip en un directorio privado externo. Durante la lectura basta B.key. Conservar la cadena de entradas B al reanudar. En una sesión privada de Python desde la raíz:

    from src.financial_corpus.d1_lock import PRIVATE, KEYS, next_form
    v, k = PRIVATE/'locked50', KEYS/'locked50'
    n, path = next_form(v, k, PRIVATE/'entregaB', requested=True)

Usar requested=True solo ante la solicitud de inicio o continuación del investigador, también al registrar una respuesta. Entregar únicamente el PDF indicado y su ZIP del mismo nombre. Para registrar la respuesta usar next_form con los mismos tres argumentos y los campos response y provenance. Registrar en provenance la asistencia real. Cada registro conserva el mensaje original. Si falla el formato o la atribución de una cita, comprobar la fuente antes de cualquier registro. Las justificaciones no se corrigen automáticamente. Cada respuesta válida avanza una ficha. El cierre devuelve (50, None).

## Análisis posterior al cierre

d1_metrics.after_close(v,k,groups) rechaza B incompleta. groups asocia cada documento de A a su familia revisada. Conservar las dos cadenas y el resultado cifrado. El análisis por documentos usa 10.000 remuestreos conjuntos de las cinco dimensiones con semilla 1701. Repetir por familias antes de interpretar los intervalos. Si faltan familias adjudicadas, el resultado por documento es exploratorio. Cada intervalo percentil de 95 % se omite si el estadístico o alguna réplica son indefinidos. Registrar cuántas fallaron.

Las filas son A y las columnas B. Orden nominal NE, 0, 1, 2, 3. Presencia en orden ausente, presente. Gravedad 0 a 3 solo en pares con evidencia en ambas lecturas. NE interno −1 nunca entra en las distancias. Se conserva kappa lineal. El kappa cuadrático y AC2 usan pesos 1−(i−j)²/9. Alfa ordinal usa distancias entre rangos medios acumulados de la muestra conjunta. AC1 y AC2 usan todas las categorías fijadas. Informar cada dimensión y el agregado descriptivo, con denominadores. La lista de desacuerdos separa diferencias de presencia y gravedad. Adjudicar en un registro nuevo.

## Selección y confirmación futuras

El registro de diez candidatos M1–M10 y los cinco archivos históricos de partición coinciden con el prerregistro. Los diez candidatos requieren fijar revisiones de pesos y tokenizadores antes de inferencia. El chequeo por versión, historia, grupo, huella y texto canónico no detectó solapamientos entre particiones históricas. Esto no descarta episodios compartidos. La validación de 17 familias ya usada es desarrollo. Mantener D1 exclusivamente en calibración. Conservar cerrados 51 documentos de 2025 y 35 de 2026. El muestreo técnico y jurídico estadounidense no estima prevalencias de mercado.

D2 y D3 son reservas de diseño aún sin poblaciones independientes completas. El plan de 700 y 400 familias requiere revisar potencia para S. Antes de abrir resultados, revisar los episodios y ejecutar future_panels con desarrollo completo, D2 y D3, usando canonical, event, story, version y fecha ISO date. Excluir solapamientos entre conjuntos. D3 debe ser posterior. Congelar las listas y las condiciones comunes de inferencia antes de seleccionar.

Se mantiene replication/verifier.py, función balanced_score. Convertir el código interno −1 a NE. Cada dimensión pesa 1/5. Dentro de cada dimensión, NE válido y grado exacto válido con cita literal y respaldo ciego pesan 1/2 cada uno. Las salidas inválidas permanecen en el denominador. Falta de soporte en cualquier estrato impide estimar S. Desempate por costo por documento, latencia p95 e identificador en orden natural.

En D2 se planifican 45 contrastes por pares con Holm, bootstrap bilateral centrado de 10.000 familias emparejadas y recálculo de los denominadores. En D3 el contraste primario compara el ganador con y sin verificador sobre idénticas familias, con margen de 0,02 y límite inferior del IC por encima de cero. Declarar la familia de 14 comparaciones secundarias de E3 y ajustar por separado antes de abrir D3. Con dependencia temporal, bloques circulares de cuatro familias y sensibilidad a dos y ocho. Si una réplica carece de soporte, dejar el contraste sin confirmar. No hay selección ni resultados A–B todavía.

## Libro portátil

Para reconstruir el libro desde la edición anterior, usar un archivo base verificado y un destino nuevo:

    git show c28bbe104cb860e7f846dd21e0b63da210dd1d46:jbook/Jupyter_Book_Bitcoin.zip > /tmp/base141.zip
    python scripts/build_book_v4b.py --previous /tmp/base141.zip --output /tmp/d1book144.zip
