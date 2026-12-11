# Fuentes de noticias sobre Bitcoin para la rama textual de la tesis

Revisión del 11 de diciembre de 2026. Este catálogo reúne tres fuentes con acceso gratuito para estudiar noticias relacionadas con Bitcoin (BTC).

## Bitcoin News · artículos en inglés

Repositorio de datos: https://huggingface.co/datasets/edaschau/bitcoin_news
Archivo revisado: https://huggingface.co/datasets/edaschau/bitcoin_news/blob/b436ba3f8af941a3bc125b8cb1d7c5297fd01e13/BTC_match_title.csv

El archivo incluye titular, cuerpo, medio, URL y hora de publicación en UTC. De las 30.626 filas del archivo de titulares, se conservaron 28.781 registros con texto entre el 22 de junio de 2011 y el 3 de junio de 2025. El filtro exige una mención explícita de Bitcoin, BTC o XBT en el titular y excluye menciones exclusivas a bifurcaciones como Bitcoin Cash. Se eliminaron duplicados por URL o por coincidencia de título y día. El cuerpo permite identificar la frase que respalda cada señal de riesgo.

## CryptoPanic · titulares históricos

Vista pública de BTC: https://cryptopanic.com/news/bitcoin
Instantánea de terceros: https://github.com/soheilrahsaz/cryptoNewsDataset/tree/a3cac04997702dd5a05c312647e2038b3629caff/csvOutput

El archivo combinado contiene 31.162 registros distintos etiquetados con BTC entre el 29 de septiembre de 2017 y el 3 de diciembre de 2025. Algunos abarcan varias monedas. Hay 6.803 registros con enlace directo al medio original. La fecha y hora se conservan tal como aparecen en el archivo. Queda pendiente verificar su zona horaria antes de agregarlas por día UTC.

## CriptoNoticias · artículos en español

Medio original: https://www.criptonoticias.com/
RSS: https://www.criptonoticias.com/feed/

El medio publica noticias sobre Bitcoin y otros activos. Para esta rama se seleccionan artículos de acceso abierto relevantes para BTC. El RSS sirve para detectar publicaciones recientes. Para construir un histórico se debe comprobar la cobertura del archivo del medio.

## Cobertura para la tesis

Las dos instantáneas históricas incluyen registros del periodo de desarrollo 2023–2024. Bitcoin News llega a junio de 2025 y la recopilación de CryptoPanic a diciembre de 2025. La cobertura diaria y el histórico de enero a agosto de 2026 quedan por verificar. Para la evaluación temporal conviene registrar por separado la fecha de publicación y la primera disponibilidad verificable de cada versión del texto.
