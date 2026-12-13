# Paquetes para la doble lectura

La asignación es una propuesta de desarrollo preparada con semilla 1701, previa a cualquier anotación. A y B son plazas vacías. El responsable entrega a cada persona su archivo de lectura y su formulario, sin la clave de correspondencia ni las predicciones. Cada plaza recibe los mismos 45 documentos en orden diferente. La elección combina cinco prácticas de ajuste y, para el piloto de acuerdo, 23 documentos seleccionados aleatoriamente del resto del ajuste con los 17 de validación. La muestra es dirigida y no estima la prevalencia natural. Verificar primero que dos historias distintas no pertenezcan a un evento compartido. Conservar un registro de las sustituciones por conflicto de evento antes de comenzar.

## Trabajo por separado

La alternativa al CSV es abrir el formulario `lectura.html` localmente. El lector selecciona su archivo local_packet_A.jsonl o local_packet_B.jsonl con 45 registros. Cada clic sobre un identificador añade una cita literal. El botón de validación comprueba los campos obligatorios y la procedencia, dejando la revisión semántica al lector. El avance JSON se puede reanudar con el mismo paquete. La página no usa servicios externos ni almacenamiento local automático. La descarga puede contener citas y debe permanecer en el entorno autorizado. No se deben enviar los juicios por GitHub.

1. La persona responsable ejecuta `python -m src.pilot_kit --private` con la instantánea autorizada en data. Los paquetes locales incluyen textos numerados de Bitcoin Optech. El comando usa creación exclusiva. No redistribuir textos como parte de la publicación. El libro incluye solo campos vacíos e identificadores.
2. Cada lector usa la [rúbrica v2](../rubrica_v2.md) y su CSV. Revisar primero las prácticas, resolver dudas y congelar las instrucciones. Asignar NE cuando falta evidencia y especificar el hecho ausente. Un 0 también necesita evidencia afirmativa. Registrar actor, obligación, evento, exposición a BTC y citas exactas en orden. Para varios episodios, anexar una fila por episodio y conservar una decisión por dimensión en la adjudicación.
3. El responsable empareja por versión, dimensión e identificador del episodio. Conservar las dos lecturas originales. Calcular acuerdo previo a cualquier consenso por dimensión. Usar kappa de evaluabilidad y kappa ponderada lineal solo sobre pares mutuamente numéricos. Reportar el soporte y la similitud de Jaccard entre oraciones cuando la unión no esté vacía. Remuestrear familias completas. No interpretar indefiniciones como cero.
4. Un adjudicador independiente resuelve divergencias con razón explícita en consensus.csv. Lo pendiente queda fuera de una evaluación completa. No usar las prácticas para medir el acuerdo final.

## Evaluación ciega de respuestas

El custodio puede ejecutar `blind_responses` con las respuestas originales y su fuente para separar en privado la clave de correspondencia. Aleatoriza el orden y omite la identidad de los modelos en el paquete de lectura. Cada evaluador registra en claims.csv afirmaciones atómicas, veredicto y oraciones de respaldo. No entregar el archivo de correspondencias hasta congelar las revisiones.

| Dimensión | 0 puntos | 1 punto | 2 puntos |
|---|---|---|---|
| Exactitud | Hecho central incorrecto | Imprecisión secundaria | Hechos y atribución correctos |
| Cobertura | Omite el objetivo | Resuelve una parte | Resuelve todas las dimensiones solicitadas |
| Evidencia | Cita inventada o irrelevante | Respaldo incompleto | Fragmentos literales suficientes |

Estos puntos califican una respuesta. Los niveles 0–3 califican la severidad de un evento. Solo una decisión explícita de respaldo semántico, junto con la procedencia literal, habilita el indicador b. La plantilla no contiene resultados humanos.

## Recalcular el acuerdo antes del consenso

Con las dos descargas JSON del formulario local, el custodio puede ejecutar desde la raíz del repositorio

```bash
python -m src.pilot_agreement data/lectura_A.json data/lectura_B.json
```

La función exige la huella del paquete, usa únicamente el tramo de doble lectura y empareja casos por versión y señal. Separa pendientes y NE, comprueba las citas y produce por señal el número de pares, el acuerdo previo y las coincidencias de oraciones. Usa la agrupación documental provisional y reporta los intervalos que admite el soporte. Si la revisión de eventos cambia las agrupaciones, fijar el nuevo manifiesto antes de interpretar los intervalos. No se producen etiquetas de consenso de forma automática.

## Lectura de los 17 boletines de validación

Una vez creado el subconjunto autorizado con `src.colab_validation`, ejecutar en una carpeta privada fuera del repositorio

~~~bash
python -m src.colab_forms ../validacion_privada
~~~

Se generan dos páginas HTML independientes, una por lector. Cada página contiene los 17 boletines en el orden de su paquete, la pregunta y los cinco niveles de la rúbrica de cada señal. Entregar solo la copia asignada. Abrir el archivo descargado en un navegador local, sin instalar nada. La plantilla de este repositorio está vacía por diseño.

Cada persona valida 85 decisiones. Para NE detallar el dato ausente y razonar la decisión. En un grado de 0 a 3 registrar cada episodio con su actor, hecho, exposición y citas literales. Hacer clic en los identificadores de las oraciones en el orden de aparición. El grado de la dimensión coincide con el máximo de sus episodios. Las respuestas numéricas conservan los episodios en el campo `episodes` y el episodio principal en los campos del formulario. Mantener el anexo de ocurrencias para los demás campos de la ruta 6.3.

Descargar el avance antes de cerrar. «Recuperar avance» exige la misma plaza y huella. El responsable recoge `lectura_A.json` y `lectura_B.json` por separado, comprueba el acuerdo previo y reserva el consenso para después. Los paquetes con contenido, las citas y los juicios se mantienen fuera de Git. La ronda de 17 no sustituye a los 40 casos de desarrollo.

## Acuerdo y evaluación de validación

Usar la carpeta privada que contiene el archivo de validación. Para los formularios de 17 boletines, dejar en esa carpeta los JSON de ambos lectores con sus nombres originales. Este cálculo informa pendientes aun si se recibió una sola lectura.

~~~bash
python -m src.colab_readings ../validacion_privada
~~~

El programa verifica cada plaza, el orden del paquete, la huella y las citas. Informa acuerdo exacto, kappa de evaluabilidad y, con soporte suficiente, kappa lineal y alfa ordinal en las decisiones mutuamente numéricas. Un valor indefinido permanece nulo. El indicador Jaccard usa los identificadores citados por ambos lectores. Solo entran decisiones confirmadas. Si se recoge una decisión en una conversación con una síntesis en español, se marca como provisional hasta revisar la versión original completa. Se conserva el modo de lectura como limitación del diseño.

Después de calcular el acuerdo, un adjudicador reúne 85 filas en `consenso_validacion.csv`. En `same_event_check` debe identificar la familia de evento adjudicada de la versión. La clave de la misma familia se repite en sus versiones. Deben constar ambas notas, la decisión explícita, el motivo, el código de adjudicador y la fecha ISO con zona. En `episodios_consenso.json`, cada ID de versión se asocia a un objeto con las cinco claves M, C, L, R, U. Cada clave contiene una lista de episodios con los campos del formulario local (actor, event, exposure, grade y citations). NE requiere una lista vacía. La representación canónica de los campos se fija sin mirar el modelo. No se resuelven sinónimos de manera automática.

La revisión ciega del respaldo se recoge por separado. Una vez congelados los juicios, el custodio construye en privado `respaldo_ciego.json`, con claves modelo/formato/versión/dimensión y valores booleanos para los grados numéricos emitidos. Nunca exponer esa correspondencia a los lectores. El registro de intervalos está referido a caracteres Unicode, con inicio en cero y final excluido, dentro de cada oración. Si una cita se repite se registra la primera ubicación literal. La cita sola no permite afirmar que respalda la interpretación. Si las salidas originales ya no están disponibles y no es posible completar la revisión, mantener los juicios pendientes.

~~~bash
python -m src.colab_readings ../validacion_privada --adjudicated
~~~

El segundo comando necesita ambas lecturas completas y el consenso. Compara huellas de las cinco columnas por documento, conserva la multiplicidad y usa el remuestreo por familias del protocolo. El informe omite las proyecciones por campo, porque la huella solo representa la tupla completa. Las diferencias de S se ajustan por Holm dentro de cada formato. La sensibilidad a formato es exploratoria. Si faltan respaldos necesarios, un estrato queda vacío o no hay suficiente soporte para los intervalos, el procedimiento deja sin calcular las cantidades afectadas. Los archivos privados no forman parte de la publicación.
