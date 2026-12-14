# Primer uso del archivo cifrado de V3.1

El [cuaderno original](E1_estructura_v3.ipynb) y sus huellas siguen intactos. El [control de primera configuración](preparar_clave_v31.py) ofrece una alternativa para crear la clave en la salida interactiva de Colab. Solo se usa si faltan tanto la clave como el índice de producción. El script no escribe en GitHub.

## Comprobaciones previas

1. Verificar el historial de la rama `v31-archivo` para `results/sealed/E1-ESTRUCTURA-V3-01`. Si existe o existió un índice, recuperar la clave original. Crear otra impediría leer los datos anteriores.
2. Trabajar en CPU, con la generación desactivada. Abrir la sección Secretos. Preparar la fila de `E1_ARCHIVE_KEY` y comprobar que su campo de valor esté vacío.
3. En el mismo cuaderno, cargar el código de la revisión verificada. El control se detiene cuando Colab indica que la clave ya existe o que falta acceso. El indicador `archivo_nuevo` constituye una confirmación del operador tras revisar la rama.

## Creación y conservación

- **Arrastrar clave a Value** genera 32 bytes con Web Crypto al iniciar el arrastre. Llevar el botón directamente al campo de valor del nuevo secreto. La transferencia contiene 64 caracteres hexadecimales y se limita a un intento por instancia. El control no usa el portapapeles, no devuelve el valor a Python y no escribe en GitHub.
- Soltar únicamente sobre el campo privado. Una entrega fuera de ese campo puede exponer la clave. En tal caso descartar esa clave antes de crear el índice y comprobar el destino. El estado del botón por sí solo no acredita el guardado.
- Confirmar el guardado en Secretos, habilitar el acceso del cuaderno autorizado y conservar una copia de recuperación en el gestor personal del responsable. Nunca pegar el valor en una celda, un documento público o un chat. Si ya se creó el índice, mantener la misma clave para todas las reanudaciones.
- Antes de iniciar intentos, comprobar capacidad, ausencia de reservas y coincidencia del índice recuperado en dos procesos. Aplicar las [reglas de custodia](../protocol/route63/release_v31.md) incluso tras una interrupción.

## Pruebas

Ejecutar desde la raíz `python -m unittest discover -s tests -p test_v31_key_widget.py`. La prueba con Node.js simula el navegador y usa bytes de prueba. No escribe en el portapapeles real.
