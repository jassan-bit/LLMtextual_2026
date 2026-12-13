# Reproducibilidad del diagnóstico de validación

La corrida registrada utiliza el plan E1-P3-VAL-01. No se necesita un modelo para reproducir el estado técnico. La inferencia desde cero requiere una copia separada de trabajo, los originales locales autorizados, capacidad de cómputo y el modelo exacto. Las decisiones de 2025 y 2026 no intervienen. La marca UTC de los lotes es del 13 de diciembre de 2026 y la fecha local en Colombia es el día 12.

## Nivel 1 · Recalcular a partir de derivados

En un entorno Python 3.12, con el repositorio o el ZIP extraído, ejecutar

```bash
python -m pip install -r requirements-eda.txt
python -m src.review_flow
python -m src.pilot_replay
python -m src.pilot_figures
python -m unittest discover -s tests -v
python run_notebooks.py
```

El procedimiento usa las decisiones bibliográficas registradas, la bitácora de ventanas y los datos derivados de la segunda parte. Los SVG y PDF quedan en results/pilot_figures. La copia extraída no necesita pesos para reproducir estas tablas y figuras. La instalación de dependencias requiere acceso a un índice de paquetes. El registro de pruebas sobre ejemplos artificiales queda separado de las tablas empíricas.

## Nivel 2 · Comprobar los textos y respuestas originales

El custodio de los textos puede ejecutar `python -m src.pilot_replay --raw` con data/corpus_btc_v1.csv y data/val_B1.jsonl. La selección utiliza solo los identificadores de validación. La verificación comprueba el SHA-256 de entrada y salida. El archivo compartido results/pilot/requests.jsonl conserva los estados de las ventanas y las huellas, sin la prosa de la noticia o la generación original. Nunca publica la clave de revisión ciega. El archivo privado data/val_consolidated.json es un insumo técnico para revisión y no contiene dictámenes humanos.

## Nivel 3 · Volver a generar en un entorno diferente

Esta operación consume CPU y requiere espacio para el modelo. Para una comparación válida, distinguir una nueva réplica de la corrida guardada. No mezclar lotes de diferente hardware o configuración. Usar un directorio de trabajo nuevo para evitar reutilizar salidas previas.

1. Copiar el corpus autorizado a data. Verificar la huella indicada en input_hashes.sha256.
2. Instalar el entorno del nivel 1 y PyTorch. En Linux x86-64 se usó `python -m pip install torch==2.8.0+cpu --index-url https://download.pytorch.org/whl/cpu` con las dependencias auxiliares resueltas en PyPI. El archivo requirements-pilot.txt añade esa versión a las del análisis.
3. Ejecutar `python -m src.fetch_tokenizers` para las fichas y plantillas públicas fijadas. La revisión de B1 es [989aa798](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/989aa7980e4cf806f80c7fef2b1adb7bc71aa306). Solo para B1, guardar el archivo oficial model.safetensors en tokcache/B1. Debe medir 3.087.467.144 bytes y su SHA-256 debe ser `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`. Se contrastó con la ficha de archivos del proveedor. No se ejecuta código remoto.
4. El comando `python -m src.pilot_run` genera primero las tres ventanas de control como parte de la corrida, procesa los segmentos restantes en lotes de longitud similar y repite al final las tres primeras entradas. Se emplean las configuraciones de la ficha en pilot_e1.json. El motor guarda cada lote completado antes de pasar al siguiente. El tiempo medido es el de generación del lote, sin carga inicial, lectura, preparación del texto, emisión de CSV ni revisión.
5. Repetir los niveles 2 y 1 en la réplica. Evaluar la estabilidad mediante hashes y validez por versión y ventana. El resultado de una réplica nueva puede variar al cambiar la arquitectura del procesador, las bibliotecas o el tamaño del lote.

## Decisión y derivación estadística

Para preparar lecturas sin texto en los archivos compartidos, ejecutar `python -m src.pilot_kit` y consultar [el manual de las dos plazas](annotation/README.md). Para la puntuación futura, véase [el contrato independiente](evaluator.md). La orden `python -m src.pilot_compare archivo.json` añade orden, margen y sensibilidad a una corrida que tenga las tres claves. La clave opcional resource indexa por modelo dos campos, cost por documento y p95 de latencia. Si hay un empate que necesita una magnitud no observada, la selección queda abierta.

La primera versión del plan se documentó antes de generar en el entorno local. El commit de configuración se emitió cuando el piloto estaba en marcha. Este historial no equivale a un prerregistro externo prospectivo. No se ha cerrado el análisis confirmatorio.
