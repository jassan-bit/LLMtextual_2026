# V4-B · Protocolo prospectivo del 15 de diciembre de 2026

El piloto conserva 17 familias de desarrollo. Las 29 ventanas por modelo cubren las cinco dimensiones juntas. Hay dos condiciones, tres modelos y 174 solicitudes planeadas, con cero autorizadas. El panel y las revisiones se fijan en [manifest.json](manifest.json). Los identificadores de modelo B1, B2 y B3 significan Qwen, Llama y Gemma. Los nombres de condición llevan el prefijo V4.

## Qué se modifica

La [rúbrica](rubrica_v4b.md) conserva las anclas de la versión 2. La transformación sustituye NE por el entero −1 y convierte las cadenas numéricas en enteros. El contrato compacto original usaba cadenas incluso para 0–3. V4-B1 prueba el efecto conjunto de esa serialización y la gramática asociada. No aísla el signo menos. V4-B2 añade una decisión E antes del grado y una instrucción explícita. No se atribuirá el efecto a un solo token. No hay un brazo jerárquico con etiquetas antiguas para estimar la interacción factorial.

| Campo | V4-B1 | V4-B2 |
|---|---|---|
| Orden | dimensión, grado, razón, dato ausente, episodios | dimensión, E, grado, razón, dato ausente, episodios |
| Evidencia insuficiente | −1 y lista vacía | E=0 y −1 |
| Evidencia suficiente | 0–3 y episodios citados | E=1 y 0–3 |
| Fallo | estado separado y grado ausente | igual |

Los esquemas JSON comprueban forma y tipos. La gramática adicional exige enteros literales, IDs de la ventana ordenados y máximo por episodio coherente. Se conservan salida original y vista verificada. Las alertas deterministas no adjudican significado ni cambian grados. Para una dimensión se usa el máximo de los grados evaluables de las ventanas válidas. Solo se acepta un documento si todas sus ventanas cumplen el contrato. Cuando todas indican insuficiencia para la dimensión se registra −1.

## Análisis fijado antes de la generación

Para cada modelo y lectura provisional, el cambio se calcula como segunda condición menos primera. La lectura B recibió asistencia de IA y tuvo exposición a A. Cada prueba conserva los cinco resultados de un boletín en un mismo grupo.

| Prueba | Primera → segunda | Variable primaria | Nula | Alternativa |
|---|---|---|---|---|
| H1 | V3.1 → V4-B1 | Aciertos de −1 / referencias −1 | Δ ≤ 0 | Δ > 0 |
| H2 | V4-B1 → V4-B2 | Aciertos 0 / referencias 0 | Δ ≤ 0 | Δ > 0 |
| H3 | V3.1 → V4-B2 | Grados 0–3 / referencias −1, en esas referencias | Δ ≥ 0 | Δ < 0 |
| H4 | V3.1 → V4-B2 | MAE en soporte común evaluable | Δ ≥ 0,25 | Δ < 0,25 |

Para H2 se requiere además no perder sensibilidad de −1 frente a V4-B1. H2 es inestimable ahora. H3 requiere cobertura documental no inferior. H4 requiere mejora de detección de −1 y conservar la fracción de referencias graduables que reciben grado. El margen de 0,25 es una propuesta exploratoria, equivalente a un error adicional de un nivel por cada cuatro pares. Debe justificarse independientemente antes de confirmación.

Se enumeran los cambios de signo de contribuciones por familia bajo simetría en el límite nulo. Se aplica Holm a 24 posiciones con alfa 0,05, reservando posiciones no estimables. Los IC percentiles al 95 % usan 10 000 remuestreos pareados, semilla 1701. El bloque principal es 1 y las sensibilidades circulares usan 2, 4 y 8. Si algún remuestreo pierde el denominador se informa el conteo sin construir ese intervalo. La decisión requiere p ajustada menor que 0,05, efecto en dirección prevista y condiciones auxiliares. Con fallos, la exactitud penalizada y los contrastes de detección conservan el denominador completo. Las métricas condicionales utilizan pares válidos. Se evita interpretar kappa ordinal cuando la referencia carece de variación.

La clase positiva para sensibilidad es −1. La especificidad mide recuperación de casos graduables. La macro-F1 de soporte promedia clases presentes en referencias válidas. Se muestra aparte la de cinco clases solo cuando todas tienen soporte. La línea base siempre −1 logra 62/85 y 63/85, sin recuperar ningún caso graduable. La evaluación confirmatoria necesita familias nuevas, lectores ciegos independientes, adjudicación y cobertura de 0, 2 y 3. No utilizar estos 17 boletines para elegir entre diez modelos.

## Reproducción local

Desde la raíz, con las dependencias del repositorio más pytest, transformers, tokenizers, cryptography y jsonschema, ejecutar los comandos siguientes.

    python -m pytest -q -rs tests/test_v4b.py tests/test_v3*.py
    python -m src.v4b_stats
    python -m src.v4b_figures
    python scripts/public_v4b.py

La compilación editorial parte del ZIP preservado en el commit c7bdcdb. Con Jupyter Book 1, BeautifulSoup y latex2mathml instalados puede reconstruirse desde las fuentes.

    git show c7bdcdb5814d5709c57a0f8052aa364a860594c8:jbook/Jupyter_Book_Bitcoin.zip > /tmp/prior.zip
    python scripts/build_book_v4b.py --previous /tmp/prior.zip
    cd paper
    latexmk -pdf llm_bitcoin.tex

Para auditar las copias, usar src.colab_agreement.freeze con la carpeta privada que contiene validation_17.json y ambas lecturas. Después llamar src.v4b.convert(origen, destino_nuevo). Se verifica la inversión exacta de todos los registros. Nunca cargar la carpeta privada en Git.

## Generación posterior y recuperación

1. Abrir el cuaderno en CPU. Conservar fuera del repositorio los boletines, las lecturas y los secretos. Revisar los tres tokenizadores con sus revisiones licenciadas. Verificar tamaños, plantillas y huellas de las 29 ventanas.
2. Tras autorización explícita, preparar una versión de lanzamiento revisada con approved verdadero y authorized_requests igual a 174. Registrar por separado la huella que devuelve fingerprint(). Crear la rama v4b-archivo a partir del commit de lanzamiento. Usar secretos de Colab V4B_GITHUB y V4B_KEY. La segunda variable debe ser una clave aleatoria independiente de 32 bytes en hexadecimal con copia privada.
3. Verificar las instantáneas locales autorizadas y el entorno exacto del manifiesto. El cuaderno no descarga pesos. En A100, ejecutar prepare antes de reservar. Inicializar una sola vez el diario mediante initialize y guardar su huella fuera del repositorio. En una reanudación usar la misma huella, sin reinicializar. Cada solicitud reserva su posición antes de generar. Una posición ambigua detiene la ejecución.
4. Una vez cerrada la campaña, usar Journal.recover en una carpeta privada nueva. Para obtener la comparación autenticada invocar src.v4b_stats.baseline con la carpeta de lecturas, el almacén de V3.1 y su huella original. Pasar el panel y los pares ordenados (key, payload) del registro V4-B a evaluate. Se devuelven métricas, rendimiento, matrices y contrastes. Conservar solo tablas agregadas en la rama pública. Concatenar las tablas de métricas y tiempos con las históricas para regenerar las comparaciones de src.v4b_figures.build.

El control CPU no consume solicitudes. Las tarifas de la sesión V3.1 permiten proyectar dos veces 4746,17 segundos a 13,1 unidades/hora, aproximadamente 34,54 unidades. Los tiempos de generación por sí solos equivalen a 31,71 unidades. El costo real depende de la sesión.

## Uso futuro en VaR

Por dimensión, mask devuelve (0, ausente) para −1 y (1, grado) para 0–3. Conservar por separado la disponibilidad diaria de texto y los fallos. Agregar solo episodios anteriores al corte UTC, deduplicados por familia. Si se necesita imputación, ajustarla exclusivamente sobre entrenamiento y conservar la máscara. Nunca usar −1 como gravedad ni rellenar silencio con estabilidad. No se ajustó ningún modelo de pronóstico.

## Lanzamiento autorizado el 16 de diciembre de 2026

El archivo launch.json activa únicamente las dos condiciones aprobadas. El manifiesto original manifest.json conserva la fase de diseño. El cuaderno actualizado usa HF_TOKEN para las revisiones, GITHUB_TOKEN para el archivo y V4B_KEY como clave independiente de la campaña. Estas instrucciones sustituyen el nombre V4B_GITHUB del borrador.

Antes de solicitar una A100 se revisan en CPU las tres revisiones, los identificadores y el presupuesto. El cálculo requiere tarifa real, saldo, hora de asignación, consumo de sesiones anteriores de V4-B y posiciones restantes contrastadas con el registro. La proyección inicial toma dos veces la duración histórica y añade el tiempo transcurrido. Si supera 40 unidades o el saldo, se interrumpe. Se reservan cuatro minutos al final antes de aceptar otra solicitud. Es una estimación de tiempo, sin acceso en tiempo real a la facturación. Supervisar la tarifa y el saldo durante el proceso. Una reserva sin respuesta bloquea la reanudación. No se ejecutan reintentos automáticos. El modo por defecto sigue desactivado.

La autorización no equivale a evidencia de ejecución. No interpretar las pruebas sintéticas como resultados de modelos.
