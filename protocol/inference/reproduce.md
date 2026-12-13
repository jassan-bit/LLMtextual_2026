# Reproducir el cierre preliminar de E1

13 de diciembre de 2026, hora de Colombia. Usar una copia limpia de la rama main en la revisión de la entrega, sin directorio data ni credenciales. Los datos de entrada de los nuevos análisis son agregados y derivados seudonimizados de validación, junto con casos artificiales. No se requiere inferencia. No ejecutar el cuaderno 25.

## Desde los resultados guardados

Usar Python 3.12. Desde la raíz del repositorio se puede seguir este orden en Linux. El primer comando instala las dependencias en el entorno elegido. Para trabajar sin red, disponer antes del entorno con los paquetes fijados. La compilación completa usa los archivos fuente de GitHub.

~~~bash
python -m pip install -r requirements-inference.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m src.inference_audit
sha256sum -c protocol/inference/checksums.sha256
python -m unittest discover -s tests -v
python -m unittest discover -s replication -v
python run_notebooks.py
python build_book.py
python verify_inference_book.py
~~~

El programa de cuadernos recorre solamente notebooks/01–24 y 26–30. Con el ZIP extraído se pueden usar los análisis nuevos, los 29 cuadernos y las pruebas de tests. La verificación del sitio completo, las pruebas del artículo y la compilación requieren el repositorio. La guía de jbook/README.md describe cómo regenerar también los atlas y las tablas previas.

## Para repetir todas las simulaciones

~~~bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m src.inference_power
python -m src.inference_extension
sha256sum -c protocol/inference/checksums.sha256
~~~

La primera orden estadística evalúa 40 combinaciones independientes y 12 temporales. La segunda añade 10 combinaciones exploratorias independientes tras observar que 300 familias no bastaban bajo los supuestos simulados. En equipos pequeños puede recorrerse grid() secuencialmente mediante work y save con los mismos índices y semillas. El cuaderno 28 reproduce una celda exacta. Los archivos CSV se guardan con nueve decimales como máximo. Diferencias de bibliotecas o de redondeo en el borde de un contraste merecen revisión antes de aceptar un hash distinto.

## Diccionario de resultados

- diagnosis.json conserva totales técnicos y distingue los ejemplos normales de las estimaciones ausentes. alignment.csv no contiene cadenas de respuesta. Las columnas de dimensión corresponden a B1. El archivo de tripletas artificiales incluye las claves y los indicadores de respaldo programados, no citas reales.
- power.csv y extension.csv usan n familias, d de efecto entre perfiles contiguos y block de longitud de bloque. outer y inner indican ensayos externos y remuestras por ensayo. seed y bootstrap dan las semillas. A, B y C son perfiles artificiales en todo archivo sintético. Los nombres B1/B2/B3 del ejemplo heredado solo indican posiciones en el arreglo.
- supported cuenta ensayos que admiten los tres contrastes de S. missing es el complemento. missing_point indica falta de soporte de la estimación puntual y bad_draws suma las réplicas internas sin soporte. missing_F y bad_draws_F hacen lo propio para la disponibilidad del intervalo completo y las réplicas de F1. Un cociente indefinido permanece ausente.
- docs es la media de versiones por ensayo. prevalence es la fracción de referencias numéricas. grade3 usa solo las numéricas. invalid mide fallos por sistema y versión. disc_AB mide desacuerdos de los indicadores de acierto sobre todas las decisiones, análogamente para los demás pares.
- SA, SB y SC son medias de S entre estimaciones puntuales definidas. SAB, SAC y SBC son diferencias orientadas y el sufijo _se da su error estándar de Monte Carlo. F sigue la misma convención, con width_F para la amplitud media de intervalos de diferencias evaluables. F1 es diagnóstico. El efecto se inyecta en S.
- k_AB, k_AC, k_BC, k_any y k_all cuentan rechazos tras Holm. Las tasas sin prefijo usan todos los ensayos y los sufijos _lo y _hi son límites Wilson de Monte Carlo al 95 %. Para R ensayos, proporción p y cuantil normal z de 0,975, el centro es (p+z²/(2R))/(1+z²/R) y el semiancho es z√(p(1−p)/R+z²/(4R²))/(1+z²/R). El sufijo _conditional restringe a ensayos con soporte. El archivo de contrastes observados deja vacíos los campos numéricos no estimables.
- Los 500 ensayos por punto no son nuevos documentos y usan la misma matriz de remuestreo por diseño. El intervalo de Monte Carlo no incluye incertidumbre por elección del mecanismo artificial. Los escenarios comparten números aleatorios y no deben combinarse como si fueran replicaciones de campo.

## Control de publicación

El manifiesto cubre los insumos y resultados esenciales del análisis nuevo. La revisión completa queda identificada por Git, sin insertar su propio identificador dentro del archivo que la define. El verificador comprueba las 69 páginas, los cuadernos ordinarios, enlaces, archivos descargables, integridad del índice, exclusión de material sensible reconocible y estado desactivado del cuaderno manual. El control automatizado no acredita licencias futuras. Los textos, credenciales, paquetes de lectores y salidas originales se reservan a un entorno privado autorizado.

