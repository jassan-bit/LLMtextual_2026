# Estado C · Preparado para validación en tiempo real

La entrega verifica componentes en CPU. El lanzamiento está bloqueado de forma incondicional. El notebook es un instrumento de auditoría. No contiene un cargador ni puede consumir una autorización. No basta cambiar execution_enabled.

|Área|Evidencia local|Antes de aceptar una ejecución real|
|---|---|---|
|Tokenización|Tres artefactos verificados, A/B 32 y 33|Comparar plantilla del runtime con la local y repetir el control en cada prefijo, incluidas citas|
|Logits|Identidades, máscaras y estabilidad comprobadas|Revisión de pesos, alineación real, dispositivo, modos y comparación con referencia directa|
|Custodia|Diario local autenticado, recuperación sintética y ancla en memoria|Destino privado, clave independiente, ancla confiable y restauración en otra sesión|
|Gasto|Reloj simulado y control de límites|Tarifa y telemetría verificadas, supervisor, reserva y cierre de sesión comprobado|
|Permiso|Cero llamadas y bloqueo incondicional|Versión habilitada por separado con verificación del permiso explícito y de su alcance|

La revisión habilitada deberá integrar el adaptador de custodia, el supervisor y el verificador de autorización. Las pruebas de arranque que impliquen consumo requieren permiso previo y deben presupuestarse dentro de su alcance. Ninguna ejecución de prueba está implícitamente autorizada.

Detenerse ante la primera discrepancia de huella, límite, prefijo, máscara, memoria, esquema, ID, telemetría o custodia. Detenerse también tras la quinta fuente. Conservar los datos autenticados, bloquear nuevas solicitudes, registrar el incidente de forma privada y solicitar el cierre supervisado. No repetir una solicitud cuyo resultado sea desconocido. Una extracción vacía conserva la pregunta binaria. Una extracción corrupta bloquea el caso.

El estado C no permite concluir que los márgenes separan las clases. No se evaluará calibración con cinco documentos ni se elegirán prompts observando sus aciertos.
