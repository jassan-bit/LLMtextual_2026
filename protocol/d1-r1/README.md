# D1-R1 · Reconstrucción autorizada del 17 de diciembre de 2026

La pérdida de acceso a las claves de D1 impide comparar la nueva transcripción con el contenido del cifrado anterior. Se conserva [D1](../../results/d1/) intacto. El nuevo paquete es [D1-R1](../../results/d1-r1/). No atribuirle la cadena, las firmas, las marcas temporales de captura ni la permutación históricas.

## Registro de procedencia

Se transcribieron 48 respuestas del usuario desde la conversación con asistencia de IA, expandiendo frases repetidas y normalizando encabezados. Se extrajeron directamente las otras dos fichas de textos adjuntos del usuario. Se conservaron las justificaciones sin adjudicar el fondo. La literalidad de las transcripciones del chat no tiene verificación independiente. La primera lectura ya había tenido asistencia de IA con revisión humana. La reconstrucción no cuenta como otra lectura.

Se retuvo el formulario estructurado de 001 y una sola aparición de 037 y 041. Para 011 y 034 se seleccionó la primera ficha de cada adjunto por identificación, fecha, asunto y rango de segmentos coincidentes. Se descartaron las continuaciones de otros documentos con los mismos números y las fichas fuera de 001–050. Se conservan 50 identificadores, 250 decisiones y 250 justificaciones. Las referencias principales existen en sus documentos. De 518 extractos detectados entre comillas, la regla histórica encontró coincidencia en el segmento para 506. Los otros 12 requieren revisión posterior de literalidad o atribución. No se modificaron calificaciones por ese motivo. La detección automática no certifica pertinencia ni exactitud económica.

Los registros derivados tienen una cadena de SHA-256 nueva y un compromiso final dentro del contenedor A. Se cifraron separadamente A, records, B y link, y los 50 formularios B dentro de forms.zip. La clave de A protege también records. Las otras dos claves corresponden a B y al enlace. Se comprobaron las etiquetas de autenticación de los 54 objetos nuevos. La correspondencia se generó con semilla nueva y el método de ordenamiento anterior. Se cotejó el cuerpo de todos los PDF bilingües después de sustituir los encabezados. Quedan prohibidas la mezcla entre ediciones y la reutilización de una respuesta de la serie anterior como respuesta de B.

## Custodia y apertura

El [asistente local](Respaldo_D1.html) genera en el navegador del custodio una pareja RSA de 3072 bits y cifra su componente privado con AES-GCM y PBKDF2-SHA256. Descargar el HTML y abrirlo localmente. Guardar el archivo PRIVADO y la frase por separado, sin compartirlos. Para completar el respaldo, comunicar exclusivamente PUBLICA_D1_R1.txt. Verificar su procedencia antes de ejecutar wrap. La existencia de ese archivo público por sí sola no restaura el estudio.

El custodio técnico puede usar desde la raíz los comandos siguientes. Las rutas externas son ejemplos. El sobre RSA debe conservarse además en un medio independiente del entorno temporal. El último comando es exclusivamente local en el equipo del custodio con Python y cryptography. Solicita la frase en la terminal sin mostrarla y exige una carpeta nueva externa al repositorio.

~~~text
python scripts/oev_recovery.py verify results/d1-r1 RUTA_CLAVES_R1
python scripts/oev_recovery.py wrap results/d1-r1 RUTA_CLAVES_R1 PUBLICA_D1_R1.txt RUTA_EXTERNA/sobre_R1.bin
python scripts/d1_r1_restore.py RUTA_EXTERNA/PRIVADO_D1_R1.json RUTA_EXTERNA/sobre_R1.bin RUTA_NUEVA
~~~

B sigue sin iniciar. Para administrar B, trasladar los seis archivos y SHA256SUMS de R1 a una carpeta privada nueva, extraer allí los 50 objetos cifrados del ZIP y usar next_form con la clave B de R1 y requested=True sólo a petición expresa. No mostrar la correspondencia ni A. Registrar el intervalo respecto al cierre histórico y por separado la exposición durante la reconstrucción, el posible recuerdo y la asistencia efectiva. El control de fecha original se conserva como referencia histórica. No hay mínimo de espera. Mantener los registros posteriores de B en la misma edición. Revisar las incidencias de citas sólo después del cierre y antes de adjudicar sin mirar las predicciones.

## Verificación local del paquete inicial

Desde la raíz, ejecuta `python scripts/d1_r1_package.py Datos_R1.zip` para reunir los seis archivos congelados y el manifiesto de R1 en un ZIP sin compresión. El programa comprueba la huella del paquete y exige un destino nuevo. Guarda el ZIP fuera del entorno temporal. Incluye los formularios en blanco cifrados. Las respuestas posteriores de B necesitarán su propio respaldo incremental.

Después de recibir el sobre de la pareja RSA de 3072 bits creada con el asistente, descarga [Verificar_D1.html](Verificar_D1.html). Ábrelo sin conexión en Chrome o Edge y selecciona localmente el JSON privado, el sobre y Datos_R1.zip sin extraer. Introduce la frase sólo en esa página. El verificador recupera las claves en memoria, comprueba el paquete, el manifiesto, los seis hashes y autentica 54 objetos mediante Web Crypto. Descarta el contenido sin interpretarlo. No exporta archivos. Conserva el sobre y los datos por separado de la frase. Comunica sólo el resultado.

El ensayo técnico con una pareja efímera en Node Web Crypto aceptó el paquete correcto y rechazó frase errónea, sobre alterado, paquete alterado y clave de formularios incorrecta. Queda pendiente la comprobación independiente en Windows. Tras confirmarla se podrá usar el [mensaje de continuidad](Continuidad_B.txt) en un contexto separado con acceso seguro al mismo almacenamiento. No iniciar B sin solicitud expresa.
