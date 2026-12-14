# Primer uso del archivo cifrado de V3.1

El [cuaderno original](E1_estructura_v3.ipynb) y sus huellas siguen intactos. El [control de primera configuración](preparar_clave_v31.py) ofrece una alternativa para crear la clave en la salida interactiva de Colab. Solo se usa si faltan tanto la clave como el índice de producción. El script no escribe en GitHub.

## Comprobaciones previas

1. Verificar el historial de la rama `v31-archivo` para `results/sealed/E1-ESTRUCTURA-V3-01`. Si existe o existió un índice, recuperar la clave original. Crear otra impediría leer los datos anteriores.
2. Trabajar en CPU, con la generación desactivada. Comprobar que el portapapeles sea privado. Si se sincroniza o mantiene un historial accesible a terceros, preferir el generador del gestor personal.
3. En el mismo cuaderno, cargar el código de la revisión verificada. El control se detiene cuando Colab indica que la clave ya existe o que falta acceso. El indicador `archivo_nuevo` constituye una confirmación del operador tras revisar la rama.

## Creación y conservación

- **Probar copia** utiliza una cadena pública que el archivo rechazaría como clave.
- **Crear y copiar clave** utiliza Web Crypto para generar 32 bytes en el navegador y copia 64 caracteres hexadecimales. La salida del cuaderno contiene el código del control y los mensajes de estado. El valor no se incrusta en el código, no se muestra y el control no lo devuelve a Python.
- Pegar el valor únicamente en el secreto `E1_ARCHIVE_KEY` de Colab y en el gestor privado del responsable. Activar el acceso para el cuaderno de V3.1. Nunca pegarlo en una celda o un chat. El botón se desactiva tras una copia correcta en esa instancia. No volver a generar la clave.
- **Reemplazar copia con texto neutro** sustituye la copia actual. Los gestores del historial del portapapeles pueden retener copias anteriores.
- Antes de iniciar intentos, comprobar capacidad, ausencia de reservas y coincidencia del índice recuperado en dos procesos. Aplicar las [reglas de custodia](../protocol/route63/release_v31.md) incluso tras una interrupción.

## Pruebas

Ejecutar desde la raíz `python -m unittest discover -s tests -p test_v31_key_widget.py`. La prueba con Node.js simula el navegador y usa bytes de prueba. No escribe en el portapapeles real.
