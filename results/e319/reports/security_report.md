# Custodia

El adaptador requiere ID y nombre exactos del repositorio privado, visibilidad privada y permiso de escritura. Se rechazan redirecciones y actualizaciones de objetos ya creados. Se deriva una clave separada por ejecución mediante HKDF-SHA256. Se usa el sobre autenticado de E3.18 con sal, secuencia y nonce por evento. La lectura verifica el contenido en el commit de escritura. El control con sustituto en memoria no prueba persistencia. Antes del primer gasto se exige recuperación remota desde otro proceso, prueba de interrupción, ancla independiente y clave duradera. Ningún secreto forma parte del cuaderno público.

## Verificación remota realizada

Se comprobó la visibilidad privada y el acceso restringido al repositorio secundario. La recuperación del registro artificial funcionó en otra sesión de Colab. El paquete de cinco entradas se autenticó en CPU y GPU. La referencia humana y las credenciales no se incluyeron en las entradas.

La primera consulta dejó un inicio y un evento de parada. La escritura remota del segundo evento tuvo éxito, pero la comparación local de lectura notificó estado desconocido. El diagnóstico reproducido en CPU confirmó que las tuplas del error y la extracción se convierten a listas al serializar en JSON. Se verificaron ambos commits, la cadena de hashes y las etiquetas de autenticación desde una nueva sesión. El registro de parada conserva la generación original. Se corrigió la comparación posterior normalizando el evento antes de escribirlo, con prueba sintética de regresión. Esta corrección no modifica la salida del modelo ni valida la extracción.

## Ejecución con restricción de formato

El nuevo espacio de registros conservó intacta la ejecución previa. Se comprobaron los dos commits de inicio y parada, su encadenamiento y la autenticidad de la generación incompleta en otra sesión. La huella del prefijo usado coincidió con la reconstrucción desde la entrada cifrada y la plantilla nativa. No se repitió ninguna solicitud ni se trasladaron registros individuales al repositorio público.

## Comprobación tras cargar los pesos

Se bloqueó el inicio por una respuesta HTTP inesperada al consultar los metadatos del repositorio. La revisión posterior del árbol privado confirmó que no se añadió ningún evento para este intento. Los dos intentos anteriores siguen separados. El diagnóstico solo registra el estado HTTP, si se indicó cuota agotada y si existe una instrucción de espera. Omite cuerpos, URL, valores de cabeceras y credenciales.

## Cierre del piloto completado

Los 60 eventos cifrados de las 30 solicitudes se conservaron en el repositorio privado. La auditoría posterior en CPU verificó la cadena completa, su huella final y la coincidencia de las decisiones con los logits. El informe público contiene agregados. Se retiraron las celdas temporales y se verificó la desconexión. Las etiquetas humanas individuales permanecieron fuera de Colab.

## Cruce con D1

Se verificó la cadena cifrada del piloto y se procesó la referencia en la sesión temporal de CPU del mismo cuaderno. La frase se introdujo en un campo oculto. Se utilizaron las funciones de validación y comparación del proyecto sin pedir otro token de GitHub. Se retiraron las copias temporales del paquete de transferencia y se confirmó el cierre de la sesión. Solo se publican agregados.

## Comparación del extractor

Una escritura sintética previa en CPU fue rechazada por falta de permisos. Tras habilitar temporalmente la escritura solo en el repositorio privado autorizado, se comprobó el guardado y la relectura autenticada antes de activar la GPU. Se preservó la cadena original y se usó una ruta diferente con subclaves propias. Los 60 eventos adicionales quedaron bajo cifrado. Se devolvió el permiso a solo lectura y se comprobó en GitHub. La evaluación posterior solo necesitó acceso de lectura. Los paquetes temporales de transferencia se retiraron tras la comparación.
