# Comprobaciones previas a M2

[Revisión bibliográfica y protocolo propuesto](../../../../jbook/representaciones_m2.md)

Desde esta carpeta, con Python 3.11 o superior y NumPy, ejecutar las pruebas independientes del modelo.

```sh
python -m unittest -v test_pooling
python audit.py "$Q18_TOKENIZER"
```

La segunda orden requiere que Q18_TOKENIZER apunte a la revisión local completa del piloto. Lee configuración, cabecera y huellas sin inferencia. Comparar la salida con arquitectura.json.

La función pool recibe estados contextualizados finales de forma lote por longitud por ancho, ya convertidos a float32, y una máscara binaria de tokens del titular. Devuelve dos matrices normalizadas en el orden último token válido y promedio enmascarado. No añade tokens ni crea máscaras. Sus nueve pruebas sintéticas cubren la reducción y el rechazo de entradas inválidas. No prueban la calidad de Qwen ni su contribución al VaR.

## Piloto ejecutado

[Resultados e interpretación](../../../../jbook/piloto_embeddings_m2.md). Trabajar en un directorio privado con los scripts de esta carpeta, el entorno CPU de E3.19, los módulos de la auditoría de Media Cloud y las rutas de results/e319/src, results/e318 y results/e317 en PYTHONPATH. Usar Python 3.11 o posterior sin -O. Q18_TOKENIZER apunta a la revisión local. Se requieren las exportaciones trimestrales originales de 2023 y 2024, el corpus local y los insumos privados panel16.json y ocho.json del diagnóstico anterior. No se publican. Conservar los archivos de código en UTF-8 con terminaciones LF para las comprobaciones de huellas.

```sh
umask 077
export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
python -m unittest test_pooling
python seleccion.py "$CSV" "$CORPUS"
python piloto_rep.py
python resumen_rep.py > resultados.json
python verificar_rep.py > robustez.json
```

Solo piloto_rep.py carga pesos. El archivo local vectores.npz contiene representaciones individuales y tiempos de ejecución. Su huella identifica la ejecución concreta. Los dos últimos pasos recalculan los resultados sin inferencia. Para publicar, incluir exclusivamente código, controles artificiales y agregados. El campo choice implementa el desempate previo y no incorpora la revisión exploratoria posterior.
