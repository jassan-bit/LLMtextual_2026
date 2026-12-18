# Piloto contextual de Qwen en titulares BTC

**18 de diciembre de 2026 · Resultados reales en CPU · Artículo textual**

Conviene aplazar la ejecución de M2 sobre los 5922 titulares. El extractor devolvió listas vacías para las cinco dimensiones en los 16 titulares. P3 clasificó 69 de las 80 posiciones como evidencia suficiente. Se trata de una discrepancia entre dos componentes con acceso al texto. Sin etiquetas humanas para esta muestra, esas 69 decisiones no pueden interpretarse como falsos positivos.

[Tablas y código](https://github.com/jassan-bit/LLMtextual_2026/tree/main/results/var_btc_cpu/m2_preparacion/contextual) · [Preparación y literatura](preparacion_m2.md)

## Resultados por grupo

| Grupo | Titulares | Posiciones | Con cita original | Positivas P3 | Cambios al añadir cita | Acuerdo direccional al invertir etiquetas |
|---|---:|---:|---:|---:|---:|---:|
| Principal | 12 | 60 | 0 | 52 | 6 | 9 de 12 |
| Contraste de vocabulario | 4 | 20 | 0 | 17 | 0 | 3 de 4 |

En el grupo principal hubo 11 decisiones positivas de mercado, 10 de crédito, 12 de liquidez, 11 de regulación y 8 de incertidumbre. En el grupo adicional fueron 4, 3, 4, 3 y 3. La dimensión de liquidez quedó positiva en todos los titulares. Esto impidió discriminar con el umbral binario en esa dimensión dentro de esta muestra. No demuestra que los márgenes continuos carezcan de información.

Las 16 extracciones terminaron con 17 tokens cada una. Un control artificial posterior recorrió correctamente las 32 combinaciones de listas vacías y S001 con el tokenizador y la gramática reales. El formato permite citar. No se sabe aún si la selección vacía se debe al modelo, a la instrucción de extracción, a la escasa información de un titular o a la interacción con la decodificación restringida.

Al insertar S001 como cita en cada dimensión, la puntuación media aumentó 0,168 en el panel principal y 0,111 en el de contraste. Seis decisiones pasaron de negativo a positivo en cuatro titulares y ninguna en sentido inverso. No hay nueva información en la cita, que repite el titular. El promedio de las cinco puntuaciones originales por titular varió entre 0,378 y 0,801 en el grupo principal. En tres posiciones del conjunto hubo empate exacto de logits. El protocolo cuenta los empates como positivos. Excluirlos dejaría 66 positivos. Ninguna masa original conjunta de A+B cayó por debajo de 0,5.

## Prueba de dirección

Al invertir el mapa de etiquetas, cuatro de 16 decisiones cambiaron. El primer orden produjo dos caídas, siete subidas, dos casos estables y cinco indeterminados. El segundo produjo cero caídas, siete subidas, tres estables y seis indeterminados. La lectura exploratoria del asistente coincidió en ambos órdenes en seis de doce titulares principales y dos de cuatro adicionales. No usar estos recuentos como estimaciones de exactitud. No se midieron intensidad ni efecto económico futuro.

## Qué hacer antes de ampliar

Conservar P3 como control y aislar el origen de la discrepancia. En titulares de una sola oración, omitir la extracción generativa y entregar evidencia vacía reproduce exactamente la entrada observada de P3 en este panel. Es una hipótesis de simplificación pendiente de validación independiente. No imponer la cita automáticamente. Para separar sesgo de etiqueta y contenido, el siguiente control debería invertir también A/B en la tarea de presencia, con pares mínimos sobre un mismo contexto y sin elegir umbrales con 2025. El ensayo actual invirtió etiquetas únicamente para dirección. No se generaron pronósticos de VaR ni se midió generalización.

## Protocolo y alcance

Piloto exploratorio de la rama textual. Se usó la revisión 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 de Qwen2.5-1.5B-Instruct en CPU, BF16, atención SDPA y decodificación codiciosa con PyTorch 2.8.0+cpu. Se verificó el SHA-256 de los pesos (dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee), la configuración de generación, el tokenizador y las 20 huellas del registro E3.19. El prompt P3 conserva SHA-256 eee76a9d2c3a815c44a58d6226189a1fd81e5118b419c988e54e0bb873f54ec5. Una importación equivocada de EMPTY_IDS se corrigió antes de cargar el modelo. El adaptador de CPU reutiliza las funciones del extractor y de puntuación. No se modificó el ejecutor cerrado de GPU y no se presume equivalencia bit a bit entre dispositivos.

La población disponible fueron 2077 titulares ingleses del panel [Media Cloud](mediacloud_btc.md), con objetivos del 23 de abril al 31 de diciembre de 2024. Las exportaciones se reconstruyeron con el procedimiento anterior. Se seleccionaron exclusivamente titulares de entrenamiento sin utilizar retornos, pronósticos del VaR ni resultados de Qwen. El procesamiento del histórico no constituye una evaluación prospectiva del conocimiento del modelo.

- **Principal.** Doce titulares en doce días distintos. Tres por combinación de NewsBTC o Yahoo y presencia o ausencia de la palabra exacta price. Se ordenaron por SHA-256 del prefijo M2-1701- concatenado con el identificador. No se ponderaron por la frecuencia de los medios.
- **Contraste.** Tras leer la muestra principal y antes de la inferencia, se añadieron los primeros cuatro titulares por el mismo orden con vocabulario de estabilidad. Esta búsqueda también puede encontrar estabilidad de otro activo. Se informa por separado. El tamaño y estas reglas son decisiones exploratorias del piloto.

Cada titular constituye la única frase S001. El extractor puede citarla o dejar una dimensión vacía. Las cinco dimensiones son mercado, crédito, liquidez, regulación e incertidumbre. Se puntuó P3 con la selección original y, por separado, con el estado de cita invertido. En ambos casos se mantuvieron el texto completo y la definición de la dimensión. La segunda evaluación es una intervención diagnóstica. No es otra noticia ni una réplica independiente. La puntuación es la sigmoide del logit B menos el logit A, con umbral 0,5. La condición sin cita no significa que el clasificador no haya visto el titular.

Una prueba aparte pidió clasificar el último movimiento de precio efectivamente informado de Bitcoin como caída, subida, estabilidad o indeterminado, ignorando pronósticos y preguntas sin movimiento realizado. Se invirtió la correspondencia de clases con las letras A–D. Cada decisión utiliza el máximo de los cuatro logits correspondientes. El acuerdo entre órdenes mide reproducibilidad ante el cambio del mapa, no exactitud. No se sustituyó P3 ni se estimó la dirección del VaR. La lectura auxiliar del asistente se fijó antes de la inferencia y no es una referencia humana independiente.

## Integridad y coste

Se completaron 16 extracciones, 80 decisiones P3 originales, 80 contrafactuales y 32 lecturas direccionales. El tiempo acumulado dentro del bucle fue 360,43 segundos, sin incluir carga del modelo. No se consumió Colab ni se usó GPU. El tiempo incluye los controles adicionales y no permite inferir una tarifa de GPU. Se verificaron las 160 parejas de logits, sigmoides, masas y decisiones de dirección sin volver a ejecutar el modelo. Huella SHA-256 del registro local privado con tiempos: 7b77be76e4b68a373e07149b00ec4db0009319298bbc728dfd32363dc754a0d1. No se publican titulares, URL de noticias, identificadores individuales ni puntuaciones por documento.
