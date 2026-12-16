# D1 · Tercer bloque de calibración retrospectiva

## Del inventario a los textos completos

Antes de la ampliación, la lectura A cubría 20 de 50 documentos y 100 decisiones. Siete fichas proceden de Bitcoin Optech y trece del Departamento de Justicia. Se verificó la integridad de ambos registros sin adjudicar las respuestas. El cierre posterior de las 50 fichas se documenta en el capítulo 142. Las anotaciones proceden de mensajes recibidos en conversación. No se ha certificado una segunda lectura independiente.

El archivo contiene 135.940 versiones de 125.897 historias. En 815 versiones hay cuerpo autorizado. Las otras 135.125 conservan metadatos o titulares. Hay 21.562 registros sin URL original y 114.973 sin hora UTC de publicación. Estas carencias se superponen. Tras consolidar en inglés quedan 224 textos, incluidos 127 de desarrollo. Su uso previo o reserva impide contarlos como nuevas fichas financieras.

Se examinaron 75 publicaciones de seis organismos. De ellas, 69 corresponden a 2015–2024. Se descartaron 22 por vínculo insuficiente o mixto con Bitcoin, 14 por relato relacionado y una por posible solapamiento. Las seis fuera del periodo se excluyeron antes de la selección. De 32 elegibles se retuvieron 30.

## Cuotas temáticas y selección reproducible

La unidad es el acontecimiento o la publicación institucional que origina una alerta. Los cupos de mercado, crédito, liquidez, regulación e incertidumbre fueron 7, 6, 7, 3 y 7. El inventario ofreció 7, 6, 7, 5 y 7. Ocho de los trece documentos del bloque anterior ya tenían tema regulatorio. Limitarlo a tres reduce su peso del 61,5 % de ese bloque al 10 % del nuevo. La concentración de los cupos es 192/900 = 0,2133 frente a 0,2000 para cinco cuotas iguales. Esta comparación describe equilibrio temático y no optimiza potencia.

El sorteo sin reemplazo usó semilla base 1701, un desplazamiento fijo por tema y una permutación del conjunto. La probabilidad condicional dentro del inventario fue 3/5 para regulación y 1 en los demás temas. La búsqueda previa fue dirigida. Un texto puede tocar varios temas. Sus etiquetas futuras pueden estar desequilibradas y no permiten estimar prevalencias poblacionales.

D0 conserva 17 boletines del piloto. Los 51 y 35 documentos históricos de prueba permanecen separados. Las futuras muestras D2 y D3 requieren fijación y contraste por acontecimiento. Ni las predicciones ni las respuestas se usaron para el sorteo.

## Fechas, versiones y familias de acontecimientos

Los 30 textos se distribuyen por año de publicación original de 2017 a 2024 en 3, 5, 4, 1, 2, 5, 3 y 7 documentos. Para cinco alertas de la FTC difieren la marca original del artículo y la fecha visible. Se conservan ambas. Las fichas usan la primera. La fecha histórica no prueba que el texto recuperado en diciembre de 2026 estuviera disponible entonces. Las versiones corregidas y las traducciones solo sirven para lectura retrospectiva.

La normalización Unicode, las minúsculas y los espacios preceden al cálculo de SHA-256. Se compararon títulos y cuerpos por separado, incluidos los 224 textos históricos en inglés. Se combina coseno TF-IDF de unigramas y bigramas de al menos 0,85 con coincidencia MinHash de al menos 0,80 sobre trigramas y 128 permutaciones. Se agrupan los enlaces transitivos. Entre los 75 candidatos hay 75 cuerpos normalizados distintos, 74 grupos por cuerpo y 73 por título. La revisión de nombres, actuaciones sucesivas y descripciones produjo 58 familias editoriales provisionales. Quedaron 30 distintas en la selección. Los grupos por texto y por título no son exclusiones acumulativas.

Compartir contexto de mercado, instituciones o lenguaje jurídico puede inducir dependencia. El agrupamiento reduce la repetición sin demostrar independencia estadística.

## Lectura bilingüe y custodia de los registros

El tercer bloque contiene 11 textos de la CFTC, ocho de la SEC, seis de la FTC y cinco del Departamento de Justicia. La diversificación sigue limitada por el idioma, la jurisdicción estadounidense y la abundancia de actuaciones de supervisión.

Los 30 PDF ocupan 76 páginas y contienen 611 segmentos en inglés con traducción de apoyo al español preparada con IA. Las 14.421 palabras se cuentan por espacios en el cuerpo extraído, incluidos encabezados internos. Se conservan párrafos cuando las oraciones no se pueden emparejar de forma segura. Se cotejaron cifras, texto extraído de ambas columnas y secuencias de identificadores. En LR 25571 se restauraron caracteres dañados en los nombres de dos organismos lusófonos. Se conserva el original con su huella. El control automático no sustituye la revisión bilingüe independiente.

El inglés prevalece. Se aplica la rúbrica v2 sin cambios. NE se codifica como −1 fuera de la escala ordinal. Los paquetes A y B usan claves y órdenes separados. Cada nueva entrada conserva la respuesta, la procedencia, la hora UTC y la huella de la anterior. AES-GCM protege la integridad. La custodia de claves entre entornos debe verificarse antes de migrar. No se han ejecutado inferencias nuevas ni se ha evaluado el efecto sobre VaR.

## Reproducción

Instalar las dependencias de requirements.txt de esta carpeta con Python 3.12. sources.csv identifica las páginas, fechas, hora de recuperación, permisos y huellas. Para materiales excluidos las huellas corresponden al texto extraído sin certificar integridad. Los motivos se aplican una vez por documento. lock.json permite comprobar el manifiesto privado sin exponer la asignación.

    python -m src.financial_corpus.extension RAW CSV_ORIGINAL DESTINO_NUEVO FRAME_PRIVADO
    python -m src.financial_corpus.figures_c3
    python -m pytest -q tests/financial_corpus tests/reference_expansion

RAW es el directorio externo de capturas. Si faltan, se descargan de la lista validada. Un cambio de título, cuerpo o fecha bloquea la reproducción. La captura actual no restaura el HTML histórico. El responsable autorizado puede reconstruir FRAME_PRIVADO desde audit.enc con las columnas index, url, event, review en orden de captura y terminadores LF. Verificar la huella antes de reproducir.

Para regenerar los PDF usar forms_c3.build con el plan privado verificado, traducciones por párrafo y destino nuevo. Se requieren las fuentes DejaVu Sans. La función freeze solo se usa para un lote nuevo con claves en otra ubicación. La lectura se reanuda con reader.resume y se registra con annotate_c3.intake. Las citas ambiguas exigen cotejo manual antes del registro.

[SEC](https://www.sec.gov/about/webmaster-frequently-asked-questions) · [CFTC](https://www.cftc.gov/WebPolicy/index.htm) · [FTC](https://www.ftc.gov/policy-notices/website-policy) · [DOJ](https://www.justice.gov/legalpolicies). Se utilizaron textos federales institucionales. Se excluyeron materiales externos, marcas y comentarios.

Para reconstruir el libro, recuperar el insumo anterior desde el historial de Git y ejecutar el constructor.

    git show 2b196ee86b64e2a05d03af5ebd2a2be23b43e2a6:jbook/Jupyter_Book_Bitcoin.zip > /tmp/base-c3.zip
    python scripts/build_book_v4b.py --previous /tmp/base-c3.zip --output /tmp/book-c3.zip

Verificación local de esta edición. Las 24 pruebas pasaron. Se cotejaron las 149 páginas HTML y sus 24.503 enlaces locales. Los cuatro gráficos son vectoriales. Las 522 inferencias históricas se conservan sin volver a ejecutar modelos.
