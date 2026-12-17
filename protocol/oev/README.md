# OEV · Especificación de desarrollo en CPU

Corte del 16 de diciembre de 2026 en Colombia. La campaña histórica se conserva en el commit 6ad049d1eb04357c6c450293a1dece5eff4cec6f. Este módulo no usa las anotaciones D1 ni las predicciones de los candidatos. No modifica el prerregistro. El nombre Ordinal Evidence Verifier es provisional.

## Alcance de la revisión

[literature.csv](literature.csv) reúne 17 referencias seleccionadas por pertinencia metodológica. La revisión dirigida combina ocho registros de la bibliografía histórica con nueve adiciones. Incluye preprints y actas, identificados por publicación. La búsqueda por título y tema cubrió ACL Anthology, PMLR, arXiv, OpenReview, NeurIPS y revistas de finanzas. El rastreo del nombre no acreditó exclusividad. Los estudios de atribución permiten separar literalidad y respaldo. La regresión ordinal condicional evita mezclar umbrales de episodios incompatibles. La hipótesis comprobable es una ganancia en S bajo el mismo presupuesto y las mismas propuestas. Su magnitud y su utilidad para VaR se desconocen.

## Marco y trazabilidad

[discovery.json](discovery.json) recoge búsquedas y pistas fuera de la captura federal. La consulta fue dirigida, sin pretensión de exhaustividad. Los nueve enlaces adicionales se limitan a metadatos hasta comprobar pertinencia, permiso, atribución, integridad y fecha. El listado de 50 URL contiene seis coincidencias previas. Se conservaron 44 capturas HTML con texto extraído en almacenamiento privado. Los enlaces de política orientan la revisión de permisos y no certifican todos los derechos. No se redistribuyen los cuerpos. El título y la fecha automáticos requieren comprobación editorial antes del uso.

[Inventario](../../results/oev/screen.csv). La verificación alcanzó las 135.940 filas históricas de once fuentes y 614 textos de contraste, incluidos 75 del marco federal previo. El procedimiento usa huellas normalizadas, coseno TF-IDF desde 0,85, MinHash desde 0,80 y revisión de coincidencias semánticas LSA desde 0,82. Este último umbral es exploratorio. Las familias manuales agrupan publicaciones relacionadas dentro del marco, sin implicar independencia estadística. Diez grupos requieren revisión y no hay admisiones nuevas. Los campos de cribado describen motivos de exclusión o revisión y nunca calificaciones. En una nueva captura, contrastar SHA-256 y registrar cualquier cambio como versión nueva.

Mantener un suplemento dirigido separado del muestreo representativo. Definir ventanas, probabilidades y estratos de fuente antes de muestrear. El inventario está sesgado hacia fraude y supervisión. La cobertura de mercado, liquidez, incertidumbre y normalidad necesita un marco más diverso. Los enlaces a fuentes corporativas o internacionales no autorizan por sí solos la reutilización. La revisión de eventos debe identificar traducciones, continuaciones y exposiciones previas. La función eligibility.confirm bloquea repartos con evidencia incompleta de estos controles o solapamiento. D3 debe comenzar después de D2. Quedan cerradas las reservas históricas.

## Diez candidatos

[models.json](models.json) complementa el registro original con el commit de cada editor, identificador Git de tokenizer.json, huella SHA-256 de la plantilla de chat pública, arquitectura, precisión declarada, licencia y recuento de parámetros. El hash Git del objeto difiere del SHA-256 del contenido. Se verificó el segundo para los siete tokenizadores públicos con la cadena sintética en models.py. M3, M5 y M6 requieren acceso previo del editor para comprobar los bytes y la configuración local. Las ventanas indicadas para esos tres proceden del registro anterior. Las licencias de Llama y Gemma requieren revisión antes de operar. No se descargaron pesos.

Se propone BF16 en A100 con al menos 40 GB. La memoria mínima de pesos es 2P bytes y el cómputo nominal por 4.096 tokens se aproxima por 2P por token. Estas cotas excluyen caché, atención adicional, activaciones y soporte de kernels. La compatibilidad es preliminar en los diez casos. El mínimo de contexto es 4.096. Descontar 1.024 de reserva y cada plantilla antes de fijar las ventanas comunes. Costo monetario y tiempo reales pendientes.

## Modelo, evaluación y ablaciones

El prototipo consume episodios ya estructurados, representaciones externas y marcas de contradicción por umbral. El módulo de verificación comprueba ID y fragmento literal. Un revisor independiente define el respaldo. No se infiere veracidad de la mera coincidencia. Con p entradas, h unidades y E episodios, los parámetros son (p+1)h+4(h+1) y el costo de red por documento es O(Eph+4Eh). El objetivo usa entropía cruzada en conjuntos de riesgo anidados. Cada factor sigmoide multiplicado por exp(−λc) pertenece a [0,1], por lo que los productos decrecen débilmente y sus máximos conservan ese orden. Un indicador nuevo solo puede reducir un producto si λ es positivo. No se deduce calibración del máximo. λ=0 es el control. Una marca de contradicción debe proceder de controles disponibles también en inferencia, nunca de la etiqueta de prueba.

El ensayo sintético de cinco semillas usa tres unidades ocultas para probar la ruta informática. El protocolo prospectivo mantiene 32 como referencia y una regresión logística ordinal de enlace acumulativo como control de menor complejidad. Comparar en desarrollo con CORAL y CORN antes de fijar la dimensión final. Un solo parámetro de temperatura evita estimar varias curvas en estratos pequeños. La calibración isotónica y las garantías conformales se aplazan ante la falta de soporte y de intercambio demostrado. La abstención por margen bajo implica revisión y no suma un acierto. Una NE válida necesita motivo. La incertidumbre financiera U tiene su propia etiqueta.

Se mantiene S en replication/verifier.py y la regla de desempate registrada. En D2 se contrasta bilateralmente la diferencia de S en cada uno de los 45 pares con Holm, intervalos percentiles y prueba centrada de 10.000 réplicas. Agrupar por familia y ordenar cronológicamente. Bloques 1, 2, 4 y 8 conservan las cinco dimensiones. Cada réplica recalcula los estratos. Si falta soporte se suspende la confirmación. El efecto se informa con signo y en puntos de S. La simulación usa candidatos ficticios intercambiables y ningún ranking. El criterio confirmatorio D3 exige una mejora sobre el ganador superior a 0,02 y límite inferior positivo. Se mantienen por separado los 14 contrastes históricos de superioridad conjunta.

A0 es el ganador directo. A1 añade verificación literal. A2 añade gravedad condicional. A3 ajusta temperatura. A4 añade revisión. A5 aplica el tratamiento de contradicciones especificado antes de abrir D3. Sin indicadores independientes, A5 y A4 pueden coincidir. Evaluar A1−A0 hasta A4−A3 como cuatro incrementos y cuatro retiradas desde A5 (cotejo adicional, temperatura, revisión y penalización). En toda variante subsisten los requisitos de validez del evaluador. Las ocho hipótesis exploratorias de diferencia cero comparten Holm bilateral. Los incrementos dependen del orden y las retiradas miden el aporte condicionado al resto.

Las medidas secundarias incluyen macro-F1 y exactitud balanceada sobre clases presentes, MAE y kappa cuadrático entre pares graduables, cobertura, fidelidad y alucinaciones revisadas, Brier multiclase y ECE de diez intervalos. La curva de riesgo y cobertura de bench.diagnostic usa el argmáximo y agrupa empates. Reportar aparte el margen operativo. Un dato sin revisar no es una alucinación. Registrar p95 y costo por mil documentos con una duración por documento. Los indicadores de respaldo y alucinación requieren auditoría externa.

[Planificación sintética](../../results/oev/power_S.csv). Con mejora de 0,05, correlación inducida por 60 % de sorteos compartidos y shocks adyacentes, el escenario escaso alcanza 41,65 % en 700 familias con 45 pruebas y 64 % en 400 familias con una prueba. En la cuadrícula, 1.600 y 700 superan 80 % marginal respectivamente. Son escenarios de planificación, no mínimos exactos ni potencia conjunta. Las probabilidades sintéticas no proceden de D1.

## Reproducción

Usar Python 3.12, requirements.txt de esta carpeta y pytest. Ejecutar los comandos de regeneración en un directorio de trabajo limpio. La adquisición requiere conexión y fuentes sin cambios. El cribado requiere el CSV original y el marco privado previo en carpetas hermanas raw y frame.csv.

    python -m src.oev.models
    python -m src.oev.acquire ../private/oev_sources
    python -m src.oev.screen ../private/oev_sources ../private/corpus_btc_v1.csv
    python -m src.oev.synthetic
    python -m src.oev.planning
    python -m src.oev.figures
    python -m pytest -q tests/oev tests/financial_corpus tests/reference_expansion
    git show 6ad049d1eb04357c6c450293a1dece5eff4cec6f:jbook/Jupyter_Book_Bitcoin.zip > /tmp/base144.zip
    python scripts/build_book_v4b.py --previous /tmp/base144.zip --output /tmp/verificador154.zip

## Custodia

Se recuperaron las seis entradas del manifiesto de GitHub en un directorio aislado. El chequeo en proceso independiente autentica los 54 objetos mediante sus etiquetas GCM sin abrir las respuestas. Utiliza las claves existentes. Esta prueba no demuestra recuperación tras perder el entorno. Se probó el ciclo RSA-OAEP con material artificial. Respaldo_D1.html genera en el dispositivo del investigador un par RSA local. Solo el archivo público se puede transmitir. Guardar la parte privada en almacenamiento cifrado fuera de Git. Conservar el sobre cifrado por separado. Probar restore en otro equipo antes de retirar el entorno. No publicar claves ni introducirlas como argumentos.

    python -I scripts/oev_recovery.py selftest .
    python -I scripts/oev_recovery.py verify results/d1 DIRECTORIO_PRIVADO
    python -I scripts/oev_recovery.py wrap results/d1 DIRECTORIO_PRIVADO PUBLICA_D1.txt ../sobre.bin
    python -I scripts/oev_recovery.py restore results/d1 RUTA_PRIVADA ../sobre.bin ../nuevas_claves

El sobre cubre las tres claves del cierre D1. Los antiguos registros de bloque tienen custodia separada. Antes de iniciar la lectura B, respetar el protocolo y el plazo de D1.
