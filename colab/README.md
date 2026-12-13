# Validación de cinco señales de riesgo de Bitcoin

[Abrir desde GitHub en Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/LLMtextual.ipynb) · [Fuente limpia](LLMtextual.ipynb) · [Plan](../protocol/route63/plan.json)

El 13 de diciembre de 2026 se autorizó hasta un máximo de 174 solicitudes en Colab Pro+, con los permisos vigentes, sin aceptar licencias ni adquirir unidades adicionales. El repositorio privado es el único destino de los resultados permitidos. La ejecución no monta ninguna unidad externa. El cuaderno actual tiene una configuración L4 y se abre desde GitHub. La versión 25 permanece desactivada y fuera del lote de cuadernos.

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
python colab/pack_session.py ../LLM_E1_GitHub.zip
python -m src.colab_validation /ruta/privada/corpus_btc_v1.csv ../validacion_privada
~~~

3. Abrir el cuaderno desde GitHub y permitir la lectura del repositorio privado solo si la cuenta está autorizada. Usar el secreto GITHUB_TOKEN con permisos de contenido limitados a este repositorio. El programa verifica que el repositorio es privado y comprueba la huella del código antes de usarlo. Elegir el archivo validation_17.json en el selector de la sesión temporal. El corpus completo y el archivo de validación no se suben a GitHub.
4. La lectura de los modelos restringidos usa HF_TOKEN con el acceso aprobado por cada titular. No se aceptan licencias automáticamente. Los pesos se verifican y permanecen en la sesión temporal. Los textos, respuestas originales y citas se pierden al liberar la sesión. Esta limitación afecta a una futura revisión humana de las salidas originales.
5. Cada condición se reserva por creación exclusiva en results/colab/E1-COLAB-VALIDACION-01 antes de generar. El programa conserva temporalmente cada salida y el intento. Solo publica al completar una condición los conteos, grados, identificadores seudónimos de versión, huellas de salida, indicadores de formato, tiempos y consumo. Una reserva sin resultados requiere revisar el incidente. No se autoriza borrar la marca ni repetir los fallos. El límite es 174 solicitudes entre todas las sesiones.
6. La asignación ciega selecciona las 17 versiones de validación dentro del plan original. El custodio debe entregar por separado cada paquete al lector correspondiente tras confirmar su autorización. Registrar grado, cita y episodio por dimensión. Verificar vínculos entre historias, calcular acuerdo antes del consenso y adjudicar las diferencias. La lectura de validación no cubre los casos de práctica y entrenamiento. El modelo y las condiciones deben permanecer ocultos durante las revisiones de evidencia.

Los resultados de formato son diagnósticos técnicos. Hasta disponer de juicios humanos, las métricas S y micro-F1 comparadas quedan sin estimar. Los tiempos y tokens no se convierten a costo monetario sin una tarifa comprobada.
