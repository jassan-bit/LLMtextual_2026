# E1 · Extracción y multiplicidad

Versión E1-6.3-occ-v1, 13 de diciembre de 2026. Base Git 99701a9bc929d28e401deeb035a8bf46db3c2e24. El análisis sigue al piloto fallido de B1. Se trata de una ampliación exploratoria que conserva el criterio primario, el evaluador anterior y los registros históricos.

## Reproducción sin inferencia

Desde la raíz del proyecto con Python 3.12 y las dependencias de requirements-route63.txt, ejecuta lo siguiente.

```bash
python -m src.route63_audit
python -m src.route63_examples
python -m unittest discover -s tests -v
python run_notebooks.py
```

El primer comando lee los conteos léxicos derivados por versión, las historias documentales y la bitácora del piloto. La opción separada `--private` requiere el corpus original autorizado con su huella registrada. Aplica una lista cerrada de 100 identificadores antes de utilizar el texto. El segundo comando crea controles ficticios, comprueba su resultado esperado y aplica cuatro esquemas de remuestreo al ejemplo aritmético. Los números resultantes jamás deben citarse como rendimiento de B1–B3.

## Lecturas independientes y registros por ocurrencia

Usa las dos listas de protocol/annotation. Los códigos PRA y PRB identifican prácticas. Los códigos DOA y DOB corresponden a las rondas independientes. La persona responsable genera cada paquete en un directorio privado vacío mediante `python -c "from src.pilot_kit import local_packets; local_packets()"` con el corpus en data. Distribuye por separado un paquete, su reader_A.csv o reader_B.csv y una copia vacía de episodes.csv, sin la tabla que revela las correspondencias. No incluyas estas copias completadas en el repositorio.

Conserva el grado por dimensión en el formulario principal. En el anexo usa una fila por ocurrencia vinculada por packet. Asigna un ID de episodio único dentro del documento. Para NE explica el dato faltante en el principal y deja sin filas esa dimensión. Escribe los vectores de IDs, citas y campos ausentes como arreglos JSON. No uses etiquetas del modelo. Define la negación sobre el predicado anotado. Un hecho negado no se convierte en hecho ejecutado. El campo de estado admite intención, advertencia, alegación, vigente, realizado, resuelto y negado. Un estado transitorio no autoriza asignar otro definitivo.

Mantén los literales de fecha y cantidad. Usa YYYY-MM-DD solo si el día, mes y año son inequívocos. Conserva por separado valor decimal y unidad. No conviertas divisas ni deduzcas el día de un hecho a partir de la publicación. Un alias requiere un catálogo fechado antes de evaluar. El catálogo inicial está vacío. Guarda los campos opcionales desconocidos como null en JSON o celda vacía en CSV con el nombre en missing_fields. En la salida v2 nunca añadas campos nuevos.

Después de la doble lectura, registra el acuerdo previo y conserva ambas versiones. Un adjudicador ciego determina suficiencia, identidades y hechos comparables. Para usar episode_profile convierte los campos JSON y booleanos a sus tipos y entrega por documento id, stage, adjudicated y episodes. Para crosscheck prepara el mapa completo de versiones a listas de eventos adjudicados. Una lista vacía exige ausencia de episodios revisada. Si hay un cruce de sucesos, une las historias por componente de eventos y excluye exposiciones previas de la evaluación posterior o recaba una cohorte nueva. Documenta el motivo y congela el nuevo manifiesto antes de contrastar.

## Contrato de cálculo

Usa src.route63.consolidate para una sola versión con todas sus ventanas, provistas de id, text_hash, window, source y raw. Verifica antes la lista de rangos contra el manifiesto firmado. La clave de cinco campos usa los nombres canónicos adjudicados. La firma de procedencia añade IDs y citas, en orden. La misma firma presente en distintas ventanas del documento se cuenta con el máximo número de copias locales. Conserva ventanas de procedencia, copias y colisiones. Si dos descripciones señalan la misma ocurrencia con evidencia distinta, conserva la ambigüedad para revisión. Cualquier fusión adicional necesita una regla congelada común.

Usa src.route63.paired con las filas de protocol/evaluator.md. El atributo events es obligatorio, incluso cuando la lista está vacía. Convierte primero los fallos a ⊥ y retira episodios de dimensiones inválidas. No elimines los documentos ni sus referencias. Solo con los tres sistemas y sus familias alineadas procede el análisis. El método usa los conteos por documento antes de agrupar. Informa las comparaciones centradas y Holm exclusivamente para S. Si un estrato queda vacío en cualquier réplica, la comparación afectada queda sin confirmar. Los intervalos son marginales. Para explorar F1 como primaria, redacta antes una enmienda con regla de decisión, familia de hipótesis, exposición a B1 y muestra confirmatoria nueva. En esta edición no se activa esa modificación.

## Propuesta para Colab

El cuaderno independiente de colab requiere una copia privada del repositorio o del ZIP extraído. Ejecuta la revisión local con el cuaderno configurado sin acelerador solo tras el aviso correspondiente. La función dry usa metadatos de paquetes. No comprueba acceso remoto ni disponibilidad de GPU. El acceso operativo de B2 y B3 sigue pendiente. Los archivos de cada modelo solo se aprovisionarán tras autorización y con licencias resueltas por el titular.

La carpeta privada persistente debe estar fuera del repositorio, con un marcador PRIVATE_PERSISTENT creado tras revisar permisos, el corpus verificado y subdirectorios models/B1, models/B2 o models/B3. Cada subdirectorio requiere los archivos de una revisión exacta y un manifest.json del custodio con model_id, revision, access_confirmed (booleano) y sha256 (objeto de rutas relativas a huellas de archivos, excluyendo el manifiesto). Contrasta cada huella con su fuente antes de firmar el manifiesto. Para B1 se exigen además las huellas previas. No almacenes credenciales en el cuaderno.

El brazo original usa v2. El exploratorio antepone format_en.txt sin ejemplos. Ambos reservan 1.024 tokens. Se verifica el mensaje completo por plantilla. Si una ventana excede la capacidad, hay que rehacer el plan común antes de generar. Un cambio de tope es otra condición que se debe registrar. En GPU se propone BF16, una ventana por lote, SDPA y semilla 1701. El hardware y el lote difieren del diagnóstico de CPU, por lo que ambos brazos deben repetirse en el mismo entorno para aislar el efecto del formato.

Cada solicitud completada se guarda por ID y ventana antes de avanzar. Una salida inválida se conserva. No hay reintentos automáticos ni corrección del contenido. Ante interrupción, revisa los .partial, documenta la incidencia y conserva una copia antes de reanudar. Un checkpoint con identidad o huella distinta bloquea la continuación. Al terminar, respalda la carpeta privada y verifica cada huella antes de cerrar la sesión. Nunca exportes salidas literales o paquetes a GitHub.
