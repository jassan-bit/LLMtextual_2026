# Validación de cinco señales de riesgo de Bitcoin

## [V3.1 en CPU](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_estructura_v3.ipynb)

El [cuaderno de V3.1](E1_estructura_v3.ipynb) verifica el código y ejecuta controles sintéticos sin guardar nada en Drive. Consulta el [procedimiento de archivo y recuperación](../protocol/route63/release_v31.md) antes de habilitar la escritura. Las ramas main y v31-archivo del mismo repositorio son públicas. El contenido de cada registro se cifra en Colab antes de enviarse con GITHUB_TOKEN. Se necesita un secreto E1_ARCHIVE_KEY de 64 dígitos hexadecimales aleatorios, diferente de los tokens y con copia de seguridad personal. Las 87 solicitudes siguen desactivadas y requieren autorización aparte.

[Mediciones y limitaciones](../results/diagnostics/e1_v3/README.md) · [Protocolo con presupuesto y custodia](../protocol/route63/structured_v3.md)

## Generación estructurada del 14 de diciembre de 2026

[Abrir el cuaderno de comprobación en Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/E1_estructura_v2.ipynb) · [Fuente](E1_estructura_v2.ipynb) · [Protocolo y controles](../protocol/route63/structured_v2.md)

Usar una sesión de CPU y el archivo privado `validation_17.json`. El cuaderno verifica los tres tokenizadores y los mensajes antes de cualquier inferencia. La generación queda desactivada. La [campaña estructurada](../results/colab/E1-ESTRUCTURA-V2-01/README.md) se cerró tras 87 solicitudes adicionales autorizadas y se verificó sin repetir inferencia. Las respuestas y las trazas se archivaron cuando el repositorio era privado. El acceso depende de la visibilidad actual del repositorio. El [control de trazas](check_traces.py) compara cada respuesta con la decodificación de sus tokens sin cargar pesos. Las reservas y los archivos anteriores permanecen intactos.

## Campaña cerrada el 13 de diciembre de 2026

Se verificaron las 174 solicitudes y se agotó el presupuesto autorizado. El cuaderno de la rama principal queda en CPU, sin llamadas de generación. Para consultar esta corrida no hace falta abrir Colab. Ver el [informe del piloto](../jbook/e1-62.md), la [tabla de desempeño y recursos](../results/colab/E1-COLAB-VALIDACION-01/summary.csv) y el [registro de auditoría](../results/colab/E1-COLAB-VALIDACION-01/audit_a100.json).

~~~bash
python -m src.colab_report
python -m src.colab_figure
python -m unittest discover -s tests -p 'test_*colab*.py' -v
~~~

La rama conserva en el motor la modificación de compatibilidad que funcionó para Gemma. La huella del motor de [la versión inicial](https://github.com/jassan-bit/LLMtextual_2026/tree/d8b7a3e6841b25f9ab7bf6bff2409221c5335a70) coincide con las condiciones B1 y B2. El archivo actual de src/colab_session.py reproduce el programa de B3, que se cargó como colab_gemma_eager.py en la misma sesión. Para reconstruir la comprobación desde los originales privados, el cierre ejecutó la función publish de src/colab_audit.py sobre el directorio efímero y el registro de esa sesión. Las tablas derivadas se regeneran sin tener los originales. El cotejo literal sí requiere las respuestas fuente.

## Protocolo histórico antes del cierre

[Abrir desde GitHub en Colab](https://colab.research.google.com/github/jassan-bit/LLMtextual_2026/blob/main/colab/LLMtextual.ipynb) · [Fuente limpia](LLMtextual.ipynb) · [Plan](../protocol/route63/plan.json)

El 13 de diciembre de 2026 se autorizó hasta un máximo de 174 solicitudes en Colab Pro+, con los permisos vigentes, sin aceptar licencias ni adquirir unidades adicionales. El repositorio privado es el único destino de los resultados permitidos. La ejecución no monta ninguna unidad externa. El cuaderno solicita una A100 y se abre desde GitHub. La versión 25 permanece desactivada y fuera del lote de cuadernos.

## Alcance

Se estudia el cambio de formato en dos condiciones, original y compacta. La condición compacta añade la aclaración de JSON del protocolo antes de la instrucción original. El orden es M, C, L, R y U. No se eliminan delimitadores ni se corrige una extracción después de ver la respuesta. La dimensión con grado numérico exige cita y revisión semántica humana independiente.

| Modelo | Revisión | Ventanas por condición |
|---|---|---:|
| Qwen/Qwen2.5-1.5B-Instruct | 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | 29 |
| meta-llama/Llama-3.2-1B-Instruct | 9213176726f574b556790deb65791e0c5aa438b6 | 29 |
| google/gemma-2-2b-it | 299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8 | 29 |

La evaluación es exploratoria. La versión del motor, el dispositivo y la composición del lote pueden diferir del piloto inicial en CPU. Se compara cada formato bajo la misma sesión por modelo. Se usa BF16, SDPA, generación voraz, 1.024 tokens máximos, una ventana por lote y semilla 1701. Primero se validan las plantillas nativas disponibles. Si falta acceso a un modelo, se documenta y se deja fuera de la ejecución sin sustituirlo. No se publica ninguna clasificación basada en una terna incompleta.

## Preparación histórica de la sesión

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

## Incidencia inicial del 13 de diciembre

[Registro de preejecución](../results/colab/E1-COLAB-VALIDACION-01/preflight.json). El conector de GitHub confirmó el acceso, pero el secreto disponible para Colab devolvió HTTP 401. B1 permitió leer su configuración. B2 y B3 no pudieron usar el secreto de Hugging Face. La transferencia de validación falló en el navegador y el archivo temporal no estaba en el entorno al recuperar la sesión. La L4 se liberó sin generar respuestas. Se desconoce el consumo facturado.

Las dos reservas iniciales de B1 quedan archivadas con cero solicitudes. El programa comprueba el cierre específico de esa sesión antes de permitir una única reserva por formato. No se omiten reservas de otras sesiones.

Para proteger las unidades del plan, comprobar los dos secretos antes de activar la GPU. Un enlace directo de Colab puede requerir autorización adicional para repositorios privados. No habilitar acceso a todos los repositorios para resolverlo. El modo de prueba de Colab permite usar las celdas sin guardar cambios en el cuaderno original.

En la comprobación posterior sobre CPU, Hugging Face validó la cuenta (HTTP 200). La configuración de Qwen resultó accesible (200). Llama y Gemma devolvieron 403. Se requiere confirmar los permisos con la misma cuenta. El acceso al repositorio desde Colab sigue devolviendo 401, independientemente del acceso disponible desde el conector del proyecto. No se iniciaron predicciones.

## Verificación posterior con las credenciales actualizadas

El 13 de diciembre de 2026 una sesión temporal en CPU verificó la lectura y escritura en este repositorio privado. La [comprobación de acceso](../results/colab/E1-COLAB-VALIDACION-01/access_cpu_20261213.json) confirmó las tres revisiones y la disponibilidad del tokenizador y del primer archivo de pesos mediante consulta de metadatos. La comprobación no ejecutó modelos.

Se verificaron las huellas del paquete y del subconjunto privado de 17 versiones. El [presupuesto de entrada](../results/colab/E1-COLAB-VALIDACION-01/preflight_tokens.csv) incluye la plantilla nativa de cada versión y muestra el margen necesario para reservar 1.024 tokens. Ninguna de las 174 entradas de las seis condiciones excedió su ventana. Estos valores sustituyen las estimaciones previas para estas condiciones de validación. No corresponden a tokens ya generados.

## Estado anterior a la asignación de la A100

Tras cerrar la sesión anterior, Colab no pudo asignar la A100 solicitada y ofreció una L4. Se liberó la L4 sin ejecutar modelos. El panel confirmó cero sesiones activas y consumo instantáneo cero. No se conoce el consumo facturado acumulado. En ese momento quedaban las 174 solicitudes. El piloto posterior agotó el límite.

El motor comprueba el nombre de la GPU antes de descargar los pesos, reservar intentos y generar. La comprobación de longitudes sigue disponible en CPU. El bloqueo de generación ante otra GPU no interrumpe por sí mismo la facturación del entorno asignado. Si Colab ofrece otra GPU, desconectar y eliminar únicamente la sesión temporal del piloto. El cuaderno no hace reintentos automáticos ni queda en cola.
