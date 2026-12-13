# Validación de cinco señales de riesgo de Bitcoin

[Cuaderno privado de trabajo](https://colab.research.google.com/drive/1u0dHBIVj3RzPWi3P-7LqGWL6rNniNmkv) · [Fuente limpia](LLMtextual.ipynb) · [Plan](../protocol/route63/plan.json)

El 13 de diciembre de 2026 se autorizó hasta un máximo de 174 solicitudes en Colab Pro+, con los permisos vigentes, sin aceptar licencias ni adquirir unidades adicionales. La copia de trabajo conserva el cuaderno original con el que hubo edición simultánea. La versión 25 permanece desactivada y fuera del lote de cuadernos.

## Alcance

Se estudia el cambio de formato en dos condiciones, original y compacta. La condición compacta añade la aclaración de JSON del protocolo antes de la instrucción original. El orden es M, C, L, R y U. No se eliminan delimitadores ni se corrige una extracción después de ver la respuesta. La dimensión con grado numérico exige cita y revisión semántica humana independiente.

| Modelo | Revisión | Ventanas por condición |
|---|---|---:|
| Qwen/Qwen2.5-1.5B-Instruct | 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | 29 |
| meta-llama/Llama-3.2-1B-Instruct | 9213176726f574b556790deb65791e0c5aa438b6 | 29 |
| google/gemma-2-2b-it | 299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8 | 29 |

La evaluación es exploratoria. La versión del motor, el dispositivo y la composición del lote pueden diferir del piloto inicial en CPU. Se compara cada formato bajo la misma sesión por modelo. Se usa BF16, SDPA, generación voraz, 1.024 tokens máximos, una ventana por lote y semilla 1701. Primero se validan las plantillas nativas disponibles. Si falta acceso a un modelo, se documenta y se deja fuera de la ejecución sin sustituirlo. No se publica ninguna clasificación basada en una terna incompleta.

## Reproducción

1. En la raíz de una copia limpia con las dependencias de E1, ejecutar las pruebas locales con el siguiente comando. Solo usan controles artificiales.

~~~bash
python -m unittest discover -s tests -p 'test_*colab*.py' -v
~~~

2. Para regenerar el paquete de código, usar una ruta de salida nueva fuera del repositorio. La selección de textos requiere custodia autorizada. El segundo comando comprueba la huella del corpus y escribe solamente el subconjunto de validación y los paquetes para lectura privada.

~~~bash
python colab/pack_session.py ../LLM_E1_v2.zip
python -m src.colab_validation /ruta/privada/corpus_btc_v1.csv ../validacion_privada
~~~

3. Conservar el ZIP de código y validation_17.json en la carpeta privada LLM_BTC_privado de Mi unidad. El cuaderno verifica ambas huellas. El código excluye datos de entrenamiento y reserva del paquete. Las respuestas originales permanecen en results/E1-COLAB-VALIDACION-01 dentro de esa carpeta privada. Los archivos .attempt reservan cada llamada antes de generar. Si hay un intento sin resultado, detener la ejecución y revisar la incidencia. No eliminar marcas para repetir errores. No ejecutar dos sesiones a la vez.
4. La lectura de modelos restringidos usa el secreto de Colab HF_TOKEN con acceso de lectura y permisos del titular. Los pesos se verifican contra las revisiones del proveedor y permanecen en almacenamiento temporal. Nunca registrar credenciales, paquetes de lectura, predicciones originales ni citas en Git.
5. La asignación ciega selecciona las 17 versiones de validación dentro del plan original. El custodio debe entregar por separado cada paquete al lector correspondiente tras confirmar su autorización. Registrar grado, cita y episodio por dimensión. Verificar vínculos entre historias, calcular acuerdo antes del consenso y adjudicar las diferencias. La lectura de validación no cubre los casos de práctica y entrenamiento. El modelo y las condiciones deben permanecer ocultos durante las revisiones de evidencia.

Los resultados de formato son diagnósticos técnicos. Hasta disponer de juicios humanos, las métricas S y micro-F1 comparadas quedan sin estimar. Los tiempos y tokens no se convierten a costo monetario sin una tarifa comprobada.
