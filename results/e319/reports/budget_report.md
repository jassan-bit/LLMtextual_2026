# Presupuesto de ejecución

El límite de esta etapa es siete unidades con inicio de nuevas solicitudes prohibido desde seis. El tiempo comienza antes de la conexión, incluye la carga y termina al confirmar la desconexión. La tarifa observada debe ser estable y la telemetría verificable. Usar el máximo entre el cargo estimado por tiempo, el descenso del saldo y el máximo ya registrado. La reserva es el mayor de tres minutos o 0,75 unidades. Antes de cada solicitud se exige margen para su duración máxima más la reserva. Extracción de hasta 300 segundos y puntuación de hasta 30. Advertir y recalcular a las cuatro unidades, revaluar el coste restante a las cinco y bloquear nuevas solicitudes a las seis. El supervisor externo deberá vigilar también bloqueos durante la carga o un forward. No hay garantía de facturación mediante el reloj local.

A la tarifa histórica de 9,59 unidades/h la reserva de 0,75 equivale a 4,69 minutos. Las seis unidades se alcanzarían tras 37,54 minutos. La proyección central de E3.18 fue 1,90 unidades para 11,89 minutos. No mide el tiempo de custodia externa ni garantiza conclusión. No se ha observado una tarifa efectiva nueva.

## Observación del piloto

El panel de Recursos indicó 390,03 unidades antes de conectar la A100 y 390,03 al consultar tras cerrar. La tarifa observada fue 9,59 unidades/h, con 40 GB de memoria. El reloj del operador indicó unos 123 segundos desde la solicitud de conexión hasta la confirmación de desconexión. A tarifa constante ese intervalo representa aproximadamente 0,33 unidades. No equivale a una liquidación del proveedor. El lanzamiento aplicó una tarifa conservadora de 10 unidades/h, una provisión adicional de 0,05 unidades y 180 segundos de margen de conexión. El contador conservador de cierre indicó 246,1 segundos incluyendo dicho margen, equivalente a 0,734 unidades con la provisión. La CPU estándar para las comprobaciones mostró 0,08 unidades/h durante su uso. Tras el diagnóstico se verificó de nuevo la desconexión y tarifa cero. No se infiere coste cero del saldo mostrado. No hay una cifra definitiva de facturación ni autorización para reintentar.

## Segundo intento con la restricción de formato

El límite acumulado siguió en siete unidades. Se reservaron 0,95 para el consumo previo, sin afirmar que ese fuera el cargo final. El saldo mostrado antes y después fue 390,03. La tarifa observada de A100 fue 9,59 unidades/h. El control local usó 10 unidades/h, con 180 segundos añadidos por precaución. El panel de recursos se supervisó de forma independiente. El reloj del operador marcó aproximadamente 147 segundos entre la solicitud de conexión y la observación de la desconexión, equivalentes a aproximadamente 0,39 unidades a tarifa constante. Los 57,08 segundos entre el inicio registrado y la parada de la extracción están incluidos. El diagnóstico posterior usó CPU estándar, con tarifa observada de 0,08 unidades/h mientras estuvo conectada.

El contador conservador llegó a 301,2 segundos, incluyendo el margen de conexión. El cálculo acumulado de control de GPU fue 0,95 + 301,2 × 10 / 3.600 = 1,787 unidades. La diferencia de 5,213 frente al límite es un margen de planificación antes de conciliar la CPU y los cargos del proveedor. No constituye un saldo facturado ni permiso para otra llamada. Tras la comprobación se observó tarifa cero y ningún entorno conectado.

## Intento con identificadores

Se reservaron 2 unidades para el consumo anterior. La A100 indicó 9,59 unidades/h. El primer control que observó la desconexión llegó a los 101 segundos desde la solicitud de conexión, equivalentes a unas 0,27 unidades a tarifa constante. El contador conservador de 242,4 segundos ya incluye 180 de margen. A 10 unidades/h, el acumulado de control fue 2 + 242,4 × 10 / 3.600 = 2,6733 unidades. La comprobación posterior en CPU ocupó unos 49 segundos a 0,08 unidades/h, aproximadamente 0,0011 adicionales. Total de planificación aproximado de 2,675 sobre 7. El saldo visible siguió en 390,03 y la tarifa al cierre fue cero. La facturación definitiva sigue pendiente de conciliación.

## Cuarto intento completado

Se redondeó el consumo anterior a 2,70 unidades. El contador conservador de GPU sumó 367,6 segundos, incluidos 180 segundos de margen, a 10 unidades/h. El control acumulado quedó en 3,7211 unidades. Con unos 40 segundos de auditoría en CPU a 0,08 unidades/h, la estimación conservadora acumulada es 3,722 sobre 7.

El intervalo observado hasta confirmar la desconexión de A100 fue de unos 214 segundos a 9,59 unidades/h (aproximadamente 0,57 unidades). El saldo visible cambió de 390,03 a 389,52. El descenso observado y la estimación por tiempo son medidas alternativas. No se suman. El panel final indicó tarifa cero y ninguna conexión. La liquidación definitiva corresponde a Colab.

## Comparación humana en CPU

Se autorizó un máximo adicional de 0,1 unidades. La tarifa observada fue 0,08 unidades/h, con desconexión automática al terminar y temporizador de 25 minutos. El saldo visible pasó de 389,52 a 389,51 unidades. El descenso de 0,01 no constituye una liquidación individual del proveedor. Se confirmó tarifa cero y cero sesiones activas. No hubo inferencias adicionales.

## Auditoría posterior de las citas

Se mantuvo el límite adicional acumulado de 0,1 unidades. La sesión que esperaba entrada manual se interrumpió. La primera lectura del secreto agotó el tiempo de espera durante la autorización. Tras verificar el permiso del cuaderno se completó la auditoría en CPU a 0,08 unidades/h. El saldo visible al inicio y al final de esta revisión fue 389,51. El descenso visible desde el inicio de la comparación humana fue de 0,01. La interfaz indicó cero sesiones activas y tarifa cero al cierre. No se cargaron pesos ni se hizo inferencia.

## Comparación del extractor en los mismos cinco documentos

Se reservaron 3,85 unidades para cubrir el trabajo previo y sus comprobaciones. El contador conservador de GPU registró 313,4 segundos, que incluyen 120 segundos de margen. Con la tarifa de control de 10 unidades/h, el acumulado estimado a ese cierre fue 3,85 + 313,4 × 10 / 3.600 = 4,721 unidades. Las dos lecturas finales en CPU se limitaron a seis minutos cada una a 0,08 unidades/h. Aun reservando los doce minutos completos y redondeando, la estimación de control queda por debajo de 4,75 de 7 unidades.

Se observaron unos 221 segundos hasta confirmar la desconexión de la A100 a 9,59 unidades/h. El saldo de Colab antes de la comparación fue 389,51 y al cierre 388,91. El descenso visible de 0,60 es una medida alternativa al cálculo por tiempo y puede incluir liquidaciones tardías. El panel final indicó cero sesiones activas y tarifa cero.
