# Comparación incremental de Qwen, Llama y Gemma

[Informe](../../../../jbook/tres_llm.md) · [Métricas y backtesting](metricas.csv) · [Ganancias e intervalos](contrastes.csv) · [Huellas de la ejecución](ejecucion.json)

![Ganancias relativas a M2-L](comparacion.svg)

## Reproducción en CPU

Se conserva el árbol de dependencias del commit b83abe10cbf119bb11aa3b5ba936b07a0728e637, en particular el motor de CAViaR conjunto. Usar una copia del repositorio y una carpeta privada de trabajo fuera del árbol público. Reunir los insumos descritos en [incremental](../incremental/README.md), incluido su resultado CAViaR_M2_LQ_717.npz y el archivo Titulares_BTC_11053.zip. Los tres bloques de titulares se verifican por SHA-256 antes del análisis. El script opcional reconstruir.py permite rehacer el archivo desde los CSV históricos de Media Cloud en mc, raw/corpus_btc_v1.csv y el paquete de transición original.

Definir T como la ruta absoluta de esta carpeta de código. Si se dispone de M2-LL.npz y M2-LG.npz, con sus CSV diarios, pasar directamente a la segunda sección de comandos. Los archivos de trabajo, las configuraciones y los pesos se mantienen fuera de Git. No se necesita un servicio de inferencia.

Para regenerar los vectores, obtener las revisiones originales con acceso autorizado. Cada carpeta se llama como su revisión. En Llama usar config.json, model.safetensors y original/tokenizer.model copiado a la raíz de esa carpeta. En Gemma usar config.json, los dos bloques safetensors y tokenizer.model. Los JSON de configuración locales se transcribieron en formato compacto. El índice de Gemma se reconstruyó desde las cabeceras y se contrastó con el tamaño declarado de 5.228.683.776 bytes. En sha256.txt los JSON dependen de la serialización. Los hashes de los pesos y de los tokenizadores corresponden a los binarios originales.

~~~bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
LL=9213176726f574b556790deb65791e0c5aa438b6
LG=299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8
python "$T/indice.py" "$LG"
grep -E 'safetensors$|model$' "$T/sha256.txt" | sha256sum -c -
python "$T/procesar.py" M2-LL "$LL"
python "$T/procesar.py" M2-LG "$LG"
~~~

La ejecución utilizó torch 2.8.0+cpu, transformers 4.57.3, tiktoken 0.14.0 y SentencePiece 0.2.3. Llama usa los rangos BPE de Meta con la expresión regular de TikTokenConverter y atención SDPA. Gemma usa SentencePiece y atención eager para respetar la limitación suave de puntuaciones. Se usaron cinco hilos, pesos BF16, lotes de hasta 32 filas ordenados por longitud dentro de cada tramo y promedio en precisión simple sin relleno ni tokens especiales. Los ficheros NPY son puntos de control privados. El cálculo econométrico usa doble precisión.

~~~bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
python "$T/comparar.py" --control
python "$T/comparar.py"
python "$T/verificar.py"
python "$T/registro.py"
python "$T/figura.py"
~~~

El control reconstruye TF-IDF y los pronósticos de Qwen. La comparación conserva M2-L y M2-LQ archivados, reestima M2-LL y M2-LG y guarda cuatro matrices privadas en privado_tres.npz. Cada matriz contiene 717 filas en orden diario y dos columnas para las colas de 5 % y 1 %. El script verificar.py vuelve a calcular las pérdidas y los intervalos mediante índices circulares. Las tablas usan alfa para la probabilidad de cola y ganancia positiva para una reducción porcentual de la pérdida. Los valores p corresponden a cobertura incondicional, independencia, cobertura condicional y cuantiles dinámicos con cuatro rezagos. La comparación entre modelos con LLM es secundaria.
