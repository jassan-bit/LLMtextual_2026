# Reproducción local del piloto de 16 titulares

[Informe](../../../../jbook/piloto_contextual_m2.md). Ejecutar una sola vez en copia privada de la raíz, fuera de rutas de sincronización. Los scripts generan panel16.json y privado.jsonl de uso local con creación exclusiva. No incorporarlos al repositorio. Se requieren el corpus, las exportaciones y las cachés de la auditoría previa. Q18_TOKENIZER debe apuntar al directorio local de la revisión indicada en el informe, con model.safetensors, generation_config.json y los archivos del tokenizador. Usar los requisitos CPU de results/e319 con torch 2.8.0+cpu y cinco hilos. No hay descarga automática.

```sh
export PYTHONPATH=results/e319/src:results/e318:results/e317:.
export HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5
D=results/var_btc_cpu/m2_preparacion/contextual
python "$D/panel.py" carpeta_csv carpeta_gdelt_previa carpeta_gdelt_adicional
python "$D/control_gramatica.py"
python "$D/piloto_cpu.py"
python "$D/verificar_cpu.py"
python "$D/contraste_cpu.py"
```

Solo piloto_cpu.py carga los pesos. No se debe usar con una muestra diferente. Los resultados individuales y los tiempos no se publican. Las columnas coincide1, coincide2 y ambas resumen concordancia con una lectura auxiliar, sin validación humana.
