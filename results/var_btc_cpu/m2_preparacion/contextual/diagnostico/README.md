# Diagnóstico de Qwen con P3 congelado

[Interpretación y alcance](../../../../../jbook/diagnostico_contextual.md) · [Piloto de origen](../README.md)

Usar Python 3.11 o posterior, los mismos pesos locales, el entorno CPU y las rutas del piloto de origen. Trabajar en un directorio privado fuera de Git, con rutas absolutas a los módulos del repositorio en PYTHONPATH, incluidos results/e319/src, results/e318, results/e317 y el directorio de gal_btc.py y validar_tiempo.py. Conservar HF_HUB_OFFLINE=1, Q18_TOKENIZER, OPENBLAS_NUM_THREADS=1 y OMP_NUM_THREADS=5.

Los scripts requieren el panel16.json original y su archivo privado.jsonl exacto, con tiempos incluidos. El control de huella evita mezclar ejecuciones. El archivo indices.json es una lista local ordenada de ocho posiciones de la selección intencional. Se reservan los registros individuales y los índices de selección. La reproducción de los resultados completos depende de estos insumos privados. Las pruebas algebraicas son públicas y autónomas.

Con D apuntando a este directorio, CSV a la carpeta con exportaciones trimestrales de 2023 y 2024, y CORPUS al archivo original, el orden de ejecución fue el siguiente.

```sh
umask 077
python "$D/muestra.py" "$CSV" "$CORPUS"
python "$D/sesgo.py"
python "$D/prueba.py"
python "$D/evaluar.py" > resumen.json
python -m unittest discover -s "$D" -p test_evaluar.py
```

Solo sesgo.py y prueba.py requieren cargar Qwen. Cada archivo de inferencia se crea una sola vez. Para revisar resultados guardados basta con evaluar.py y los registros privados. Los tiempos miden la ejecución concurrente en CPU y dependen del equipo. Las comprobaciones de muestra requieren Python sin la opción -O.
