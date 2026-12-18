# Reproducción del piloto de VaR

[Informe de desarrollo y matriz bibliográfica](../../jbook/var_btc_cpu.md). Las referencias de origen se fijan antes del análisis.

Ejecutar con Python en CPU, numpy 2.3.5, pandas 2.2.3 y scipy 1.17.0. Usar python piloto.py DIRECTORIO. Se verifican SHA-256 antes de calcular. Las entradas por nombre son:

- [daily_2020_2025.csv](https://github.com/jassan-bit/MachineLearning_202630/blob/b449f988d53a6591ff32412a2abd6625231f5081/data/processed/daily_2020_2025.csv)
- [observations.csv](https://github.com/jassan-bit/DeepLearning_202630/blob/bb1bb3e98be858c6cc203ffe6422356038a4c7ed/data/e3_dashboard_v1/observations.csv)
- [risk_lexicon.csv](https://github.com/jassan-bit/LLMtextual_2026/blob/bbbdc6b8b8b6b89bc19325e219f63156925b6e6a/protocol/risk_lexicon.csv)
- corpus_btc_v1.csv y cobertura_diaria_btc.csv de acceso controlado, con huellas de [la réplica](https://github.com/jassan-bit/LLMtextual_2026/blob/bbbdc6b8b8b6b89bc19325e219f63156925b6e6a/replication/audit.py). No distribuir. El calendario público binario es insuficiente para reconstruir N.

El segundo argumento opcional es el directorio privado con logits.csv, campos id_version, dimension, z1 y z0. Exigir verificación previa del modelo, plantilla, orden de tokens y huellas de documentos. No contiene instrucciones de inferencia. Sin logits se omite M2.

## Diccionario

- y es el retorno logarítmico diario objetivo en porcentaje. ret, negative, absolute y squared son el retorno previo, su parte negativa, magnitud y cuadrado. vol7, vol14, vol30 son desviaciones muestrales móviles. skew, kurt y downside usan 30 días. range divide el rango por la apertura y relative_volume divide el volumen por su media de 30 días. Los faltantes en auxiliares se conservan. Falta verificar barras intradía para varianza realizada. Solo ret se utiliza en la recursión financiera SAV.
- N es el número de historias nuevas admisibles. volume es log(1+N). D representa la media de densidades del léxico. M, C, L, R y U son puntuaciones opcionales de mercado, crédito, liquidez, regulación e incertidumbre.
- El ensayo comprueba fórmulas de pérdida y recursión, fechas, identificadores, precios, integridad y conteos. La salida de referencia está en salida.txt. Ejecutar sin la opción de Python que desactiva assert.
