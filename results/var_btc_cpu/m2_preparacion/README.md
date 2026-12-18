# Preparación de M2 en CPU

[Revisión, resultados y propuesta](../../../jbook/preparacion_m2.md). No incluye código de lanzamiento ni registros privados. Usar una copia local con los módulos de results/e317, e318 y e319 y sus dependencias de CPU. Desde la raíz, ubicar corpus_btc_v1.csv y facilitar las tres rutas controladas de la auditoría de Media Cloud. Q18_TOKENIZER debe apuntar al tokenizador de la revisión registrada. La reconstrucción crea agregados_mc y tokens_m2.csv en el directorio de ejecución.

```sh
export HF_HUB_OFFLINE=1
export PYTHONPATH=results/e319/src:results/e318:results/e317:.
python -m pytest -q results/e319/tests results/e318/tests/test_scoring.py results/e318/tests/test_tokenization.py
python -m pytest -q results/var_btc_cpu/m2_preparacion/test_agregar.py
python results/var_btc_cpu/m2_preparacion/auditar.py carpeta_csv carpeta_gdelt_previa carpeta_gdelt_adicional
```

agregar.panel_m2 recibe tres entradas previamente autenticadas. La tabla titulares contiene id, indexed_date con zona y publish_date en formato AAAA-MM-DD. La tabla pares contiene id, dimension, zA, zB y valido. El indicador booleano exige extracción y decisión técnicamente válidas. La serie n contiene conteos por fecha objetivo UTC, índice diario sin zona. Antes del uso con puntuaciones reales comprobar que los identificadores pertenecen al manifiesto aprobado y que la procedencia, el modelo y la plantilla han sido verificados. El código valida estructura y agregación, no autentica archivos.
