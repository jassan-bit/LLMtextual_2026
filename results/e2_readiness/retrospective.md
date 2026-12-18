# E2 retrospectiva de tres modelos · Comprobación previa en CPU

17 de diciembre de 2026, Colombia. Base verificada 7d1eb571afe390e0a901c5240419caddffa3ea71. Esta nota actualiza el estado de custodia descrito en el informe previo. No altera la [política](../../protocol/baselines/policy.json), la selección ni las hipótesis. Se aplaza la ampliación del corpus. La muestra externa conserva su propio requisito de 100 familias. Aquí se analiza el diagnóstico retrospectivo y no se pretende demostrar transferencia general.

## Qué se verificó

El [cierre](../d1-r1/phase3/closure.json) y el verificador privado confirman la edición D1-R1-ADJ-v1. Se comprobaron las cadenas de A y B, los 50 formularios cifrados, los archivos de los diez bloques, los 54 dictámenes y la referencia adjudicada con sus justificaciones. Las claves permanecen en la custodia original. Se verificó la persistencia de las decisiones sin reconstruirlas. El control no demuestra restauración en otro equipo del último paquete.

Los 35 archivos del manifiesto congelado coinciden con GitHub. Las 50 extracciones de los PDF, 1 700 segmentos y 59 ventanas concuerdan con el paquete local verificado. Las 84 alertas de 2 075 comparaciones reproducen el registro previo. Cero duplicados completos. Esto no descarta exposición previa, dependencia de episodios ni conocimiento por preentrenamiento. El intervalo histórico entre lecturas de 17 h 29 min, las correcciones con IA y el mismo evaluador limitan la interpretación.

| Vista | Documentos | Grupos operativos | Ventanas | Llamadas incluidas |
|---|---:|---:|---:|---:|
| CLEAN, principal | 41 | 41 | 41 | 246 |
| FULL, descriptiva | 50 | 43 | 59 | 354 |
| DOMAIN | 43 | 42 | 43 | 258 |
| ROBUST, igual masa por grupo | 50 | 43 | 59 | 354 |
| TEMPORAL, condicionada a acreditar disponibilidad | 10 | 4 | 19 | 114 |

Una sola ejecución FULL alimenta las vistas anidadas. No sumar llamadas. CLEAN contiene publicaciones de DOJ, CFTC, SEC y FTC. Las exclusiones y agrupaciones son las de [la política previa](../../protocol/baselines/README.md). TEMPORAL queda cerrada mientras falte evidencia de disponibilidad. La revisión de los documentos ingleses contra la referencia no acredita por sí misma que todos los originales externos sigan en la misma versión.

## Qué podrá responder la campaña

Los [conteos humanos publicados](../../phase3/cierre.md) impiden estimar S en todos los paneles. Falta el estrato de liquidez con grado. En CLEAN también falta NE en regulación. El nivel cero no aparece en la referencia. Conservar los nueve lugares de Holm de H1 a H3. En estas condiciones los tres contrastes globales por modelo carecen de denominadores en la referencia adjudicada. Reportar indefinidos, sin imputar, promediar cuatro dimensiones o cambiar de hipótesis primaria. H4 sigue suspendida y H5–H6 son exploratorias. No procede elegir ganador con S.

La precisión simple de abstenerse siempre en FULL es 169/250 = 67,6 %. Sirve para comparar etiquetas. La cobertura numérica de este control es cero. Estimar falsas alarmas en liquidez y omisiones regulatorias en CLEAN. En mercado una única observación numérica hace inestable la sensibilidad. Ante un cero predicho, estudiar si contradice NE u otro grado. No es posible estimar recuperación del cero. Revisar crédito y regulación por nivel, errores ordinales en pares numéricos, y todas las salidas inválidas en los denominadores previstos.

Tras el cierre criptográfico de predicciones usar [closeout.py](../../src/baselines/closeout.py) para puntuación, [errors.py](../../src/baselines/errors.py) para la taxonomía y [retrospective.py](../../src/baselines/retrospective.py) para contadores complementarios por modelo y configuración. Estos últimos describen documentos sin ponderación, incluso al explorar ROBUST. Reservar la inferencia ponderada a closeout. Las comparaciones entre los tres sistemas distinguen coincidencia de etiqueta errónea, tres errores diferentes o coincidentes, error de un solo sistema y comparación incompleta. No se atribuye causa a la mera coincidencia. Conservar el cegamiento en la evaluación manual de evidencia, cinco casos por bloque. No computar un acierto respaldado a partir de una coincidencia textual aislada.

Reportar 10 000 réplicas comunes por familia, semilla 1701, sensibilidad por bloques 1, 2, 4 y 8 cuando corresponda. Si faltan estratos, registrar los fallos y omitir el IC correspondiente. No reutilizar los intervalos de E1. El diagnóstico no sustituye la evaluación externa ni autoriza entrenamiento, selección o diez candidatos.

## Reproducción y presupuesto

Desde la raíz del proyecto, con PYTHONPATH en la raíz, ejecutar únicamente en CPU y con el directorio privado de entradas sin etiquetas.

~~~sh
sha256sum -c protocol/baselines/frozen.sha256
python scripts/e2_cpu_check.py /ruta/privada
python -m pytest -q tests/baselines tests/e2/test_protocol.py tests/e21/test_cpu.py::test_guard tests/e21/test_cpu.py::test_interruption tests/test_v4b.py tests/test_v4b_budget.py tests/financial_corpus/test_d1_close.py -k 'not test_alternatives and not test_control'
~~~

57 pruebas superadas, tres excluidas por incluir ajustes de controles. Una advertencia de compatibilidad futura de pytest. El recorrido sintético comprueba reserva, reanudación y cierre sin cargar pesos. El [cuaderno congelado](../../colab/E2_GENERALIZATION.ipynb) se validó deshabilitado. Se comprobó el tokenizador local B1, sus dos gramáticas y 118 longitudes. Totales 110 480 y 114 846 tokens, máximos 3 125 y 3 199. B2 y B3 requieren acceso autorizado en el entorno de ejecución. No hay tokenización nativa local de esos modelos. Total de entrada estimado 671 295. Máximo de salida 724 992. No se encontraron resultados E2 reutilizables en las ramas disponibles. Los 522 intentos E1 son históricos. Antes de reservar comprobar de nuevo la rama y el libro cifrado.

Los escenarios se derivan de [tiempos previos](../baselines/cost.csv) con 354 solicitudes, sin reintentos. Preparación de cinco minutos por modelo y arranque. Tarifas históricas de referencia 9,59 y 2,73 unidades por hora. L4 es una extrapolación y el lanzador la rechaza.

| Supuesto | A100 horas | A100 unidades | L4 horas | L4 unidades |
|---|---:|---:|---:|---:|
| Referencia sin margen | 4,93 | 47,28 | 11,95 | 32,62 |
| Central con 25 % de margen | 6,16 | 59,09 | 14,94 | 40,78 |
| Salidas largas, tres arranques por modelo y margen | 9,14 | 87,70 | 21,46 | 58,57 |
| Anterior más cinco segundos por solicitud antes del margen | 9,76 | 93,59 | 22,07 | 60,25 |

Los cinco segundos son una sensibilidad conjunta de validación y archivo. Esos tiempos no se midieron por separado. El techo propuesto de 95 unidades incluye las interrupciones. No garantiza completar la campaña. Cotejar consumo con el proveedor y registrar el primero de los 354 intentos dentro del límite.

**Ejecución cerrada**. La autorización pendiente debe cubrir creación de la rama e2-archivo y gasto nuevo. Antes de generar, verificar A100, tarifa, saldo, entorno, acceso a revisiones, recuperación de clave independiente, ensayo de custodia y capacidad de las seis condiciones. Si algo falla, detener y liberar recursos. El margen de cinco minutos del lanzador no garantiza el cargo exacto. No cambiar el paquete, reintentar reservas huérfanas ni transferir saldos de E1. No hay resultados nuevos de modelos.
