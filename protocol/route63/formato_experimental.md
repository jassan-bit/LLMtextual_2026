# Control de estructura para un experimento posterior

**Actualización del 14 de diciembre.** El [motor de generación estructurada](structured_v2.md) añade la integración con Transformers en un experimento separado. El texto siguiente documenta el prototipo original.

El requisito de salida de E1 es un arreglo JSON de cinco objetos en el orden M, C, L, R y U. La generación libre permite que un modelo añada texto, repita campos o termine antes de cerrar el arreglo. Indicar el formato en la instrucción puede resultar insuficiente.

El [prototipo](../../src/format_guard.py) aplica la restricción antes de emitir cada fragmento. Mantiene los prefijos compatibles con una forma compacta del esquema v2 y acepta el fin de secuencia únicamente después de cerrar el arreglo completo. Fija el orden de las claves. El modelo conserva la decisión del grado y el texto de cada justificación. Para NE exige explicar el dato faltante y una lista vacía de episodios. Para los demás grados exige al menos un episodio, identificadores y citas. Ningún valor de riesgo se completa por defecto.

## Alcance comprobado

Las [pruebas sin modelos](../../tests/test_colab_guard.py) comprueban el primer token, el orden de las dimensiones, los tipos, las cadenas con comillas y acentos, las listas de episodios, el final prematuro y los delimitadores externos. Un contraejemplo ficticio pasa el filtro estructural con una cita inventada. El control posterior de procedencia la rechaza. También se conserva el rechazo original de las salidas inválidas.

~~~bash
python -m unittest discover -s tests -p 'test_colab_guard.py' -v
~~~

Este control no modifica predicciones registradas. El prototipo opera sobre fragmentos ya decodificados y carece de integración con los tokenizadores reales. Falta medir la tasa de aceptación de cada vocabulario, las secuencias de bytes parciales, el costo del filtrado y los cierres antes del límite. Siguen siendo necesarias las comprobaciones de máximos, duplicados, paralelismo de listas, evidencia literal y respaldo humano. Un prefijo incompleto al alcanzar el límite sigue siendo un fallo.

## Condiciones de otra evaluación

Documentar el cambio de procedimiento antes de utilizarlo en otro piloto. Conservar el mismo contexto autorizado, fijar el presupuesto, verificar la decodificación incremental de cada tokenizador y comparar las tres versiones con la misma política. Medir validez, información omitida, frecuencia de NE, respaldo y latencia. La cohorte expuesta sirve para desarrollo. La confirmación requiere una evaluación independiente. La autorización de 174 solicitudes de la corrida actual no incluye este experimento.
